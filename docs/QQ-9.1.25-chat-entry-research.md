QQ 9.1.25.607 聊天页面与入口定位研究索引

整理日期：2026-12-29。依据本地已有的静态分析记录、适配源码和测试说明整理。本次重新核对了文本与源码，未重新运行历史测试，也没有新增真机验证。

这些资料对继续开发聊天页插件、排查入口不显示、适配 iPad 分栏很有价值。核心成果是聊天控制器、工具栏和按钮锚点的识别，以及随窗口和分栏变化重新定位的方法。

样本与证据范围

已有记录对应用户提供的 `QQ_9.1.25_图层1.1.2.ipa`，记录的 QQ 版本为 9.1.25.607。包中还包含图层插件，结论应与这个样本绑定。

- IPA SHA-256：`cbd4de8e4529c577a0842715231d3fc8577688cee8e5a470b447fd647fab22da`
- QQ 主程序 SHA-256：`4cc123b64c5fff3b84bb947689c33f4f9234c26ccc60b0e2f14d4e5ef3b7c4b9`
- 上述标识来自已有的 `reference072.json`、`reference073.json`；本次未重新对原始 IPA 计算哈希。

下文来源路径均相对于 `projects/qq-tietietrial-0-5-3-unsigned/work/`。类名和方法名可由静态记录支持；插件怎样遍历视图、放置按钮，是本项目的实现选择。历史 ARM64 测试使用模拟的 UIKit/QQ 对象，不能据此声称已在真实 iPhone/iPad 验证。

1. 聊天页面和工具栏的具体定位线索

| 对象 | 已找到的类或字段 | 主要来源 |
| --- | --- | --- |
| 普通单聊页面 | `C2CAIOChat.C2CAIOChatViewController` | `pad072-metadata.txt:1`；`v071/Host.inc:38` |
| 群聊页面 | `GroupAIOChat.GroupAIOChatViewController` | `pad072-metadata.txt:101`；`v071/Host.inc:38` |
| 通用聊天页基类 | `AIOLib.AIOBaseChatViewController` | `targetDetail.txt:60`；`pad072-metadata.txt:356` |
| 聊天页容器字段 | `chatTableContainer`、`shortcutBarContainer`、`richBoardContainer`、`floatingViewContainer` | `targetDetail.txt:102` 起，属于 `AIOBaseViewController` 的记录 |
| 工具栏基类 | `AIOLib.AIOShortcutBarBaseView` | `pad072-metadata.txt:364` |
| NT 工具栏派生类 | `NTAIOChat.NTAIOShortcutBarBaseView` | `pad072-metadata.txt:212` |
| 工具栏容器控制器 | `AIOLib.AIOShortcutBarContainerViewController` | `pad072-metadata.txt:375` |
| 表情按钮控制器 | `NTAIOChat.NTAIOShortcutBarItemEmotionViewController` | `pad072-metadata.txt:252` |
| 加号按钮控制器 | `NTAIOChat.NTAIOShortcutBarItemPlusViewController` | `pad072-metadata.txt:320` |
| 按钮图标视图 | `AIOLib.AIOShortcutBarItemIconView`，记录有 `iconImageView` | `pad072-metadata.txt:403` |
| 扩展点击区域的图标视图 | `NTAIOChat.AIOShortcutBarItemIconExtendHitView`，记录有 `ntHitTestEdgeInsets` | `pad072-metadata.txt:144` |

`v071/Host.inc` 中的 `lookup()`、`chatOwner()`、`visibleBar()`、`displayedChat()` 已把这些线索用于定位：先识别工具栏，再沿视图的响应链找所属聊天控制器，并检查可见性与点击命中情况。旧版兼容路径还包括 `QQInputbar`、`QQInputTextView`、`QQBaseChatViewController`。

`displayedChat()` 的实现继续查找 `NTBaseAIO.NTAIOChatBaseViewController` 上的 `chatContext`，并核对 `AIOChatParameter.AIOChatContext` 类型及 `chatType`。这部分用于确认当前会话，相关代码见 `v071/Host.inc:113`、`v074/Host.inc:115`。这里描述的是现有实现，不能把整段关系当作已从真机抓取的视图树。

2. 入口放在哪里，已有可复用的布局规则

入口位置依据表情按钮、加号按钮的实时矩形计算。所有矩形先转换到同一个聊天页或当前窗口坐标系，再核对空隙、遮挡和点击区域。因此保存这些算法，比只保存某张截图中的 x/y 更有价值。

0.7.1 的通用 `anchor()` 优先尝试在表情与加号之间放入口，并进行间隙命中测试。来源：`v071/Host.inc:89`。

iPad 的规则更完整：

- `padRect()` 处理窗口坐标转换、可见性和父视图裁剪。来源：`v071/PadHost.inc:19`。
- `padGlyph()` 和 `padRecordIcon()` 尝试定位图标本身，避免直接把被拉伸的整个按钮容器当作图标边界。来源：`v071/PadHost.inc:89`、`:104`。
- 先求安全区、聊天分栏与工具栏的可用交集，再计算表情和加号间的入口。来源：`v071/PadLayout.h:7`、`:11`。
- 布局算法围绕原图标中心预留约 44pt 的点击空间；入口宽度上限 36pt。可用宽度小于 27pt 或高度小于 28pt 时，返回空矩形。这里的数值是项目的布局参数，单位为点。
- `padInlineClear()` 再用命中测试检查候选位置，避免覆盖现有输入控件。来源：`v071/PadHost.inc:176`。
- 旧工具栏兼容路径通过 `_rightLButton` 与 `_rightRButton` 识别表情和更多按钮。来源：`v071/PadHost.inc:131`。

版本差异也值得存档：0.7.1 的 `padFloatingFrame()` 在没有足够间隙时，尝试在输入栏上方放置 38pt 的备用入口；0.7.4 删除了该备用布局，README 明确说明没有可用间隙时隐藏入口。来源：`v071/PadLayout.h:21`、`v071/PadHost.inc:192`、`v074/PadLayout.h`、`v074/README.md:35`。不能把两个版本的行为混记成一套规则。

3. iPad 分栏和聊天页出现时机

`pad072-objc.txt` 与 `reference073.json` 保留了 `QQSplitViewController` 的这些方法：

- `showViewController:forDisplayMode:animated:`
- `showViewControllerAsNavigationController:forDisplayMode:animated:`
- `viewControllerForDisplayMode:`
- `viewControllersDict`

前两个方法记录的类型编码是 `v36@0:8@16Q24B32`，显式参数为控制器对象、无符号 64 位显示模式值和 BOOL。记录还保留了样本中的静态实现地址，例如第一个方法的 `0x10034d570`；此类地址用于关联该样本，不能直接作为其他包的固定地址。

据此实现的后续适配有两项价值：

- `v074/Runtime.inc:15` 的 `ttControllerChildren()` 同时遍历标准 `childViewControllers` 和 QQ 的 `viewControllersDict`。
- `v074/Hooks.inc` 保留并调用原来的分栏切换、聊天页 `viewDidAppear:` 方法，随后记录所选页面，立即重查一次，并在约 0.32 秒后再次定位。`v074/PadWindow.inc:41` 还处理所选页面尚未挂到窗口的情况。

这些代码覆盖“聊天页在选择会话后才出现”和“分栏状态来自自定义字典”的场景，适合保留用于继续排错。现有材料没有证明用户真机上的入口问题一定由这些场景导致。

4. 窗口和设备识别的排错线索

0.7.1 的 `keyWindow()` 与后续 `padWindows()` 有明显差异：后续实现遍历前台 scene 和内容窗口，并结合已选聊天页选择窗口。来源：`v071/Host.inc:13`、`v074/PadWindow.inc:14`、`:41`。这可以用于研究多窗口情况下为什么找到了错误的承载窗口。

`reference072.json` 还记录：样本自带的 `QQHookByX.dylib` 为 `userInterfaceIdiom` 注册了替换实现。原记录明确说明，没有解出目标类字符串，也没有确认用户设备上的实际返回值。因此只能把它作为机型判断可能受影响的线索。后续代码结合 `hw.machine`、设备 model 和窗口特征识别 iPad，见 `v074/Runtime.inc:30`、`v074/PadWindow.inc:34`。

5. 其他值得保留的研究

| 方向 | 现有内容 | 边界 |
| --- | --- | --- |
| 图片与表情发送 | `target.txt`、`targetDetail.txt` 记录 `NTFaceSendHandler`、`sendWisdomPicWithImageData:`、`sendCustomFace:context:` 等候选方法 | 静态方法存在、代码提交调用与消息实际送达是不同的验证阶段 |
| 设置页入口 | `reference073.json` 记录 `QQAuxiliarySettingsMethodsTool`、两套辅助功能设置 processor、`QQSettingsViewProvider` 及原生列表行构造 | 0.7.3 的诊断入口方案在 0.7.4 被移除，保留 0.7.3 资料有独特价值 |
| 点击回调参数 | `QUIListSingleLineConfig` 的 `setDidSelectBlock:` 回调包含所选 cell 和 indexPath，记录含静态指令依据 | 针对所记录样本 |
| 元数据提取方法 | `metadata.py`、`ui.py`、`swiftmeta.py`、`target.py`、`look.py` | 是针对当前样本编写的脚本；例如 `ui.py` 含样本路径和地址范围，换包前需检查 |

清理前适合单独保留的内容

建议把下列内容作为研究存档，与“只保留到 0.7.1 的 deb/dylib”分开选择：

- 分析结论：本笔记、`reference072.json`、`reference073.json`。
- 静态证据：`pad072-metadata.txt`、`pad072-objc.txt`、`target.txt`、`targetDetail.txt`、`qqUI.txt`。
- 提取工具：上述五个 Python 脚本及其实际需要的本地辅助文件。
- 定位实现：保留自己的完整源码目录及构建说明，尤其是 `Host.inc`、`PadHost.inc`、`PadWindow.inc`、`Runtime.inc`、`Hooks.inc`、`PadLayout.h`。有些文件只在后续版本存在。
- 版本取舍：至少能比较 0.7.1 的布局、0.7.3 的诊断入口和 0.7.4 的简化实现；后两者的研究内容并不要求同时保留对应成品。

特别注意：`Host.inc`、`PadHost.inc`、`PadWindow.inc`、`Runtime.inc`、`Hooks.inc`、`Library.inc` 包含实质源码。此前仅按 `.py/.m/.h/.md` 等扩展名统计文本的做法会漏掉它们，不能把 `.inc` 整类当作可删除的生成缓存。

GitHub 存档可优先收录自己的研究笔记、解析脚本、适配源码和必要的结构摘录；原始 QQ IPA 与完整二进制样本可保留在本地，用版本和 SHA-256 与文档关联。原笔记整理时未上传或删除文件；本仓库为此后应用户要求建立的研究存档。
