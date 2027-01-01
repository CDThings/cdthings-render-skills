# Sculta-Pipe 语言参考

## 语法

```
name = expr | op | op
```
多行 `|` 可续写。编辑后赋回原名：`plate = plate | cut(tool)`。
无命名部件时，独立网格成为 `result`。列表可当布尔并集：`union([a, b, c])`、`plate | cut(_holes)`。

注释：`#` 到行尾。`//` 是整除。**不支持块注释**。

## 参数化

- **标量**：脚本内持久，`m = 2.0`
- **宏**：`def name(p1, p2=default) = expr`
- **列表推导**：`[expr for i in range(n)]`，`range(stop)` / `range(start, stop)` / `range(start, stop, step)`
  - ⚠️ **不支持双层 `for`**（`[expr for x in .. for y in ..]` 会报 `expected ']', got identifier 'for'`）。
    二维阵列要先用单个推导生成坐标元组列表，再单层推导建几何：
    ```python
    coords = [(x, y) for x in range(3) for y in range(2)]   # ❌ 同样不支持
    ```
    正确做法是**分开两层**，先列出 X 再对每个 X 展开：
    ```python
    xs = [x*10 for x in range(3)]
    ys = [y*10 for y in range(2)]
    cells = [(x, y) for x in xs for y in ys]                # ❌ 仍不行
    ```
    → 只能用**嵌套推导表达式的组合**或**显式循环语法**（若存在）。实测最稳的是把二维阵列拆成若干个一维阵列，用 `add` 合并：
    ```python
    row1 = [cyl(3.0, 4.0, at=[(x, 0, 0)]) for x in range(-130, -30, 14)]
    row2 = [cyl(3.0, 4.0, at=[(x, 14, 0)]) for x in range(-130, -30, 14)]
    vents = row1 + row2
    ```
- **网格列表**：`[cyl(0.1, 1, at=(i,0,0)) for i in range(5)] | flat()` —— 布尔并集
- **局部临时件**：`_tmp = ...` 不进 `scene.parts`，不进 `scene: true` 导出
- **删除**：`del("name")`

## 数学函数

`+ - * / % sqrt sin tan asin acos atan atan2 abs pi floor ceil round min max clamp pow rand(i, seed=0)`

`%` 是 Python 式向下取整（`-1 % 3 == 2`）。
`rand(i, seed)` 是确定性哈希，返回 `[0,1)`：
- `at=[(i % 3, floor(i / 3), 0) for i in range(12)]` → 网格阵列
- `at=[(rand(i, 1), rand(i, 2), 0) for i in range(n)]` → 可复现散布

## 图元

```
box(sx, sy, sz)
cyl(r, h, segs=32, axis=z)      # [6: 6棱柱]
cone(r0, r1, h)
sphere(r)
torus(R, r)
pipe(ro, ri, h)
revolve([(r,z),...], segs=32)
extrude2d([(x,y),...], z0, z1, holes=)
loft([(z,[(x,y),...]),...], t=0)
sheet([[(x,y,z),...],...], t=0.02, closed=false)
gear(z, m=, h=, bore=)
arc_tube(center=, rx=, rz=, start=-90, end=90, r=)
tube([(x,y,z),...], r=)
thread(r0, r1, pitch=, turns=)
text3d("T", height=, depth=)
```

通用 kwargs：`at=(x,y,z)` 或 `at=[(x,y,z),...]`（批量）、`z0=Z`、`rot=(rx,ry,rz)`。
图元默认以 `(0,0,0)` 为中心。

### ⚠️ 三个关键行为

**1. 所有图元以原点为中心，`move` 是平移不是底面对齐**
```python
col = sqtube(470) | move(0, 0, 235)   # ✅ 底面落在 z=0
col = sqtube(470) | move(0, 0, 0)     # ❌ 一半埋在 z=0 以下
```

**2. `extrude2d` 的 `holes=` 最多 32 孔**
超过上限会报 `extrude2d exceeds maximum of 32 holes`。
多孔板（洞洞板、冲孔阵列）改用 `cyl()` 逐个 `add()` 合并成一把刀再 `cut()`：
```python
_tool = cyl(3.0, 10.0, at=[(12.5, 12.5, 0)])
_tool = _tool | add(cyl(3.0, 10.0, at=[(37.5, 12.5, 0)]))   # 112 孔耗时约 2 秒
board = box(350, 200, 3.0) | cut(_tool)
```

**3. `thread()` 的参数是 (r_minor, r_major, pitch, turns)**
```python
screw = thread(3.8, 5.0, pitch=1.5, turns=24)   # M10 粗牙
screw = thread(6.0, pitch=1.5, turns=20)        # 单半径 = 大径近似
```
螺纹原点在中段起点，用 `move` 定位。螺纹本身很吃面数（24 圈约 3600 面）。

**4. 宏名不能撞内置算子**
`def tube(...)` 会报 `cannot redefine built-in 'tube'`。
自定义宏用不易撞名的名字（`sqtube`、`mkflange`）。

## 操作符

```
add(b, at=)          cut(b, at=)          intersect(b)
mirror(x|y|z)        array(n, step)        radial(n, r=, axis=z)
shell(t, open_top=true)                    subsurf(levels=1, crease=false)
bevel(edges, w, segs=1) [vertical|top_rim|bottom_rim|outer_rim|sharp|all]
extrude(faces, d)    inset(faces, amt, depth=0) [top|bottom|sides|all]
move(x,y,z)          rot(rx,ry,rz)        scale(sx,sy,sz)
align(x|y|z, min|center|max, val)          on(base)
align_z0(z)
mat(name, color=(r,g,b[,a]), metallic=0, roughness=0.5, alpha=1,
    emissive=(r,g,b), transmission=0, ior=1.5, double_sided=false)
color(r,g,b[,a])     smooth(angle=35)      flat()
group(path)          inst(p, at=, rot=, group=)
units("mm")          [m|cm|mm|um|in|ft]
clearance(a, b)      section(part, z)      features(part)
```

`shell` 默认 `open_top=true`——**做封闭外壳必须显式写 `open_top=false`**。

## 语义选择器

```
vertical  top_rim  bottom_rim  outer_rim
top  bottom  sides  front  back  left  right  all
```

`mat()` 的 `faces=` 参数同样接受这些选择器，可以按面分材质。

## 坐标系与单位

- 内部 **Z-up**、右手系。glTF 导出自动转 Y-up（`[x, z, -y]`）
- 默认单位 **1.0 = 1 米**
- `units("mm")` 或 `sculta eval --unit mm` 设定
- `.3mf` / `.step` 携带单位；`.glb` 缩放为米；`.stl` / `.obj` 保持模型单位

## 主题（`sculta spec --topic <t>`）

| 主题 | 内容 |
|---|---|
| `deform` | solidify、deform |
| `curves` | bezier、nurbs、sweep |
| `uv` | unwrap、decimate |
| `remesh` | remesh、bisect、load |
| `scene` | group、inst |

GBNF 约束解码语法：`sculta spec --gbnf`

## 尺寸约 485 token

`sculta spec` 输出核心语言参考，约 485 token —— 这就是 Sculta 相对 bpy 的 token 优势来源：
**模型描述本身很短**，一个零件通常几行，而等效 bpy 脚本要几十行。

## 已知限制

- `bevel(edges=all, segs=2)` **只支持棱柱/边缘，2 段会回退到单段倒角**（有 WARN 提示）
- 布尔在共面重叠时可能报近似并回滚；用 `--no-strict` 可查看但输出会被拒
- 导入 `.glb` 会丢弃法线/切线/骨骼/动画/相机/灯光（法线在导出时重新计算）
- `.blend` 导出是**单向**的，需要本地 `BLENDER_BIN`
