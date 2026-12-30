"""Build the self-contained local sticker extension. Requires the original Trial IPA."""
import os,subprocess,sys,struct,hashlib,plistlib,io,gzip,tarfile,uuid,json
from pathlib import Path
from assets import generate
here=Path(__file__).resolve().parent
os.chdir(here)
tools=Path(os.environ.get('TIETIE_TOOLS','iosbuild')).resolve()
sys.path.insert(0,str(tools))
from macholib.MachO import MachO
from macholib.SymbolTable import SymbolTable
sha=lambda b:hashlib.sha256(b).digest()
lib='TieTieQQ.dylib';ver='0.8.0'
native_id='@loader_path/.jbroot/Library/MobileSubstrate/DynamicLibraries/TieTieQQ.dylib'

def compile_plugin():
    os.environ['ZIG_GLOBAL_CACHE_DIR']=os.environ['ZIG_LOCAL_CACHE_DIR']=str(here/'cache')
    subprocess.run([str(tools/'ziglang/zig.exe'),'clang','-target','arm64-apple-ios16.0','-Oz','-Wall','-Wextra','-Wno-unused-parameter','-Werror','-fobjc-arc','-fblocks','-fobjc-exceptions','-fvisibility=hidden','-c','TieTieQQ.m','-o','TieTieQQ.o'],check=True)
    # Only the arm64 iOS imports used here are declared. The library does not ship stubs.
    libs={'System':['dyld_stub_binder'],'objc':[],'Foundation':[],'UIKit':[],'WebKit':[],'CoreFoundation':[],'UniformTypeIdentifiers':[],'ImageIO':[]}
    for _,raw in SymbolTable(MachO('TieTieQQ.o')).undefsyms:
        s=raw.decode()
        if s.startswith(('___stack','__NSConcrete','__Block_','__Unwind_','_memcpy','_memset','_sysctlbyname')):k='System'
        elif s.startswith('_CGImageSource'):k='ImageIO'
        elif s=='_CFRelease':k='CoreFoundation'
        elif 'objc_' in s or s.endswith('$_NSObject') or s.startswith(('_class_','_object_getIvar','_ivar_','_method_')):k='objc'
        elif '$_UI' in s or s.startswith('_UI'):k='UIKit'
        elif '$_WK' in s:k='WebKit'
        elif s=='_OBJC_CLASS_$_UTType':k='UniformTypeIdentifiers'
        elif s in ('___CFConstantStringClassReference','_OBJC_EHTYPE_$_NSException',
                    '_OBJC_CLASS_$_NSURL','_OBJC_CLASS_$_NSArray','_OBJC_CLASS_$_NSData','_OBJC_CLASS_$_NSDictionary',
                    '_OBJC_CLASS_$_NSMutableArray','_OBJC_CLASS_$_NSMutableDictionary',
                    '_OBJC_CLASS_$_NSTimer','_OBJC_CLASS_$_NSUserDefaults'):k='CoreFoundation'
        elif '$_NS' in s or s.startswith('_NS'):k='Foundation'
        else:raise RuntimeError(s)
        libs[k].append(s)
    Path('stub').mkdir(exist_ok=True)
    for k,syms in libs.items():
        ident={'System':'/usr/lib/libSystem.B.dylib','objc':'/usr/lib/libobjc.A.dylib'}.get(k,f'/System/Library/Frameworks/{k}.framework/{k}')
        Path('stub/lib'+k+'.tbd').write_text(f'''--- !tapi-tbd
tbd-version: 4
targets: [ arm64-ios ]
install-name: '{ident}'
exports:
  - targets: [ arm64-ios ]
    symbols: [ {', '.join(syms)} ]
...
''',encoding='ascii')
    link_plugin(lib,'@rpath/'+lib)

def link_plugin(filename,identity):
    libs=['System','objc','Foundation','UIKit','WebKit','CoreFoundation','UniformTypeIdentifiers','ImageIO']
    subprocess.run([os.environ.get('LLD',str(here/'rust-lld.exe')),'-flavor','darwin','-arch','arm64','-platform_version','ios','16.0','16.0','-headerpad','0x1000','-adhoc_codesign','-L./stub',*['-l'+k for k in libs],'-dylib','-install_name',identity,'-o',filename,'TieTieQQ.o'],check=True)

def verify_plugin(filename=lib,expected_identity='@rpath/'+lib,report_file='binary.json'):
    b=Path(filename).read_bytes();m=MachO(filename);h=m.headers[0]
    assert (h.header.cputype,h.header.cpusubtype,h.header.filetype)==(0x100000c,0,6)
    deps=[];sects={};segs=[];identity='';uid='';minos=0
    for a,cmd,t in h.commands:
        c=a.get_cmd_name()
        if c=='LC_BUILD_VERSION':minos=cmd.minos;assert cmd.platform==2
        if c=='LC_ID_DYLIB':identity=t.rstrip(bytes(1)).decode()
        if c=='LC_UUID':uid=str(uuid.UUID(bytes=cmd.uuid))
        if c=='LC_LOAD_DYLIB':deps.append(t.rstrip(bytes(1)).decode())
        if c=='LC_SEGMENT_64':
            segs.append(cmd)
            for sec in t:sects[sec.sectname.rstrip(bytes(1)).decode()]=sec
            assert cmd.vmaddr%16384==cmd.fileoff%16384==0
            if cmd.segname.startswith(b'__TEXT'): assert cmd.initprot==cmd.maxprot==5
    assert len(deps)==8 and all(x.startswith(('/usr/lib/','/System/Library/Frameworks/')) for x in deps)
    assert identity==expected_identity and minos==0x100000 and uid
    assert sects['__text'].offset>h.header.sizeofcmds+32+128
    fields={};init=None;imports=[]
    syms=SymbolTable(m)
    for sym,key in syms.nlists:
        if key==b'_ttStart':init=sym.n_value
        if key.startswith(b'_OBJC_IVAR_$_TTQQ607.'):
            s=next(v for v in segs if v.vmaddr<=sym.n_value<v.vmaddr+v.filesize)
            fields[key.decode().split('.')[-1]]=struct.unpack_from('<I',b,s.fileoff+sym.n_value-s.vmaddr)[0]
    assert len(fields)>=22 and len(fields)==len(set(fields.values())) and min(fields.values())>=8,fields
    assert init and sects['__text'].addr<=init<sects['__text'].addr+sects['__text'].size
    isec=sects['__init_offsets'];assert isec.size==4 and struct.unpack_from('<I',b,isec.offset)[0]==init
    for _,x in syms.undefsyms:imports.append(x.decode())
    for x in [b'com.tencent.mqq',b'9.1.25.607',b'chatContext',b'paste:',b'sendWisdomPicWithImageData:',b'NTFaceSendHandler',b'documentPicker:didPickDocumentsAtURLs:',b'GroupAIOChat.GroupAIOChatViewController',b'C2CAIOChat.C2CAIOChatViewController']:
        assert x+bytes(1) in b,x
    for x in [b'NSURLSession',b'NSURLConnection',b'peerUid',b'peerUin',b'dlopen',b'method_exchangeImplementations',b'QQHookByX',b'NTQQ_AntiRecall',b'MSHookFunction']:
        assert x+bytes(1) not in b,x
    assert Path('Panel.html').read_bytes()+bytes(1) in b
    for x in [b'UIAlertController',b'alertControllerWithTitle:',b'confirm:file:data:',b'tietie://',b'startURLSchemeTask:',b'setURLSchemeHandler:forURLScheme:']:
        assert x not in b,x
    for x in [b'imagePart:ticket:bytes:offset:',b"ttReceive('%@','%@')",b"img-src data: blob:",b"post('image'",b'0.8.0',b'parentViewController',b'NTAIOChat.NTAIOShortcutBarBaseView']:
        assert x in b,x
    for x in [b'TTQQDiagnostics',b'TieTieQQ-diagnostics.json',b'showDiagnostics',b'padRescueFrame',b'hostDiagnostics',b'copyDiagnostics',b'setUpFeatureSettingsSectionData',b'setupDataSource']:
        assert x not in b,x
    for x in [b'UIVisualEffectView',b'UIViewPropertyAnimator',b'openURL:options:completionHandler:',b'hw.machine',b'applyAppearance:',b'sortTile',b'choiceView',b'themeView',b'https://github.com/D1ongX/TieTieQQSticker']:
        assert x in b,x
    assert b'<select' not in b and b'type="color"' not in b
    for img in json.loads(Path('samples.json').read_text(encoding='utf8')):
        content=(Path('fixtures')/img['pack']/img['name']).read_bytes();assert sha(content).hex()==img['sha256'] and content in b
    cs,=[cmd for a,cmd,t in h.commands if a.get_cmd_name()=='LC_CODE_SIGNATURE']
    sb=b[cs.dataoff:];magic,total,n=struct.unpack_from('>3I',sb)
    assert magic==0xfade0cc0 and n==1 and total<=cs.datasize and len(sb)==cs.datasize
    kind,pos=struct.unpack_from('>II',sb,12);assert kind==0;cd=sb[pos:]
    magic,sz,vers,flags,offset,ident,special,count,limit,hs,ht,plat,power=struct.unpack_from('>9I4B',cd)
    assert magic==0xfade0c02 and flags&2 and limit==cs.dataoff and hs==32 and ht==2 and special==0
    page=1<<power;assert count==(limit+page-1)//page
    for i in range(count):assert sha(b[i*page:min((i+1)*page,limit)])==cd[offset+i*hs:offset+(i+1)*hs]
    report=dict(uuid=uid,bytes=len(b),sha256=sha(b).hex(),installName=identity,architecture='arm64',platform='iOS 16.0+',dependencies=deps,imports=imports,fields=fields,init=hex(init),signaturePages=count,pageBytes=page,embeddedImages=4,entitlements=False)
    Path(report_file).write_text(json.dumps(report,indent=2),encoding='utf8')
    print('arm64 iOS dylib:',len(b),'bytes,',len(fields),'fields,',count,'signed pages,',len(deps),'system libraries, init',hex(init),sha(b).hex())
    return b

def arc(files):
    data=io.BytesIO()
    with tarfile.open(fileobj=data,mode='w',format=tarfile.USTAR_FORMAT) as t:
        for name,(buf,mode) in files.items():
            m=tarfile.TarInfo(name);m.size=len(buf);m.mode=mode;m.uname='root';m.gname='wheel';m.mtime=1767225600;t.addfile(m,io.BytesIO(buf))
    return gzip.compress(data.getvalue(),mtime=0)

def member(name,buf):
    head=f'{name:<16}{1767225600:<12}{0:<6}{0:<6}{100644:<8}{len(buf):<10}'.encode()+bytes([96,10]);assert len(head)==60
    return head+buf+bytes([10])*(len(buf)%2)

def make_deb(out,content,arch,base):
    prefix=base+'Library/MobileSubstrate/DynamicLibraries/'
    scheme='RootHide' if arch=='iphoneos-arm64e' else 'Rootless'
    control=f'''Package: local.tietie.qq607
Name: TieTie QQ ({scheme})
Version: {ver}
Architecture: {arch}
Section: Tweaks
Maintainer: TieTie <local@example.invalid>
Author: TieTie
Depends: firmware (>= 16.0), ellekit | mobilesubstrate
Description: {scheme} local sticker panel for QQ 9.1.25.607, iOS 16 or later.
 Imports local pictures. A tap submits to the visible QQ chat in Send mode.
'''.encode()
    filt=plistlib.dumps({'Filter':{'Bundles':['com.tencent.mqq']}})
    ctrl={'./control':(control,0o644)};payload={prefix+lib:(content,0o755),prefix+'TieTieQQ.plist':(filt,0o644)}
    deb=out/f'TieTieQQ_{ver}_{arch}.deb';sig=b'!<arch>'+bytes([10]);hdr=b'2.0'+bytes([10]);members=[('debian-binary',None),('control.tar.gz',ctrl),('data.tar.gz',payload)]
    deb.write_bytes(sig+b''.join(member(name,arc(files) if files else hdr) for name,files in members))
    with deb.open('rb') as z:
        assert z.read(8)==sig
        for name,files in members:
            h=z.read(60);assert h[:16].strip()==name.encode();size=int(h[48:58]);data=z.read(size);z.read(size%2)
            if not files:assert data==hdr;continue
            with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as t:
                assert t.getnames()==list(files)
                for info in t:
                    assert info.isfile() and info.uid==info.gid==0 and (t.extractfile(info).read(),info.mode)==files[info.name]
        assert not z.read()
    print(deb.name,prefix,sha(deb.read_bytes()).hex())

if __name__=='__main__':
    out=Path(sys.argv[1] if len(sys.argv)>1 else 'dist');out.mkdir(exist_ok=True,parents=True)
    generate(os.environ.get('TRIAL_IPA','TieTieTrial-0.5.3-unsigned.ipa'));compile_plugin();content=verify_plugin();(out/lib).write_bytes(content)
    make_deb(out,content,'iphoneos-arm64','./var/jb/')
    native='TieTieQQ-roothide.dylib';link_plugin(native,native_id)
    native_content=verify_plugin(native,native_id,'binary-roothide.json')
    make_deb(out,native_content,'iphoneos-arm64e','./')
