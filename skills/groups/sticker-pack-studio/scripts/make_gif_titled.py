# -*- coding: utf-8 -*-
"""Stage 4 — 视频 → 带标题、无重影的循环 GIF（白底，<500KB）。

重影根因（务必避免）：叠标题后若沿用"第一帧调色板"逐帧 save，帧间调色板
不一致 → 播放时前一帧像素残留成重影。
正确做法：ffmpeg 导出"白底全帧 RGB"（tile 拼一张）→ Pillow 拆帧叠标题 →
所有帧一次性统计【全局】调色板 → 每帧映射同一调色板 → P 模式保存。

体积控制：调色板色数自适应 128→96→64（超 480KB 降一档），压进 500KB。

输入：
  --src <mp4目录>   NN.mp4（任意时长，自动裁 --trim 秒）
  --themes <json>   [{id,label,lines[],cap}]（与 compose_static 同一份）
输出：
  <out目录>/NN_名称.gif

依赖：Pillow + ffmpeg（需在 PATH，或设 FFMPEG 环境变量）。

用法：
  python make_gif_titled.py --src videos --out gifs --themes themes.json --ids 01 02 ...
"""
import argparse, json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

# 默认配置（按项目改；也可用环境变量覆盖）
C = {
    "CANVAS": int(os.environ.get("STK_CANVAS", "240")),
    "TEXT_MAX_W": int(os.environ.get("STK_TEXT_MAX_W", "220")),
    "TEXT_AREA_H": int(os.environ.get("STK_TEXT_AREA_H", "56")),
    "TEXT_Y": int(os.environ.get("STK_TEXT_Y", "6")),
    "FONT_PATH": os.environ.get("STK_FONT", r"C:\Windows\Fonts\msyhbd.ttc"),
    "FONT_COLOR": tuple(int(x) for x in os.environ.get("STK_FONT_COLOR", "55,70,100").split(",")),
    "STROKE_COLOR": (255, 255, 255),
    "TRIM": float(os.environ.get("STK_GIF_TRIM", "2.5")),   # 视频裁剪秒数
    "FPS": int(os.environ.get("STK_GIF_FPS", "10")),
    "TARGET_KB": int(os.environ.get("STK_GIF_MAX_KB", "480")),
}
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")


def fit_font(draw, text, max_w, cap, fp):
    lo = 14 if cap <= 22 else 20
    for size in range(cap, lo, -1):
        try:
            font = ImageFont.truetype(fp, size)
        except OSError:
            return lo, ImageFont.load_default()
        bbox = draw.textbbox((0, 0), text, font=font, stroke_width=3)
        if bbox[2] - bbox[0] <= max_w:
            return size, font
    return lo, ImageFont.truetype(fp, lo)


def draw_title(img, lines, cap):
    draw = ImageDraw.Draw(img)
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
            draw.text((tx, ty), ln, font=font, fill=C["FONT_COLOR"],
                      stroke_width=3, stroke_fill=C["STROKE_COLOR"])
    return img


def convert_one(n, label, lines, cap, src_dir, out_dir, tmp):
    src = os.path.join(src_dir, f"{n}.mp4")
    if not os.path.exists(src):
        print(f"  [skip] {n}: 无 mp4"); return None
    out_path = os.path.join(out_dir, f"{n}_{label}.gif")
    nframes = int(round(C["TRIM"] * C["FPS"]))
    CN = C["CANVAS"]

    # 1) ffmpeg：白底 + 缩 CANVAS + fps + 纵向 tile 拼一张 RGB
    r = subprocess.run([FFMPEG, "-y", "-v", "error",
        "-f", "lavfi", "-i", f"color=c=white:s={CN}x{CN}:r={C['FPS']}:d={C['TRIM']}",
        "-i", src, "-t", str(C["TRIM"]),
        "-filter_complex",
        f"[1:v]scale={CN}:{CN}:flags=lanczos:force_original_aspect_ratio=decrease,"
        f"pad={CN}:{CN}:(ow-iw)/2:(oh-ih)/2:color=white[dog];"
        f"[0:v][dog]overlay=0:0,fps={C['FPS']}[bg];"
        f"[bg]tile=1x{nframes}",
        "-frames:v", "1", tmp], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  {n}: ffmpeg ERROR\n{r.stderr[:400]}"); return None

    # 2) 拆帧 + 叠标题（无标题模式：TEXT_AREA_H=0 时不画文字，如 99恐怖屋）
    big = Image.open(tmp).convert("RGB")
    if C["TEXT_AREA_H"] > 0:
        frames = [draw_title(big.crop((0, i*CN, CN, (i+1)*CN)), lines, cap)
                  for i in range(nframes)]
    else:
        frames = [big.crop((0, i*CN, CN, (i+1)*CN)) for i in range(nframes)]
    os.remove(tmp)

    # 3) 全局调色板（关键，避免重影）
    strip = Image.new("RGB", (CN, CN * nframes))
    for i, f in enumerate(frames):
        strip.paste(f, (0, i * CN))

    # 4) 自适应降色压体积
    last = None
    for colors in (128, 96, 64, 48, 32):
        palette_img = strip.quantize(colors=colors, method=Image.MEDIANCUT)
        out_frames = [f.quantize(palette=palette_img, dither=Image.Dither.NONE) for f in frames]
        out_frames[0].save(out_path, save_all=True, append_images=out_frames[1:],
                           duration=int(1000 // C["FPS"]), loop=0, optimize=True, disposal=2)
        kb = os.path.getsize(out_path) / 1024
        last = (colors, kb)
        if kb <= C["TARGET_KB"]:
            print(f"  {n}_{label}.gif: {nframes}帧 {colors}色 {kb:.0f}KB"); return out_path
    print(f"  {n}_{label}.gif: {last[1]:.0f}KB（超目标，用最末档 {last[0]}色）")
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--themes", required=True, help="themes.json（含 id/label/lines/cap）")
    ap.add_argument("--ids", nargs="*")
    a = ap.parse_args()
    themes = json.loads(open(a.themes, encoding="utf-8").read())
    by_id = {t["id"]: t for t in themes}
    ids = a.ids or [t["id"] for t in themes]
    os.makedirs(a.out, exist_ok=True)
    tmp = os.path.join(a.out, "_tmp_tile.png")
    for n in ids:
        t = by_id.get(n, {"id": n, "label": n, "lines": [n], "cap": 34})
        convert_one(n, t.get("label", n), t.get("lines", [n]), t.get("cap", 34),
                    a.src, a.out, tmp)
    print("done")


import json
if __name__ == "__main__":
    main()
