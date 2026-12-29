from pathlib import Path
D=Path(__file__).parent
def read(n):return (D/n).read_text(encoding='utf8')
s=read('plugin/Panel.html').replace('0.6.1','0.7.0').replace('MAX=12*','MAX=20*').replace('确认发送','直接发送').replace('点贴纸后核对收件人，再直接发送','点按即发送到当前聊天，长按只预览')
s=s.replace('</style>',read('settings070.css')+'</style>').replace('<button id="exit"','''<button id="gear" aria-label="贴贴设置"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 2h4l.8 2.6 1.8 1L19.3 5l2 3.5-1.8 2v3l1.8 2-2 3.5-2.7-.6-1.8 1L14 22h-4l-.8-2.6-1.8-1-2.7.6-2-3.5 1.8-2v-3l-1.8-2 2-3.5 2.7.6 1.8-1Z"/><circle cx="12" cy="12" r="3.3"/></svg></button>
<button id="exit"''')
s=s[:s.index('<div id="menu"')]+read('settings070.html')+'\n'+s[s.index('<div id="note"'):]
s=s.replace('function label(pack)',read('settings070.js')+'\nfunction label(pack)')
s=s.replace("b.className=code?'broken':'waiting';", "b.classList.toggle('broken',!!code);b.classList.toggle('waiting',!code);").replace("b.className='';b.ready=true", "b.classList.remove('broken','waiting');b.ready=true")
s=s.replace('function buildTabs(){const prev=tabs.scrollLeft;tabs.replaceChildren();', '''function buildTabs(){const prev=tabs.scrollLeft;coverWatch.disconnect();for(const b of tabs.children)release(b);tabs.replaceChildren();''').replace('b.title=label(pack);','b.dataset.name=b.title=label(pack);').replace('else attach(b,packs.get(pack)[0],true);','else attach(b,coverFor(pack),true);')
s=s.replace('grid.scrollTop=s.offsetTop;tabState(pack)','grid.scrollTop=pack===REC?0:s.offsetTop;tabState(pack)').replace('for(const s of grid.children){if(s.offsetTop',"for(const s of grid.children){if(s.tagName!=='SECTION')continue;if(s.offsetTop")
s=s.replace('tabState(active);if(!q)jump(active)', '''if(!options.fixed)grid.prepend(modes);
 tabState(active);if(!q)jump(active)''')
s=s.replace(' const before=active;cancel();resetImages();',' const before=active;cancel();cleanList();resetImages();').replace(' try{for(const path of JSON.parse(payload.recent))',' options=decodeOptions(payload.settings);applyOrder();applyLook(first);\n try{for(const path of JSON.parse(payload.recent))').replace(" $('count').textContent=packs.size", " if(!sheet.hidden)showPage(pageName);\n $('count').textContent=packs.size")
s=s.replace("if(pending||!item||byID.get(item.id)!==item||!$('menu').hidden)return;","if(pending||!item||byID.get(item.id)!==item||!$('menu').hidden||!sheet.hidden)return;")
s=s.replace('if(!b?.ready||e.button',"if(!sheet.hidden||!$('menu').hidden||!b?.ready||e.button").replace("if(e.key==='Escape'){if(!$('menu').hidden)","if(e.key==='Escape'){if(moving!=null)closeMove();else if(!sheet.hidden)closeSettings();else if(!$('menu').hidden)")
s=s.replace("$('menu').hidden=false}","$('menu').hidden=false;$('menu').querySelector('article').scrollTop=0}")
(D/'v070/Panel.html').write_text(s,encoding='utf8')
print(len(s))
