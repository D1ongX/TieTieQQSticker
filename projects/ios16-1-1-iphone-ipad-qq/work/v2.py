from pathlib import Path
s=Path('outputs/TieTie.html').read_text('utf-8-sig')
def rep(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
rep('交互试用版 0.1','交互试用版 0.2')
rep('移动蓝色悬浮球','移动悬浮球或浮窗顶栏')
rep('<b><span>导入','<b><span>收藏</span>长按聊天里的图片归类</b><b><span>导入')
rep('刷新页面会清空导入内容和模拟消息。','刷新后，导入、收藏和模拟消息会清空。')
rep('发个表情让我看看你的心情 👀</div>', '这张可爱，长按存起来 👇</div><img id="gift" alt="猫猫贴纸" draggable="false">')
rep('<button id="toggle">','<button id="layout">悬浮</button><button id="toggle">')
rep('<section id="panel">','<section id="panel"><div id="handle"><i></i>拖动面板</div>')
rep('<div id="preview"','''<div id="saveDialog" class="overlay" hidden><form class="box" id="saveForm"><h3>保存到表情面板</h3><img id="sample" alt="待收藏图片"><select id="dest" aria-label="选择分类"></select><input type="text" maxlength="18" id="newPack" placeholder="输入分类名" hidden><div id="warn" role="alert"></div><button type="submit">保存到分类</button><button id="back" type="button">取消</button></form></div><div id="preview"''')
rep('</style>','''#tabs{gap:2px;padding-left:8px;padding-right:8px;position:relative;scrollbar-width:none}#tabs button{padding:7px 9px}#handle{display:none}#panel.floating{position:absolute;z-index:3;border:1px solid var(--edge);box-shadow:0 10px 38px #0d39733d;border-radius:22px;overflow:hidden;width:min(440px,calc(100% - 20px));height:min(55%,480px)}.floating #handle{display:flex;height:29px;align-items:center;justify-content:center;gap:8px;font-size:12px;color:var(--muted);touch-action:none;cursor:grab;user-select:none;background:var(--bg);flex:none}.floating #handle i{height:4px;background:var(--muted);border-radius:4px;width:32px;opacity:.45}#bar{gap:2px;padding-inline:10px}#bar button{padding:8px 5px}#bar span{padding-inline:10px;font-size:12px}.sent,#gift{user-select:none;-webkit-touch-callout:none;-webkit-user-drag:none;touch-action:pan-y;cursor:pointer}#gift{width:80px;height:80px;margin-left:46px}#saveForm img{height:130px}#dest,#newPack{padding:11px 10px;font:inherit;border:0;background:var(--bg);color:var(--text);border-radius:10px;width:100%;margin-top:8px}#warn{color:#e56c38;font-size:13px;margin-top:4px}#grid button[data-count]:after{position:absolute;top:0;right:0;background:var(--chip);color:var(--blue);content:attr(data-count);font-size:11px;border-radius:8px;padding:2px 5px}#preview .box{width:90%;background:transparent;box-shadow:none;padding:0;color:white}#preview .box img{height:min(55vh,420px)}#preview .box p,#preview small{color:white}#preview{background:#0b1429ac}#note{max-width:96%;overflow:hidden;text-overflow:ellipsis}.floating #grid{padding-bottom:10px}#screen.pad #panel.floating{width:min(430px,calc(100% - 20px))}.pad #ball{z-index:2}#grid{scrollbar-width:none}#screen.pad #grid{grid-template-columns:repeat(auto-fill,minmax(72px,1fr))}@media(max-width:360px){#bar span{font-size:11px}#bar button{font-size:12px}#tabs button{padding:7px}}@media(min-width:761px) and (max-width:865px){main{gap:20px}#screen.pad{width:calc(100vw - 330px)}}
</style>''')
rep('const packs=new Map(),','const packs=new Map([["收藏",[]]]),')
rep("['全部','最近',...packs.keys()]","['全部','最近','常用',...packs.keys()]")
rep("['全部','最近','橘猫'","['全部','最近','常用','收藏','橘猫'")
rep("all.filter(x=>(x.name+' '+x.pack).toLowerCase().includes(q)):active==='最近'?recent:","Array.from(new Set([...all.filter(x=>x.name.toLowerCase().includes(q)),...Array.from(packs).filter(([k])=>k.toLowerCase().includes(q)).flatMap(([,v])=>v)])):active==='最近'?recent:active==='常用'?all.filter(x=>x.uses).sort((a,b)=>b.uses-a.uses||b.last-a.last).slice(0,40):")
rep(":'发送后，最近用过的表情会出现在这里'",":active==='收藏'?'长按聊天里的图片，就能收藏到这里':active==='常用'?'发送后按使用次数排序':'发送后，最近用过的表情会出现在这里'")
rep('b.item=item;',"b.item=item;if(active==='常用')b.dataset.count=item.uses+' 次';")
rep("img.className='sent';","img.className='sent';chatImage(img,item);item.uses=(item.uses||0)+1;item.last=sent+1;")
rep("if(active==='最近')render()","if(active==='最近'||active==='常用')render()")
rep("panel.hidden=!panel.hidden;","panel.hidden=!panel.hidden;place();")
rep("$('pad').classList.toggle('on',mode==='pad')","$('pad').classList.toggle('on',mode==='pad');layout(mode==='pad')")
rep("cancelPress();$('importer').hidden=true", "cancelPress();$('saveDialog').hidden=true;$('importer').hidden=true")
rep('tabs();render();dock();', '''const screenEl=$('screen'),handle=$('handle'),dest=$('dest'),newPack=$('newPack'),saveDialog=$('saveDialog');
let saving=null,moving=null,px=0,py=1,timer;
function place(){if(panel.hidden||!panel.classList.contains('floating'))return;panel.style.left=(10+px*Math.max(0,screenEl.clientWidth-panel.offsetWidth-20))+'px';panel.style.top=(66+py*Math.max(0,screenEl.clientHeight-panel.offsetHeight-130))+'px'}
function layout(f){panel.hidden=false;$('toggle').textContent='收起面板';panel.classList.toggle('floating',f);$('layout').textContent=f?'停靠':'悬浮';px=screenEl.clientWidth>570?0.16:0.5;py=1;place();dock();msgs.scrollTop=msgs.scrollHeight;tabs()}
$('layout').onclick=()=>layout(!panel.classList.contains('floating'));new ResizeObserver(place).observe(screenEl);
handle.onpointerdown=e=>{if(!e.isPrimary||e.button!==0)return;handle.setPointerCapture(e.pointerId);moving={id:e.pointerId,x:e.clientX,y:e.clientY,l:panel.offsetLeft,t:panel.offsetTop}};
const bound=n=>Math.min(1,Math.max(0,n));handle.onpointermove=e=>{if(moving?.id!==e.pointerId)return;px=bound((moving.l+e.clientX-moving.x-10)/Math.max(1,screenEl.clientWidth-panel.offsetWidth-20));py=bound((moving.t+e.clientY-moving.y-66)/Math.max(1,screenEl.clientHeight-panel.offsetHeight-130));place()};handle.onlostpointercapture=()=>moving=null;
function showSave(item){saving=item;$('sample').src=item.src;dest.replaceChildren();for(const label of packs.keys())dest.add(new Option(label,label));dest.add(new Option('＋ 新建分类',''));newPack.value='';newPack.hidden=true;$('warn').textContent='';saveDialog.hidden=false}
function chatImage(img,item){img.draggable=false;img.tabIndex=0;img.title='长按或右键保存到分类';let point;const stop=()=>{clearTimeout(timer);point=null};img.onkeydown=e=>{if(e.key==='Enter')showSave(item)};img.onpointerdown=e=>{if(e.button!==0||!e.isPrimary)return;img.setPointerCapture(e.pointerId);point=[e.clientX,e.clientY];timer=setTimeout(()=>{stop();showSave(item)},420)};img.onpointermove=e=>{if(point&&Math.hypot(e.clientX-point[0],e.clientY-point[1])>9)stop()};img.onpointerup=img.onpointercancel=img.onlostpointercapture=stop;img.oncontextmenu=e=>{e.preventDefault();stop();showSave(item)}}
$('gift').src=all[6].src;chatImage($('gift'),all[6]);window.addEventListener('blur',()=>clearTimeout(timer));
dest.onchange=()=>{newPack.hidden=!!dest.value;if(!dest.value)newPack.focus();$('warn').textContent=''};$('back').onclick=()=>saveDialog.hidden=true;
$('saveForm').onsubmit=e=>{e.preventDefault();const label=dest.value||newPack.value.trim();if(!label||['全部','最近','常用'].includes(label)){ $('warn').textContent='请填写其他分类名';return }if(!packs.has(label))packs.set(label,[]);const arr=packs.get(label),duplicate=arr.includes(saving);if(!duplicate)arr.unshift(saving);saveDialog.hidden=true;active=label;$('query').value='';if(panel.hidden)toggle();tabs();render();toast(duplicate?'已在该分类中':'已保存到「'+label+'」')};
tabs();render();dock();''')
Path('outputs/TieTie-v0.2.html').write_text(s,encoding='utf8')
