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

每版另附 SHA256SUMS.txt。0.6.0、0.6.1、0.7.0、0.7.1 各保留两种安装布局的 DEB 和对应独立 dylib。请按对应原始 README 选择安装布局，DEB 的 Architecture 字段不能单独作为动态库 CPU 指令集的判断依据。

早期 Probe 标记为 pre-release。0.2.0 的原始后续说明要求不再安装旧包；0.2.1 用于独立自检应用，额外 Test.dylib 是不同哈希的测试变体。0.1 仅找到 dylib。

0.7.2、0.7.3、0.7.4 仅保留源码和研究记录，不发布其成品。完整附件哈希及尺寸见 releases.json。

[测试环境及反馈来源](DEVICE-TESTS.md) · [0.7.0 / 0.7.1 更新详情](CHANGELOG.md)
