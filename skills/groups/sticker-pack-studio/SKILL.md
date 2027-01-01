---
name: sticker-pack-studio
description: 生成一套角色表情包（sticker pack）的端到端工作流：从 AIGC 角色底图到 240×240 带标题静态 PNG、循环 GIF、N 宫格总览与归档。当用户要求做表情包/emoji pack/角色贴纸、把静态图批量动态化成循环 GIF、给角色图统一加中文标题、或要"一套 N 张统一风格表情"时使用。默认全部走用户自有 Agnes 系列模型（Image 2.5 出图 + Video 2.5 出视频）+ 本地 rembg 抠图，不耗 WorkBuddy 自带额度。
agent_created: true
---

# Sticker Pack Studio（表情包工坊）

把"一套 N 张统一风格的角色表情包"从角色底图做成可交付成品的可复用管线。
产出：统一标题的静态 PNG（透明底 240×240）、带标题无重影循环 GIF、N 宫格总览、归档目录。

## 基调：全程走 Agnes，不耗 WorkBuddy 自带额度（强制）

用户的 Agnes 系列模型（Image 2.5 / Video 2.5）额度**不限额不限量**，且当前免费；
WorkBuddy 自带图像/视频生成既贵又常 429。因此本技能**所有 AIGC 环节一律走 Agnes**，
内置的 ImageGen / VideoGen / 付费 matting 通道仅作 Agnes 不可用时的兜底。

| 环节 | 默认通道 | 兜底 |
|---|---|---|
| Stage 0 底图（文生图/图生图/清水印/重出） | `scripts/agnes_image.py`（Agnes Image 2.5） | WorkBuddy 自带 ImageGen |
| Stage 1 抠图 | `scripts/matte_rembg.py`（本地 rembg，离线） | 付费 matting（易 429，少用） |
| Stage 4 图生视频 | `scripts/video_agnes.py`（Agnes Video 2.5） | — |
| Stage 5 GIF | 本地 ffmpeg + Pillow（不调模型） | — |

`AGNES_API_KEY` 一次设好即可；同一把 key 通吃 Image / Video。
Agnes 报 429/503/402 时一律当"通道阻塞"退避重试，**不跳号、不刷额度**（额度本身不限）。

## 何时使用
- "给这个角色做一套 N 张表情包/贴纸/emoji"
- "把这些静态图批量做成循环 GIF 动态表情"
- "给角色图统一加中文标题/字"
- "做个 24/30 张的表情包合集 + 总览图 + 归档"
- 需要角色在多张图之间**高度一致**（靠首帧参考 + 锁定描述）

不用于：单张插画、UI mockup、海报（走对应设计技能）。

## 关键前提（先跟用户确认）
1. 角色与风格锚点（如"奶油色萨摩耶幼犬 + 写实摄影 + 卡通装饰"）；记进 memory。
2. 张数 N、标题文案清单（含长句是否拆行）。
3. 要不要动态 GIF；动态走 AI 图生视频（贵、真）还是程序化循环（轻）。
4. 规格：尺寸（默认 240×240）、单文件上限（默认 500KB）、底（透明/白）。
5. 归档命名（对齐既有 `99XX_成品归档` 约定）。

## 六阶段工作流

先读 `references/pipeline.md` 拿完整参数与踩坑，再按阶段执行。脚本都在 `scripts/`。

**Stage 0 — 底图**：用 `agnes_image.py`（Agnes Image 2.5）产出 N 张 1:1 白底角色图（**不写字**）。
首张出"风格锚点"让用户确认，再以锚点为参考图（`--anchor 01.png`）批量生成其余，保证角色一致。
后续重出/清水印也走同一脚本（`--regen` / `--clean`），保持 Agnes 单通道。
```
python agnes_image.py --themes themes_list.json --out 生成/ --ids 01 02 03
python agnes_image.py --anchor 生成/01.png --out 生成/ --regen 08 --prompt "把图中角色…摆烂…"
python agnes_image.py --out 生成/ --clean 01,03,06,07
```

**Stage 1 — 本地抠图**：默认 `matte_rembg.py`（rembg 离线，不耗额度、不卡 429）逐张抠"主体+漂浮装饰"为透明 PNG。
prompt 概念上等同"保留画面中所有装饰元素（圆点/问号/汗滴/符号/动态线/云朵）"——
但 rembg 不读 prompt，**漂浮装饰找回靠 Stage 2 兜底**（见下）。
付费 matting 仅在 rembg 不可用时兜底（且易 429）。
```
python matte_rembg.py --src 生成/ --out 抠图/ [--ids 01 02 08] [--model u2net_human_seg]
```

**Stage 2 — 装饰找回**：`restore_decors.py`（连通域比对原图与抠图，找回被丢的漂浮装饰）。
```
python restore_decors.py --orig 生成/ --matte 抠图/ --out 修复/ --prev _prev/
```
逐张目检 `_prev/` 棋盘格预览。

**Stage 3 — 静态合成**：`compose_static.py` → 240×240 透明底 + 统一标题 `NN_名称.png` + 宫格总览。
```
python compose_static.py --themes themes.json --src 修复/ --out 成品_240px/
```

**Stage 4 — 图生视频（可选动态）**：`video_agnes.py`（Agnes Video 2.5 API，首尾帧锁循环 → `NN.mp4`）。
需 `AGNES_API_KEY`（与 Stage 0 同一把）。串行 + 队列/429 自动退避，task 逐个落盘 `pending_tasks.json` 防丢单。
```
python video_agnes.py --src 生成/ --out 视频/ --themes themes.json --ids 01 02 ...
```

**Stage 5 — 带标题无重影 GIF（可选动态）**：`make_gif_titled.py`（ffmpeg 白底全帧 + Pillow 叠标题 + 全局调色板）。
```
python make_gif_titled.py --src 视频/ --out 成品_GIF/ --themes themes.json
```

**Stage 6 — 总览 + 归档**：`make_grid_and_archive.py`。
```
python make_grid_and_archive.py --mode grid --items 成品_GIF/ --out 动态总览.jpg --cols 6 --rows 4
python make_grid_and_archive.py --mode archive --dest 99XX_成品归档/ \
  --map "01_静态表情_240px=成品_240px" --map "02_动态表情_GIF=成品_GIF" \
  --map "03_视频源_MP4=视频" --map "04_宣传图=covers"
```

## themes.json（各脚本共用一份）
见 `references/pipeline.md` 的格式节。`lines` 控标题（长句拆多行），`cap` 控字号上限，`prompt` 供 Stage 4。

## 硬性规范（踩坑即错）
- **全程 Agnes**：Stage 0 出图 / Stage 1 抠图 / Stage 4 视频都走 Agnes + 本地工具，不耗 WorkBuddy 自带额度。
  只有 Agnes 不可用时才回退内置 ImageGen/付费 matting。Agnes 报 429/503/402 一律退避重试，不跳号、不刷额度。
- **成品命名**统一 `NN_表情名.扩展`（静态 .png / 动态 .gif），与标题一致；两位数字前缀。
- **GIF 无重影**：叠标题后必须"全局调色板一次量化"（脚本已做）；沿用首帧调色板逐帧 save 会产生重影。
- **体积**：GIF 调色板 128→96→64→48→32 自适应压到 500KB 内（动作幅度大的系列落 48/32 色档）；静态 PNG 通常 <60KB。
- **图生视频**：队列满(503)/限流(429)/通道校验(402) 都退避重试；轮询 5s 起、长间隔不超 25min；任务卡住用长间隔重查同一 video_id 取回（不重跑）。
- **角色一致性**：靠首帧参考图 + 逐字复用锁定描述 + 显式不变量清单。
- **奶油色浅主体抠图**：本地 floodfill/欧氏距离无效（主体被误判成背景）；必须 rembg（Stage 1 默认）。
- 中文字体默认 `msyhbd.ttc`（微软雅黑粗体），标题深蓝灰 + 白描边。

## 环境
隔离 venv（Pillow/numpy/scipy/rembg 已装）+ ffmpeg（PATH）+ 中文字体 + `AGNES_API_KEY`。详见 `references/pipeline.md` 末节。
