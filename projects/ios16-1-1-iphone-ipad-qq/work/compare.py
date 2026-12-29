from pathlib import Path
import zipfile, base64, json, io
from PIL import Image
root=Path(__file__).resolve().parent
out=root.parent/'outputs'
refs=[]
with zipfile.ZipFile(out/'TieTieTrial-0.5.3-unsigned.ipa') as ipa:
 for name in sorted(ipa.namelist()):
  if '/Examples/00 传图测试/' not in name:continue
  data=ipa.read(name)
  im=Image.open(io.BytesIO(data))
  refs.append(dict(label=im.format,mime=Image.MIME[im.format],frames=getattr(im,'n_frames',1),w=im.width,h=im.height,data=base64.b64encode(data).decode()))
assert len(refs)==4
(out/'TieTie-Compare-0.5.3.html').write_text((root/'compare-template.html').read_text(encoding='utf8').replace('SAMPLE_DATA',json.dumps(refs)),encoding='utf8')
# Local verification fixtures only
p=root/'trial053/native/Examples/00 传图测试'
im=Image.open(next(p.glob('*.png')))
im.save(root/'repack.png',compress_level=1)
im.convert('RGB').resize((128,128)).save(root/'small.jpg')
Image.open(next(p.glob('*.gif'))).save(root/'still.gif',save_all=False)

