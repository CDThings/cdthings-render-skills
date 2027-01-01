#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cdthings-video-package · 多段 mp4 无缝拼接（ffmpeg concat，-c copy 不重编码）。

把逐段生成的 mp4 按顺序拼成一条成片。同规格（分辨率/帧率/编码）直接 -c copy 最快无损；
规格不一致时用 --reencode 走重编码统一（默认关闭）。

用法：
  python concat.py --parts 视频/h1.mp4 视频/h2.mp4 视频/h3.mp4 视频/h4.mp4 --out 成片.mp4
  python concat.py --parts-dir 视频/ --ids h1 h2 h3 h4 --out 成片.mp4
依赖：ffmpeg 在 PATH。
"""
import argparse, os, subprocess, sys, tempfile


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", nargs="*", help="按顺序的 mp4 路径列表")
    ap.add_argument("--parts-dir", default=None, help="mp4 所在目录（配合 --ids）")
    ap.add_argument("--ids", nargs="*", default=None, help="按顺序的编号（拼成 编号.mp4）")
    ap.add_argument("--out", required=True, help="成片输出路径")
    ap.add_argument("--reencode", action="store_true", help="规格不一致时重编码统一（默认 -c copy）")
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

    # 写 ffmpeg concat list
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
        for p in parts:
            tf.write("file '%s'\n" % p.replace("\\", "/").replace("'", "'\\''"))
        listfile = tf.name

    if a.reencode:
        # 重编码统一（应对分辨率/帧率/编码不一致）
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listfile,
               "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", a.out]
    else:
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listfile, "-c", "copy", a.out]

    code, out, err = run(cmd)
    os.unlink(listfile)
    if code != 0:
        print("ffmpeg 失败:\n" + err); sys.exit(1)
    print("拼接完成 → %s (%dKB)" % (a.out, os.path.getsize(a.out)//1024))


if __name__ == "__main__":
    main()
