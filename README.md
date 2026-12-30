# iOS QQ 表情包贴纸插件研究存档

保存早期界面、Swift 组件、独立试用应用，以及 QQ 聊天页面插件的源码和研究资料。静态分析针对用户提供的 QQ 9.1.25.607 样本（含图层插件）。样本哈希与证据边界见研究笔记。

- [聊天页面、表情栏和入口定位研究](docs/QQ-9.1.25-chat-entry-research.md)
- [真机测试环境与用户反馈](docs/DEVICE-TESTS.md)
- [版本更新记录](docs/CHANGELOG.md)
- [版本索引与下载说明](docs/RELEASES.md)
- [构建环境与复现说明](docs/BUILDING.md)
- [存档范围与核验记录](docs/ARCHIVE.md)
- [按版本下载 deb / dylib](https://github.com/D1ongX/TieTieQQSticker/releases)

## 贴贴 QQ 0.7.2

[下载 0.7.2](https://github.com/D1ongX/TieTieQQSticker/releases/tag/v0.7.2) · [本次更新](docs/release-notes/v0.7.2.md) · [对应源码与使用说明](snapshots/TieTieQQ/0.7.2-release)

贴纸默认保存到 `Documents/贴贴/`，可在设置中改为 QQ 的 Documents 下的其他目录。导入会按文件头识别图片并修正副本后缀。支持分批导入、按需加载、查看失败明细、左滑删除整包和自定义最近使用上限。

RootHide 选 `iphoneos-arm64e.deb`，Rootless 选 `iphoneos-arm64.deb`，另附独立 `TieTieQQ.dylib` 和校验文件。**0.7.2 已通过 ARM64 模拟执行及 WebKit、Chromium 面板检查，尚未真机验证。**

## 真机环境与版本状态

iPhone 14 Pro（iOS 16.4.1）、iPad Pro 2022 11 英寸（iPadOS 16.1.1）；Dopamine（RootHide）、Sileo、Filza。QQ 9.1.25 使用巨魔（TrollStore）安装，已带图层插件。

用户反馈 **0.6.0 的表情包及自行导入图片均读取失败，0.6.1、0.7.0 和 0.7.1 真机实测可用。** 完整环境与反馈见[真机测试记录](docs/DEVICE-TESTS.md)。

| 目录 | 内容 |
| --- | --- |
| snapshots/ | 17 组源码快照，含历次研究版本及 0.7.2 发布源码 |
| projects/ | 两个原项目的源码、静态分析、测试、报告与界面截图 |
| docs/ | 研究笔记、版本说明和构建索引 |
| build-inputs/ | 自有贴贴独立试用版 0.5.3，供已有 assets.py 校验并提取样例 |
| provenance/ | 文件来源、原始及归档 SHA-256、路径匿名化和核验记录 |

Releases 共 8 组版本、21 个 deb / dylib。0.7.2 发布版基于 0.7.1 更新，源码在 [0.7.2-release](snapshots/TieTieQQ/0.7.2-release)。原有 [0.7.2](snapshots/TieTieQQ/0.7.2)、0.7.3 和 0.7.4 研究快照保留在原目录，仅供对照。

Host.inc、PadHost.inc、PadWindow.inc、Runtime.inc、Hooks.inc、Library.inc 等均为源码，构建前请保留。

早期 Git 提交按恢复归档的顺序整理。用户提供的真机结果与模拟检查分开记录。原有说明和许可文件随快照保留，仓库未新增统一许可证。
