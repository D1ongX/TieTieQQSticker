"""Package this one local QQ 9.1.25.607 build with the local sticker extension.
The host needs a fresh valid signature after packaging. No credentials are used."""
from pathlib import Path
import os,hashlib,struct,zipfile,plistlib,copy,shutil,io,json,time
from metadata import Image
here=Path(__file__).resolve().parent
out=here/'release-0.7.3'
source=Path.home()/'Downloads'/'QQ_9.1.25_图层1.1.2.ipa'
target=out/'QQ-9.1.25.607-TieTie-0.7.3-needs-signing.ipa'
plugin=(out/'TieTieQQ.dylib').read_bytes();info=json.loads((here/'v073/binary.json').read_text(encoding='utf8'))
def hashfile(f):
    h=hashlib.sha256()
    while data:=f.read(2**20):h.update(data)
    return h.hexdigest()
with source.open('rb') as f:assert hashfile(f)=='cbd4de8e4529c577a0842715231d3fc8577688cee8e5a470b447fd647fab22da'
assert hashlib.sha256(plugin).hexdigest()==info['sha256']
app='Payload/QQ.app/';main=app+'QQ';embedded=app+'Frameworks/TieTieQQ.dylib'
image=Image(here/'samples/QQ');original=image.d;assert hashlib.sha256(original).hexdigest()=='4cc123b64c5fff3b84bb947689c33f4f9234c26ccc60b0e2f14d4e5ef3b7c4b9'
assert image.crypt==(32768,270712832,0) and image.ft==2 and image.sections['__text'][0]==0x8000
assert image.libs[-2:]==['@executable_path/QQHookByX.dylib','@executable_path/libsubstrate.dylib']
# Use an optional in-bundle dependency to preserve compatibility with the host layout.
prefix=bytearray(original[:0x8000]);count,l=struct.unpack_from('<II',prefix,16);assert (count,l)==(157,16520)
name=b'@executable_path/Frameworks/TieTieQQ.dylib'+bytes(1);n=(24+len(name)+7)//8*8
assert not any(prefix[32+l:]) and 32+l+n<0x8000 and name not in prefix
prefix[32+l:32+l+n]=struct.pack('<6I',0x80000018,n,24,0,0,0)+name.ljust(n-24,bytes(1))
struct.pack_into('<II',prefix,16,count+1,l+n)
assert prefix[24:32+l]==original[24:32+l] and len(prefix)==0x8000
print('Preparing QQ 9.1.25.607 with a local, optional framework dependency.',flush=True)
# Keep all original files and signed metadata for the user's normal re-signing flow.
# Only the main executable header changes. Normalize Unix execute bits on executables.
flagChanges=[];work=here/'packaged-073.tmp.ipa';deltas={}
with zipfile.ZipFile(source) as src, zipfile.ZipFile(work,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as dst:
    inf=plistlib.loads(src.read(app+'Info.plist'));assert inf['CFBundleVersion']=='9.1.25.607' and inf['CFBundleIdentifier']=='com.tencent.mqq'
    assert embedded not in src.namelist()
    exe={main,app+'QQHookByX.dylib',app+'libsubstrate.dylib'}
    for f in src.namelist():
        if f.endswith(('.framework/Info.plist','.appex/Info.plist')):
            md=plistlib.loads(src.read(f));b=md.get('CFBundleExecutable')
            if b:exe.add(f[:-10]+b)
        if f.endswith('.dylib'):exe.add(f)
    for f in src.infolist():
        dest=copy.copy(f)
        if f.filename in exe and (dest.external_attr>>16)&0o111==0:
            dest.create_system=3;dest.external_attr=(0o100755<<16)|(dest.external_attr&0xffff);flagChanges.append(f.filename)
        dest._compresslevel=4
        with src.open(f,'r') as srcfile,dst.open(dest,'w') as dstfile:
            if f.filename==main:
                assert srcfile.read(0x8000)==original[:0x8000];dstfile.write(prefix)
            shutil.copyfileobj(srcfile,dstfile,2**20)
    z=zipfile.ZipInfo(embedded,src.getinfo(main).date_time);z.create_system=3;z.external_attr=0o100755<<16;z.compress_type=zipfile.ZIP_DEFLATED;dst.writestr(z,plugin)
print('Checking all entries and executable contents',flush=True)
with zipfile.ZipFile(source) as src,zipfile.ZipFile(work) as dst:
    assert dst.namelist()==src.namelist()+[embedded];assert dst.read(embedded)==plugin
    for i in src.infolist():
        f=dst.getinfo(i.filename)
        if f.filename==main:continue
        assert f.CRC==i.CRC and f.file_size==i.file_size
        with dst.open(f) as x:
            while x.read(1024*1024):pass
    with dst.open(main) as f:
        p=f.read(0x8000);assert p==prefix;off=0x8000
        while chunk:=f.read(2**20):assert chunk==original[off:off+len(chunk)];off+=len(chunk)
        assert off==len(original)
    lo=32;deps=[]
    for i in range(struct.unpack_from('<I',p,16)[0]):
        t,sz=struct.unpack_from('<II',p,lo);assert sz>0 and not sz%8
        if t in (12,0x80000018):deps.append(p[lo+24:lo+sz].rstrip(bytes(1)).decode())
        lo+=sz
    assert deps==image.libs+[name[:-1].decode()] and lo==32+l+n
    assert dst.read(app+'QQHookByX.dylib')==(here/'samples/QQHookByX.dylib').read_bytes()
    assert dst.read(app+'Info.plist')==src.read(app+'Info.plist')
    assert all(dst.getinfo(f).external_attr>>16&0o111 for f in [main,embedded])
    print('Validated',len(dst.infolist()),'entries, retained original content after first header and existing third-party libraries.',flush=True)
with work.open('rb') as f:checksum=hashfile(f)
summary=dict(file=target.name,sha256=checksum,plugin=info['sha256'],unixExecuteBits=flagChanges,changedContent=[main],newFile=embedded,originals=13126,total=13127,requiresResigning=True)
(here/'integration073.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
work.replace(target);print(checksum,target.stat().st_size)
