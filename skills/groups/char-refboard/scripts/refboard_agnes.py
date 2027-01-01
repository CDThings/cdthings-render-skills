#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Char Refboard · Step 1 — Agnes Image 2.5 出"无文字"多角度 3D 设定板（1024x1024，2x3 六格）。
用法：
  python refboard_agnes.py --ref 角色参考.png --out 输出/ --id 98 --key <AGNES_API_KEY>
  python refboard_agnes.py --ref 角色参考.png --out 输出/ --id 99 --prompt-over "换成狗，带泰迪熊，奶油纯白"
风格：realistic 3D CGI + 影棚布光 + 浅灰渐变背景。强制无文字（Agnes 出文字必乱码）。
依赖：AGNES_API_KEY（或 --key / 输出目录 .env）。
"""
import os, sys, time, argparse
# 复用 sticker-pack-studio 的 agnes_image 出图模块：
# 本仓库布局 skills/groups/char-refboard/scripts -> skills/groups/sticker-pack-studio/scripts
# 用环境变量 WORKBUDDY_SKILLS_DIR 指向 skills/groups 目录（默认按相对路径查找）
import pathlib
_groups = os.environ.get("WORKBUDDY_SKILLS_DIR")
if _groups:
    sys.path.insert(0, str(pathlib.Path(_groups) / "sticker-pack-studio" / "scripts"))
else:
    _here = pathlib.Path(__file__).resolve().parent
    sys.path.insert(0, str(_here.parents[2] / "sticker-pack-studio" / "scripts"))
import agnes_image

DEFAULT_POSES = (
    "SIX clean, evenly spaced, well-separated views of the SAME character in one grid layout: "
    "(1) full front view, (2) full side view, (3) full back view, "
    "(4) close-up of the face, (5) close-up of the paws / front claws, (6) lying on the back showing the soft belly. "
)

STYLE = (
    "a single character reference sheet (model sheet), high quality realistic 3D CGI style "
    "(soft studio lighting, clean light grey gradient background, believable fur with subsurface scattering detail), "
    "consistent with the reference character. "
)

NO_TEXT = (
    "Each view is sharp, evenly lit, separated by clean empty space. "
    "NO text, NO numbers, NO labels, NO watermarks, NO letters, NO captions - purely visual poses only."
)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True, help="角色参考图路径（锁一致性）")
    ap.add_argument("--out", required=True, help="输出目录")
    ap.add_argument("--id", required=True, help="编号（如 98 / 99）")
    ap.add_argument("--key", default="")
    ap.add_argument("--prompt-over", default="", help="追加在默认 prompt 后（改物种/配饰/眼神等）")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    key = args.key
    if not key:
        agnes_image.load_dotenv(os.path.join(args.out, ".env"))
        key = os.environ.get("AGNES_API_KEY", "")
    if not key:
        print("no AGNES_API_KEY (pass --key or write .env in out dir)"); sys.exit(1)

    prompt = STYLE + DEFAULT_POSES + (" " + args.prompt_over + " " if args.prompt_over else "") + NO_TEXT
    out = os.path.join(args.out, "%s_refboard.png" % args.id)
    ok = agnes_image.generate(key, prompt, out, ref_png=args.ref, size="1K", ratio="1:1")
    print("=== %s -> %s ===" % ("done" if ok else "FAILED", out))

if __name__ == "__main__":
    main()
