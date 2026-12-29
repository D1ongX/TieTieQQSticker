import os,sys,subprocess,struct,hashlib,uuid
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
tools=Path(os.environ.get('TIETIE_TOOLS','../iosbuild')).resolve()
os.environ['ZIG_LOCAL_CACHE_DIR']=os.environ['ZIG_GLOBAL_CACHE_DIR']=str(Path('cache').resolve())
sys.path.insert(0,str(tools))
from macholib.MachO import MachO
from macholib.SymbolTable import SymbolTable
def zig(*args):subprocess.run([str(tools/'ziglang/zig.exe'),*args],check=True)
for name in ['Probe','Lab']:zig('clang','-target','arm64-apple-ios16.0','-Oz','-Wall','-Werror','-fobjc-arc','-fblocks','-c',name+'.m','-o',name+'.o')
libs={'System':['dyld_stub_binder'],'objc':[],'Foundation':[],'UIKit':[],'CoreFoundation':[]}
for _,sym in SymbolTable(MachO('Probe.o')).undefsyms+SymbolTable(MachO('Lab.o')).undefsyms:
 s=sym.decode()
 if s.startswith(('___stack','__NSConcrete','__Block_')):k='System'
 elif 'objc_' in s or s.endswith('$_NSObject'):k='objc'
 elif '$_UI' in s or s.startswith('_UI'):k='UIKit'
 elif '$_NS' in s:k='Foundation'
 elif s=='___CFConstantStringClassReference':k='CoreFoundation'
 else:raise RuntimeError(s)
 if s not in libs[k]:libs[k].append(s)
Path('stub').mkdir(exist_ok=True)
for k,syms in libs.items():
 lib={'System':'/usr/lib/libSystem.B.dylib','objc':'/usr/lib/libobjc.A.dylib'}.get(k,f'/System/Library/Frameworks/{k}.framework/{k}')
 Path(f'stub/lib{k}.tbd').write_text(f'''--- !tapi-tbd
tbd-version: 4
targets: [ arm64-ios ]
install-name: '{lib}'
exports:
  - targets: [ arm64-ios ]
    symbols: [ {', '.join(syms)} ]
...
''',encoding='ascii')
import plistlib,zipfile,io,tarfile,gzip
from PIL import Image,ImageDraw
lib='TieTieLabProbe.dylib';app='TieTieLab';out=Path(sys.argv[1] if len(sys.argv)>1 else 'dist');out.mkdir(exist_ok=True)
sha=lambda a:hashlib.sha256(a).digest()
for name,options,obj in [(lib,['-dylib','-install_name','@rpath/'+lib],'Probe.o'),(app,[],'Lab.o')]:
 subprocess.run([os.environ.get('LLD',str(Path('rust-lld.exe').resolve())),'-flavor','darwin','-arch','arm64','-platform_version','ios','16.0','16.0','-headerpad','0x1000','-adhoc_codesign','-L./stub','-lSystem','-lobjc','-lFoundation','-lUIKit','-lCoreFoundation',*options,'-o',name,obj],check=True)
 m=MachO(name);h=m.headers[0];buf=Path(name).read_bytes();assert h.header.cputype==16777228 and h.header.filetype==(6 if name==lib else 2)
 segs=[];sections={};deps=[]
 for a,b,c in h.commands:
  what=a.get_cmd_name()
  if what=='LC_SEGMENT_64':
   segs.append(b)
   for section in c:sections[section.sectname.rstrip(bytes(1)).decode()]=section
   if b.segname.startswith(b'__TEXT'):assert b.initprot==b.maxprot==5 and b.filesize==b.vmsize and b.vmsize%16384==0
   if not b.segname.startswith(b'__LINKEDIT'):assert b.vmaddr%16384==b.fileoff%16384==b.vmsize%16384==0
  if what=='LC_UUID':print(name,uuid.UUID(bytes=b.uuid))
  if what=='LC_BUILD_VERSION':assert b.minos==0x100000 and b.platform==2
  if what=='LC_LOAD_DYLIB':deps.append(c.rstrip(bytes(1)).decode())
 assert len(deps)==5 and all(d.startswith(('/usr/lib/','/System/Library/Frameworks/')) for d in deps)
 assert not any(x in buf for x in [b'com.tencent',b'NSURLSession',b'UIPasteboard',b'PHPhotoLibrary',b'dlopen',b'objc_getClass'])
 assert sections['__text'].offset>h.header.sizeofcmds+128
 fields={}
 for sym,key in SymbolTable(m).nlists:
  if key.startswith(b'_OBJC_IVAR_$_'):
   s=next(v for v in segs if v.vmaddr<=sym.n_value<v.vmaddr+v.filesize)
   fields[key]=struct.unpack_from('<I',buf,s.fileoff+sym.n_value-s.vmaddr)[0]
 assert len(fields)==(8 if name==app else 7) and min(fields.values())>=8,fields
 if name==lib:
  init=next(sym.n_value for sym,key in SymbolTable(m).nlists if key==b'_ttStart');sec=sections['__init_offsets'];assert sec.size==4 and struct.unpack_from('<I',buf,sec.offset)[0]==init
  assert sections['__text'].addr<=init<sections['__text'].addr+sections['__text'].size
  assert b'local.tietie.loadlab\0' in buf
  print('initializer',hex(init))
 cs,=[b for a,b,c in h.commands if a.get_cmd_name()=='LC_CODE_SIGNATURE'];sb=buf[cs.dataoff:];magic,total,n=struct.unpack_from('>3I',sb)
 assert magic==0xfade0cc0 and n==1 and total<=cs.datasize and len(sb)==cs.datasize
 kind,pos=struct.unpack_from('>II',sb,12);assert kind==0;cd=sb[pos:];magic,sz,ver,flags,offset,ident,special,count,limit,hs,ht,plat,power=struct.unpack_from('>9I4B',cd)
 assert magic==0xfade0c02 and flags&2 and limit==cs.dataoff and hs==32 and ht==2 and special==0
 page=1<<power;assert count==(limit+page-1)//page
 for i in range(count):assert sha(buf[i*page:min((i+1)*page,limit)])==cd[offset+i*hs:offset+(i+1)*hs]
 print('signature pages checked',count)
binary=Path(lib).read_bytes()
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

meta=dict(CFBundleDisplayName='贴贴自检',CFBundleName=app,CFBundleIdentifier='local.tietie.loadlab',CFBundleVersion='21',CFBundleShortVersionString='0.2.1',CFBundleExecutable=app,CFBundleInfoDictionaryVersion='6.0',CFBundleDevelopmentRegion='zh-Hans',CFBundlePackageType='APPL',CFBundleSupportedPlatforms=['iPhoneOS'],MinimumOSVersion='16.0',LSRequiresIPhoneOS=True,UIDeviceFamily=[1,2],UIRequiredDeviceCapabilities=['arm64'],UILaunchScreen={},UISupportedInterfaceOrientations=['UIInterfaceOrientationPortrait'],UIRequiresFullScreen=True,CFBundleIcons={'CFBundlePrimaryIcon':{'CFBundleIconFiles':['AppIcon60x60']}})
meta['CFBundleIcons~ipad']={'CFBundlePrimaryIcon':{'CFBundleIconFiles':['AppIcon60x60','AppIcon76x76','AppIcon83.5x83.5']}}
assert plistlib.loads(filterData)=={'Filter':{'Bundles':[meta['CFBundleIdentifier']]}}
icon=Image.new('RGB',(512,512),'#1849ad');d=ImageDraw.Draw(icon);d.rounded_rectangle((88,86,424,424),78,fill='#e9f5ff');d.line([(155,267),(223,332),(358,185)],fill='#127b75',width=43,joint='curve');d.ellipse((336,164,379,207),fill='#127b75');d.ellipse((134,246,177,289),fill='#127b75')
ipa=out/'TieTieLab-0.2.1.ipa';root='Payload/'+app+'.app/'
with zipfile.ZipFile(ipa,'w',zipfile.ZIP_DEFLATED) as z:
 def add(name,buf,perm=0o644):
  f=zipfile.ZipInfo(root+name);f.create_system=3;f.external_attr=(0o100000|perm)<<16;f.compress_type=zipfile.ZIP_DEFLATED;z.writestr(f,buf)
 add('Info.plist',plistlib.dumps(meta));add(app,Path(app).read_bytes(),0o755)
 for fn,w in [('AppIcon60x60@2x.png',120),('AppIcon60x60@3x.png',180),('AppIcon76x76@2x~ipad.png',152),('AppIcon83.5x83.5@2x~ipad.png',167)]:
  b=io.BytesIO();icon.resize((w,w),Image.Resampling.LANCZOS).save(b,'PNG');add(fn,b.getvalue())
with zipfile.ZipFile(ipa) as z:
 assert z.testzip() is None and len(z.namelist())==6 and plistlib.loads(z.read(root+'Info.plist'))==meta and z.read(root+app)==Path(app).read_bytes() and z.getinfo(root+app).external_attr>>16==0o100755
 print('IPA checked',ipa,sha(ipa.read_bytes()).hex())
with zipfile.ZipFile(out/'TieTieLab-0.2.1-source.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['Lab.m','Minimal.h','Probe.m','build.py','README.txt']:z.write(f)
 z.writestr('SHA256.txt',''.join(sha(f.read_bytes()).hex()+'  '+f.name+'\n' for f in [ipa,deb]))
