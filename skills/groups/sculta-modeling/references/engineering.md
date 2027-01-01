# 工程实践

## 单位

**默认是米，做 mm 件必须显式声明**：
```bash
sculta eval --strict --unit mm ...
# 或脚本内 units("mm")
```
漏了这步，`.step` 打开是 0.12m 而不是 120mm——CAM 里直接报废。

导出后单位归属：`.3mf`/`.step` 携带声明的单位；`.glb` 永远缩放到米；`.stl`/`.obj` 保持模型单位。

## 壁厚

薄壁件用 `shell(t, open_top=false)` 抽壳。但注意：

- 抽壳后**必须检查最小壁厚**——`features(part)` 或 `inspect` 会报告 `min/p01/med wall thickness`
- 抽壳会让内腔跟随外形，尖角处壁厚会变薄
- FDM 打印建议壁厚 ≥1.2mm（PLA），≥0.8mm（树脂）
- 金属钣金/CNC 铣削按图纸，铣削最小壁厚通常 ≥1.5mm

## 装配间隙

```
clearance(a, b)    # 两件间距
```
实际设计里：
- 滑配合 0.1~0.2mm
- 压配 0~0.05mm
- 卡扣要留 0.3mm 以上的倒扣角度余量
- 热胀冷缩件按材料算（铝 23×10⁻⁶/K，钢 12×10⁻⁶/K）

`lint` 的接触图会报 `INTERSECTING` / `CONTACT` / `NEAR_GAP` / `DISJOINT` 四个状态。

## 布尔开孔

阵列开孔用列表推导，一次挖完。**注意 Sculta 列表推导不支持双层 `for`**，
二维阵列要拆成多个一维行再拼接：
```python
row1 = [cyl(r, D+2, at=[(x, -50, 0)]) for x in range(-130, -30, 14)]
row2 = [cyl(r, D+2, at=[(x, -36, 0)]) for x in range(-130, -30, 14)]
row3 = [cyl(r, D+2, at=[(x, -22, 0)]) for x in range(-130, -30, 14)]
holes = row1 + row2 + row3
body = body | cut(holes)
```
要点：
- **刀具必须穿透**（高度给 D+2），不穿透会导致非流形
- 孔之间的壁厚要留够，否则布尔会切出细桥
- 孔位用 `range` 对齐到网格，避免手写出错位
- 拼接过长的列表会变慢，行数多时拆成多次 `cut` 调用更快

## 倒角

```
bevel(edges=all, w=0.5)              # 单段倒角
bevel(edges=top_rim, w=0.3, segs=2)  # 2 段仅支持棱柱/边缘
```
**`segs=2` 对曲面边会回退到单段**（会打印 WARN）。圆角弧度大时要么用 `subsurf`，要么接受单段倒角。

注塑件几乎都要倒角（拔模斜度），否则脱模挂料。

## 抽壳方向

`shell(t, open_top=true)` 默认开顶。做封闭箱体写 `open_top=false`。
做带盖子的盒子：主体开顶 + 单独一个盖子件，导出时用 `--scene` 一起导出。

## 材质

Sculta 只有平铺 PBR 常量，没有节点图：
```python
mat("alu", color=(0.62,0.64,0.66), metallic=0.9, roughness=0.35)
mat("abs", color=(0.10,0.11,0.13), metallic=0.0, roughness=0.65)
```
- `metallic` 1.0 = 金属，0 = 塑料
- `roughness` 越低越亮面，喷砂阳极氧化用 0.5~0.7
- `emissive` + `emissive_strength` 做指示灯
- `alpha` < 1 自动写 glTF `alphaMode:"BLEND"`
- `transmission` + `ior` 做透明件（亚克力 IOR 1.49）

**没有贴图**。需要贴图就在 GLB/STEP 之后回到 Blender 或直接在 CAD 里贴。

## 导出策略

| 目的 | 用 |
|---|---|
| 进 SolidWorks / UG / CATIA | `.step` |
| 3D 打印切片 | `.stl` 或 `.3mf`（3MF 带单位更好） |
| Web 预览 / 分享 | `.glb` + `--render x.png` |
| 工程图存档 | `--draw x.svg`（带尺寸标注的矢量图） |
| 继续在 Blender 里改 | `.blend`（需本地 Blender 桥接，单向） |

**多部件一定带 `--scene`**（CLI）或 `scene: true`（MCP），否则只导出最后一个部件。

## 尺寸草图与工程图

```bash
sculta draw --out blueprint.svg part.sculta
```
输出 1200×900 矢量工程图，带尺寸标注。给客户看方案时比截图专业。

## 常见返工点

1. **忘了 `--scene`** → 装配体只剩一个件
2. **忘了 `units("mm")`** → CAM 里尺寸差 1000 倍
3. **`shell` 忘了 `open_top=false`** → 想做封闭盒结果开了顶
4. **刀具没穿透** → 非流形，严格模式直接回滚（这是好事，文件没坏）
5. **布尔近似报错 exit 3** → 共面重叠，改刀具尺寸或位置重试
6. **`bevel(seg=2)` 静默回退** → 看 WARN，不是静默的
7. **临时件忘了 `_` 前缀** → 污染导出，多出意外部件
