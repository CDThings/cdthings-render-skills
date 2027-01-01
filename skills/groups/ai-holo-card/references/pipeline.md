# 完整工作流

## 单卡（rui 分层全息）

### 0. 准备项目

```bash
SKILL=~/.workbuddy/skills/ai-holo-card
PROJ=$CARD_PROJECTS/<卡名>   # 卡片项目根目录：用环境变量 CARD_PROJECTS 指向你自己的目录

python $SKILL/scripts/init_project.py --project $PROJ --engine rui \
    --title "99" --subtitle "奶狗传说" --technique "仰头狂笑" \
    --tagline "SSR · 全息典藏" --edition "001 / 019" --rarity SSR
```

写好 `$PROJ/.env`：
```
AGNES_API_KEY=<你的 key>
```

### 1. 出背景

```bash
python $SKILL/scripts/agnes_gen.py --mode layer --out $PROJ/assets/background.png \
    --prompt "<见 art-direction.md 的背景层配方>" --size 2K --ratio 2:3
```

### 2. 出主体（有锚点就带 --ref 保角色一致）

```bash
python $SKILL/scripts/agnes_gen.py --mode layer --out $PROJ/assets/subject_full.png \
    --ref <锚点图>.png --prompt "<见 art-direction.md 的主体层配方>" --size 2K --ratio 2:3
```

### 3. 抠主体

```bash
PY=$PYTHON_EXE   # 指向装有 rembg/Pillow/numpy 的 python（隔离 venv 用 Scripts/python.exe；Windows 是 Scripts 不是 bin）
$PY $SKILL/scripts/build_layers.py matte \
    --src $PROJ/assets/subject_full.png --out $PROJ/assets/subject.png
```

### 4. 生成线稿 / 文字 / 特效层

```bash
$PY $SKILL/scripts/build_layers.py layers --project $PROJ --text --effects
```

### 5. 建卡（首次会下 Blender 约 300MB）

```bash
python $SKILL/engines/rui/scripts/run_pipeline.py --project $PROJ
```

### 6. 验收

```bash
node $SKILL/engines/rui/scripts/verify_web.mjs $PROJ
node $PROJ/web/server.mjs      # http://127.0.0.1:4173
```

---

## 光栅双形态（lenticular）

步骤 1-2 换成 A/B 一次出：

```bash
python $SKILL/scripts/agnes_gen.py --mode pair --project $PROJ \
    --prompt-a "<A 帧提示词>" --prompt-b "<B 帧编辑提示词>" --size 2K --ratio 2:3
```

然后规整对齐 + 建卡：

```bash
# 注意：project 是【位置参数】，不要写 --project
python $SKILL/engines/holo-card-studio/scripts/lenticular/prepare_pair.py $PROJ \
    --a $PROJ/assets/image_a.png --b $PROJ/assets/image_b.png
$PY $SKILL/scripts/build_layers.py split --project $PROJ
python $SKILL/engines/holo-card-studio/scripts/lenticular/run_pipeline.py --project $PROJ
```

`prepare_pair.py` 会输出构图相关性分数。**分数太低就重出 B** —— 说明 B 没锁住构图。

---

## 批量出卡

### 准备 tasks.json

```json
[
  {"id": "01", "out": "assets/01_full.png", "prompt": "...", "ref": "assets/anchor.png",
   "size": "2K", "ratio": "2:3"},
  {"id": "02", "out": "assets/02_full.png", "prompt": "...", "ref": "assets/anchor.png",
   "size": "2K", "ratio": "2:3"}
]
```

### 批量出图

```bash
python $SKILL/scripts/agnes_gen.py --mode batch --project $PROJ --tasks tasks.json
```

已存在的文件会自动跳过（断点续跑），加 `--force` 才覆盖。

### 批量抠图 + 图层

```bash
for f in $PROJ/assets/*_full.png; do
  n=$(basename $f _full.png)
  $PY $SKILL/scripts/build_layers.py matte --src $f --out $PROJ/assets/$n.png
done
```

### 逐卡建卡

```bash
for id in 01 02 03; do
  mkdir -p $PROJ/cards/$id && cp $PROJ/assets/{01,02,03}.png $PROJ/cards/$id/assets/ 2>/dev/null
  python $SKILL/engines/rui/scripts/run_pipeline.py --project $PROJ/cards/$id --skip-npm
done
```

---

## 关键环境

| 用途 | 路径 |
|---|---|
| rembg / Pillow / numpy | `$PYTHON_EXE`（隔离 venv 的 `Scripts/python.exe`；Windows 用 `Scripts` 不是 `bin`） |
| 像素 logo 动效 | 本仓库 `skills/groups/pixel2motion-skill/` |
| Blender（已下载可复制） | `$BLENDER_PATH`（任意 `tools/blender-4.5.x-windows-x64/blender.exe`） |

复制已下载的 Blender 到新项目 `tools/` 能省掉 300MB 下载：
```bash
cp -r <已有项目>/tools/blender-4.5.15-windows-x64 $PROJ/tools/
```

## 已有成品参考（作者环境示例，非仓库内容）

作者本机项目目录（路径因人而异，用你自己的 `$CARD_PROJECTS`）：

- `99-legend-card` —— 单图镭射分层卡，验收 33/33 全绿
- `99-cp-lenticular` —— 光栅双形态卡
- `99-batch-19` —— 19 张批量 POM 闪卡
