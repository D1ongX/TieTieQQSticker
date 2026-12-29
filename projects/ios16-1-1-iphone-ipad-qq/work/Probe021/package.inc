control=b'''Package: local.tietie.labprobe
Name: TieTie Lab Probe
Version: 0.2.1
Architecture: iphoneos-arm64e
Section: Tweaks
Maintainer: TieTie <local@example.invalid>
Author: TieTie
Depends: firmware (>= 16.0), mobilesubstrate | ellekit
Description: Local toolbar calibration for the standalone TieTie Lab app on RootHide.
 Manual diagnostics only. No message sending or network access.
'''
filterData=plistlib.dumps({'Filter':{'Bundles':['local.tietie.loadlab']}})
prefix='./Library/MobileSubstrate/DynamicLibraries/'
data={prefix+lib:(binary,0o755),prefix+'TieTieLabProbe.plist':(filterData,0o644)}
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
deb=out/'TieTieLabProbe_0.2.1_iphoneos-arm64e.deb'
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
