---
name: ai-holo-card
description: 生成 3D 镭射全息收藏卡 / 闪卡 / 光栅双形态卡 / POM 浮雕卡。整合三个开源引擎（RuiC-card-skill 分层全息、holo-card-studio 镭射+光栅双路线、holo3D-card POM 浮雕）并用用户自有 Agnes Image 2.5 出图层，不耗 WorkBuddy 积分。触发词：镭射卡、闪卡、全息卡、光栅卡、一念神魔、双形态卡、双图卡、3D 卡牌、收藏卡、卡牌网页、可翻面卡牌、卡牌浮雕、镭射烫金、像素 logo 动效、card.blend、Blender 卡牌、Three.js 卡牌。
agent_created: true
---

# AI Holo Card — 3D 镭射全息卡生产线

把「一个角色/一张图」变成可交互的 3D 全息收藏卡网页（拖拽翻面、视差、镭射流光、烫金）。
出图走用户自有 Agnes Image 2.5，**不消耗 WorkBuddy 积分**。

## 第一步：选引擎（不可跳过）

三个引擎能力不同，选错会返工。**先确认用户要哪种形态，再动手。**

| 引擎 | 形态 | 图层 | 特效 | 何时选 |
|---|---|---|---|---|
| **rui** | 分层全息 | subject/background/lineart/text/effects | 视差 + 镭射 + 墨线辉光 + 星光 | **默认**。要角色立绘 + 背景分层视差 |
| **lenticular** | 光栅双图 | image_a/image_b + text | 视角切换整张卡换图 | 用户说「光栅」「翻转」「双图」「双形态」「一念神魔」→ **自动走这条** |
| **holo3d** | POM 浮雕 | 单图 + 高度图 | 14 步光线步进浮雕 + 色散 | 要真实浮雕起伏、纯前端不装 Blender |

**双图不等于左右分半**。lenticular 是两张完整插画 A/B，看角度整卡换图；把一张图切成左右两半是错的。

## 第二步：出图（Agnes Image 2.5）

统一通道 `scripts/agnes_gen.py`，密钥从 `AGNES_API_KEY` 环境变量或项目 `.env` 读，**绝不写进源码**。

```bash
# 背景（文生图）
python scripts/agnes_gen.py --mode layer --out <proj>/assets/background.png \
    --prompt "..." --size 2K --ratio 2:3

# 主体（以锚点做图生图，保角色一致）
python scripts/agnes_gen.py --mode layer --out <proj>/assets/subject_full.png \
    --prompt "..." --ref <anchor>.png --size 2K --ratio 2:3

# A/B 双形态：B 以 A 为参考做编辑，锁身份与构图（lenticular 必用）
python scripts/agnes_gen.py --mode pair --project <proj> \
    --prompt-a "..." --prompt-b "..." --size 2K --ratio 2:3
```

**三层出图约定**（rui 路线）：
- `background.png` — 环境，中央 70% 必须**安静、低对比**，否则主体压不出来
- `subject_full.png` — 角色+道具，构图偏下，上方留 15% 给卡面标题
- `effects` — 本地生成，不要出图

风格默认：**高饱和鲜艳**，拒绝灰度/复古/莫兰迪；均匀柔和正面光、高调明亮、无暗角、无四角压黑、无浓重投影。
（这是用户明确否决过的方向——初版「阴影太多、色彩不够鲜艳、压抑」。）

## 第三步：图层构建（本地，零出图）

```bash
# rembg 抠主体（奶油色/浅毛必须用这个，不能用 floodfill）
python scripts/build_layers.py matte --src <proj>/assets/subject_full.png \
    --out <proj>/assets/subject.png

# 线稿 + 文字 + 特效层
python scripts/build_layers.py layers --project <proj> --text --effects
```

rembg 环境（系统 python 没装）：
```
$PYTHON_EXE（环境变量指向本机 python；隔离 venv 用 Scripts/python.exe，注意 Windows 是 `Scripts` 不是 `bin`）
```

## 第四步：建卡

```bash
# rui 引擎（Blender + Three.js）
python engines/rui/scripts/run_pipeline.py --project <proj>

# lenticular 引擎（先规整 A/B，再建卡）
python engines/holo-card-studio/scripts/lenticular/prepare_pair.py --project <proj> \
    --a <proj>/assets/image_a.png --b <proj>/assets/image_b.png
python engines/holo-card-studio/scripts/lenticular/run_pipeline.py --project <proj>
```

产物：`card.blend`（可编辑）、`renders/hero.png`、`web/assets/card.glb`、Three.js 查看器。

## 第五步：验收

```bash
node engines/rui/scripts/verify_web.mjs <proj>
```
无头 Chromium 跑全套交互（拖拽/翻面/缩放/键盘/每个滑块/截图下载/390px 视口/降低动效），写 `<proj>/verification/report.json`。
**全绿不等于好看** —— 报告只证明控件能用，必须自己开页面看渲染，看正反两面和图层。

预览：`node <proj>/web/server.mjs` → http://127.0.0.1:4173

## 六个必须记住的坑

1. **effects 层不能缺**。缺文件时验收脚本读不到 uniform 会误报「画布不一致」。`build_layers.py layers --effects` 补上。
2. **lineart 必须从主体 alpha 派生**，不能另出图。重新生成的姿势会漂，发光轮廓贴错位置。
3. **text 层必须真 RGBA 透明**，且既有可见像素又有透明像素（全透明或全不透明都会被 validate 卡住）。
4. **中文用 msyhbd.ttc**，`✦` 是豆腐块 → 用手绘 polygon 菱形。
5. **Blender 首次运行会自动下载** 4.5.15 便携版（约 300MB，带 SHA-256 校验）到 `<proj>/tools/`。已在其他项目下过可复制，省时间。
6. **Agnes 通道阻塞会退避重试**（429/503/402），不是失败。别中途打断。

## 参考文档

- [references/engines.md](references/engines.md) — 三引擎详细差异、参数调优、成品对照
- [references/art-direction.md](references/art-direction.md) — Agnes 提示词配方（分层/A-B/背景）
- [references/verification.md](references/verification.md) — 验收清单与常见失败原因
- [references/pipeline.md](references/pipeline.md) — 完整工作流脚本（含批量出卡）

## 附带能力

- **像素 logo 动效** → 用 `pixel2motion-skill`（已装用户级）：像素 logo → 平滑 SVG → 品牌动效 HTML + GIF + motion QA 证据。
- **3D 模型生成** → 用 `buddy-multimodal-generation`。
- **通用图像处理**（抠图/修复/美颜）→ 用 `buddy-image-processing`。

## 版权

三个引擎均为 MIT，许可证副本在 `engines/licenses/`。出图内容与生成的卡牌归用户所有；
生成物**不要**打包回技能目录（技能包里只应有代码与模板）。
