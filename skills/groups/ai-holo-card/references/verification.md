# 验收清单

## 自动化：verify_web.mjs

```bash
node engines/rui/scripts/verify_web.mjs <proj>
```

无头 Chromium 自起自停，驱动自己的一份查看器副本，测：
拖拽 / 翻面 / 重置 / 缩放 / 键盘 / 每个滑块（含「特效景深」）/ 材质选项 /
截图下载 / ~390px 视口 / 降低动效设置。

产物：`<proj>/verification/report.json` + 各状态截图。全绿则 exit 0。

**这个报告只证明控件能用，不证明好看。** 必须自己开页面看渲染。

## 手工目检（不可省）

启动预览：
```bash
node <proj>/web/server.mjs      # http://127.0.0.1:4173
```

逐项看：

- [ ] 正面平视：脸清晰，镭射没有把脸洗白
- [ ] 左右倾斜各一次：视差有层次，不是整块平移
- [ ] 上下倾斜：卡片有厚度，边缘不是平板
- [ ] 翻面：背面正常
- [ ] 墨线辉光：轮廓发光**稀疏**，没有糊掉印刷细节
- [ ] 星光：有，但别喧宾夺主
- [ ] 文字层：边框钉死在卡边，不跟着视差漂
- [ ] 主体与背景深度分离：不是融成一块
- [ ] lenticular 额外：左右倾斜时**整张卡**换图，不是左右分半
- [ ] 390px 窄屏：没有横向溢出

## 常见失败与原因

| 症状 | 原因 | 修法 |
|---|---|---|
| 误报「画布不一致」 | effects 层缺失，验收脚本读不到 uniform 回退 1×1 占位 | `build_layers.py layers --project <p> --effects` 补上 |
| validate 报「缺少真实 alpha」 | 主体/文字层是画上去的棋盘格不是真透明 | 让 Agnes 出真 RGBA；或用 `checkerboard_to_alpha.py` 转 |
| validate 报「需要既有可见又有透明像素」 | 图层全透明或全不透明 | 重建该层 |
| lineart 报「需要白底深色轮廓」 | 线稿层底色不对或没有轮廓 | 从主体 alpha 重新派生 |
| 卡片看起来很平 | 多层用了相同深度 | 拉开 `subjectDepth` / `backgroundDepth` / `effectsDepth` |
| 脸被镭射洗白 | `foil` 太高 | 降到 0.65 左右 |
| 视差糊 UV / 方向反了 | glTF Y-up 转换后坐标系错了 | 在卡牌根坐标系算 `uView`；两个翻转方向都测 |
| Blender 启动失败 | 便携版未下载完或 SHA-256 不符 | 删 `<proj>/tools/` 重下；不要跳过校验 |
| npm 安装卡住 | 网络 | `--skip-npm` 跳过，手动装 |

## 交付清单

给用户的东西：

- [ ] 源图（assets/ 下各层）
- [ ] `card.blend`（可编辑工程）
- [ ] `renders/`（hero.png 等预览渲染）
- [ ] `web/`（Three.js 查看器 + `card.glb`）
- [ ] `verification/report.json` + 截图
- [ ] 可访问的预览 URL

**不要**把这些二进制打包回技能目录 —— 技能包里只该有代码与模板。
