import os,sys,subprocess,struct,hashlib,uuid
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
tools=Path(os.environ.get('TIETIE_TOOLS','../iosbuild')).resolve()
os.environ['ZIG_LOCAL_CACHE_DIR']=os.environ['ZIG_GLOBAL_CACHE_DIR']=str(Path('cache').resolve())
sys.path.insert(0,str(tools))
from macholib.MachO import MachO
from macholib.SymbolTable import SymbolTable
def zig(*args):subprocess.run([str(tools/'ziglang/zig.exe'),*args],check=True)
zig('clang','-target','arm64-apple-ios16.0','-Oz','-Wall','-Werror','-fobjc-arc','-fblocks','-c','Probe.m','-o','Probe.o')
libs={'System':['dyld_stub_binder'],'objc':[],'Foundation':[],'UIKit':[],'CoreFoundation':[]}
for _,sym in SymbolTable(MachO('Probe.o')).undefsyms:
 s=sym.decode()
 if s.startswith(('___stack','__NSConcrete','__Block_')):k='System'
 elif 'objc_' in s or s.endswith('$_NSObject'):k='objc'
 elif '$_UI' in s or s.startswith('_UI'):k='UIKit'
 elif '$_NS' in s:k='Foundation'
 elif s=='___CFConstantStringClassReference':k='CoreFoundation'
 else:raise RuntimeError(s)
 libs[k].append(s)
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
name='TieTieProbe.dylib'
import plistlib
Path('empty.plist').write_bytes(plistlib.dumps({}))
zig('build-lib','--entitlements','empty.plist','Probe.o','-dynamic','-target','aarch64-ios.16.0','-femit-bin='+name,'-O','ReleaseSmall','-L','stub','-lc','-headerpad','1000','-fno-compiler-rt','-lobjc','-lFoundation','-lUIKit','-lCoreFoundation','-install_name','@rpath/'+name)
m=MachO(name);h=m.headers[0];print(h.header);buf=Path(name).read_bytes()
assert h.header.filetype==6 and h.header.cputype==16777228
segments=[];sections={};deps=[]
for a,b,c in h.commands:
 what=a.get_cmd_name()
 if what in ['LC_LOAD_DYLIB','LC_ID_DYLIB']:
  label=c.rstrip(bytes(1)).decode('utf8');print(what,label)
  if what=='LC_LOAD_DYLIB':deps.append(label)
  else:assert label=='@rpath/'+name
 if what=='LC_BUILD_VERSION':print('min',b.minos);assert b.platform==2 and b.minos==0x100000
 if what=='LC_UUID':print('uuid',uuid.UUID(bytes=b.uuid))
 if what=='LC_SEGMENT_64':
  segments.append(b)
  for s in c: sections[s.sectname.rstrip(bytes(1)).decode()]=s
assert len(deps)==5 and all(x.startswith(('/System/Library/Frameworks/','/usr/lib/')) for x in deps)
print('sections',list(sections));assert sections['__text'].offset>=h.header.sizeofcmds+32+128
assert '__mod_init_func' in sections or '__init_offsets' in sections
symtab=SymbolTable(m);fields={}
for sym,field in symtab.nlists:
 if field.startswith(b'_OBJC_IVAR_$_'):
  seg=next(s for s in segments if s.vmaddr<=sym.n_value<s.vmaddr+s.filesize)
  fields[field.decode().split('._')[-1]]=struct.unpack_from('<I',buf,seg.fileoff+sym.n_value-seg.vmaddr)[0]
print(fields)
assert fields['disabled']>=8 and all(n>=8 for n in fields.values()) and len(set(fields.values()))==len(fields)==12
assert not any(s in buf for s in [b'NSURLSession',b'NSURLRequest',b'NSURLConnection',b'UIPasteboard',b'objc_getClass',b'method_exchangeImplementations',b'NSClassFromString',b'PHPhotoLibrary',b'UIKeyInput',b'UIEventTypeTouches',b'UIImageJPEGRepresentation'])
for s in [b'9.1.25.607',b'com.tencent.mqq',b'TieTieProbe-607.json',b'initForExportingURLs:asCopy:',b'TTLayoutProbe607V2',b'measure:',b'active:',b'inactive:',b'show']:
 assert s+b'\0' in buf,s
init=next(sym.n_value for sym,n in symtab.nlists if n==b'_ttStart')
assert sections['__mod_init_func'].size==8 and struct.unpack_from('<Q',buf,sections['__mod_init_func'].offset)[0]==init
assert b'markBefore\0' in buf and b'beforeSendMs\0' in buf
print('size',len(buf),'SHA-256',hashlib.sha256(buf).hexdigest())


print([a.get_cmd_name() for a,b,c in h.commands])
