# -*- coding: utf-8 -*-
"""Stage 1 — 静态表情包成品合成（240×240 透明底 PNG + 统一中文标题）。

输入：一组"已抠好的透明主体" PNG（来自 AI matting + restore_decors），文件名 NN.png
输出：
  - <out_dir>/NN_名称.png   统一规格 240×240 透明底成品（标题+主体排版）
  - <out_dir>/_grid.png     N 宫格总览图（RGB，白底）

配置：把本文件末尾 CONFIG 区块按项目改好（角色、字体、配色、主题清单），
或通过环境变量覆盖关键项（STK_CANVAS / STK_FONT / STK_FONT_COLOR 等）。
所有路径均相对项目目录，可移植。

依赖：Pillow。可选 font 缺失时自动回退。

用法：
  python compose_static.py --themes themes.json
  themes.json: [
    {"id":"01","file":"01.png","label":"哦","lines":["哦·······"],"cap":34},
    {"id":"04","file":"04.png","label":"你说的都对","lines":["好好好行行行","是是是你说的都对！"],"cap":20}
  ]
  省略 --themes 时使用下方内置 CONFIG["THEMES"]。
"""
import argparse, json, os, sys
from PIL import Image, ImageDraw, ImageFont

# 成品背景色：默认白底（RGB，不透明）。可用环境变量 STK_BG 覆盖（"white" 或 "RGBA,0,0,0,0"）。
# 旧行为：画布用透明 RGBA(0,0,0,0)，贴到白底后透明区显示黑——已修，默认白底。
_BG = os.environ.get("STK_BG", "white").lower()
if _BG == "white":
    CANVAS_BG = "RGB"
    CANVAS_BG_COLOR = (255, 255, 255)
elif _BG.startswith("rgba,"):
    CANVAS_BG = "RGBA"
    CANVAS_BG_COLOR = tuple(int(x) for x in _BG[5:].split(","))
else:
    CANVAS_BG = "RGB"
    CANVAS_BG_COLOR = (255, 255, 255)

# ---- CONFIG（按项目覆盖）----
CONFIG = {
    "SRC_DIR": "matte_out",        # 透明主体输入目录（NN.png）
    "OUT_DIR": "sticker_240px",    # 成品输出目录
    "GRID_NAME": "_grid.png",
    "CANVAS": 240,                 # 输出画布边长
    "TEXT_AREA_H": 56,            # 顶部标题区高度
    "TEXT_Y": 6,
    "TEXT_MAX_W": 220,            # 标题最大宽度
    "MAX_DOG_W": 190,
    "MAX_DOG_H": 170,
    "FONT_PATH": r"C:\Windows\Fonts\msyhbd.ttc",  # 微软雅黑粗体；跨平台可换
    "FONT_COLOR": (55, 70, 100, 255),   # 深蓝灰
    "STROKE_COLOR": (255, 255, 255, 255),  # 白描边
    "GRID_COLS": 6,
    "GRID_ROWS": 4,
    "THEMES": [
        # 例：{"id":"01","label":"哦","lines":["哦"],"cap":34}
    ],
}
# 环境变量覆盖
for k, env in [
    ("CANVAS","STK_CANVAS"),("TEXT_AREA_H","STK_TEXT_AREA_H"),
    ("TEXT_Y","STK_TEXT_Y"),("TEXT_MAX_W","STK_TEXT_MAX_W"),
    ("MAX_DOG_W","STK_MAX_DOG_W"),("MAX_DOG_H","STK_MAX_DOG_H"),
    ("FONT_PATH","STK_FONT"),("GRID_COLS","STK_GRID_COLS"),
    ("GRID_ROWS","STK_GRID_ROWS"),("SRC_DIR","STK_SRC_DIR"),
    ("OUT_DIR","STK_OUT_DIR"),
]:
    v = os.environ.get(env)
    if v:
        CONFIG[k] = int(v) if k not in ("FONT_PATH","SRC_DIR","OUT_DIR") else v
_fc = os.environ.get("STK_FONT_COLOR")
if _fc:  # "R,G,B,A"
    CONFIG["FONT_COLOR"] = tuple(int(x) for x in _fc.split(","))


def fit_font(draw, text, max_w, cap, font_path):
    lo = 14 if cap <= 22 else 20
    for size in range(cap, lo, -1):
        try:
            font = ImageFont.truetype(font_path, size)
        except OSError:
            return lo, ImageFont.load_default()
        bbox = draw.textbbox((0, 0), text, font=font, stroke_width=3)
        if bbox[2] - bbox[0] <= max_w:
            return size, font
    return lo, ImageFont.truetype(font_path, lo)


def draw_label(canvas, draw, lines, cap):
    C = CONFIG
    if len(lines) == 1:
        size, font = fit_font(draw, lines[0], C["TEXT_MAX_W"], cap, C["FONT_PATH"])
        bbox = draw.textbbox((0, 0), lines[0], font=font, stroke_width=3)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = (C["CANVAS"] - tw) // 2 - bbox[0]
        ty = C["TEXT_Y"] + (C["TEXT_AREA_H"] - C["TEXT_Y"] - th) // 2 - bbox[1]
        draw.text((tx, ty), lines[0], font=font, fill=C["FONT_COLOR"],
                  stroke_width=3, stroke_fill=C["STROKE_COLOR"])
    else:
        size = cap
        for ln in lines:
            s, _ = fit_font(draw, ln, C["TEXT_MAX_W"], cap, C["FONT_PATH"])
            size = min(size, s)
        font = ImageFont.truetype(C["FONT_PATH"], size)
        lh = int(size * 1.22)
        boxes = [draw.textbbox((0, 0), ln, font=font, stroke_width=3) for ln in lines]
        total_h = lh + size
        widths = [b[2] - b[0] for b in boxes]
        ty0 = C["TEXT_Y"] + (C["TEXT_AREA_H"] - C["TEXT_Y"] - total_h) // 2
        for i, ln in enumerate(lines):
            bbox = boxes[i]
            tx = (C["CANVAS"] - widths[i]) // 2 - bbox[0]
            ty = ty0 + i * lh - bbox[1]
            draw.text((tx, ty), ln, font=font, fill=CONFIG["FONT_COLOR"],
                      stroke_width=3, stroke_fill=CONFIG["STROKE_COLOR"])


def run(themes, src_dir, out_dir, grid_name):
    C = CONFIG
    CANVAS = C["CANVAS"]
    os.makedirs(out_dir, exist_ok=True)
    final = []
    for t in themes:
        tid = t["id"]
        label = t.get("label", tid)
        lines = t.get("lines", [label])
        cap = t.get("cap", 34)
        src = os.path.join(src_dir, t.get("file", f"{tid}.png"))
        if not os.path.exists(src):
            print(f"  [skip] {tid}: 源不存在 {src}"); continue
        img = Image.open(src).convert("RGBA")
        bbox = img.getbbox()
        if bbox:
            img = img.crop(bbox)
        canvas = Image.new(CANVAS_BG, (CANVAS, CANVAS), CANVAS_BG_COLOR)
        draw = ImageDraw.Draw(canvas)
        img.thumbnail((C["MAX_DOG_W"], C["MAX_DOG_H"]), Image.LANCZOS)
        dx = (CANVAS - img.width) // 2
        dy = C["TEXT_AREA_H"] + (CANVAS - C["TEXT_AREA_H"] - img.height) // 2
        canvas.paste(img, (dx, dy), img)
        # 无标题模式：TEXT_AREA_H=0 表示成品不叠任何文字（如 99恐怖屋 系列），
        # 跳过画标题，避免标题溢出成乱码
        if C["TEXT_AREA_H"] > 0:
            draw_label(canvas, draw, lines, cap)
        out = os.path.join(out_dir, f"{tid}_{label}.png")
        canvas.save(out, "PNG", optimize=True)
        final.append(out)
        print(f"  {tid}_{label}: {os.path.getsize(out)//1024}KB")

    # 总览图
    if final:
        cols, rows = C["GRID_COLS"], C["GRID_ROWS"]
        grid = Image.new("RGBA", (cols*CANVAS, rows*CANVAS), (255,255,255,255))
        for i, p in enumerate(final):
            im = Image.open(p).convert("RGBA")
            grid.paste(im, ((i%cols)*CANVAS, (i//cols)*CANVAS), im)
        gp = os.path.join(out_dir, grid_name)
        grid.convert("RGB").save(gp, "PNG", optimize=True)
        print(f"  总览 {gp} {os.path.getsize(gp)//1024}KB")
    return final


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--themes", help="themes.json 路径")
    ap.add_argument("--src", help="透明主体目录（覆盖 CONFIG.SRC_DIR）")
    ap.add_argument("--out", help="输出目录（覆盖 CONFIG.OUT_DIR）")
    a = ap.parse_args()
    if a.themes and os.path.exists(a.themes):
        themes = json.load(open(a.themes, encoding="utf-8"))
    else:
        themes = CONFIG["THEMES"]
    src = a.src or CONFIG["SRC_DIR"]
    out = a.out or CONFIG["OUT_DIR"]
    print(f"合成 {len(themes)} 张 | src={src} out={out}")
    run(themes, src, out, CONFIG["GRID_NAME"])
