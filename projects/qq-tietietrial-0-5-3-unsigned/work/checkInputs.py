from pathlib import Path
import io,tarfile,zipfile,os,hashlib,struct,plistlib,sys,shutil,re,json
from metadata import Image
u=Path.home()/'Downloads'
files={};lib=Path('work/samples');sha=lambda x:hashlib.sha256(x).hexdigest()
for p in [u/'qqantirecall.x_1.6.1_iphoneos-arm64.deb',u/'com.xx.qqhook_1.1.5_iphoneos-arm64.deb']:
 print(p.name);files[p.name]=sha(p.read_bytes())
 with p.open('rb') as f:
  assert f.read(8)==b'!<arch>'+bytes([10])
  while h:=f.read(60):
   s=int(h[48:58]);buf=f.read(s);f.read(s%2);print(h[:16],s)
   if b'.tar' not in h:continue
   if b'.zst' in h:
    import zstandard as zs
    buf=zs.ZstdDecompressor().stream_reader(io.BytesIO(buf)).read()
   with tarfile.open(fileobj=io.BytesIO(buf)) as z:
    for m in z:
     if not m.isfile():continue
     raw=z.extractfile(m).read();print(m.name,m.size)
     if m.name.endswith('control'):print(raw[:630].decode(errors='replace'))
     if m.name.endswith('.plist'):
      try:print(plistlib.loads(raw))
      except:print(raw[:200])
     if m.name.endswith('.dylib'):assert (lib/('deb-'+Path(m.name).name)).read_bytes()==raw
p=Path(os.environ['OLDTT'])/'outputs/TieTieTrial-0.5.3-unsigned.ipa';files[p.name]=sha(p.read_bytes());z=zipfile.ZipFile(p);print([(x.filename,x.file_size)for x in z.infolist() if not 'Examples/' in x.filename]);print(sum(1 for x in z.infolist() if '/Examples/' in x.filename and x.file_size));assert z.read('Payload/TieTieTrial.app/Trial.html')==Path('work/Trial.html').read_bytes();
for p in lib.glob('*.dylib'):
 a=Image(p);print(p.name,sha(a.d),len(a.section('__objc_classlist'))//8,'methods',len(a.strings('__objc_methname')),'UI selectors',sum(1 for s in a.strings('__objc_methname') if re.search('sendWisdomPicWithImageData|faceSendHandler|customFace|sticker|inputbar|inputtextview|sendImageData|pasteImage',s,re.I)))
 if not p.name.startswith('deb-') and (lib/('deb-'+p.name)).exists():
  b=Image(lib/('deb-'+p.name));print('match',[(x[0],x[4],sha(a.d[x[3]:x[3]+x[4]])==sha(b.d[y[3]:y[3]+y[4]]))for x,y in zip(a.segs,b.segs)]);print('match selectors',a.section('__objc_methname')==b.section('__objc_methname'));print('code',a.d[0x4000:0xc8000]==b.d[0x4000:0xc8000]);
p=u/'NTQQ_AntiRecall.dylib';files[p.name]=sha(p.read_bytes());assert p.read_bytes()==(lib/p.name).read_bytes()
p=u/'QQ_9.1.25_图层1.1.2.ipa';files[p.name]=sha(p.read_bytes());z=zipfile.ZipFile(p)
for f in ['QQ','QQHookByX.dylib','QQStartup','QQStartupOnLogin']:
 name=next(x for x in z.namelist() if x.endswith('/'+f));fp=z.open(name);h=hashlib.sha256();
 while chunk:=fp.read(1024*1024):h.update(chunk)
 assert h.hexdigest()==sha(Image(lib/f).d)
Path('work/inputs.json').write_text(json.dumps(files,ensure_ascii=False,indent=1),encoding='utf8')
print(files)
