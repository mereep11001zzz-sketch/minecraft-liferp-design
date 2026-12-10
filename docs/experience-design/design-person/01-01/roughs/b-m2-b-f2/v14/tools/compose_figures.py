"""Compose exact-model render sheets; technical comparisons, no image synthesis."""
from pathlib import Path
import argparse,json,hashlib,math
from PIL import Image,ImageDraw,ImageFont
V=Path(__file__).resolve().parents[1]
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BG='#f5f8fa';INK='#20363f';MUTED='#536775';LINE='#c8d4dc'
parser=argparse.ArgumentParser();parser.add_argument('--render-dir',type=Path,required=True)
args=parser.parse_args();R=args.render_dir;F=V/'figures';F.mkdir(exist_ok=True)
manifest=[]
def label(d,xy,s,size=24,bold=False,color=INK):d.text(xy,s,font=ImageFont.truetype(BOLD if bold else FONT,size),fill=color)
def fit(im,box,canvas):
    x,y,w,h=box;im=im.copy();im.thumbnail((int(w),int(h)),Image.Resampling.LANCZOS)
    if im.mode!='RGBA':im=im.convert('RGBA')
    canvas.alpha_composite(im,(int(x+(w-im.width)/2),int(y+(h-im.height)/2)))
def save(im,name,sources):
    p=F/name;im.convert('RGB').save(p,optimize=True)
    manifest.append({'file':str(p.relative_to(V)),'size':list(im.size),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'sources':sources})
def grid(code,subject,rows=('plain','checker','painted'),views=('front','side','oblique')):
    if subject=='face':cw,ch=480,480
    else:cw,ch=480,640
    left,top=135,100;w=left+len(views)*cw+25;h=top+len(rows)*ch+45
    im=Image.new('RGBA',(w,h),BG);d=ImageDraw.Draw(im);sources=[]
    for c,view in enumerate(views):label(d,(left+c*cw+15,25),view.upper(),27,True)
    for r,variant in enumerate(rows):
        label(d,(10,top+r*ch+18),variant.upper(),21,True)
        for c,view in enumerate(views):
            path=R/f'{code}_{variant}_relaxed_down_{subject}_{view}.png';sources.append(path.name)
            d.rectangle((left+c*cw,top+r*ch,left+(c+1)*cw-12,top+(r+1)*ch-12),fill='white',outline=LINE,width=2)
            fit(Image.open(path),(left+c*cw+4,top+r*ch+4,cw-20,ch-20),im)
    save(im,f'{code}-{subject}-three-states.png',sources)
def paint(code):
    im=Image.new('RGBA',(1600,1200),BG);d=ImageDraw.Draw(im);sources=[]
    for col,view in enumerate(('front','side','oblique')):
        label(d,(col*530+30,30),view.upper(),28,True)
        p=R/f'{code}_painted_relaxed_down_full_{view}.png';sources.append(p.name)
        fit(Image.open(p),(col*530+5,90,520,1070),im)
    save(im,f'{code}-painted-full.png',sources)
def distances(code):
    # Keep one source pixel per canvas pixel. Same crop dimensions at all distances.
    im=Image.new('RGBA',(1740,1390),BG);d=ImageDraw.Draw(im);sources=[]
    for col,dist in enumerate((2,4,8)):
        p=R/f'{code}_painted_relaxed_down_distance_{dist}m.png';sources.append(p.name)
        src=Image.open(p).convert('RGBA');crop=src.crop((670,0,1250,1080))
        im.alpha_composite(crop,(col*580,90))
        label(d,(col*580+30,20),f'{dist} m  /  native crop',28,True)
        # head positions are calculated using exactly the stated projection.
        model=json.loads((V/'models'/f'LifeRP_{code}_relaxed_down_painted_v14.bbmodel').read_text())
        head=next(e for e in model['elements'] if e['name']=='head')
        focal=1080/(2*math.tan(math.radians(35)));scale=focal/(dist*16)
        l=round(960-head['to'][0]*scale);r=round(960-head['from'][0]*scale)
        t=round(540-(head['to'][1]-25.92)*scale);b=round(540-(head['from'][1]-25.92)*scale)
        face=src.crop((l,t,r,b));im.alpha_composite(face,(col*580+40,1210))
        label(d,(col*580+220,1220),f'Face: ~{face.height} screen px',21)
        label(d,(col*580+220,1255),'8 texture pixels / axis',21)
    save(im,f'{code}-play-distance.png',sources)
def detail_grid(name,entries,cell=(700,700)):
    cw,ch=cell;im=Image.new('RGBA',(2*cw,math.ceil(len(entries)/2)*ch),BG);d=ImageDraw.Draw(im);sources=[]
    for i,(title,file) in enumerate(entries):
        x=(i%2)*cw;y=(i//2)*ch;label(d,(x+20,y+15),title,25,True)
        p=R/file;sources.append(file);fit(Image.open(p),(x+10,y+65,cw-20,ch-75),im)
    save(im,name,sources)
for code in ('B-M2','B-F2'):
    grid(code,'face');grid(code,'full');paint(code);distances(code)
detail_grid('head-seams.png',[(f'{c} / {s}',f'{c}_{s}_relaxed_down_face_oblique.png') for c in ('B-M2','B-F2') for s in ('checker','painted')])
detail_grid('clothing-seams.png',[(f'{c} / {s}',f'{c}_{s}_relaxed_down_torso_oblique.png') for c in ('B-M2','B-F2') for s in ('checker','painted')],(700,760))
detail_grid('hands-integer-pixels.png',[(f'{c} / {s}',f'{c}_{s}_open_hand_front.png') for c in ('B-M2','B-F2') for s in ('checker','painted')],(700,580))
(V/'figure-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'figures':len(manifest),'files':[m['file'] for m in manifest]}))
