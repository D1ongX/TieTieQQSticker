process.env.PLAYWRIGHT_BROWSERS_PATH=__dirname+'/browsers';
const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),url=require('url'),assert=require('node:assert/strict');
(async()=>{const b=await chromium.launch();try{
const p=await b.newPage({viewport:{width:800,height:840}});p.setDefaultTimeout(3000);const errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url())});await p.goto(url.pathToFileURL(path.resolve('../outputs/TieTie-Compare-0.5.3.html')).href);await p.screenshot({path:'compare.png'});
const d='trial053/native/Examples/00 传图测试/';async function test(i,file,words){await p.locator('button').nth(i).click();await p.setInputFiles('#file',file);await p.waitForFunction(()=>document.getElementById('result').textContent!=='正在比对…');const r=await p.textContent('#result');console.log(r);assert(r.includes(words))}
for(const [i,f] of fs.readdirSync(d).sort().entries())await test(i,d+f,'完全一致');
await test(0,'repack.png','画面一致');await test(0,'small.jpg','尺寸发生变化');await test(1,'still.gif','只剩一帧');await test(1,'small.jpg','JPEG');await test(0,'compare.py','请选择');await test(1,d+'02 跳跳动图.gif','完全一致');assert.equal(await p.locator('tr').last().locator('td').last().textContent(),'16');assert.deepEqual(errors,[]);
}finally{await b.close()}})();
