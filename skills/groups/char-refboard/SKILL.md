---
name: char-refboard
description: 给任意角色参考图出一张"多角度形象信息卡"（character reference sheet / model sheet）——含 正面/侧面/背面/脸部特写/爪爪或局部特写/腹部 六个统一姿态，锁定 3D 真实仿真风格与角色一致性，再本地叠上中文标签与卡头标题。全程走 Agnes 图片模型出纯视觉设定板（无文字，避开文字乱码）+ 本地 Pillow 叠中文标签。触发词：形象信息卡、多角度设定卡、character sheet、参考板、设定板、正侧背特写卡、给这个角色出一张信息卡。
agent_created: true
---

# Char Refboard（多角度形象信息卡）

把"给一个角色出一张多角度形象信息卡"做成可复用两步管线：
**Agnes 出无文字 3D 设定板 → 本地 Pillow 叠中文标签**，再归档。

## 何时使用
- "给这个角色出一张多角度形象信息卡 / 设定参考板"
- "做一张正/侧/背 + 脸特写 + 爪爪特写 + 腹部特写的卡"
- 需要把角色 6 个统一姿态放在**同一张参考板**上（做 IP 设定、形象档案、游戏角色参考、对外展示）

不用于：单张插画、表情包合集（走 sticker-pack-studio）、视频动态。

## 关键前提（先跟用户确认）
1. **角色参考图**（1 张最清晰的，做 `--ref` 锁定一致性）+ 风格锚点（如"银白长毛猫·淡黄眼·3D 仿真"）。
2. **编号 / 名字**（卡头标题用，如 `98 病病·银白波斯猫`）。
3. **6 个姿态标签**（默认：正面 / 侧面 / 背面 / 脸部特写 / 爪爪特写 / 腹部特写；宠物用"爪爪"，人形/其它可换"手部特写""背部特写"等）。
4. 要不要卡头 banner（编号 + 名字 + "NO.xx · 多角度参考板"副标题）。

## 两步工作流

**Step 1 — Agnes 出无文字设定板**：`scripts/refboard_agnes.py`（Agnes Image 2.5，1:1=1024×1024）。
- 用 `--ref` 传角色参考图（data:URI 进 `extra_body.image`）锁一致性。
- 风格走"realistic 3D CGI + 影棚布光 + 浅灰渐变背景"（可加"毛绒次表面散射"细节描述强化仿真感）。
- **强制无文字**：prompt 末尾写死 `NO text/NO labels/NO watermarks - purely visual poses only`（Agnes 出文字必乱码）。
```
python refboard_agnes.py --ref 角色参考.png --out 输出/ --id 98 --key <AGNES_API_KEY>
python refboard_agnes.py --ref 角色参考.png --out 输出/ --id 99 --prompt-over "换成狗，带泰迪熊"
```

**Step 2 — 本地 Pillow 叠中文标签 + 卡头**：`scripts/label_refboard.py`。
- 读 Step1 的设定板（1024×1024，按 2×3 六格切），顶部加 72px 深色卡头（名字 + 编号 + 副标题），每格顶部叠一个白底圆角中文标签条（深蓝灰字 + 白描边）。
- 标签文案 / 卡头文案用 `--labels` / `--title` / `--sub` / `--no` 传。
- 中文用 `C:\Windows\Fonts\msyhbd.ttc`（微软雅黑粗体），跨平台换 `--font`。
```
python label_refboard.py --src 输出/98_refboard.png --out 输出/98_refboard_labeled.png \
  --title "病病·银白波斯猫" --no 98 --sub "多角度参考板·3D 仿真" \
  --labels "正面,侧面,背面,脸部特写,爪爪特写,腹部特写"
```

**Step 3 — 归档**：把 `NN_refboard.png`（无文字）+ `NN_refboard_labeled.png`（叠字）+ 一份说明 txt 拷到 `<角色>/NN_成品归档/形象信息卡_多角度/`（对齐既有 98/99 归档约定）。

## 姿态标签约定
- 默认 2×3 六格，行优先：上排 `正面/侧面/背面`，下排 `脸部特写/爪爪特写/腹部特写`。
- 宠物角色：`爪爪特写`；人形角色：可换 `手部特写`；其它按需要改 `--labels`。
- 特写格要"单一主体 + 浅背景"才清晰，prompt 里强调 close-up + clean empty space。

## 踩坑
- **Agnes 出文字必乱码** → 设定板一律出"纯视觉无文字"，文字全走本地叠字（label_refboard.py）。
- **浅色毛绒主体（奶白萨摩耶/银白猫）** 抠图要用 rembg（非 floodfill），但本技能只出带浅灰背景设定板，不抠图；要透明底再走 sticker-pack-studio Stage 1。
- **角色一致性** 靠 `--ref` + 逐字复用锁定描述（毛色/眼色/脸型/神情）；改眼色等设定在 prompt 里写死（如"pale yellow eyes, NOT green"）。
- 隔离 venv python：用 `$PYTHON_EXE` 环境变量指向（隔离 venv 的 `Scripts/python.exe`，Windows 用 `Scripts` 非 `bin`；未设时默认 `python`）。
- 同批并行易撞 429，单张串行 + `time.sleep(3)` 最稳。
