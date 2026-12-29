from pathlib import Path
import os,zipfile,io,plistlib,hashlib
from PIL import Image, ImageDraw
os.chdir(Path(__file__).resolve().parent)
out=Path(os.environ.get('TIETIE_OUT','../outputs'));out.mkdir(exist_ok=True)
src=Path('native');app='TieTieTrial';root='Payload/'+app+'.app/'
icon=Image.new('RGB',(512,512),'#2676ef');draw=ImageDraw.Draw(icon)
for i in range(512):draw.line([(0,i),(511,i)],fill=(34,160-int(i/9),246))
draw.rounded_rectangle((86,86,426,426),78,fill='white');draw.polygon([(284,428),(430,282),(430,430)],fill='#2176ed');draw.polygon([(284,424),(425,284),(330,284),(300,304),(284,330)],fill='#afdffb');draw.rounded_rectangle((282,282,378,378),36,fill='#afdffb');draw.polygon([(286,424),(426,284),(434,300),(434,440),(280,440)],fill='#2176ed')
for x in (161,271):draw.rounded_rectangle((x,169,x+28,213),13,fill='#1c5ebf')
draw.arc((155,181,283,294),42,147,fill='#1c5ebf',width=18)
draw.ellipse((350,350,492,492),fill='#13ba91',outline='white',width=12);draw.line([(420,459),(420,390)],fill='white',width=14);draw.line([(386,423),(420,390),(454,423)],fill='white',width=14)
for name,size in [('AppIcon60x60@2x.png',120),('AppIcon60x60@3x.png',180),('AppIcon76x76@2x~ipad.png',152),('AppIcon83.5x83.5@2x~ipad.png',167)]:icon.resize((size,size),Image.Resampling.LANCZOS).save(src/name)
orient=['UIInterfaceOrientationPortrait','UIInterfaceOrientationLandscapeLeft','UIInterfaceOrientationLandscapeRight']
meta=dict(CFBundleDisplayName='贴贴传图',CFBundleName=app,CFBundleIdentifier='local.tietie.transfertrial',CFBundleVersion='3',CFBundleShortVersionString='0.5.3',CFBundleExecutable=app,CFBundleInfoDictionaryVersion='6.0',CFBundleDevelopmentRegion='zh-Hans',CFBundlePackageType='APPL',CFBundleSupportedPlatforms=['iPhoneOS'],MinimumOSVersion='16.0',LSRequiresIPhoneOS=True,UIDeviceFamily=[1,2],UIRequiredDeviceCapabilities=['arm64'],UIFileSharingEnabled=True,LSSupportsOpeningDocumentsInPlace=True,UILaunchScreen={},UISupportedInterfaceOrientations=orient,CFBundleIcons={'CFBundlePrimaryIcon':{'CFBundleIconFiles':['AppIcon60x60']}})
meta['UISupportedInterfaceOrientations~ipad']=orient+['UIInterfaceOrientationPortraitUpsideDown'];meta['CFBundleIcons~ipad']={'CFBundlePrimaryIcon':{'CFBundleIconFiles':['AppIcon60x60','AppIcon76x76','AppIcon83.5x83.5']}}
meta['NSPhotoLibraryAddUsageDescription']='当你在分享菜单里选择存储图像时，将这张贴纸保存到相册。'
(src/'Info.plist').write_bytes(plistlib.dumps(meta))
ipa=out/'TieTieTrial-0.5.3-unsigned.ipa'
with zipfile.ZipFile(ipa,'w',zipfile.ZIP_DEFLATED) as z:
 def add(f,name,perm):
  info=zipfile.ZipInfo(root+name);info.create_system=3;info.external_attr=(0o100000|perm)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,f.read_bytes())
 add(Path(app),app,0o755)
 for f in src.rglob('*'):
  if f.is_file() and f.suffix in ['.plist','.html','.png','.gif','.webp','.jpg']:add(f,f.relative_to(src).as_posix(),0o644)
with zipfile.ZipFile(ipa) as z:
 assert z.testzip()==None
 assert plistlib.loads(z.read(root+'Info.plist'))==meta
 assert z.getinfo(root+app).external_attr>>16==0o100755
 assert z.read(root+app)==Path(app).read_bytes()
 assert len([name for name in z.namelist() if '/Examples/' in name])==40
 for name in z.namelist():
  if '/Examples/' not in name: continue
  im=Image.open(io.BytesIO(z.read(name)))
  if name.endswith('.gif'):
   assert im.n_frames==16 and im.info['loop']==0
   a=im.convert('RGB').tobytes(); im.seek(8); assert a!=im.convert('RGB').tobytes()
  im.load()
 assert z.read(root+'Trial.html')==(src/'Trial.html').read_bytes()
 print('IPA',ipa.stat().st_size,'sha256',hashlib.sha256(ipa.read_bytes()).hexdigest())
with zipfile.ZipFile(out/'TieTieTrial-0.5.3-source.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in list(src.rglob('*'))+[Path('build.py'),Path('package_trial.py'),Path('README-trial.md'),Path('device.cjs')]:
  if f.is_file() and f.suffix!='.o':z.write(f,f.as_posix())
with zipfile.ZipFile(out/'TieTieTrial-0.5.3-source.zip') as z:assert z.testzip()==None
