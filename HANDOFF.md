# 肥鱼工作台 · 交接说明

> 新对话先读这份，再动代码。当前版本以这里和 `index.html` 为准。

## 当前状态

- 线上地址：<https://xiaobaiqiudai555.github.io/workbench/>
- 最新 APK：`dist/workbench-1.7.0.apk`（`dist/workbench.apk` 是同版本别名）
- APK 版本：1.7.0 / versionCode 9 / 应用名「肥鱼工作台」/ 约 1.9MB，**内置全部网页资源，离线可用**
- PWA Service Worker：`workbench-v11`（外壳、词库、About 插图都预缓存）
- GitHub 仓库：<https://github.com/xiaobaiqiudai555/workbench>
- 最近一次线上确认：1.7.0 离线内置版 APK、几何导航图标、手绘 App 图标、下载链接均正常（Pages 已构建）

## 当前界面状态

- 页面：今日 / 单词 / 健身 / 周易 / 周矩阵 / 统计 / 设置，单页应用
- 视觉：主卡、任务主卡、次卡、功能卡、危险卡、周易暖色卡；任务行/统计块有内嵌面板层次
- 导航图标：侧边栏和底部导航统一为**简单几何图形**（中性色描边，`stroke="currentColor"`），每页保留 8px 小色点区分：
  - 今日：圆 + 琥珀色；单词：圆角方形 + 青绿；周矩阵：三角 + 蓝；统计：菱形 + 橙；设置：六边形 + 灰蓝
  - 统计页右上设置按钮也是几何图形（六边形 + 内点）
- App 图标 / PWA 图标 / favicon / 左上角品牌图标：**手绘稿裁切清理后的墨线图案**（`design/sketch-source.png` → `icons/icon-*.png`，浅蓝渐变圆角底，深蓝黑墨线）
- 设置 → 关于：右下角同一只墨线手绘图案（`icons/mascot-sketch.png`，透明底）
- 旧版 APK 已移到 `dist/archive/`，旧版 Q 版小肥鱼图标设计稿与插图已移到 `design/archive/`

## 功能清单

- **今日**：进度、待办（时间、完成、撤销删除）、今日训练、灵感、读书笔记、热搜、周易入口、导出
- **单词**：CET-4 / CET-6 / IELTS / 工业场景，共 9,040 个去重词；新词/复习数量可调；SM-2；随机复习无限次；离线可用；数据 `data/*.json`
- **健身**：部位/动作/重量/次数/组数/时长；统计；DeepSeek AI 分析（需本机 Key）
- **周易**：今日页入口；三枚铜钱；本卦/变卦/动爻；原文 + 白话；AI 解卦；不留历史
- **周矩阵 / 统计**：完成率、7 天色块、连续打卡、自定义数据
- **设置**：安装 App、导出备份、清空、关于
- **PWA**：manifest + Service Worker，支持离线
- **APK**：WebView 壳 + **内置全部网页资源**。构建时把 `index.html`、`manifest.webmanifest`、`sw.js`、`hot.json`、`icons/`、`data/` 复制到 `assets/www/`；App 通过虚拟域名 `https://workbench.local/` 加载，由 `MainActivity.shouldInterceptRequest` 从 assets 读取（MIME 正确、同源，fetch/localStorage/导出都正常）。**离线可用**；热搜是打包时快照，AI 分析与解卦需联网；包名 `com.xiaobaiqiudai555.workbench`

## 目录结构

```text
index.html                  应用本体（HTML + CSS + JS）
sw.js                       Service Worker（当前 workbench-v11）
manifest.webmanifest        PWA 清单
icons/                      当前 App 图标、maskable 图标、About 手绘墨线插图（mascot-sketch.png）
data/                       词库与六十四卦 JSON
hot.json                    热搜（Actions 更新）
android/                    APK 源码（WebView 壳 + 本地资源拦截）+ debug.keystore；assets/www 构建时生成不入库
scripts/
  build_apk.ps1             APK 构建脚本（当前 1.7.0，会先把网页资源打进 assets/www）
  push_github.ps1           用 GitHub Git Data API 推送当前 commit
  fetch_hot.py / build_*.py 数据脚本
  add_dex.py
dist/
  workbench.apk             最新版别名（当前 1.7.0）
  workbench-1.7.0.apk       当前版本（内置网页资源，离线可用）
  archive/                  1.0.1–1.6.0 旧 APK
design/
  sketch-source.png         当前 App 图标/关于页用的手绘原图
  build_sketch_icons.py     从手绘原图生成 icons/ 全部 PNG 的脚本（去掉纸纹/手写字/箭头）
  sketch-icon-preview.png   图标预览
  qr-apk-1.7.0.png          当前 APK 下载二维码（指向 dist/workbench-1.7.0.apk）
  screens/                  当前导航截图
  archive/                  旧版 Q 版小肥鱼图标、插图、旧二维码与旧预览
.github/workflows/hot.yml   每小时热搜
HANDOFF.md                  本文件
```

## 本地开发与测试

```powershell
# 在项目根目录启动静态服务
python -m http.server 8766 --bind 127.0.0.1
# 访问 http://127.0.0.1:8766/index.html
```

- 截图/自动化可以用 headless Chrome + CDP（之前测试脚本用 9223 端口，测试完清理）。
- 改 `index.html` 后至少检查：今日任务增删勾选、单词页加载、设置页关于插图、浏览器 console 无报错。
- 改动应用外壳/图标/数据后，记得把 `sw.js` 的 `CACHE` 版本加一（当前 `workbench-v11`），否则旧 PWA 可能继续用旧缓存。
- 图标重生成：改 `design/sketch-source.png` 后运行 `python design/build_sketch_icons.py`（需 Pillow；本机可用 DSH 自带 python），再把 `icons/icon-192.png` 复制到 `android/res/mipmap-xxxhdpi/ic_launcher.png`。
- APK 离线验证：打包后把 APK 的 `assets/www/` 解压出来用本地静态服务跑一遍，确认全程只有本地请求、词库/热搜/关于图都能加载。也可在浏览器 console 注入 `window.AndroidApp = { saveJson(){} }` 模拟 App 内环境（隐藏下载 APK 链接、导出走 `AndroidApp.saveJson`、不注册 Service Worker）。

## APK 构建

当前 `scripts/build_apk.ps1` 会把源码复制到 ASCII 临时目录，避开 aapt2 对中文路径的问题；并在编译资源前把根目录的网页资源（`index.html`、`manifest.webmanifest`、`sw.js`、`hot.json`、`icons/`、`data/`）复制进临时目录的 `assets/www/`，最后全部打进 APK（约 1.9MB）。`android/assets/www` 是构建时生成的，不入库。

```powershell
# 需要 JAVA_HOME 与 ANDROID_HOME；当前机器：
# JAVA_HOME   = C:\Users\20740\jdk17\jdk-17.0.20.1+1
# ANDROID_HOME= C:\Users\20740\AndroidSdk
# build-tools/34.0.0，platforms/android-34
powershell -ExecutionPolicy Bypass -File scripts\build_apk.ps1
# 输出 dist/workbench.apk；再复制成 dist/workbench-<版本>.apk
```

- `android/debug.keystore` 被 `.gitignore` 忽略，但**必须保留**，否则新 APK 无法覆盖安装旧版。
- 签名 SHA-256：`af73558459d858e0689f1024a5b7edce6c12e5aa1a18926988afdd6295b4639f`。
- 升级时同时改：`scripts/build_apk.ps1` 的 `--version-code/--version-name`、`index.html` 的设置页 APK 链接、`README.md` 链接、`dist/README.md`、HANDOFF、二维码（`design/qr-apk-<版本>.png`）、`sw.js` 的 `CACHE` 版本，并把旧 APK 移入 `dist/archive/`。
- **1.7.0 起 APK 内置网页资源**：改 `index.html` / `icons/` / `data/` 后，要重打 APK 才会进 App；线上的 PWA/网页版仍是推送即更新。
- 热榜快照：APK 里的 `hot.json` 是打包那一刻的内容；App 内设置页会提示「热搜为打包时的快照」。

## 发布（重要）

- 之前 `git push` 到 GitHub 的 HTTPS 会被重置，最终都用 **GitHub Git Data API** 发布。
- 现在提供了脚本：先本地 `git commit`，再执行：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\push_github.ps1
```

脚本会读取 `HEAD` 相对上一个本地 commit 的增删改，上传 blob、建 tree、建 commit、更新远端 main。移动文件会按删除+新增处理，已包含归档文件。

- 推送后到 GitHub Pages 等构建完成，再确认线上：
  - `/` 的 `index.html` 链接和资源
  - `/dist/workbench-<版本>.apk` 为 200
  - `/sw.js` 的 `CACHE` 版本
- GitHub Pages 构建查询：`gh api "repos/xiaobaiqiudai555/workbench/pages/builds?per_page=1"`。

## 数据与隐私

- 所有业务数据在浏览器 `localStorage` 的 `workbench.v1`；AI Key 单独在 `workbench.aiKey`，不导出、不进仓库。
- APK 的 WebView 数据与浏览器/PWA 数据是分开的；目前有导出、没有导入。
- APK 1.7.0 起内置全部页面、图标和词库，离线也能用；AI 分析/解卦需联网和 Key；热榜是打包时快照。
- PWA 的单词页首次要联网加载约 4MB 词库（联网一次后会缓存）；离线模式依赖 Service Worker。
- 旧 PWA 图标更新后，桌面快捷方式可能需要删掉重新添加到主屏幕。

## 当前已完成需求（无需重做）

- 单页工作台、今日/周矩阵/统计/设置、词库、健身、周易、深色卡片层次改造
- PWA 安装与离线、APK 打包 1.0.1→1.7.0；1.7.0 起 APK 内置全部网页资源（页面/图标/词库/热搜快照），离线可用
- 图标逐步迭代为：奶油鱼 → 蓝色小鲸鱼 → Q 版小肥鱼 → 参考两张贴吧图重绘 → 半睁眼小肥鱼头像 → 当前手绘稿墨线图标（1.6.0）
- 页面导航从半睁眼小肥鱼头改为简单几何图形 + 小色点；关于页改为手绘墨线插图
- 单词页缓存/超时/清缓存重试修复
- 卡片层次系统（主卡/任务主卡/次卡/功能卡）

## 新对话快速开始

1. 读本文件；需要看功能细节再读 `README.md`。
2. 先看 `index.html` 的顶部样式与底部脚本，确认当前版本和 DOM 结构。
3. 继续改 UI 前先跑本地服务截一版现状；改完检查手机宽度。
4. 改网页后线上/PWA 立即生效；APK 从 1.7.0 起内置网页资源，要重打 APK 才会更新（版本号 +1）。
5. 发布用 `scripts/push_github.ps1`，不要和之前失败的 `git push` 纠缠。
