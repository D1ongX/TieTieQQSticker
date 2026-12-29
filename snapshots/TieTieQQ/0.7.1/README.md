# 贴贴 QQ 0.7.1

用于 QQ 9.1.25.607、com.tencent.mqq、iOS 16 及以上 ARM64。使用同版本的离线说明查看安装方式和界面截图。

打开面板默认直接发送，点图不再弹窗。长按预览、移动和取消不会提交图片。会话变化时停止本次发送。QQ 实际处理和送达仍需真机验证。

在文件夹按钮右侧打开设置。在「表情包排序」和「贴纸与封面」中长按行末的三条杠，拖到目标位置后松手。拖到列表边缘时会自动滚动。松手后保存顺序，也可以点序号跳到指定位置。封面可以固定为某张图片或跟随首图。设置按包名和文件名保存，账号间共用同一安装下的图库和偏好。

设置支持分组标题、底栏名称、操作栏固定状态和各按钮可见性。新打开面板时选择第一个可见操作，全部隐藏时点图直接发送。

iPad 会按当前聊天分栏和输入栏定位入口。空间足够时显示在笑脸和加号之间，较窄时显示在输入栏上方。只有能从当前可见会话核对到发送对象时才允许直接发送。iPhone 继续使用原来的入口定位。

单张 20 MiB。手填路径使用当前安装 Documents 下的相对路径或应用有权读取的绝对目录。导入为复制，同名跳过。唯一内置包是 00 传图测试。旧样图按包名、文件名、大小和内容指纹排除，未删除用户磁盘上的文件。

## 构建与模拟检查

Windows 本次环境使用 Python 3.10、Pillow 11.3.0、ziglang 0.13.0、macholib 1.16.4、LLD 19.1.7。使用原版 TieTieTrial-0.5.3-unsigned.ipa，环境变量 TRIAL_IPA 指向该文件，LLD 指向带 Darwin 支持的 rust-lld.exe。TIETIE_TOOLS 可指定 ziglang 和 macholib 的共同上级目录。脚本不会读取签名身份。PowerShell 示例在源码目录中执行。

    python -m pip install Pillow==11.3.0
    python -m pip install --target iosbuild ziglang==0.13.0 macholib==1.16.4
    python build.py

不设置 TRIAL_IPA 时把原试用版放在源码目录。不设置 LLD 时在源码目录放 rust-lld.exe。默认输出 dist。可选测试在构建完成后执行。使用 Python、Node.js 和 Playwright 1.66.1。

    python -m pip install lief==0.17.6 unicorn==2.1.4
    python verify-arm64.py
    npm install --no-save playwright@1.66.1
    npx playwright install chromium webkit
    node panel-test.cjs
    node panel-test.cjs webkit

verify-arm64.py 在模拟环境中运行刚编译的 ARM64 代码，覆盖聊天入口、面板布局、扫描、导入和图片回传，并生成 wire.json。iPad 布局用横屏截图和竖屏模型验证。verify_pad.py 提供模拟的 UIKit 视图。panel-test.cjs 用原版页面回放消息，验证图片解码、预览、排序、取消手势、边缘滚动和重开恢复。测试未连接 QQ 账号。iPadOS 16.1.1 上 QQ 的实际视图结构、签名安装、文件权限和发送仍需真机确认。
