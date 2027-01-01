# 环境登记（cdthings-render-skills · 用户 AI 同步修改用）

本登记表记录了「cdthings 渲染技能合集」中 WorkBuddy 9 组技能里曾经写死作者本机路径的位置。
所有路径已泛化为 **环境变量 / 相对路径 / 参数**，用户 AI 在自己机器上安装后，
按本表设置对应环境变量即可，**无需再修改源码**。

## 环境变量清单

| 变量 | 含义 | 默认值（未设置时） | 影响文件 |
|---|---|---|---|
| `PYTHON_EXE` | 装有 Pillow/numpy/scipy/rembg 的 python 解释器（隔离 venv 用 `Scripts/python.exe`；Windows 是 `Scripts` 非 `bin`） | `python` | `ai-holo-card/references/pipeline.md`、`ai-holo-card/scripts/build_layers.py`、`char-refboard/SKILL.md`、`sticker-pack-studio/references/pipeline.md`、`sticker-pack-studio/scripts/matte_rembg.py` |
| `CARD_PROJECTS` | 全息卡项目根目录 | 由用户指定 | `ai-holo-card/references/pipeline.md` |
| `BLENDER_PATH` | 本机 Blender 可执行文件（任意 `tools/blender-4.5.x-windows-x64/blender.exe`） | 由用户指定 | `ai-holo-card/references/pipeline.md` |
| `WORKBUDDY_SKILLS_DIR` | `skills/groups` 目录（用于跨组引用脚本，如 char-refboard 复用 sticker-pack-studio 的 `agnes_image.py`） | 按仓库相对布局自动查找（`skills/groups/sticker-pack-studio/scripts`） | `char-refboard/scripts/refboard_agnes.py`、`retro-pixel-icon/scripts/generate_icon.py` |
| `STICKER_WORKSPACE` | 表情包 / 像素图标工作区 | 当前工作目录 | `retro-pixel-icon/SKILL.md` |
| `NPX_CACHE` | npm npx 包缓存目录（Sculta WASM 包） | Windows：`%LOCALAPPDATA%\npm-cache\_npx`；Unix：`~/.npm/_npx` | `sculta-modeling/scripts/sculta.sh` |
| `AGNES_API_KEY` | Agnes 图片/视频 API 密钥（**绝不写进源码**，走环境变量或项目 `.env`） | — | `sticker-pack-studio/scripts/agnes_image.py`、`char-refboard/scripts/refboard_agnes.py`、`retro-pixel-icon/scripts/generate_icon.py`、`ai-holo-card/scripts/agnes_gen.py` |

## 已清理的本机路径清单（历史登记）

| 组 | 原文件 | 原路径 | 现方式 |
|---|---|---|---|
| ai-holo-card | `SKILL.md`、`references/pipeline.md`、`scripts/build_layers.py` | `C:/Users/<author>/.workbuddy/binaries/python/envs/default/Scripts/python.exe` | `$PYTHON_EXE` |
| ai-holo-card | `references/pipeline.md` | `E:/workspace/<author>/表情包/card-projects/` | `$CARD_PROJECTS` |
| ai-holo-card | `references/pipeline.md` | `E:/workspace/<author>/表情包/card-projects/*/tools/blender-...` | `$BLENDER_PATH` |
| char-refboard | `SKILL.md`、`scripts/refboard_agnes.py` | `C:\Users\<author>\.workbuddy\binaries\...`、`sys.path.insert(0, "C:/Users/<author>/...")` | `$PYTHON_EXE`、`$WORKBUDDY_SKILLS_DIR` + 相对路径 |
| retro-pixel-icon | `SKILL.md`、`scripts/generate_icon.py` | `C:/Users/<author>/.workbuddy/skills/sticker-pack-studio/scripts/agnes_image.py`、`E:/workspace/<author>/表情包/retro_pixel_icon/` | `$WORKBUDDY_SKILLS_DIR` + 相对路径、`$STICKER_WORKSPACE` |
| sculta-modeling | `SKILL.md`、`scripts/sculta.sh` | `C:/Users/<author>/AppData/Local/npm-cache/_npx/<hash>/...` | 按平台自动定位 + `$NPX_CACHE` 覆盖 |
| sticker-pack-studio | `references/pipeline.md`、`scripts/matte_rembg.py` | `C:\Users\<author>\.workbuddy\binaries\python\envs\default` | `$PYTHON_EXE` |
| 9 组 | 各 `_meta.json` 的 `source` 字段 | `C:\Users\<author>\.workbuddy\skills\<group>` | `"author-workbuddy"`（代码已删除，登记见 README） |

> 注：`<author>` 为作者用户名占位；上表为清理前快照，供审计。

## 如何在本机生效

```powershell
# Windows PowerShell 示例（永久：系统环境变量；临时：当前会话）
$env:PYTHON_EXE   = "C:\path\to\your\venv\Scripts\python.exe"
$env:CARD_PROJECTS = "D:\my\cards"
$env:STICKER_WORKSPACE = "D:\my\stickers"
# WORKBUDDY_SKILLS_DIR / NPX_CACHE 一般无需设置（自动定位）
# AGNES_API_KEY 放在项目 .env 或系统环境变量，脚本自动读取
```

Linux / macOS 同理用 `export`。用户 AI 在运行任一组技能前，若提示找不到解释器/目录，
请先核对上表对应变量是否已设置。
