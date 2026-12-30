# 历史版本索引

| 系列 / 版本 | Release | deb/dylib 数量 | 用户真机反馈 |
| --- | --- | ---: | --- |
| TieTieProbe 0.1 | [probe-v0.1](https://github.com/D1ongX/TieTieQQSticker/releases/tag/probe-v0.1) | 1 | 未新增真机反馈 |
| TieTieProbe 0.2.0 | [probe-v0.2.0](https://github.com/D1ongX/TieTieQQSticker/releases/tag/probe-v0.2.0) | 2 | 未新增真机反馈 |
| TieTieLabProbe 0.2.1 | [lab-probe-v0.2.1](https://github.com/D1ongX/TieTieQQSticker/releases/tag/lab-probe-v0.2.1) | 3 | 未新增真机反馈 |
| TieTieQQ 0.6.0 | [v0.6.0](https://github.com/D1ongX/TieTieQQSticker/releases/tag/v0.6.0) | 3 | 读取失败，仅作历史归档 |
| TieTieQQ 0.6.1 | [v0.6.1](https://github.com/D1ongX/TieTieQQSticker/releases/tag/v0.6.1) | 3 | 实测可用 |
| TieTieQQ 0.7.0 | [v0.7.0](https://github.com/D1ongX/TieTieQQSticker/releases/tag/v0.7.0) | 3 | 实测可用 |
| TieTieQQ 0.7.1 | [v0.7.1](https://github.com/D1ongX/TieTieQQSticker/releases/tag/v0.7.1) | 3 | 实测可用 |
| TieTieQQ 0.7.2 | [v0.7.2](https://github.com/D1ongX/TieTieQQSticker/releases/tag/v0.7.2) | 3 | 模拟检查通过，待真机验证 |
| TieTieQQ 0.8.0 | [v0.8.0](https://github.com/D1ongX/TieTieQQSticker/releases/tag/v0.8.0) | 3 | iPhone 和 iPad 均实测可用（RootHide） |

每版另附 `SHA256SUMS.txt`。TieTieQQ 从 0.6.0 起提供两种安装布局的 DEB 和独立 dylib。DEB 的 Architecture 字段用于区分安装布局，两种安装布局在 0.7.2 和 0.8.0 中均使用 arm64 动态库。

## 0.8.0 下载

| 用途 | 附件 |
| --- | --- |
| RootHide | [TieTieQQ_0.8.0_iphoneos-arm64e.deb](https://github.com/D1ongX/TieTieQQSticker/releases/download/v0.8.0/TieTieQQ_0.8.0_iphoneos-arm64e.deb) |
| Rootless | [TieTieQQ_0.8.0_iphoneos-arm64.deb](https://github.com/D1ongX/TieTieQQSticker/releases/download/v0.8.0/TieTieQQ_0.8.0_iphoneos-arm64.deb) |
| 独立动态库 | [TieTieQQ.dylib](https://github.com/D1ongX/TieTieQQSticker/releases/download/v0.8.0/TieTieQQ.dylib) |
| 下载校验 | [SHA256SUMS.txt](https://github.com/D1ongX/TieTieQQSticker/releases/download/v0.8.0/SHA256SUMS.txt) |

Dopamine（RootHide）用户选第一行。两种 DEB 选装一种即可。独立动态库与 Rootless 包内文件相同。Rootless 暂无真机反馈。

[0.8.0 发布源码与使用说明](../snapshots/TieTieQQ/0.8.0-release) · [本次更新](release-notes/v0.8.0.md) · [真机测试环境](DEVICE-TESTS.md#080-真机反馈与模拟检查)

## 0.7.2 下载

| 用途 | 附件 |
| --- | --- |
| RootHide | [TieTieQQ_0.7.2_iphoneos-arm64e.deb](https://github.com/D1ongX/TieTieQQSticker/releases/download/v0.7.2/TieTieQQ_0.7.2_iphoneos-arm64e.deb) |
| Rootless | [TieTieQQ_0.7.2_iphoneos-arm64.deb](https://github.com/D1ongX/TieTieQQSticker/releases/download/v0.7.2/TieTieQQ_0.7.2_iphoneos-arm64.deb) |
| 独立动态库 | [TieTieQQ.dylib](https://github.com/D1ongX/TieTieQQSticker/releases/download/v0.7.2/TieTieQQ.dylib) |
| 下载校验 | [SHA256SUMS.txt](https://github.com/D1ongX/TieTieQQSticker/releases/download/v0.7.2/SHA256SUMS.txt) |

[0.7.2 发布源码](../snapshots/TieTieQQ/0.7.2-release)基于 0.7.1。历史实验版 [0.7.2](../snapshots/TieTieQQ/0.7.2)、0.7.3、0.7.4 仅保留源码和研究记录。

早期 Probe 标记为 pre-release。0.2.0 的原始后续说明要求不再安装旧包。0.2.1 用于独立自检应用，额外的 Test.dylib 是不同哈希的测试变体。0.1 仅找到 dylib。

[测试环境及反馈来源](DEVICE-TESTS.md) · [版本更新详情](CHANGELOG.md) · [全部附件的哈希与尺寸](releases.json)
