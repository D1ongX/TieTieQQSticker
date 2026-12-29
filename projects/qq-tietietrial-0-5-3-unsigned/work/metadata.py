import sys,struct,mmap,pathlib,re,os,hashlib
from pathlib import Path
class Image:
 def __init__(self,filename):
  self.file=open(filename,'rb');self.d=d=mmap.mmap(self.file.fileno(),0,access=mmap.ACCESS_READ)
  t,_,_,self.ft,n,sz=struct.unpack_from('<6I',d);assert t==0xfeedfacf
  self.sections={};self.libs=[];self.crypt='-';p=32;self.segs=[];self.flags=[]
  for i in range(n):
   t,l=struct.unpack_from('<II',d,p);self.flags.append(t)
   if t==25:
    seg=d[p+8:p+24].rstrip(b'\0').decode();va,vsize,off,size,_,_,m=struct.unpack_from('<4Q3I',d,p+24);self.segs.append((seg,va,vsize,off,size))
    if seg=='__TEXT':self.base=va
    for j in range(m):
     h=p+72+80*j;name=d[h:h+16].rstrip(b'\0').decode('utf8','replace');addr,length,o=struct.unpack_from('<QQI',d,h+32);self.sections[name]=(o,length,addr)
   elif t in [12,13,0x80000018,0x8000001f]:self.libs.append(d[p+24:p+l].rstrip(b'\0').decode())
   elif t==44:self.crypt=struct.unpack_from('<3I',d,p+8)
   p+=l
 def section(self,name):
  if name not in self.sections:return b''
  o,l,a=self.sections[name];return self.d[o:o+l]
 def strings(self,k):return [s.decode('utf8','replace') for s in self.section(k).split(b'\0') if s]
if __name__=='__main__':
 Path('work/meta').mkdir(exist_ok=True)
 for f in Path('work/samples').iterdir():
  a=Image(f);print(f.name,a.crypt,hex(a.base),'fixups',0x80000034 in a.flags,[l for l in a.libs if 'substrate' in l.lower() or 'hook' in l.lower()]);print(hashlib.sha256(a.d).hexdigest()[:16])
  if f.name=='QQ':print([(k,hex(o),hex(l)) for k,(o,l,va) in a.sections.items() if 'objc' in k or k.startswith('__swift5_ty')])
  for k in ['__objc_classname','__objc_methname','__cstring']:
   s=a.strings(k);Path('work/meta',f.name+k+'.txt').write_text('\n'.join(s),encoding='utf8');print(k,len(s))
   if f.suffix=='.dylib':print(' '.join(x for x in s if re.search(r'face(?!book)|sticker|emot|emoji|input(bar|view|tool|text)|aio[a-z]|chatt(ing|ool)|pasteImage|Send(Pic|Image)|chatView|CustomFace|贴贴|表情',x,re.I) and len(x)<140)[:2300])


