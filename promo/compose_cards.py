# -*- coding: utf-8 -*-
"""推广卡片排版：主视觉底图 + 中文标题/副标题/cndo logo/仓库链接
输出：1080x1920（小红书/抖音/视频号 9:16）+ 1080x1080（朋友圈/公众号方形）"""
import os, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = r"E:\codespace\other\cdthings-render-skills"
RAW = os.path.join(BASE, "promo", "raw")
OUT = os.path.join(BASE, "promo")
LOGO = os.path.join(BASE, "kanducloud-logo.webp")

# 平台目录
PLATFORMS = [
    ("xiaohongshu", "小红书"),
    ("douyin", "抖音"),
    ("shipinhao", "视频号"),
    ("gongzhonghao", "公众号"),
]
os.makedirs(OUT, exist_ok=True)
for slug, cn in PLATFORMS:
    os.makedirs(os.path.join(OUT, slug), exist_ok=True)

# ---------- 字体 ----------
import glob as _glob
_CANDIDATE_DIRS = [r"C:\Windows\Fonts", os.path.expanduser(r"~\AppData\Local\Microsoft\Fonts")]

def _find_file(name):
    for d in _CANDIDATE_DIRS:
        for f in _glob.glob(os.path.join(d, name)):
            if f.lower().endswith((".ttf", ".ttc", ".otf")):
                return f
    return None

def font_cn(sz, bold=False):
    """中文：微软雅黑粗体/常规，兜底黑体、宋体"""
    names = [r"msyhbd.ttc", r"msyhbd.ttf"] if bold else [r"msyh.ttc", r"msyh.ttf"]
    for n in names:
        p = _find_file(n)
        if p:
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    # 兜底
    for n in (r"simhei.ttf", r"simsun.ttc"):
        p = _find_file(n)
        if p:
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    print(f"WARN: no CJK font found for size {sz}, falling back to default")
    return ImageFont.load_default()

def font_en(sz):
    for n in (r"verdanab.ttf", r"verdana.ttf", r"arial.ttf"):
        p = _find_file(n)
        if p:
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()

# ---------- 工具 ----------
def center_text(draw, text, y, width, font, fill, anchor_y="top"):
    bbox = draw.textbbox((0, 0), text, font=font)
    th = bbox[3] - bbox[1]
    tw = bbox[2] - bbox[0]
    x = (width - tw) // 2
    if anchor_y == "middle":
        y = y - th // 2
    draw.text((x, y), text, font=font, fill=fill)
    return th

def paste_logo(img, logo, pos, size):
    l = logo.resize(size, Image.LANCZOS)
    img.paste(l, pos, l if l.mode == "RGBA" else None)

# ---------- 卡片 A：竖版 1080x1920（9:16）----------
def make_vertical():
    W, H = 1080, 1920
    raw = Image.open(os.path.join(RAW, "01.png")).convert("RGB")
    # 放大主视觉铺满
    scale = max(W / raw.width, (H - 620) / raw.height)
    rw, rh = int(raw.width * scale), int(raw.height * scale)
    raw = raw.resize((rw, rh), Image.LANCZOS)
    # 拼画布：上黑边(留白放标题) + 主视觉 + 下黑边(放信息)
    top_pad = 260
    canvas = Image.new("RGB", (W, H), (13, 13, 16))
    y0 = top_pad
    # 主视觉居中
    x0 = (W - rw) // 2
    x0 = max(x0, -rw // 4)  # 允许左右出血
    canvas.paste(raw, (x0, y0))
    # 顶部渐隐（让标题更干净）
    draw = ImageDraw.Draw(canvas, "RGBA")
    for i in range(240):
        a = int(255 * (1 - i / 240) * 0.85)
        draw.line([(0, i), (W, i)], fill=(13, 13, 16, a))
    # 底部渐隐
    for i in range(340):
        a = int(255 * (i / 340) * 0.9)
        draw.line([(0, H - 340 + i), (W, H - 340 + i)], fill=(13, 13, 16, a))

    # 顶部：logo + 标题
    logo = Image.open(LOGO).convert("RGBA")
    paste_logo(canvas, logo, ((W - 120) // 2, 56), (120, 120))

    d = ImageDraw.Draw(canvas)
    center_text(d, "渲染技能合集", 210, W, font_cn(72, bold=True), (255, 255, 255))
    center_text(d, "cdthings-render-skills", 300, W, font_en(30), (148, 163, 184))

    # 底部信息区
    info_y = H - 300
    # 徽章排（4 个圆角矩形）
    badges = [
        ("378", "个技能", (2, 132, 199)),
        ("4", "条管线", (15, 23, 42)),
        ("21", "个技能组", (21, 128, 255)),
        ("0", "依赖", (15, 128, 61)),
    ]
    bw, bh, gap = 190, 96, 22
    total = len(badges) * bw + (len(badges) - 1) * gap
    x = (W - total) // 2
    for label, sub, color in badges:
        # 圆角矩形
        r = 18
        d.rounded_rectangle([x, info_y, x + bw, info_y + bh], radius=r, fill=color + (255,))
        # 数字
        fb = font_cn(40, bold=True)
        bbox = d.textbbox((0, 0), label, font=fb)
        tw = bbox[2] - bbox[0]
        d.text((x + (bw - tw) // 2, info_y + 12), label, font=fb, fill=(255, 255, 255))
        fs = font_cn(18)
        bbox2 = d.textbbox((0, 0), sub, font=fs)
        tw2 = bbox2[2] - bbox2[0]
        d.text((x + (bw - tw2) // 2, info_y + 62), sub, font=fs, fill=(203, 213, 225))
        x += bw + gap
    # 仓库地址
    repo_y = info_y + bh + 36
    center_text(d, "github.com/CDThings/cdthings-render-skills", repo_y, W,
                font_en(26), (47, 136, 255))
    center_text(d, "一条指令，从图片到视频、3D、网页动效，端到端出片", repo_y + 52, W,
                font_cn(24), (148, 163, 184))
    # 二维码占位提示（后续替换）
    qr_y = repo_y + 110
    center_text(d, "扫码关注 · 领取完整技能包", qr_y, W, font_cn(20), (100, 116, 139))

    canvas.save(os.path.join(OUT, "card_9x16.png"), optimize=True, quality=92)
    print("OK card_9x16.png", canvas.size)
    return canvas

# ---------- 卡片 B：方形 1080x1080 ----------
def make_square():
    S = 1080
    raw = Image.open(os.path.join(RAW, "02.png")).convert("RGB")
    scale = max(S / raw.width, S / raw.height) * 1.06
    rw, rh = int(raw.width * scale), int(raw.height * scale)
    raw = raw.resize((rw, rh), Image.LANCZOS)
    canvas = Image.new("RGB", (S, S), (13, 13, 16))
    x0, y0 = (S - rw) // 2, (S - rh) // 2
    canvas.paste(raw, (x0, y0))
    # 顶部/底部渐隐
    d = ImageDraw.Draw(canvas, "RGBA")
    for i in range(200):
        a = int(255 * (1 - i / 200) * 0.9)
        d.line([(0, i), (S, i)], fill=(13, 13, 16, a))
    for i in range(300):
        a = int(255 * (i / 300) * 0.92)
        d.line([(0, S - 300 + i), (S, S - 300 + i)], fill=(13, 13, 16, a))

    dd = ImageDraw.Draw(canvas)
    logo = Image.open(LOGO).convert("RGBA")
    paste_logo(canvas, logo, ((S - 96) // 2, 48), (96, 96))
    center_text(dd, "渲染技能合集", 168, S, font_cn(64, bold=True), (255, 255, 255))
    center_text(dd, "378 技能 · 4 管线 · 21 组 · 零依赖", 252, S, font_cn(26), (148, 163, 184))

    # 底部
    info_y = S - 200
    center_text(dd, "github.com/CDThings/cdthings-render-skills", info_y, S,
                font_en(30), (47, 136, 255))
    center_text(dd, "开源 · MIT + Apache 双许可 · 装进你的编码助手", info_y + 52, S,
                font_cn(22), (148, 163, 184))

    canvas.save(os.path.join(OUT, "card_1x1.png"), optimize=True, quality=92)
    print("OK card_1x1.png", canvas.size)
    return canvas

# ---------- 分发 ----------
if __name__ == "__main__":
    v = make_vertical()
    s = make_square()
    # 9:16 复制到各短视频/图文平台目录
    for slug, cn in PLATFORMS:
        p = os.path.join(OUT, slug)
        if slug in ("xiaohongshu", "douyin", "shipinhao"):
            shutil.copy(os.path.join(OUT, "card_9x16.png"), os.path.join(p, "cover_1080x1920.png"))
        else:
            shutil.copy(os.path.join(OUT, "card_1x1.png"), os.path.join(p, "cover_1080x1080.png"))
    print("done")
