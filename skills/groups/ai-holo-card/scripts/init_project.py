#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""卡片项目初始化 —— 按引擎写入 card-config.json 并准备目录。

一条命令铺好项目骨架，省掉手抄 JSON：

  python init_project.py --project <dir> --engine rui \
      --title "99" --subtitle "奶狗传说" --technique "仰头狂笑" \
      --tagline "SSR · 全息典藏" --edition "001 / 001"

  python init_project.py --project <dir> --engine lenticular ...
  python init_project.py --project <dir> --engine holo3d ...

引擎决定配置结构：
  rui          分层全息（subject/background/lineart/text/effects 五个图层 + 视差参数）
  lenticular   光栅双图（image_a/image_b + 角度模型参数）
  holo3d       POM 浮雕（前端直出，不走 Blender）
"""
import os, sys, json, argparse
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent

CONFIGS = {
    "rui": {
        "title": "角色名",
        "subtitle": "角色称号",
        "technique": "招式名称",
        "tagline": "招式说明",
        "edition": "001 / 001",
        "collection": "个人全息典藏",
        "description": "关于这张卡的一句话。",
        "assets": {
            "model": "./assets/card.glb",
            "subject": "./assets/subject.png",
            "background": "./assets/background.png",
            "text": "./assets/text.png",
            "lineart": "./assets/lineart.png",
            "effects": "./assets/effects.png",
        },
        "parameters": {
            "subjectScale": 1.25,
            "subjectDepth": 0.4,
            "backgroundDepth": -0.25,
            "effectsScale": 1,
            "effectsDepth": 0.5,
            "foil": 0.65,
        },
        "safeArea": {"scale": 1.12, "offset": [-0.06, -0.085]},
    },
    "lenticular": {
        "title": "角色名",
        "subtitle": "角色称号",
        "technique": "招式名称",
        "tagline": "招式说明",
        "edition": "001 / 001",
        "collection": "个人全息典藏",
        "description": "关于这张卡的一句话。",
        "assets": {
            "model": "./assets/card.glb",
            "imageA": "./assets/image_a.png",
            "imageB": "./assets/image_b.png",
            "text": "./assets/text.png",
        },
        "parameters": {
            "foil": 0.7,
            "lenticular": {
                "angleStep": 0.055,
                "depth": 0.42,
                "ridgeCount": 46,
            },
        },
        "safeArea": {"scale": 1.12, "offset": [-0.06, -0.085]},
    },
    "holo3d": {
        "title": "角色名",
        "subtitle": "角色称号",
        "technique": "招式名称",
        "tagline": "招式说明",
        "edition": "001 / 001",
        "collection": "个人全息典藏",
        "description": "关于这张卡的一句话。",
        "assets": {"image": "./assets/subject_full.png"},
        "parameters": {
            "foil": 0.65,
            "relief": 0.55,
            "chrome": 0.4,
            "sparkle": 0.5,
        },
    },
}

TEXT_KEYS = ["title", "subtitle", "technique", "tagline", "edition", "collection", "description", "rarity", "footer"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--engine", choices=list(CONFIGS.keys()), default="rui")
    ap.add_argument("--title")
    ap.add_argument("--subtitle")
    ap.add_argument("--technique")
    ap.add_argument("--tagline")
    ap.add_argument("--edition")
    ap.add_argument("--collection")
    ap.add_argument("--description")
    ap.add_argument("--rarity", default="SSR")
    ap.add_argument("--footer", default="HOLOGRAPHIC")
    ap.add_argument("--force", action="store_true", help="覆盖已有配置")
    args = ap.parse_args()

    proj = Path(args.project).resolve()
    assets = proj / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    (proj / "renders").mkdir(exist_ok=True)

    cfg = json.loads(json.dumps(CONFIGS[args.engine]))
    for k in TEXT_KEYS:
        v = getattr(args, k, None)
        if v:
            cfg[k] = v

    cfg_path = proj / "card-config.json"
    if cfg_path.exists() and not args.force:
        print("[skip] %s exists (use --force to overwrite)" % cfg_path)
    else:
        cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        print("[OK] wrote %s (engine=%s)" % (cfg_path, args.engine))

    # 本地 .env 模板（不放密钥，只放占位说明）
    env_path = proj / ".env"
    if not env_path.exists():
        env_path.write_text(
            "# Agnes Image 2.5 密钥：填入后 agnes_gen.py 自动读取\n"
            "# 也可改用系统环境变量 AGNES_API_KEY\n"
            "AGNES_API_KEY=\n", encoding="utf-8")
        print("[OK] wrote %s (add your key)" % env_path)

    print("=== done ===")
    print("Next:")
    print("  1) 出图:  python %s --mode layer --out %s/assets/background.png --prompt \"...\"" % (
        (SKILL / "scripts" / "agnes_gen.py").as_posix(), proj.as_posix()))
    print("  2) 图层:  python %s layers --project %s --text --effects" % (
        (SKILL / "scripts" / "build_layers.py").as_posix(), proj.as_posix()))


if __name__ == "__main__":
    main()
