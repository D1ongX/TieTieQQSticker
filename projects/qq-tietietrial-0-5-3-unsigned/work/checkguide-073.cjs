const {chromium}=require('playwright'),path=require('node:path'),url=require('node:url'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch();
 try{
  for(const width of [375,1194]){
   const page=await browser.newPage({viewport:{width,height:910}}),errors=[];
   page.on('pageerror',e=>errors.push(String(e)));
   await page.goto(url.pathToFileURL(path.resolve('work/release-0.7.3/TieTieQQ-安装与逆向说明.html')).href);
   assert.match(await page.title(),/0.7.3/);
   assert(await page.evaluate(()=>document.images.length===4&&[...document.images].every(i=>i.complete&&i.naturalWidth)));
   const geometry=await page.evaluate(()=>[document.documentElement.scrollWidth,document.links.length,[...document.links].every(l=>document.getElementById(l.hash.slice(1))),document.querySelectorAll('.hash').length]);
   assert.deepEqual(geometry,[width,4,true,4]);
   const text=await page.locator('body').innerText();
   assert(text.includes('TieTieQQ-diagnostics.json')&&text.includes('真机效果仍待确认'));
   assert(!text.includes('0.7.1_needs')&&!text.includes('{{'));
   assert.deepEqual(errors,[]);
   await page.screenshot({path:'work/v073/guide-'+width+'.png'});
   console.log('Guide PASS',width);await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
