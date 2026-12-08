# 「今日待办」Android APK 打包

把网页版打包成原生 Android App（.apk），装上就能用，完全离线、不需要任何权限。

## 成品

| 文件 | 说明 |
|---|---|
| `today-todo.apk` | 可直接安装的安装包（54 KB，Android 5.0+） |

安装方式：传到手机（数据线/微信文件传输/网盘），点开 APK，允许"安装未知来源应用"即可。
首次打开后图标会出现在桌面，名称"今日待办"。

校验：sha256 `5000a2c3d62bffa456d0b3284ebae5bab83544bfbee1a97c0c092add304d1c01`

## 这个 APK 里有什么

- 全部网页资源都打在包里：`index.html`（页面）、`manifest.json`、`sw.js`、`icons/`（三个尺寸图标）
- 原生外壳 `MainActivity.java`：一个全屏 WebView，加载 `file:///android_asset/index.html`
- 启动图标：按 mdpi/hdpi/xhdpi/xxhdpi/xxxhdpi 五档密度生成，另附 Android 8+ 自适应图标
- 签名：自签名的 release 包（签名密钥不随仓库分发，需按下方步骤自行生成）

## App 里做了哪些适配

1. **离线**：资源随包分发，不依赖网络；也没有申请任何权限（无 INTERNET、无存储权限）。
2. **数据持久化**：任务、签到、历史记录仍走页面里的 `localStorage`，由 WebView 的系统 DOM Storage 落盘，卸载 App 前一直保留。
3. **Service Worker**：`file://` 协议下不可用，已自动跳过注册（资源本就在包内，不依赖缓存）。
4. **安装按钮**：原本给"添加到主屏幕"用的 PWA 按钮在 App 内自动隐藏。
5. **缩放**：`user-scalable=no`，避免双指误触缩放；系统字号放大仍生效。
6. **屏幕方向**：锁定竖屏，与网页设计一致；软键盘弹出时自动 resize。
7. **状态栏/导航栏**：颜色与纸墨主题一致，深色文字。

## 自己重新打包

源码在 `tools/`：

```
tools/
  AndroidManifest.xml     # 清单：包名 com.todaytodo，无权限，竖屏，LAUNCHER
  MainActivity.java       # WebView 外壳
  make_icons.py           # 启动图标生成器（纯 Python，无第三方依赖）
```

> `todo.keystore` 已被 `.gitignore` 排除。重新打包时请自行生成一份并妥善保管 —— 一旦丢失，已安装用户将无法覆盖升级。

环境要求：JDK 17+、Android SDK（platforms;android-34、build-tools;34.0.0）、新版 d8/r8。

步骤：
```bash
# 1. 生成图标（输出 app/res/mipmap-*）
python tools/make_icons.py

# 2. 拷贝网页资源到 assets（index.html / manifest.json / sw.js / icons/）

# 3. aapt2 编译资源
aapt2 compile --dir app/res -o out/compiled/res.zip

# 4. aapt2 链接（生成基础 APK 与 R.java）
aapt2 link -o out/app-unsigned.apk \
  -I $ANDROID_HOME/platforms/android-34/android.jar \
  --manifest app/AndroidManifest.xml \
  -R out/compiled/res.zip --java out/gen \
  --auto-add-overlay --min-sdk-version 21 --target-sdk-version 34

# 5. 编译 Java 并转 dex
javac --release 17 -classpath $ANDROID_HOME/platforms/android-34/android.jar \
  -d out/classes out/gen/com/todaytodo/R.java app/src/com/todaytodo/MainActivity.java
# 注意：JDK 26 + 自带 d8 8.2.2 会崩，需单独下载 r8 8.7.14
java -cp r8.jar com.android.tools.r8.D8 \
  --lib $ANDROID_HOME/platforms/android-34/android.jar \
  --output out --min-api 21 out/classes/com/todaytodo/*.class

# 6. 打包 dex + assets，zip 对齐
cd out && jar uf app-unsigned.apk classes.dex assets/...
zipalign -f -p 4 app-unsigned.apk app-aligned.apk

# 7. 签名（先自行生成密钥，口令请换成你自己的）
keytool -genkeypair -keystore todo.keystore -alias todo \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -dname "CN=TodayTodo, O=TodayTodo, C=CN"
apksigner sign --ks todo.keystore --ks-key-alias todo \
  --out today-todo.apk app-aligned.apk
```

## 和网页版的区别

| | 网页版 | APK |
|---|---|---|
| 入口 | 浏览器打开链接 | 桌面图标，独立窗口 |
| 离线 | 首次访问后缓存 | 安装即离线 |
| 更新 | 重新发布即可生效 | 需重新打包安装 |
| 数据 | 浏览器 localStorage |  App 内 localStorage（两者不互通） |
