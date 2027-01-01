# Agnes 提示词配方

Agnes Image 2.5（`agnes-image-2.5-flash`）出图配方。参数默认 `size=2K`、`ratio=2:3`（竖版 1664×2496）。

## 通用风格后缀

用户明确否决过"灰度/复古/莫兰迪/阴影重"的方向。**每次出图都要带上**：

```
Style: high-saturation vibrant colors (NOT grayscale, NOT vintage, NOT muted Morandi).
Lighting: uniform soft frontal light, overall high-key bright, NO vignette,
NO dark cinematic shadows, NO heavy shadows on the floor.
Output: ONE complete clean high-detail digital painting, single image,
no border, no watermark, no text, no checkerboard, no grid lines. Vertical 2:3.
```

## 背景层

关键：**中央 70% 安静、低对比**，只有外三分之一有色彩与细节。否则主体压不出来。

```
An empty cozy warm interior scene background, NO animals, no people, no text,
no characters, no objects in the center. Style: high-saturation vibrant color palette
(NOT grayscale, NOT vintage, NOT muted Morandi). Composition: <场景描述>.
The CENTRAL region (roughly 70% of the middle of the canvas) is kept QUIET, soft,
and low-contrast so that a subject placed in the center will stand out;
only the outer thirds have color and detail. Lighting: uniform soft warm light,
high-key, no vignette, no cinematic dark edges, no heavy shadows.
Output: a single clean background painting, no border, no watermark, no text,
no checkerboard. Vertical 2:3 portrait.
```

## 主体层

构图要求：主体占画面中部，头在上三分之一、爪/脚在下三分之一，**上下各留 15% 干净背景**给卡面排版。

```
A fluffy cream-white Samoyed puppy (cream-white soft fur, round ears,
black round eyes, small pink nose), lying on its back on a large plush red velvet sofa,
head thrown back in a joyful big laugh: mouth wide open showing two rows of small
white teeth and a pink tongue, eyes squeezed shut in a happy squint, body relaxed
and stretched out, front paws raised slightly toward the chest, a blue bag of potato
chips held loosely in one paw with chips spilling out.
Style: high-saturation vibrant colors (NOT grayscale, NOT vintage, NOT muted Morandi).
Compositional layout: the puppy and sofa fill the CENTER of the frame, head toward
upper-third, paws toward lower-third; LEAVE the top 15% and bottom 15% of the canvas
as clean, simple soft cream background (no distracting objects, no text) reserved
for card typography.
Lighting: uniform soft frontal light, overall high-key bright, NO vignette,
NO dark cinematic shadows, NO heavy shadows on the floor.
Output: ONE complete clean high-detail digital painting, single image, no border,
no watermark, no text, no checkerboard, no grid lines. Vertical 2:3 portrait.
```

## A/B 双形态（B 以 A 为参考）

B 帧**必须**用 `--prompt-b` 配合 A 图做图生图（`agnes_gen.py --mode pair` 自动处理）。
在 B 提示词里逐条重申身份不变量：

```
Edit the reference image: keep the SAME face position, SAME body scale,
SAME head center, SAME camera angle, SAME crop, SAME canvas dimensions,
and the SAME central silhouette. Replace the cream Samoyed puppy with a
silver-white long-haired cat (silver-white fluffy fur, gold-green eyes, pink nose)
sitting in the EXACT SAME pose and position. Change only the state: now a fierce /
malice expression — sharp narrowed eyes, mouth slightly open with small fangs,
low aggressive posture. Replace the warm golden background with a dark hellish
scene: crimson-orange hellfire flames rising behind it, molten ember particles,
ominous dark red-orange atmosphere. Keep the SAME composition and framing as the
reference; do NOT split into left/right halves. Style: high-saturation vibrant,
dramatic but clean, NO grayscale, no checkerboard, no watermark, no text. Vertical 2:3.
```

**不要写进提示词的**（模型做不到，写了也白写）：
- 五角星眼、O 型大嘴、眉飞出脸这类卡通五官 —— 原画风角色做不出，靠体态/服装/道具撑
- "不要写任何汉字" 这类否定约束偶尔会失效，出图后**必须逐张目检**；发现有小字就单张重出

## 图生图保一致性

角色锚点（如 `_anchor.png` 或已出的 `01.png`）传给 `--ref`，
Agnes 会在此基础上重绘，角色识别特征（毛色、耳型、眼色、比例）能保住。

**锚点串味**：锚点里的标志性道具会跟着进新图。换主题重出时，
把锚点中的道具写进提示词的排除项，重出后目检。

## 技术参数

| 参数 | 值 | 说明 |
|---|---|---|
| `size` | `2K` | 卡牌要清晰度，别用 1K |
| `ratio` | `2:3` | 竖版卡牌比例 |
| 模型 | `agnes-image-2.5-flash` | 环境变量 `AGNES_MODEL_IMAGE` 可覆盖 |
| 端点 | `https://apihub.agnes-ai.com/v1/images/generations` | |

响应解析三分支（已封装在 `agnes_gen.py`）：`b64_json` / `url` × `data:` 前缀 / http URL / 裸 base64。
Agnes 偶尔把 base64 塞进 `url` 字段，所以要两个字段都取。

通道阻塞（429/503/402）自动退避重试，上限 60s，**不是失败**，不要中途打断。
