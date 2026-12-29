from pathlib import Path
import io,json,zipfile,hashlib,base64,shutil,tarfile,html,plistlib,struct
from PIL import Image
root=Path(__file__).resolve().parent;src=root/'v073';out=root/'release-0.7.3'
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as p:
  while b:=p.read(1024*1024):h.update(b)
 return h.hexdigest()
def inline(file):return 'data:image/'+file.suffix[1:]+';base64,'+base64.b64encode(file.read_bytes()).decode()
inputs=json.loads((root/'inputs.json').read_text(encoding='utf8'));binary=json.loads((src/'binary.json').read_text(encoding='utf8'));a=json.loads((root/'abi073.json').read_text());integ=json.loads((root/'integration073.json').read_text(encoding='utf8'));assert a['qq']==a['plugin'] and set(a['qq'])==set(binary['imports']) and a['layout'];assert len(integ['unixExecuteBits'])==15
assets=json.loads((src/'samples.json').read_text(encoding='utf8'));assert len(assets)==binary['embeddedImages']==4 and all(a['pack']=='00 传图测试' for a in assets);assert binary['signaturePages']>0
assert json.loads((src/'wire.json').read_text(encoding='utf8'))['sha256']==binary['sha256']
assert 'PASS: compiled ARM64' in (src/'arm64.txt').read_text(encoding='utf8')
assert all(x in (src/'arm64.txt').read_text(encoding='utf8') for x in ['iPad entry PASS:','iPad send PASS:','Startup PASS:','Diagnostics PASS:'])
assert all(x in (src/'arm64.txt').read_text(encoding='utf8') for x in ['Settings entry PASS:','Lazy iPad selection PASS:','Restored split PASS:','Native diagnostics PASS:','Hardware detection PASS:'])
assert 'UIKit mock: linked and sibling iPad chat panes' in (src/'arm64.txt').read_text(encoding='utf8')
assert all(x in (src/'Library.inc').read_text(encoding='utf8') for x in ['TTMaxFile=20*1024*1024','local.tietie.qq607.used.v1','local.tietie.qq607.cols.v1','local.tietie.qq607.examples.v1'])
assert '0.7.3' in integ['file']
file=out/'TieTieQQ.dylib';lib=file.read_bytes();assert sha(lib)==binary['sha256']==integ['plugin'];ipa=out/integ['file'];assert digest(ipa)==integ['sha256']
with zipfile.ZipFile(ipa) as z:
 assert len(z.infolist())==13127 and z.read(integ['newFile'])==lib
 assert plistlib.loads(z.read('Payload/QQ.app/Info.plist'))['CFBundleVersion']=='9.1.25.607'
 assert z.open('Payload/QQ.app/QQ').read(0x8000).count(b'@executable_path/Frameworks/TieTieQQ.dylib')==1
 assert all('NTQQ_AntiRecall' not in n for n in z.namelist())
files=[*sorted(out.glob('*.deb')),ipa,file];assert len(files)==4
for p in files[:2]:
 data=io.BytesIO(p.read_bytes());assert data.read(8)==b'!<arch>'+bytes([10]);arch=p.stem.split('_')[-1];pre='./'+('var/jb/' if arch.endswith('64') else '')+'Library/MobileSubstrate/DynamicLibraries/TieTieQQ'
 for k in range(3):
  h=data.read(60);s=int(h[48:58]);b=data.read(s);data.read(s%2)
  if not k:continue
  with tarfile.open(mode='r:gz',fileobj=io.BytesIO(b)) as z:
   if k==1:
    assert z.getnames()==['./control'];meta=z.extractfile('./control').read().decode().splitlines()
    assert all(x in meta for x in ['Architecture: '+arch,'Package: local.tietie.qq607','Version: 0.7.3'])
   else:assert z.getnames()==[pre+'.dylib',pre+'.plist'] and z.extractfile(pre+'.dylib').read()==lib and plistlib.loads(z.extractfile(pre+'.plist').read())=={'Filter':{'Executables':['QQ']}}
 assert not data.read()
for e in ['chromium','webkit']:
 report=(src/(e+'.txt')).read_text(encoding='utf8');assert all(s in report for s in ('PASS:','Host diagnostics PASS:','Settings PASS:', 'samples 4','4 bundled and 5 imported','E01-E09','edge scroll, one save, fresh-panel restore','2400 indexed','multiple distinct rendered frames'))
htmlstr=(root/'guide073.html').read_text(encoding='utf8');
htmlstr=htmlstr.replace('{{symbols}}',str(len(a['qq']))).replace('{{pages}}',str(binary['signaturePages']))
for k,path in {'panel':src/'webkit-settings-322.png','icon':src/'button.png','png':src/'webkit-order-322.png','gif':src/'webkit-path-322.png'}.items():
 htmlstr=htmlstr.replace('{{'+k+'}}',inline(path))
htmlstr=htmlstr.replace('{{hash}}',''.join('<b>'+f.name+'</b><span class="hash">'+digest(f)+'</span>' for f in files));assert '{{' not in htmlstr
guide=out/'TieTieQQ-安装与逆向说明.html';guide.write_text(htmlstr,encoding='utf8');files.append(guide)
kit=out/'TieTieQQ-0.7.3-source.zip'
with zipfile.ZipFile(kit,'w',zipfile.ZIP_DEFLATED) as z:
 for n in ['README.md','TieTieQQ.m','Library.inc','Host.inc','Runtime.inc','Settings.inc','PadHost.inc','PadWindow.inc','Diagnostics.inc','PadLayout.h','Compat.h','Panel.html','assets.py','build.py','panel-test.cjs','verify-arm64.py','verify_pad.py','verify_settings.py']:
  z.write(src/n,n)
 for n in ['binary.json','samples.json','chromium.txt','webkit.txt','arm64.txt','native-diagnostics.json','webkit-host-diagnostics.png','webkit-main-322.png','webkit-main-410.png','webkit-imported.png','webkit-settings-322.png','webkit-order-322.png','webkit-path-322.png']:
  z.write(src/n,'checks/'+n)
 for n in ['inputs.json','abi073.json','integration073.json','reference072.json','reference073.json']:z.write(root/n,'checks/'+n)
 z.write(guide,guide.name)
with zipfile.ZipFile(kit) as z:
 assert z.testzip() is None and z.read('Panel.html')+bytes(1) in lib
 for entry in z.namelist():assert not entry.endswith(('.ipa','.dylib','.deb','.mp3'))
files.append(kit);
manifest=out/'SHA256.txt';manifest.write_text(''.join(digest(x)+'  '+x.name+chr(10) for x in files),encoding='utf8');assert set(out.iterdir())==set(files+[manifest]);print('Verified all outputs including both packages, symbols, same binary, embedded UI, IPA.');print(manifest.read_text(encoding='utf8'))
