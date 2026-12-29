from pathlib import Path
f=Path('native/PublicAPI.h');s=f.read_text('utf8').replace('@interface NSData : NSObject','''@interface NSUserDefaults : NSObject
+ (NSUserDefaults *)standardUserDefaults;
- (NSString *)stringForKey:(NSString *)key;
- (void)setObject:(id)obj forKey:(NSString *)key;
@end
@interface NSData : NSObject''');f.write_text(s,encoding='utf8')
f=Path('native/main.m');s=f.read_text('utf8').replace('if (![message.frameInfo isMainFrame] || ![message.body isEqual:@"scan"]) return;', '''if (![message.frameInfo isMainFrame]) return;
    NSUserDefaults *prefs = [NSUserDefaults standardUserDefaults];
    if (![message.body isEqual:@"scan"]) {
        [prefs setObject:message.body forKey:@"recent.files"];
        return;
    }''').replace('dataWithJSONObject:rows options:0','dataWithJSONObject:@{@"rows":rows,@"recent":[prefs stringForKey:@"recent.files"] ?: @"[]"} options:0');f.write_text(s,encoding='utf8')
PY=Path('../outputs/TieTie-v0.5.html').read_text('utf8')
s=PY[:PY.index('<main>')]+'''<style>
html,body,main,main:has(.pad),#screen,#screen.pad,main #screen:not(.pad){margin:0!important;padding:0!important;display:flex;width:100%!important;height:100%!important;min-width:0!important;min-height:0!important;max-width:none!important;max-height:none!important;aspect-ratio:auto!important;border-radius:0!important;border:0!important;overflow:hidden;box-shadow:none!important}body{background:var(--card);-webkit-touch-callout:none;user-select:none;-webkit-user-select:none}body.dark{background:var(--card)}#screen:not(.pad){flex-direction:column}#query{font-size:16px!important;user-select:text;-webkit-user-select:text}#chat{height:100%}#screen #chat #room #panel{width:min(410px,82%);height:min(540px,77%)}#draft{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}#note{font-size:12px}#sticker{color:var(--blue)!important}#msgs .msg{line-height:1.5}#threads h3{color:var(--text)}@media(max-height:420px){header{display:none}#draft{display:none}#room #panel,#screen #chat #room #panel{height:calc(100% - 18px)}#grip{height:18px}}
</style><main>'''+PY[PY.index('<section id="screen">'):]
s=s.replace('今天去骑车吗？','点下方笑脸右边的蓝色贴纸按钮。').replace('好呀，下午见！','打开后试试拖动和长按。').replace('<img id="sampleSticker" alt="示例贴纸">','<div class="msg">想加自己的贴纸？打开「文件」里的「我的 iPhone」或「我的 iPad」，找到「贴贴试用」下的 CustomFace。每个子文件夹是一包。</div>').replace('给你看看我的新贴纸','打开后试试拖动和长按。').replace('好呀，下午见！','打开后试试拖动和长按。').replace('选择 CustomFace 目录','重新读取贴纸包').replace('模拟输入框','仅在本机模拟发送 · 没有连接 QQ').replace('<input type="file" id="dirs" hidden multiple webkitdirectory>','').replace('已发送 ','已试发 ').replace('<strong>模拟聊天</strong>','<strong>贴贴 · 本机测试</strong>')
s=s[:s.index('function art(')]+'''const collator=new Intl.Collator('zh-Hans',{numeric:true});
const bridge=window.webkit.messageHandlers.library;
icon('pick','<path d="M20 10a8 8 0 1 0-1 7M20 4v6h-6"/>');
$('pick').onclick=()=>bridge.postMessage('scan');
const fileKey=x=>x.pack+'/'+x.name;
function readLibrary(base64){
 const payload=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(base64),c=>c.charCodeAt(0))));
 const previous=active;resetPacks();const map=new Map();
 const rows=payload.rows.sort((a,b)=>collator.compare(a.pack,b.pack)||collator.compare(a.name,b.name));
 for(const r of rows){put(r.pack===REC?REC+' · 目录':r.pack,r.name,'tietie://image/'+r.id);const item=all[all.length-1];map.set(fileKey(item),item)}
 try{for(const key of JSON.parse(payload.recent).slice(0,40))if(map.has(key))recent.push(map.get(key))}catch{}
 if(packs.has(previous))active=previous;savedScroll=null;refresh();
 $('draft').textContent=packs.size+' 包 · '+rows.length+' 张　仅在本机模拟发送';
 if(!panel.hidden)toast('已刷新 · '+rows.length+' 张');
}
''' +s[s.index('function send(item)'):]
s=s.replace('remember(item)}',"remember(item);bridge.postMessage(JSON.stringify(recent.map(fileKey)))}")
s=s[:s.index("for(const mode of ['phone','pad']")]+'''function layoutScreen(){ $('screen').classList.toggle('pad',innerWidth>760);positionFloat() }
window.addEventListener('resize',layoutScreen);layoutScreen();
''' +s[s.index('for(const emoji of Array.from'):]
s=s[:s.index("$('sampleSticker').src=")]+'''refresh();show('');bridge.postMessage('scan');
</script></html>'''
Path('native/Trial.html').write_text(s,encoding='utf8')
