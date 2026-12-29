from pathlib import Path
import io,os,gzip,tarfile,hashlib,sys,struct,plistlib,zipfile
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,str(Path(os.environ.get('TIETIE_TOOLS','../iosbuild')).resolve()))
from macholib.MachO import MachO
out=Path(sys.argv[1] if len(sys.argv)>1 else 'dist');out.mkdir(exist_ok=True)
lib='TieTieProbe.dylib';binary=Path(lib).read_bytes()
sha=lambda a:hashlib.sha256(a).digest()
h=MachO(lib).headers[0]
assert (h.header.cputype,h.header.cpusubtype,h.header.filetype)==(16777228,0,6)
cs,=[b for a,b,c in h.commands if a.get_cmd_name()=='LC_CODE_SIGNATURE']
sb=binary[cs.dataoff:];magic,total,n=struct.unpack_from('>3I',sb)
assert len(sb)==cs.datasize and magic==0xfade0cc0 and total<=len(sb) and n==2
parts={}
for i in range(n):
 k,pos=struct.unpack_from('>II',sb,12+i*8);size=struct.unpack_from('>I',sb,pos+4)[0];assert pos+size<=total;parts[k]=sb[pos:pos+size]
assert set(parts)=={0,5} and plistlib.loads(parts[5][8:])=={}
cd=parts[0];magic,sz,ver,flags,offset,ident,special,count,limit,hs,ht,plat,power=struct.unpack_from('>9I4B',cd)
assert magic==0xfade0c02 and flags&2 and limit==cs.dataoff and hs==32 and ht==2 and special==5
assert cd[ident:].split(bytes(1))[0]==lib.encode() and sha(parts[5])==cd[offset-5*hs:offset-4*hs]
page=1<<power
assert count==(limit+page-1)//page
for i in range(count):assert sha(binary[i*page:min((i+1)*page,limit)])==cd[offset+i*hs:offset+(i+1)*hs]
print('Verified ad hoc signature, empty entitlements and',count,'pages')
control=b'''Package: local.tietie.probe607
Name: TieTie Probe
Version: 0.2.0
Architecture: iphoneos-arm64e
Section: Tweaks
Maintainer: TieTie <local@example.invalid>
Author: TieTie
Depends: firmware (>= 16.0), mobilesubstrate | ellekit
Description: Local toolbar calibration for QQ 9.1.25.607 on RootHide.
 Manual diagnostics only. No message sending or network access.
'''
filterData=plistlib.dumps({'Filter':{'Bundles':['com.tencent.mqq']}})
prefix='./Library/MobileSubstrate/DynamicLibraries/'
data={prefix+lib:(binary,0o755),prefix+'TieTieProbe.plist':(filterData,0o644)}
def archive(items):
 mem=io.BytesIO()
 with tarfile.open(fileobj=mem,mode='w',format=tarfile.USTAR_FORMAT) as t:
  for name,(buf,perm) in items.items():
   f=tarfile.TarInfo(name);f.mode=perm;f.size=len(buf);f.uname='root';f.gname='wheel';f.mtime=1767225600;t.addfile(f,io.BytesIO(buf))
 return gzip.compress(mem.getvalue(),mtime=0)
def member(name,buf):
 head=f'{name:<16}{1767225600:<12}{0:<6}{0:<6}{100644:<8}{len(buf):<10}'.encode()+bytes([96,10]);assert len(head)==60
 return head+buf+bytes([10])*(len(buf)%2)
ctrl={'./control':(control,0o644)}
deb=out/'TieTieProbe_0.2.0_iphoneos-arm64e.deb'
deb.write_bytes(b'!<arch>\n'+member('debian-binary',b'2.0\n')+member('control.tar.gz',archive(ctrl))+member('data.tar.gz',archive(data)))
with deb.open('rb') as fp:
 assert fp.read(8)==b'!<arch>\n'
 for name,files in [('debian-binary',None),('control.tar.gz',ctrl),('data.tar.gz',data)]:
  header=fp.read(60);assert header[:16].strip()==name.encode();size=int(header[48:58]);buf=fp.read(size);fp.read(size%2)
  if not files:assert buf==b'2.0\n';continue
  with tarfile.open(fileobj=io.BytesIO(buf),mode='r:gz') as t:
   assert t.getnames()==list(files)
   for o in t:
    assert o.isfile() and o.uid==0 and o.gid==0 and (t.extractfile(o).read(),o.mode)==files[o.name]
    print('Checked',o.name,oct(o.mode),o.size)
 assert not fp.read()
print(deb,sha(deb.read_bytes()).hex())
with zipfile.ZipFile(out/'TieTieProbe-0.2.0-kit.zip','w',zipfile.ZIP_DEFLATED) as z:
 z.write(deb,deb.name);z.writestr('SHA256.txt',sha(deb.read_bytes()).hex()+'  '+deb.name+'\n')
 for f in ['先读我.txt','查看报告.html']:z.write(f)
 for f in ['Probe.m','Minimal.h','build.py','pack.py','test.cjs']:z.write(f,'source/'+f)
with zipfile.ZipFile(out/'TieTieProbe-0.2.0-kit.zip') as z:assert z.testzip() is None and z.read(deb.name)==deb.read_bytes()
