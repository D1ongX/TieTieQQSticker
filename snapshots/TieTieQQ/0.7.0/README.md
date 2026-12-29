# 贴贴 QQ 0.7.0

用于 QQ 9.1.25.607、com.tencent.mqq、iOS 16 及以上 ARM64。使用同版本的离线说明查看安装方式和界面截图。

打开面板默认直接发送，点图不再弹窗。长按预览、移动和取消不会提交图片。会话变化时停止本次发送。QQ 实际处理和送达仍需真机验证。

在文件夹按钮右侧打开设置。切换分组标题、底栏名称、操作栏固定状态和各按钮可见性。新打开面板时选择第一个可见操作，全部隐藏时点图直接发送。用箭头或序号移动表情包和贴纸。封面可以固定为某张图片或跟随首图。设置按包名和文件名保存，账号间共用同一安装下的图库和偏好。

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

verify-arm64.py 在模拟环境中运行刚编译的动态库中与扫描、文件夹导入和图片回传有关的 ARM64 代码，生成 wire.json。Objective-C 运行时、Foundation、虚拟文件系统、任务队列及 WebKit 接口均为模拟。panel-test.cjs 用原版页面和原有的内容安全策略，按页面请求编号回放消息，并模拟错误及超时。验证了原图字节、解码、长按预览的 GIF 画面变化、单张重试、切换包和刷新。测试未连接 QQ 账号，不覆盖真机的文件权限、进程调度、发送或签名安装。
