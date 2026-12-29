async function settingsTest(page,engine,width){
 const tap=s=>page.locator(s).first().tap(),shot=what=>page.screenshot({path:engine+'-'+what+'-'+width+'.png'});
 await page.evaluate(capture.imported);await page.waitForFunction(()=>byID.size===9&&tabs.children[2].ready);
 await tap('#gear');await shot('settings');await tap('#titles');await tap('#names');await tap('#fixed');await tap('#hideAll');
 await tap('[data-page=packs]');await tap('.sortRow:nth-child(2) .step');assert.equal(await page.evaluate(()=>[...packs.keys()][0]),imported[0].rows[4].pack);
 await tap('.info');await tap('.sortRow:nth-child(2) .coverPick');await tap('.sortRow:nth-child(3) .rank');await tap('#firstRank');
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
 console.log('Settings PASS: persisted pack and sticker order, cover, labels, 0/2/4 modes, scroll, path, single tap send.');
}
