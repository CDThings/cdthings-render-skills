#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成老式全彩像素风 1:1 图标（走 Agnes 图片能力）。

用法：
  python generate_icon.py --subject "spinning top" --out-dir "retro_pixel_icon"
  python generate_icon.py --subject "gift box" --bg "warm red to deep red" --out-dir ...
  python generate_icon.py --prompt "a pixel-art trophy" --out-dir ...

本脚本复用 sticker-pack-studio 的 Agnes Image 2.5 通道（本仓库 skills/groups/sticker-pack-studio/scripts/agnes_image.py，
也可用 $WORKBUDDY_SKILLS_DIR 指定 groups 根目录）：
  $WORKBUDDY_SKILLS_DIR/sticker-pack-studio/scripts/agnes_image.py
Agnes 返回可能不是精确 1:1，脚本会用 ffmpeg 裁切/缩放到 1024x1024。
"""
import argparse, json, os, pathlib, re, subprocess, struct, sys, time, urllib.parse

# 定位 agnes_image.py：优先 $WORKBUDDY_SKILLS_DIR，其次相对本仓库 skills/groups 布局
_groups = os.environ.get("WORKBUDDY_SKILLS_DIR")
if _groups:
    AGNES_SCRIPT = str(pathlib.Path(_groups) / "sticker-pack-studio" / "scripts" / "agnes_image.py")
else:
    AGNES_SCRIPT = str(pathlib.Path(__file__).resolve().parents[3] / "sticker-pack-studio" / "scripts" / "agnes_image.py")
TEMPLATE = (
    "Generate a 1:1 square retro full-color pixel-art icon. The image must be edge-to-edge, "
    "with no screen bezel, no border, no frame, no UI, no text, no letters, no numbers, no watermark, "
    "no logo, and no social icons. Use a bright retro CRT display style background: a smooth luminous "
    "{bg} gradient, brightest at the center and gently darker toward the edges, with fine RGB pixel "
    "dot matrix, gentle scanlines, slight VHS grain, soft chromatic fringing, and subtle film grain. "
    "In the exact center, place a single large full-color retro 8-bit pixel-art icon of {subject}. "
    "The icon must be made of square pixel blocks with regular rectangular pixels, stepped jagged "
    "edges, a thick clean silhouette, and a classic retro palette using black outline plus vivid red, "
    "orange, yellow, green, blue, and small white highlights. The pixel icon must be crisp, centered, "
    "readable, and the only object in the frame. Avoid people, modern LCD screens, RGB light strips, "
    "3D rendering, glassmorphism, gradients on the object, cyber city, buttons, extra decorations, "
    "or any readable text."
)


def slugify(text: str) -> str:
    text = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "_", text.strip().lower()).strip("_")
    return text or "icon"


def png_size(path: pathlib.Path):
    b = path.read_bytes()
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        return None, None
    w, h = struct.unpack(">II", b[16:24])
    return w, h


def ensure_square(path: pathlib.Path, target: int = 1024) -> None:
    w, h = png_size(path)
    if not w or not h or (w == h and w == target):
        return
    out = path
    side = min(w, h)
    x, y = (w - side) // 2, (h - side) // 2
    filter_ = f"crop={side}:{side}:{x}:{y},scale={target}:{target}:flags=lanczos"
    cmd = [
        "ffmpeg", "-y", "-i", str(path), "-vf", filter_,
        "-update", "1", "-frames:v", "1", str(out)
    ]
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", default="", help="图标主体，例如 spinning top / gift box")
    ap.add_argument("--prompt", default="", help="直接提供完整主体描述，优先级高于 --subject")
    ap.add_argument("--bg", default="lemon-yellow to gold", help="背景色描述，例如 warm red to deep red")
    ap.add_argument("--out-dir", required=True, help="输出目录")
    ap.add_argument("--id", default="01", help="生成编号")
    ap.add_argument("--suffix", default="", help="成品文件名后缀，例如 gift_box")
    ap.add_argument("--target", default="1024", help="输出正方形边长，默认 1024")
    args = ap.parse_args()

    subject = args.prompt or args.subject
    if not subject:
        print("need --subject or --prompt"); sys.exit(1)

    out_root = pathlib.Path(args.out_dir)
    gen_dir = out_root / "生成"
    gen_dir.mkdir(parents=True, exist_ok=True)
    prompt = TEMPLATE.format(bg=args.bg, subject=subject)
    themes = [{"id": args.id, "file": args.id + ".png", "label": subject, "lines": [], "cap": 0, "prompt": prompt}]
    tmp_dir = out_root / ".tmp"
    tmp_dir.mkdir(exist_ok=True)
    themes_path = tmp_dir / f"{args.id}_retro_pixel_icon_themes.json"
    themes_path.write_text(json.dumps(themes, ensure_ascii=False, indent=2), encoding="utf-8")

    cmd = [
        "python", AGNES_SCRIPT,
        "--themes", str(themes_path),
        "--out", str(gen_dir),
        "--ids", args.id,
        "--size", "1K",
        "--ratio", "1:1",
    ]
    print(" ".join(cmd), flush=True)
    proc = subprocess.run(cmd, text=True)
    if proc.returncode != 0:
        print("Agnes generation failed"); sys.exit(proc.returncode)

    raw = gen_dir / (args.id + ".png")
    suffix = args.suffix or slugify(subject)
    final_name = f"{suffix}_{args.target}x{args.target}.png"
    final_path = out_root / final_name
    if raw.exists():
        import shutil
        shutil.copy2(str(raw), str(final_path))
        ensure_square(final_path, int(args.target))
    print(json.dumps({"raw": str(raw), "final": str(final_path)}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
