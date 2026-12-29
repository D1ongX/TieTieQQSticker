from pathlib import Path
import zipfile
pkg=Path('work/TieTieKit05');f=pkg/'README.md';s=f.read_text('utf8').replace('贴贴 0.4','贴贴 0.5').replace('宿主负责保留组件、响应 toggle、切换底部面板、提供自身支持的图片发送接口，以及准确回报成功或失败。','宿主保留 StickerPopover 实例，传入当前会话的可见消息区域，并提供图片发送接口，准确回报成功或失败。')
s=s.replace('## 验证范围','''## 悬浮展示

StickerPopover 将贴纸面板叠放在聊天列的消息区域右下角。点击折角图标开关浮窗，拖动顶栏可调整位置，点击浮窗外的消息区域收起。底部是贴纸包导航。组件不设置消息列表的滚动位置、约束或底部留白。仅当点进搜索框时，系统键盘可能引起宿主自己的布局调整。

在宿主视图控制器中保留浮窗实例。canvas 必须是不滚动的容器，避免使用表格、滚动视图或自动排布子视图的容器。传入的 messageRect 应排除导航栏、输入栏及键盘。每次布局更新都要调用 layout，切换账号或退出会话前调用 detach。浮窗中的刷新按钮用于手动重扫目录。

    let entry = StickerEntry(toolbar: toolbar, face: smile, plus: more)
    guard let panel = StickerPanel(account: account) else { return }
    let popover = StickerPopover(canvas: chatColumn, panel: panel, entry: entry)
    popover.layout(in: messageRect)
    self.stickerPopover = popover

## 验证范围''')
s+='''
网页版已在 393×852、320×620、1194×834 和 1440×930 窗口下用模拟长聊天验证。开关、拖动、点外部收起均未改变输入栏、消息视口和聊天滚动位置。该测试未覆盖原生 UIKit 的运行效果。
''';f.write_text(s,encoding='utf8')
out=Path('outputs/TieTieKit-v0.5.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for f in pkg.rglob('*'):
  if f.is_file():z.write(f,'TieTieKit/'+f.relative_to(pkg).as_posix())
with zipfile.ZipFile(out) as z:print(z.testzip(),z.namelist())
