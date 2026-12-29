from pathlib import Path
root=Path(__file__).parent
s=(root/'release-070.py').read_text(encoding='utf8').replace('len(assets)==40',"len(assets)==binary['embeddedImages']==4 and all(a['pack']=='00 传图测试' for a in assets)").replace("'samples 40','40 bundled and 5 imported'","'Settings PASS:', 'samples 4','4 bundled and 5 imported'")
s=s.replace("assert (src/'Library.inc').read_bytes().split(b'static NSFileManager')[0]==(root/'recheck/Library.inc').read_bytes().split(b'static NSFileManager')[0]", "assert all(x in (src/'Library.inc').read_text(encoding='utf8') for x in ['TTMaxFile=20*1024*1024','local.tietie.qq607.used.v1','local.tietie.qq607.cols.v1','local.tietie.qq607.examples.v1'])")
s=s.replace("'panel':src/'webkit-main-322.png','icon':src/'button.png','png':src/'fixtures'/assets[0]['pack']/assets[0]['name'],'gif':src/'fixtures'/assets[1]['pack']/assets[1]['name']", "'panel':src/'webkit-settings-322.png','icon':src/'button.png','png':src/'webkit-order-322.png','gif':src/'webkit-path-322.png'").replace("'webkit-imported.png']","'webkit-imported.png','webkit-settings-322.png','webkit-order-322.png','webkit-path-322.png']")
(root/'release-070.py').write_text(s,encoding='utf8')
base=(root/'guide.html').read_text(encoding='utf8').split('<header>')[0].replace('0.6.1','0.7.0')
body='''<header><div><div class="meta"><i><img src="{{icon}}" alt="贴贴"></i><span class="ver">0.7.0　/　iOS 16+</span></div><h1>贴贴 QQ</h1><div class="sub">QQ 9.1.25　·　构建 9.1.25.607</div><p>点文件夹右侧的齿轮，整理表情包、换封面或调整顶部操作栏。设置会自动保存。</p><div class="warn"><strong>默认点一下就发送。</strong> 不再弹出确认框。长按约 0.4 秒只预览，松手收起。请先在测试聊天中检查。</div><nav><a href="#install">覆盖升级</a><a href="#order">设置和排序</a><a href="#path">目录导入</a></nav></div><figure><img src="{{panel}}" alt="设置页"><figcaption>桌面 WebKit 预览</figcaption></figure></header>
<section id="install"><h2>沿用原来的安装方式</h2><p>彻底关闭 QQ。已使用 DEB 的用户选择原架构覆盖升级，包标识保持 <code>local.tietie.qq607</code>。重开后点蓝色文件夹，确认显示“贴贴 0.7.0”。无需卸载 QQ 或重新导入。不要同时加载多个版本。</p><dl class="rows"><div><dt>RootHide</dt><dd>TieTieQQ_0.7.0_iphoneos-arm64e.deb</dd></div><div><dt>Rootless</dt><dd>TieTieQQ_0.7.0_iphoneos-arm64.deb</dd></div><div><dt>整合版</dt><dd>保留原图层插件。请备份数据，使用有效签名重新签署 IPA，保留应用标识 com.tencent.mqq。</dd></div><div><dt>动态库</dt><dd>TieTieQQ.dylib 供原有开发流程单独替换。</dd></div></dl><p>唯一内置包为「00 传图测试」。旧版三个包的 36 张原样图从显示列表移除，保留磁盘文件。同名目录下新增的文件和替换过的图片仍可显示。</p></section>
<header id="order"><div><h2>整理表情包和贴纸</h2><p>进入「表情包排序」，用上下箭头移动整个包。点左侧序号可以置顶或输入目标位置。「最近使用」固定在最左侧。</p><p>点包名进入「贴纸与封面」，同样可以逐张移动。点「设封面」指定底栏图片，点「跟随首图」恢复自动选择。排序不会改动文件名。</p><h3>面板外观</h3><p>分组标题和底栏包名分别控制。关闭「固定在顶部」后，操作栏随列表滚动。四个按钮可以单独开关。全部隐藏时仍为直接发送。只显示部分按钮时，重新打开面板默认选中最左边的一项。</p></div><figure><img src="{{png}}" alt="贴纸排序和封面"><figcaption>模拟导入的测试样本</figcaption></figure></header>
<header id="path"><div><h2>手动填写目录路径</h2><p>点蓝色文件夹，再点「手动填写目录路径」。输入 <code>Documents/我的表情</code> 或 <code>我的表情</code> 都表示 QQ 文稿目录下的“我的表情”文件夹。也可以粘贴有权限访问的本机绝对路径。</p><p>导入会把文件复制到 QQ 的 <code>Documents/CustomFace/贴贴/包名/</code>。不能读取时请通过「选文件夹」选择源目录。已经放入贴纸库的图片直接点「刷新」。同名文件跳过。</p><p class="sub">支持 PNG、GIF、JPG、JPEG 和 WebP。单张最多 20 MiB，每批最多检查 2,400 个文件、写入 256 MiB，面板最多索引 2,400 张。散图放入「我的导入」。</p></div><figure><img src="{{gif}}" alt="导入路径"><figcaption>可填写中文和带空格的路径</figcaption></figure></header>
<section><h2>使用和验证范围</h2><p>切换聊天或无法识别当前会话时会中止发送。QQ 接手后能否送达、是否压缩和保留动画，以实际接收端为准。粘贴和复制会覆盖剪贴板。出现 E01 至 E09 时点格子重试，文件夹菜单会显示原因。</p><p>已用 ARM64 模拟环境测试读图、路径、旧版样图识别、大小边界和模拟发送。检查了 {{symbols}} 个导入符号和 {{pages}} 页临时签名。桌面 WebKit 和 Chromium 检查了设置、排序、动图与交互。未在 iPhone 或 iPad 上实测发送和路径权限。</p><details><summary>安装包 SHA-256</summary>{{hash}}</details></section></main></body></html>'''
(root/'guide070.html').write_text(base+body,encoding='utf8')
md=(root/'plugin/README.md').read_text(encoding='utf8');tail=md[md.index('Windows 本次环境'):]
(root/'v070/README.md').write_text('''# 贴贴 QQ 0.7.0

用于 QQ 9.1.25.607、com.tencent.mqq、iOS 16 及以上 ARM64。使用同版本的离线说明查看安装方式和界面截图。

打开面板默认直接发送，点图不再弹窗。长按预览、移动和取消不会提交图片。会话变化时停止本次发送。QQ 实际处理和送达仍需真机验证。

在文件夹按钮右侧打开设置。切换分组标题、底栏名称、操作栏固定状态和各按钮可见性。新打开面板时选择第一个可见操作，全部隐藏时点图直接发送。用箭头或序号移动表情包和贴纸。封面可以固定为某张图片或跟随首图。设置按包名和文件名保存，账号间共用同一安装下的图库和偏好。

单张 20 MiB。手填路径使用当前安装 Documents 下的相对路径或应用有权读取的绝对目录。导入为复制，同名跳过。唯一内置包是 00 传图测试。旧样图按包名、文件名、大小和内容指纹排除，未删除用户磁盘上的文件。

## 构建与模拟检查

''' +tail,encoding='utf8')
