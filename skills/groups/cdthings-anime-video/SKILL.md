---
name: cdthings-anime-video
description: 动漫视频生成完整管线：角色定稿图 → 可灵 4.5 方法论分镜 prompt → Agnes reference 多图出片 → 拼接成片。支持多角色一致性锁定、拟人动物/机甲变身、城市/森林/宇宙多场景、爆炸终结段。当用户要求生成"三小只"这类多角色动漫视频、战斗/剧情/变身/毁灭场面、角色定稿做成动态视频、或要"地球毁灭""大招相撞"这种高燃结尾时使用。全程走用户自有 Agnes 模型（Image 2.5 + Video 2.5），不耗 WorkBuddy 自带额度。
agent_created: true
---

# cdthings-anime-video（Agnes 动漫视频完整管线）

双引擎：**可灵 4.5 提示词方法论写分镜** + **Agnes reference 多图出片**。
核心是**角色一致性**（定稿图喂 reference，物种/外观从根上锁死）+ **动作个性**（从角色习惯设计，交换名字不成立）。

## 何时使用

- 多角色动漫视频（"三小只""组队""N 个角色"），要角色外观一致
- 剧情/战斗/变身/毁灭/高燃场面（城市→农村→山林→宇宙，大招终结）
- 拟人动物角色直立战斗、机甲/铠甲变身（保留动物头脸特征）
- 循环视频（表情包首尾帧锁循环）
- 长视频：单次 12s 上限，分段 + concat

不用于：纯图片（用对应图像技能）、非角色叙事视频、写实人像、3D。

## 基调：全程走 Agnes，不耗 WorkBuddy 自带额度（强制）

Agnes 系列（Image 2.5 / Video 2.5）额度不限不限量、当前免费。`AGNES_API_KEY` 一次设好，同一把 key 通吃 Image/Video。
429/503/402 一律当"通道阻塞"退避重试，**不跳号、不刷额度**。

| 环节 | 脚本 | 说明 |
|---|---|---|
| 出定稿/底图 | `scripts/agnes_image.py` | 文生图 / 图生图多锚点 / 清水印 |
| 出视频 | `scripts/agnes_video.py` | reference 多图（推荐）或 keyframe 循环 |
| 拼接成片 | `scripts/concat.py` | ffmpeg concat（-c copy 无损） |
| 方法论 | `references/api_reference.md` | Agnes API 全表 + 可灵 4.5 提示词方法论 |

**出任何多角色视频前先读 `references/api_reference.md` 的"可灵 4.5 提示词方法论"节**，按它写分镜。

## 标准工作流（六步）

### 第 1 步 · 定角色定稿（一致性从根上锁，别跳过）

先出角色定稿立绘，**用户逐张点头后再当视频锚点**。形象崩的根因 99% 是拿漂移图当锚。

```
python agnes_image.py --themes themes.json --out 定稿/ --ids finA finB finC --size 4K --ratio 16:9
```

- 拟人动物：prompt 强调"以 X 的物种形态直立、绝无人类面孔、动物头脸耳朵尾巴爪全程可见"。
- 机甲/铠甲变身：定稿出"铠甲全貌 + 关节 + 面部保留动物识别特征（狗头/猫头/犬耳）"，prompt 写"变形瞬间 + 装甲分件 + 核心动物特征外露"，避免变无人形机甲。
- 出完抽缩图目检，不对就 `--regen` 单张重出。定稿落 `素材/定稿/finA.png ...`。

### 第 2 步 · 写分镜 prompt（可灵 4.5 方法论，见 references）

每段 `{id, name, prompt}`。按 `references/api_reference.md` 的分镜模板写：
- 【读图与场景】首帧状态
- 【角色动作习惯】每方一行"怎么动/靠什么变向/遇到什么吃亏"
- 【正片分镜】NN｜起秒–止秒，每镜一个主任务 + 主运镜，末半句接下一镜
- 【声音与尾镜】关键声响 + 结尾停在仍有变化的状态

多角色段**数量写死**："画面中恰好 N 只：[逐一点名物种]，动物头脸耳朵尾巴爪全程可见，不出现人类面孔，各出现一次、不克隆。"
首段可加"THE FIRST FRAME IS A REFERENCE BOARD"留板指令。
爆炸/毁灭段按"爆心→压力波→火浪有先后 + 结尾留 2–3s 火光转暗/尘水回落"写。

单次 `seconds` 上限 12s。长视频拆段：城市→农村→山林→宇宙→大招，每段 4–8s，concat 拼成成片。

### 第 3 步 · 出视频（reference 多图模式，一致性最稳）

```
python agnes_video.py --themes themes.json --refs 定稿/finA.png 定稿/finB.png 定稿/finC.png \
       --out 视频/ --ids z1 z2 z3 z4 z5
```

- `--refs` 传全部角色定稿 → reference 模式，自动压 1600 宽（3 张过 30MB 上限）。
- 每段同一组参考图，物种全程锁定，**不靠尾帧衔接**。
- keyframe 循环（表情包）：去 `--refs`，传 `--src 生成/`。

### 第 4 步 · 拼接成片

```
python concat.py --parts-dir 视频/ --ids z1 z2 z3 z4 z5 --out 视频/成片_40s.mp4
```

### 第 5 步 · 抽帧验收

```
ffmpeg -ss 4 -i 视频/z2.mp4 -frames:v 1 -q:v 2 _chk.jpg
```

逐段抽中段帧看角色有没有漂（重点看非主体角色）；爆炸/毁灭段检查爆心→冲击波→火光转暗的顺序。
漂了就把该段 reference 参考图换更准定稿重出（先删旧 mp4，脚本"已存在即跳过"）。

### 第 6 步 · 交付前复核（可灵方法论）

- 时间连续、结尾预算算进总长；逐镜脑中走一遍，放不下就合并或删次要动作。
- 静音能否看懂谁改变了什么？看不清就换机位、拉开轮廓、减少同时发生的事。
- 删掉相互冲突的要求。保住用户已认可的节奏、标志动作与最终姿态。

## 关键约束（踩坑即错）

- **视频 size 只认 `720P`**（API `valid_sizes:["720P"]`，2K/1080P 都 400）。
- **单次视频 ≤12s**，长视频分段 + concat。
- **reference 与 keyframe 互斥**（同时传 400）；多角色优先 reference 多图。
- **3 张参考图 ≤30MB**：4K 原图会超，脚本自动压 1600 宽；手动加参考图先自查体积。
- **reference 优先级最高**：参考图与首帧冲突时以参考图为准。
- **多角色数量写死** + **动作带角色印记**（交换名字不成立）。
- **定稿先确认再出视频**。
- 429/503/402 退避不跳号；当日额度用尽后限 1 请求每 5 分钟，等窗口重试。
- 脚本"已存在即跳过"：重出某段先删旧 mp4。

## 资源

- `scripts/agnes_image.py` — Agnes Image（文生图/多锚点/清水印）
- `scripts/agnes_video.py` — Agnes Video（reference 多图 / keyframe / 429 退避 / 下载）
- `scripts/concat.py` — ffmpeg 多段无缝拼接
- `references/api_reference.md` — **Agnes API 全表 + 可灵 4.5 提示词方法论 + 角色一致性踩坑**（出片前先读它）

## 环境

`AGNES_API_KEY`（.env 或 env）+ `ffmpeg`（PATH）+ Pillow（可选，参考图压缩）。
