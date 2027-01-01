#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地图层构建 —— 把一张出图拆成引擎需要的图层，零出图。

三条能力：
  matte   主体抠图（rembg 本地 U2-Net，不远程、不耗额度）
  layers  线稿层 + 文字层 + 特效层（纯 Pillow）
  split   A/B 双帧各自的线稿层（光栅路线用）

关键约束（踩过的坑）：
- **奶油色/浅色毛发必须用 rembg，不能用 floodfill / 白底抠图**。
  小白（奶白萨摩耶）这类主体和白底对比度极低，floodfill 会连毛发缝隙一起灌掉。
- **lineart 必须从 subject 本身派生**（同一张图的 alpha 轮廓），
  绝不能另起一次文生图去画线稿 —— 重新生成的姿势会漂，发光轮廓会贴错位置。
- **text.png 必须是真 RGBA 透明**，且既有可见像素又有透明像素
  （引擎的 validate_assets 会卡「全透明」和「全不透明」两种情况）。
- **effects 层不能全透明**，但也不能满幅；做成稀疏金色粒子最稳。
- 中文用 msyhbd.ttc；「✦」这类符号在 msyhbd 里是豆腐块，
  用手绘 polygon 菱形替代，不要依赖字体里的符号字形。

依赖：Pillow、numpy、rembg（rembg 只在 matte 子命令需要）。
rembg 环境：用 $PYTHON_EXE 环境变量指向装有 rembg 的 python（隔离 venv 用 Scripts/python.exe；Windows 是 Scripts 不是 bin）。
"""
import os, sys, json, argparse
from pathlib import Path

FONT_CANDIDATES = [
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/Noto Sans SC Bold (TrueType).otf",
    "C:/Windows/Fonts/simhei.ttf",
]


def pick_font():
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return f
    raise RuntimeError("no CJK font found; tried: " + ", ".join(FONT_CANDIDATES))


def canvas_size(assets_dir):
    """以 background.png 的尺寸为画布基准；没有就退回任意一层。"""
    from PIL import Image
    for name in ("background.png", "image_a.png", "subject_full.png", "subject.png"):
        p = Path(assets_dir) / name
        if p.exists():
            with Image.open(p) as im:
                return im.size
    raise FileNotFoundError("no canvas reference image in " + str(assets_dir))


# ---------------------------------------------------------------- matte
def cmd_matte(args):
    from PIL import Image
    try:
        from rembg import remove, new_session
    except ImportError:
        hint = os.environ.get("PYTHON_EXE", "python")
        print("rembg not installed. Run with the venv that has rembg:\n"
              "  " + hint + " " + sys.argv[0] + " matte ... "
              "(set $PYTHON_EXE to your isolated venv python; Windows uses Scripts/ not bin/)", file=sys.stderr)
        sys.exit(1)
    import numpy as np

    src = Path(args.src)
    out = Path(args.out)
    if not src.exists():
        print("source missing: " + str(src), file=sys.stderr)
        sys.exit(1)
    out.parent.mkdir(parents=True, exist_ok=True)
    session = new_session(args.model)
    print("model loaded: " + args.model, flush=True)
    img = Image.open(src).convert("RGB")
    res = remove(img, session=session)
    res.save(out)
    a = np.asarray(res.getchannel("A"))
    trans = 1.0 - float((a == 255).sum()) / a.size
    print("[OK] %s -> %s (transparent %.0f%%)" % (src.name, out.name, trans * 100), flush=True)


# ---------------------------------------------------------------- lineart
def derive_lineart(subject_rgba, size, out_path, glow=True):
    """从主体 alpha 派生线稿层：白底 + 深色轮廓（+ 外发光环）。"""
    from PIL import Image, ImageFilter
    import numpy as np

    subj = subject_rgba.convert("RGBA").resize(size, Image.LANCZOS)
    silhouette = subj.getchannel("A").point(lambda a: 255 if a > 128 else 0)
    lineart = Image.new("L", size, 255)
    lineart.paste(0, (0, 0), silhouette)
    if glow:
        try:
            ring = silhouette.filter(ImageFilter.MaxFilter(7)).point(lambda p: 40 if p > 0 else 0)
            a = np.asarray(lineart).copy()
            a = np.minimum(a, 255 - np.asarray(ring))
            lineart = Image.fromarray(a.astype("uint8"))
        except Exception:
            pass
    lineart.save(out_path)
    print("[OK] %s %dx%d (contour on white)" % (Path(out_path).name, size[0], size[1]), flush=True)


# ---------------------------------------------------------------- text layer
def build_text_layer(size, cfg, out_path):
    """卡面文字与边框（透明底）。内容全部取自 card-config.json。"""
    from PIL import Image, ImageDraw, ImageFont

    W, H = size
    font_path = pick_font()
    sx, sy = W / 1024.0, H / 1536.0
    gold = (244, 208, 135, 255)
    cream = (255, 241, 206, 255)
    stroke = (16, 21, 27, 220)

    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def font_for(px):
        return ImageFont.truetype(font_path, max(8, round(px * sy)))

    def draw_text(x, y, value, size_px, anchor="la", fill=cream, max_width=850):
        if not value:
            return
        f = font_for(size_px)
        while d.textbbox((0, 0), value, font=f)[2] > max_width * sx and f.size > 12:
            f = font_for(f.size - 1)
        d.text((x * sx, y * sy), value, font=f, fill=fill, anchor=anchor,
               stroke_width=max(1, round(sx)), stroke_fill=stroke)

    def gold_line(y):
        d.line((70 * sx, y * sy, 954 * sx, y * sy), fill=gold, width=max(1, round(2 * sx)))

    # 边框（画在 text 层 → 查看器不视差，天然钉死在卡边）
    pad = 28 * sx
    d.rounded_rectangle((pad, pad, W - pad, H - pad), radius=40 * sx,
                        outline=(244, 208, 135, 200), width=max(1, round(4 * sx)))

    # 顶部：稀有度标签靠右，副标题靠左避让
    rarity = cfg.get("rarity", "SSR")
    if rarity:
        tag_w, tag_h = 130 * sx, 48 * sy
        tag_x, tag_y = W - 40 * sx - tag_w, 34 * sy
        d.rounded_rectangle((tag_x, tag_y, tag_x + tag_w, tag_y + tag_h),
                            radius=22 * sx, fill=(244, 100, 80, 235))
        draw_text(tag_x + tag_w / 2, tag_y + tag_h / 2, rarity, 26, anchor="mm", fill=(255, 245, 230, 255))
    draw_text(64, 44, cfg.get("subtitle", ""), 26, fill=gold)

    # 主标题
    draw_text(64, 130, cfg.get("title", ""), 96, fill=cream, max_width=875)
    draw_text(64, 250, cfg.get("collection", ""), 22, fill=gold)
    gold_line(300)

    # 装饰菱形（手绘 polygon，避免 ✦ 豆腐块）
    for cx in (820, 860, 900):
        cxp, cyp, r = cx * sx, 310 * sy, 12 * sx
        d.polygon([(cxp, cyp - r), (cxp + r, cyp), (cxp, cyp + r), (cxp - r, cyp)], fill=gold)

    # 底部：招式 + 口号 + 版本号
    gold_line(H - 250 * sy)
    draw_text(512, H - 235 * sy, cfg.get("tagline", ""), 28, anchor="ma", fill=gold)
    draw_text(512, H - 185 * sy, cfg.get("technique", ""), 64, anchor="ma", fill=cream)
    draw_text(64, H - 110 * sy, cfg.get("edition", "001 / 001"), 22, fill=gold)
    draw_text(W - 64, H - 110 * sy, cfg.get("footer", "HOLOGRAPHIC"), 20, anchor="ra", fill=gold, max_width=380)

    im.save(out_path)
    print("[OK] %s %dx%d" % (Path(out_path).name, W, H), flush=True)


# ---------------------------------------------------------------- effects layer
def build_effects_layer(size, out_path, count=90, seed=7):
    """稀疏金色粒子特效层：既有可见像素又有透明像素。"""
    from PIL import Image, ImageDraw
    import random

    W, H = size
    rnd = random.Random(seed)
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(count):
        x = rnd.uniform(0.04, 0.96) * W
        y = rnd.uniform(0.04, 0.96) * H
        r = rnd.uniform(2, 9) * (W / 1024.0)
        a = rnd.randint(90, 235)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 228, 150, a))
    im.save(out_path)
    print("[OK] %s %dx%d (%d particles)" % (Path(out_path).name, W, H, count), flush=True)


# ---------------------------------------------------------------- layers
def cmd_layers(args):
    proj = Path(args.project).resolve()
    assets = proj / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    cfg_path = proj / "card-config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig")) if cfg_path.exists() else {}

    size = canvas_size(assets)

    subject = assets / "subject.png"
    if not subject.exists():
        subject = assets / "subject_full.png"
    if subject.exists():
        from PIL import Image
        with Image.open(subject) as im:
            derive_lineart(im.convert("RGBA"), size, assets / "lineart.png")
    else:
        print("[warn] no subject found; lineart.png skipped")

    if args.text:
        build_text_layer(size, cfg, assets / "text.png")
    if args.effects:
        build_effects_layer(size, assets / "effects.png")
    print("=== done ===")


def cmd_split(args):
    """A/B 双帧各自派生线稿（光栅路线）。"""
    from PIL import Image
    proj = Path(args.project).resolve()
    assets = proj / "assets"
    size = canvas_size(assets)
    for state in ("a", "b"):
        p = assets / ("image_%s.png" % state)
        if not p.exists():
            print("[skip] image_%s.png missing" % state)
            continue
        with Image.open(p) as im:
            derive_lineart(im.convert("RGBA"), size, assets / ("line_%s.png" % state))


def main():
    ap = argparse.ArgumentParser(description="ai-holo-card 本地图层构建")
    sub = ap.add_subparsers(dest="cmd", required=True)

    m = sub.add_parser("matte", help="rembg 抠主体")
    m.add_argument("--src", required=True)
    m.add_argument("--out", required=True)
    m.add_argument("--model", default="u2net_human_seg")
    m.set_defaults(func=cmd_matte)

    l = sub.add_parser("layers", help="生成线稿/文字/特效层")
    l.add_argument("--project", required=True)
    l.add_argument("--text", action="store_true", help="生成 text.png")
    l.add_argument("--effects", action="store_true", help="生成 effects.png")
    l.set_defaults(func=cmd_layers)

    s = sub.add_parser("split", help="A/B 双帧线稿")
    s.add_argument("--project", required=True)
    s.set_defaults(func=cmd_split)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
