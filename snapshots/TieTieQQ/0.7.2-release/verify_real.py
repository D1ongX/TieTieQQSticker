# Loads no modules or scripts from the sticker directory. All host writes stay
# under a unique scratch folder in the current build workspace.
import tempfile,collections,gc,warnings
source_root=Path(os.environ['STICKER_SOURCE']).resolve(strict=True)
assert source_root.name=='new_emotion'
def snapshot():
    return {p.relative_to(source_root).as_posix():[p.stat().st_size,p.stat().st_mtime_ns,hashlib.sha256(p.read_bytes()).hexdigest()] for p in source_root.rglob('*') if p.is_file() and not p.is_symlink()}
before=snapshot();data_root=P('/selected/new_emotion');disk[data_root]=None
class DiskAsset:
    def __init__(self,file,source=None):self.path=file;self.length=file.stat().st_size;self.source=source
    def __len__(self):return self.length
    def __eq__(self,o):return isinstance(o,DiskAsset) and self.length==o.length and self.path.read_bytes()==o.path.read_bytes()
    def __getitem__(self,k):
        with self.path.open('rb') as file:return file.read(k.stop)
for name in before:
    p=source_root/name;assert p.resolve().is_relative_to(source_root) and not p.is_symlink()
    disk[(data_root/name).parent]=None;disk[data_root/name]=DiskAsset(p,name)
expected=collections.Counter(h for k,(size,mtime,h) in before.items() if '/' in k)
print('Read-only input',len(before),'files,',sum(expected.values()),'images. Running compiled import...',flush=True)
old_dispatch=dispatch
with tempfile.TemporaryDirectory(dir=str(Path('..').resolve()),prefix='qq072-simulation-') as td:
    scratch=Path(td).resolve();assert scratch.parent==Path('..').resolve() and not scratch.is_relative_to(source_root)
    def output(f):
        p=scratch/str(f.relative_to(root));assert p.resolve().is_relative_to(scratch)
        return p
    def dispatch(o,sel,a,b,c,d):
        v=get(o) if o else None
        if sel=='bytes' and isinstance(v,DiskAsset):return buf(v[:16])
        if sel=='writeToURL:options:error:' and isinstance(v,DiskAsset):
            dest=get(a);out=output(dest);assert b==2 and not out.exists()
            out.parent.mkdir(exist_ok=True,parents=True)
            with out.open('xb') as h:h.write(v.path.read_bytes())
            disk[dest]=DiskAsset(out,v.source);return 1
        if sel=='moveItemAtURL:toURL:error:' and isinstance(disk.get(get(a)),DiskAsset):
            src,dest=get(a),get(b);p=output(src);z=output(dest);assert not z.exists() and p==disk[src].path
            p.rename(z);disk[dest]=DiskAsset(z,disk.pop(src).source);return 1
        if sel=='attributesOfItemAtPath:error:':
            path=P(get(a))
            if path.is_relative_to(root) and path not in disk and len(path.parts)>len(root.parts)+1:
                p=output(path)
                if p.is_file():return mapping({'NSFileType':'NSFileTypeRegular','NSFileSize':p.stat().st_size})
        return old_dispatch(o,sel,a,b,c,d)
    events=post(action='path',value=str(data_root));idx=next(x for x,b in events if x['kind']=='index')
    print(idx['notice'],len([x for x,b in events if x['kind']=='progress']),'progress messages',flush=True)
    history=post(action='logs')[0][0]['records'][0];report=post(action='logs',id=history['id'],page=0)[0][0]
    print('Failure report',report['rows'][:5],flush=True)
    assert {e['file'].split('/')[-1] for e in report['rows']}=={k for k in before if '/' not in k}
    assert history['failed']==3 and history['bytes']==906457922
    assert '导入 2312 张，失败 3 项，修正 733 个后缀' in idx['notice']
    actual=collections.Counter();formats=collections.Counter();renamed=0;packs=set()
    for f in scratch.rglob('*'):
        if not f.is_file():continue
        assert not f.name.startswith('.')
        name=f.relative_to(scratch).as_posix();a=disk[root/name];h=hashlib.sha256(f.read_bytes()).hexdigest()
        assert h==before[a.source][2];actual[h]+=1;packs.add(f.parent.name);renamed+=f.name!=P(a.source).name
        with Image.open(f) as im:
            fmt=im.format.lower().replace('jpeg','jpg');assert fmt==f.suffix[1:].lower().replace('jpeg','jpg');formats[fmt]+=1
            im.load()
    assert actual==expected and len(packs)==46 and renamed in (733,734,735)
    print('Actual output verified by file hashes and first frame decoding:',formats,'in',len(packs),'packs. Name conflicts retained:',len(list(scratch.rglob('* (2).*'))),flush=True)
    assert len(list(scratch.rglob('* (2).*')))==2
assert not scratch.exists();disk.clear();gc.collect()
current=snapshot()
assert current==before
print('PASS all source paths, sizes, modification times and SHA-256 hashes unchanged; scratch directory removed.',flush=True)
exit(0)
