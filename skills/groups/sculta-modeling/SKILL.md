---
name: sculta-modeling
description: 用 Sculta（纯 Rust 无头三维建模引擎，原名 Forma）秒级生成水密参数化实体——机械零件、外壳、支架、齿轮、螺纹、管路、法兰、卡扣、3D打印件、注塑模具、CAD 导出。触发词：3D建模、建模一个、参数化建模、水密实体、STL、STEP、3MF、GLB导出、3D打印件、外壳设计、支架、机构件、散热片、工装夹具、开孔、倒角、布尔运算、薄壁、卡槽、散热孔阵列、装配间隙、公差检查、AI工控机结构件。
agent_created: true
source: https://github.com/wrong-nebula/sculta
---

# Sculta 参数化建模

用声明式管道语言（Sculta-Pipe）生成**水密、流形、可直接进 CAM** 的实体几何。
一次 `eval` 几毫秒到几十毫秒，无需 GPU，无需装 953MB Blender。

## 何时用 / 何时不用

**适合**：
- 参数化实体：外壳、面板、支架、底座、卡扣、法兰、齿轮、螺纹、管路、散热片
- 需要布尔运算（开孔/挖槽/切孔阵列）
- 需要薄壁（shell）、倒角、抽壳
- 要导出 STEP（进 SolidWorks/UG）/ STL（3D 打印）/ 3MF（切片）/ GLB（Web 预览）
- 需要**工程判断**：壁厚够不够？两个件会不会干涉？间隙够不够？

**不适合**：
- 角色、雕塑、软表面 → 用 AI 生图 + 网格生成
- 需要**材质节点/着色器**（程序化纹理、辉光、镭射）→ Sculta 只有平铺 PBR 常量
- 贴图绘制、UV 烘焙、光追级渲染 → 交回 Blender
- 运动学、动画、物理仿真 → 不支持
- 骨骼绑定 → 不支持

## 安装与调用

**推荐：直接用 `scripts/sculta.sh`**，它会自动走已缓存包的 `sculta.mjs`，比 `npx` 快约 15 倍。

```bash
bash scripts/sculta.sh spec                    # 语言速查
bash scripts/sculta.sh eval --scene --out part.glb --render part.png script.sculta
bash scripts/sculta.sh lint --json script.sculta
```

裸调用（不依赖脚本）：
```bash
npx -y sculta-3d spec          # 语言速查（~485 token）
npx -y sculta-3d eval --strict --out part.glb --render part.png <<'EOF'
...Sculta-Pipe 代码...
EOF
```

⚠️ **性能实测（本机，2026-12-13）**：
| 调用方式 | 耗时 |
|---|---|
| `npx -y sculta-3d eval` | 4.5 ~ 5.6 秒（**npx 解析层是瓶颈**）|
| `node <pkg>/bin/sculta.mjs eval` | 0.31 ~ 0.36 秒 |
| 引擎内核求值本身 | 15 ~ 37 毫秒 |

官方 benchmark 说的"15.3ms 冷启动求值"指的是**内核**耗时，不含 npx 启动。批量建模务必走直连路径。

原生二进制（更快，需 cargo）：`cargo build --release` → `./target/release/sculta`

MCP（迭代建模推荐，4 个工具共 900 token schema）：
```json
{
  "mcpServers": {
    "sculta": {
      "command": "npx",
      "args": ["-y", "-p", "sculta-3d", "sculta-mcp"]
    }
  }
}
```

Windows 上 npx 首次运行会把 WASM 包缓存到本机 npm-cache（如 `%LOCALAPPDATA%\npm-cache\_npx\<hash>\node_modules\sculta-3d\`），之后直接复用缓存；也可用 `sculta-mcp`（MCP 模式，见上文配置）。

## 核心工作流

**一次把整个零件写完，别一个图元一轮。**

```bash
npx -y sculta-3d eval --strict --critique --scene \
    --out part.step --render part.png --draw part.svg <<'EOF'
units("mm")
# 参数化：标量在脚本内持久
W = 120; H = 80; D = 25; T = 2.0
body = box(W, H, D)
  | shell(T, open_top=false)
  | bevel(edges=all, w=0.5)
  | mat("housing", color=(0.22,0.24,0.27), metallic=0.1, roughness=0.55)
# 散热孔阵列：用列表推导一次挖完
holes = [cyl(2.5, D+2, at=[(x, y, 0)]) for x in range(-40, 41, 10) for y in range(-25, 26, 10)]
body = body | cut(holes)
EOF
```

### 六个必须记住的规则

1. **`--scene` 必须带**。不带只导出**最后一个**修改的部件，多部件装配体会丢件。
2. **Z-up 内部坐标系**，glTF 导出自动转 Y-up。默认单位是**米**——做 mm 件先 `units("mm")`。
3. **严格模式默认开**。`--strict` 下任何非流形结果（`WT!=ok` / `NM>0`）**自动回滚**，不会产出坏文件。布尔近似会报 `SCULTA_BOOLEAN_APPROXIMATE` 并 exit 3。
4. **临时件加 `_` 前缀**（`_tmp = ...`），不会污染 `scene.parts`，也不进导出。
5. **注释用 `#`**，`//` 是整除，不是注释。
6. **别为了导出而把部件 `add` 合并**——用 `--scene` 导出，材质和部件关系才正确。

## 语法限制（官方文档未写，本机实测踩坑）

这三条会让 Agent 直接卡住，务必记住：

| 限制 | 现象 | 正确写法 |
|---|---|---|
| **列表推导不支持双层 `for`** | `ERR: expected ']', got identifier 'for'` | 拆成多个一维行：`row1 = [...] for x in range(...)`；`row2 = [...] for x in range(...)`；`rows = row1 + row2`（或逐行 `add`）|
| **`cut()` / `union()` 只接受单个网格** | `ERR: \| cut(): expected mesh` | 多刀具先用 `add()` 合并成一个网格，再切：`_tool = cyl(...) \| add(cyl(...))`；`body = body \| cut(_tool)` |
| **列表相加 `a + b` 不被支持** | `ERR: arithmetic: expected number` | 用 `add()`（几何）或拆成多行逐个处理 |

补充（2026-12-13 实测补充）：
- **所有图元以原点为中心**，`move` 是平移不是底面对齐。立柱要 `move(..., h/2)` 才落在 z=0
- **`extrude2d` 的 `holes=` 最多 32 孔**。多孔板改用 `cyl()` 逐个 `add()` 合并再 cut（112 孔约 2 秒）
- **`thread(r_minor, r_major, pitch, turns)`** 是最小径在前；单半径写法 `thread(r, pitch=, turns=)`
- **宏名不能撞内置算子**（`tube` 是内置的 → `cannot redefine built-in`）
- **刀具变量必须加 `_` 前缀**，否则会作为命名部件进 STEP/GLB 导出（STEP 可达 11MB）
- `bevel(edges=all, segs=2)` 会回退到单段倒角并打印 WARN（不是静默的）

## 验证与检查

`eval` 返回的 diff 直接读，不要另开一轮去查：
- `WT=ok` 水密通过、`NM=0` 无非流形边
- `bbox` / `size` 尺寸对不对
- `vol` 体积
- `g` 欧拉示性数（ genus），检查有没有意外的洞

工程判断（零 token，工具自己算）：
```bash
npx -y sculta-3d lint --json part.sculta     # 壁厚、间隙、干涉、装配接触图
npx -y sculta-3d inspect part.stl              # 几何事实：平面、孔、最小/中位壁厚、对称性
```

语义查询：`clearance(a, b)` 两件间距、`section(part, z)` 截面、`features(part)` 几何事实提取。

## 导出格式

| 格式 | 用途 | 保留材质 |
|---|---|---|
| `.step` | AP214 B-Rep，CAD 主力格式 | — |
| `.stl` | 3D 打印切片 | 否 |
| `.3mf` | 打印（带单位） | 否 |
| `.glb` | Web/Three.js 预览 | 是（PBR 因子） |
| `.blend` | 需本地 Blender 桥接（单向） | 是 |
| `.png` | 四视图工作室预览（~2.8ms，零 GPU） | — |
| `.svg` | 带尺寸标注的工程图 | — |

⚠️ **GLB 往返**：PBR 标量因子（baseColor/metallic/roughness/emissive/transmission/ior）保留，
baseColor/emissive 贴图原样复制，但**法线贴图、金属-粗糙贴图、AO 贴图会被丢弃**。
骨骼/动画/相机/灯光导入时也丢弃。

## 语义选择器（别用顶点索引）

```
vertical  top_rim  bottom_rim  outer_rim  top  bottom  sides  front  back  left  right  all
```
这是 Sculta 相对 bpy 最大的优势——**Agent 不会写错顶点索引**。

## 许可边界（重要）

Sculta 是 **GPL-3.0-or-later**。

- ✅ 内部使用、收费服务、卖软件本身——都允许
- ✅ **用它生成的模型/导出文件不受传染**，产出物是你的
- ⚠️ 把 Sculta 嵌进闭源产品一起分发 → 衍生整体必须以 GPL 开源
- ⚠️ 进程隔离调用（CLI/HTTP 走 stdin-stdout）通常不算衍生，但边界模糊
- ✅ 单独做成 Agent 技能供自己使用，不构成分发

本技能不 vendor Sculta 二进制，只通过 npx 调用——保持进程隔离。

## 参考

- [references/sculta-pipe.md](references/sculta-pipe.md) — 完整语言参考（算子、图元、选择器、主题）
- [references/engineering.md](references/engineering.md) — 工程实践：单位、公差、壁厚、装配、导出策略
- [references/compare-blender.md](references/compare-blender.md) — 与 Blender bpy 的实测对比与选型
