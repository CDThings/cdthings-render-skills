#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cdthings-video-package · 多段 mp4 无缝拼接（ffmpeg concat / xfade）。

把逐段生成的 mp4 按顺序拼成一条成片：
- 默认 -c copy 最快无损（同规格）；
- --reencode 规格不一致时重编码统一；
- --xfade 0.4 相邻段间做交叉淡化转场（场景/机位切换时用，避免"硬切割裂"）；
- --tail-check 拼接前抽每段末帧存 <id>_tail.jpg，供人眼核对尾帧一致性（漂移先重出再拼）。

用法：
  python concat.py --parts 视频/h1.mp4 ... --out 成片.mp4
  python concat.py --parts-dir 视频/ --ids h1 h2 h3 --out 成片.mp4 --xfade 0.4
  python concat.py --parts-dir 视频/ --ids h1 h2 h3 --out 成片.mp4 --tail-check
依赖：ffmpeg 在 PATH。
"""
import argparse, os, subprocess, sys, tempfile


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def tail_check(parts, out_dir):
    """抽每段末帧存 <id>_tail.jpg（人眼核对尾帧一致性，漂移先重出再拼）。"""
    for p in parts:
        base = os.path.basename(p)[:-4]  # 去 .mp4
        probe = ["ffmpeg", "-v", "error", "-i", p]
        rc = subprocess.run(probe + ["-f", "null", "-"], capture_output=True).returncode
        # 末帧：定位到倒数 0.1s
        jpg = os.path.join(out_dir, base + "_tail.jpg")
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", p, "-sseof", "-0.1",
               "-frames:v", "1", "-q:v", "2", jpg]
        code, _, err = run(cmd)
        if code == 0 and os.path.exists(jpg):
            print("末帧 → %s" % jpg)
        else:
            print("末帧抽失败 %s: %s" % (base, err.strip()[:120]))
    print("=== 尾帧门禁：逐张人眼核对相邻段尾/首是否同构图同姿势，漂移先重出 ===")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", nargs="*", help="按顺序的 mp4 路径列表")
    ap.add_argument("--parts-dir", default=None, help="mp4 所在目录（配合 --ids）")
    ap.add_argument("--ids", nargs="*", default=None, help="按顺序的编号（拼成 编号.mp4）")
    ap.add_argument("--out", required=True, help="成片输出路径")
    ap.add_argument("--reencode", action="store_true", help="规格不一致时重编码统一（默认 -c copy）")
    ap.add_argument("--xfade", type=float, default=0.0,
                    help="相邻段间交叉淡化秒数（场景/机位切换时用，0=不转场）。需重编码，不兼容 -c copy")
    ap.add_argument("--tail-check", action="store_true",
                    help="拼接前抽每段末帧存 <id>_tail.jpg，供人眼核对尾帧一致性（漂移先重出再拼）")
    a = ap.parse_args()

    parts = a.parts or []
    if a.parts_dir and a.ids:
        parts += [os.path.join(a.parts_dir, f"{i}.mp4") for i in a.ids]
    missing = [p for p in parts if not os.path.exists(p)]
    if missing:
        print("缺失片段:", missing); sys.exit(1)
    if not parts:
        print("没有片段可拼（--parts / --parts-dir+--ids）"); sys.exit(1)

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)

    # 尾帧门禁
    if a.tail_check:
        tail_check(parts, os.path.dirname(a.out) or ".")

    if a.xfade > 0:
        # xfade 交叉淡化：需重编码，逐对链式 fade。要求所有段同规格（同分辨率/帧率/编码）。
        # 简化：2 段用单 xfade；>2 段链式（offset 累加，每段时长用 ffprobe 读）
        def dur(p):
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "default=nw=1:nk=1", p], capture_output=True, text=True)
            return float(r.stdout.strip())
        if len(parts) == 2:
            d = a.xfade
            off = dur(parts[0]) - d
            fc = f"[0:v][1:v]xfade=transition=fade:duration={d}:offset={off}"
            cmd = ["ffmpeg", "-y", "-v", "error", "-i", parts[0], "-i", parts[1],
                   "-filter_complex", fc, "-map", "0:v", "-c:v", "libx264", "-crf", "18",
                   "-preset", "medium", "-pix_fmt", "yuv420p", a.out]
        else:
            inputs = []
            for p in parts:
                inputs += ["-i", p]
            # 链式 xfade
            fc_parts = []
            prev = "[0:v]"
            off_acc = dur(parts[0]) - a.xfade
            for i in range(1, len(parts)):
                label = f"[v{i}]"
                fc_parts.append(f"{prev}[{i}:v]xfade=transition=fade:duration={a.xfade}:offset={off_acc}{label}")
                prev = label
                off_acc = off_acc + dur(parts[i]) - a.xfade
            cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + [
                "-filter_complex", ";".join(fc_parts),
                "-map", f"[v{len(parts)-1}]", "-c:v", "libx264", "-crf", "18",
                "-preset", "medium", "-pix_fmt", "yuv420p", a.out]
    elif a.reencode:
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
            for p in parts:
                tf.write("file '%s'\n" % p.replace("\\", "/").replace("'", "'\\''"))
            listfile = tf.name
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listfile,
               "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", a.out]
    else:
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
            for p in parts:
                tf.write("file '%s'\n" % p.replace("\\", "/").replace("'", "'\\''"))
            listfile = tf.name
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listfile, "-c", "copy", a.out]

    code, out, err = run(cmd)
    if "listfile" in locals():
        os.unlink(listfile)
    if code != 0:
        print("ffmpeg 失败:\n" + err); sys.exit(1)
    print("拼接完成 → %s (%dKB)%s" % (a.out, os.path.getsize(a.out)//1024,
                                      f"（xfade {a.xfade}s）" if a.xfade else ""))


if __name__ == "__main__":
    main()
