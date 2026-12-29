const modes=$('modes'),sheet=$('settings'),orderList=$('orderList');
const modeNames={send:'直接发送',paste:'粘到 QQ',copy:'复制原图',share:'系统分享'},actions=Object.keys(modeNames);
let options,editPack='',pageName='style',moving=null;
function decodeOptions(text){
 let v;try{v=JSON.parse(text)}catch{}if(!v||typeof v!=='object')v={};
 const map=x=>new Map(Array.isArray(x)?x.filter(p=>Array.isArray(p)&&typeof p[0]==='string'):[]);
 return {titles:v.titles!==false,names:v.names===true,fixed:v.fixed!==false,
  show:actions.filter(k=>!Array.isArray(v.show)||v.show.includes(k)),
  packs:Array.isArray(v.packs)?v.packs:[],items:map(v.items),covers:map(v.covers)}
}
function persist(){
 const value=JSON.stringify({...options,items:[...options.items],covers:[...options.covers]});
 try{post('settings',{value})}catch{toast('设置未保存，请重试')}
}
function reorder(list,order,key){
 if(!Array.isArray(order)||!order.length)return;
 const rank=new Map(order.map((name,i)=>[name,i]));
 list.sort((a,b)=>(rank.get(key(a))??Infinity)-(rank.get(key(b))??Infinity))
}
function applyOrder(){
 const all=[...packs];reorder(all,options.packs,e=>e[0]);packs.clear();
 for(const [name,list] of all){reorder(list,options.items.get(name),r=>r.name);packs.set(name,list)}
}
function coverFor(pack){const list=packs.get(pack);return list.find(r=>r.name===options.covers.get(pack))||list[0]}
function applyLook(reset=false){
 grid.classList.toggle('noTitles',!options.titles);tabs.classList.toggle('named',options.names);
 for(const b of modes.children)b.hidden=!options.show.includes(b.dataset.mode);
 modes.hidden=!options.show.length;
 if(reset||!options.show.includes(mode))setMode(options.show[0]||'send',false);
 if(options.fixed)grid.before(modes)
}
function reflect(){
 for(const id of ['titles','names','fixed'])$(id).checked=options[id];
 for(const b of sheet.querySelectorAll('[data-show]'))b.setAttribute('aria-pressed',String(options.show.includes(b.dataset.show)));
 $('shown').textContent=options.show.length+' / 4';
 $('modeHelp').textContent=(!options.show.length?'全部隐藏时，点贴纸直接发送。':('新打开面板时默认「'+modeNames[options.show[0]]+'」。'+(options.fixed?'':'操作栏随列表滚动。')))+'直接发送不再弹窗，长按只预览。'
}
for(const id of ['titles','names','fixed'])$(id).onchange=()=>{options[id]=$(id).checked;persist();reflect()};
function showActions(next){options.show=actions.filter(k=>next.includes(k));persist();reflect()}
for(const b of sheet.querySelectorAll('[data-show]'))b.onclick=()=>{const k=b.dataset.show;showActions(options.show.includes(k)?options.show.filter(x=>x!==k):[...options.show,k])};
$('hideAll').onclick=()=>showActions([]);$('showAll').onclick=()=>showActions(actions);
const listWatch=new IntersectionObserver(visibility,{root:orderList,rootMargin:'48px 0px'});
function cleanList(){listWatch.disconnect();for(const b of orderList.querySelectorAll('.thumb'))release(b);orderList.replaceChildren();trim()}
function editButton(text,cls,title,fn){const b=el('button',cls,text);b.setAttribute('aria-label',title);b.onclick=fn;return b}
function pickOptions(){
 const select=$('selectPack');select.replaceChildren();
 for(const pack of packs.keys()){const o=el('option','',pack);o.value=pack;select.append(o)}
 select.value=editPack
}
function editRows(){return pageName==='packs'?[...packs.keys()]:packs.get(editPack)||[]}
function moveRow(from,to){
 const list=editRows();if(to<0||to>=list.length||from===to)return;
 list.splice(to,0,list.splice(from,1)[0]);
 if(pageName==='packs'){
  options.packs=list;applyOrder();pickOptions()
 }else options.items.set(editPack,list.map(item=>item.name));
 persist();drawOrder(to)
}
function closeMove(){moving=null;$('newRank').blur();$('position').hidden=true}
function openMove(i,name){
 moving=i;$('positionTitle').textContent='移动「'+name+'」';$('newRank').value=String(i+1);
 $('position').hidden=false;$('newRank').focus();$('newRank').select()
}
function submitMove(first=false){
 const i=moving,n=first?1:Number($('newRank').value),count=editRows().length;
 if(!Number.isInteger(n)||n<1||n>count){toast('请输入 1 至 '+count+' 的序号');return}
 closeMove();if(i!=null)moveRow(i,n-1)
}
$('abortMove').onclick=closeMove;$('firstRank').onclick=()=>submitMove(true);$('applyMove').onclick=()=>submitMove();
$('newRank').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();submitMove()}};
function setCover(item){
 if(item)options.covers.set(editPack,item.name);else options.covers.delete(editPack);
 persist();markCover()
}
function markCover(){
 if(!packs.has(editPack))return;
 const cover=coverFor(editPack),manual=options.covers.get(editPack)===cover.name;
 $('autoCover').disabled=!manual;$('autoCover').textContent=manual?'跟随首图':'已跟随首图';
 for(const b of orderList.querySelectorAll('.coverPick')){
  const selected=b.targetItem===cover;b.textContent=selected?'封面':'设封面';b.setAttribute('aria-pressed',String(selected))
 }
}
function drawOrder(focusIndex){
 const isPack=pageName==='packs',rows=editRows(),y=orderList.scrollTop;
 cleanList();$('packPick').hidden=isPack||!packs.size;
 $('sortHelp').textContent=isPack?'点序号可跳位，点包名可整理贴纸。':'点序号跳位，点「设封面」更换底栏预览。';
 if(!rows.length){orderList.append(el('div','empty','请先导入表情包'));return}
 const frag=document.createDocumentFragment();
 rows.forEach((entry,i)=>{
  const name=isPack?entry:entry.name,item=isPack?coverFor(entry):entry,row=el('div','sortRow');
  const rank=editButton(i+1,'rank','移动 '+name,()=>openMove(i,name));
  const thumb=el('span','thumb');thumb.item=item;thumb.cover=true;if(!item.views)item.views=new Set();listWatch.observe(thumb);
  const info=editButton(name,'info',isPack?'整理 '+name:name,()=>{if(isPack){editPack=entry;showPage('items')}else openMove(i,name)});
  if(isPack)info.append(el('small','',packs.get(entry).length+' 张 · 贴纸与封面 ›'));
  row.append(rank,thumb,info);
  if(!isPack){const set=editButton('设封面','coverPick','用 '+name+' 作封面',()=>setCover(item));set.targetItem=item;row.append(set)}
  const up=editButton('↑','step','上移 '+name,()=>moveRow(i,i-1)),down=editButton('↓','step','下移 '+name,()=>moveRow(i,i+1));
  up.disabled=i===0;down.disabled=i===rows.length-1;row.append(up,down);frag.append(row)
 });
 orderList.append(frag);if(!isPack)markCover();
 if(focusIndex!=null){orderList.scrollTop=y;const row=orderList.children[focusIndex];
  if(row.offsetTop<y)orderList.scrollTop=row.offsetTop;
  else if(row.offsetTop+row.offsetHeight>y+orderList.clientHeight)orderList.scrollTop=row.offsetTop+row.offsetHeight-orderList.clientHeight
 }else orderList.scrollTop=0
}
function showPage(next){
 closeMove();pageName=next;
 for(const b of $('pages').children)b.setAttribute('aria-pressed',String(b.dataset.page===next));
 $('appearance').hidden=next!=='style';$('arrange').hidden=next==='style';
 if(next==='style'){cleanList();reflect()}else{if(!packs.has(editPack))editPack=packs.keys().next().value||'';pickOptions();drawOrder()}
}
$('selectPack').onchange=()=>{editPack=$('selectPack').value;drawOrder()};$('autoCover').onclick=()=>setCover(null);
for(const b of $('pages').children)b.onclick=()=>showPage(b.dataset.page);
function openSettings(){
 if(pending||!options)return;cancel();query.blur();$('path').blur();$('menu').hidden=true;$('note').hidden=true;sheet.hidden=false;
 editPack=packs.has(active)?active:packs.keys().next().value||'';showPage('style');$('appearance').scrollTop=0
}
function closeSettings(){closeMove();cleanList();sheet.hidden=true;applyLook();buildTabs();render()}
$('gear').onclick=$('menuSettings').onclick=openSettings;$('save').onclick=closeSettings;
$('showPath').onclick=()=>{
 const open=$('pathBox').hidden;$('pathBox').hidden=$('pathHelp').hidden=!open;$('showPath').setAttribute('aria-expanded',String(open));
 if(open){$('path').focus();$('path').scrollIntoView({block:'center'})}else $('path').blur()
};
function takePath(){
 const value=$('path').value.trim();if(!value||value.includes('://')||value.split('/').includes('..')){toast('请填写有效的本机目录路径');return}
 $('path').blur();$('menu').hidden=true;post('path',{value})
}
$('path').onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();takePath()}};$('takePath').onclick=takePath;
