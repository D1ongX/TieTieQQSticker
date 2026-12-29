const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),url=require('url'),assert=require('node:assert/strict');
const rows=JSON.parse(fs.readFileSync('samples.json','utf8'));
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function main(){const engine=process.argv[2]==='webkit'?'webkit':'chromium';const browser=await require('playwright')[engine].launch();const events=[];console.log(engine,browser.version());
try{
 const fixture=rows.map(x=>({id:x.id,pack:x.pack,name:x.name}));
 for(const [width,height,theme] of [[322,436,'light'],[410,516,'dark'],[296,268,'light'],[246,191,'dark']]){
  const page=await browser.newPage({viewport:{width,height},colorScheme:theme,hasTouch:true,isMobile:true});page.setDefaultTimeout(3600);
  page.on('pageerror',e=>events.push(e.message));page.on('requestfailed',req=>events.push(req.url()));
  // Intercept only images. The compiled panel's JS and its native message shapes are unchanged.
  const pageURL='https://test.invalid/';
  await page.route('**/*',async route=>{
   const u=new URL(route.request().url());if(u.hostname!=='test.invalid')throw Error('unexpected request');
   if(u.pathname==='/')return route.fulfill({contentType:'text/html',body:fs.readFileSync('Panel.html','utf8').replace('img-src tietie:',"img-src 'self'")});
   const x=fixture.find(it=>it.id===u.pathname.slice(1))||fixture[0];return route.fulfill({path:path.resolve('fixtures',x.pack,x.name)});
  });
  await page.addInitScript(rows=>{
   window.ev=[];window.emit=p=>ttReceive(btoa(unescape(encodeURIComponent(JSON.stringify(p)))));
   window.idx=(r=rows,recent='[]')=>emit({kind:'index',rows:r,cols:'0',recent});
   window.webkit={messageHandlers:{library:{postMessage(p){ev.push(p);if(p.action==='scan')queueMicrotask(()=>idx())}}}};
   const desc=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');
   Object.defineProperty(HTMLImageElement.prototype,'src',{...desc,set(v){desc.set.call(this,v.replace('tietie://image/','/'))}});
  },fixture);
  await page.goto(pageURL);await page.waitForSelector('#tabs button');await page.waitForFunction(()=>[...document.querySelectorAll('.tiles img')].slice(0,4).every(i=>i.naturalWidth>0));
  const ui=await page.evaluate(()=>({w:document.documentElement.scrollWidth,count:document.querySelectorAll('#grid button').length,tabs:document.querySelectorAll('#tabs button').length,g:grid.clientHeight,overflow:document.querySelector('header').scrollWidth>innerWidth||$('modes').scrollWidth>innerWidth}));
  assert.equal(ui.count,40);assert.equal(ui.tabs,5);assert.equal(ui.w,width);assert(!ui.overflow&&ui.g>30,JSON.stringify(ui));
  console.log(width,height,'grid',ui.g,'samples',ui.count);await page.screenshot({path:engine+'-main-'+width+'.png'});
  const tile=page.locator('#grid section:nth-child(2) .tiles button').nth(1);
  const calls=()=>page.evaluate(()=>ev.filter(e=>['send','paste','share','copy'].includes(e.action)));
  const answer=(status,id='p1_1')=>page.evaluate(({id,status})=>emit({kind:'result',status,id}),{id,status});
  if(height<220){await page.locator('#add').tap();await page.locator('#images').tap();await page.close();continue}
  let rect=await tile.boundingBox();const cx=rect.x+rect.width/2,cy=rect.y+rect.height/2;
  await page.mouse.move(cx,cy);await page.mouse.down();await sleep(465);assert(await page.locator('#preview').isVisible());await page.screenshot({path:'preview-'+width+'.png'});await page.mouse.up();assert(!(await page.locator('#preview').isVisible()));assert.equal((await calls()).length,0);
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
  await page.locator('#tabs button').nth(3).tap();assert.equal(await page.locator('#tabs button[aria-pressed=true]').getAttribute('data-pack'),rows[16].pack);
  for(const count of [3,4,5,6,7,8]){await page.selectOption('#cols',''+count);assert.equal(await page.evaluate(()=>getComputedStyle(document.querySelector('.tiles')).gridTemplateColumns.split(' ').length),count)}
  await page.locator('#add').tap();await page.screenshot({path:'import-'+width+'.png'});await page.locator('#folder').tap();await page.locator('#add').tap();await page.locator('#images').tap();await page.locator('#add').tap();await page.locator('#reload').tap();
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
