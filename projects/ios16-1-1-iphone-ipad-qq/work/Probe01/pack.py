from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,shutil,plistlib,struct,sys
folder=Path('work/Probe01');out=Path('outputs');name='TieTieProbe.dylib';binary=(folder/name).read_bytes()
assert len(binary)==77255 and binary[:4]==bytes.fromhex('cffaedfe')
with ZipFile('C:/Users/ARCHIVE_USER/Downloads/QQ_9.1.25_图层1.1.2.ipa') as z:
 info=plistlib.loads(z.read('Payload/QQ.app/Info.plist'))
 for key in ['CFBundleIdentifier','CFBundleVersion']:assert info[key].encode()+bytes(1) in binary
assert info['CFBundleVersion']=='9.1.25.607'
assert struct.unpack_from('<I',binary,12)[0]==6
files={f:(folder/f).read_bytes() for f in [name,'先读我.md','查看报告.html']}
for f in ['Probe.m','Minimal.h','build.py']:files['source/'+f]=(folder/f).read_bytes()
with ZipFile(out/'TieTie-QQ-two-samples.zip') as src:
 for f in src.namelist():
  if f.endswith(('.gif','.png')):files['样图/'+f]=src.read(f)
files['SHA256.txt']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in files.items()).encode()
zipfile=out/'TieTieProbe-0.1-QQ9125607.zip'
with ZipFile(zipfile,'w',ZIP_DEFLATED) as z:
 for k,v in files.items():z.writestr(k,v)
with ZipFile(zipfile) as z:
 assert z.testzip() is None and len(z.namelist())==9 and all(z.read(k)==v for k,v in files.items());print(z.namelist())
shutil.copyfile(folder/name,out/name);assert (out/name).read_bytes()==binary
print('OK',zipfile.stat().st_size,hashlib.sha256(binary).hexdigest())
