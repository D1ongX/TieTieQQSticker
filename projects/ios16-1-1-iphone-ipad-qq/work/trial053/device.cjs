process.env.PLAYWRIGHT_BROWSERS_PATH=process.env.PLAYWRIGHT_BROWSERS_PATH||__dirname+'/../browsers';
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),url=require('url'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch();
 try{
  const rows=[],pics={};
  for(const pack of fs.readdirSync('native/Examples')){
   for(const name of fs.readdirSync('native/Examples/'+pack)){
    const id='s'+(rows.length+1),type=name.split('.').pop().replace('jpg','jpeg');
    rows.push({pack,name,id});pics[id]='data:image/'+type+';base64,'+fs.readFileSync('native/Examples/'+pack+'/'+name).toString('base64');
   }
  }
  for(const [width,height] of [[393,759],[1194,790],[834,1150],[759,338]]){
   const p=await browser.newPage({viewport:{width,height},hasTouch:true});p.setDefaultTimeout(3500);
   const errors=[];p.on('pageerror',e=>errors.push(e.message));
   await p.addInitScript(({rows,pics})=>{
    window.actions=[];
    window.webkit={messageHandlers:{library:{postMessage(msg){
     if(msg==='scan')window.readLibrary(btoa(unescape(encodeURIComponent(JSON.stringify({rows,recent:sessionStorage.recent||'[]'})))));
     else if(typeof msg==='string')sessionStorage.recent=msg;
     else window.actions.push(msg);
    }}}};
    const desc=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');
    Object.defineProperty(HTMLImageElement.prototype,'src',{get:desc.get,set(v){if(v.startsWith('tietie://image/s'))v=pics[v.split('/').pop()];desc.set.call(this,v)}});
   },{rows,pics});
   await p.goto(url.pathToFileURL(path.resolve('native/Trial.html')).href);
   assert.equal(await p.locator('#grid button').count(),40);
   await p.screenshot({path:'start'+width+'.png'});
   const pos=await p.locator('#composer').boundingBox();await p.tap('#sticker');
   assert.deepEqual(await p.locator('#composer').boundingBox(),pos);
   const t=p.locator('#grid section[data-pack="00 传图测试"] button');
   await t.first().scrollIntoViewIfNeeded();await p.waitForTimeout(180);
   assert(await t.evaluateAll(list=>list.length===4&&list.every(x=>x.firstElementChild.naturalWidth===256)));
   await p.screenshot({path:'trial'+width+'.png'});
   const history=()=>p.evaluate(()=>recent.map(x=>x.name));
   const respond=status=>p.evaluate(status=>transferResult(actions.at(-1).id,status),status);
   const calls=()=>p.evaluate(()=>actions);
   await t.nth(1).hover();await p.mouse.down();await p.waitForTimeout(470);assert(await p.isVisible('#preview'));await p.mouse.up();
   assert.deepEqual(await calls(),[]);assert.deepEqual(await history(),[]);
   await t.first().tap();assert.deepEqual(await calls(),[{id:'s1',action:'copy'}]);
   await respond('copied');assert.deepEqual(await history(),[rows[0].name]);
   await t.nth(1).tap();await respond('missing');assert.deepEqual(await history(),[rows[0].name]);
   await p.tap('[data-mode=share]');await t.nth(1).tap();assert.deepEqual((await calls()).at(-1),{id:'s2',action:'share'});
   await respond('cancelled');assert.deepEqual(await history(),[rows[0].name]);
   await t.nth(1).tap();await respond('completed');assert.deepEqual(await history(),[rows[1].name,rows[0].name]);
   await p.tap('[data-mode=demo]');await t.first().tap();assert.equal(await p.locator('.sent').count(),1);assert.equal((await calls()).length,4);
   await p.tap('#pick');await p.reload();await p.tap('#sticker');assert.deepEqual(await history(),[rows[0].name,rows[1].name]);
   assert.equal(await p.locator('#grid button').count(),42);
   assert.equal(await p.locator('#draft button[aria-pressed=true]').getAttribute('data-mode'),'copy');
   await p.locator('#query').fill('gif');assert.equal(await p.locator('#grid button').count(),1);
   await p.locator('#grid button').first().tap();await respond('copied');assert.deepEqual(await history(),[rows[1].name,rows[0].name]);
   assert.deepEqual(errors,[]);console.log(width,height,'ok');await p.close();
  }
 }finally{await browser.close()}
})();
