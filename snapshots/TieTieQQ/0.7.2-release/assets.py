import io,hashlib,json,os,zipfile,sys,struct
from pathlib import Path
from PIL import Image,ImageDraw

def generate(ipa):
    source=Path(ipa)
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='0d507a99b55fdaa45ba7757959129ccdebdaf25b4afbed5053fcc087ccf4a5c3','Use the original TieTieTrial 0.5.3 IPA'
    # Draw the folded sticker used to open the panel at 3x screen scale.
    s=12;im=Image.new('RGBA',(24*s,24*s));p=ImageDraw.Draw(im);blue='#1785ee'
    def line(coords,width=1.8):
        a=[(round(x*s),round(y*s)) for x,y in coords];p.line(a,blue,round(s*width),joint='curve')
        for x,y in [a[0],a[-1]]:
            r=round(width*s/2);p.ellipse((x-r,y-r,x+r,y+r),fill=blue)
    p.rounded_rectangle([2*s,2*s,22*s,22*s],radius=5*s,outline=blue,width=round(s*1.9))
    p.polygon([(23*s,12*s),(23*s,23*s),(12*s,23*s)],fill=(0,0,0,0));line([(13.35,21.05),(21.05,13.35)])
    line([(13.35,21),(13.35,16),(13.75,14.65),(14.65,13.75),(16,13.35),(21,13.35)],1.65)
    line([(7.55,8.3),(7.55,9.5)]);line([(13.55,8.3),(13.55,9.5)]);line([(7.3,12.4),(8.2,13.2),(9.1,13.55),(10.3,13.6),(11.2,13.3)],1.55)
    i=io.BytesIO();im.resize((72,72),Image.Resampling.LANCZOS).save(i,format='PNG');icon=i.getvalue();Path('button.png').write_bytes(icon)
    out=['typedef struct {const char *pack,*name;const unsigned char *bytes;unsigned long n;} TTAsset;']
    def array(name,b):
        out.append('static const unsigned char '+name+'[] = {')
        for j in range(0,len(b),128):out.append(','.join(map(str,b[j:j+128]))+',')
        out.append('};')
    array('ttPage',Path('Panel.html').read_bytes()+bytes([0]));array('ttIcon',icon)
    rows=[];meta=[];legacy=[]
    with zipfile.ZipFile(source) as z:
        for a in sorted(z.infolist(),key=lambda t:t.filename):
            if '/Examples/' not in a.filename or not a.file_size:continue
            pack,f=a.filename.split('/Examples/')[1].split('/');content=z.read(a);img=Image.open(io.BytesIO(content));nf=getattr(img,'n_frames',1)
            for t in range(nf):img.seek(t);img.load()
            if pack!='00 传图测试':
                # Non-security fingerprint for migration only.
                fingerprint=14695981039346656037
                for byte in content:fingerprint=((fingerprint^byte)*1099511628211)&0xffffffffffffffff
                legacy.append('{'+json.dumps(pack,ensure_ascii=False)+','+json.dumps(f,ensure_ascii=False)+','+str(len(content))+','+str(fingerprint)+'ULL},')
                continue
            key='ex'+str(len(rows));array(key,content)
            rows.append('{'+json.dumps(pack,ensure_ascii=False)+','+json.dumps(f,ensure_ascii=False)+','+key+',sizeof('+key+')},')
            meta.append(dict(pack=pack,name=f,id='p1_'+str(len(meta)),frames=nf,sha256=hashlib.sha256(content).hexdigest()))
            dst=Path('fixtures')/pack/f;dst.parent.mkdir(exist_ok=True,parents=True);dst.write_bytes(content)
    assert len(rows)==4 and len(legacy)==36 and len({r['pack'] for r in meta})==1 and any(m['frames']==16 for m in meta)
    out.extend(['static const TTAsset ttExamples[]={',*rows,'};','typedef struct {const char *pack,*name;unsigned long size;unsigned long long fingerprint;} TTRetired;','static const TTRetired ttRetired[]={',*legacy,'};']);Path('Assets.inc').write_text(chr(10).join(out)+chr(10),encoding='utf8');Path('samples.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),encoding='utf8')
    print('Verified sample images, packs, animation:',len(rows),len({r['pack'] for r in meta}),max(m['frames'] for m in meta))
if __name__=='__main__':generate(sys.argv[1])
