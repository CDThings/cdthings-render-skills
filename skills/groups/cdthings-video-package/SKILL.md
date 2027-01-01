---
name: cdthings-video-package
description: 用 Agnes 系列模型做"角色定稿图 → 多段视频 → 无缝拼接"的动漫/角色视频生成管线。支持角色一致性锁定（reference 多图模式）、循环视频（keyframe）、长视频分段拼接、拟人宠物/多角色场景。当用户要求生成带角色的动漫视频、战斗/剧情片段、角色一致性视频、把定稿图做成动态视频、或"三小只"这类多角色 2D 动画时使用。全程走用户自有 Agnes 模型（Image 2.5 + Video 2.5），不耗 WorkBuddy 自带额度。
agent_created: true
---

# cdthings-video-package（Agnes 角色视频管线）

把"角色定稿图 → 多段视频 → 无缝拼接成成片"封装成可复用管线。核心是**角色一致性**：
多角色场景用 reference 多图模式把定稿图喂进生成，让参考图背物种/外观控制，避免拟人角色漂成"小孩/灰衣人"。

## 何时使用

- "把这些角色定稿做成一段/几段动漫视频""战斗片段""剧情片段"
- 多角色场景要角色外观一致（"恰好三只、各一次、不克隆、不出现人类脸"）
- 循环视频（表情包式首尾帧锁循环）
- 长视频：单次 12s 上限，分段生成再 concat 拼成 15s/23s/40s 等
- 拟人动物角色（犬/猫/贵宾等）直立战斗、保持动物物种形态

不用于：纯图片（用对应图像技能）、非角色叙事视频、3D/写实人像。

## 基调：全程走 Agnes，不耗 WorkBuddy 自带额度（强制）

Agnes 系列（Image 2.5 / Video 2.5）额度不限不限量、当前免费；WorkBuddy 自带又贵又常 429。
本技能所有 AIGC 环节走 Agnes，`AGNES_API_KEY` 一次设好，同一把 key 通吃 Image/Video。
Agnes 报 429/503/402 一律当"通道阻塞"退避重试，**不跳号、不刷额度**。

| 环节 | 脚本 | 说明 |
|---|---|---|
| 出定稿/底图 | `scripts/agnes_image.py` | 文生图 / 图生图多锚点 / 清水印 |
| 出视频 | `scripts/agnes_video.py` | reference 多图（推荐）或 keyframe 循环 |
| 拼接成片 | `scripts/concat.py` | ffmpeg concat（-c copy 无损） |

`AGNES_API_KEY` 在 `.env`（项目根）或环境变量；脚本启动自动加载。`ffmpeg` 需在 PATH。

## 标准工作流

### 第 1 步 · 先定角色（一致性从根上锁）

**先出角色定稿立绘，让用户逐张点头，再拿定稿做视频锚点**——这是角色一致性的关键，别跳过。

```
python agnes_image.py --themes themes.json --out 定稿/ --ids finA finB finC --size 4K --ratio 16:9
```

- 拟人动物角色 prompt 必须强调"以 X 的物种形态直立战斗、绝无人类面孔、动物头脸耳朵尾巴爪全程可见"。
- 出完目检（抽缩图看），形象不对就单张 `--regen` 重出，定稿 OK 再进第 2 步。
- 定稿落 `素材/定稿/finA.png ...`，后续当 reference 参考图。

### 第 2 步 · 写多段 prompt（themes.json）

每段一个 `{id, name, prompt}`。多角色段在 prompt 里**显式写死**：
"画面中恰好出现三只：贵宾犬、白猫、萨摩耶犬，动物头脸耳朵尾巴爪全程可见，不出现人类面孔，各出现一次、不克隆。"
每段还指定主体与背景角色（"X 为清晰主体，Y/Z 在背景虚化配合"），减少漂移。

单次视频 `seconds` 上限 12s（Agnes `4`–`12`）。要更长就拆段：15s=8+7，23s=5+8+5+5，40s=8×5。

### 第 3 步 · 出视频（按连续性分级选模式，别无脑全 reference）

**先判断任务类型，再选衔接模式**——这是避免"段间割裂"的关键，无脑全 reference 会让每段独立、拼接处必跳。

| 任务类型 | `--continuity` | 机制 | 理由 |
|---|---|---|---|
| 单角色多段**连续动作**叙事（闻→竖耳→跳→烟花） | `keyframe` | 每段末帧抽尾帧做下一段首帧 | 动作衔接要帧级连贯 |
| **多角色**同框 | `reference` | reference 多图锁物种 | 尾帧接不动物种锁 |
| **循环**视频（表情包） | `loop` | 首尾帧锁同一张 | 无缝循环 |
| 各段独立、允许硬切 | `none` | reference 或 keyframe 单帧 | 段间本就该切 |
| 拿不准 | `auto` | 按上面规则自动判定 | 单角色连续动作→keyframe；多角色→reference；循环→loop |

```
# 单角色连续动作叙事（尾帧衔接）：
python agnes_video.py --themes themes.json --refs 定稿/finA.png \
       --continuity keyframe --out 视频/ --ids s1 s2 s3 s4

# 循环表情包：
python agnes_video.py --src 生成/ --continuity loop --out 视频/ --ids 01 02
```

- `--refs` 传角色定稿图（自动压 1600 宽）；`keyframe` 模式下 reference 仍锁物种，尾帧锁衔接，二者协同。
- **尾帧衔接必配"末帧目检门禁"**（见第 5 步）：每段下载后抽末帧存 `_tail.jpg`，漂了先重出该段，别盲接。

### 第 4 步 · 拼接成片

```
python concat.py --parts-dir 视频/ --ids h1 h2 h3 h4 --out 视频/成片_23s.mp4
```

同规格（1280×720/24fps/h264）直接 `-c copy` 无损；规格不一致加 `--reencode`。

### 第 5 步 · 抽帧验收（尾帧门禁）

```
ffmpeg -ss 4 -i 视频/h2.mp4 -frames:v 1 -q:v 2 _chk.jpg
```

逐段抽中段帧看角色有没有漂（重点看非主体角色），漂了就把该段 reference 参考图换更准的定稿重出。
**尾帧门禁（强制）**：若使用 `--continuity keyframe` 或 `loop`，每段下载后必须抽**末帧**存
`视频/<id>_tail.jpg`，人眼核对"末帧与下一段首帧是否同姿势/同构图"，若末帧已漂移则先重出该段，
**不要把漂移帧盲接**（漂移会逐级放大）。验收通过才允许 concat。

### 第 6 步 · 镜头转场（场景切换时，避免"硬切割裂"）

段间若是**场景/机位切换**（如 s3 室内跳跃 → s4 夜空烟花），不要硬切：在 concat 前对相邻段做
0.3–0.5s 交叉淡化（xfade）或匹配剪辑（match cut，尾帧动作接下一段首帧同类动作）；
同场景内的连续动作才用尾帧衔接。转场在 ffmpeg 侧做（`-filter_complex xfade=transition=fade:duration=0.4`），
Agnes 不生成转场。

## 关键约束（踩坑即错）

- **视频 size 只认 `720P`**（API `valid_sizes:["720P"]`，2K/1080P 都 400）。要"4K"只能出图 4K、视频 720P，或成片后放大。
- **单次视频 ≤12s**，长视频分段 + concat。
- **reference 与 keyframe 互斥**（同时传 400）。多角色优先 reference 多图。
- **3 张参考图 ≤30MB**：4K 原图会超，脚本自动压 1600 宽；手动加参考图先自查体积。
- **reference 模式优先级最高**：参考图与首帧冲突时以参考图为准（用户明确要求"参考图为最高优先级"）。
- **多角色数量写死**：prompt 显式"恰好 N 只、各一次、不克隆、不出现人类面孔"。
- **定稿先确认再出视频**：形象崩的根因 99% 是拿漂移图当锚，先定稿再动视频。
- **连续性分级（段间割裂根治）**：单角色多段连续动作 → `--continuity keyframe`（尾帧接首帧）；多角色 → `reference`；循环 → `loop`；独立段 → `none`。无脑全 reference 会让段间硬跳，叙事视频必须分级。
- **尾帧门禁**：用 keyframe/loop 时每段末帧抽 `_tail.jpg` 目检，漂移先重出再 concat，不盲接。
- **场景切换用转场**：机位/场景变了的段间加 0.3–0.5s xfade 交叉淡化，避免硬切；同场景才尾帧衔接。
- 429/503/402 退避不跳号；当日视频额度用尽后限 1 请求每 5 分钟，等窗口重试。
- 脚本"已存在即跳过"：重出某段先删旧 mp4。

## 资源

- `scripts/agnes_image.py` — Agnes Image 出图（文生图/多锚点图生图/清水印）
- `scripts/agnes_video.py` — Agnes Video（reference 多图 / keyframe 循环 / 429 退避 / 下载）
- `scripts/concat.py` — ffmpeg 多段 mp4 无缝拼接
- `references/api_reference.md` — Agnes 端点、模型、字段、限额、踩坑全表（出问题时先读它）

## 环境

`AGNES_API_KEY`（.env 或 env）+ `ffmpeg`（PATH）+ Pillow（可选，参考图压缩；无则直传原图需自查体积）。
