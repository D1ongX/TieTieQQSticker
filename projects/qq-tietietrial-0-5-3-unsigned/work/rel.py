from ui import *
def categories():
 for sec in ('__objc_catlist','__objc_catlist2'):
  for v, in struct.iter_unpack('<Q',a.section(sec)):
   try:
    n=cls(get(v+8))+'('+st(get(v))+')'
    for prefix,off in [('-',16),('+',24)]:
     for k,t,impl in methods(get(v+off)):yield n,prefix+k,t,impl
   except ValueError:pass
if __name__=='__main__':
 pat=re.compile(r'^.(sendImageCustomFace:|sendCustomFace:|sendGifWithoutThumb:|.*SendPaste(Image|Photo):|sendImageData:hotpicInfo:|sendCustomFaceWithModel:|sendImage:|sendHotPic:|sendWisdomPicWithImageData:|sendRecommendImage:|sendDoutuImageInfo:|emojiRichBoardSendCustomFaceWithModel:|sendImageWith|sendSelectedImage:|send.*[iI]mage[Dd]ata:|sendPasteImageAction|didSelectPhotoList:|sendPic:|sendForwardImages:|sendImageMergePackage:)')
 data=[];out=open('work/qqcats.txt','w',encoding='utf8')
 for n,k,t,impl in categories():
  if n.startswith(('QQBaseChatViewController','QQChatViewController','QQBaseMinAIO','QQGroupChatViewController','QQInput','QQFacePanelController','NTChat')):print(n,k,t,hex(impl),file=out)
  if pat.search(k):print(n,k,t,hex(impl))
 for n,v in classes():
  try:
   for k,t,impl in cmeth(v):
    if pat.search(k):print(n,k,t,hex(impl))
  except ValueError:pass
