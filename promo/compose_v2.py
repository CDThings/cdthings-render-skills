# -*- coding: utf-8 -*-
"""自媒体风格 5 张竖版卡片 1080x1920：大字、高对比、炫耀文案。
01 封面 / 02 一条指令 / 03 21 组 / 04 4 条管线 / 05 行动卡"""
import os, shutil, glob as _glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = r"E:\codespace\other\cdthings-render-skills\promo"
RAW1 = os.path.join(BASE, "raw", "01.png")   # 四元素+彩虹带（封面底）
RAW4 = os.path.join(BASE, "raw2", "04.png")   # 炫光版（行动卡底）
LOGO = os.path.join(BASE, "..", "kanducloud-logo.webp")
OUT = BASE

# ---------- 字体（微软雅黑，找不到就列系统字体）----------
def _find(name):
    for d in (r"C:\Windows\Fonts", os.path.expanduser(r"~\AppData\Local\Microsoft\Fonts")):
        for f in _glob.glob(os.path.join(d, name)):
            if f.lower().endswith((".ttf", ".ttc", ".otf")):
                return f
    return None

def fcn(sz, bold=True):
    for n in ((["msyhbd.ttc", "msyhbd.ttf"] if bold else ["msyh.ttc", "msyh.ttf"]) + ["simhei.ttf", "simsun.ttc", "msyh.ttc", "msyhbd.ttc"]):
        p = _find(n)
        if p:
            try:
                f = ImageFont.truetype(p, sz)
                # 测试渲染
                tmp = Image.new("RGB", (10, 10))
                dd = ImageDraw.Draw(tmp)
                try:
                    dd.text((0, 0), "渲", font=f, fill=WHITE)
                    return f
                except Exception:
                    continue
            except Exception:
                pass
    print("WARN no CJK font", sz)
    return ImageFont.load_default()

def fen(sz, bold=False):
    names = ("verdanab.ttf", "verdana.ttf") if not bold else ("verdanab.ttf", "arialbd.ttf", "arial.ttf")
    for n in names + ("verdanab.ttf", "verdana.ttf", "arialbd.ttf", "arial.ttf"):
        p = _find(n)
        if p:
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return fcn(sz, bold)

# ---------- 颜色 ----------
BG = (10, 10, 13)
WHITE = (255, 255, 255)
DIM = (160, 170, 190)
BLUE = (47, 136, 255)
ORANGE = (255, 122, 61)
GREEN = (16, 185, 129)
VIOLET = (139, 92, 246)
PINK = (236, 72, 153)

W, H = 1080, 1920

def cover(canvas_img, region=None):
    """把主视觉图铺满画布（裁切居中）"""
    img = Image.open(canvas_img).convert("RGB")
    tw, th = (W, H) if region is None else region
    scale = max(tw / img.width, th / img.height)
    img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    x, y = (tw - img.width) // 2, (th - img.height) // 2
    c = Image.new("RGB", (W, H), BG)
    c.paste(img, (x, y))
    return c

def fade(c, top=0, bot=0, dark=0.92):
    d = ImageDraw.Draw(c, "RGBA")
    for i in range(top):
        d.line([(0, i), (W, i)], fill=(10, 10, 13, int(255 * (1 - i / top) * dark)))
    for i in range(bot):
        d.line([(0, H - bot + i), (W, H - bot + i)], fill=(10, 10, 13, int(255 * (i / bot) * dark)))
    return c

def txt(c, text, xy, font, fill, anchor="la"):
    d = ImageDraw.Draw(c)
    d.text(xy, text, font=font, fill=fill, anchor=anchor)

def txtc(c, text, y, font, fill):
    d = ImageDraw.Draw(c)
    d.text((W // 2, y), text, font=font, fill=fill, anchor="ma")

def logo_at(c, y, size=110):
    lg = Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)
    c.paste(lg, ((W - size) // 2, y), lg)

# =========================================================
# 卡片 01 封面：378 个大字 + 炫耀
# =========================================================
def card_01():
    c = cover(RAW1)
    fade(c, top=300, bot=560)
    d = ImageDraw.Draw(c, "RGBA")
    # 顶部 logo
    logo_at(c, 70, 100)
    # 主数字 378
    txtc(c, "378", 250, fcn(300, True), WHITE)
    txtc(c, "个渲染技能，一个仓库全装下", 570, fcn(54, True), WHITE)
    txtc(c, "cdthings-render-skills", 660, fen(34), BLUE)
    # 底部信息
    txtc(c, "图片 / 视频 / 3D / 网页动效", 1480, fcn(44, True), WHITE)
    txtc(c, "一条指令端到端出片 · 装进你的编码助手", 1550, fcn(34, False), DIM)
    txtc(c, "github.com/CDThings/cdthings-render-skills", 1750, fen(30), BLUE)
    txtc(c, "开源 · 免费 · clone 即用", 1800, fcn(26, False), DIM)
    # 角标
    d.rounded_rectangle([60, 60, 330, 118], radius=12, fill=(255, 0, 0, 255))
    d.text((95, 89), "OPEN SOURCE", font=fen(26), fill=WHITE, anchor="lm")
    c.save(os.path.join(OUT, "card_01.png"), optimize=True)
    print("card_01")

# =========================================================
# 卡片 02 一条指令：痛点 → 方案
# =========================================================
def card_02():
    c = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(c)
    logo_at(c, 64, 90)
    txtc(c, "还在一个个翻教程？", 200, fcn(72, True), WHITE)
    # 分割线
    d.line([(180, 330), (900, 330)], fill=(40, 44, 55), width=2)
    # 痛点列表
    pains = [
        ("找提示词模板？翻 10 个仓库", PINK),
        ("调 Blender 参数？查半天文档", PINK),
        ("three.js 场景搭不出来？看视频做笔记", PINK),
    ]
    y = 400
    for t, col in pains:
        d.ellipse([220, y + 18, 244, y + 42], fill=col)
        d.text((280, y), t, font=fcn(40, False), fill=(255, 170, 190))
        y += 96
    # 箭头
    txtc(c, "以上这些，全都不用", 780, fcn(44, True), (255, 80, 100))
    # 方案
    d.rounded_rectangle([140, 900, 940, 1330], radius=28, fill=(16, 24, 40, 255), outline=BLUE, width=4)
    txtc(c, "一句话，直接开工", 950, fcn(56, True), GREEN)
    sols = [
        "「给这个产品做一个 3D 爆炸图」",
        "「把这张照片做成赛博朋克海报」",
        "「用 Blender 出一段水雾场景动画」",
    ]
    y = 1060
    for s in sols:
        d.text((220, y), s, font=fcn(38, False), fill=WHITE, anchor="lm")
        y += 86
    # 底部
    txtc(c, "378 个技能全摊开 · 21 个技能组 · 4 条管线", 1440, fcn(42, True), WHITE)
    txtc(c, "DSH / WorkBuddy 双平台实测", 1520, fcn(34, False), DIM)
    txtc(c, "github.com/CDThings/cdthings-render-skills", 1780, fen(30), BLUE)
    c.save(os.path.join(OUT, "card_02.png"), optimize=True)
    print("card_02")

# =========================================================
# 卡片 03 21 组技能全摊开
# =========================================================
def card_03():
    c = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(c)
    logo_at(c, 64, 90)
    txtc(c, "21 个技能组", 190, fcn(88, True), WHITE)
    txtc(c, "全摊开，不用翻", 300, fcn(48, False), DIM)
    groups = [
        ("blender-skills", "95 个 Blender 技能"),
        ("emilio-threejs", "15 个 three.js 技能"),
        ("cloudai-threejs", "22 个 three.js 技能"),
        ("mengto-3d", "14 个 3D 场景"),
        ("mengto-web-design", "28 个网页设计"),
        ("mengto-video-editing", "视频剪辑"),
        ("mengto-procedural-film", "程序化短片"),
        ("mengto-media", "素材/数字分身"),
        ("city3d", "城市 3D 化"),
        ("awesome-3d", "3D 资源索引"),
        ("pixel2motion", "像素 logo 动效"),
        ("cdthings-*", "6 个管线方法论"),
    ]
    # 两列
    col_w = 450
    x1, x2 = 110, 560
    y = 470
    row_h = 88
    for i, (g, desc) in enumerate(groups):
        x = x1 if i % 2 == 0 else x2
        yy = y + (i // 2) * row_h
        # 色块标记
        cols = [BLUE, ORANGE, GREEN, VIOLET, PINK, (14, 165, 233)]
        d.rounded_rectangle([x, yy, x + 14, yy + 40], radius=4, fill=cols[i % len(cols)])
        d.text((x + 34, yy), g, font=fen(30), fill=WHITE, anchor="lm")
        d.text((x + 34, yy + 44), desc, font=fcn(26, False), fill=DIM, anchor="lm")
    # 底部炫耀
    d.rounded_rectangle([140, 1450, 940, 1620], radius=24, fill=(30, 20, 50, 255), outline=VIOLET, width=3)
    txtc(c, "部分组只有 UPSTREAM.md 登记", 1486, fcn(36, False), DIM)
    txtc(c, "完整技能全在 skills/groups 里", 1560, fcn(36, False), DIM)
    txtc(c, "clone 一下，全部是你的", 1780, fcn(44, True), GREEN)
    c.save(os.path.join(OUT, "card_03.png"), optimize=True)
    print("card_03")

# =========================================================
# 卡片 04 4 条管线
# =========================================================
def card_04():
    c = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(c)
    logo_at(c, 64, 90)
    txtc(c, "4 条管线", 190, fcn(88, True), WHITE)
    txtc(c, "图片 / 视频 / 3D / 网页动效", 300, fcn(44, False), DIM)
    pipes = [
        ("IMAGE", "图片管线", "出图 → 抠图 → 合成表情包/海报", BLUE),
        ("VIDEO", "视频管线", "分镜 → 出片 → 拼接成片", ORANGE),
        ("3D", "3D 管线", "建模 → 渲染 → 可交互 3D", GREEN),
        ("WEB", "网页动效", "three.js / WebGL / GSAP 动效", VIOLET),
    ]
    y = 500
    for tag, name, desc, col in pipes:
        d.rounded_rectangle([110, y, 970, y + 230], radius=24, fill=(15, 18, 26, 255))
        # 左侧色条
        d.rounded_rectangle([110, y, 134, y + 230], radius=10, fill=col)
        # tag 大标签
        d.rounded_rectangle([170, y + 40, 420, y + 100], radius=12, fill=col)
        bb = d.textbbox((0, 0), tag, font=fen(34, True))
        d.text((295 - (bb[2] - bb[0]) // 2, y + 70), tag, font=fen(34, True), fill=WHITE, anchor="mm")
        # 名字 + 描述
        d.text((470, y + 50), name, font=fcn(48, True), fill=WHITE, anchor="lm")
        d.text((470, y + 140), desc, font=fcn(32, False), fill=DIM, anchor="lm")
        y += 270
    txtc(c, "一条指令，端到端出片", 1650, fcn(56, True), WHITE)
    txtc(c, "说人话就能开工", 1740, fcn(40, False), DIM)
    c.save(os.path.join(OUT, "card_04.png"), optimize=True)
    print("card_04")

# =========================================================
# 卡片 05 行动卡：GitHub + 点赞 + 赞助
# =========================================================
def card_05():
    c = cover(RAW4)
    fade(c, top=360, bot=620)
    d = ImageDraw.Draw(c, "RGBA")
    logo_at(c, 80, 100)
    txtc(c, "觉得有用？", 280, fcn(64, True), WHITE)
    # GitHub 大按钮
    d.rounded_rectangle([140, 420, 940, 560], radius=20, fill=WHITE)
    txtc(c, "Star it:  CDThings/cdthings-render-skills", 490, fcn(38, True), (10, 10, 13))
    txtc(c, "github.com/CDThings/cdthings-render-skills", 620, fen(30), BLUE)
    # 三个行动
    acts = [
        ("点个 Star", "帮我们冲上趋势", BLUE),
        ("投个赏", "续电 · 充能量", ORANGE),
        ("clone 用", "免费 · 随便造", GREEN),
    ]
    y = 760
    for t, s, col in acts:
        d.rounded_rectangle([170, y, 910, y + 150], radius=20, fill=(15, 18, 26, 255), outline=col, width=3)
        txtc(c, t, y + 30, fcn(48, True), col)
        txtc(c, s, y + 96, fcn(30, False), DIM)
        y += 190
    # 底部
    txtc(c, "MIT + Apache 双许可 · 开源永久", 1600, fcn(34, False), DIM)
    txtc(c, "kanducloud.com", 1680, fen(30), BLUE)
    c.save(os.path.join(OUT, "card_05.png"), optimize=True)
    print("card_05")

if __name__ == "__main__":
    card_01(); card_02(); card_03(); card_04(); card_05()
    print("done: 5 cards")
