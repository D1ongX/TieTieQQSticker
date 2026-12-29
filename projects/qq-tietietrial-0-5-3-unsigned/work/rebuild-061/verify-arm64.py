"""Test the compiled plugin's index, import, reader and WebKit callback code.
Only our dylib runs here. The runtime, Apple APIs, disk and queues are simulated.
"""
import os,struct,json,hashlib,base64,re,io
from pathlib import Path,PurePosixPath as P
from PIL import Image
import lief,unicorn as uc
from unicorn.arm64_const import UC_ARM64_REG_X0 as X, UC_ARM64_REG_SP as SP, UC_ARM64_REG_PC as PC, UC_ARM64_REG_LR as LR
os.chdir(Path(__file__).resolve().parent)
lib=Path('TieTieQQ.dylib');raw=lib.read_bytes();binary=lief.MachO.parse(str(lib));m=binary.at(0)
assert hashlib.sha256(raw).hexdigest()==json.loads(Path('binary.json').read_text())['sha256']
vm=uc.Uc(uc.UC_ARCH_ARM64,uc.UC_MODE_ARM)
vm.mem_map(0,0x4200000);vm.mem_write(0,raw)
heap=0x200000;top=0x41ff000;stop=0x1ff800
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

def mapping(d):return box({k:box(v)for k,v in d.items()})
for r in m.relocations:
    if hasattr(r,'target'):put(r.address,r.target)
sec=m.get_section('__cfstring')
for a in range(sec.offset,sec.offset+sec.size,32):
    wide=q(a+8)==0x7d0;data=bytes(vm.mem_read(q(a+16),q(a+24)*(2 if wide else 1)))
    objects[a]=data.decode('utf-16-le' if wide else 'ascii')
imports={}
for binding in m.bindings:
    name=binding.symbol.name
    if name.startswith('_OBJC_CLASS_$_'):address=box(('class',name.split('$_')[-1]))
    elif name.startswith('_NSFile'):
        address=alloc(8);put(address,box(name[1:]))
    elif name=='___stack_chk_guard':address=alloc(8);put(address,87654)
    else:
        address=0x100000+len(imports)*4;imports[address]=name
        vm.mem_write(address,bytes.fromhex('c0035fd6'))
    put(binding.address,address)

docs=P('/private/var/mobile/Containers/Data/Application/TEST/Documents')
root=docs/'CustomFace'/'贴贴';disk={docs:None};defaults={};unreadable=set();links=set()
host=box('controller');web=box('window');queue=box('queue');msg=box('message');frame=box('frame');body=0
state={'epoch':7,'scanID':0,'busy':0,'web':web,'io':queue,'importing':0,'pending':0,'lastNotice':0,'files':0}

def queue_block(ptr,*args):
    saved=buf(vm.mem_read(ptr,q(q(ptr+24)+8)));pending.append((q(saved+16),saved,*args))

def dispatch(o,sel,a,b,c,d):
    seen.add(sel)
    if o==0:return 0
    v=get(o)
    if o==host:
        if sel in state:return state[sel]
        if sel.startswith('set') and sel.endswith(':'):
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
    if sel=='isKindOfClass:':return int(isinstance(v,{'NSString':str,'NSNumber':int,'NSDictionary':dict}[get(a)[1]]))
    if sel in ('standardUserDefaults','defaultManager','processInfo','initWithFilePresenter:'):return o
    if sel in ('systemUptime','setWaitUntil:','stopAccessingSecurityScopedResource'):return 0
    if sel in ('isFileURL','startAccessingSecurityScopedResource'):return 1
    if sel=='coordinateReadingItemAtURL:options:error:byAccessor:':
        vm.reg_write(PC,q(d+16));vm.reg_write(X+1,a);return d
    if sel=='stringForKey:':return defaults.get(get(a),0)
    if sel=='setObject:forKey:':defaults[get(b)]=a;return 0
    if sel=='URLsForDirectory:inDomains:':assert (a,b)==(9,1);return box([box(docs)])
    if sel=='URLByAppendingPathComponent:isDirectory:':return box(v/get(a))
    if sel=='path':return box(str(v))
    if sel=='lastPathComponent':return box(v.name)
    if sel=='pathExtension':return box(P(v).suffix[1:])
    if sel=='lowercaseString':return box(v.lower())
    if sel=='attributesOfItemAtPath:error:':
        f=P(get(a))
        if f not in disk:return 0
        kind='SymbolicLink' if f in links else ('Directory' if disk[f] is None else 'Regular')
        return mapping({'NSFileType':'NSFileType'+kind,'NSFileSize':len(disk[f] or b'')})
    if sel=='createDirectoryAtURL:withIntermediateDirectories:attributes:error:':
        f=get(a);assert f.parent in disk and not b and f not in disk;disk[f]=None;return 1
    if sel=='contentsOfDirectoryAtURL:includingPropertiesForKeys:options:error:':
        assert c==4;return box([box(f)for f in disk if f.parent==get(a) and not f.name.startswith('.')])
    if sel=='writeToURL:options:error:':
        f=get(a);assert b==2 and f not in disk and f.parent in disk;disk[f]=v;return 1
    if sel=='dataWithContentsOfURL:':return 0 if get(a) in unreadable else box(disk.get(get(a)))
    if sel=='dataWithBytes:length:':return box(bytes(vm.mem_read(a,b)))
    if sel=='bytes':return buf(v)
    if sel in ('length','count'):return len(v)
    if sel=='new':return box([] if v[1]=='NSMutableArray' else {})
    if sel=='firstObject':return v[0] if v else 0
    if sel=='objectAtIndexedSubscript:':return v[a]
    if sel=='objectForKeyedSubscript:':return v.get(get(a),0)
    if sel=='setObject:forKeyedSubscript:':v[get(b)]=a;return 0
    if sel=='addObject:':v.append(a);return 0
    if sel=='isEqual:':return int(v==get(a))
    if sel=='hasPrefix:':return int(v.startswith(get(a)))
    if sel=='containsString:':return int(get(a)in v)
    if sel=='unsignedLongLongValue':return int(v)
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
        if name=='_objc_msgSend':vm.reg_write(X,dispatch(r[0],cstr(r[1]),*r[2:]))
        elif name=='_objc_storeStrong':put(r[0],r[1])
        elif name in ['_objc_alloc','__Block_object_dispose']:pass
        elif name not in ['_objc_retain','_objc_release','_objc_retainAutoreleasedReturnValue','_objc_autoreleaseReturnValue','_objc_autoreleasePoolPush','_objc_autoreleasePoolPop','_objc_retainAutorelease','_objc_unsafeClaimAutoreleasedReturnValue']:raise AssertionError(name)
    except Exception as e:fault=e;vm.emu_stop()
vm.hook_add(uc.UC_HOOK_CODE,callback,begin=0x100000,end=0x101000)

def run(addr,*args):
    vm.reg_write(SP,top);vm.reg_write(LR,stop)
    for i,v in enumerate(args):vm.reg_write(X+i,v)
    try:vm.emu_start(addr,stop,count=3000000)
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

index=post(action='scan')[0][0];assert index['kind']=='index' and len(index['rows'])==40
print('Embedded sample scan and seed:',len(index['rows']),'files')
ref=json.loads(Path('samples.json').read_text(encoding='utf8'))
for r in ref:assert hashlib.sha256(disk[root/r['pack']/r['name']]).hexdigest()==r['sha256']
assert index['rows']==[{k:t[k]for k in ['pack','name','id']}for t in ref]
capture={'index':sent[0],'images':{},'errors':{}}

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
print('Byte-for-byte ARM64 image replies for all 40 bundled PNG/GIF/JPEG/WebP assets, including animation.')
picked=P('/picker/表情 #100% 🧋');disk[picked]=None
for i,r in enumerate(ref[:4]):disk[picked/(str(i)+' 贴纸 & #+.%.'+P(r['name']).suffix[1:].upper())]=disk[root/r['pack']/r['name']]
large=io.BytesIO();Image.frombytes('RGB',(480,400),hashlib.shake_256(b'test').digest(480*400*3)).save(large,'PNG')
disk[picked/'4 大图.png']=large.getvalue();disk[picked/'5 坏文件.png']=b'not a valid PNG file';disk[picked/'6 非图片.txt']=b'text'
disk[picked/'7 链接.png']=large.getvalue();links.add(picked/'7 链接.png')
assert 2*192*1024<len(large.getvalue())<3*192*1024
def pick():
    sent.clear();state.update(modal=box('picker'),waitUntil=0)
    run(methods['documentPicker:didPickDocumentsAtURLs:'],host,0,state['modal'],box([box(picked)]))
    result=drain()[-1][0];assert result['kind']=='index',result.get('text');return result
imported=pick();print('Folder import',imported['notice']);assert len(imported['rows'])==45
capture['imported']=sent[-1];check(imported['rows'])
assert len(capture['images']['p2_44'])==3
assert all(disk[root/picked.name/f.name]==disk[f]for f in disk if f.parent==picked and f.name[0]<'5')
more=pick();assert '导入 0 张' in more['notice'] and len(more['rows'])==45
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
capture['sha256']=hashlib.sha256(raw).hexdigest()
Path('wire.json').write_text(json.dumps(capture,separators=(',',':')),encoding='utf8')
print('PASS: compiled ARM64 scan, import, duplicate detection, 45 image responses including three-part PNG, E01-E06 and recovery.')
print('Mocked Objective-C runtime, Foundation, queues and WKWebView. No live iOS or QQ.')
