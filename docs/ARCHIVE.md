# 存档范围与核验记录

首次归档从两个贴贴项目整理 1370 个来源文件，共 63.99 MiB，包括 16 组源码快照、研发工作副本、研究文档、静态元数据、测试脚本、截图及自有试用应用构建输入。

provenance/files.json 记录逐文件来源路径、原始与归档 SHA-256 及本地用户目录匿名化。未纳入编译器、第三方依赖安装、浏览器下载、构建缓存、目标文件、QQ 原始 IPA 和完整解包目录。贴贴的 deb / dylib 放在 Releases。

首次归档核对了 18 个成品的 SHA-256 和 10 个 DEB 的版本及内含 dylib，对文本进行凭据模式扫描，并检查了 126 个 Python 文件的语法。结果及历史语法问题见 provenance/archive-audit.json。模式扫描只代表已列规则未命中。

首次归档未重新构建或执行原 ARM64/浏览器测试。原报告中的通过结果属于既有检查；native-diagnostics.json 等模拟产物不是真机日志。后续新增了用户提供的真机环境及结果，见 [DEVICE-TESTS.md](DEVICE-TESTS.md)：0.6.0 读取失败，0.6.1、0.7.0 和 0.7.1 用户真机实测可用。归档过程未代替用户重新执行设备测试。Git 历史为此次恢复的归档顺序。

原项目未修改、未删除。

## 0.7.2 发布归档

新增 [0.7.2 发布快照](../snapshots/TieTieQQ/0.7.2-release)，保留原有实验快照及工作副本。新快照的 19 个源码、构建和测试文件来自 `work/v072/`，按原始字节保存。另附使用说明和[检查摘要](../snapshots/TieTieQQ/0.7.2-release/checks/summary.json)。

截至 0.7.2 发布时，[文件来源清单](../provenance/files.json)包含 1389 个文件，共 64.23 MiB，涵盖 17 组源码快照。Releases 共 8 组，含 21 个 deb / dylib 和 8 份校验文件。[归档核验记录](../provenance/archive-audit.json)中的成品字节数只统计 deb / dylib。

本版核对了两个 DEB 的包标识、版本、安装目录、QQ 过滤条件及动态库，验证了独立版和包内动态库的签名页、嵌入面板和样图。模拟检查结果与[真机反馈](DEVICE-TESTS.md)分开记录。

## 0.8.0 发布归档

[0.8.0 发布快照](../snapshots/TieTieQQ/0.8.0-release)基于 0.7.2 发布版。21 个源码、构建和测试文件来自 `work/v080/`，按原始字节保存。另附使用说明和[检查摘要](../snapshots/TieTieQQ/0.8.0-release/checks/summary.json)。历史快照保持原样。

[文件来源清单](../provenance/files.json)共 1410 个文件，合计 64.52 MiB，涵盖 18 组源码快照。Releases 共 9 组，含 24 个 deb / dylib 和 9 份校验文件。已核对本版附件的 SHA-256、DEB 版本与布局、QQ 过滤条件、动态库签名页、嵌入面板和 4 张传图测试样图。

[真机记录](DEVICE-TESTS.md#080-真机反馈与模拟检查)来自维护者在 iPhone 和 iPad 上的使用反馈。构建时的模拟结果另列。此次归档未包含个人贴纸、QQ 安装包或原始崩溃日志。
