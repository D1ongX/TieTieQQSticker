"""Test the compiled plugin's index, import, reader and WebKit callback code.
Only our dylib runs here. The runtime, Apple APIs, disk and queues are simulated.
"""
import os,struct,json,hashlib,base64,re,io
from pathlib import Path,PurePosixPath as P
from PIL import Image
import lief,unicorn as uc
from unicorn.arm64_const import UC_ARM64_REG_X0 as X, UC_ARM64_REG_SP as SP, UC_ARM64_REG_PC as PC, UC_ARM64_REG_LR as LR
from verify_pad import UI, check_layouts
os.chdir(Path(__file__).resolve().parent)
lib=Path(os.environ.get('TIETIE_VERIFY_LIB','TieTieQQ.dylib'));raw=lib.read_bytes();binary=lief.MachO.parse(str(lib));m=binary.at(0)
assert hashlib.sha256(raw).hexdigest()==json.loads(Path('binary-roothide.json' if 'roothide' in str(lib) else 'binary.json').read_text())['sha256']
vm=uc.Uc(uc.UC_ARCH_ARM64,uc.UC_MODE_ARM)
vm.mem_map(0,0xc200000);vm.mem_write(0,raw)
heap=0x200000;top=0xc1ff000;stop=0x1ff800
objects={0:None};pending=[];sent=[];fault=None;seen=set()
syms={s.name:s.value for s in m.symbols if s.value}
methods={k.split(' ',1)[1][:-1]:v for k,v in syms.items() if k.startswith('-[TTQQ607 ')}

def alloc(n):
    global heap
    addr=heap;heap+=(n+15)&~15;assert heap<top-0x100000;return addr

def buf(b):
    a=alloc(max(len(b),1));vm.mem_write(a,bytes(b));return a

def box(v):
    if v is None:return 0
    a=alloc(16);objects[a]=v;return a

def get(a):return objects[a]
def q(a):return int.from_bytes(vm.mem_read(a,8),'little')
def put(a,v):vm.mem_write(a,struct.pack('<Q',v))
def cstr(a):return bytes(vm.mem_read(a,180)).split(b'\0')[0].decode()
def items(a,n):return [q(a+8*i)for i in range(n)]
def plain(o):
    v=get(o)
    if isinstance(v,dict):return {k:plain(p)for k,p in v.items()}
    if isinstance(v,list):return [plain(p)for p in v]
    return v

def mapping(d):return box({k:(box([box(x) for x in v]) if isinstance(v,list) else box(v))for k,v in d.items()})
for r in m.relocations:
    if hasattr(r,'target'):put(r.address,r.target)
sec=m.get_section('__cfstring')
for a in range(sec.offset,sec.offset+sec.size,32):
    wide=q(a+8)==0x7d0;data=bytes(vm.mem_read(q(a+16),q(a+24)*(2 if wide else 1)))
    objects[a]=data.decode('utf-16-le' if wide else 'ascii')
imports={}
ui=UI(vm,box,get)
for binding in m.bindings:
    name=binding.symbol.name
    if name.startswith('_OBJC_CLASS_$_'):address=box(('class',name.split('$_')[-1]))
    elif name.startswith(('_NSFile','_NSURL')):
        address=alloc(8);put(address,box(name[1:]))
    elif name=='___stack_chk_guard':address=alloc(8);put(address,87654)
    else:
        address=0x100000+len(imports)*4;imports[address]=name
        vm.mem_write(address,bytes.fromhex('c0035fd6'))
    put(binding.address,address)

docs=P('/private/var/mobile/Containers/Data/Application/TEST/Documents')
old=docs/'CustomFace'/'贴贴';root=docs/'贴贴';disk={docs:None,old.parent:None,old:None};refuse_move=set();fake_ino={};defaults={};unreadable=set();links=set()
host=box('controller');web=box('window');queue=box('queue');msg=box('message');frame=box('frame');body=0
state={'blurAnimator':0,'glass':0,'panelTint':0,'blurDark':0,'epoch':7,'scanID':0,'busy':0,'web':web,'io':queue,'importing':0,'pending':0,'lastNotice':0,'lastReport':0,'book':0,'files':0,'usingPad':0}

def queue_block(ptr,*args):
    saved=buf(vm.mem_read(ptr,q(q(ptr+24)+8)));pending.append((q(saved+16),saved,*args))

def dispatch(o,sel,a,b,c,d):
    seen.add(sel)
    if o==0:return 0
    v=get(o)
    if sel in ('currentDevice','mainBundle','sharedApplication') and not ui.enabled:return o
    if sel=='objectForInfoDictionaryKey:':return box(device[get(a)])
    if sel in ('systemVersion','systemName','model'):return box(device[sel])
    if sel=='dictionary':return box({})
    if sel=='URLWithString:':return a
    if sel=='openURL:options:completionHandler:':
        assert not get(b);opened.append(get(a));queue_block(c,int(len(opened)>1));return 0
    if not ui.enabled:
        if sel=='colorWithRed:green:blue:alpha:':return box(ui.numbers(4))
        if sel in ('colorWithWhite:alpha:','clearColor'):return box(sel)
        if sel=='setBackgroundColor:':paints[o]=get(a);return 0
        if sel=='setEffect:':paints[o]=get(a);return 0
        if sel=='effectWithStyle:':return box(('blur',a))
        if sel=='initWithDuration:curve:animations:':
            assert ui.numbers(1)[0]==1 and a==3;queue_block(b);return box('animator')
        if sel=='state' and v=='animator':return 1
        if sel=='stopAnimation:':assert a==1;return 0
        if sel=='setFractionComplete:':paints['fraction']=ui.numbers(1)[0];return 0
    if ui.enabled:
        if o==host and sel in state:
            value=state[sel]
            if isinstance(value,tuple):return ui.return_numbers(*value)
            if isinstance(value,float):return ui.return_numbers(value)
            return value
        if v==('class','NSProcessInfo') and sel=='systemUptime':return ui.return_numbers(50)
        result=ui.dispatch(o,sel,a,b)
        if result is not None:return result
    if v=='TestQQ':
        if sel in ['init','alloc']:return o
        if sel=='respondsToSelector:':return 1
        if sel=='setContext:':state['target']=a;return 0
        if sel=='context':return state['target']
        if sel=='sendWisdomPicWithImageData:':submissions.append((state['target'],get(a)));return 0
    if sel=='chatTitle':return box('Mock Chat')
    if o==host:
        if sel=='live' and not ui.enabled:return 1
        if sel in state:return state[sel]
        if sel.startswith('set') and sel.endswith(':') and sel!='setStorage:':
            key=sel[3].lower()+sel[4:-1];assert key in state,key;state[key]=a;return 0
        if sel in methods:vm.reg_write(PC,methods[sel]);return o
    if o==msg:return {'webView':web,'body':body,'frameInfo':frame}[sel]
    if o==frame and sel=='isMainFrame':return 1
    if sel=='addOperationWithBlock:':queue_block(a);return 0
    if sel=='evaluateJavaScript:completionHandler:':
        sent.append(get(a))
        if b:queue_block(b,box(True),0)
        return 0
    if sel=='mainQueue':return queue
    if sel=='class':return o
    if sel=='isKindOfClass:':return int(isinstance(v,{'NSString':str,'NSNumber':int,'NSDictionary':dict,'NSArray':list}[get(a)[1]]))
    if sel in ('standardUserDefaults','defaultManager','processInfo','initWithFilePresenter:'):return o
    if sel in ('systemUptime','setWaitUntil:','stopAccessingSecurityScopedResource'):return 0
    if sel in ('isFileURL','startAccessingSecurityScopedResource'):return 1
    if sel=='coordinateReadingItemAtURL:options:error:byAccessor:':
        vm.reg_write(PC,q(d+16));vm.reg_write(X+1,a);return d
    if sel=='getResourceValue:forKey:error:':
        val=(disk[v] is not None and v not in links) if get(b)=='NSURLIsRegularFileKey' else len(disk[v] or b'')
        put(a,box(int(val)));return 1
    if sel=='date':return box('2026-12-30 12:00:00 +0000')
    if sel=='UUID':return box('test'+str(heap))
    if sel in ['description','UUIDString']:return o
    if sel=='arrayForKey:':return defaults.get(get(a),0)
    if sel=='moveItemAtURL:toURL:error:':
        src,dst=get(a),get(b)
        if dst in disk or src not in disk or dst.parent not in disk or src in refuse_move:return 0
        if disk[src] is not None:disk[dst]=disk.pop(src);return 1
        for p in list(disk):
            if p==src or src in p.parents:
                disk[dst/p.relative_to(src)]=disk.pop(p)
        return 1
    if sel=='removeItemAtURL:error:':
        src=get(a)
        if src not in disk:return 0
        for p in list(disk):
            if p==src or src in p.parents:del disk[p]
        return 1
    if sel=='enumeratorAtURL:includingPropertiesForKeys:options:errorHandler:':
        assert c==5;return box(iter([f for f in disk if f.parent==get(a) and not f.name.startswith('.')]))
    if sel=='nextObject':return box(next(v,None))
    if sel=='addEntriesFromDictionary:':v.update(get(a));return 0
    if sel=='removeObjectForKey:':v.pop(get(a),None);return 0
    if sel=='removeAllObjects':v.clear();return 0
    if sel=='sortedArrayUsingSelector:':return box(sorted(v,key=lambda s:[int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)',get(s))]))
    if sel=='writeToURL:atomically:':disk[get(a)]=v.copy();return 1
    if sel=='arrayWithContentsOfURL:':return box(disk.get(get(a)))
    if sel=='stringByDeletingPathExtension':return box(P(v).stem)

    if sel=='stringForKey:':return defaults.get(get(a),0)
    if sel=='setObject:forKey:':defaults[get(b)]=a;return 0
    if sel=='URLsForDirectory:inDomains:':assert (a,b)==(9,1);return box([box(docs)])
    if sel=='URLByAppendingPathComponent:isDirectory:':return box(v/get(a))
    if sel=='path':return box(str(v))
    if sel=='arrayWithObjects:count:':return box(items(a,b))
    if sel=='URLByResolvingSymlinksInPath':return o
    if sel=='fileURLWithPath:isDirectory:':return box(P(get(a)))
    if sel=='componentsSeparatedByString:':return box([box(s)for s in v.split(get(a))])
    if sel=='stringByAppendingString:':return box(v+get(a))
    if sel=='endEditing:':return 1
    if sel=='lastPathComponent':return box(v.name)
    if sel=='pathExtension':return box(P(v).suffix[1:])
    if sel=='lowercaseString':return box(v.lower())
    if sel=='attributesOfItemAtPath:error:':
        f=P(get(a))
        if f not in disk:return 0
        kind='SymbolicLink' if f in links else ('Directory' if disk[f] is None else 'Regular')
        return mapping({'NSFileType':'NSFileType'+kind,'NSFileModificationDate':len(disk),'NSFileSystemFileNumber':fake_ino.get(f,str(f)),'NSFileSize':len(disk[f] or b'')})
    if sel=='createDirectoryAtURL:withIntermediateDirectories:attributes:error:':
        f=get(a);assert f.parent in disk and not b and f not in disk;disk[f]=None;return 1
    if sel=='contentsOfDirectoryAtURL:includingPropertiesForKeys:options:error:':
        assert c==4;return box([box(f)for f in disk if f.parent==get(a) and not f.name.startswith('.')])
    if sel=='writeToURL:options:error:':
        f=get(a);assert b==2 and f not in disk and f.parent in disk;disk[f]=v;return 1
    if sel in ('dataWithContentsOfURL:','dataWithContentsOfURL:options:error:'):return 0 if get(a) in unreadable else box(disk.get(get(a)))
    if sel=='dataWithBytes:length:':return box(bytes(vm.mem_read(a,b)))
    if sel=='bytes':return buf(v[:16]) if len(v)>1000000 else buf(v)
    if sel in ('length','count'):return len(v)
    if sel=='new':return box([] if v[1] in ('NSMutableArray','NSArray') else {})
    if sel=='firstObject':return v[0] if v else 0
    if sel=='objectAtIndexedSubscript:':return v[a]
    if sel=='objectForKeyedSubscript:':return v.get(get(a),0)
    if sel=='setObject:forKeyedSubscript:':v[get(b)]=a;return 0
    if sel=='addObject:':v.append(a);return 0
    if sel=='isEqual:':return int(v==get(a))
    if sel=='hasPrefix:':return int(v.startswith(get(a)))
    if sel=='containsString:':return int(get(a)in v)
    if sel in ('unsignedLongLongValue','unsignedIntegerValue'):return int(v)
    if sel.startswith('numberWith'):return box(a)
    if sel=='dictionaryWithObjects:forKeys:count:':return box(dict(zip(map(get,items(b,c)),items(a,c))))
    if sel=='stringWithUTF8String:':return box(cstr(a))
    if sel=='stringWithFormat:':
        vals=iter(items(vm.reg_read(SP),get(a).count('%')))
        return box(re.sub(r'%(?:lu|@)',lambda m:str(get(next(vals))if m[0]=='%@' else next(vals)),get(a)))
    if sel=='dataWithJSONObject:options:error:':return box(json.dumps(plain(a),ensure_ascii=False,separators=(',',':')).encode())
    if sel=='base64EncodedStringWithOptions:':return box(base64.b64encode(v).decode())
    raise AssertionError((sel,str(v)[:100]))

def callback(vm,addr,size,user):
    global fault
    name=imports[addr];r=[vm.reg_read(X+i)for i in range(6)]
    try:
        if name=='_sysctlbyname':
            assert cstr(r[0])=='hw.machine' and r[3]==r[4]==0
            value=device['machine'].encode()+bytes(1);assert len(value)<=q(r[2]);vm.mem_write(r[1],value);put(r[2],len(value));vm.reg_write(X,0)
        elif name=='_CGImageSourceCreateWithData':vm.reg_write(X,r[0])
        elif name=='_CGImageSourceGetCount':
            try:
                v=get(r[0]);stream=io.BytesIO(v) if isinstance(v,bytes) else v.path
                with Image.open(stream) as pic:pic.verify()
                vm.reg_write(X,1)
            except Exception:vm.reg_write(X,0)
        elif name=='_CGImageSourceGetStatus':vm.reg_write(X,0)
        elif name in ('_CFRelease','_objc_retainAutoreleaseReturnValue','_objc_retainBlock'):pass
        elif name=='_objc_msgSend':vm.reg_write(X,dispatch(r[0],cstr(r[1]),*r[2:]))
        elif name=='_NSClassFromString' and get(r[0])=='NTFaceSendHandler':vm.reg_write(X,box('TestQQ'))
        elif name=='_NSClassFromString' and ui.enabled:vm.reg_write(X,ui.cls(get(r[0])))
        elif name=='_NSStringFromClass' and ui.enabled:vm.reg_write(X,box(get(r[0])[1]))
        elif name=='_class_getInstanceVariable' and ui.enabled:vm.reg_write(X,{'_rightLButton':1,'_rightRButton':2}.get(cstr(r[1]),0))
        elif name=='_object_getIvar' and ui.enabled:vm.reg_write(X,ui.views[r[0]].get(('','face','plus')[r[1]],0))
        elif name=='_objc_alloc_init' and get(r[0])=='TestQQ':pass
        elif name in ['_objc_storeStrong','_objc_storeWeak']:put(r[0],r[1])
        elif name=='_objc_loadWeakRetained':vm.reg_write(X,q(r[0]))
        elif name in ['_objc_alloc','__Block_object_dispose']:pass
        elif name not in ['_objc_retain','_objc_release','_objc_retainAutoreleasedReturnValue','_objc_autoreleaseReturnValue','_objc_autoreleasePoolPush','_objc_autoreleasePoolPop','_objc_retainAutorelease','_objc_unsafeClaimAutoreleasedReturnValue']:raise AssertionError(name)
    except Exception as e:fault=e;vm.emu_stop()
vm.hook_add(uc.UC_HOOK_CODE,callback,begin=0x100000,end=0x101000)

def run(addr,*args):
    vm.reg_write(SP,top);vm.reg_write(LR,stop)
    for i,v in enumerate(args):vm.reg_write(X+i,v)
    try:vm.emu_start(addr,stop,count=100000000)
    finally:
        if fault or vm.reg_read(PC)!=stop:
            print('PC',hex(vm.reg_read(PC)),'LR',hex(vm.reg_read(LR)))
        if fault:raise fault
    assert vm.reg_read(PC)==stop;return vm.reg_read(X)

def post(**values):
    global body
    sent.clear();body=mapping(values)
    run(methods['userContentController:didReceiveScriptMessage:'],host,0,0,msg)
    return drain()

def drain():
    while pending:run(*pending.pop(0))
    assert sent
    result=[]
    for code in sent:
        match=re.fullmatch(r"ttReceive\('([A-Za-z0-9+/=]+)','([A-Za-z0-9+/=]*)'\)",code);assert match
        result.append((json.loads(base64.b64decode(match[1])),base64.b64decode(match[2])))
    return result

def fetch(idx):
    assert idx['kind']=='index' and 'rows' not in idx
    rows=[];pages=[]
    for p in idx['packs']:
        first=post(action='page',token=p['token'],start=0)[0][0]
        pages.append(first);rows.extend([{k:r[k]for k in ('id','pack','name')} for r in first['rows']])
    idx['rows']=rows;idx['fixturePages']=pages;return idx

def encode(info):return "ttReceive('"+base64.b64encode(json.dumps(info).encode()).decode()+"','')"
def result_index(events):return fetch(next(p for p,b in events if p['kind']=='index'))
index=result_index(post(action='scan'));assert old not in disk and root in disk;assert index['kind']=='index' and len(index['rows'])==4
print('Embedded sample scan and seed:',len(index['rows']),'files')
ref=json.loads(Path('samples.json').read_text(encoding='utf8'))
for r in ref:assert hashlib.sha256(disk[root/r['pack']/r['name']]).hexdigest()==r['sha256']
assert index['rows']==[{k:t[k]for k in ['pack','name','id']}for t in ref]
capture={'index':encode(index),'images':{},'errors':{}}

def check(rows):
    for j,r in enumerate(rows):
        data=disk[root/r['pack']/r['name']];ticket=j+1
        responses=post(action='image',id=r['id'],ticket=ticket)
        assert b''.join(p for _,p in responses)==data,r
        fmt=Image.open(io.BytesIO(data)).format.lower()
        for k,(head,part) in enumerate(responses):
            assert head==dict(kind='image',ticket=ticket,id=r['id'],format=fmt if k==0 else '',offset=k*192*1024,length=len(data)),head
            assert 0<len(part)<=192*1024
        capture['images'][r['id']]=sent.copy()
check(index['rows'])
print('Byte-for-byte ARM64 image replies for all 4 bundled PNG/GIF/JPEG/WebP assets, including animation.')
picked=P('/picker/表情 #100% 🧋');disk[picked]=None
for i,r in enumerate(ref[:4]):disk[picked/(str(i)+' 贴纸 & #+.%.'+P(r['name']).suffix[1:].upper())]=disk[root/r['pack']/r['name']]
large=io.BytesIO();Image.frombytes('RGB',(480,400),hashlib.shake_256(b'test').digest(480*400*3)).save(large,'PNG')
disk[picked/'4 大图.png']=large.getvalue();disk[picked/'5 坏文件.png']=b'not a valid PNG file';disk[picked/'6 非图片.txt']=b'text'
disk[picked/'7 链接.png']=large.getvalue();links.add(picked/'7 链接.png')
assert 2*192*1024<len(large.getvalue())<3*192*1024
def pick():
    sent.clear();state.update(modal=box('picker'),waitUntil=0)
    run(methods['documentPicker:didPickDocumentsAtURLs:'],host,0,state['modal'],box([box(picked)]))
    result=result_index(drain());assert result['kind']=='index',result.get('text');return result
imported=pick();print('Folder import',imported['notice']);assert len(imported['rows'])==9
capture['imported']=encode(imported);check(imported['rows'])
assert len(capture['images']['p2_4294967300'])==3
assert all(disk[root/picked.name/f.name]==disk[f]for f in disk if f.parent==picked and f.name[0]<'5')
more=pick();assert '导入 0 张' in more['notice'] and len(more['rows'])==9
print('Folder reload',more['notice'])
def error(code,ident='p3_0'):
    response=post(action='image',id=ident,ticket=99)
    assert response==[({'kind':'image','id':ident,'ticket':99,'error':code},b'')],response[0][0]
    capture['errors'][code]=sent[0]
error('E01','p2_0')
f=root/ref[0]['pack']/ref[0]['name'];original=disk[f]
for path,code in [(root,'E02'),(f.parent,'E03'),(f,'E04')]:
    links.add(path);error(code);links.remove(path)
unreadable.add(f);error('E05');unreadable.remove(f)
disk[f]=b'invalid PNG contents';error('E06');disk[f]=original
assert post(action='image',id='p3_0',ticket=100)[0][1]==original
assert {'imagePart:ticket:bytes:offset:','evaluateJavaScript:completionHandler:','base64EncodedStringWithOptions:','dataWithContentsOfURL:','coordinateReadingItemAtURL:options:error:byAccessor:'}<=seen
assert 'URLByDeletingLastPathComponent' not in seen
import zipfile
with zipfile.ZipFile(os.getenv('TRIAL_IPA','TieTieTrial-0.5.3-unsigned.ipa')) as z:
    prior=[]
    for part in z.namelist():
        if '/Examples/' not in part or part.endswith('/'):continue
        target=root/part.split('/Examples/')[1]
        if target.parent.name=='00 传图测试':continue
        disk[target.parent]=None;disk[target]=z.read(part);prior.append(target)
assert len(prior)==36 and len(result_index(post(action='scan'))['rows'])==9
disk[prior[0]]=original;disk[prior[1].parent/'我的图.png']=original
assert len(result_index(post(action='scan'))['rows'])==11
print('Upgrade: hid 36 old sample files. Kept custom files and replacements.')
cfg='{"show":[],"names":true,"packs":["自定义"]}'
body=mapping({'action':'settings','value':cfg});run(methods['userContentController:didReceiveScriptMessage:'],host,0,0,msg)
assert post(action='scan')[0][0]['settings']==cfg
for path,folder in [('Documents/自定义',docs/'自定义'),('/picker/中文 空格',P('/picker/中文 空格'))]:
    disk[folder]=None;disk[folder/'图片.png']=original
    result=result_index(post(action='path',value=path))
    assert '导入 1 张' in result['notice'],result['notice']
    assert disk[root/folder.name/'图片.png']==original
for path in ['../invalid','Documents/没有这个包','Documents/CustomFace/贴贴','https://invalid/','/']:
    assert '导入 ' not in result_index(post(action='path',value=path))['notice']
print('Path imports: relative, absolute, Unicode, missing and overlapping directories. Settings persisted.')
limit=20*1024*1024;folder=docs/'大小边界';disk[folder]=None
disk[folder/'20.png']=original.ljust(limit,b'0');disk[folder/'over.png']=disk[folder/'20.png']+b'0'
res=result_index(post(action='path',value='大小边界'))
assert '导入 1 张，失败 1 项' in res['notice'] and root/'大小边界'/'over.png' not in disk
key=next(r['id'] for r in res['rows'] if r['pack']=='大小边界')
out=alloc(8);err=alloc(8);data=run(syms['_readImage'],get(state['files'])[key],out,err)
assert get(data)==disk[folder/'20.png'] and not q(err)
print('Size boundary: accepted and read 20971520 bytes; skipped 20971521 bytes.')
submissions=[];fake=box('Chat A');state.update(owner=box('mock owner'),pinned=fake,modal=0,lastAction=0)
def visible_chat(vm,addr,size,unused):
    if not ui.enabled:vm.reg_write(X,fake);vm.reg_write(PC,vm.reg_read(LR))
vm.hook_add(uc.UC_HOOK_CODE,visible_chat,begin=methods['currentChat'],end=methods['currentChat'])
key=res['rows'][0]['id']
sent.clear();state['pending']=box(key)
run(methods['sendCurrent:data:'],host,0,state['pending'],box(original))
assert drain()[0][0]['status']=='submitted' and submissions==[(fake,original)]
sent.clear();state['pending']=box(key);state['pinned']=box('Chat B')
run(methods['sendCurrent:data:'],host,0,state['pending'],box(original))
assert drain()[0][0]['status']=='changed' and len(submissions)==1
print('Direct dispatch: one call to simulated handler, no additional call for mismatched chat.')
# Exercise the actual message bridge with changing device/Info.plist data.
paints={};opened=[]
for model,system,version,short,build in [('iPhone12,3','iOS','16.2','9.1.25','9.1.25.607'),('iPad99,5','iPadOS','18.4','9.9.9','444')]:
    device=dict(machine=model,systemName=system,systemVersion=version,model='fallback',CFBundleShortVersionString=short,CFBundleVersion=build)
    assert post(action='about')[0][0]==dict(kind='about',machine=model,system=system,os=version,version=short,build=build)
def command(**values):
    global body
    sent.clear();body=mapping(values);run(methods['userContentController:didReceiveScriptMessage:'],host,0,0,msg)
    while pending:run(*pending.pop(0))
    assert not sent
command(action='project',url='https://invalid.example/')
assert opened==['x-safari-https://github.com/D1ongX/TieTieQQSticker','https://github.com/D1ongX/TieTieQQSticker']
state.update(card=box('card'),line=box('grip'),glass=box('glass'),panelTint=box('tint'))
for dark,blur,clear in [(1,47,74),(1,100,99),(1,37,40),(0,68,0),(0,0,100)]:
    command(action='appearance',glass=1,blur=blur,clear=clear,dark=dark,rgb=0x1324ff)
    assert abs(paints[state['panelTint']][3]-(1-clear/100))<1e-6
    if blur:assert paints[state['glass']]==('blur',1+dark) and abs(paints['fraction']-blur/100)<1e-6
    else:assert not state['blurAnimator'] and paints[state['glass']]==None
command(action='appearance',glass=0,blur=42,clear=100,dark=0,rgb=0xffffff)
assert not state['blurAnimator'] and paints[state['panelTint']]==(1,1,1,1)
state.update(card=0,line=0,glass=0,panelTint=0)
print('PASS runtime OS, model and QQ version; fixed project URL and fallback; blur, tint, clear, dark/light and reset messages.')
if os.environ.get('TT_REAL'):exec(Path('verify_real.py').read_text())
if os.environ.get('TT_STORAGE'):exec(Path('verify_storage.py').read_text())
def mock_key_window(vm,addr,size,unused):
    vm.reg_write(X,ui.window);vm.reg_write(PC,vm.reg_read(LR))
vm.hook_add(uc.UC_HOOK_CODE,mock_key_window,begin=syms['_keyWindow'],end=syms['_keyWindow'])
check_layouts(ui,run,syms,methods,state,host,alloc,q)
capture['sha256']=hashlib.sha256(raw).hexdigest()
Path('wire.json').write_text(json.dumps(capture,separators=(',',':')),encoding='utf8')
print('PASS: compiled ARM64 scan, import, duplicate detection, 9 image responses including three-part PNG, E01-E06 and recovery.')
print('Mocked Objective-C runtime, Foundation, queues and WKWebView. No live iOS or QQ.')

