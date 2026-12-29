# 贴贴 0.5.4 · 本地贴纸面板

iOS 16 及以上的 Swift Package 组件源码。包内没有 QQ、插件二进制、账号数据或安装文件。此版尚未连接 QQ 聊天发送，也不会自动复制或弹出系统分享。

## 图片位置

    Documents/<当前账号>/CustomFace/贴贴/
        01 猫猫/
            2.png
            10.gif
        02 狗狗/
            1.jpg
            2.webp

只读取分类下的直接图片文件。扫描结果按自然顺序排列，支持 GIF、PNG、JPG、JPEG、WebP，忽略大小写。空文件、隐藏项、符号链接、散图和多级子目录不参与索引。后缀和非零长度检查不能证明文件完整。文件名和相对路径用于匹配记录，同名覆盖会沿用条目。目录和账号由宿主提供，程序不会创建、重排或删除表情目录里的任何文件。每个账号的最近记录单独保存在 UserDefaults 中，最多 40 条，和旧版记录分开存放。

## 宿主组件的接入条件

只在可以提供会话上下文的宿主中使用。工具栏、笑脸、加号、聊天列、可见消息区域和当前账号需由宿主提供。聊天列不能是滚动视图。宿主在布局、键盘和分屏变化后需重新传入扣除输入框及键盘后的消息区域。每个会话独立持有一份面板。切换账号或聊天前调用 popover.detach()，丢弃旧面板并重新创建。仅暂时关闭使用 dismiss()。

    let entry = StickerEntry(toolbar: toolbar, face: smile, plus: more)
    guard let panel = StickerPanel(account: account) else {
        entry.detach()
        return
    }
    let popover = StickerPopover(canvas: chatColumn, panel: panel, entry: entry)
    popover.layout(in: messageRect)
    self.stickerPopover = popover

入口按笑脸和加号视图的实际边框计算可用区域。水平净空少于 24 pt 或两者中心距离少于 48 pt 时隐藏入口。24 pt 是本组件的布局取值，仍需在真机上评估点按舒适度及宿主额外的热区。原生控件位置不变。

## 点击与回执

长按约 390 毫秒预览，松手收起。单击把选中文件的本地 URL 交给 onPick。未连接时提示用户，不创建成功记录。宿主应在提交时检查会话仍然有效，按原文件读取，不重编码图片。每次请求独立完成，主线程只回报一次。只有宿主确认提交成功才回报 true。分享面板关闭、复制完成、上传开始均不足以证明提交成功。消息到达另一设备及画质保留需分别验证。

重复回执和已卸载面板的迟到回执会被忽略。宿主仍须负责取消或妥善完成已提交的发送，卸载 UI 不能撤回已发送的消息。连续点击会产生独立请求，最近记录按成功回执到达顺序排列。

## 已验证范围

已检查 Swift 文件语法。Windows 对照测试复现目录规则，以 Chromium 的模拟宿主测试实际 Panel.html。测试涵盖单击、长按、取消、滑动、连点、搜索、刷新、过期条目、失败与成功回执、最近使用去重和 40 条上限。另附目录和工具栏的 XCTest 源码。没有 Apple SDK 编译结果，XCTest 和 UIKit 真机测试尚未执行。
