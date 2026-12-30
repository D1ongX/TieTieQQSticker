# 构建与复现

仓库保留多个历史工程。先选 snapshots 中相应版本并阅读原 README；projects 另有工作副本、研究脚本和历史检查结果。

0.8.0 发布版请进入 [snapshots/TieTieQQ/0.8.0-release](../snapshots/TieTieQQ/0.8.0-release)。本版新增 `Appearance.inc` 和 `ui080-test.cjs`，后者检查平铺排序、内置选择面板、主题与设备信息。两种动态库的检查顺序及面板测试命令见[本版说明](../snapshots/TieTieQQ/0.8.0-release/README.md#构建与模拟检查)。

0.7.2 发布版请进入 [snapshots/TieTieQQ/0.7.2-release](../snapshots/TieTieQQ/0.7.2-release)，按目录内的 README 构建并运行检查。相邻的 `0.7.2/` 是早期实验快照。构建时 `assets.py` 从试用 IPA 和当前面板重新生成 `Assets.inc` 和样图。

0.7.1 原说明记录的 Windows 环境为 Python 3.10、Pillow 11.3.0、ziglang 0.13.0、macholib 1.16.4、LLD 19.1.7；可选验证使用 lief 0.17.6、unicorn 2.1.4、Node.js、Playwright 1.66.1 及对应 Chromium/WebKit。以上为原项目记录，本次未重新安装验证。

TIETIE_TOOLS 指向 ziglang 与 macholib 的共同上级目录，LLD 指向支持 Darwin 的 rust-lld.exe，TRIAL_IPA 指向 build-inputs/TieTieTrial-0.5.3-unsigned.ipa。进入所选版本目录执行 python build.py；测试命令以对应 README 为准。Swift 工程见 TieTieKit 快照。

assets.py 会校验试用 IPA 的完整哈希，并提取图片及旧样例指纹，因此保留自有独立测试应用作为构建输入。已核对包标识为 local.tietie.transfertrial、版本 0.5.3，SHA-256 为 0d507a99b55fdaa45ba7757959129ccdebdaf25b4afbed5053fcc087ccf4a5c3。生成的 Assets.inc 和 fixtures 也随工作源码保留。

原始 QQ IPA、QQ 主程序、其他插件原始动态库与预装编译工具没有纳入仓库。分析脚本需要自行提供有权访问的本地样本，并核对研究笔记的样本哈希。

归档副本中的本地绝对用户目录匿名化为 ARCHIVE_USER，原文件未修改；provenance 同时记录原始和归档哈希。部分历史脚本仍含工作目录或样本地址范围假设，换环境和样本前需调整。已有模拟结果与[用户提供的真机反馈](DEVICE-TESTS.md)分别记录；模拟报告本身不作为真机验证依据。
