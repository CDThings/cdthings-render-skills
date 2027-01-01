#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Char Refboard · Step 2 — 本地 Pillow 给 3D 设定板叠中文标签 + 卡头 banner（避开 Agnes 文字乱码）。
读 1024x1024 设定板（按 2x3 六格），顶部加 72px 深色卡头（名字 + 编号 + 副标题），
每格顶部叠一个白底圆角中文标签条（深蓝灰字 + 白描边）。
用法：
  python label_refboard.py --src 98_refboard.png --out 98_refboard_labeled.png \
    --title "病病·银白波斯猫" --no 98 --sub "多角度参考板·3D 仿真" \
    --labels "正面,侧面,背面,脸部特写,爪爪特写,腹部特写"
依赖：Pillow + 中文字体（默认 C:\\Windows\\Fonts\\msyhbd.ttc，跨平台换 --font）。
"""
import os, sys, argparse
from PIL import Image, ImageDraw, ImageFont

DEFAULT_FONT = "C:/Windows/Fonts/msyhbd.ttc"
DEFAULT_LABELS = "正面,侧面,背面,脸部特写,爪爪特写,腹部特写"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="Step1 出的无文字设定板（1024x1024）")
    ap.add_argument("--out", required=True, help="叠字成品输出")
    ap.add_argument("--title", required=True, help="卡头主标题（如 名字·物种）")
    ap.add_argument("--no", required=True, help="编号（卡头右上角）")
    ap.add_argument("--sub", default="多角度参考板 · 3D 仿真", help="卡头副标题")
    ap.add_argument("--labels", default=DEFAULT_LABELS, help="逗号分隔 6 个格标签")
    ap.add_argument("--font", default=DEFAULT_FONT, help="中文字体路径")
    args = ap.parse_args()

    def lf(px):
        return ImageFont.truetype(args.font, px)

    labels = [x.strip() for x in args.labels.split(",") if x.strip()]
    im = Image.open(args.src).convert("RGB")
    W, H = im.size
    cell_w, cell_h = W // 3, H // 2
    header = 72
    canvas = Image.new("RGB", (W, H + header), (245, 245, 247))
    canvas.paste(im, (0, header))
    d = ImageDraw.Draw(canvas)

    def tag(x, y, w, text, font):
        d.rounded_rectangle([x, y, x + w, y + 38], radius=8, fill=(245, 245, 247))
        tw, th = d.textbbox((0, 0), text, font=font)[2:]
        tx, ty = x + (w - tw) // 2, y + 8
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            d.text((tx + dx, ty + dy), text, font=font, fill=(255, 255, 255))
        d.text((tx, ty), text, font=font, fill=(35, 35, 40))

    # 卡头 banner
    d.rectangle([0, 0, W, header], fill=(35, 35, 40))
    d.text((24, 12), args.title, font=lf(34), fill=(255, 255, 255))
    d.text((24, 50), "NO.%s · %s" % (args.no, args.sub), font=lf(18), fill=(200, 200, 210))
    d.text((W - 120, 8), str(args.no), font=lf(42), fill=(255, 255, 255))

    # 6 格标签（行优先）
    for i, lab in enumerate(labels):
        r, c = divmod(i, 3)
        tag(c * cell_w + 12, header + r * cell_h + 6, cell_w - 24, lab, lf(22))

    canvas.save(args.out, quality=92)
    print("=== labeled -> %s (%dx%d) ===" % (args.out, canvas.size[0], canvas.size[1]))

if __name__ == "__main__":
    main()
