# 设计源文件

当前使用：

- `head-qfish.html`：半睁眼小肥鱼头，用于 App 图标和页面导航（源码已内嵌到 `index.html` 的 `#qfish-head` sprite）
- `app-icon-qfish3.html` + `app-icon-qfish3-maskable.html`：当前浅蓝底 App 图标
- `mascot-qfish.html`：设置 → 关于页的全身 Q 版小肥鱼
- `screens/`：当前版本的导航截图
- `overview.png`、`vocab-overview.png`、`fitness-overview.png`：早期页面效果图
- `gen_mockups.py`、`gen_vocab_mockup.py`、`gen_fitness_mockup.py`：早期效果图生成脚本

旧版图标与预览在 `archive/`：

- 奶油色小鱼、蓝色小鲸鱼、开口笑 Q 版小肥鱼等旧方案
- 旧导航预览 `cartoon-icons-preview.html`、`blue-icons-preview.html`

修改图标时的顺序：

1. 改对应 HTML/SVG 源文件
2. 用 headless Chrome 渲染 1024px PNG
3. 用 PIL LANCZOS 缩到 `icons/icon-512.png`、`icon-192.png`、`apple-touch-icon.png`、`maskable-512.png`、`icon-1024.png`
4. 如果改的是导航头，同步 `index.html` 里的 `#qfish-head` sprite
5. 把 `sw.js` 的 `CACHE` 版本加一
6. 只有图标作为 APK 桌面图标变化时，才重新构建 APK
