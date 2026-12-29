# 贴贴传图 0.5.3

这个测试版用来观察 QQ 9.1.25 收到的是静图、动图还是文件。应用标识为 local.tietie.transfertrial，与 0.5.2 的「贴贴试用」独立。两个版本可以分别保留，不共享贴纸和最近使用记录。IPA 未签名，目标系统是 iOS 和 iPadOS 16.0 及以上的 ARM64 设备。

## 用一分钟测试

1. 在 iPhone 上用之前安装 0.5.2 的方式安装「贴贴传图」。首次启动预期会看到 4 包、40 张。点笑脸右侧的蓝色折角按钮，找到「00 传图测试」。
2. 长按黄色 GIF，确认它在预览里上下跳，松手后预览收起。长按不会复制或分享。
3. 底部默认选中「复制原图」。先点蓝色 PNG，看到复制提示后切到 QQ，长按输入框并粘贴，检查图片和接收人再发给自己。再用黄色 GIF 重复一次。每点一张都会替换本机剪贴板内容。没有复制成功提示时请勿直接粘贴，以免发出之前的内容。
4. 切回「贴贴传图」，点底部「系统分享」，再点黄色 GIF。在分享菜单中选择 QQ，核对接收人后发给自己。没有 QQ 时可查看「更多」。依然找不到就记下「没有 QQ」。
5. 请分别看消息气泡和点开大图后的效果。可以回复「PNG 粘贴正常，GIF 粘贴后静止、点开会动，GIF 分享后变成文件」这样的简短结果。只需描述实际现象，无需发送聊天截图或 QQ 安装包。

## 其他功能

「本地模拟」只在应用里模拟聊天。浮窗可以拖动，搜索、调整列数、刷新和最近使用均保留。最近使用最多保存 40 个相对路径，记录复制、系统报告完成的分享和本地模拟，不代表对方已收到图片。取消分享不会记录。重新启动后默认选中「复制原图」。

想添加自己的图片时，可在「文件」的「我的 iPhone」或「我的 iPad」下找到「贴贴传图」，在 CustomFace 下新建子文件夹，每个文件夹是一包。复制少量 PNG、GIF、JPG 或 WebP 后点浮窗的刷新图标。请保留原文件。测试样例只在首次创建 CustomFace 时复制。大量图片和超大文件可能导致加载缓慢。

## 测试范围

应用只扫描自己的 Documents/CustomFace。它不会访问 QQ 的目录或当前聊天，也不会自动发消息。复制按文件扩展名写入对应类型的原始数据，系统分享提交单个本地文件 URL。接收端可以改变图片格式或将它当作文件。两个通道的结果都不能证明 QQ 内置发送可用。请在真机上验证启动、系统剪贴板、iPad 分享弹窗和 QQ 的实际处理结果。

## 源码和构建

native/main.m 实现独立测试应用，native/Trial.html 包含本地界面。native/PublicAPI.h 为 Windows 交叉编译提供所用的精简声明。若有 Apple SDK，main.m 直接使用 UIKit 和 WebKit 的系统头文件。

Windows 构建使用 Python 3.10、Pillow 11.3、ziglang 0.13.0 和 macholib 1.16.4。若需自行构建，可在解压目录运行以下命令。

    python -m pip install Pillow==11.3.0
    python -m pip install --target iosbuild ziglang==0.13.0 macholib==1.16.4
    python build.py
    python package_trial.py

TIETIE_TOOLS 可以指定工具目录，TIETIE_OUT 可以指定输出目录，默认输出位于上一级 outputs。脚本检查 ARM64 和系统版本、对象字段偏移、应用元数据、资源以及 GIF 帧。打包脚本不会签名和安装。

可选界面回归使用 Node.js 和 Playwright Chromium。设置 PLAYWRIGHT_BROWSERS_PATH 指向已安装 Chromium 的 Playwright 浏览器目录，安装 playwright 包后运行 node device.cjs。该脚本模拟原生回调，无法验证 iOS 系统行为或 QQ 的接收结果。
