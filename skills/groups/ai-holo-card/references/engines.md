# 三引擎详细对照

## rui —— 分层全息（默认）

**来源**：[HRuiCcc/RuiC-card-skill](https://github.com/HRuiCcc/RuiC-card-skill)（MIT）
**目录**：`engines/rui/`

### 图层栈

| 图层 | 文件 | 职责 | 深度 |
|---|---|---|---|
| subject | `subject.png` | 角色主体，真透明 alpha | `subjectDepth` 0.4 |
| effects | `effects.png` | 预切装饰叠层，浮在主体与文字之间 | `effectsDepth` 0.5（负值下沉）|
| background | `background.png` | 不透明环境 | `backgroundDepth` −0.25 |
| lineart | `lineart.png` | 白底深色轮廓，驱动轮廓内辉光 | 跟随主体 |
| text | `text.png` | 排版与卡面家具，**查看器不采样视差** | 0 |

**同深度会融成一块平面，视差就读不出深度了** —— 这是卡片看起来"平"的头号原因。每层给不同深度。

### 参数调优

```json
"parameters": {
  "subjectScale": 1.25,     // 主体放大倍率
  "subjectDepth": 0.4,      // 主体前后位移
  "backgroundDepth": -0.25, // 背景后移
  "effectsScale": 1,
  "effectsDepth": 0.5,
  "foil": 0.65              // 镭射强度，0.65 是保住脸部的平衡点
}
```

`foil` 超过 0.85 会把脸洗掉。背景深度不要超过 −0.4，再深背景就完全糊成色块。

### 视差数学（不要改坏）

```
(p − 0.5)·s + 0.5 + uView.xy / max(|uView.z|, 0.35) · d · 0.14
```

视线方向要转到卡片平面再除以有界的法线分量，两侧用同一个表达式。
只做 UV 居中 + 法线变换是不够的，那样不是真视差。

### 材质要点

- 主体 BSDF 的 emission 保持黑色；金属度=1、粗糙度=1 按设计要求
- 镭射是**材质不是画上去的**：映射波纹（wave scale ≈0.55，distortion 7，mapping Y ≈32°）
  + 粉→黄→蓝→白的色带 + Overlay 混合
- **光谱相位必须跟随视角**。只跟时间走的相位看起来像循环视频，不是镭射
- 条纹 emission 与去饱和阈值化的线稿 emission 是**两个独立节点**。
  线稿节点可以用 strength 40，但必须稀疏遮罩，否则会吃掉底下的印刷细节
- **不要把镭射效果烘进画里**。图里已经有彩虹扫光和闪粉，材质就没东西可做，视差平面会糊成浆糊

### 命名契约

导出几何体时材质名必须是 `web_front` / `web_edge` / `web_back` / `web_gold`；
浮雕模式额外加 `web_subject` / `web_effects` / `web_text`。
页面用这些名字做 UV 合成，与 Blender 节点图匹配。

**导出真实卡牌几何体** —— 绝不能把平面截图当导入模型交出去。

glTF 的 Y-up 转换会改变 Blender 局部轴。要在**规范的卡牌根坐标系**里算 `uView`，
而不是转换后的正面 mesh 坐标系，并且只还原一次导出的 V 坐标。
**两个翻转方向都要测** —— 有一个会糊 UV 或反转视差。

---

## lenticular —— 光栅双图

**来源**：[EverettFish/holo-card-studio](https://github.com/EverettFish/holo-card-studio)（MIT）
**目录**：`engines/holo-card-studio/`

同仓库还有一条 holographic 路线，功能与 rui 高度重叠，优先用 rui（多了 effects 层与棋盘格转 alpha）。

### 图层

| 图层 | 文件 |
|---|---|
| A 帧 | `image_a.png` |
| B 帧 | `image_b.png` |
| 文字 | `text.png` |
| 线稿 A/B | `line_a.png` / `line_b.png`（由 `prepare_fx.py` 用 Blender 合成器 SOBEL 提取）|

### A/B 身份锁定

生成 B 时**必须以 A 为参考做图生图编辑**，在提示词里重复这些不变量：
脸部结构、头发/毛发、服装锚点、比例、镜头、裁切、身体尺度、主要剪影。

只改：表情、状态专属服装细节、光线、氛围、动作特效。

例（善→恶双形态）：
```
Edit the reference image: keep the SAME face position, SAME body scale,
SAME head center, SAME camera angle, SAME crop, SAME canvas dimensions,
and the SAME central silhouette. Replace X with Y in the EXACT SAME pose
and position. Change only the state: ...
```

### 规整与对齐检查

```bash
# project 是位置参数，不要写 --project
python engines/holo-card-studio/scripts/lenticular/prepare_pair.py <proj> \
    --a <proj>/assets/image_a.png --b <proj>/assets/image_b.png
```
两图规整到同一画布，并输出构图相关性打分（1 = 完全同构，≈0 = 无关）。
相关性太低说明 B 没锁住构图，重出 B。

---

## holo3d —— POM 浮雕

**来源**：[keyzf/holo3D-card](https://github.com/keyzf/holo3D-card)（MIT）
**目录**：`engines/holo3d/`（只含 frontend/dist + public + src + server，node_modules 不收）

### 特性

- 14 步 GLSL 光线步进 POM，双线性插值 + RGB 色散
- 128×180 高密度卡面 + 双边深度滤波（消锯齿与阶梯撕裂）
- 边缘锚定：卡面周界强制 Z=0，任何视角外框都是直的
- 纯前端，不装 Blender

### 何时用

要**真实浮雕起伏**和色散时。分层视差做不出这种"凸起来"的效果。

### 用法

前端 dist 已构建好，配 `frontend/public` 里的示例素材。
高度图/深度图生成见 `99-batch-19` 项目的 `gen_depth.py` / `gen_heightmap.py` 思路：
从主体 alpha 推出高度场（高斯模糊 alpha 做距离变换，边缘处渐变形成浮雕斜面）。

---

## 三者对比速查

| | rui | lenticular | holo3d |
|---|---|---|---|
| Blender | 需要 | 需要 | 不需要 |
| 图层数 | 5 | 4 | 1-2 |
| 视差 | 有 | 无（换图） | 有（浮雕） |
| 形态切换 | 无 | 有 | 无 |
| 加工时长 | 中 | 中 | 低 |
| 出图成本 | 2 张 | 2 张 | 1 张 |
| 适合 | 角色收藏卡 | 一念神魔/双形态 | 单图冲击力卡 |
