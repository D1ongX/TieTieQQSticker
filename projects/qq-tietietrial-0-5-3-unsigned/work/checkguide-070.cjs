const {chromium}=require('playwright'),p=require('path'),u=require('url'),assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch();
 try{
  for(const width of [375,1194]){
   const a=await b.newPage({viewport:{width,height:910}});const errors=[];a.on('pageerror',e=>errors.push(e));
   await a.goto(u.pathToFileURL(p.resolve(process.argv[2]||'work/release-0.7.0','TieTieQQ-安装与逆向说明.html')).href);
   assert(await a.evaluate(()=>Array.from(document.images).length===4&&Array.from(document.images).every(i=>i.complete&&i.naturalWidth)));
   await a.screenshot({path:'work/v070/guide-'+width+'.png'});
   await a.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
   const test=await a.evaluate(()=>[document.documentElement.scrollWidth,document.querySelectorAll('a[href^="#"]').length,Array.from(document.links).every(l=>document.getElementById(l.hash.slice(1))),document.querySelectorAll('.hash').length]);
   assert.deepEqual(test,[width,3,true,4]);assert(!errors.length);console.log('guide OK',width);await a.close();
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
