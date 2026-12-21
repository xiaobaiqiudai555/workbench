# 安装包

当前版本：

- `workbench.apk`：最新版别名，当前等于 1.7.0
- `workbench-1.7.0.apk`：当前版本（versionCode 9，**内置全部网页资源，离线可用**；约 1.9MB）

历史版本在 `archive/`：

- `workbench-1.0.1.apk`（第一个 APK，奶油鱼图标）
- `workbench-1.1.0.apk`（肥鱼工作台改名）
- `workbench-1.2.0.apk`（蓝色小鲸鱼图标）
- `workbench-1.3.0.apk`（贴吧风 Q 版小肥鱼）
- `workbench-1.4.0.apk`（开口笑 Q 版 + 全身插图）
- `workbench-1.5.0.apk`（半睁眼小肥鱼头导航图标）
- `workbench-1.6.0.apk`（手绘墨线 App 图标 + 几何导航图标，联网 WebView 壳）

1.7.0 起 APK 把 `index.html`、`icons/`、`data/` 词库和 `hot.json` 快照全部打进 `assets/www`，通过虚拟域名 `https://workbench.local/` 本地加载：断网也能用（热搜为打包时快照，AI 分析与解卦需联网）。网页版/PWA 仍从线上更新，不受影响。

所有包共用同一个包名 `com.xiaobaiqiudai555.workbench` 和同一个调试签名，可以直接覆盖安装并保留 App 内数据。构建方式见项目根目录 `HANDOFF.md`。
