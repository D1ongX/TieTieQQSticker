from metadata import *
a=Image('work/samples/QQ');d=a.d
base=a.base
srange=[(v,v+size,o-v) for n,v,_,o,size in a.segs if size]
def pos(v):
 if base<v<0x114353000:return v-base
 for lo,hi,delta in srange:
  if lo<=v<hi:return v+delta
 raise ValueError(hex(v))
def get(v,f='<Q'):return struct.unpack_from(f,d,pos(v))[0]
def st(v):
 if v==0:return ''
 p=pos(v);return d[p:d.find(b'\0',p,p+4096)].decode('utf8','replace')
def cl(v):return get(v+32)&~7
def cls(v):return st(get(cl(v)+24)) if v else '*'
def methods(v):
 if not v:return
 ent,n=struct.unpack_from('<II',d,pos(v));size=ent&0xfffc
 if size not in [12,24] or n>15000:return
 for i in range(n):
  z=v+8+i*size
  if size==24:k,t,impl=struct.unpack_from('<QQQ',d,pos(z))
  else:
   k,t,impl=struct.unpack_from('<iii',d,pos(z));k+=z;t+=z+4;impl+=z+8
   if not ent&0x40000000:k=get(k)
  yield (st(k),st(t),impl)
def classes():
 for (v,) in struct.iter_unpack('<Q',a.section('__objc_classlist')):
  try: yield cls(v),v
  except ValueError:pass
def cmeth(v):
 for prefix,org in [('-',v),('+',get(v))]:
  for k,t,impl in methods(get(cl(org)+32)):yield prefix+k,t,impl
def names(s):
 for n,v in classes():
  if re.search(s,n):
   print(n,hex(v),'extends',cls(get(v+8)))
   for k,t,i in cmeth(v): print(' ',k,t,hex(i))
if __name__=='__main__':
 if len(sys.argv)>1:names(sys.argv[1]);sys.exit()
 pats=re.compile(r'^.(?:sendCustomFace:|sendImageCustomFace:|send.*[Pp]aste.*[Ii]mage|sendGifWithoutThumb:|sendPic(?:With|Image|Data|ture)|pasteImage:|sendLocalImage:|actionInputbarSendPasteImage:|sendImageWith|sendImages?:|sendPhotoWith|didSelectCustomFace|.*(?:Send|send)(?:Emotion|Sticker))')
 targets=re.compile('^(QQ(?:Base|Group)?ChatViewController|QQInputbar|QQInputTextView(?:Controller)?|QQAIOInputbarItem|QQFacePanelController|QQBaseFacePanelController|QQInputbarButton|QQInputbarItem)$')
 err=0;hits=[];ls=[]
 for n,v in classes():
  try:
   yes=targets.search(n)
   if yes:ls.append(n+'  '+cls(get(v+8)))
   for k,t,i in cmeth(v):
    if yes:ls.append(f'  {k} {t} {i:x}')
    if pats.search(k):hits.append(f'{n} {k} {t} {i:x}')
  except ValueError:err+=1
 print('skipped',err);print('\n'.join(hits));Path('work/qqUI.txt').write_text('\n'.join(ls),encoding='utf8')

