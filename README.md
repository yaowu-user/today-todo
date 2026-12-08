# 今日待办 · Today Todo

一个安静、离线可用的每日待办清单。

**纯前端、零依赖、零构建、零后端** —— 整个应用就是一个 `index.html`（CSS / JS 全部内联），双击即用；数据全部保存在浏览器本地，不上传任何服务器。同时提供 PWA 离线安装与 Android APK。

---

## 功能

### 任务管理

- **新增 / 勾选 / 删除 / 编辑** 任务，空白内容不会写入
- **优先级**：高 · 中 · 低三档，用不同颜色标识并按优先级排序
- **剩余计数 + 进度线**：实时显示未完成数量与完成比例
- **全部清空**：需要二次确认，避免误触
- **空列表引导**：没有任务时给出友好提示，而不是一片空白

### 每日签到

- 连续签到 **1–2 天** 每天 **50 金币**
- 连续签到 **3–6 天** 每天 **100 金币**
- 连续签到 **7 天及以上** 每天 **300 金币**
- **断签即归零**，重新从第 1 天开始
- 每天一句激励语，共 30 条循环使用，语言幽默不鸡汤

### 历史记录

- 只要不删除，做过的任务就一直留着
- **按日期回查**：查看过去任意一天做了什么，支持前后翻页与跳转
- **关键词搜索**：跨日期检索历史任务
- 全部视图按天分组展示

### 其他

- 手机端优先布局，360px 窄屏可用
- 深色模式自适应（`prefers-color-scheme`）
- PWA：支持「添加到主屏幕」，离线打开
- 存储异常时降级到内存模式并在顶部提示，不会白屏

---

## 快速开始

### 网页版

直接双击 `index.html` 即可。若要启用 PWA 离线能力，需要起一个本地静态服务（Service Worker 在 `file://` 下不生效）：

```bash
python -m http.server 8080
# 打开 http://localhost:8080
```

部署到任意静态托管（GitHub Pages / Vercel / Netlify）均可，无需构建步骤。

### Android APK

`today-todo.apk` 是已签名的安装包（约 54 KB，Android 5.0+，**不申请任何权限**）。

安装：传到手机 → 点开 → 允许「安装未知来源应用」→ 完成后桌面出现「今日待办」图标。

---

## 项目结构

```
.
├── index.html              # 应用本体（HTML + 内联 CSS/JS，零依赖）
├── manifest.json           # PWA 清单
├── sw.js                   # Service Worker：导航 network-first，静态资源 cache-first
├── icons/                  # 应用图标（192 / 512 / maskable / apple-touch）
├── today-todo.apk          # 已签名的 Android 安装包
├── tools/                  # APK 打包源码
│   ├── AndroidManifest.xml # 包名 com.todaytodo，无权限，锁定竖屏
│   ├── MainActivity.java   # 全屏 WebView 外壳
│   └── make_icons.py       # 启动图标生成器（纯 Python，无第三方依赖）
├── APK-README.md           # APK 适配细节与重新打包步骤
├── LICENSE
└── README.md
```

> `tools/*.keystore` 签名密钥已通过 `.gitignore` 排除，不随仓库分发。

---

## 技术实现

| 关注点 | 做法 |
|---|---|
| 架构 | 单文件 `index.html`，无框架、无打包工具、无 npm 依赖 |
| 存储 | `localStorage` 多键分离：`today-todo:v1`（任务）、`today-todo:checkin:v1`（签到） |
| 容错 | 启动时做写入探测，失败则降级到内存存储并在界面顶部提示 |
| 离线 | Service Worker 预缓存全部资源，缓存版本号手动递增 |
| 日期 | 全部按本地时区的 `YYYY-MM-DD` 字符串处理，避免时区偏移 |
| 主题 | CSS 自定义属性驱动的「纸墨编辑风」：纸色 `#F7F3EA`、墨色 `#17150F`、朱红 `#C14A2E`；宋体衬线标题 + 等宽数字，细线分隔，无渐变无阴影 |

### 数据说明

数据仅存于当前浏览器 / 当前 App 的 `localStorage`，**网页版与 APK 的数据互不互通**，清除浏览器数据会一并清除任务。目前未接入账号与云端同步。

---

## 重新打包 APK

环境：JDK 17+、Android SDK（`platforms;android-34`、`build-tools;34.0.0`）、新版 d8/r8。

完整七步流程（aapt2 编译 → 链接 → javac → d8 → 打包 assets → zipalign → apksigner）见 [APK-README.md](./APK-README.md)。

---

## License

[MIT](./LICENSE)
