# Executed inside the ARM64 test host. This module only changes the in-memory disk.
def latest(events,k='index'):return next(v for v,b in events if v['kind']==k)
def logs():return latest(post(action='logs'),'logs')['records']
def report(record,page=0):return latest(post(action='logs',id=record['id'],page=page),'report')['rows']
source=docs/'文件头';disk[source]=None
pics=[disk[root/t['pack']/t['name']] for t in ref]
for j,(name,newname) in enumerate([('图.bin','图.png'),('动图','动图.gif'),('照片.png','照片.jpg'),('发呆','发呆.webp')]):disk[source/name]=pics[j]
for j in range(71):disk[source/f'假图{j}.jpg']=b'GIF89a' if j else b'GIF89a'+bytes(20)
idx=latest(post(action='path',value='文件头'));assert '导入 4 张，失败 71 项，修正 4 个后缀' in idx['notice'],idx['notice']
for j,(name,newname) in enumerate([('图.bin','图.png'),('动图','动图.gif'),('照片.png','照片.jpg'),('发呆','发呆.webp')]):assert disk[root/source.name/newname]==disk[source/name]==pics[j]
row=logs()[0];assert row['pages']==2 and row['failed']==71
all_errors=report(row)+report(row,1);assert len(set(x['file'] for x in all_errors if x['reason']))==71
print('PASS header detection, extensionless and mislabeled PNG, JPEG, GIF, WebP, unchanged originals, 71 detailed failures in two pages.',flush=True)
for path in ['','..','Documents','Documents/../Other','/var/mobile','a//.foo','a\\b','贴贴/子目录','Documents/链接/子目录']:
    link=docs/'链接';disk[link]=None;links.add(link)
    assert latest(post(action='location',value=path,move=1),'locationResult')['error'] and root in disk,path
nextroot=docs/'图库'/'自定义';disk[nextroot.parent]=None;disk[nextroot]=None;disk[nextroot/ref[0]['pack']]=None
assert '已有' in latest(post(action='location',value='Documents/图库/自定义',move=1),'locationResult')['error']
del disk[nextroot/ref[0]['pack']];refuse_move.add(root/picked.name)
assert '还原' in latest(post(action='location',value='图库/自定义',move=1),'locationResult')['error']
refuse_move.clear();assert root/ref[0]['pack'] in disk and nextroot/ref[0]['pack'] not in disk
idx=latest(post(action='location',value='Documents/图库/自定义/',move=1));assert idx['location']=='图库/自定义' and root/source.name not in disk and nextroot/source.name/'动图.gif' in disk
assert latest(post(action='scan'))['location']=='图库/自定义'
idx=latest(post(action='location',value='贴贴',move=0));assert not idx['packs'] and nextroot/source.name/'动图.gif' in disk
idx=latest(post(action='location',value='图库/自定义',move=0));assert idx['packs'] and row in logs()
p=next(p for p in idx['packs'] if p['name']==source.name)
def remove(p):return latest(post(action='deletePack',token=p['token'],name=p['name'],settings='{}',recent='[]'),'deleteResult')
assert remove(dict(p,token='bogus'))['error']
assert remove(dict(p,name='other'))['error']
idx=latest(post(action='scan'));p=next(p for p in idx['packs'] if p['name']==source.name)
links.add(nextroot/source.name);assert remove(p)['error'] and nextroot/source.name/'动图.gif' in disk;links.remove(nextroot/source.name)
idx=latest(post(action='scan'));p=next(p for p in idx['packs'] if p['name']==source.name)
fake_ino[nextroot/source.name]='changed';assert remove(p)['error'];fake_ino.clear()
idx=latest(post(action='scan'));p=next(p for p in idx['packs'] if p['name']==source.name)
assert not remove(p)['error'] and not any((x==nextroot/source.name or nextroot/source.name in x.parents) for x in disk)
assert disk[source/'动图']==pics[1] and nextroot/picked.name in disk
idx=latest(post(action='location',value='贴贴',move=1));assert idx['location']=='贴贴' and root/picked.name in disk
print('PASS custom Documents paths, persistence, switch and migrate, conflicts, rollback, link/replaced-dir refusal, pack removal and originals.',flush=True)
# A pre-existing 0.7.1 tree can coexist with a destination of the same pack name.
defaults.pop('local.tietie.qq607.location.072',None);defaults.pop('local.tietie.qq607.root.072',None)
disk[old]=None;disk[old/picked.name]=None;disk[old/picked.name/'old.png']=original
idx=latest(post(action='scan'));assert disk[root/(picked.name+'（旧版 1）')/'old.png']==original and root/picked.name in disk
assert '同名包' in idx['notice'] and old/picked.name not in disk
print('PASS existing library merge: both packs retained on name conflict.')
if not os.environ.get('TT_STRESS'):exit(0)
# 45 files of 20 MiB each, with valid PNG chunks, exercise 900 MiB of byte accounting.
import binascii
bulk=docs/'超大包';disk[bulk]=None
chunk=b'ruSt'+bytes(limit-len(pics[0])-12)
largepng=pics[0][:-12]+struct.pack('>I',len(chunk)-4)+chunk+struct.pack('>I',binascii.crc32(chunk))+pics[0][-12:]
assert len(largepng)==limit
for j in range(45):disk[bulk/f'test{j}.gif']=largepng
for j in range(45,2601):disk[bulk/f'test{j}']=pics[0]
events=post(action='path',value='超大包');idx=latest(events);rec=logs()[0]
assert '导入 2601 张，失败 0 项' in idx['notice'] and rec['bytes']==limit*45+len(pics[0])*2556,rec
assert sum(x['kind']=='progress' for x,_ in events)>=80 and 'rows' not in idx
p=next(p for p in idx['packs'] if p['name']==bulk.name)
x=latest(post(action='page',token=p['token'],start=0,wants=['test2599.png'],order=['test2600.png']),'page')
assert len(x['rows'])==129 and x['count']==2601 and x['rows'][0]['name']=='test2600.png' and x['rows'][-1]['name']=='test2599.png',x['count']
x=latest(post(action='page',token=p['token'],start=2560),'page');assert len(x['rows'])==41
assert post(action='image',id=x['rows'][-1]['id'],ticket=7)[0][1]==pics[0]
print('PASS simulated import',rec['bytes'],'bytes, 2601 files, progress',sum(x['kind']=='progress' for x,_ in events),'callbacks. Last page, custom first item, cover lookup, last image read.',flush=True)

