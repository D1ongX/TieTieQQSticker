# 贴贴 QQ 0.7.4

用户使用 RootHide 版多巴胺 2.4.5.18，并确认 QQ 位于 RootHide 黑名单中。该设置与外部 DEB 无法生效、内置插件 IPA 可以运行的现象吻合。应先将对应的 QQ 移出黑名单，彻底关闭 QQ 再重开测试。本包不会自动调整黑名单或关闭其他隐藏设置。

本版同时规范 RootHide DEB 的链接方式，并移除诊断入口、日志采集和备用悬浮按钮。笑脸旁的贴贴入口及点开后的贴纸选择面板继续保留。尚未连接用户设备，实际加载效果仍需真机确认。

## iPad 使用 RootHide 包

文件为 TieTieQQ_0.7.4_iphoneos-arm64e.deb，Sileo 中显示 TieTie QQ (RootHide)。普通 Rootless 包为 iphoneos-arm64，其安装目录包含 /var/jb。RootHide 使用动态越狱根目录，本版 RootHide 包按其目录规则打包，并单独链接动态库。

RootHide 包的动态库安装名称为 @loader_path/.jbroot/Library/MobileSubstrate/DynamicLibraries/TieTieQQ.dylib，载荷路径为 Library/MobileSubstrate/DynamicLibraries。沿用旧包的载荷路径，以便覆盖更新。RootHide ElleKit 通过这个目录的系统维护符号链接使用其实际注入目录。本包只安装动态库和对应过滤文件，不替换该符号链接，也不修改 RootHide 或 ElleKit。

RootHide 包架构为 iphoneos-arm64e，动态库使用 QQ 可加载的 arm64 指令。动态库仅依赖系统库，没有硬编码 /var/jb 依赖。本插件只访问 QQ 的图库和用户选择的目录，无需访问其他越狱软件的数据。

过滤文件同时包含 QQ 主程序名 QQ、原应用标识 com.tencent.mqq，以及用户指定的 com.tencent.mqq.9125test。包标识继续为 local.tietie.qq607。

1. 将对应的 QQ 从 RootHide 黑名单移出。如果已安装 Choicy，检查 QQ 的插件注入是否启用。
2. 使用 Sileo 覆盖安装 RootHide 包。
3. 完全退出 QQ，再重新打开并进入聊天。应用内插件的加载需要重新启动 QQ。
4. 如果 Sileo 报软件包架构冲突，可仅移除旧版贴贴插件后安装对应包。保留 QQ 及其聊天数据。

DEB 测试需要在没有内置贴贴动态库的 QQ 中进行。已内置 0.7.3 的 QQ 仍会加载 IPA 内部的旧版动态库，安装新版 DEB 不会移除那一份。不要同时向同一个 QQ 加载内置版和 DEB 版。

## 整合 IPA

提供原应用标识和 com.tencent.mqq.9125test 两个版本，均内置 0.7.4，保留用户提供原包里的图层插件，需要沿用现有流程重新签名。自定义标识版本的五个扩展标识符同步修改。

若继续使用内置版，更新到新版 IPA 即可移除旧诊断功能，不再额外安装贴贴 DEB。同一应用安装中的图库和设置继续沿用。不同应用标识的数据容器独立，本版不会自动迁移其他安装中的数据。

## 已移除的功能

- 设置首页及辅助功能中的贴贴诊断行。
- 入口长按诊断、面板内入口报告、复制及分享诊断。
- 事件和窗口结构采集，自动 JSON 日志写入。
- 屏幕边缘及输入栏上方的备用悬浮按钮。没有可用的工具栏间隙时隐藏入口。

原有手动导出的日志文件保留，不会自动删除用户已保存的文件。

## 保留的功能

点击图片直接发送、20 MiB 上限、文件夹及手填路径导入、三条杠拖动表情包和贴纸排序、包封面、名称与顶部操作显隐、唯一内置的「00 传图测试」、iPad 左侧会话延迟打开聊天页、横竖屏及硬件型号识别。发送前仍核对当前会话，切换会话后停止原发送。

## 检查范围

普通版和 RootHide 动态库均通过 ARM64 编译代码测试。QQ、UIKit、Objective-C、系统文件和消息送达由模型提供。测试覆盖延迟创建聊天页、分栏字典恢复、横竖屏、无备用入口、无诊断写入、20 MiB 边界、导入及会话变化。Chromium 和桌面 WebKit 回归检查图像读取、排序、设置、导入和单击发送。已检查动态库导入、临时签名、两份 DEB 的载荷与过滤配置，以及 IPA 内的动态库。

这些检查不能确认用户设备上的实际注入成功。本版不修改系统注入器，也不会绕过应用注入开关。

## 构建

Windows 构建沿用既有 Zig、LLD 和 Python 依赖环境。TRIAL_IPA 指向用户提供的原 TieTieTrial IPA，TIETIE_TOOLS 指向既有构建工具目录，LLD 指向链接器。

~~~powershell
python build.py
python verify-arm64.py
$env:TIETIE_VERIFY_LIB='TieTieQQ-roothide.dylib'
python verify-arm64.py
Remove-Item Env:TIETIE_VERIFY_LIB
python verify-arm64.py
node panel-test.cjs
node panel-test.cjs webkit
~~~

浏览器测试前最后运行普通动态库检查，以保持图像回传记录与普通动态库一致。Playwright 浏览器目录应指向本机已安装的对应版本。

## 官方开发依据

以下为本次核对的上游文档和源码位置，归纳记录见源码包中的 checks/packaging074.json。本版没有修改或随包分发这些上游组件。

    https://github.com/roothide/Developer/blob/main/README.md
    https://github.com/roothide/Developer/blob/main/roothide.md
    https://github.com/roothide/theos/blob/master/vendor/mod/roothide/package/deb.mk
    https://github.com/roothide/theos/blob/master/vendor/mod/roothide/instance/library.mk
    https://github.com/roothide/ellekit/blob/main/injector/injector.c
    https://github.com/roothide/RootHideManagerApp
