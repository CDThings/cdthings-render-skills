# cdthings 渲染技能合集（详情）

## 功能

1. **左侧栏入口**：新增面板「渲染技能合集」（立方体+播放图标），点击在中央区域展开技能目录。
2. **378 个嵌入式技能**（会话内 `skill` 工具按需加载）：
   - **内置 6 个管线方法论**：`cdthings-render-workflow`（总路由）、`cdthings-image-render`、`cdthings-seedance-video`、`cdthings-ffmpeg-edit`、`cdthings-threejs-render`、`cdthings-motion-graphics`
   - **campus-digital-twin 7 组（361 个技能，随插件分发）**：
     - `emilio-threejs-*`（28）：three.js/R3F 场景/材质/动画/shader/性能/模型链路
     - `cloudai-threejs-*`（18）：three.js 子技能（cloudai 版）
     - `city3d`：OSM/DEM → three.js 城市
     - `geo-3d-terrain`：卫星影像高程地形
     - `mengto-*`（204）：媒体/剪辑/3D/插画/程序化短片/网页动效/工作流 7 组
     - `awesome-3d`：3D 技能索引
   - **WorkBuddy 9 组（9 个技能，随插件分发）**：`blender-skills-*`（96 子技能）、`ai-holo-card`、`cdthings-anime-video`、`cdthings-video-package`、`char-refboard`、`pixel2motion-skill`、`retro-pixel-icon`、`sculta-modeling`、`sticker-pack-studio`

## 使用

- 在会话中直接描述任务（如"做一支 15 秒竖屏产品视频"），模型先加载总路由 `cdthings-render-workflow` 再路由到具体技能；
- 或直接调用 `skill` 工具：内置用 `cdthings-*`，外部用 `<组名>-<技能名>`（冲突时带组前缀，如 `emilio-threejs-threejs-shaders`）；
- 左侧栏面板可浏览 6 个内置技能（展开正文、复制指令）与 21 个外部技能组目录。

## 技能来源

| 来源 | 内容 | 许可 |
|---|---|---|
| campus-digital-twin/skills | emilio-threejs、cloudai-threejs、city3d、geo-3d-terrain、mengto（7 组）、awesome-3d | 各仓库自带（MIT/Apache 为主） |
| WorkBuddy 已装技能 | blender-skills、sticker-pack-studio、cdthings-video-package、cdthings-anime-video 等 9 组 | 各仓库自带 |
| 7 个 GitHub 仓库方法论 | seedance2-skill、seedance-2.0、ffmpeg-skill、hyperframes、video-shotcraft、openmotion、OpenMontage（AGPL，仅方法论） | 见 skills/*.md 内引用 |

## 限制

- 外部技能仅打包了文本资源（SKILL.md + 参考/脚本，单文件 ≤512KB）；大体积二进制（demo 视频、大图、bundle.js）未打包，相关技能的演示素材需回源目录取用；
- 技能正文为方法论/提示词规范，实际执行依赖本机工具（ffmpeg、node、Python、Blender 等）；
- 同名技能冲突时加组前缀（如 `emilio-threejs-threejs` vs `cloudai-threejs-threejs`），路由技能中注明优先顺序。
