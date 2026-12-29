import io,tarfile,hashlib,plistlib,struct,pathlib
p=pathlib.Path('C:/Users/ARCHIVE_USER/Downloads/com.xx.qqhook_1.1.5_iphoneos-arm64.deb')
b=p.read_bytes();print('SHA256',hashlib.sha256(b).hexdigest());assert b[:8]==b'!<arch>'+bytes([10]);pos=8
while pos<len(b):
 h=b[pos:pos+60];pos+=60;n=int(h[48:58]);name=h[:16].decode().strip().rstrip('/');chunk=b[pos:pos+n];pos+=n+(n%2)
 if not name.endswith('.xz'):continue
 with tarfile.open(fileobj=io.BytesIO(chunk),mode='r:xz') as t:
  for m in t:
   print(m.name,m.size,m.linkname if m.issym() else '')
   if not m.isfile():continue
   f=t.extractfile(m);data=f.read(min(m.size,8192))
   if m.name.split('/')[-1]=='control':print(data.decode(errors='replace'))
   elif m.name.endswith('.plist') and m.size<8192:
    try: print(plistlib.loads(data))
    except Exception:print(data[:1600].decode(errors='replace'))
   elif m.name.endswith('.dylib'):print('Mach header',data[:48].hex())
