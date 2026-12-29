from ui import *
from capstone import *
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
ptr=a.sections['__objc_stubs'][2]
seg=list(a.sections.items());table={}
p=32
for i in range(len(a.flags)):
 t,l=struct.unpack_from('II',d,p)
 if t==2:sy0,nsyms,s0,ssz=struct.unpack_from('4I',d,p+8)
 if t==11:ind,nind=struct.unpack_from('II',d,p+56)
 if t==25:
  for j in range(get(base+p+64,'<I')):
   h=p+72+j*80;name=d[h:h+16].rstrip(b'\0').decode('utf8','replace')
   if name=='__stubs':r1,r2=struct.unpack_from('II',d,h+68)
 p+=l
for i in range(a.sections['__stubs'][1]//r2):
 v=a.sections['__stubs'][2]+i*r2
 idx=struct.unpack_from('I',d,ind+4*(i+r1))[0];
 if idx>=nsyms:continue
 z=s0+struct.unpack_from('I',d,sy0+idx*16)[0];table[v]=d[z:d.find(b'\0',z)].decode(errors='replace')
def adrp(v):
 e=get(v,'<I');delta=((e>>29)&3)|((e>>3)&0x1ffffc);delta-=0x200000 if delta&0x100000 else 0
 e=get(v+4,'<I');return (v&~4095)+delta*4096+((e>>10)&0xfff)*8
def name(v):
 if v in table:return table[v]
 if ptr<=v<ptr+a.sections['__objc_stubs'][1]:return st(get(adrp(v)))
 if not v:return ''
 try:
  for k,(o,n,z) in seg:
   if z<=v<z+n:
    if k in ['__objc_classrefs','__objc_superrefs']:return 'cls:'+cls(get(v))
    if k=='__objc_selrefs':return st(get(v))
    if k=='__cfstring':return '@'+st(get(v+16))[:100]
    if k in ['__cstring','__objc_methname','__objc_classname']:return st(v)[:100]
    return k if k!='__text' else ''
 except:pass
 return ''
def see(p,l):
 regs={};print('---',hex(p),hex(l));
 for v,size,mn,op in md.disasm_lite(d[pos(p):pos(p)+l],p):
  what='';r='';parts=op.split(', ')
  if mn=='adrp':regs[parts[0]]=int(parts[1][1:],0)
  if mn in ['b','bl','adr']:r=int(parts[-1][1:],0)
  if mn in ['add','ldr','ldrsw','ldrb'] and len(parts)>=2 and parts[1].strip('[]') in regs:
   try:r=regs[parts[1].strip('[]')]+(int(parts[-1].strip('#]'),0) if len(parts)>2 else 0)
   except:pass
  if r:what=name(r)
  print('%09x %-6s %-32s %s'%(v,mn,op,what))
if __name__=='__main__':
 for arg in sys.argv[1:]:
  v,z=map(lambda x:int(x,16),arg.split(':'));see(v,z-v if z>base else z)
