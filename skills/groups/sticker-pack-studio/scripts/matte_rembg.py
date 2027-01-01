#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rembg 本地抠图（表情包 Stage 1 默认通道）—— Agnes 一统基调下的抠图兜底。

为什么不用 AI matting：
- buddy-image-processing 的 matting 走付费通道，批量时频繁 429 限流。
- Agnes Image 2.5 虽免费但只回 RGB、不支持透明输出，不能当抠图通道。
- 本地 floodfill/欧氏距离法对奶油色（浅）主体无效（主体被误判成背景）。

rembg（本地 U2-Net / BRIA-ai 模型）是稳的选择：不依赖任何远程通道，离线跑。

依赖：rembg + onnxruntime（装进隔离 venv）。
首次运行会下载模型（bria-rmbg-2.0 约 1GB 或 isnet-general-use 约 170MB），缓存到 ~/.rembg/models/。

用法：
  python matte_rembg.py --src 生成/ --out 抠图/
      # 批量抠 生成/ 下所有 NN.png → 抠图/NN.png（1024 透明 RGBA）
  python matte_rembg.py --src 生成/ --out 抠图/ --ids 01 02 08
      # 只抠指定编号
  python matte_rembg.py --src 生成/ --out 抠图/ --model isnet-general-use
      # 换模型（isnet 更轻，rmbg-2.0 更准）

注意：抠完仍要走 Stage 2 restore_decors.py 找回被丢的漂浮装饰（汗滴/云朵/动态线等）。
"""
import os, sys, argparse, glob, re


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="底图目录（NN.png）")
    ap.add_argument("--out", required=True, help="抠图输出目录")
    ap.add_argument("--ids", nargs="*", default=None, help="只抠这些编号；缺省=全部")
    ap.add_argument("--model", default="u2net_human_seg",
                    choices=["u2net", "u2netp", "u2net_human_seg", "isnet-general-use", "isnet", "silueta",
                             "bria_rmbg", "bria_rmbg_instruct", "rmbg-1.4", "rmbg-2.0"],
                    help="rembg 模型；人/动物主体常用 u2net_human_seg / isnet-general-use")
    ap.add_argument("--alpha", type=int, default=0, help="alpha 阈值（0=全透明底；>0=裁掉低 alpha 像素）")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    ids = [str(i).zfill(2) for i in args.ids] if args.ids else None

    try:
        from rembg import remove, new_session
    except ImportError:
        print("rembg not installed. Run:\n"
              "  pip install rembg onnxruntime\n"
              "in the isolated venv ($PYTHON_EXE): Scripts/pip install rembg onnxruntime",
              file=sys.stderr)
        sys.exit(1)

    from PIL import Image

    session = new_session(args.model)
    print("model loaded:", args.model, flush=True)

    srcs = sorted(glob.glob(os.path.join(args.src, "*.png")))
    if ids:
        srcs = [s for s in srcs if os.path.splitext(os.path.basename(s))[0].zfill(2) in ids]
    if not srcs:
        print("no source images found in", args.src); sys.exit(1)

    for src in srcs:
        mid = os.path.splitext(os.path.basename(src))[0].zfill(2)
        out = os.path.join(args.out, mid + ".png")
        img = Image.open(src).convert("RGB")
        res = remove(img, session=session)
        if args.alpha > 0:
            res = res.point(lambda a: 255 if a >= args.alpha else 0, "RGBA")
        res.save(out)
        # 背景透明率（非全不透明像素占比）—— 用 numpy 统计，避开 getdata 的 4 元组坑
        import numpy as np
        a = np.asarray(res.getchannel("A"))
        trans_ratio = 1.0 - float((a == 255).sum()) / a.size
        print("[OK] %s -> %s  (transparent %.0f%%)" % (mid, os.path.basename(out), trans_ratio * 100), flush=True)

    print("=== done: %d images ===" % len(srcs))


if __name__ == "__main__":
    main()
