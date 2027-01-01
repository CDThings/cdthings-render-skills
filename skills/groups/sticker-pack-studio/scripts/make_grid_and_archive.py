# -*- coding: utf-8 -*-
"""Stage 5 — N 宫格总览图 + 成品归档。

两种总览：
  --mode grid     把 PNG/GIF 第 0 帧拼成 N 宫格（静态或"首帧"总览）
  --mode archive  把整套成品按目录结构复制到归档文件夹

用法（总览）：
  python make_grid_and_archive.py --mode grid --items sticker_240px --out 总览.png --cols 6 --rows 4
  python make_grid_and_archive.py --mode grid --items sticker_GIF --out 动态总览.jpg --cols 6 --rows 4

用法（归档）：
  python make_grid_and_archive.py --mode archive --dest 99XX_成品归档 \
      --map "01_静态表情_240px=sticker_240px" "02_动态表情_GIF=sticker_GIF" \
      "03_视频源_MP4=videos" "04_宣传图=covers_dir"

依赖：Pillow。
"""
import argparse, json, os, shutil
from PIL import Image


def cell_size(item, default=240):
    """从文件名/目录项估算边长；GIF/PNG 取实际尺寸。"""
    try:
        with Image.open(item) as im:
            return im.size
    except Exception:
        return (default, default)


def pick_files(items_dir, exts):
    files = [f for f in os.listdir(items_dir)
             if any(f.lower().endswith(e) for e in exts)]
    # 编号排序（01_ 02_ ... 或 1 2 ...）
    def key(f):
        head = f.split("_")[0].split(".")[0]
        return (0, int(head)) if head.isdigit() else (1, head)
    return sorted(files, key=key)


def mode_grid(items_dir, out, cols, rows, cell, exts, jpg_quality):
    files = pick_files(items_dir, exts)
    if not files:
        print(f"无 {exts} 文件于 {items_dir}"); return None
    canvas = cell
    grid = Image.new("RGB", (cols * canvas, rows * canvas), (255, 255, 255))
    for i, f in enumerate(files):
        if i >= cols * rows:
            break
        p = os.path.join(items_dir, f)
        im = Image.open(p).convert("RGB")
        im = im.resize((canvas, canvas), Image.LANCZOS)
        grid.paste(im, ((i % cols) * canvas, (i // cols) * canvas))
    out = os.path.abspath(out)
    if out.lower().endswith((".jpg", ".jpeg")):
        grid.save(out, quality=jpg_quality, optimize=True)
    else:
        grid.save(out, "PNG", optimize=True)
    print(f"总览 {out} {os.path.getsize(out)//1024}KB ({len(files)}格)")
    return out


def mode_archive(dest, maps):
    """maps: [{dir: 归档子目录, src: 源目录 或 None}] 复制；None=空占位。"""
    os.makedirs(dest, exist_ok=True)
    total = 0
    for m in maps:
        sub = os.path.join(dest, m["dir"])
        os.makedirs(sub, exist_ok=True)
        src = m.get("src")
        cnt = 0
        if src and os.path.isdir(src):
            for f in os.listdir(src):
                if os.path.isfile(os.path.join(src, f)):
                    shutil.copy2(os.path.join(src, f), os.path.join(sub, f))
                    cnt += 1
        print(f"  {m['dir']}: {cnt} 文件")
        total += cnt
    print(f"归档完成 {dest} 共{total}文件")
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["grid", "archive"], required=True)
    ap.add_argument("--items", help="grid 模式：素材目录")
    ap.add_argument("--out", help="grid 模式：总览输出")
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--rows", type=int, default=4)
    ap.add_argument("--cell", type=int, default=240)
    ap.add_argument("--exts", default=".png,.jpg,.jpeg,.gif")
    ap.add_argument("--quality", type=int, default=88)
    ap.add_argument("--dest", help="archive 模式：归档根目录")
    ap.add_argument("--map", action="append", default=[],
                    help='archive: 形如 "子目录=源目录"，可多次')
    a = ap.parse_args()

    if a.mode == "grid":
        exts = [e for e in a.exts.split(",") if e]
        mode_grid(a.items, a.out, a.cols, a.rows, a.cell, exts, a.quality)
    else:
        maps = []
        for m in a.map:
            if "=" in m:
                d, s = m.split("=", 1)
                maps.append({"dir": d, "src": s if s else None})
            else:
                maps.append({"dir": m, "src": None})
        mode_archive(a.dest, maps)


if __name__ == "__main__":
    main()
