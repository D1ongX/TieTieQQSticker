from metadata import *
import lief,json
bin=Path('work/release-0.7.0/TieTieQQ.dylib');container=lief.MachO.parse(str(bin));q=container.at(0);assert lief.MachO.check_layout(q)[0];expected=set(json.loads(Path('work/v070/binary.json').read_text())['imports']);print('imports:',len(expected));
def linkage(h):
 j=32;by={};deps=[]
 for t in h.flags:
  l=struct.unpack_from('I',h.d,j+4)[0]
  if t in [12,0x80000018,0x8000001f,0x80000023]:deps.append(h.d[j+24:j+l].rstrip(bytes(1)).decode())
  if t==2:sym,n,st,sz=struct.unpack_from('4I',h.d,j+8)
  if t==11:first,count=struct.unpack_from('2I',h.d,j+24)
  j+=l
 for z in range(sym+first*16,sym+(first+count)*16,16):
  o,ty,sec,desc=struct.unpack_from('<IBBH',h.d,z);s=h.d[st+o:h.d.find(bytes(1),st+o,st+o+100)].decode(errors='replace');idx=(desc>>8)-1
  if s in expected and idx>=0 and idx<len(deps):by[s]=deps[idx]
 return by
qq=linkage(Image('work/samples/QQ'));plugin=linkage(Image(bin));print('unmatched',expected-set(qq),expected-set(plugin));print('different library',[(x,plugin[x],qq.get(x))for x in plugin if plugin[x]!=qq.get(x)][:30]);assert set(qq)==set(plugin)==expected
assert qq==plugin
print('independent layout:',lief.MachO.check_layout(q)[0]);print('validation finished');Path('work/abi070.json').write_text(json.dumps(dict(qq=qq,plugin=plugin,layout=True),indent=1),encoding='utf8')
