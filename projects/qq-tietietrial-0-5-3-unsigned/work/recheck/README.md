# 贴贴 QQ 0.6.0 测试版

面向自有设备的本地表情包扩展。仅匹配 com.tencent.mqq、QQ 9.1.25、构建 9.1.25.607。目标为 iOS 和 iPadOS 16 以上的 ARM64 设备。当前只有 Windows 交叉编译、静态分析和浏览器界面回归结果，需在实际设备上验证。

## 选择一种安装方式

- 设备已经通过 Sileo 使用 RootHide 的 iphoneos-arm64e 软件源，选择 TieTieQQ_0.6.0_iphoneos-arm64e.deb。
- 已经使用 /var/jb 根目录且包架构为 iphoneos-arm64 的环境，选择 TieTieQQ_0.6.0_iphoneos-arm64.deb。
- 需要使用整包时，选 QQ-9.1.25.607-TieTie-0.6.0-needs-signing.ipa。此副本包含原包的图层插件及其依赖，还需使用自己的有效签名重新签署主程序、扩展与嵌入代码。改动应用标识后贴贴不会启用。请先备份数据，在独立测试设备核验。不要为测试卸载日常使用的 QQ。
- TieTieQQ.dylib 是同一份插件，供单独检查和已有的本地开发流程使用。选用 DEB 或集成版后不再重复加载它。

两个 DEB 只在软件包架构和安装前缀上有区别，内含同一个 arm64 动态库。没有安装脚本。RootHide 的包架构与处理器的架构名称含义不同，按现有包管理器选择。出现架构不匹配或依赖不满足时请取消。无需安装旧版探针、防撤回包或试用版应用。

## 使用与回退

在普通好友或群聊天里收起键盘。寻找笑脸、加号之间或输入栏右上方的蓝色折角图标。点开后按顶部横条拖动。点浮窗以外的聊天区或右上角 × 关闭。顶部文件夹按钮可选取多张图片、整个文件夹或刷新。首次打开会写入 4 包 40 张样图。长按约 390 毫秒预览，松手取消。选「确认发送」后点一张图，先核对当前收件人并试按取消，确认无误再向测试聊天提交。插件只提交原文件数据，QQ 负责后续处理，图片格式、显示尺寸、动画与送达情况以接收端为准。

「粘到 QQ」要求空白、可编辑的 QQ 输入框。「粘到 QQ」和「复制原图」都会覆盖本机剪贴板。没有看到正确图片时不要发送。系统分享由你另选目标。结果不明确时先查看聊天记录，避免重复投递。

资料保存在 QQ 沙盒 Documents/CustomFace/贴贴/<包名>/<文件名>。同一安装下的帐号共用此库和最近 40 个相对路径。插件不读取帐号标识、历史聊天内容或原剪贴板。导入支持 GIF、PNG、JPG、JPEG 和 WebP，每张最多 12 MiB。每批检查至多 2400 个文件、写入至多 256 MiB，面板最多显示 2400 张。不覆盖同名文件。隐藏项和符号链接会跳过。面板未提供删除功能。请保留原图。

若插件异常，关闭 QQ，并在包管理器中单独移除 TieTie QQ。重新启动 QQ。整包用户可用原有安装及备份恢复。卸载插件不会主动清理导入的文件。移除整个 QQ 有丢失本地数据的风险。

## 代码与复现

- TieTieQQ.m 管理生命周期、浮窗、导入、WebKit 事件和原生确认。
- Host.inc 识别聊天、计算按钮位置并核对当前聊天上下文。发送仅接受本次索引中的贴纸编号。收件人由 QQ 当前界面决定。
- Library.inc 限制文件范围，检查常见图片头，处理样图、导入和索引。
- Panel.html 包含搜索、底部分类、预览、列数、模式与最近使用。文件选择和实际传图需要 iOS 原生组件。
- Compat.h 仅为 Windows 上未装 Apple SDK 的目标编译声明使用。工作目录生成的 stub 文件仅参与链接。
- assets.py 从原试用版读取 40 张样图，构建动态库自带的资源。build.py 构建和校验动态库与两个 DEB。QQ 客户端和其他插件不放入源码包。
- checks 下有输入文件摘要、链接记录、集成包变更清单及浏览器实测日志。无需把它们传入手机。

Windows 本次环境使用 Python 3.10、Pillow 11.3.0、ziglang 0.13.0、macholib 1.16.4、LLD 19.1.7。使用原版 TieTieTrial-0.5.3-unsigned.ipa，环境变量 TRIAL_IPA 指向该文件，LLD 指向带 Darwin 支持的 rust-lld.exe。TIETIE_TOOLS 可指定 ziglang 和 macholib 的共同上级目录。脚本不会读取签名身份。PowerShell 示例在源码目录中执行。

    python -m pip install Pillow==11.3.0
    python -m pip install --target iosbuild ziglang==0.13.0 macholib==1.16.4
    python build.py

不设置 TRIAL_IPA 时把原试用版放在源码目录。不设置 LLD 时在源码目录放 rust-lld.exe。默认输出 dist。生成的 samples.json 和 fixtures 由界面回归脚本使用。可选测试依赖 Node.js 和 Playwright 1.66.1。

    npm install --no-save playwright@1.66.1
    npx playwright install chromium webkit
    node panel-test.cjs
    node panel-test.cjs webkit

浏览器测试以本地图片拦截和模拟桥接替代 iOS。消息调用次数和状态处理已经检查。浏览器不运行 QQ、UIKit 或签名流程。
