# Agnes API 参考（cdthings-video-package）

Agnes 是用户自有的系列模型（Image 2.5 / Video 2.5 / 3.0 text），**额度不限不限量、当前免费**，
同一把 `AGNES_API_KEY` 通吃 Image / Video。本技能全程走 Agnes，不耗 WorkBuddy 自带额度。
Agnes 报 429/503/402 一律当"通道阻塞"退避重试，**不跳号、不刷额度**。

## 端点与模型（`/v1/models` 实测）

| 用途 | 端点 | 模型 |
|---|---|---|
| 出图 | `POST https://apihub.agnes-ai.com/v1/images/generations` | `agnes-image-2.5-flash`（默认）/ `agnes-2.5-flash`（更稳）/ `agnes-image-2.1-flash` |
| 出视频 | `POST https://apihub.agnes-ai.com/v1/videos` | `agnes-video-2.5-flash`（**唯一视频模型**） |
| 轮询视频 | `GET https://apihub.agnes-ai.com/agnesapi?video_id=..&model_name=agnes-video-2.5-flash` | — |

## Image（agnes_image.py）

- 文生图：不传 `extra_body.image`。图生图/多锚点：`extra_body.image` = data URI 列表。
- `size` 档位 `"1K"/"2K"/"4K"`，`ratio` `"1:1"/"16:9"/"9:16"`。`4K + 16:9` 实测输出 **5248×2944**。
- 响应 `data[0].b64_json`（或 `url` 字段有时放裸 base64）；脚本已按前缀自动分支解析。

## Video（agnes_video.py）

请求体三种衔接模式（reference 与 keyframe 的 images/first_frame 不能同框传，否则 400）：

| 模式 | 字段 | 用途 |
|---|---|---|
| `reference`（多角色锁物种） | `mode:"reference"` + `images:[多张角色定稿 data URI]` | 把 N 张角色定稿作参考图喂进生成，物种/外观从根上锁死 |
| `reference` + 尾帧协同 | `mode:"reference"` + `images` + `first_frame`（上一段末帧） | 单角色多段连续叙事：reference 锁物种、尾帧锁衔接（脚本 `--continuity keyframe` 自动生成） |
| `keyframe`（循环/底图） | `mode:"keyframe"` + `first_frame` + `last_frame`（可同图锁循环） | 表情包式无缝循环；单张底图 |

**连续性分级（段间割裂根治，2026-12 补）**：单角色多段连续动作 → keyframe 尾帧接首帧；多角色 → reference；循环 → loop 首尾同帧；独立段 → none 硬切。
尾帧门禁：每段下载后 `ffmpeg -sseof -0.1` 抽末帧存 `<id>_tail.jpg`，漂移先重出该段再 concat。
场景切换段用 concat.py `--xfade 0.4` 交叉淡化，避免硬切。

固定约束：
- `size` **只能 `720P`**（API `valid_sizes:["720P"]`；传 2K/1080P 都 400）。输出 1280×720。
- `seconds` 字符串 `"4"`–`"12"`（单次上限 12s；要 15s 拆 8+7、要 23s 拆 5+8+5+5 再 concat）。
- reference 模式 3 张参考图**上限 30MB**；4K 原图（每张 8–16MB）会超 → 脚本 `to_data_uri` 自动压到 1600 宽（约 1.3MB/张）过限。
- data URI 直传（base64），无需公开图床。

轮询/下载：
- 创建遇 `503 video_queue_full` / 当日额度用尽后 `429 rate_limit_exceeded`（限 1 请求每 5 分钟）→ 退避重试（5s→40s）。
- 轮询 15s 长间隔避开 429；`completed` 后从响应**顶层 `url`** 下载 mp4。
- 任务卡住用长间隔重查同一 `video_id` 取回，不重跑。

## 拼接（concat.py）

逐段 mp4 同规格（1280×720 / 24fps / h264）→ `ffmpeg -f concat -c copy` 无损最快。
规格不一致才 `--reencode`。跨段衔接按任务分级：
- 单角色连续动作叙事 → `--continuity keyframe`（上一段尾帧做下一段首帧，尾帧门禁）；
- 场景/机位切换段 → `--xfade 0.4` 交叉淡化；
- 多角色 → reference 锁物种，不靠尾帧。

## 角色一致性经验（踩坑总结）

1. **reference 多图 > 单张 keyframe > 纯文字**：多角色场景务必用 `--refs` 喂全部角色定稿图，
   让参考图背物种控制，不要让纯 prompt 独自扛（纯文字会把拟人宠物漂成"小孩/灰衣人"）。
2. **定稿图先出、先确认**：先出角色定稿立绘让用户逐张点头，再拿定稿当 `--refs` 锚做视频，从根上锁死。
3. **尾帧衔接会放大漂移**：keyframe 末帧若已漂，下一段继承漂移；所以 keyframe/loop 必须过
   **尾帧门禁**（抽 `_tail.jpg` 人眼核对，漂移先重出该段），多角色场景改用 reference 多图、不靠尾帧。
4. **多角色"恰好三只、各一次、不克隆"**：prompt 里显式写死数量与物种（"画面中恰好出现三只：
   贵宾犬、白猫、萨摩耶犬，动物头脸耳朵尾巴爪全程可见，不出现人类面孔，各出现一次、不克隆"）。
5. 拟人动物角色：反复强调"以 X 的物种形态直立战斗、绝无人类面孔"，Q 版萌系比例更易锁住。
