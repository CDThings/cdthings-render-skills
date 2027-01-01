---
name: retro-pixel-icon
description: 老式全彩像素风图标生成。用户给出任意提示词/主题/物体/符号/角色/道具时，默认生成 1:1 正方形“老式全彩像素风图标”：复古 CRT 黄色或指定色相满幅画面、无屏幕边框、无文字、无 logo、无 UI、无现代元素，主体为居中全彩 8-bit 像素图标，带像素点阵、扫描线、轻微 VHS/胶片颗粒。当用户说“用老式全彩像素风图标风格生成”“生成全彩像素图标”“做 1:1 像素风 icon”“retro pixel icon”时使用。
agent_created: true
---

# Retro Pixel Icon（老式全彩像素风图标）

把用户的一句话主题转成固定风格的 1:1 全彩像素风图标。默认走用户自有 Agnes 图片能力，不消耗 WorkBuddy 自带图像额度。

## 何时使用
- “生成一个老式全彩像素风图标”
- “用刚才那个黄色像素风格，做一个 XX”
- “给我 1:1 的全彩 8-bit 像素图标”
- “不要屏幕边框，只要黄色 CRT 画面里的像素符号”
- 用户提供主题（物体、动物、游戏道具、角色、符号、品牌意象等），但没要求新风格时，按本技能风格出图。

## 风格锁定（强制）
- 画幅：1:1 正方形图标，默认输出 `1024x1024`。
- 构图：满幅画面，主体居中，占画面约 55%~70%；不出现屏幕边框、机柜、按钮、边框装饰。
- 背景：默认“老式 CRT 黄色画面”——整张画面 edge-to-edge 为亮柠檬黄到金黄渐变，中心最亮、边缘轻微暗角；如用户指定色，替换为对应高饱和复古色，但仍保持无边框。
- 主体：单个老式全彩像素风图标/符号；严格 8-bit / 16-bit 像素点阵，方块像素、阶梯锯齿边缘、粗壮剪影、清晰可读。
- 色彩：全彩但克制，优先使用复古像素调色板（深黑描边、红、橙、黄、绿、蓝、白高光）；避免现代渐变、玻璃质感、3D 渲染。
- 质感：细密 RGB 像素点阵、CRT 扫描线、轻微 VHS 噪点、轻微红绿色差、胶片颗粒、柔和辉光。
- 禁止：文字、数字、字母、水印、logo、社交图标、UI 箭头、人物、现代液晶屏、RGB 灯带、赛博城市、多余装饰。
- 若用户提示词包含文字需求，默认忽略文字并告知：本技能只出无文字像素图标，文字需后续单独排版。

## 执行流程
1. 提取用户提示词中的“图标主体”，例如：礼物盒、陀螺、魔法棒、奖杯、猫咪、闪电。
2. 将主体填入模板 prompt（下方），保持风格词不变。
3. 调用 Agnes 图片脚本：
   - 脚本：本仓库 `skills/groups/sticker-pack-studio/scripts/agnes_image.py`（相对路径；或 $WORKBUDDY_SKILLS_DIR/sticker-pack-studio/scripts/）
   - 参数：`--out $STICKER_WORKSPACE/retro_pixel_icon/生成 --ids 01 --size 1K --ratio 1:1`（工作区用 $STICKER_WORKSPACE 环境变量）
   - 输入 themes JSON：`[{"id":"01","file":"01.png","label":"<主体>","lines":[],"cap":0,"prompt":"<模板 prompt>"}]`
4. 用 ffmpeg 将 Agnes 原图裁切/缩放为严格 `1024x1024`。
5. 用 ViewImage 检查：是否无屏幕边框、无文字、无现代元素，主体是否居中、是否全彩像素风。
6. 交付 `*_1024x1024.png`，并说明 Agnes 原图路径。

## Prompt 模板
英文模板更稳定，生成时按用户主体替换 `SUBJECT`：

```text
Generate a 1:1 square retro full-color pixel-art icon. The image must be edge-to-edge, with no screen bezel, no border, no frame, no UI, no text, no letters, no numbers, no watermark, no logo, and no social icons. Use a bright retro CRT display style background: a smooth luminous <BG_COLOR> gradient, brightest at the center and gently darker toward the edges, with fine RGB pixel dot matrix, gentle scanlines, slight VHS grain, soft chromatic fringing, and subtle film grain. In the exact center, place a single large full-color retro 8-bit pixel-art icon of <SUBJECT>. The icon must be made of square pixel blocks with regular rectangular pixels, stepped jagged edges, a thick clean silhouette, and a classic retro palette using black outline plus vivid red, orange, yellow, green, blue, and small white highlights. The pixel icon must be crisp, centered, readable, and the only object in the frame. Avoid people, modern LCD screens, RGB light strips, 3D rendering, glassmorphism, gradients on the object, cyber city, buttons, extra decorations, or any readable text.
```

默认 `BG_COLOR = lemon-yellow to gold`。如用户指定“红”“蓝”“绿”“紫”等，替换为 `warm red to deep red`、`electric blue to cyan`、`bright green to teal`、`soft violet to lavender` 等。

## 输出命名
- 工作区：`$STICKER_WORKSPACE/retro_pixel_icon/`（作者示例为表情包目录，按自己项目改）
- Agnes 原图：`生成/01.png`
- 成品：`<slug>_1024x1024.png`，例如 `gift_box_1024x1024.png`
- 多主体时：`01_<slug>_1024x1024.png`。

## 常见变体
- 想要“黑底老式像素”：`BG_COLOR = deep charcoal to black`，主体保留全彩高对比。
- 想要“透明底像素图标”：先生成白底或黄底，再走 `matte_rembg.py` / 白底 whitekey 抠图。
- 想要“套图”：一次 themes JSON 多个 id，保持模板一致，仅替换 SUBJECT 与 BG_COLOR。
