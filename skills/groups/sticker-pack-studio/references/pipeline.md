# 表情包工作流管线细节与踩坑

本文件是 sticker-pack-studio 的"深水区"参考：只在需要排查问题或调参时加载，
不占用常规上下文。SKILL.md 负责流程骨架，这里负责"为什么"和"怎么改"。

## 六阶段管线总览

```
[AIGC 底图]          # 用任意图像生成工具产出 N 张 1:1 白底角色图（无文字）
   │
   ▼
Stage 1  AI matting  # 逐张抠出"主体+漂浮装饰"为透明 PNG（通道见下）
   │
   ▼
Stage 2  restore_decors.py   # 连通域找回 matting 丢掉的漂浮装饰（省略号/问号/汗滴/…）
   │
   ▼
Stage 3  compose_static.py   # 240×240 透明底 + 统一中文标题 → NN_名称.png
   │
   ▼
Stage 4  video_agnes.py      # (可选动态) 图生视频，首尾帧锁循环 → NN.mp4
   │
   ▼
Stage 5  make_gif_titled.py  # (可选动态) 视频→带标题无重影循环 GIF → NN_名称.gif
   │
   ▼
Stage 6  make_grid_and_archive.py  # N 宫格总览 + 归档目录
```

## 基调：全程 Agnes，不耗 WorkBuddy 自带额度（强制）

用户 Agnes 系列模型（Image 2.5 / Video 2.5）额度不限不限量、当前免费；WorkBuddy 自带
图像/视频生成既贵又常 429。本技能所有 AIGC 环节**一律默认走 Agnes + 本地工具**，
内置通道仅作 Agnes 不可用时的兜底。`AGNES_API_KEY` 一次设好，同一把 key 通吃 Image/Video。

| 环节 | 默认 | 兜底 |
|---|---|---|
| Stage 0 底图 | `scripts/agnes_image.py`（Agnes Image 2.5） | 内置 ImageGen |
| Stage 1 抠图 | `scripts/matte_rembg.py`（本地 rembg 离线） | 付费 matting（易 429） |
| Stage 4 视频 | `scripts/video_agnes.py`（Agnes Video 2.5） | — |

Agnes 报 429/503/402 一律当"通道阻塞"退避重试（`backoff` 5→60s 递增），不跳号、不刷额度。

## 各阶段脚本与入口

| 阶段 | 脚本 | 关键参数 |
|---|---|---|
| 0 底图（Agnes 出图） | `agnes_image.py` | `--themes --out --anchor --ids / --regen --prompt / --clean`；env：`AGNES_API_KEY/AGNES_MODEL_IMAGE` |
| 1 抠图（rembg 本地） | `matte_rembg.py` | `--src --out --ids --model`；默认 `u2net_human_seg`，轻量换 `isnet-general-use` |
| 2 装饰找回 | `restore_decors.py` | `--orig --matte --out --prev`；阈值 env：`DIFF_BG/DIFF_DARK/MAX_AREA/EDGE_DILATE` |
| 3 静态合成 | `compose_static.py` | `--themes themes.json --src --out`；env：`STK_CANVAS/STK_FONT/STK_FONT_COLOR` |
| 4 图生视频 | `video_agnes.py` | `--src --out --ids --themes`；env：`AGNES_API_KEY/AGNES_MODEL/AGNES_SECONDS/AGNES_SIZE/AGNES_ASPECT` |
| 5 动态 GIF | `make_gif_titled.py` | `--src --out --themes --ids`；env：`STK_GIF_TRIM/STK_GIF_FPS/STK_GIF_MAX_KB` |
| 6 总览归档 | `make_grid_and_archive.py` | `--mode grid/archive` |

## themes.json 格式（Stage 3/4/5 共用一份）

```json
[
  {"id":"01","file":"01.png","label":"哦","lines":["哦·······"],"cap":34,
   "prompt":"写实摄影风格的奶白色萨摩耶幼犬…（视频动作描述）"},
  {"id":"04","file":"04.png","label":"你说的都对",
   "lines":["好好好行行行","是是是你说的都对！"],"cap":20}
]
```
- `lines` 单元素 = 单行；多元素 = 拆多行（长句用）。`cap` = 字号上限（px），
  多行时取能容纳最宽行的统一字号。
- `prompt` 仅供 video_agnes 使用，静态阶段忽略。

## Stage 0：Agnes Image 出底图（agnes_image.py）

端点 `https://apihub.agnes-ai.com/v1/images/generations`，模型 `agnes-image-2.5-flash`（当前免费）。

- **图生图**：`extra_body.image` 传锚点图 data:URI（base64），保持角色一致；首张出风格锚点让用户确认。
- **文生图**：不传参考图。
- **清水印**：`--clean`，以原图为参考 + "移除所有 AI 水印" prompt，覆盖写回原文件。
- **重出**：`--regen NN --prompt "..."`，单张定制 prompt。
- 响应 `extra_body.response_format`="b64_json" 直返 base64；**字段有时叫 `b64_json` 有时叫 `url`**，
  脚本按前缀自动分支（`data:`→解 b64、`http`→下载、否则→裸 b64 解）。
- 请求参数：`size="1K"`、`ratio="1:1"`（=1024×1024）。
- **429/503/402 全是通道阻塞**，退避重试（5→60s 递增）不跳号；用户额度不限，不刷额度。
- 同批并行会撞 429，**小批量 + 串行 + `time.sleep(3)` 间隔**最稳。

## Stage 1：本地 rembg 抠图（matte_rembg.py）

**首选 rembg（本地 U2-Net/BRIA 模型，离线、不耗额度、不卡 429）**。要点：
- 装进隔离 venv：`pip install rembg onnxruntime`。
- 模型首次下载（`bria-rmbg-2.0` 约 1GB / `isnet-general-use` 约 170MB），缓存 `~/.rembg/models/`。
- 默认 `u2net_human_seg`（人/动物主体）；要更准用 `bria_rmbg`；更轻用 `isnet-general-use`。
- 出 1024 透明 RGBA → `抠图/NN.png`；脚本会打印"背景透明率"（31–79% 为正常）。
- **rembg 不读 prompt**，漂浮装饰（汗滴/云朵/动态线/「哼」气泡）容易被丢 → 靠 Stage 2 兜底找回。

兜底（rembg 不可用时）：付费 `buddy-image-processing` matting，但易 429，且需 `connect_cloud_service`
拿 `clientTempToken` 再传 `--token`，token 有效期约 15–20 分钟，批量时每批前重取。

**踩坑（奶油色萨摩耶系列）**：
- 主体太浅，本地「距白底欧氏距离 > floodfill」抠图会把主体当背景挖掉（只剩毛发边缘碎线，内部全透明）→ 无效。
- 因此**浅主体必须 rembg**，不能用本地 floodfill。

## Stage 2：漂浮装饰找回（restore_decors.py）

原理：原图中"明显非白"的像素，若不在抠图前景内（忽略主体边缘光晕），
且属于较小暗色连通域，则按原图像素贴回。

默认阈值（小白项目调优）：
- `DIFF_BG=22` 与纯白差异 > 22 判为前景
- `DIFF_DARK=70` 连通域内必须存在"非白强度 ≥ 70"的像素
- `MAX_AREA=60000` 面积上限（排除整只主体被误判）
- `EDGE_DILATE=5` 主体边缘扩边（忽略毛边）

踩坑记录：
- **阈值方向曾写反**（`255 - DIFF_BG`），导致 0 个元素被检出；正确是直接 `dist_white > DIFF_BG`。
- 本地白底 floodfill 抠图对奶油色绒毛无效（毛发≈白，floodfill 会渗进毛发）→ 必须用 AI matting。
- 输出到 `_matte_test/` 棋盘格预览逐张目检，确认装饰找回、无破边。

## Stage 4：Agnes 视频 API（video_agnes.py）

- 端点 `https://apihub.agnes-ai.com/v1/videos`，模型 `agnes-video-2.5-flash`（Agnes 视频模型**只有这一个**），
  `mode=keyframe`，`first_frame=last_frame` 同图锁循环。
- **data:URI 直传**：本机图床全被墙时，把底图 base64 进请求体即可，无需公开 URL。
- `size` 必须 `"720P"`；`aspect_ratio` `"1:1"` 输出 720×720；`seconds` 用字符串 `"4"`–`"12"`。
- **503 `video_queue_full`** → 创建端自动退避（5s→40s）。
- **402 `Subscription pre-verify rejected`** → 用户 Agnes 额度不限，**判为创建端点通道阻塞/校验抖动**，
  持续退避重试即可（120s 上限），不要跳过该号、也不要刷额度。
- **轮询 429** → 提效到 5s 短间隔（24 条全补完仅需 ~15min）；但单条 25min 内未成即重建。
  若仍 429 升级 120s 退避。任务卡住用长间隔重查同一 `video_id` 取回（不重跑、不多花额度）。
- **补捞防丢单**：task_id 逐个落盘 `pending_tasks.json`（断点续跑），主循环先捞已有 task 再创建缺失号。
  多轮并发挤 429 会适得其反，**单轮串行**最稳。
- 任务成功从响应顶层 `url` 下载 mp4。当前限时免费（$0/秒）；若恢复计费，5s 视频约 50–100 积分。

**Agnes 模型清单（`/v1/models` 实测）**：video 1（`agnes-video-2.5-flash`）+ image 3（`2.5`/`2.1`/`2.0-flash`）
+ text 2（`agnes-3.0`/`2.5-flash`）。出图默认 `2.5-flash`，要更稳可升 `2.5`。

## Stage 5：无重影 GIF（make_gif_titled.py）—— 重影坑（重要教训）

**重影根因**：叠标题后若沿用 ffmpeg/第一帧的调色板逐帧 `save`，各帧调色板
不一致 → 播放时前一帧像素残留 = 重影。

**正确做法**（脚本已实现）：
1. ffmpeg 一步出"白底 + 全帧 RGB"：`color=white` 作底层 overlay，`fps=10`，
   `tile=1xN` 纵向拼一张 PNG。
2. Pillow 拆 N 帧，逐帧叠统一标题（RGB）。
3. 所有叠标题后的帧纵向拼成一张 `strip`，`strip.quantize(colors=N)` 得**全局**调色板。
4. 每帧 `f.quantize(palette=同一板, dither=NONE)` → P 模式 save（`disposal=2`）。

体积控制：`colors` 从 128→96→64→48→32 自适应（超 `STK_GIF_MAX_KB`(默认480) 降一档）。
64 色时 240px/2.5s/10fps 约 400–480KB；**动作幅度大的系列（大表情/崩溃/碎裂）落 48/32 色档**，
32 色时 240px/2.5s/10fps 约 410–480KB，稳进 500KB。
注意：`palettegen` 上限 256；`quantize(colors=)` 走 Pillow 不受该限制。

## 命名字务（强制一致）

- 成品统一 `NN_表情名.扩展`：静态 `NN_表情名.png` / 动态 `NN_表情名.gif`，
  与 `label` 文案一致。数字前缀保持两位（01–24）以便排序。
- 源视频 `NN.mp4`，总览图 `XX_总览.png/.jpg`。

## 归档目录结构（对齐 99爱撒娇/99阴阳怪气 既有约定）

```
99XX_成品归档/
├─ 01_静态表情_240px/   NN_名称.png ×N
├─ 02_动态表情_GIF/     NN_名称.gif ×N
├─ 03_视频源_MP4/       NN.mp4 ×N
└─ 04_宣传图/           静态总览 + 动态总览
```

## 环境

- Python：用隔离 venv（`$PYTHON_EXE` 环境变量指向；Windows 是 `Scripts/python.exe` 非 `bin`），Pillow/numpy/scipy 已装。
- ffmpeg：`ffmpeg` 在 PATH（WinGet Gyan.FFmpeg 包）。
- 中文字体：`C:\Windows\Fonts\msyhbd.ttc`（微软雅黑粗体）；跨平台换 `STK_FONT`。
