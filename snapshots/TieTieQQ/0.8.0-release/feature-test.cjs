const fs=require('fs'),assert=require('node:assert/strict'),pw=require('playwright');
const engine=process.argv[2]||'webkit',html=fs.readFileSync('Panel.html','utf8'),capture=JSON.parse(fs.readFileSync('wire.json','utf8'));
const decode=script=>JSON.parse(Buffer.from(script.split("'")[1],'base64'));
const x=decode(capture.imported);delete x.rows;
const file=fs.readFileSync('fixtures/00 传图测试/01 蓝色静图.png').toString('base64');
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function run(){
 const browser=await pw[engine].launch(),events=[];
 const p=await browser.newPage({viewport:{width:322,height:435},isMobile:true,hasTouch:true});
 p.setDefaultTimeout(4800);p.on('pageerror',e=>{events.push(e.message);console.log(e.message)});
 const tap=sel=>p.locator(sel).first().tap(),shot=name=>p.screenshot({path:engine+'-new-'+name+'.png'});
 try{
 await p.evaluate(({x,file})=>{
  window.requests=[];window.emit=(v,data='')=>ttReceive(btoa(unescape(encodeURIComponent(JSON.stringify(v)))),data);
  window.x=x;window.source=Object.fromEntries(x.fixturePages.map(f=>[f.token,f]));
  window.report={id:'record',bytes:1000000001,failed:73,pages:2,when:'2026-12-30 12:00:00 +0000',title:'导入 2601 张，失败 73 项，修正 7 个后缀'};
  window.webkit={messageHandlers:{library:{postMessage(a){requests.push(a);queueMicrotask(()=>{
   if(a.action==='scan')emit(x);
   if(a.action==='page'){
    if(source[a.token])emit(source[a.token]);else {
     const count=6019,pack='大包';const rows=[];
     for(let j=a.start;j<Math.min(a.start+128,count);j++)rows.push({id:'p77_'+j,pos:j,name:'贴纸'+j+'.png',pack});
     if(!a.start)for(const n of new Set(a.wants)){const j=Number(n.match(/\d+/)?.[0]);if(j>=128)rows.push({id:'p77_'+j,pos:j,name:n,pack})}
     emit({kind:'page',start:a.start,token:a.token,count,rows})
    }
   }
   if(a.action==='image')emit({kind:'image',id:a.id,ticket:a.ticket,format:'png',offset:0,length:atob(file).length},file);
   if(a.action==='logs'){
    if(a.id)emit({kind:'report',record:report,page:a.page,rows:Array.from({length:a.page?9:64},(_,i)=>({file:'文件夹/表情'+(a.page*64+i)+'.jpg',reason:'图片损坏或数据不完整'}))});
    else emit({kind:'logs',records:[report],errors:[{file:'坏图.png',reason:'E05 读取失败',when:report.when}]});
   }
  })}}}};
 },{x,file});await p.setContent(html);
 await p.waitForFunction(()=>byID.size===9&&[...tabs.children].slice(1).every(b=>b.ready));
 const input=await gesture(p,engine==='chromium');
 await tap('#gear');await tap('#openStorage');await p.fill('#storagePath','/no/absolute');await tap('#storageApply');assert((await p.locator('#storageError').innerText()).includes('相对路径'));
 await p.fill('#storagePath','Documents/表情/贴贴');await tap('#storageMove');await shot('storage');await tap('#storageApply');await tap('#promptNo');assert(!await p.evaluate(()=>requests.some(a=>a.action==='location')));
 await tap('#storageApply');await tap('#promptOK');assert.deepEqual(await p.evaluate(()=>requests.at(-1)),{action:'location',move:true,value:'Documents/表情/贴贴'});
 await p.evaluate(()=>{emit({kind:'locationResult',error:''});emit({...x,location:'表情/贴贴'})});
 assert.equal(await p.locator('#locationName').innerText(),'Documents/表情/贴贴');await tap('#openStorage');await tap('#storageReset');assert.equal(await p.locator('#storagePath').inputValue(),'贴贴');await tap('#storageClose');
 await tap('#openLogs');await shot('logs');await tap('#logRows button');await shot('report');await tap('#logNext');assert((await p.locator('#logRows').innerText()).includes('表情72.jpg'));await tap('#logPrev');await tap('#logBack');await tap('#logClose');
 await p.fill('#recentLimit','2');await tap('#save');await p.evaluate(()=>{for(const i of [...byID.values()].slice(0,4))remember(i)});assert.deepEqual(await p.evaluate(()=>[recent.length,JSON.parse(requests.filter(x=>x.action==='recent').at(-1).value).length]),[2,2]);
 await tap('#gear');await p.fill('#recentLimit','0');await tap('#save');await p.evaluate(()=>remember([...byID.values()][0]));assert.deepEqual(await p.evaluate(()=>[recent.length,!!section(''),tabs.children.length]),[0,false,2]);
 await tap('#gear');await tap('[data-page=packs]');
 await p.evaluate(()=>{window.trace=[];for(const k of ['pointerdown','pointermove','pointerup','gotpointercapture','lostpointercapture','pointercancel','click','scroll'])orderList.addEventListener(k,e=>trace.push([k,e.target.className||e.target.id,e.clientX,!!swipe,!!opened]),true)});
 const touchRemove=async()=>{
  const r=await p.locator('.opened .removePack').boundingBox();
  if(engine==='webkit'){await tap('.opened .removePack');return}
  const at={x:r.x+r.width/2,y:r.y+r.height/2};await input.start(at);await sleep(80);await input.end(at);
 };
 const slide=async()=>{
  const target=p.locator('#orderList .info').nth(1),r=await target.boundingBox();const a={x:r.x+r.width*.8,y:r.y+15},b={x:a.x-87,y:a.y};
  await input.start(a);await input.move({x:a.x-30,y:a.y+1});await input.move(b);await input.end(b);
  await p.waitForSelector('.opened .removePack',{timeout:700});await sleep(500)
 };
 await slide();await shot('delete');await touchRemove();await shot('delete-confirm');await tap('#promptNo');assert(!await p.evaluate(()=>requests.some(a=>a.action==='deletePack')));
 await slide();await touchRemove();await tap('#promptOK');const removed=await p.evaluate(()=>requests.at(-1));assert.equal(removed.action,'deletePack');assert.equal(removed.token,x.packs[1].token);assert.equal(removed.name,x.packs[1].name);
 await p.evaluate(()=>{emit({kind:'deleteResult',error:''});emit({...x,packs:x.packs.slice(0,1)})});await tap('#save');
 assert.equal(await p.evaluate(()=>packs.size),1);
 await p.evaluate(()=>emit({kind:'showReport',id:'record'}));assert(await p.locator('#logView').isVisible());await tap('#logClose');
 console.log(engine,'PASS real paged index replay, storage validation and migration confirmation, recent 2/0, report pages, swipe, cancel and delete.');
 await p.evaluate(()=>{requests.length=0;emit({kind:'index',packs:[{token:'b77_0',name:'大包'}],location:'贴贴',recent:'["大包/贴纸6000.png"]',settings:'{"covers":[["大包","贴纸6018.png"]]}'})});
 await p.waitForFunction(()=>recent.length===1&&tabs.children[1]?.ready&&grid.querySelector('button')?.ready);
 assert.deepEqual(await p.evaluate(()=>[byID.size,requests.filter(r=>r.action==='page').length,tabs.children[1].item.name,recent[0].name]),[130,1,'贴纸6018.png','贴纸6000.png']);
 await p.evaluate(()=>grid.scrollTop=grid.scrollHeight);await p.waitForFunction(()=>[...grid.querySelectorAll('button')].some(b=>b.item.name==='贴纸6017.png'&&b.ready));
 assert(await p.evaluate(()=>byID.size<400&&grid.querySelectorAll('button').length<80));await shot('end');
 await p.fill('#query','贴纸4567');await p.waitForFunction(()=>grid.querySelector('button')?.item?.name==='贴纸4567.png');await p.fill('#query','');
 await tap('#gear');await tap('[data-page=items]');await p.waitForSelector('.sortRow');assert(await p.evaluate(()=>orderList.children.length<40));
 await p.evaluate(()=>orderList.scrollTop=orderList.scrollHeight);await p.waitForFunction(()=>orderList.lastElementChild.querySelector('.info').textContent==='贴纸6018.png');
 await p.locator('.rank').last().tap();await tap('#firstRank');assert(await p.evaluate(()=>packs.get('大包')[0].name==='贴纸6018.png'));await tap('#save');
 await p.waitForFunction(()=>grid.querySelector('[data-pack="大包"] .tiles button')?.ready);assert(await p.evaluate(()=>grid.querySelector('[data-pack="大包"] .tiles button').item.name==='贴纸6018.png'));
 console.log(engine,'PASS 6019 stickers, 1 initial metadata page, custom cover and recent from end, scrolling, global search, virtual reorder moves last to first.');
 assert.deepEqual(events,[]);
 }catch(e){console.log(await p.evaluate(()=>({state:[pageName,active,byID.size,recent.length,orderList.children.length],trace:window.trace?.slice(-16),grid:grid.innerText.slice(0,90),req:requests.slice(-3).map(a=>a.action)})).catch(()=>null));await shot('failed');throw e}finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
async function gesture(page,touch){
 if(!touch)return {
  start:async ({x,y})=>{await page.mouse.move(x,y);await page.mouse.down()},
  move:async ({x,y})=>page.mouse.move(x,y),end:async ({x,y})=>{await page.mouse.move(x,y);await page.mouse.up()},
  cancel:async()=>{await page.evaluate(()=>orderList.dispatchEvent(new PointerEvent('pointercancel',{pointerId:drag.id})));await page.mouse.up()}
 };
 const session=await page.context().newCDPSession(page);
 const dispatch=(type,p)=>session.send('Input.dispatchTouchEvent',{type,touchPoints:p?[{x:Math.round(p.x),y:Math.round(p.y),id:1}]:[]});
 return {start:p=>dispatch('touchStart',p),move:p=>dispatch('touchMove',p),end:async p=>{await dispatch('touchMove',p);await dispatch('touchEnd')},cancel:()=>dispatch('touchCancel')};
}
