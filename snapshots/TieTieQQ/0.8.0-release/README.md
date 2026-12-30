# 贴贴 QQ 0.8.0

用于 QQ 9.1.25.607（`com.tencent.mqq`），iOS / iPadOS 16 及以上 ARM64。本目录是 [v0.8.0](https://github.com/D1ongX/TieTieQQSticker/releases/tag/v0.8.0) 对应的发布源码，基于 [0.7.2 发布版](../0.7.2-release) 更新。

**经用户真机测试，贴贴 QQ 0.8.0 在 iPhone 14 Pro（iOS 16.4.1）和 iPad Pro 2022（11 英寸，iPadOS 16.1.1）上均可正常使用。**

两台设备均使用 Dopamine（RootHide）和 Sileo，已安装 Filza。QQ 9.1.25 通过巨魔（TrollStore）安装，已带图层插件 v1.1.5。Rootless 暂无真机反馈。详见[测试记录](../../../docs/DEVICE-TESTS.md#080-真机反馈与模拟检查)。

## 下载与使用

RootHide 选 `TieTieQQ_0.8.0_iphoneos-arm64e.deb`，Rootless 选 `TieTieQQ_0.8.0_iphoneos-arm64.deb`。包标识均为 `local.tietie.qq607`，按环境选一种即可。独立 `TieTieQQ.dylib` 与 Rootless 包内文件相同，RootHide 版有独立的加载路径。

在聊天页点贴贴图标打开面板，点图直接发送，长按可预览。文件夹按钮右侧是设置。iPad 按当前聊天分栏定位，笑脸旁空间不足时在输入栏上方显示入口。仍内置「00 传图测试」，包含 PNG、GIF、JPEG、WebP 各一张。

## 排序和封面

在「表情包排序」和「贴纸与封面」右上角点「平铺」或「列表」。两个页面分别保存显示方式。

- **平铺**　长按封面或贴纸拖动，靠近边缘可自动滚动，松手保存。轻点封面进入包内，轻点包内贴纸设为底栏封面。
- **列表**　长按右侧三条杠拖动排序，包内可点「设封面」。要恢复自动封面，点「跟随首图」。

在「贴纸与封面」点包名即可切换表情包。这里和「每行贴纸数」都使用贴贴内置的选择面板。

## 外观和设备信息

在「设置 → 面板 → 主题设置」选择跟随系统、亮色或暗色。点常用色或拖动调色板和色相条调整主题色。开启「全局毛玻璃」后，调高透明度可透出更多聊天背景，调高模糊程度可让背景更柔和。点「恢复默认」可重置主题。

「关于贴贴」和错误日志底部依次显示系统版本、机型和 QQ 版本号。插件从当前设备与 QQ 读取这些信息。没有对应机型名称时显示硬件标识。点项目地址会优先用 Safari 打开 GitHub，无法打开时尝试系统默认浏览器。

## 贴纸保存目录

从使用旧目录的版本升级后首次打开面板，会将 `Documents/CustomFace/贴贴/` 中的表情包迁至 `Documents/贴贴/`。如目标中已有同名包，旧包会加上「旧版 1」等标记，两个包都保留。

打开「设置 → 面板 → 贴纸保存目录」，填写相对于 QQ 的 Documents 的路径。例如填 `图库/贴贴`，实际使用 `Documents/图库/贴贴/`。选择独立的贴纸专用目录，每个子文件夹对应一个表情包。新旧图库不能互相包含。

- 只选「应用目录」会切换图库，原有表情包留在原处，切回可见。
- 勾选「同时迁移当前目录下的表情包」并确认，会移动当前图库下的子文件夹。目标已有同名包时停止迁移。
- 选「恢复默认」后应用目录即可切回 `Documents/贴贴/`。需要带回当前表情包时，同时勾选迁移。

## 导入、查看与删除

「选文件夹」和手填导入路径用于指定来源。来源可用 QQ 能读取的文件夹，须与保存目录分开。导入所选文件夹和下一级子文件夹中的图片，按文件头识别 PNG、JPEG、GIF 和 WebP。无后缀或后缀错误时只调整副本的文件名。重名且内容相同会跳过，内容不同会自动编号。

单张上限 20 MiB。大批量导入会分批处理并报告进度。面板先列出表情包，再按每页 128 条读取贴纸信息，图片随滚动按需加载。导入后可查看失败明细，「设置 → 面板 → 错误记录和日志」保留最近 15 次导入记录和最多 80 条读取错误。「最近使用上限」默认 40 张，可设为 0 至 999 张，0 关闭记录。

在「设置 → 表情包排序」切换到列表，左滑目标行，点删除并确认。**确认后会永久删除当前图库下的整个表情包目录和其中所有文件。** 导入时存放在图库外的原文件保持不变。

## 构建与模拟检查

Windows 环境和依赖版本参考[构建与复现](../../../docs/BUILDING.md)及 [0.7.1 的说明](../0.7.1/README.md)。在本目录打开 PowerShell，准备好支持 Darwin 的 `rust-lld.exe` 放在当前目录，或设置 `LLD` 指向该文件。使用仓库内的试用 IPA 生成样图。

    $env:PYTHONUTF8 = '1'
    $env:TRIAL_IPA = (Resolve-Path '../../../build-inputs/TieTieTrial-0.5.3-unsigned.ipa').Path
    python -m pip install Pillow==11.3.0
    python -m pip install --target iosbuild ziglang==0.13.0 macholib==1.16.4
    python build.py

成品默认输出到 `dist/`。可选检查在构建完成后运行，先检查 RootHide，再检查独立动态库。最后一次检查生成的 `wire.json` 要与面板测试使用的 `TieTieQQ.dylib` 对应。

    python -m pip install lief==0.17.6 unicorn==2.1.4
    $env:TIETIE_VERIFY_LIB = 'TieTieQQ-roothide.dylib'
    python verify-arm64.py
    Remove-Item Env:TIETIE_VERIFY_LIB
    python verify-arm64.py
    npm install --no-save playwright@1.66.1
    npx playwright install chromium webkit
    node panel-test.cjs
    node panel-test.cjs webkit
    node feature-test.cjs chromium
    node feature-test.cjs webkit
    node ui080-test.cjs chromium
    node ui080-test.cjs webkit

另可用模拟文件检查目录迁移、格式识别、错误日志、整包删除和 2,601 张图片的批量导入。

    $env:TT_STORAGE = '1'
    $env:TT_STRESS = '1'
    python verify-arm64.py
    Remove-Item Env:TT_STORAGE, Env:TT_STRESS

`verify_real.py` 沿用 0.7.2 的本地样本检查，包含固定统计断言，常规测试无需运行。ARM64 检查使用模拟的 Apple 和 QQ 接口，WebKit 和 Chromium 在桌面环境运行。[检查摘要](checks/summary.json)分别记录了模拟结果、真机反馈和发布附件的核验数据。
