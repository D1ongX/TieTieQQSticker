from pathlib import Path
s=Path('outputs/TieTie-v0.3.html').read_text(encoding='utf-8-sig')
base=s[:s.index('<main>')]
base=base.replace('贴贴 · 表情面板试用版','贴贴 0.4 · 本地贴纸包').replace('img-src data: blob:','img-src data: blob: tietie:')
import re
base=re.sub(r'[^{}]*?(?:#ball|#handle|.floating|#bar button|#bar span|#saveForm|#dest|#gift|#newPack)[^{}]*?{[^{}]*}',lambda x: x.group(0) if 'search' in x.group(0) or 'style>' in x.group(0) else '',base)
css='''
#screen{background:var(--card);border-width:4px}#screen.pad{display:flex;flex-direction:row}#chat{display:flex;flex:1;flex-direction:column;min-width:0;min-height:0;background:var(--bg)}#threads{display:none;overflow:hidden;text-align:left;background:var(--card);border-right:1px solid var(--edge)}.pad #threads{display:block;width:31.5%}#threads h3{margin:20px 18px;font-size:18px}#threads .find{background:var(--bg);margin:0 12px 12px;color:var(--muted);border-radius:9px;text-align:center;padding:9px;font-size:13px}.contact{display:flex;align-items:center;gap:12px;padding:15px 12px}.contact:first-of-type{background:var(--chip)}.contact p{font-size:12px;margin:3px 0 0;white-space:nowrap;text-overflow:ellipsis;overflow:hidden}.contact>div{min-width:0}.contact .avatar{flex:none;width:40px;height:40px}.contact strong{font-size:14px}header{padding:10px 14px;background:var(--card)}header strong{font-size:15px}#room{background:#f0eef5}.dark #room{background:#131b29}#composer{background:var(--card);flex:none;padding-top:7px}#draft{margin:0 11px;padding:0 11px;background:var(--bg);height:35px;border-radius:9px;color:var(--muted);font-size:13px;line-height:35px}#bar{height:44px;position:relative;background:var(--card);padding:0;color:var(--text);--inset:11.15%;--step:15.54%;--hop:min(32px,7.77%)}.pad #bar{--inset:5.35%;--step:17.86%;--hop:min(34px,8.93%)}#bar>button,#bar>i{display:grid;place-items:center;width:var(--hop);height:44px;position:absolute;top:0;left:calc(var(--inset) + var(--step)*var(--n));transform:translateX(-50%);color:inherit;padding:0;touch-action:manipulation}#bar #sticker{left:calc(var(--inset) + var(--step)*4 + var(--hop))}#bar svg{width:min(23px,90%);height:auto;overflow:visible}#bar button[aria-pressed=true]{color:#008bfb}#sticker[aria-pressed=true] svg{fill:#0c96fc18}#bar button:hover{color:var(--blue)}#panel{height:46%;min-height:0}.pad #panel{height:43%}#screen.pad #grid .tiles{grid-template-columns:var(--cols,repeat(auto-fill,minmax(61px,1fr)))}#panel>.row{flex:none;padding:7px 11px 5px}#tabs{padding:0 12px 5px}#tabs button,#screen.pad #tabs button{height:40px;width:42px}#tabs img{width:34px;height:34px}#grid h4,#screen.pad #grid h4{height:28px;line-height:28px}#grid .tiles{gap:5px}#grid .tiles button{min-height:0}#grid .tiles{grid-template-columns:var(--cols,repeat(4,minmax(0,1fr)))}#note{z-index:9}#native{height:35%;overflow-y:auto;padding:14px;background:var(--card);text-align:center}#native p{margin:0 0 8px}#native button{font-size:27px;padding:10px}#sampleSticker{width:88px;height:88px;object-fit:contain;display:block;margin:4px 0 10px}.sent{height:96px;width:96px}#msgs{scrollbar-width:thin}#folder{color:white;background:#1769ea;border-radius:12px;font-size:14px;padding:12px;width:100%;font-weight:600}aside footer{margin-top:15px;padding-top:10px}aside h1{font-size:32px}aside nav{margin:18px 0}aside b{margin:10px 0}aside code{display:block;overflow-wrap:anywhere;font-family:Consolas,monospace;font-size:12px;line-height:1.7;margin-top:6px}#info{display:block;margin-top:8px;font-size:12px;color:var(--muted)}#pick{color:var(--blue);background:var(--chip);border-radius:12px}#pick svg{width:20px}#preview{inset:0}#theme svg{width:21px}#lens svg{width:17px}.search{padding:7px 11px}#cols,#pick{height:32px}#screen.pad #chat{position:relative}.dark #native{background:var(--card)}
@media(max-width:760px){.pad #threads{display:none}#screen,#screen.pad{border:0}.pad #bar{--inset:11.15%;--step:15.54%;--hop:min(32px,7.77%)}#panel{height:47%}#draft{height:32px;line-height:32px}}
@media(min-width:761px) and (max-width:1120px){#screen.pad #panel{height:48%}}
'''
base=base.replace('</style>',css+'</style>')
page='''<main><aside><small>贴贴　/　交互试用版 0.4</small><h1>本地贴纸包</h1><p>点原笑脸右边的折角贴纸图标，打开或收起面板。这里仅模拟聊天。</p><nav><button class="on" id="phone">iPhone</button><button id="pad">iPad Pro 11″</button></nav><b><span>单击</span>连续发送，面板保持打开</b><b><span>长按</span>放大预览，松手收起</b><b><span>点封面</span>跳到对应的贴纸包</b><footer>在电脑上选择 CustomFace 目录。每个一级子文件夹是一个贴纸包。<code>CustomFace/<br>　├─ 猫猫/01.gif<br>　└─ 日常/02.png</code></footer><br><button id="folder">选择 CustomFace 文件夹</button><span id="info">正在展示示例贴纸 · 刷新后还原</span></aside>
<section id="screen"><div id="threads"><h3>消息</h3><div class="find">搜索</div></div><div id="chat"><header><span class="avatar">友</span><strong>模拟聊天</strong><div id="count">已发送 0 张</div><button id="theme" class="icon" aria-label="切换深浅色"></button></header><div id="room"><div id="msgs" aria-live="polite"><div class="msg">今天的心情怎么样？</div><img id="sampleSticker" alt="示例贴纸"><div class="msg mine">给你看看我的新贴纸</div></div></div>
<div id="composer"><div id="draft">模拟输入框</div><div id="bar"><i id="microphone" style="--n:0"></i><i id="photo" style="--n:1"></i><i id="camera" style="--n:2"></i><i id="envelope" style="--n:3"></i><button id="face" style="--n:4" aria-pressed="false" aria-label="原表情按钮" title="原表情面板"></button><button id="sticker" aria-pressed="true" aria-label="本地贴纸包" title="贴贴 · 本地贴纸包"></button><button id="plus" style="--n:5" aria-label="更多" title="更多"></button></div></div>
<section id="native" hidden><p>原表情面板 · 模拟</p></section>
'''
panel=s[s.index('<section id="panel">'):s.index('<div id="saveDialog"')].replace('<div id="handle"><i></i>拖动面板</div>','').replace('id="add" aria-label="导入本地图片"','id="pick" aria-label="选择 CustomFace 目录" title="选择 CustomFace 目录"')
preview=s[s.index('<div id="preview"'):s.index('<div class="overlay" id="importer"')]
notes='<div id="note" role="status" hidden></div>'
end='''</div>'''+preview+notes+'''<input type="file" id="dirs" hidden multiple webkitdirectory></section></main>'''
js='''
'use strict';
const $=id=>document.getElementById(id),grid=$('grid'),panel=$('panel'),preview=$('preview');
function icon(id,d){$(id).innerHTML='<svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" fill="none" aria-hidden="true">'+d+'</svg>'}
icon('lens','<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>');
'''
ui='''
const msgs=$('msgs');
icon('theme','<path d="M20 15A9 9 0 0 1 9 4a9 9 0 1 0 11 11z"/>');
icon('microphone','<rect x="8" y="2" width="8" height="14" rx="4"/><path d="M4 12a8 8 0 0 0 16 0M12 20v2"/>');
icon('photo','<rect x="2" y="4" width="20" height="16" rx="2"/><circle cx="8" cy="9" r="1.6"/><path d="m3 18 5-5 3 3 5-6 6 7"/>');
icon('camera','<path d="M4 6h4l1.5-2.5h5L16 6h4q2 0 2 2v10q0 2-2 2H4q-2 0-2-2V8q0-2 2-2Z"/><circle cx="12" cy="13" r="4.5"/>');
icon('envelope','<rect x="4" y="3" width="16" height="18" rx="1"/><path d="m4 6 6 4m4 0 6-4"/><circle cx="12" cy="10" r="2"/>');
icon('face','<circle cx="12" cy="12" r="9.7"/><path d="M8.6 8.3v1.5m6.8-1.5v1.5M7.5 14q4.5 5.5 9 0"/>');
icon('sticker','<path d="M7 2.8h10a4.2 4.2 0 0 1 4.2 4.2v6.6l-7.6 7.6H7A4.2 4.2 0 0 1 2.8 17V7A4.2 4.2 0 0 1 7 2.8Z"/><path d="M13.5 21v-4a3.5 3.5 0 0 1 3.5-3.5h4M7.5 8v1m6-1v1M7 12q2 2.5 4.5.8"/>');
icon('plus','<circle cx="12" cy="12" r="9.7"/><path d="M7 12h10M12 7v10"/>');
icon('pick','<path d="M2 7V5a1 1 0 0 1 1-1h6l2 3h10q1 0 1 1v10q0 2-2 2H4q-2 0-2-2Zm0 3h20"/>');
'''
core=s[s.index('const packs=new Map'):s.index('function art')]+s[s.index('function put'):s.index(";['橘猫'")]+s[s.index('function toast'):s.index('let left=true')]
core=core.replace('function send(item){','function remember(item){');core=core[:core.index(' const img=new Image();img.src=item.src;img.className=')]+core[core.index(' const idx=recent.indexOf(item)'):]
core+=s[s.index("$('cols').onchange"):s.index('tabs();render();dock();')]+'''search.oninput=()=>render();
function resetPacks(){cancelPress();packs.clear();recent.length=0;all.length=0;active=REC;search.value=''}
function refresh(){tabs();render();if(!all.length){const div=document.createElement('div');div.className='empty';div.textContent='请在 CustomFace 下添加贴纸包文件夹';grid.append(div)}}
'''
example=s[s.index('function art'):s.index('function put')]+s[s.index(";['橘猫'"):s.index('function toast')]
web='''
const collator=new Intl.Collator('zh-Hans',{numeric:true,sensitivity:'base'});
const folderPick=$('dirs');$('folder').onclick=$('pick').onclick=()=>folderPick.click();
folderPick.onchange=()=>{
 const files=Array.from(folderPick.files);folderPick.value='';if(!files.length)return;
 const records=[];for(const f of files){const path=f.webkitRelativePath.split('/');if(path.length!==3||path[1].startsWith('.')||f.name.startsWith('.')||!/[.](gif|jpe?g|png|webp)$/i.test(f.name)||!f.size)continue;
 records.push({label:path[1]===REC?REC+' · 文件夹':path[1],file:f})}
 if(!records.length)return toast('请选包含贴纸包子文件夹的目录');
 records.sort((a,b)=>collator.compare(a.label,b.label)||collator.compare(a.file.name,b.file.name));
 const history=recent.map(x=>x.pack+'/'+x.name);for(const x of all)if(x.src.startsWith('blob:'))URL.revokeObjectURL(x.src);
 resetPacks();const indexed=new Map();for(const {label,file} of records){put(label,file.name,URL.createObjectURL(file));indexed.set(label+'/'+file.name,all.at(-1))}
 for(const key of history)if(indexed.has(key))recent.push(indexed.get(key));
 refresh();$('info').textContent=packs.size+' 个贴纸包 · '+all.length+' 张 · 刷新后还原';toast('已载入 '+packs.size+' 个贴纸包，共 '+all.length+' 张')
};
function send(item){const img=new Image();img.className='sent';img.src=item.src;img.alt=item.name;msgs.append(img);$('count').textContent='已发送 '+(++sent)+' 张';msgs.scrollTop=msgs.scrollHeight;remember(item)}
function show(view){cancelPress();panel.hidden=view!=='panel';$('native').hidden=view!=='native';$('sticker').setAttribute('aria-pressed',String(!panel.hidden));$('face').setAttribute('aria-pressed',String(!$('native').hidden));if(!panel.hidden&&!search.value)jump(active);msgs.scrollTop=msgs.scrollHeight}
$('sticker').onclick=()=>show(panel.hidden?'panel':'');$('face').onclick=()=>show($('native').hidden?'native':'');$('plus').onclick=()=>toast('原加号位置保留');$('draft').onclick=()=>show('');
$('theme').onclick=()=>document.body.classList.toggle('dark');for(const mode of ['phone','pad'])$(mode).onclick=()=>{$('screen').classList.toggle('pad',mode==='pad');$('phone').classList.toggle('on',mode==='phone');$('pad').classList.toggle('on',mode==='pad');if(!search.value)jump(active);msgs.scrollTop=msgs.scrollHeight};
for(const emoji of Array.from('😀😄😝😎🤣😉😊🥳😬🥺😳😱🥱😴🤔🤓😇🤩')){const b=document.createElement('button');b.textContent=emoji;b.onclick=()=>{let m=document.createElement('div');m.className='msg mine';m.textContent=emoji;msgs.append(m);msgs.scrollTop=msgs.scrollHeight};$('native').append(b)}
for(const [letter,title,detail] of [['友','模拟聊天','给你看看我的新贴纸'],['猫','猫猫小组','新收的表情包'],['周','周末计划','明天下午见'],['助','文件助手','图片已保存']]){const row=document.createElement('section');row.className='contact';row.innerHTML='<span class="avatar">'+letter+'</span><div><strong>'+title+'</strong><p>'+detail+'</p></div>';$('threads').append(row)}
$('sampleSticker').src=all[6].src;refresh();msgs.scrollTop=msgs.scrollHeight;
'''
Path('outputs/TieTie-v0.4.html').write_text(base+page+panel+end+'<script>'+js+ui+core+example+web+'</script></html>',encoding='utf8')
src=Path('work/TieTieKit/Sources/TieTieKit');src.mkdir(exist_ok=True,parents=True)
embedded='''<style>body{display:block;background:var(--card);min-height:0;overflow:hidden}#panel{height:100dvh}#grid .tiles{grid-template-columns:var(--cols,repeat(auto-fill,minmax(72px,1fr)))}#preview .box img{height:55vh}#preview .box p{margin:0}#preview .box{max-width:100%}#preview small{font-size:11px}#note{top:30px}#query{font-size:16px}#grid section:last-child{min-height:100%}</style>'''
bridge='''
const scheme=matchMedia('(prefers-color-scheme: dark)');const recolor=()=>document.body.classList.toggle('dark',scheme.matches);recolor();scheme.addEventListener('change',recolor);
icon('pick','<path d="M20 10a8 8 0 1 0-1 7M20 4v6h-6"/>');
$('pick').onclick=()=>window.webkit.messageHandlers.tie.postMessage('reload');
function send(item){window.webkit.messageHandlers.tie.postMessage(item.id)}
const byID=new Map();
function loadIndex(rows,ids,notice){
 const previous=active;resetPacks();byID.clear();
 for(const entry of rows){put(entry.pack,entry.name,'tietie://image/'+entry.id);const item=all.at(-1);item.id=entry.id;byID.set(item.id,item)}
 for(const id of ids)if(byID.has(id)&&!recent.includes(byID.get(id)))recent.push(byID.get(id));
 if(packs.has(previous))active=previous;refresh();if(notice)toast(notice)
}
function result(id,ok){if(!byID.has(id))return;if(ok)remember(byID.get(id));else toast('没有发送成功')}
'''
(src/'Panel.html').write_text(base+embedded+panel.replace('选择 CustomFace 目录','刷新贴纸包')+preview+notes+'<script>'+js+core+bridge+'</script></html>',encoding='utf8')
