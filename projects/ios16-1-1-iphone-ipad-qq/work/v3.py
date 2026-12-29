from pathlib import Path
import re
s=Path('outputs/TieTie-v0.2.html').read_text('utf-8-sig')
def rep(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
rep('交互试用版 0.2','交互试用版 0.3');rep('悬浮表情面板','悬浮贴纸面板');rep('>iPad</button>','>iPad Pro 11″</button>');rep('选一张表情试试。这里只模拟聊天，<br>不会向 QQ 好友发消息。','点封面跳到贴纸包，上下滑动连续浏览。<br>这里只模拟聊天，不会发送到 QQ。');rep('<span>收藏</span>长按聊天里的图片归类','<span>存图</span>长按聊天图片存入贴纸包');rep('导入、收藏和模拟消息','贴纸包改动和模拟消息');rep('分类','贴纸包');rep('保存到表情面板','保存到贴纸包');rep('待收藏图片','要保存的图片');rep('请输入其他','请输入其他') if False else None
rep('搜索贴纸包或图片名','搜索贴纸或贴纸包');rep('按文件夹名称贴纸包','每个文件夹对应一个贴纸包');rep('导入本地表情','导入贴纸包');rep('请填写其他贴纸包名','请换个贴纸包名');rep('已在该贴纸包中','已在这个贴纸包中');rep('我的表情','我的贴纸');rep('const packs=new Map([["收藏",[]]])','const packs=new Map()');rep("active='全部'","active='最近使用'");rep("['全部','最近','常用','收藏','橘猫','小兔','团子']","['最近使用','橘猫','小兔','团子']");rep("['全部','最近','常用'].includes(label)","label==='最近使用'");rep('mixed.push(all.at(-1));','');rep("$('query').oninput=()=>{if($('query').value){active='最近使用';tabs()}render()}","$('query').oninput=()=>render()")
s=re.sub(r'const mixed=.*?;','',s);s=re.sub(r'#grid button[data-count]:after{[^}]*}','',s)
rep('</style>','''
#tabs{padding:0 12px 7px;gap:6px;border-bottom:1px solid var(--edge);overscroll-behavior-x:contain;flex-shrink:0}#tabs button{width:46px;height:44px;display:grid;place-items:center;padding:3px;border-radius:14px}#tabs button.on{background:var(--chip);box-shadow:inset 0 0 0 1px var(--blue)}#tabs img{width:36px;height:36px;object-fit:contain;pointer-events:none}#tabs svg{width:25px;height:25px}#tabs button:first-child{margin-right:4px}#tabs button:focus-visible{outline-offset:-2px}#tabs button:hover{background:var(--bg)}#tabs button.on:hover{background:var(--chip)}
#grid{display:block;position:relative;flex:1;overflow-anchor:none;padding:0 12px 0;scrollbar-width:thin}#grid section{padding:0 0 8px}#grid section:last-child{min-height:100%}#grid h4{background:var(--card);position:sticky;top:0;z-index:1;margin:0;display:flex;align-items:center;justify-content:space-between;gap:6px;font-size:13px;height:32px;line-height:32px;color:var(--muted);padding:0 4px;font-weight:600}#grid h4 span{font-size:12px;font-weight:400;flex:none}#grid h4 strong{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#grid .tiles{display:grid;grid-template-columns:var(--cols,repeat(auto-fill,minmax(74px,1fr)));gap:7px 5px}#grid .tiles button{min-width:0;aspect-ratio:1}#grid .empty{font-size:13px;padding:10px 0;margin:0}.row{padding:10px 12px 8px}#panel{height:58%}#screen.pad #panel.floating{width:min(470px,calc(100% - 20px));height:min(63%,510px)}#screen.pad #grid .tiles{grid-template-columns:var(--cols,repeat(auto-fill,minmax(69px,1fr)))}#screen.pad #tabs button{width:48px}#screen.pad #handle{height:25px}#screen.pad #panel.floating #grid{padding-bottom:0}#tabs::-webkit-scrollbar{display:none}#screen.pad #grid h4{height:31px}
@media(min-width:761px){#screen.pad{width:min(1194px,calc(100vw - 400px),calc((100dvh - 40px)*1.43165));height:auto;aspect-ratio:1194/834;min-height:0}#screen.pad #panel.floating{min-height:min(270px,calc(100% - 130px))}main:has(.pad){gap:clamp(24px,4vw,78px)}}
@media(min-width:761px) and (max-width:1079px){main:has(.pad){display:block;width:100%;padding:5px 10px}main:has(.pad) aside{width:100%;max-width:460px;margin:auto}main:has(.pad) aside>*:not(nav){display:none}main:has(.pad) nav{margin:0 0 8px}#screen.pad{margin:auto;width:min(calc(100vw - 24px),calc((100dvh - 68px)*1.43165))}}
@media(max-width:760px){#screen.pad{height:calc(100dvh - 55px);min-height:470px}#tabs button{width:42px}#screen.pad #grid .tiles{grid-template-columns:var(--cols,repeat(auto-fill,minmax(61px,1fr)))}}@media(max-width:360px){#grid .tiles{grid-template-columns:var(--cols,repeat(4,1fr))}}
</style>''')
s=s[:s.index('function tabs()')]+'''const REC='最近使用',tabBar=$('tabs'),search=$('query');
const clockIcon='<svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" fill="none"><circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/></svg>';
function tabs(){
 const prev=tabBar.scrollLeft;tabBar.replaceChildren();
 for(const label of [REC,...packs.keys()]){
  const b=document.createElement('button');b.title=label;b.setAttribute('aria-label',label);b.dataset.pack=label;
  if(label===REC)b.innerHTML=clockIcon;else{const cover=new Image();cover.src=packs.get(label)[0].src;cover.draggable=false;cover.alt='';b.append(cover)}
  b.onclick=()=>{active=label;if(search.value){search.value='';render()}else jump(label)};tabBar.append(b)
 }
 tabBar.scrollLeft=prev;highlight(active)
}
function highlight(label){
 if(!label)return;active=label;
 for(const b of tabBar.children){const on=b.dataset.pack===label&&!search.value.trim();b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on));if(on){if(b.offsetLeft<tabBar.scrollLeft||b.offsetLeft+b.offsetWidth>tabBar.scrollLeft+tabBar.clientWidth)tabBar.scrollLeft=b.offsetLeft-tabBar.clientWidth/2+23}}
}
tabBar.onwheel=e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)&&tabBar.scrollWidth>tabBar.clientWidth){e.preventDefault();tabBar.scrollLeft+=e.deltaY}};
function sectionFor(label){return Array.from(grid.children).find(s=>s.dataset.pack===label)}
function jump(label){const s=sectionFor(label);if(s){grid.scrollTop=s.offsetTop;highlight(label)}}
function follow(){if(search.value.trim()||!grid.clientHeight)return;let now=REC;for(const s of grid.children){if(s.offsetTop>grid.scrollTop+3)break;now=s.dataset.pack}if(now!==active)highlight(now)}
function group(label,list){
 const s=document.createElement('section'),head=document.createElement('h4'),title=document.createElement('strong'),count=document.createElement('span'),tiles=document.createElement('div');s.dataset.pack=label;title.textContent=label;count.textContent=list.length?list.length+' 张':'发送后会显示在这里';head.append(title,count);tiles.className='tiles';s.append(head,tiles);
 for(const item of list){const b=document.createElement('button'),img=new Image();img.alt=item.name;img.loading='lazy';img.draggable=false;img.src=item.src;b.append(img);b.item=item;b.onclick=e=>{if(e.detail===0)send(item)};tiles.append(b)}return s
}
function render(){cancelPress();const q=search.value.trim().toLowerCase();grid.replaceChildren();grid.scrollTop=0;
 if(!q)grid.append(group(REC,recent));
 for(const [label,list] of packs){const hits=!q||label.toLowerCase().includes(q)?list:list.filter(x=>x.name.toLowerCase().includes(q));if(hits.length)grid.append(group(label,hits))}
 if(!grid.childElementCount){const msg=document.createElement('div');msg.className='empty';msg.textContent='没找到贴纸，换个词试试';grid.append(msg)}
 highlight(active);if(!q)jump(active)
}
function send(item){
 const img=new Image();img.src=item.src;img.className='sent';chatImage(img,item);img.alt=item.name;msgs.append(img);$('count').textContent='已发送 '+(++sent)+' 张';msgs.scrollTop=msgs.scrollHeight;
 const idx=recent.indexOf(item);if(idx!==-1)recent.splice(idx,1);recent.unshift(item);if(recent.length>40)recent.pop();
 const old=sectionFor(REC);if(!old||search.value.trim())return;
 const offset=grid.scrollTop,h=old.offsetHeight,updated=group(REC,recent);old.replaceWith(updated);
 if(active!==REC||!h||h<50)grid.scrollTop=Math.max(0,offset+updated.offsetHeight-h);follow()
}
''' +s[s.index('function cancelPress()'):]
rep('grid.onpointercancel=grid.onlostpointercapture=grid.onscroll=cancelPress;', 'grid.onpointercancel=grid.onlostpointercapture=cancelPress;grid.onscroll=()=>{cancelPress();follow()};')
rep("grid.style.gridTemplateColumns=cols?'repeat('+cols+',minmax(0,1fr))':'';grid.scrollTop=0", "if(cols)grid.style.setProperty('--cols','repeat('+cols+',minmax(0,1fr))');else grid.style.removeProperty('--cols');jump(active)")
rep('msgs.scrollTop=msgs.scrollHeight;tabs()}', 'msgs.scrollTop=msgs.scrollHeight;tabs();jump(active)}')
rep('if(panel.hidden)toggle();tabs();render();', 'if(panel.hidden)toggle();tabs();render();')
rep("const label=dest.value||newPack.value.trim();", "const label=dest.value||newPack.value.trim();")
rep("dest.add(new Option('＋ 新建贴纸包',''));newPack.value='';", "dest.add(new Option('＋ 新建贴纸包',''));if(packs.has(active))dest.value=active;newPack.value='';")
rep("if(!duplicate)arr.unshift(saving)","if(!duplicate)arr.push(saving)")
rep("new ResizeObserver(place).observe(screenEl);", "new ResizeObserver(()=>{place();if(!panel.hidden&&!search.value.trim())jump(active)}).observe(screenEl);")
Path('outputs/TieTie-v0.3.html').write_text(s,encoding='utf8')

