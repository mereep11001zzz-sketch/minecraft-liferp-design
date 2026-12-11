"""Compose v14/v15 exact-model comparisons; same source scale per paired panel."""
from pathlib import Path
import argparse,json,hashlib,math
from PIL import Image,ImageDraw,ImageFont
V=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--render-dir',type=Path,required=True);a=p.parse_args();R=a.render_dir
F=V/'figures';F.mkdir(exist_ok=True)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BG='#f4f7f8';INK='#20333c';MUTED='#637682';LINE='#ced9df';ACCENT='#247c85'
manifest=[]
def lab(d,xy,s,size=26,bold=False,color=INK):d.text(xy,s,font=ImageFont.truetype(BOLD if bold else FONT,size),fill=color)
def paste(im,p,box):
 src=Image.open(p).convert('RGBA');x,y,w,h=map(int,box)
 fac=min(w/src.width,h/src.height);size=(round(src.width*fac),round(src.height*fac))
 src=src.resize(size,Image.Resampling.LANCZOS)
 im.alpha_composite(src,(x+(w-src.width)//2,y+(h-src.height)//2))
 return fac
def save(im,name,panels):
 q=F/name;im.convert('RGB').save(q,optimize=True)
 manifest.append({'file':str(q.relative_to(V)),'size':list(im.size),'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'panels':panels,'same_scale_before_after':True})
def path(code,version,variant,pose,key):return R/f'{code}_{version}_{variant}_{pose}_{key}.png'
def paired_rows(name,rows,cell=(900,760)):
 cw,ch=cell;header=90;rowh=ch+70
 im=Image.new('RGBA',(2*cw+60,len(rows)*rowh+header+35),BG);d=ImageDraw.Draw(im);panels=[]
 for col,ver in enumerate(('v14','v15')):lab(d,(30+col*cw+30,20),f'{ver.upper()}  /  '+('BEFORE' if col==0 else 'CANDIDATE'),30,True,INK if col==0 else ACCENT)
 for ri,(title,code,variant,pose,key) in enumerate(rows):
  yy=header+ri*rowh;lab(d,(30,yy+3),title,25,True)
  for col,ver in enumerate(('v14','v15')):
   x=30+col*cw;d.rectangle((x,yy+52,x+cw-16,yy+rowh-12),fill='white',outline=LINE,width=2)
   q=path(code,ver,variant,pose,key);fac=paste(im,q,(x+6,yy+56,cw-28,ch-20))
   panels.append({'row':ri,'column':col,'title':title,'source':q.name,'scale_factor':fac})
 save(im,name,panels)
def views_grid(name,code,variant,subject):
 cw,ch=(640,900) if subject=='full' else (760,850);gap=22;top=110;rowh=ch+90
 im=Image.new('RGBA',(3*cw+4*gap,2*rowh+top+30),BG);d=ImageDraw.Draw(im);panels=[]
 for i,view in enumerate(('front','side','oblique')):lab(d,(gap+i*(cw+gap)+20,25),view.upper(),30,True)
 for ri,ver in enumerate(('v14','v15')):
  y=top+ri*rowh;lab(d,(gap,y),f'{ver.upper()}  /  '+('BEFORE' if ri==0 else 'CANDIDATE'),30,True,INK if ri==0 else ACCENT)
  for ci,view in enumerate(('front','side','oblique')):
   x=gap+ci*(cw+gap);d.rectangle((x,y+55,x+cw,y+55+ch),fill='white',outline=LINE,width=2)
   q=path(code,ver,variant,'relaxed_down',f'{subject}_{view}');fac=paste(im,q,(x+4,y+59,cw-8,ch-8))
   panels.append({'row':ri,'column':ci,'title':view,'source':q.name,'scale_factor':fac})
 save(im,name,panels)
paired_rows('B-M2-open-wrist-comparison.png',[(s,'B-M2','plain','open','hand_R_'+k) for s,k in [('FRONT / palm width','front'),('TOP / palm thickness','profile'),('OBLIQUE / wrist and all five fingers','oblique')]])
paired_rows('B-M2-down-wrist-comparison.png',[(s,'B-M2','plain','relaxed_down','hand_R_'+k) for s,k in [('FRONT / wrist','front'),('SIDE / wrist','profile'),('OBLIQUE / wrist and fingers','oblique')]])
paired_rows('B-M2-left-and-context-comparison.png',[
 ('LEFT HAND / open','B-M2','plain','open','hand_L_front'),
 ('LEFT HAND / arm lowered','B-M2','plain','relaxed_down','hand_L_front'),
 ('FULL BODY / unchanged height and arm lengths','B-M2','plain','relaxed_down','full_front')],cell=(780,710))
views_grid('B-F2-full-body-comparison.png','B-F2','plain','full')
views_grid('B-F2-torso-comparison.png','B-F2','plain','torso')
for pose,label in [('open','open'),('relaxed_down','down')]:
 paired_rows(f'B-M2-{label}-UV-diagnostics.png',[
  ('1px CHECKER / actual saved UV','B-M2','checker',pose,'hand_R_oblique'),
  ('1px LINE / actual saved UV','B-M2','lines',pose,'hand_R_oblique')])
views_grid('B-F2-torso-checker.png','B-F2','checker','torso')
views_grid('B-F2-torso-lines.png','B-F2','lines','torso')
# Exact atlas pixels at integer magnification: diagnostic only, no synthetic textures.
im=Image.new('RGBA',(1800,1550),BG);d=ImageDraw.Draw(im)
for ci,code in enumerate(('B-M2','B-F2')):
 x=60+ci*880;lab(d,(x,30),f'{code} / 48 x 96 px',34,True)
 for vi,variant in enumerate(('checker','lines')):
  src=Image.open(V/'textures'/f'{code}-{variant}-48x96.png').convert('RGBA');sc=7
  back=Image.new('RGBA',src.size,'#e5eaed');back.alpha_composite(src);big=back.resize((48*sc,96*sc),Image.Resampling.NEAREST)
  im.alpha_composite(big,(x+vi*390,110));lab(d,(x+vi*390,810),variant.upper(),25,True)
 # UV is unchanged; neutral face really has no art. Grid is a diagram outside the model.
 face=Image.open(V/'textures'/f'{code}-plain-48x96.png').crop((8,8,16,16)).convert('RGBA').resize((256,256),Image.Resampling.NEAREST)
 im.alpha_composite(face,(x,960));
 for k in range(9):
  d.line((x+k*32,960,x+k*32,1216),fill='#b4c2c8',width=1)
  d.line((x,960+k*32,x+256,960+k*32),fill='#b4c2c8',width=1)
 lab(d,(x+290,980),'EMPTY FACE: 8 x 8',25,True);lab(d,(x+290,1030),'UV [8, 8, 16, 16]',23);lab(d,(x+290,1080),'Uniform gray only',23)
 lab(d,(x,1280),'Minimum island gap: 1px',25,True);lab(d,(x,1330),'No overlap / integer coordinates',23)
lab(d,(60,1450),'Atlas pixels enlarged with nearest sampling. Face grid is a review guide only.',24)
save(im,'UV-atlas-and-empty-face.png',[])
(V/'figure-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
# Join per-character render records for the reproducible publication.
rms=[json.loads(p.read_text()) for p in sorted(R.glob('manifest-*.json'))]
merged={k:v for k,v in rms[0].items() if k!='models'};merged['models']=[m for r in rms for m in r['models']]
(V/'render-manifest.json').write_text(json.dumps(merged,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'figures':len(manifest),'rendered_views':sum(len(m['views']) for m in merged['models'])}))
