from ui import *
def ivars(v):
 p=get(cl(v)+48)
 if not p:return
 size,n=struct.unpack_from('II',d,pos(p));
 for j in range(n):
  h=p+8+j*size;addr=get(h);yield st(get(h+8)), st(get(h+16)) if get(h+16) else '?',get(addr,'<I') if addr else -1
if __name__=='__main__':
 pat=re.compile(r'^(?:-faceSendHandler|-pasteImage2TextView:|-emojiRichBoardSend.*|-actionInputbarSendPasteImage:|-didTapCellSendImageCustomFace:|.sendImageCustomFace:|.sendCustomFaceWithModel:|.[^:]*[pP]aste[Ii]mage|.[^:]*[sS]end.*[iI]mage[Dd]ata:|.getAIOChatContext|.sendWisdomPic|.sendCustomFace:|.sendHotPicGifImgUseForward:)');want=re.compile(sys.argv[1]) if len(sys.argv)>1 else None
 for n,v in classes():
  try:
   if want:
    if not want.search(n):continue
    print(n,hex(v),cls(get(v+8)))
    for k,t,i in cmeth(v):print(' ',k,t,hex(i))
    for k,t,o in ivars(v):print(' .',k,t,hex(o))
   else:
    if re.search(r'NTAIOInputBar|AIO.*(?:BarItem(?:Emotion|Plus|TextView|HotPic)|InputRich|BaseChatViewController|ChatViewController$|InputTextView$|ToolBarView$|ShortcutBarView$|ShortCutBarView$)',n):print(n,cls(get(v+8)))
    for k,t,i in cmeth(v):
     if pat.search(k) and len(k)<74:print('hit',n,k,t,hex(i))
  except (ValueError,struct.error):pass
