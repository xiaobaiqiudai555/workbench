# 设计源文件

当前使用（1.6.0）：

- `sketch-source.png`：手绘原图（用户提供），用于 App 图标、左上角品牌图标、PWA 图标、favicon 和关于页插图
- `build_sketch_icons.py`：从手绘原图生成 `icons/` 全部 PNG 的脚本。只保留最大的墨迹连通块（去掉纸纹、箭头、手写字、杂线），输出浅蓝渐变圆角底 + 深色墨线的图标和透明底 `mascot-sketch.png`
- `sketch-icon-preview.png`：图标预览（圆角版 + maskable 版）
- `screens/`：当前版本的导航截图（`headnav-desktop.png`、`headnav-mobile.png`）
- `overview.png`、`vocab-overview.png`、`fitness-overview.png`：早期页面效果图
- `gen_mockups.py`、`gen_vocab_mockup.py`、`gen_fitness_mockup.py`：早期效果图生成脚本

旧版图标与预览在 `archive/`：

- 奶油色小鱼、蓝色小鲸鱼、Q 版/半睁眼小肥鱼等旧方案（HTML 源文件、`mascot-qfish.png`）
- 旧导航预览 `cartoon-icons-preview.html`、`blue-icons-preview.html`

修改图标的顺序：

1. 替换 `sketch-source.png`（或改 `build_sketch_icons.py` 的配色/边距）
2. 运行 `python design/build_sketch_icons.py` 重新生成 `icons/icon-1024.png`、`icon-512.png`、`icon-192.png`、`apple-touch-icon.png`、`maskable-512.png`、`mascot-sketch.png`
3. 把 `icons/icon-192.png` 复制到 `android/res/mipmap-xxxhdpi/ic_launcher.png`
4. 把 `sw.js` 的 `CACHE` 版本加一
5. 只有图标作为 APK 桌面图标变化时，才重新构建 APK（当前 1.6.0）
