from ui import *
def rel(v):return v+get(v,'<i') if get(v,'<i') else 0
def nom(v):return st(rel(v+8)) if v else '-'
def what(v):
 r=pos(v);tt=[]
 while d[r]:
  if 1<=d[r]<0x18:
   x=get(v+r-pos(v)+1,'<i')+v+r-pos(v)+1
   try:tt.append('['+nom(get(x) if d[r]==2 else x)+']')
   except:tt.append('<?>')
   r+=5
  else:tt.append(chr(d[r]));r+=1
 return ''.join(tt)
def desc(v):
 name=nom(v);par=nom(rel(v+4));f=rel(v+16);superclass=rel(v+20);print(par,name,hex(v),'metadata',hex(rel(v+12)),'extends',what(superclass) if superclass else '-', 'flags', hex(get(v,'<I')))
 if f:
  t,size,count=struct.unpack_from('HHI',d,pos(f)+8)
  for j in range(count):
   p=f+16+j*size;k=st(rel(p+8));x=rel(p+4);print(' ',k,what(x) if x else '-')
p0=a.sections['__swift5_types'][2];target=re.compile(sys.argv[1])
for j in range(a.sections['__swift5_types'][1]//4):
 try:
  v=rel(p0+j*4)
  if get(v,'<I')&31==16 and target.search(nom(v)):desc(v)
 except Exception as e:pass
