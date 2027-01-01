# -*- coding: utf-8 -*-
"""Stage 2 — 找回 AI 抠图丢失的漂浮装饰元素。

AI matting 常常只保留主体、丢掉"省略号/问号/汗滴/怒气符/动态线/云朵"等
漂浮装饰。本脚本用连通域比对：把原图中"明显非白"且不在抠图前景内的
较小暗色连通域，按原图像素贴回。

输入：
  --orig <dir>   原图目录（NN.png，白底 1024）
  --matte <dir>  抠图结果目录（NN.png，透明底）
输出：
  <orig同目录>/restored/NN.png   修复后的透明主体
  （可选 --prev <dir> 输出棋盘格质检预览）

原理/阈值可用环境变量覆盖（见下方 ENV 区），默认值已在小白项目中调优。

依赖：numpy, scipy, Pillow。
  pip install numpy scipy pillow
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

# 默认阈值（小白项目调优）
ENV_DEFAULTS = {
    "DIFF_BG": 22,        # 原图与纯白的最小差异（>此值判为前景）
    "DIFF_DARK": 70,      # 连通域内必须存在"足够非白"的像素
    "MAX_AREA": 60000,    # 装饰最大面积（排除整只主体被误判）
    "EDGE_DILATE": 5,     # 主体边缘扩边（忽略毛边光晕）
}


def checker(w, h, cell=14):
    bg = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(bg)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 0:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(214, 214, 214))
    return bg


def env(name, cast=int):
    v = os.environ.get(name)
    return cast(v) if v else None


def run(orig_dir, matte_dir, out_dir, prev_dir=None):
    th = dict(ENV_DEFAULTS)
    for k in th:
        v = env(k)
        if v:
            th[k] = v
    files = sorted(f for f in os.listdir(orig_dir) if f.lower().endswith(".png"))
    os.makedirs(out_dir, exist_ok=True)
    for name in files:
        stem = os.path.splitext(name)[0]
        orig = Image.open(os.path.join(orig_dir, name)).convert("RGB")
        mp = os.path.join(matte_dir, name)
        if not os.path.exists(mp):
            print(f"  [skip] {stem}: 无抠图 {name}")
            continue
        mat = Image.open(mp).convert("RGBA")
        a = np.asarray(orig, dtype=np.int16)
        m = np.array(np.asarray(mat), copy=True)

        dist_white = 255 - a.min(axis=2)          # 越大越"非白"
        orig_fg = dist_white > th["DIFF_BG"]
        matte_fg = m[:, :, 3] > 100
        matte_dil = ndimage.binary_dilation(matte_fg, iterations=th["EDGE_DILATE"])
        lost = orig_fg & ~matte_dil

        labels, n = ndimage.label(lost)
        restored = 0
        if n:
            max_dist = ndimage.maximum(dist_white, labels, range(1, n + 1))
            sizes = ndimage.sum(lost, labels, range(1, n + 1))
            for idx in range(1, n + 1):
                if sizes[idx - 1] > th["MAX_AREA"]:
                    continue
                if max_dist[idx - 1] < th["DIFF_DARK"]:
                    continue
                comp = labels == idx
                comp_d = ndimage.binary_dilation(comp, iterations=1)
                alpha = np.clip(ndimage.gaussian_filter(comp_d.astype(np.float32), 1.0), 0, 1)
                m[:, :, 0] = np.where(alpha > 0, a[:, :, 0], m[:, :, 0])
                m[:, :, 1] = np.where(alpha > 0, a[:, :, 1], m[:, :, 1])
                m[:, :, 2] = np.where(alpha > 0, a[:, :, 2], m[:, :, 2])
                m[:, :, 3] = np.maximum(m[:, :, 3], (alpha * 255).astype(np.uint8))
                restored += 1

        out = Image.fromarray(m, "RGBA")
        out.save(os.path.join(out_dir, name), "PNG", optimize=True)
        if prev_dir:
            os.makedirs(prev_dir, exist_ok=True)
            w, h = out.size
            prev = checker(max(w, h), max(w, h))
            t = out.copy(); t.thumbnail((max(w, h) - 20, max(w, h) - 20), Image.LANCZOS)
            prev.paste(t, ((prev.width - t.width)//2, (prev.height - t.height)//2), t)
            prev.save(os.path.join(prev_dir, f"prev_{stem}.png"))
        print(f"  {stem}: restored={restored} bbox={out.getbbox()}")
    print(f"done: {out_dir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig", required=True, help="原图目录")
    ap.add_argument("--matte", required=True, help="抠图结果目录")
    ap.add_argument("--out", required=True, help="修复输出目录")
    ap.add_argument("--prev", help="棋盘格质检预览输出目录（可选）")
    a = ap.parse_args()
    print(f"装饰找回 | 阈值 DIFF_BG/DRK/AREA/DILATE = "
          f"{env('DIFF_BG') or ENV_DEFAULTS['DIFF_BG']}/"
          f"{env('DIFF_DARK') or ENV_DEFAULTS['DIFF_DARK']}/"
          f"{env('MAX_AREA') or ENV_DEFAULTS['MAX_AREA']}/"
          f"{env('EDGE_DILATE') or ENV_DEFAULTS['EDGE_DILATE']}")
    run(a.orig, a.matte, a.out, a.prev)
