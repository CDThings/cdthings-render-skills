<p align="center">
  <img src="./kanducloud-logo.webp" alt="kanducloud" width="96">
</p>

<h1 align="center">渲染技能合集 · cdthings-render-skills</h1>

<p align="center">
  一条指令，从图片到视频、3D、网页动效，端到端出片。<br>
  把 4 条媒体管线、20 余个技能源摊平成 <strong>378 个可直接执行的技能</strong>，
  装进你的编码助手，说人话就能开工。
</p>

<p align="center">
  <img alt="skills" src="https://img.shields.io/badge/skills-378-0284c7?style=flat-square">
  <img alt="pipelines" src="https://img.shields.io/badge/pipelines-4-0f172a?style=flat-square">
  <img alt="groups" src="https://img.shields.io/badge/groups-21-0f172a?style=flat-square">
  <img alt="zero-dep" src="https://img.shields.io/badge/deps-zero-15803d?style=flat-square">
</p>

<p align="center">
  <img alt="dsh" src="https://img.shields.io/badge/DSH-plugin-38bdf8?style=flat-square">
  <img alt="workbuddy" src="https://img.shields.io/badge/WorkBuddy-tested-38bdf8?style=flat-square">
</p>

<p align="center">
  <a href="https://github.com/deepseek-ai/deepseek-harness" target="_blank">
    <img alt="powered by dsh" src="https://img.shields.io/badge/powered_by-dsh-4D6BFE?style=flat-square&logo=deepseek&logoColor=white" width="121" height="20">
  </a>
  <a href="https://kanducloud.com" target="_blank">
    <img alt="by kanducloud.com: cndo+" src="./kanducloud.svg" width="121" height="20">
  </a>
</p>

<p align="center">
  <a href="https://github.com/CDThings/cdthings-render-skills/stargazers"><img alt="stars" src="https://img.shields.io/github/stars/CDThings/cdthings-render-skills?style=flat-square&label=stars&labelColor=0f172a&color=38bdf8"></a>
  <a href="https://github.com/CDThings/cdthings-render-skills/network/members"><img alt="forks" src="https://img.shields.io/github/forks/CDThings/cdthings-render-skills?style=flat-square&label=forks&labelColor=0f172a&color=94a3b8"></a>
</p>

<p align="center">
  <a href="#核心优势">优势</a> ·
  <a href="#技能全景">技能全景</a> ·
  <a href="#快速上手">快速上手</a> ·
  <a href="#技术手册">技术手册</a> ·
  <a href="#点个赞">点个赞</a><br><br>
  <a href="./README.md">中文</a> ·
  <a href="./README.en.md">English</a> ·
  <a href="./README.ja.md">日本語</a> ·
  <a href="./README.th.md">ไทย</a> ·
  <a href="./README.ru.md">Русский</a>
</p>

---

## 🎯 核心优势

### 我们替你做了「大合集」

这个合集最大的价值，是**我们替你做完了整合工作**，而不是给你 20 多个仓库让你自己拼。

市面上做 3D 渲染的 skill 仓库、做 Blender 的技能库、做 three.js 的方法论、做视频剪辑的 prompt 规范、做网页动效的设计系统……散落在 GitHub 上，各自为政，命名不同、结构不同、触发词不同。你要么一个个 clone 进来手动拼，要么自己从头写方法论——前者费时间，后者费脑。

我们把 **20 余个技能源、4 条管线（图片 / 视频 / 3D / 网页动效）的 378 个技能全部摊平进同一个合集**，统一命名、统一结构、统一触发词，一个入口路由到最窄的技能。你拿到手就能用，不用再花时间整合。

### 跨助手通用：DSH 和 WorkBuddy 都实测过

这套技能不是绑死在某一个产品上的。它是纯 markdown 方法论文档 + 零依赖脚本，在**两个不同的助手里都跑通了完整出片流程**：

- **DSH**（DeepSeek Harness）：作为左侧栏插件安装，会话中 `skill` 工具按需加载；
- **WorkBuddy**：同一批技能已经跑通过完整出片流程——全息收藏卡、表情包、动漫视频包、角色参考板等，全程走本地工具链 + 用户自有 Agnes 模型（Image 2.5 / Video 2.5），不耗 WorkBuddy 自带额度；
- **其他助手**：任何支持 Agent Skills 的助手（Claude Code、Codex、Cursor 等）都能 `npx skills add` 直接复用。

方法论同源，执行靠你本机的工具链，所以换助手不用重写技能。

### 本地优先，可重放

ffmpeg 剪辑、rembg 抠图、Blender 渲染全在本地完成，免费不耗云额度；每个阶段落盘中间产物，坏了从某一段重跑，而不是整条链路重来。

### 验收驱动

视频 ffprobe 抽帧 + 响度、3D 场景 doctor 巡检、前后像素 diff——每一步都有量化门槛，不靠「看着像」。

---

## 📦 技能全景

合集按 4 条管线组织，共 378 个技能。

### 四条管线


| 管线            | 一句话说明                                                                                 | 代表技能                                           |
| :-------------- | :----------------------------------------------------------------------------------------- | :------------------------------------------------- |
| **🖼️ 图片**   | 出图提示词、批量生成、本地抠图、表情包 / 海报 / 立绘合成、压缩                             | `image-render` · `sticker-pack` · `holo-card`    |
| **🎬 视频**     | Seedance 文生视频、ffmpeg 剪辑合成、长转短、教程片、TikTok 发布                            | `seedance-video` · `ffmpeg-edit` · `anime-video` |
| **🧊 3D**       | three.js 场景 / 材质 / 光照 / 动画、Blender 建模 / 绑定 / 渲染 / 导出、城市 3D、程序化短片 | `threejs` · `blender` · `city3d`                 |
| **🎨 网页动效** | 滚动叙事、GSAP / Lenis 动效、WebGL 背景、Shader 鼠标交互、落地页 / 定价页设计系统          | `web-design` · `3d` · `illustration`             |

### 21 个技能组，全部摊开

下面把 21 个技能组**逐个介绍清楚**——每组做什么、从哪来、怎么恢复，一目了然。

#### ⚙️ 内置 6 个 · cdthings-*

本仓库原创，随插件注册，是整个合集的骨架。


| 技能名                     | 做什么                                                                              |
| :------------------------- | :---------------------------------------------------------------------------------- |
| `cdthings-render-workflow` | **总路由**：任何媒体任务的第一步，判断走哪条管线、调起哪个技能、验收标准是什么      |
| `cdthings-image-render`    | **图片管线**：出图提示词规范、批量生成、本地抠图、表情包 / 海报 / 立绘合成、压缩    |
| `cdthings-seedance-video`  | **Seedance 2.0 文生视频**：@ 引用语法、分镜表、锁定行、时段分段与续写协议           |
| `cdthings-ffmpeg-edit`     | **ffmpeg 剪辑合成**：单命令多操作、平台预设、字幕、跟脸竖屏、多片拼接与验证驱动编码 |
| `cdthings-threejs-render`  | **three.js 3D 渲染**：场景搭建、PBR 光照、模型 inspect / optimize 链路、性能巡检    |
| `cdthings-motion-graphics` | **图形动效**：HTML 确定性渲染时间轴、镜头配方卡、BGM 节拍同步、多平台裁切           |

#### 🏦 第三方上游组 · 5 组 143 个

本仓库只保留登记文件（`UPSTREAM.md`），需要时一键 `git clone` 恢复。全部保留原始许可。


| 组名              | 技能数 | 这组是什么                                                                                                                                                                                         | 上游                                                                        |
| :---------------- | :----- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------- |
| `blender-skills`  | 95     | **Blender 游戏资产生产管线**：建模（硬表面 / 角色 / 环境 / 生物）、雕刻、UV、绑定、几何节点程序化、材质 / 灯光 / 渲染，到游戏导出（Unity / Unreal / Godot），带 BlenderMCP 自动路由和参考图匹配。  | [arjun988](https://github.com/arjun988/blender-skills) · MIT               |
| `emilio-threejs`  | 28     | **three.js / R3F 全链路**：场景、几何体、材质、光照、动画、shader、性能优化、模型 inspect / fix / optimize / generate、WebXR、Gaussian splats、React Three Fiber。                                 | [emiliodominguez](https://github.com/emiliodominguez/threejs-skills) · MIT |
| `cloudai-threejs` | 18     | **three.js 基础子技能（WebGL + WebGPU/TSL）**：fundamentals、geometry、materials、lighting、animation、shaders、physics（Rapier）、splats、postprocessing、R3F，覆盖场景初始化到导出 glTF 全链路。 | [CloudAI-X](https://github.com/CloudAI-X/threejs-skills) · MIT             |
| `city3d`          | 1      | **真实城市 3D 重建**：OpenStreetMap 数据 + 你自己的照片和视频，给每栋建筑一个 3D 模型，铺在同一张可生长的地形上，生成可漫游的真实城市地图。支持换风格、导出 Blender / USD / Unreal / Unity。       | [ildargiv](https://github.com/ildargiv/city3d-skill) · MIT + ODbL          |
| `awesome-3d`      | 1      | **3D 技能 / 资源索引**：一份指向上述各组及更多 3D 资源的索引仓库，用来发现新技能源。                                                                                                               | 上游索引仓库                                                                |

#### ✍️ 作者原创组 · 7 组 204 个

全部原创，随本仓库分发，无需额外 clone。


| 组名                     | 技能数 | 这组是什么                                                                                                                                                                                                                          |
| :----------------------- | :----- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `mengto-3d`              | 48     | **Three.js 3D 场景与材质**：布料 / 木头 / 金属 / 水 / 天空等超写实 PBR 材质、程序化角色（可动画、可换装）、镜头控制（焦距 / 跟拍 / 浅景深）、粒子（落叶 / 花粉 / 雪花）、光照评分卡、虚拟导览、四季场景、赛博朋克房间等。           |
| `mengto-web-design`      | 117    | **网页动效与设计系统**：three.js 滚动世界（3D 叙事）、GSAP / Lenis / ScrollTrigger 动效系统、WebGL 背景（粒子 / 网格 / 激光 / 火焰）、Shader 鼠标交互（光斑 / 涟漪 / 半色调拖尾）、Awwwards 级落地页 / 定价页设计，上百种设计模式。 |
| `mengto-video-editing`   | 14     | **视频剪辑工作流**：长转短（60 秒 9:16）、YouTube 教程片规划与制作、项目 → 教程片、短视频、TikTok 发布（TikTok Studio）、making-of、周项目 roundup、视频 QA 审查。                                                                 |
| `mengto-illustration`    | 15     | **SVG 插画风格库**：flat / line / halftone / gouache / isometric / ink-sketch / one-line / outlined-cartoon / vintage-emblem / two-colour-brush 等 15 种手绘 SVG 插画风格，每种带识别特征、配色规范和触发词。                       |
| `mengto-media`           | 7      | **AI 媒体生成**：AI 头像（HeyGen 数字孪生）、数字孪生（photoreal stills + talking clips）、HTML explainer 视频（1 分钟产品讲解）、HTML reel（9:16）、素材库（Aura / Unsplash 图库检索）。                                           |
| `mengto-procedural-film` | 9      | **程序化短片制作**：用代码渲染 3D 短片——字标动画（液体金属 logo）、第一人称手 / 机器人手动画、道具驱动的镜头转场、AR 读数设计、2.5D 深度映射场景、光效（玻璃折射 / 风动肖像 / 激光扫描 UI）、写实灯光。                           |
| `mengto-workflow`        | 6      | **开发工作流**：项目历史档案（HISTORY.md 自动维护）、ThreeUI 发布（HTML 预览 + 4K60 视频 + 开源技能 + Fil 帖）、截图进度展示、评分到目标（rubric 迭代）、发布流程（截图 + changelog + 测试 + commit）、多会话线程管理。             |

#### 🧩 本仓库独立技能 · 8 个

每个都是完整的端到端工作流，MIT + Apache-2.0 双许可。


| 技能名                   | 做什么                                                                                                                                                                     |
| :----------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ai-holo-card`           | **3D 镭射全息收藏卡**：整合三个开源引擎（分层全息 + 镭射光栅双路线 + POM 浮雕），用 Agnes Image 2.5 出图层，支持可翻面、双形态、像素 logo 动效。                           |
| `cdthings-anime-video`   | **动漫视频完整管线**：角色定稿图 → 可灵 4.5 方法论分镜 → Agnes reference 多图出片 → 拼接成片。多角色一致性、拟人动物 / 机甲变身、城市 / 森林 / 宇宙多场景、爆炸终结段。 |
| `cdthings-video-package` | **Agnes 角色视频包**：角色定稿图 → 多段视频 → 无缝拼接。角色一致性锁定（reference 多图）、循环视频（keyframe）、长视频分段拼接、拟人宠物 / 多角色场景。                  |
| `char-refboard`          | **角色多角度形象信息卡**：给任意角色参考图出一张六角度设定板（正 / 侧 / 背 / 脸特写 / 局部 / 腹部），Agnes 出纯视觉设定板 + 本地 Pillow 叠中文标签，避免文字乱码。         |
| `pixel2motion-skill`     | **像素 logo 动画**：像素 logo（PNG/JPG/WebP）→ 平滑可编辑 SVG → 品牌 logo 动画（独立 JS 渲染 HTML + GIF/视频预览），应用迪士尼 12 条动画原则。                           |
| `retro-pixel-icon`       | **老式全彩像素风图标**：任意主题 → 1:1 正方形复古 CRT 全彩 8-bit 像素图标，带扫描线、VHS 颗粒，无屏幕边框、无现代 UI。                                                    |
| `sculta-modeling`        | **Sculta 无头 3D 建模**：纯 Rust 无头引擎，秒级生成水密参数化实体——机械零件、外壳、支架、齿轮、螺纹、管路、3D 打印件、CAD 导出。                                         |
| `sticker-pack-studio`    | **角色表情包工坊**：AIGC 角色底图 → 240×240 带标题静态 PNG + 循环 GIF + N 宫格总览，rembg 本地抠图，Agnes 出图 + 视频。                                                  |

> 💡 第三方上游组在本仓库只留登记（`UPSTREAM.md`），需要时按 `skills/groups/<组名>/UPSTREAM.md` 的链接一键 `git clone` 恢复。

<details>
<summary>📋 21 组技能完整清单（点开看）</summary>

```
内置 cdthings-* ........ 6
blender-skills ........ 95
emilio-threejs ........ 28
cloudai-threejs ....... 18
mengto-3d ............. 48
mengto-web-design ..... 117
mengto-video-editing .. 14
mengto-illustration ... 15
mengto-media .......... 7
mengto-procedural-film  9
mengto-workflow ....... 6
city3d ................ 1
geo-3d-terrain ........ 1
awesome-3d ............ 1
ai-holo-card .......... 1
cdthings-anime-video .. 1
cdthings-video-package 1
char-refboard ......... 1
pixel2motion-skill .... 1
retro-pixel-icon ...... 1
sculta-modeling ....... 1
sticker-pack-studio ... 1
──────────────────────────────
合计 .................. 378
```

</details>

---

## 🚀 快速上手

### 安装

**作为 DSH 插件**：在 DSH 里 **Plugins > Add plugin** 选择本目录，或用 `plugin_manager` 执行 `install_bundle`（`target` 指向本目录绝对路径）。

**作为独立技能源**（其他助手）：

```bash
npx skills@1 add <org>/cdthings-render-skills --agent claude-code --global
# 或手动把需要的技能组 clone 到 ~/.claude/skills 等目录
```

### 使用：说人话

在会话里直接描述你要的产物，助手先加载总路由判断走哪条管线，再调起最窄的技能：

```
> 做一张 1024×1024 老式全彩像素风「陀螺」图标
> 把这张角色立绘做成多角度形象信息卡
> 剪一支 9:16、1080p、-14 LUFS 的抖音竖屏，带字幕
> 用 OSM 把我家这条街重建成一个可漫游的 3D 街区
```

也可以直接点名技能：`cdthings-ffmpeg-edit`、`emilio-threejs-threejs-shaders`、`retro-pixel-icon`……

### 左侧栏面板（DSH）

安装后左侧栏出现「渲染技能合集」面板：按 4 条管线浏览、展开技能正文、一键贴进当前会话、复制提示词模板。

---

## 🛠️ 技术手册

### 仓库结构

```
cdthings-render-skills/
├── index.js / client.js        # Host / Client 侧：注册内置技能 + 左侧栏面板
├── cordis.patch.yml            # 插件补丁
├── package.json                # @local/cdthings-render-skills
├── locale/{zh,en}.json         # 面板展示文案
├── docs/DETAIL.md              # 面板详情（技能清单 / 来源 / 限制）
├── LICENSE-MIT · LICENSE-APACHE-2.0   # 双许可
├── README.md / .en / .ja / .th / .ru # 多语言说明
├── sponsor/                    # 赞助二维码
└── skills/
    ├── groups/                 # 21 个技能组（含 UPSTREAM.md 登记 + ENV-REGISTRY + NOTICE）
    └── cdthings-*.md          # 内置 6 技能正文（随插件注册）
```

### 环境要求

技能是方法论，执行依赖本机工具。


| 工具 / 变量                                             | 用途                                 |
| :------------------------------------------------------ | :----------------------------------- |
| `ffmpeg`                                                | 本地剪辑合成（视频 / 图形动效管线）  |
| `python` + `Pillow` / `numpy` / `rembg`（`PYTHON_EXE`） | 抠图、表情包、全息卡图层             |
| `AGNES_API_KEY`（放 `.env`，**绝不写进源码**）          | Agnes 出图 / 出视频                  |
| `blender` + `uv`（`BLENDER_PATH`）                      | Blender 建模 / 渲染（BlenderMCP 时） |
| `node` + `npx`（`NPX_CACHE`）                           | three.js 场景、Sculta 建模           |
| `CARD_PROJECTS` / `STICKER_WORKSPACE`                   | 全息卡 / 表情包工作区                |

完整变量清单与「原写死路径 → 现环境变量」对照表见 [`skills/groups/ENV-REGISTRY.md`](./skills/groups/ENV-REGISTRY.md)。

### 许可

本仓库采用 **MIT + Apache-2.0 双许可**（见 `LICENSE-MIT` 与 `LICENSE-APACHE-2.0`），二选一即可。
第三方上游组保留其原始许可（多为 MIT，city3d 的 OSM 数据为 ODbL）；方法论参考（seedance2-skill、ffmpeg-skill、hyperframes、video-shotcraft、openmotion、OpenMontage 等）**仅借鉴文字，未复制代码**。

---

## ⭐ 点个赞？

喜欢这套技能组合吗？顺手点个 GitHub Star 帮它上热门，给作者充充能量，补充Token：

<p align="center">
  <a href="https://github.com/CDThings/cdthings-render-skills" target="_blank">
    <img src="https://img.shields.io/github/stars/CDThings/cdthings-render-skills?style=for-the-badge&label=★%20Star&labelColor=0f172a&color=f1f5f9" alt="Star on GitHub" height="36">
  </a>
  <br>
  <sub>Star 一下，让更多人看到 ⭐</sub>
</p>

<p align="center">
  <sub>个人打赏 · 扫码到账，能量值随意 ⚡</sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/支付宝红包.jpg" alt="支付宝红包" width="180"><br><sub>支付宝 · 红包</sub></td>
    <td align="center"><img src="./sponsor/支付宝收款码.png" alt="支付宝收款" width="180"><br><sub>支付宝</sub></td>
  </tr>
</table>

<p align="center">
  <sub>也可对公 · 美妙的商业合作，正规可入账 开具发票</sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/微信收款码.png" alt="微信收款" width="180"><br><sub>微信</sub></td>
    <td align="center"><img src="./sponsor/公司收款码.jpg" alt="公司收款" width="180"><br><sub>公司收款</sub></td>
  </tr>
</table>

<p align="center">
  <sub>每一笔打赏都是给技能库续的电，谢了 🙌</sub>
</p>

<p align="center">
  <sub><strong>MIT + Apache-2.0 双许可</strong> · 第三方组件保留其原始许可</sub>
</p>

---

## 📮 联系我

有问题、想合作、或者发现 bug？直接找作者聊。

<p align="center">
  <sub>📧 <a href="mailto:mozziechu@kanducloud.com">mozziechu@kanducloud.com</a></sub>
</p>

<table align="center">
  <tr>
    <td align="center"><img src="./sponsor/微信联系我.png" alt="微信联系我" width="180"><br><sub>微信联系我</sub></td>
  </tr>
</table>
