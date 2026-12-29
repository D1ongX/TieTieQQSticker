# 贴贴 0.5 iOS 组件源码

这是 iOS 16+ 的 Swift Package，供集成开发使用。压缩包不能直接安装到手机，未包含 QQ 或任何账号数据。Windows 网页试用版单独提供。

## 在 Filza 中整理图片

在当前账号已有的 Documents/账号数字目录下找到 CustomFace。若目录尚不存在，可以新建同名文件夹。只需在里面放入自己的贴纸包子文件夹。请保留 QQ 原有文件。

    Documents/
      <当前账号数字>/
        CustomFace/
          01 猫猫/
            1.gif
            2.png
          02 日常/
            01.webp
            02.jpg

程序从宿主的 Documents 目录开始定位。无需保存容器 UUID。每个一级子文件夹对应一包，按文件名自然排序，第一张为封面。仅列出直接位于包内的非空 GIF、PNG、JPEG、JPG、WebP 文件，跳过隐藏项和符号链接。没有扫描根目录散图、其他账号和更深层子目录。程序不写入或整理 CustomFace。不要把账号根目录选作网页版的贴纸目录。

## 组件边界

- StickerIndex 通过传入的账号数字读取当前容器的目录。无需手填完整绝对路径。宿主必须明确提供当前账号，不会自动猜测目录。
- StickerEntry 把折角贴纸图标作为普通子视图叠放在现有工具栏上。传入工具栏、原笑脸和右侧加号视图，宿主完成布局后调用 layout()。不会修改任何原有按钮的位置或约束。位置按两个中心点的相对距离计算，水平间隔最多 34 pt。若两个中心相距不足 48 pt 会隐藏入口，避免图标重叠。窄屏下仍需真机检查相邻按钮的实际点按范围。
- StickerPanel 提供本地 WKWebView 和贴纸索引。页面只收到临时图片编号、文件名和包名。点击刷新图标重新读取目录。点击贴纸后触发 onPick 回调，长按只预览。宿主回报成功后才更新最近使用，最多 40 张。历史按账号保存在 UserDefaults，记录相对路径。切换账号时应销毁旧面板并创建新实例。
- 宿主保留 StickerPopover 实例，传入当前会话的可见消息区域，并提供图片发送接口，准确回报成功或失败。当前没有对接 QQ 的发送接口、视图或账号信息。无发送回调时会显示提示。请勿把本组件包当作 deb、IPA 或现成插件使用。

## 悬浮展示

StickerPopover 将贴纸面板叠放在聊天列的消息区域右下角。点击折角图标开关浮窗，拖动顶栏可调整位置，点击浮窗外的消息区域收起。底部是贴纸包导航。组件不设置消息列表的滚动位置、约束或底部留白。仅当点进搜索框时，系统键盘可能引起宿主自己的布局调整。

在宿主视图控制器中保留浮窗实例。canvas 必须是不滚动的容器，避免使用表格、滚动视图或自动排布子视图的容器。传入的 messageRect 应排除导航栏、输入栏及键盘。每次布局更新都要调用 layout，切换账号或退出会话前调用 detach。浮窗中的刷新按钮用于手动重扫目录。

    let entry = StickerEntry(toolbar: toolbar, face: smile, plus: more)
    guard let panel = StickerPanel(account: account) else { return }
    let popover = StickerPopover(canvas: chatColumn, panel: panel, entry: entry)
    popover.layout(in: messageRect)
    self.stickerPopover = popover

## 验证范围

已在 Windows 上完成 Swift 源码语法解析，以及 Chromium 面板的模拟消息测试，覆盖索引载入、单击、发送失败与成功、最近使用、刷新和空目录。未在 Apple SDK 中编译、签名或安装，未在 QQ、iOS 或 iPadOS 上实测。大量图片、动画解码、屏幕旋转和窄屏触控区域仍需设备验证。

网页版已在 393×852、320×620、1194×834 和 1440×930 窗口下用模拟长聊天验证。开关、拖动、点外部收起均未改变输入栏、消息视口和聊天滚动位置。该测试未覆盖原生 UIKit 的运行效果。
