const fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
process.chdir(__dirname);
const rows=JSON.parse(fs.readFileSync('samples.json','utf8'));
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const html=fs.readFileSync('Panel.html','utf8'),lib=fs.readFileSync('TieTieQQ.dylib');
const call="ttReceive('%@','%@')",part=192*1024;
assert(lib.includes(Buffer.from(html+'\0'))&&lib.includes(Buffer.from(call+'\0')));
assert(html.includes('img-src data: blob:')&&!html.includes('tietie://'));
const samples=rows.map(r=>fs.readFileSync(path.join('fixtures',r.pack,r.name)));
const capture=JSON.parse(fs.readFileSync('wire.json','utf8'));
assert.equal(capture.sha256,require('node:crypto').createHash('sha256').update(lib).digest('hex'));
function unpack(code){
 const m=/^ttReceive\('([A-Za-z0-9+/=]+)','([A-Za-z0-9+/=]*)'\)$/.exec(code);assert(m);
 return [JSON.parse(Buffer.from(m[1],'base64')),m[1],m[2]]
}
const captured=unpack(capture.index),imported=unpack(capture.imported);
assert.deepEqual(captured[0].rows,rows.map(({id,name,pack})=>({id,name,pack})));
function wire(meta,bytes=Buffer.alloc(0)){
 return call.replace('%@',Buffer.from(JSON.stringify(meta)).toString('base64')).replace('%@',bytes.toString('base64'))
}
// Only the native side is simulated. Run the actual panel on about:blank,
// with the original CSP, standard HTML images and the compiled callback format.
async function connect(page,fixture,events){
 const ctl={files:new Map(),paused:new Set(),chunks:0,parts:new Map()};
 page.on('pageerror',e=>events.push(e.message));page.on('request',req=>{if(!/^(data|blob):/.test(req.url()))events.push(req.url())});
 const send=async p=>{
  const {id,ticket}=p;
  assert.deepEqual(Object.keys(p).sort(),['action','id','ticket']);assert.match(id,/^p\d+_\d+$/);assert(Number.isInteger(ticket));
  if(ctl.paused.has(id))return;
  if(capture.images[id]&&!ctl.files.has(id)){
   for(const script of capture.images[id]){
    // Intersection order determines tickets. Rebind this counter alone and
    // replay the binary's callback with its exact payload and metadata.
    const [header,old]=unpack(script);assert.equal(header.id,id);header.ticket=ticket;
    const actual=script.replace(old,Buffer.from(JSON.stringify(header)).toString('base64'));
    ctl.parts.set(id,(ctl.parts.get(id)||0)+1);
    if(!await page.evaluate(actual))break
   }
   return
  }
  const src=ctl.files.get(id)||{format:'png',bytes:samples[0]},meta={kind:'image',id,ticket};
  if(src.error){await page.evaluate(wire({...meta,error:src.error}));return}
  const length=src.bytes.length;
  for(let offset=0;offset<length;offset+=part){
   const code=wire({...meta,offset:offset+(src.bump||0),format:offset?'':src.format,length},src.bytes.subarray(offset,offset+part));
   ctl.chunks++;
   if(!await page.evaluate(code))break
  }
 };
 await page.exposeFunction('nativeImage',p=>send(p).catch(e=>{if(!page.isClosed()&&!String(e).includes('has been closed'))events.push(String(e))}));
 await page.evaluate(({rows,index})=>{
  window.ev=[];window.maxParallel=0;window.emit=p=>ttReceive(btoa(unescape(encodeURIComponent(JSON.stringify(p)))),'');
  window.idx=(r=rows,recent='[]',settings='')=>emit({kind:'index',rows:r,cols:'0',recent,settings});
  window.webkit={messageHandlers:{library:{postMessage(p){
   ev.push(p);if(p.action==='scan')queueMicrotask(()=>ttReceive(index,''));
   if(p.action==='image'){window.maxParallel=Math.max(window.maxParallel,loads.size);void nativeImage(p)}
  }}}};
 },{rows:fixture,index:captured[1]});
 await page.setContent(html);
 await page.waitForSelector('#tabs button');
 await page.waitForFunction(()=>[...document.querySelectorAll('#tabs button')].slice(1).every(b=>b.ready)&&[...document.querySelectorAll('.tiles button')].slice(0,4).every(b=>b.ready&&b.firstChild.naturalWidth>0));
 return ctl
}
async function replay(page,ctl,engine){
 const ready=()=>page.waitForFunction(()=>!loads.size&&!waiting.size&&[...grid.querySelectorAll('.tiles button')].every(b=>!b.item.views.has(b)||b.ready));
 const clickTab=async k=>{await page.locator('#tabs button').nth(k).tap();await page.waitForFunction(k=>active===tabs.children[k].dataset.pack,k);await sleep(65);await ready()};
 const verifyVisible=async()=>page.evaluate(()=>{
  const {top,bottom}=grid.getBoundingClientRect();
  return [...grid.querySelectorAll('.tiles button')].filter(b=>{const r=b.getBoundingClientRect();return r.top<bottom&&r.bottom>top}).map(b=>{
   if(!b.ready||!b.firstChild.naturalWidth)throw Error('Tile did not decode '+b.item.id);return b.item.id
  })
 });
 const decoded=new Set();
 for(let k=1;k<=1;k++){
  await clickTab(k);for(const id of await verifyVisible())decoded.add(id)
 }
 assert.equal(decoded.size,4);assert.equal(await page.evaluate(()=>failed.size),0);
 assert.equal(await page.evaluate(()=>ev.filter(x=>x.action==='image').length),4);
 await page.locator('#add').tap();await page.locator('#folder').tap();
 await page.evaluate(capture.imported);
 await page.waitForFunction(()=>byID.size===9&&tabs.children.length===3);
 const group=imported[0].rows.at(-1).pack;
 const i=await page.evaluate(group=>[...tabs.children].findIndex(t=>t.dataset.pack===group),group);assert(i>0);
 await clickTab(i);
 await page.waitForFunction(group=>[...section(group).querySelectorAll('button')].every(b=>b.ready&&b.firstChild.naturalWidth>0),group);
 const check=await page.evaluate(group=>[...section(group).querySelectorAll('button')].map(b=>[b.item.id,b.firstChild.naturalWidth,b.firstChild.src.split(':')[0]]),group);
 assert.deepEqual(check.map(x=>x[1]),[256,256,256,256,480]);assert.equal(check[4][2],'blob');assert.equal(ctl.parts.get('p2_8'),3);
 assert.equal(await page.evaluate(()=>[...tabs.children].slice(1).every(b=>b.ready&&b.firstChild.naturalWidth>0)),true);
 await page.evaluate(()=>$('note').hidden=true);await page.screenshot({path:engine+'-imported.png'});
 const child=page.locator('section .tiles button').filter({has:page.locator('img[src^="blob:"]')}).first();
 const rect=await child.boundingBox();await page.mouse.move(rect.x+rect.width/2,rect.y+rect.height/2);await page.mouse.down();
 await page.waitForFunction(()=>!preview.hidden&&preview.querySelector('img').naturalWidth===480);await page.mouse.up();
 assert.equal(await page.evaluate(()=>ev.some(x=>x.action==='send')),false);
 console.log('ARM64 replay: decoded 4 bundled and 5 imported pictures, covers, UTF-8, 3-part PNG and hold preview.');
 const native=(id,code)=>ctl.files.set(id,{error:code});
 const list=Array.from({length:8},(_,j)=>({pack:'错误测试',id:'p80_'+j,name:j+'.png'}));
 for(let k=0;k<6;k++)native(list[k].id,unpack(capture.errors['E0'+(k+1)])[0].error);
 ctl.files.set('p80_6',{format:'png',bytes:samples[0],bump:1});ctl.files.set('p80_7',{format:'png',bytes:samples[0].subarray(0,20)});
 await page.evaluate(list=>idx(list),list);await page.waitForFunction(()=>failed.size===8&&grid.querySelectorAll('.broken').length===8);
 assert.deepEqual(await page.evaluate(()=>[...grid.querySelectorAll('.broken')].map(x=>x.textContent.slice(0,3))),['E01','E02','E03','E04','E05','E06','E07','E08']);
 await page.locator('#add').tap();assert.match(await page.locator('#diagnostic').innerText(),/8 张未显示/);await page.locator('#done').tap();
 ctl.files.delete('p80_0');await page.locator('.tiles button').first().tap();
 await page.waitForFunction(()=>grid.querySelector('.tiles button').ready&&tabs.children[1].ready);
 assert.equal(await page.evaluate(()=>failed.size===7&&!ev.some(x=>x.action==='send')),true);
 ctl.paused.add('p81_0');await page.evaluate(()=>idx([{pack:'等待',name:'a.png',id:'p81_0'}]));
 await page.waitForFunction(()=>loads.has('p81_0'));const old=await page.evaluate(()=>loads.get('p81_0').ticket);
 await page.locator('#add').tap();await page.locator('#reload').tap();await page.waitForFunction(()=>byID.size===4&&grid.querySelector('.tiles button').ready);
 assert.equal(await page.evaluate(wire({kind:'image',id:'p81_0',ticket:old,error:'E05'})),false);
 assert.equal(await page.evaluate(()=>failed.size),0);
 ctl.paused.add('p82_0');await page.evaluate(()=>idx([{pack:'超时',name:'a.png',id:'p82_0'}]));
 await page.waitForFunction(()=>failed.get(byID.get('p82_0'))==='E09',null,{timeout:18000});
 ctl.paused.delete('p82_0');await page.locator('.tiles button').first().tap();
 await page.waitForFunction(()=>grid.querySelector('.tiles button').ready&&tabs.children[1].ready&&!failed.size);
 assert(!await page.evaluate(()=>ev.some(e=>e.action==='send')));
 console.log('Faults: E01-E09, timeout, per-item retry repaired tile and cover, no sends, stale callback rejected on refresh.');
 await page.evaluate(()=>idx(Array.from({length:2400},(_,j)=>({pack:'大包',id:'p90_'+j,name:j+'.png'}))));
 await page.waitForFunction(()=>grid.querySelector('.tiles button')?.ready);await ready();
 const initial=await page.evaluate(()=>ev.filter(e=>e.id?.startsWith('p90_')).length);assert(initial<56&&initial>0);
 for(const ratio of [.2,.5,.9,1,0]){
  await page.evaluate(ratio=>grid.scrollTop=grid.scrollHeight*ratio,ratio);await sleep(80);await ready();await verifyVisible()
 }
 const stats=await page.evaluate(()=>[maxParallel,cache.size,grid.querySelectorAll('img').length,failed.size]);
 assert(stats[0]===2&&stats[1]<=64&&stats[2]<56&&stats[3]===0,JSON.stringify(stats));
 console.log('Large pack: 2400 indexed,',initial,'initial requests, at most 2 in flight,',stats[1],'cached after scrolling.');
}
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
async function point(locator){
 const r=await locator.boundingBox();assert(r);
 return {x:r.x+r.width/2,y:r.y+r.height/2}
}
const saveCount=page=>page.evaluate(()=>ev.filter(x=>x.action==='settings').length);
async function startHandle(page,input,from){
 const handle=page.locator('#orderList .dragHandle').nth(from),p=await point(handle);
 assert.equal(await handle.evaluate(b=>getComputedStyle(b).touchAction),'none');
 await input.start(p);await page.waitForFunction(()=>drag?.id!=null&&!drag.ghost);
 return p
}
async function dragRows(page,input,from,to){
 const start=await point(page.locator('#orderList .dragHandle').nth(from));
 const end={x:start.x,y:(await point(page.locator('#orderList .sortRow').nth(to))).y};
 const before=await saveCount(page);
 await startHandle(page,input,from);await page.waitForSelector('.sortGhost');
 await input.move(end);await page.waitForFunction(to=>drag?.to===to,to);
 assert.equal(await saveCount(page),before);
 await input.end(end);await page.waitForFunction(()=>!drag);
 assert.equal(await saveCount(page),before+1);
 assert.equal(await page.locator('.sortGhost,.sortGap').count(),0);
}
async function settingsTest(page,engine,width){
 const tap=s=>page.locator(s).first().tap(),shot=what=>page.screenshot({path:engine+'-'+what+'-'+width+'.png'});
 await page.evaluate(capture.imported);await page.waitForFunction(()=>byID.size===9&&tabs.children[2].ready);
 await tap('#gear');await shot('settings');await tap('#titles');await tap('#names');await tap('#fixed');await tap('#hideAll');
 const input=await gesture(page,engine==='chromium');
 await tap('[data-page=packs]');assert.equal(await page.locator('.step').count(),0);
 await dragRows(page,input,1,0);assert.equal(await page.evaluate(()=>[...packs.keys()][0]),imported[0].rows[4].pack);
 await tap('.info');await tap('.sortRow:nth-child(2) .coverPick');await dragRows(page,input,2,0);
 await page.waitForFunction(()=>document.querySelector('.thumb')?.ready);await shot('order');
 await tap('#save');await page.waitForFunction(()=>tabs.children[1].ready&&grid.querySelector('.tiles button')?.ready);
 const saved=await page.evaluate(()=>ev.filter(x=>x.action==='settings').at(-1).value);
 const expected=imported[0].rows;assert.deepEqual(await page.evaluate(()=>[tabs.children[1].item.name,grid.querySelector('.tiles button').item.name,modes.hidden,mode,tabs.className,grid.className]),[expected[5].name,expected[6].name,true,'send','named','noTitles']);
 assert.equal(await page.evaluate(()=>ev.some(e=>e.action==='send')),false);
 await page.evaluate(({data,saved})=>emit({...data,settings:saved,rows:data.rows.map((r,k)=>({...r,id:'p51_'+k}))}),{data:imported[0],saved});
 await page.waitForFunction(()=>tabs.children[1].ready&&grid.querySelector('.tiles button')?.ready);
 assert.deepEqual(await page.evaluate(()=>[tabs.children[1].item.id,grid.querySelector('.tiles button').item.id,modes.hidden,mode]),['p51_5','p51_6',true,'send']);
 await tap('.tiles button');assert.deepEqual(await page.evaluate(()=>ev.filter(e=>e.action==='send')),[{action:'send',id:'p51_6'}]);
 await page.evaluate(()=>emit({kind:'result',id:'p51_6',status:'submitted'}));
 await tap('#add');await tap('#menuSettings');await tap('[data-show=copy]');await tap('[data-show=share]');await tap('#save');
 assert.deepEqual(await page.evaluate(()=>[mode,modes.parentElement===grid,[...modes.children].filter(b=>!b.hidden).length]),['copy',true,2]);
 await tap('#gear');await tap('#showAll');await tap('#fixed');await tap('[data-page=items]');await tap('#autoCover');await tap('#save');
 assert.equal(await page.evaluate(()=>modes.parentElement===document.body&&tabs.children[1].item.id==='p51_6'),true);
 await tap('#add');await tap('#showPath');await page.fill('#path','Documents/我的表情');await shot('path');await tap('#takePath');
 assert.equal(await page.evaluate(()=>ev.find(e=>e.action==='path').value),'Documents/我的表情');
 assert.equal(await page.evaluate(()=>MAX),20971520);
 console.log('Settings PASS: '+(engine==='chromium'?'touch':'pointer')+' drag persisted pack and sticker order, cover, labels, 0/2/4 modes, path, single tap send.');
}
async function longListTest(page,browser,engine,events,fixture){
 const input=await gesture(page,engine==='chromium'),tap=s=>page.locator(s).tap();
 const indexed=Array.from({length:48},(_,j)=>({pack:'长列表',name:j+'.png',id:'p80_'+j}));
 await page.evaluate(rows=>idx(rows),indexed);
 await tap('#gear');await tap('[data-page=items]');
 const count=await saveCount(page);
 // A quick tap and an early swipe on the handle have no effect.
 let p=await startHandle(page,input,0);await input.end(p);
 p=await startHandle(page,input,0);await input.move({x:p.x,y:p.y+26});
 await page.waitForFunction(()=>!drag);await input.end({x:p.x,y:p.y+26});
 assert.equal(await saveCount(page),count);
 // Cancel after changing the preview order.
 p=await startHandle(page,input,0);await page.waitForSelector('.sortGhost');
 await input.move({x:p.x,y:p.y+108});await page.waitForFunction(()=>drag?.to>=2);
 await input.cancel();await page.waitForFunction(()=>!drag);
 assert.equal(await saveCount(page),count);
 assert.equal(await page.locator('#orderList .info').first().innerText(),'0.png');
 // Holding the handle just inside the edge keeps scrolling.
 p=await startHandle(page,input,0);await page.waitForSelector('.sortGhost');
 const list=await page.locator('#orderList').boundingBox(),edge={x:p.x,y:list.y+list.height-8};
 await input.move(edge);await page.waitForFunction(()=>orderList.scrollTop>=620&&drag?.to>=12);
 await input.end(edge);await page.waitForFunction(()=>!drag);
 assert.equal(await saveCount(page),count+1);
 const saved=await page.evaluate(()=>ev.filter(x=>x.action==='settings').at(-1).value);
 const names=JSON.parse(saved).items[0][1],moved=names.indexOf('0.png');
 assert(moved>=12);assert.deepEqual(names.filter(n=>n!=='0.png'),indexed.slice(1).map(r=>r.name));
 assert(await page.evaluate(()=>!ev.some(x=>x.action==='send')));
 // Restore the saved order in a fresh panel and keep numeric positioning available.
 const fresh=await browser.newPage({viewport:{width:322,height:366},hasTouch:true,isMobile:true});
 try{
  await connect(fresh,fixture,events);
  await fresh.evaluate(({indexed,saved})=>idx(indexed,'[]',saved),{indexed,saved});
  assert.deepEqual(await fresh.evaluate(()=>packs.get('长列表').map(x=>x.name)),names);
  await fresh.locator('#gear').tap();await fresh.locator('[data-page=items]').tap();
  await fresh.locator('.sortRow').nth(moved).locator('.rank').tap();await fresh.locator('#firstRank').tap();
  assert.equal(await fresh.locator('#orderList .info').first().innerText(),'0.png');
 }finally{await fresh.close()}
 console.log('Long list: early release, swipe, cancellation, edge scroll, one save, fresh-panel restore and numeric positioning.');
}

async function hostDiagnosticsTest(page,engine){
 const emit=p=>page.evaluate(p=>window.emit(p),p),tap=s=>page.locator(s).first().tap();
 const sends=()=>page.evaluate(()=>ev.filter(e=>e.action==='send').length);
 await emit({kind:'host',fallback:true,canSend:false});
 assert(await page.locator('#hostStatus').isVisible());
 await tap('.tiles button');assert.equal(await sends(),0);
 await tap('[data-mode=paste]');await tap('.tiles button');
 assert.equal(await page.evaluate(()=>ev.filter(e=>e.action==='paste').length),0);
 await emit({kind:'host',fallback:false,canSend:false,canPaste:true});
 await tap('.tiles button');const pasted=await page.evaluate(()=>ev.filter(e=>e.action==='paste').at(-1));assert(pasted);
 await emit({kind:'result',id:pasted.id,status:'pasted'});
 await tap('[data-mode=copy]');await tap('.tiles button');
 const copied=await page.evaluate(()=>ev.filter(e=>e.action==='copy').at(-1));assert(copied);
 await emit({kind:'result',id:copied.id,status:'copied'});
 await tap('#hostStatus');assert.equal(await page.evaluate(()=>ev.at(-1).action),'diagnostics');
 await page.evaluate(capture.diagnostics);
 assert(await page.locator('#hostDiagnostics').isVisible());
 assert.match(await page.locator('#hostReport').innerText(),/"plugin":"0.7.3"|"plugin": "0.7.3"/);
 await page.evaluate(()=>$('note').hidden=true);await page.screenshot({path:engine+'-host-diagnostics.png'});
 await emit({kind:'diagnostics',text:'<img src=x onerror=alert(1)> 诊断文本'});
 assert.equal(await page.locator('#hostReport img').count(),0);
 await page.evaluate(()=>choose(byID.values().next().value));assert.equal(await sends(),0);
 for(const [id,action] of [['copyHostDiagnostics','copyDiagnostics'],['shareHostDiagnostics','shareDiagnostics'],['refreshHostDiagnostics','diagnostics']]){
  await tap('#'+id);assert.equal(await page.evaluate(()=>ev.at(-1).action),action)
 }
 await tap('#closeHostDiagnostics');assert(await page.locator('#hostDiagnostics').isHidden());
 await tap('#gear');await tap('#showHostDiagnostics');assert.equal(await page.evaluate(()=>ev.at(-1).action),'diagnostics');
 await page.evaluate(capture.diagnostics);await tap('#closeHostDiagnostics');
 await emit({kind:'host',fallback:true,canSend:true});
 await tap('[data-mode=send]');await tap('.tiles button');assert.equal(await sends(),1);
 const sent=await page.evaluate(()=>ev.filter(e=>e.action==='send').at(-1));
 await emit({kind:'result',id:sent.id,status:'submitted'});
 await emit({kind:'host',fallback:false,canSend:true});assert(await page.locator('#hostStatus').isHidden());
 console.log('Host diagnostics PASS: ARM64 report replay, unknown-chat send blocked, copy available, safe text rendering, copy/share/refresh actions, settings access, verified-chat send restored.');
}
async function main(){const engine=process.argv[2]==='webkit'?'webkit':'chromium';const browser=await require('playwright')[engine].launch();const events=[];console.log(engine,browser.version());
try{
 const fixture=rows.map(x=>({id:x.id,pack:x.pack,name:x.name}));
 const diagnosticsPage=await browser.newPage({viewport:{width:322,height:436},hasTouch:true,isMobile:true});
 await connect(diagnosticsPage,fixture,events);await hostDiagnosticsTest(diagnosticsPage,engine);await diagnosticsPage.close();
 for(const [width,height,theme] of [[322,436,'light'],[410,516,'dark'],[296,268,'light'],[246,191,'dark']]){
  const page=await browser.newPage({viewport:{width,height},colorScheme:theme,hasTouch:true,isMobile:true});page.setDefaultTimeout(8000);
  const ctl=await connect(page,fixture,events);
  await page.waitForFunction(()=>!loads.size&&!waiting.size&&Array.from(document.querySelectorAll('button.waiting')).every(b=>!b.item.views.has(b)));
  assert.equal(await page.evaluate(()=>ev.filter(p=>p.action==='image'&&p.id==='p1_0').length),1);
  assert.equal(await page.evaluate(()=>maxParallel),2);
  const ui=await page.evaluate(()=>({w:document.documentElement.scrollWidth,count:document.querySelectorAll('#grid button').length,tabs:document.querySelectorAll('#tabs button').length,g:grid.clientHeight,overflow:document.querySelector('header').scrollWidth>innerWidth||$('modes').scrollWidth>innerWidth}));
  assert.equal(ui.count,4);assert.equal(ui.tabs,2);assert.equal(ui.w,width);assert(!ui.overflow&&ui.g>30,JSON.stringify(ui));
  console.log(width,height,'grid',ui.g,'samples',ui.count);await page.screenshot({path:engine+'-main-'+width+'.png'});
  if(width===322||width===410){
   const uiPage=await browser.newPage({viewport:{width,height},colorScheme:theme,hasTouch:true,isMobile:true});uiPage.setDefaultTimeout(3500);
   await connect(uiPage,fixture,events);await settingsTest(uiPage,engine,width);await uiPage.close();
  }
  if(width===322){
   const dragPage=await browser.newPage({viewport:{width,height:366},hasTouch:true,isMobile:true});dragPage.setDefaultTimeout(5500);
   await connect(dragPage,fixture,events);await longListTest(dragPage,browser,engine,events,fixture);await dragPage.close();
   const extra=await browser.newPage({viewport:{width,height},hasTouch:true,isMobile:true});extra.setDefaultTimeout(9000);
   await replay(extra,await connect(extra,fixture,events),engine);await extra.close();
  }
  const tile=page.locator('#grid section:nth-child(2) .tiles button').nth(1);
  const calls=()=>page.evaluate(()=>ev.filter(e=>['send','paste','share','copy'].includes(e.action)));
  const answer=(status,id='p1_1')=>page.evaluate(({id,status})=>emit({kind:'result',status,id}),{id,status});
  if(height<220){await page.locator('#add').tap();await page.locator('#images').tap();await page.close();continue}
  let rect=await tile.boundingBox();const cx=rect.x+rect.width/2,cy=rect.y+rect.height/2;
  await page.mouse.move(cx,cy);await page.mouse.down();await sleep(465);assert(await page.locator('#preview').isVisible());
  const gif=await page.locator('#preview img').evaluate(i=>i.naturalWidth&&i.src);assert.equal(gif,'data:image/gif;base64,'+samples[1].toString('base64'));
  if(width===322){
   const frames=new Set();for(let k=0;k<4;k++){
    frames.add((await page.locator('#preview img').screenshot()).toString('base64'));await sleep(81)
   }
   assert(frames.size>1);console.log('GIF preview: multiple distinct rendered frames.')
  }
  await page.screenshot({path:engine+'-preview-'+width+'.png'});await page.mouse.up();assert(!(await page.locator('#preview').isVisible()));assert.equal((await calls()).length,0);
  await page.mouse.down();await page.mouse.move(cx,cy+22);await page.mouse.up();assert.equal((await calls()).length,0);
  await page.mouse.move(cx,cy);await page.mouse.down();await page.evaluate(()=>grid.dispatchEvent(new PointerEvent('pointercancel')));await page.mouse.up();assert.equal((await calls()).length,0);
  await tile.tap();await tile.tap();assert.deepEqual(await calls(),[{action:'send',id:'p1_1'}]);await answer('cancelled');
  assert.equal(await page.locator('#grid section:first-child .tiles button').count(),0);
  await tile.tap();await answer('unavailable');assert.equal(await page.locator('[aria-pressed=true][data-mode]').getAttribute('data-mode'),'send');
  await tile.tap();await answer('changed');assert.equal(await page.locator('#grid section:first-child .tiles button').count(),0);
  await page.locator('[data-mode=paste]').tap();
  await tile.tap();await answer('draft');assert.equal(await page.locator('#grid section:first-child .tiles button').count(),0);
  await page.locator('[data-mode=send]').tap();await tile.tap();await answer('submitted','p1_99');assert.equal(await page.locator('#grid section:first-child .tiles button').count(),0);
  await answer('submitted');await answer('submitted');assert.equal(await page.locator('#grid section:first-child .tiles button').count(),1);
  for(const [m,s] of [['copy','copied'],['paste','pasted'],['share','cancelled'],['share','completed']]){
    await page.locator('[data-mode='+m+']').tap();await tile.tap();assert.equal((await calls()).at(-1).action,m);await answer(s);
  }
  assert.equal(await page.locator('#grid section:first-child .tiles button').count(),1);
  await page.locator('#query').fill('跳跳');assert.equal(await page.locator('.tiles button').count(),1);await page.locator('#query').fill('无匹配ABC');assert(await page.locator('.empty').isVisible());await page.locator('#query').fill('');
  await page.locator('#tabs button').nth(1).tap();assert.equal(await page.locator('#tabs button[aria-pressed=true]').getAttribute('data-pack'),rows[0].pack);
  for(const count of [3,4,5,6,7,8]){await page.selectOption('#cols',''+count);assert.equal(await page.evaluate(()=>getComputedStyle(document.querySelector('.tiles')).gridTemplateColumns.split(' ').length),count)}
  await page.locator('#add').tap();await page.screenshot({path:engine+'-import-'+width+'.png'});await page.locator('#folder').tap();await page.locator('#add').tap();await page.locator('#images').tap();await page.locator('#add').tap();await page.locator('#reload').tap();
  assert.equal(await page.evaluate(()=>ev.filter(x=>['images','folder','scan'].includes(x.action)).length),4);
  await page.evaluate(()=>{
   const data=Array.from({length:51},(_,i)=>({pack:'包',name:(51-i)+'.png',id:'p5_'+i}));data.push({pack:'最近使用',name:'<i>名称</i>.gif',id:'p5_99'});idx(data);
   for(const i of byID.values()){choose(i);emit({kind:'result',status:'completed',id:i.id})}
  });
  assert.equal(await page.evaluate(()=>recent.length),40);assert.equal(await page.evaluate(()=>packs.get('包')[1].name),'2.png');assert.equal(await page.locator('#grid i').count(),0);
  assert.equal(await page.evaluate(()=>JSON.parse(ev.filter(x=>x.action==='recent').at(-1).value).length),40);
  await page.evaluate(()=>idx([]));assert(await page.locator('.empty button').isVisible());await page.locator('#exit').tap();assert.equal(await page.evaluate(()=>ev.at(-1).action),'close');await page.close();
 }
 assert.deepEqual(events,[]);console.log('PASS: tap/hold/cancel/pan, four actions, callback outcomes, stale IDs, 40 recents, pack tabs, 3-8 columns, search, UTF-8, imports, empty state, overflow. No external requests.');
}finally{await browser.close()}}
main().catch(e=>{console.error(e);process.exitCode=1});
