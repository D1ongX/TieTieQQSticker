# iOS QQ 表情包贴纸插件研究存档

保存早期界面、Swift 组件、独立试用应用，以及 QQ 聊天页面插件的源码和研究资料。静态分析针对用户提供的 QQ 9.1.25.607 样本（含图层插件）。样本哈希与证据边界见研究笔记。

- [聊天页面、表情栏和入口定位研究](docs/QQ-9.1.25-chat-entry-research.md)
- [真机测试环境与用户反馈](docs/DEVICE-TESTS.md)
- [版本更新记录](docs/CHANGELOG.md)
- [版本索引与下载说明](docs/RELEASES.md)
- [构建环境与复现说明](docs/BUILDING.md)
- [存档范围与核验记录](docs/ARCHIVE.md)
- [按版本下载 deb / dylib](https://github.com/D1ongX/TieTieQQSticker/releases)

## 贴贴 QQ 0.8.0

[下载 0.8.0](https://github.com/D1ongX/TieTieQQSticker/releases/tag/v0.8.0) · [本次更新](docs/release-notes/v0.8.0.md) · [对应源码与使用说明](snapshots/TieTieQQ/0.8.0-release)

整理表情包和包内贴纸时，可在右上角切换平铺与列表。平铺时长按图片拖动排序，轻点包内贴纸即可设为底栏封面。表情包和每行贴纸数改用内置选择面板，修复了 iPhone 切换时可能闪退、iPad 点选无响应的问题。

在「设置 → 面板 → 主题设置」调整外观、主题色和毛玻璃效果。「关于贴贴」显示当前系统版本、机型和 QQ 版本号。贴纸仍默认保存在 `Documents/贴贴/`，支持自定义目录、分批导入和按需加载。

RootHide 选 `iphoneos-arm64e.deb`，Rootless 选 `iphoneos-arm64.deb`，另附独立 `TieTieQQ.dylib` 和校验文件。详见[下载说明](docs/RELEASES.md#080-下载)。

## 真机环境与版本状态

**经用户真机测试，贴贴 QQ 0.8.0 在 iPhone 14 Pro（iOS 16.4.1）和 iPad Pro 2022（11 英寸，iPadOS 16.1.1）上均可正常使用。**

两台设备均使用 Dopamine（RootHide）和 Sileo，已安装 Filza。QQ 9.1.25 通过巨魔（TrollStore）安装，已带图层插件 v1.1.5。Rootless 已通过模拟检查，暂无真机反馈。

历史版本中，0.6.0 存在图片读取失败问题，0.6.1、0.7.0 和 0.7.1 真机实测可用。历次结果见[真机测试记录](docs/DEVICE-TESTS.md)。

| 目录 | 内容 |
| --- | --- |
| snapshots/ | 18 组源码快照，含历次研究版本及 0.7.2、0.8.0 发布源码 |
| projects/ | 两个原项目的源码、静态分析、测试、报告与界面截图 |
| docs/ | 研究笔记、版本说明和构建索引 |
| build-inputs/ | 自有贴贴独立试用版 0.5.3，供已有 assets.py 校验并提取样例 |
| provenance/ | 文件来源、原始及归档 SHA-256、路径匿名化和核验记录 |

Releases 共 9 组版本、24 个 deb / dylib。[0.8.0 发布版](snapshots/TieTieQQ/0.8.0-release)基于 [0.7.2 发布版](snapshots/TieTieQQ/0.7.2-release) 更新。原有 [0.7.2](snapshots/TieTieQQ/0.7.2)、0.7.3 和 0.7.4 研究快照保留在原目录，仅供对照。

Host.inc、PadHost.inc、PadWindow.inc、Runtime.inc、Hooks.inc、Library.inc 等均为源码，构建前请保留。

早期 Git 提交按恢复归档的顺序整理。用户提供的真机结果与模拟检查分开记录。原有说明和许可文件随快照保留，仓库未新增统一许可证。
