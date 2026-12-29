from pathlib import Path
import shutil
old=Path('work/v4.py').read_text(encoding='utf-8-sig')
old=old[:old.index("Path('outputs/TieTie-v0.4.html')")]+old[old.index("embedded='''"):old.index("(src/'Panel.html')")]
exec(old)
pkg=Path('work/TieTieKit05');shutil.copytree('work/TieTieKit',pkg,dirs_exist_ok=True);src=pkg/'Sources/TieTieKit'
base=base.replace('贴贴 0.4','贴贴 0.5')
page=page.replace('试用版 0.4','试用版 0.5').replace('本地贴纸包</h1>','悬浮贴纸包</h1>').replace('打开或收起面板。这里仅模拟聊天。','开关浮窗。点聊天区空白处也能收起。').replace('<b><span>单击</span>连续发送，面板保持打开</b>','<b><span>拖动</span>按住顶栏移动浮窗</b><b><span>单击</span>模拟发送，浮窗保持打开</b>').replace('id="sticker" aria-pressed="true"','id="sticker" aria-controls="panel" aria-pressed="false"').replace('今天的心情怎么样？','今天去骑车吗？').replace('给你看看我的新贴纸</div></div></div>', '好呀，下午见！</div><div class="msg">我带相机 📷</div></div><!--overlay--></div>')
page=page.replace('id="native" hidden','id="native" hidden')
shared='''<style>
#panel #tabs{order:5;flex-shrink:0;border-top:1px solid var(--edge);border-bottom:0;padding:4px 7px;gap:4px;background:var(--card)}#panel #tabs button,#screen.pad #panel #tabs button{width:37px;height:36px;padding:1px;border-radius:10px;box-shadow:none}#panel #tabs button.on{background:var(--chip)}#tabs img{height:31px;width:31px}#tabs svg{height:21px;width:21px}#panel #grid .tiles,#screen.pad #panel #grid .tiles{grid-template-columns:var(--cols,repeat(5,minmax(0,1fr)));gap:5px 4px}#panel #grid{padding:0 9px;scrollbar-width:none}#panel #grid section{padding-bottom:4px}#panel #grid h4,#screen.pad #panel #grid h4{font-size:12px;height:27px;line-height:27px;padding:0 3px}#panel #grid h4 span{font-size:11px}#panel .row{padding:3px 9px 6px;gap:5px}#panel .search{padding:6px 10px;border-radius:12px}#panel .search input{font-size:14px}#panel #cols,#panel #pick{background:var(--bg);border-radius:10px;height:31px;color:var(--muted)}#panel #pick{width:32px}#panel #cols{font-size:12px}#panel #grid button{border-radius:9px}
</style>'''
overlay='''<style>
#room{min-width:0;isolation:isolate;overflow:hidden}#msgs{overflow-anchor:none}#room #panel,#screen.pad #room #panel{position:absolute;z-index:4;display:flex;flex-direction:column;overflow:hidden;right:9px;bottom:9px;width:min(410px,82%);height:min(540px,77%);border-radius:15px;box-shadow:0 4px 22px #16244b26,0 1px 4px #1825441a;outline:1px solid #6072a025}#screen.pad #room #panel{height:min(540px,86%)}#grip{border:0;background:transparent;height:24px;width:100%;flex:none;display:grid;place-items:center;touch-action:none;cursor:grab;user-select:none}#grip:active{cursor:grabbing}#grip:before{content:'';height:4px;width:35px;border-radius:8px;background:#99aabe}#grip:hover:before,#grip:active:before{background:var(--blue)}#chat #native{position:absolute;bottom:87px;left:0;right:0;z-index:4;box-shadow:0 -3px 18px #12244812}#chat{position:relative}#composer{z-index:1}#bar button[aria-pressed=true]{color:#148be8}.dark #room #panel{outline-color:#86acd34a}#screen #room #panel[hidden]{display:none!important}#msgs .msg{max-width:80%}#sampleSticker{width:72px;height:72px}#msgs{padding-top:12px}#msgs .msg{padding:8px 13px;margin-bottom:6px}#msgs .mine{margin-top:5px}#note{z-index:10}#screen{isolation:isolate}#preview{z-index:12}#panel:not([hidden]){visibility:visible}@media(max-width:360px){#room #panel,#screen.pad #room #panel{width:89%}}
</style>'''
web=web.replace('给你看看我的新贴纸','好呀，下午见！')
web=web[:web.index('function show(view)')]+'''
const room=$('room'),grip=$('grip');
let offset=null,pan=null;
function limits(){return {x:Math.max(0,room.clientWidth-panel.offsetWidth-18),y:Math.max(0,room.clientHeight-panel.offsetHeight-18)}}
function positionFloat(){if(panel.hidden)return;const v=limits();panel.style.left=9+v.x*(offset?.x??1)+'px';panel.style.top=9+v.y*(offset?.y??1)+'px';panel.style.right='auto';panel.style.bottom='auto'}
function show(view){
 cancelPress();pan=null;panel.hidden=view!=='panel';$('native').hidden=view!=='native';
 $('sticker').setAttribute('aria-pressed',String(!panel.hidden));$('sticker').setAttribute('aria-expanded',String(!panel.hidden));$('face').setAttribute('aria-pressed',String(!$('native').hidden));
 if(!panel.hidden){positionFloat();if(!search.value&&savedScroll!=null)grid.scrollTop=savedScroll}
}
let savedScroll=null;
function hide(){if(!panel.hidden)savedScroll=grid.scrollTop;show('')}
const clampUnit=v=>Math.min(1,Math.max(0,v));
grip.onpointerdown=e=>{if(e.button!==0||!e.isPrimary)return;e.preventDefault();grip.setPointerCapture(e.pointerId);pan={id:e.pointerId,x:e.clientX,y:e.clientY,left:panel.offsetLeft,top:panel.offsetTop}};
grip.onpointermove=e=>{if(pan?.id!==e.pointerId)return;const v=limits();offset={x:clampUnit((pan.left-9+e.clientX-pan.x)/Math.max(1,v.x)),y:clampUnit((pan.top-9+e.clientY-pan.y)/Math.max(1,v.y))};positionFloat()};
grip.onpointercancel=grip.onlostpointercapture=grip.onpointerup=()=>pan=null;
new ResizeObserver(positionFloat).observe(room);
$('sticker').onclick=()=>panel.hidden?show('panel'):hide();$('face').onclick=()=>{if(!panel.hidden)savedScroll=grid.scrollTop;show($('native').hidden?'native':'')};$('plus').onclick=()=>{hide();toast('原加号位置保留')};$('draft').onclick=hide;msgs.onclick=hide;
document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(search.value){search.value='';render()}else hide()}});
''' +web[web.index("$('theme').onclick"):]
web=web.replace('refresh();msgs.scrollTop=msgs.scrollHeight;',"refresh();show('panel');").replace("refresh();$('info')", "savedScroll=null;refresh();show('panel');$('info')").replace('if(!search.value)jump(active);msgs.scrollTop=msgs.scrollHeight','offset=null;positionFloat();if(!panel.hidden&&!search.value)jump(active)')
webPanel=panel.replace('<section id="panel">','<section id="panel" aria-label="贴纸浮窗" hidden><div id="grip" title="拖动浮窗" aria-label="拖动浮窗"></div>')
page=page.replace('<!--overlay-->',webPanel)
Path('outputs/TieTie-v0.5.html').write_text(base+shared+overlay+page+end+'<script>'+js+ui+core+example+web+'</script></html>',encoding='utf8')
(src/'Panel.html').write_text(base+embedded+shared+'<style>#panel .search input{font-size:16px}#panel{height:100dvh}</style>'+panel.replace('选择 CustomFace 目录','刷新贴纸包')+preview+notes+'<script>'+js+core+bridge+'</script></html>',encoding='utf8')
