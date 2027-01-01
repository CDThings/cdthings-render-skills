# Sculta vs Blender bpy — 实测对比

本机实测（2026-12-13，Windows，WorkBuddy 沙箱）：Sculta 走 `npx -y sculta-3d`（WASM），Blender 走 4.5.15 便携版。

## 官方 benchmark（项目方自测，未独立复现）

| 指标 | Headless Blender 5.3 (bpy) | Sculta | 改善 |
|---|---|---|---|
| 冷启动求值 + GLB 导出 | 1,306.8 ms | 15.3 ms | ~77–89× |
| 完成 token（12 模型均值） | 294,661 | 84,551 | 3.49× 更少（最高 15.5×） |
| 通过率 Pass@3（12 模型 / 9 家实验室） | 79.1% | 95.5%–100% | +16.4 pp |
| 安装体积 | 953 MB | ~1.7 MB（native）/~0.8 MB（WASM） | ~530× |
| 峰值内存 RSS | 223 MB | 6–14 MB | ~16–36× |
| MCP schema 预算 | — | 900 `o200k` token（4 工具） | — |

**这些数字是项目方的**，README 与 `docs/EXTENDED_BENCHMARK_REPORT.md` 里明确提示需第三方复现。

## 本机实测

| 项目 | Sculta | Blender 4.5.15 |
|---|---|---|
| 安装 | `npx -y` 零安装（WASM 已缓存 npm 目录） | 便携版 300MB+（已有则复制 `tools/`） |
| 脚本规模（同零件） | **134 行 / 7.8KB** | 229 行 / 8.5KB |
| 卡体建模耗时 | 36.85 ms | 秒级（含场景初始化、材质、灯光） |
| **端到端（含启动）** | **0.31~0.36 s**（直连 CLI）/ 4.5~5.6 s（npx） | 3.5~3.7 s（含布尔+导出+渲染） |
| 结果 | `WT=ok NM=0` 水密流形 | 水密 |
| GLB 材质名 | `web_gold` 保留，PBR 因子完整 | 需 `export_web.py` 手工映射 |
| 内置渲染 | 纯色四视图（~2.8ms，零 GPU） | Cycles/EEVEE 路径追踪 + 真实光照 |
| 工程检查 | ✅ `lint` 零成本报装配干涉 | ❌ 无 |
| STEP/STL/3MF/SVG工程图 | ✅ | ❌ 未实现 |

### ⚠️ 官方 benchmark 没说的：npx 是瓶颈

官方说的"15.3ms 冷启动"指**引擎内核**。实际调用：
- `npx -y sculta-3d eval` → **4.5~5.6 秒**（npx 解析层）
- `node <pkg>/bin/sculta.mjs eval` → **0.31~0.36 秒**（快 15 倍）

批量建模务必走直连路径。本技能 `scripts/sculta.sh` 已做自动选择。

## 双案例实测结论（2026-12-13）

### 案例一：全息卡（材质重）→ Sculta 无收益

rui 引擎 `build_card.py` 341 行统计：**几何 11 处调用，着色器 61 处调用**。
Sculta 能覆盖几何，完全无法覆盖着色器（镭射波纹、相位跟随视角、墨线 emission、
Voronoi 星光、合成器雾光）。实测 Sculta 只做出灰色卡板，无贴图无镭射。

### 案例二：工控机外壳（几何重）→ Sculta 明显占优

300×200×120mm 壁挂机箱，56 孔散热阵列 + 4 接口孔 + 4 安装柱 + PCB 导柱 + 理线孔 + 4 脚：
- Sculta 134 行 / 0.31s / 水密全过 / STEP+STL+3MF+SVG 工程图齐全
- bpy 229 行 / 3.5s / **GLB 残留 63 个刀具节点**（boolean 只删传入对象，副本不删）

### Sculta lint 发现的真实装配缺陷（bpy 完全发现不了）

```
lint[WARN|PART_INTERSECTION]: body<->posts: parts volumetrically interpenetrate
lint[WARN|PART_INTERSECTION]: body<->feet: parts volumetrically interpenetrate
lint[WARN|FLOATING_SHELL]: posts: 4 disconnected shells in one part
```

M4 安装柱和支撑脚与箱体干涉——**这是装配设计缺陷，模型做得出来但装不起来**。
零 token 的确定性工程判断，这是 Sculta 相对 bpy 最被低估的价值。

## 选型决策

**选 Sculta**：
- 参数化实体（外壳/支架/工装/齿轮/法兰/管路）
- 布尔运算密集（开孔阵列、挖槽）
- 需要工程判断（壁厚/干涉/间隙）——它自带确定性 lint，不烧 token
- 要 STEP/STL/3MF 进 CAM
- 资源受限环境（边缘设备、CI、容器、无 GPU）
- Agent 要**一次性**把零件写完（声明式管道天然适合）

**选 Blender**：
- 需要材质节点/程序化纹理/合成器辉光
- 需要路径追踪级渲染
- 需要骨骼/动画/物理
- 需要 `.blend` 作为可编辑交付物
- 已有 Blender 生态（插件、资产库、bpy 脚本资产）

## 关键差异

### 1. 失败模式不同

- **bpy**：Agent 写脚本 → 报错 → 重写 → 再跑。冷启动 1.3s 每次重试都要付。容易进入"写代码—崩—重写"循环烧 token。
- **Sculta**：严格模式下非流形结果**自动回滚**，事务性。失败不会留下坏文件，但也不会自动帮你修。

### 2. 表达密度

一个带孔阵列的外壳，Sculta 约 6-8 行；等效 bpy 约 40-60 行。
这是 token 差距的主要来源（描述本身短，不是模型简单）。

### 3. 语义选择器

Sculta 用 `top_rim` / `outer_rim` 这类语义选择器，**Agent 不会写错顶点索引**。
bpy 要拿 `bmesh` 的顶点序号，AI 写错就是错位或崩溃。

### 4. 几何 vs 着色器的分工

这是本项目 `ai-holo-card` 技能的核心观察：
一张全息卡的 Blender 构建里，**几何调用 11 处、着色器调用 61 处**。
Sculta 能替代那 11 处几何，但完全无法覆盖那 61 处着色器
（镭射波纹映射、相位跟随视角、墨线 emission、Voronoi 星光、合成器雾光）。

所以：**Sculta 不是 Blender 的替代品，是 Blender 的前置补充**。
参数化实体用它，材质渲染留给 Blender。

## 许可

Sculta 是 **GPL-3.0-or-later**。

- 内部使用 / 收费服务 / 卖软件本身 → 允许
- **生成物不受传染**，产出模型是你的
- 嵌入闭源产品分发 → 衍生整体须 GPL 开源
- 进程隔离调用（CLI/HTTP）通常不算衍生，边界模糊
- 做成 Agent 技能自用 → 不构成分发

## 一句话

**参数化实体用 Sculta，材质与渲染用 Blender。**
在 `ai-holo-card` 这类"材质重于几何"的产线里，Sculta 帮不上忙；
在工装夹具、外壳、导轨这类"几何重于材质"的活里，Sculta 是碾压性的。
