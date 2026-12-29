from pathlib import Path
D=Path(__file__).parent
s=(D/'plugin/panel-test.cjs').read_text(encoding='utf8')
for a,b in [('k<=4','k<=1'),('decoded.size,40','decoded.size,4'),("==='image').length),40","==='image').length),4"),('byID.size===45&&tabs.children.length===6','byID.size===9&&tabs.children.length===3'),('p2_44','p2_8'),('40 bundled','4 bundled'),('byID.size===40','byID.size===4'),('ui.count,40','ui.count,4'),('ui.tabs,5','ui.tabs,2'),("'#tabs button').nth(3)","'#tabs button').nth(1)"),('rows[16].pack','rows[0].pack'),('async function main()', (D/'ui-test070.js').read_text(encoding='utf8')+'\nasync function main()'),('  if(width===322){\n   const extra=', '''  if(width===322||width===410){
   const uiPage=await browser.newPage({viewport:{width,height},colorScheme:theme,hasTouch:true,isMobile:true});uiPage.setDefaultTimeout(3500);
   await connect(uiPage,fixture,events);await settingsTest(uiPage,engine,width);await uiPage.close();
  }
  if(width===322){
   const extra=''')]:s=s.replace(a,b)
(D/'v070/panel-test.cjs').write_text(s,encoding='utf8')
