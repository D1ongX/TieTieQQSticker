const fs=require('fs'),path=require('path'),url=require('url'),assert=require('node:assert/strict');
process.env.PLAYWRIGHT_BROWSERS_PATH=path.resolve(__dirname,'../browsers');
const {chromium}=require('playwright');
const rows=require('./cases.json'),imgs=rows.map(r=>'data:'+r.mime+';base64,'+fs.readFileSync(path.join(__dirname,'cases/Documents/101/CustomFace/贴贴',r.pack,r.name)).toString('base64'));
(async()=>{const b=await chromium.launch();try{
 for(const [width,height] of [[322,346],[410,514],[245,197]]){
 const p=await b.newPage({viewport:{width,height},hasTouch:true});p.setDefaultTimeout(2800);const errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('request',req=>{if(req.url().startsWith('http'))errors.push('network')});
 await p.addInitScript(imgs=>{window.calls=[];window.webkit={messageHandlers:{tie:{postMessage:id=>calls.push(id)}}};const d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{get:d.get,set(v){if(v.startsWith('tietie://image/'))v=imgs[+v.split('/').pop().slice(1)%4];d.set.call(this,v)}})},imgs);
 await p.goto(url.pathToFileURL(path.resolve(__dirname,'TieTieKit/Sources/TieTieKit/Panel.html')).href);
 await p.evaluate(rows=>loadIndex(rows,[],''),rows);
 assert.deepEqual(await p.locator('#tabs button').evaluateAll(bs=>bs.map(b=>b.title)),['最近使用','01 猫猫','02 狗狗']);
 const t=p.locator('#grid section[data-pack="01 猫猫"] button').nth(1),cats=p.locator('#grid section[data-pack="01 猫猫"] button').first();
 await t.scrollIntoViewIfNeeded();await p.waitForTimeout(100);await p.waitForFunction(()=>[...document.querySelectorAll('#grid img')].every(im=>im.naturalWidth===256));
 const pos=await t.boundingBox();const point={x:pos.x+pos.width/2,y:pos.y+pos.height/2};
 const sess=await p.context().newCDPSession(p);
 const touch=(type,points)=>sess.send('Input.dispatchTouchEvent',{type,touchPoints:points});
 await touch('touchStart',[point]);await p.waitForTimeout(475);assert(await p.isVisible('#preview'));assert.equal(await p.locator('#preview img').getAttribute('src'),imgs[1]);await touch('touchEnd',[]);await p.waitForTimeout(90);assert(!await p.isVisible('#preview'));assert.deepEqual(await p.evaluate(()=>calls),[]);
 await touch('touchStart',[point]);await touch('touchCancel',[]);await p.waitForTimeout(40);assert.deepEqual(await p.evaluate(()=>calls),[]);
 await touch('touchStart',[point]);await touch('touchMove',[{x:point.x+23,y:point.y-2}]);await touch('touchEnd',[]);await p.waitForTimeout(40);assert.deepEqual(await p.evaluate(()=>calls),[]);
 await t.tap();assert.deepEqual(await p.evaluate(()=>calls),['t1']);assert.equal(await p.evaluate(()=>recent.length),0);await p.evaluate(()=>result('t1',false));assert.equal(await p.evaluate(()=>recent.length),0);
 await t.tap();await t.tap();assert.deepEqual(await p.evaluate(()=>calls),['t1','t1','t1']);await p.evaluate(()=>{result('t1',true);result('t1',true)});assert.deepEqual(await p.evaluate(()=>recent.map(i=>i.id)),['t1']);
 await cats.tap();assert.equal(await p.evaluate(()=>calls.at(-1)),'t0');await p.evaluate(()=>result('t0',true));assert.deepEqual(await p.evaluate(()=>recent.map(i=>i.id)),['t0','t1']);
 await p.fill('#query','狗狗');assert.equal(await p.locator('#grid button').count(),2);await p.fill('#query','10.gif');assert.equal(await p.locator('#grid button').count(),1);await p.fill('#query','');
 await p.click('#pick');assert.equal(await p.evaluate(()=>calls.at(-1)),'reload');
 await p.evaluate(rows=>{window.previous=byID.get('t0');loadIndex(rows,['t1','t1','badid'],'');send(window.previous);result('stale-id',true)},rows);
 assert.equal(await p.evaluate(()=>calls.at(-1)),'reload');assert.deepEqual(await p.evaluate(()=>recent.map(i=>i.id)),['t1']);
 let stress=await p.evaluate(rows=>{const items=Array.from({length:1000},(_,i)=>({...rows[i%4],id:'x'+i,pack:'包'+Math.floor(i/50)}));const t=performance.now();loadIndex(items,items.slice(0,55).map(i=>i.id),'');return {tabs:tabBar.children.length,rec:recent.length,tiles:grid.querySelectorAll('button').length,ms:Math.round(performance.now()-t)}},rows);
 assert.equal(stress.tabs,21);assert.equal(stress.rec,40);assert.equal(stress.tiles,1040);
 await p.evaluate(()=>loadIndex([],[],''));assert.equal(await p.locator('#tabs button').count(),1);assert((await p.textContent('#grid')).includes('CustomFace/贴贴/分类名/'));assert.deepEqual(errors,[]);console.log('PASS',width,height,stress);await p.close();
 }
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
