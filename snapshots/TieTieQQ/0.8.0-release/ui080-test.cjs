const fs=require('fs'),assert=require('node:assert/strict'),pw=require('playwright');
process.chdir(__dirname);
const html=fs.readFileSync('Panel.html','utf8'), engine=process.argv[2]||'webkit';
const pictures=JSON.parse(fs.readFileSync('samples.json','utf8')).map(row=>fs.readFileSync('fixtures/'+row.pack+'/'+row.name).toString('base64'));
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function run(){
 const browser=await pw[engine].launch(),errors=[];
 try{for(const [width,height] of [[322,436],[410,516],[246,191]]){
  const page=await browser.newPage({viewport:{width,height},colorScheme:'light',hasTouch:true,isMobile:true});page.setDefaultTimeout(4200);
  page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)});
  page.on('request',r=>{if(!/^(data|blob):/.test(r.url()))errors.push(r.url())});
  const point=async loc=>{const b=await loc.boundingBox();assert(b);return {x:b.x+b.width/2,y:b.y+b.height/2}};
  const tap=sel=>page.locator(sel).first().tap(),shot=x=>page.screenshot({path:engine+'-080-'+x+'-'+width+'.png'});
  const tile=i=>page.locator('#orderList .sortTile[data-index="'+i+'"]');
  const input=await gesture(page,engine==='chromium');
  try{
   await page.evaluate(pics=>{
    window.requests=[];window.sendToPage=p=>ttReceive(btoa(unescape(encodeURIComponent(JSON.stringify(p)))),p.chunk||'');
    window.showLibrary=(settings='',count=48,items=19)=>{
     const rows=[];for(let j=0;j<count;j++)for(let i=0;i<items;i++)rows.push({pack:'贴纸包'+String(j).padStart(2,'0'),name:'贴纸'+i+'.png',id:'p'+j+'_'+i});
     sendToPage({kind:'index',rows,settings,cols:'0',recent:'[]'})
    };
    window.webkit={messageHandlers:{library:{postMessage(m){requests.push(m);queueMicrotask(()=>{
     if(m.action==='scan')showLibrary();
     if(m.action==='image'){
      const [p,i]=m.id.slice(1).split('_').map(Number),k=(p+i)%4,chunk=pics[k];
      sendToPage({kind:'image',id:m.id,ticket:m.ticket,offset:0,length:atob(chunk).length,chunk,format:['png','gif','jpeg','webp'][k]})
     }
     if(m.action==='logs')sendToPage({kind:'logs',records:[],errors:[]});
     if(m.action==='about')sendToPage({kind:'about',machine:'iPhone15,2',system:'iOS',os:'16.4.1',version:'9.1.25',build:'9.1.25.607'});
    })}}}};
   },pictures);
   await page.setContent(html);await page.waitForFunction(()=>options&&packs.size===48);
   assert.equal(await page.locator('select,input[type=color],option').count(),0);
   await tap('#cols');await shot('cols');await tap('#choiceList [data-value="4"]');
   assert(await page.evaluate(()=>$('cols').value==='4'&&$('choiceView').hidden));
   await tap('#gear');await tap('[data-page=items]');await tap('#selectPack');await shot('chooser');
   for(const i of [1,2,47,5,1,2,0]){
    const name='贴纸包'+String(i).padStart(2,'0');await tap('#choiceList [data-value="'+name+'"]');
    assert(await page.evaluate(n=>editPack===n&&!sheet.hidden&&$('choiceView').hidden&&pageName==='items'&&$('packLabel').textContent===n,name));
    await tap('#selectPack')
   }
   await tap('#choiceClose');assert.equal(await page.evaluate(()=>choiceOwner),null);
   await tap('#switchLayout');await page.waitForSelector('.sortTile img');await shot('items');
   assert(await page.evaluate(()=>options.itemGrid&&!options.packGrid));
   if(height<220){await tap('#switchLayout');await tap('#save');await page.close();continue}
   await tile(1).tap();assert(await page.evaluate(()=>options.covers.get(editPack)==='贴纸1.png'));
   async function dragTileTo(from,to){
    const a=await point(tile(from)),b=await point(tile(to));await input.start(a);await page.waitForSelector('.sortGhost');
    await input.move(b);await page.waitForFunction(n=>drag?.to===n,to);
    await input.end(b);await page.waitForFunction(()=>!drag&&!document.querySelector('.sortGhost,.sortGap'))
   }
   await dragTileTo(2,0);assert.deepEqual(await page.evaluate(()=>[editRows()[0].name,coverFor(editPack).name]),['贴纸2.png','贴纸1.png']);
   await tap('[data-page=packs]');assert.equal(await page.locator('.sortRow').count(),48);
   await tap('#switchLayout');await page.waitForSelector('.sortTile img');await delay(130);await shot('packs');
   assert.equal(await page.locator('.sortTile .info,.sortTile .rank,.sortTile .dragHandle').count(),0);
   await dragTileTo(0,6);assert.equal(await page.evaluate(()=>editRows()[6]),'贴纸包00');
   const saved=await page.evaluate(()=>requests.filter(m=>m.action==='settings').at(-1).value);
   const pos=await point(tile(0));await input.start(pos);await page.waitForSelector('.sortGhost');
   const r=await page.locator('#orderList').boundingBox();await input.move({x:pos.x,y:r.y+r.height-3});
   await page.waitForFunction(()=>orderList.scrollTop>50);await input.cancel();await delay(100);
   assert(await page.evaluate(()=>drag===null&&editRows()[6]==='贴纸包00'));
   await page.evaluate(()=>orderList.scrollTop=0);await delay(140);
   const start=await point(tile(8));await input.start(start);await input.move({x:start.x,y:start.y-84});await input.end({x:start.x,y:start.y-90});
   assert(await page.evaluate(()=>orderList.scrollTop>40&&!drag&&pageName==='packs'));
   await page.evaluate(()=>{stopCoast();orderList.scrollTop=0});await delay(110);
   await tile(6).tap();assert(await page.evaluate(()=>pageName==='items'&&editPack==='贴纸包00'&&options.itemGrid));
   await tap('#switchLayout');assert.equal(await page.locator('.sortRow .info').first().innerText(),'贴纸2.png');
   await page.evaluate(s=>showLibrary(s),saved);assert(await page.evaluate(()=>options.itemGrid&&options.packGrid&&[...packs.keys()][6]==='贴纸包00'&&packs.get('贴纸包00')[0].name==='贴纸2.png'));
   await tap('[data-page=style]');await tap('#openTheme');await tap('[data-scheme=dark]');await tap('#glass');
   await page.locator('#swatches button').nth(2).tap();await page.locator('#blurLevel').fill('72');await page.locator('#clearLevel').fill('37');
   await page.locator('#palette').tap({position:{x:139,y:26}});await delay(230);await shot('theme');
   const appearance=await page.evaluate(()=>requests.filter(a=>a.action==='appearance').at(-1));
   assert(appearance.glass&&appearance.clear===37&&appearance.blur===72&&appearance.dark,JSON.stringify(appearance));
   const pref=await page.evaluate(()=>requests.filter(a=>a.action==='settings').at(-1).value);
   assert.notEqual(JSON.parse(pref).theme.color,'#a955d4');await tap('#themeClose');
   await page.evaluate(()=>{$('appearance').scrollTop=$('appearance').scrollHeight});await delay(100);await shot('info');
   assert.deepEqual(await page.locator('#aboutSlot .dataRow b').allTextContents(),['16.4.1','iPhone 14 Pro · iPhone15,2','9.1.25.607']);
   await page.evaluate(()=>sendToPage({kind:'about',machine:'iPad99,2',system:'iPadOS',os:'18.6',version:'8.8.7',build:'161'}));
   assert.deepEqual(await page.locator('#aboutSlot .dataRow b').allTextContents(),['18.6','iPad99,2','8.8.7 (161)']);
   await tap('#aboutSlot .projectBtn');await tap('#openLogs');await page.waitForSelector('#logRows .deviceInfo');await tap('#logClose');await tap('#save');
   assert.equal(await page.evaluate(()=>requests.filter(a=>a.action==='project').length),1);
   assert.equal(await page.evaluate(()=>requests.filter(a=>['close','send','paste','copy','share','deletePack'].includes(a.action)).length),0);
   await page.evaluate(s=>showLibrary(s,1,10200),pref);await tap('#gear');await tap('[data-page=items]');await page.waitForSelector('.sortTile');
   assert(await page.evaluate(()=>options.theme.mode==='dark'&&options.theme.clear===37&&options.theme.blur===72&&options.theme.glass));
   await page.evaluate(()=>orderList.scrollTop=orderList.scrollHeight);await page.waitForSelector('.sortTile[data-index="10199"]');
   assert(await page.evaluate(()=>document.querySelectorAll('.sortTile').length<100));
   await tap('[data-page=style]');await tap('#openTheme');await tap('#themeReset');await page.emulateMedia({colorScheme:'dark'});
   await page.waitForFunction(()=>document.documentElement.dataset.mode==='dark'&&!options.theme.glass);await page.emulateMedia({colorScheme:'light'});
   await page.waitForFunction(()=>document.documentElement.dataset.mode==='light');await tap('#themeClose');await tap('#save');
   // Keep replies pending to model a slow directory, rotate with the inline sheet up,
   // and deliver the previous pack's page only after switching.
   await page.evaluate(()=>{
    window.delayedIndex={kind:'index',packs:[{name:'A',token:'v1'},{name:'B',token:'v2'}],settings:'{"packGrid":true,"itemGrid":true}',cols:'0',recent:'[]'};
    window.replyTo=(id,name)=>sendToPage({kind:'page',token:'v'+id,start:0,count:3,rows:[0,1,2].map(pos=>({pos,pack:name,name:'file'+pos+'.jpg',id:'p'+id+'_'+pos}))});
    sendToPage(delayedIndex)
   });
   await tap('#gear');await tap('[data-page=packs]');await page.waitForFunction(()=>requests.some(r=>r.action==='page'&&r.token==='v1'));
   await page.evaluate(()=>replyTo(1,'A'));await page.waitForSelector('#orderList [data-pack="A"] img');
   await tap('[data-page=items]');await tap('#selectPack');await page.setViewportSize({width:410,height:268});
   await tap('#choiceList [data-value="B"]');await page.waitForFunction(()=>editPack==='B'&&catalog.get('B').loading.size===1);
   await tap('#selectPack');await tap('#choiceList [data-value="A"]');await page.evaluate(()=>replyTo(2,'B'));
   assert(await page.evaluate(()=>pageName==='items'&&editPack==='A'&&editRows().length===3&&document.querySelector('.sortTile').entry.pack==='A'));
   await tap('#selectPack');await page.evaluate(()=>sendToPage({...delayedIndex,packs:[{name:'C',token:'v3'}]}));
   assert(await page.evaluate(()=>!sheet.hidden&&!sheet.inert&&$('choiceView').hidden&&editPack==='C'));
   await page.evaluate(()=>replyTo(3,'C'));await page.waitForSelector('.sortTile img');await tap('#save');
   assert(await page.evaluate(()=>!requests.some(a=>['close','send','share','paste','copy','deletePack'].includes(a.action))));
   console.log(engine,width,'PASS orientation change, slow pack switch, late page, new library and stale picker cleanup.');

   console.log(engine,width,'PASS internal choices, pack + item tile drag/scroll/cancel/cover, 10200 items, theme, about and no accidental action.');await page.close()
  }catch(e){console.error(await page.evaluate(()=>({pageName,editPack,drag:drag?.to,scroll:orderList.scrollTop,requests:requests.slice(-6).map(x=>x.action),choice:choiceOwner?.id})).catch(()=>null));await shot('failed');throw e}
 }assert.deepEqual(errors,[]);console.log(engine,'PASS 0.8.0')}
 finally{await browser.close()}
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
