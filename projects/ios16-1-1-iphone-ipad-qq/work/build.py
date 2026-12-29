from pathlib import Path
import os,subprocess,sys
wd=Path(__file__).resolve().parent
os.chdir(wd)
os.environ['ZIG_GLOBAL_CACHE_DIR']=os.environ['ZIG_LOCAL_CACHE_DIR']=str(wd/'zig-cache')
sys.path.insert(0,str(wd/'iosbuild'))
from macholib.MachO import MachO
from macholib.SymbolTable import SymbolTable
zig=wd/'iosbuild/ziglang/zig.exe'
def run(*args): subprocess.run([str(zig),*args],check=True)
run('clang','-target','arm64-apple-ios16.0','-Oz','-Wall','-Werror','-fobjc-arc','-fblocks','-c','native/main.m','-o','native/main.o')
libs={'System':['dyld_stub_binder'],'objc':[],'Foundation':[],'UIKit':[],'WebKit':[],'CoreFoundation':[]}
for n in SymbolTable(MachO('native/main.o')).undefsyms:
 s=n[1].decode();k=None
 if s.startswith('___stack'):k='System'
 elif 'objc_' in s or s.endswith('$_NSObject'):k='objc'
 elif '$_UI' in s or s=='_UIApplicationMain':k='UIKit'
 elif '$_WK' in s:k='WebKit'
 elif '$_NS' in s or s.startswith('_NSFile'):k='Foundation'
 elif s=='___CFConstantStringClassReference':k='CoreFoundation'
 else: raise RuntimeError(s)
 libs[k].append(s)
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
run('build-exe','native/main.o','-target','aarch64-ios.16.0','-femit-bin=TieTieTrial','-O','ReleaseSmall','-L','stub','-lc','-headerpad','1000','--stack','1048576','-fno-compiler-rt','-lobjc','-lFoundation','-lUIKit','-lWebKit','-lCoreFoundation','--verbose-link')
m=MachO('TieTieTrial');h=m.headers[0];print(h.header);assert all(s.offset >= h.header.sizeofcmds+32+128 for a,b,c in h.commands if a.get_cmd_name()=="LC_SEGMENT_64" for s in c if s.sectname.startswith(b"__text"))
for a,b,c in h.commands:
 if a.get_cmd_name()=='LC_LOAD_DYLIB':print(c)
 if a.get_cmd_name() in ('LC_BUILD_VERSION','LC_MAIN'):print(b)
 if a.get_cmd_name()=='LC_SEGMENT_64':print(b.segname,b.filesize,[x.sectname.rstrip(bytes(1)) for x in c])
assert h.header.cputype==16777228 and h.header.filetype==2

