# iOS QQ 表情包贴纸插件研究存档

保存早期界面、Swift 组件、独立试用应用，以及 QQ 聊天页面插件的源码和研究资料。静态分析针对用户提供的 QQ 9.1.25.607 样本（含图层插件）。样本哈希与证据边界见研究笔记。

- [聊天页面、表情栏和入口定位研究](docs/QQ-9.1.25-chat-entry-research.md)
- [真机测试环境与用户反馈](docs/DEVICE-TESTS.md)
- [版本更新记录](docs/CHANGELOG.md)
- [版本索引与下载说明](docs/RELEASES.md)
- [构建环境与复现说明](docs/BUILDING.md)
- [存档范围与核验记录](docs/ARCHIVE.md)
- [按版本下载 deb / dylib](https://github.com/D1ongX/TieTieQQSticker/releases)

## 真机环境与版本状态

iPhone 14 Pro（iOS 16.4.1）、iPad Pro 2022 11 英寸（iPadOS 16.1.1）；Dopamine（RootHide）、Sileo、Filza。QQ 9.1.25 使用巨魔（TrollStore）安装，已带图层插件。

用户反馈：**0.6.0 的表情包及自行导入图片均读取失败；0.6.1 起真机实测可用。** 本仓库发布的后续保留版本为 0.7.0、0.7.1。完整环境与反馈见[真机测试记录](docs/DEVICE-TESTS.md)。

| 目录 | 内容 |
| --- | --- |
| snapshots/ | 16 组源码快照：从原源码包展开，另含现有 0.7.4 源码 |
| projects/ | 两个原项目的源码、静态分析、测试、报告与界面截图 |
| docs/ | 研究笔记、版本说明和构建索引 |
| build-inputs/ | 自有贴贴独立试用版 0.5.3，供已有 assets.py 校验并提取样例 |
| provenance/ | 文件来源、原始及归档 SHA-256、路径匿名化和核验记录 |

源码和研究记录保留到现有 0.7.4；Releases 按用户要求仅归档 0.7.1 及以前已存在的 deb/dylib：7 组版本、18 个去重文件。0.4/0.5 组件和试用应用源码也已保留，不为其补造不存在的 deb/dylib。

Host.inc、PadHost.inc、PadWindow.inc、Runtime.inc、Hooks.inc、Library.inc 包含实质源码，不能按扩展名当作缓存清理。

Git 提交是此次整理恢复的归档顺序，不代表原始开发历史。已有自动检查包含模拟 UIKit/QQ 的 ARM64 执行与浏览器检查；用户补充的真机结果另见测试记录。本次归档未重新构建或代替用户执行真机测试。原有说明和许可文件随快照保留，本次未新增统一许可证。
