#!/usr/bin/env python3
"""Compose saved-model v15/v16 panels without altering rendered silhouettes."""
from pathlib import Path
import argparse, hashlib, json
from PIL import Image, ImageDraw, ImageFont

V = Path(__file__).resolve().parents[1]
P = argparse.ArgumentParser()
P.add_argument('--render-dir', type=Path, required=True)
A = P.parse_args()
R = A.render_dir
F = V / 'figures'
F.mkdir(exist_ok=True)
REG = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
BG = '#f4f7f8'; INK = '#20333c'; MUTED = '#637682'; LINE = '#ced9df'; ACCENT = '#247c85'
manifest = []

def label(d, xy, s, size=27, bold=False, color=INK):
    d.text(xy, s, font=ImageFont.truetype(BOLD if bold else REG, size), fill=color)

def source(code, ver, variant, view):
    return R/f'{code}_{ver}_{variant}_relaxed_down_{view}.png'

def paste(im, path, box):
    src=Image.open(path).convert('RGBA'); x,y,w,h=map(int,box)
    factor=min(w/src.width,h/src.height)
    src=src.resize((round(src.width*factor),round(src.height*factor)),Image.Resampling.LANCZOS)
    im.alpha_composite(src,(x+(w-src.width)//2,y+(h-src.height)//2))
    return factor

def save(im, name, panels, **extra):
    path=F/name; im.convert('RGB').save(path,optimize=True)
    manifest.append({'file':str(path.relative_to(V)),'size':list(im.size),
        'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'panels':panels,
        'same_scale_before_after':True,**extra})

for code, olddepth, newdepth, pelvis in [('B-M2',2.8,2.2,2.4),('B-F2',2.6,2.0,2.2)]:
    cw,ch=840,900; gap=24; top=146; rowh=964
    im=Image.new('RGBA',(2*cw+3*gap,top+2*rowh+35),BG); d=ImageDraw.Draw(im); panels=[]
    for ci,ver in enumerate(('v15','v16')):
        x=gap+ci*(cw+gap)
        label(d,(x+16,18),f'{code}  {ver}  '+('修正前' if ci==0 else '修正後・採用前'),33,True,INK if ci==0 else ACCENT)
        dep=olddepth if ci==0 else newdepth
        label(d,(x+16,72),f'胴 {dep:.1f}u  /  腰 {pelvis:.1f}u',31,True)
    for ri,(view,title) in enumerate([('side','真横 / 前は右'),('oblique','斜め / 前・右側面')]):
        yy=top+ri*rowh
        for ci,ver in enumerate(('v15','v16')):
            x=gap+ci*(cw+gap)
            label(d,(x+16,yy),title,28,True)
            d.rectangle((x,yy+52,x+cw,yy+52+ch),fill='white',outline=LINE,width=2)
            src=source(code,ver,'plain','torso_'+view)
            fac=paste(im,src,(x+4,yy+56,cw-8,ch-8))
            panels.append({'row':ri,'column':ci,'source':src.name,'scale_factor':fac})
    save(im,f'{code}-torso-depth-comparison.png',panels)

def grid(name, diagnostic=False):
    cw,ch=(600,900) if not diagnostic else (650,730)
    gap=20; rowh=ch+95; top=105
    im=Image.new('RGBA',(4*cw+5*gap,top+2*rowh+28),BG);d=ImageDraw.Draw(im);panels=[]
    cols=[('v15','plain','full_side','真横・修正前'),('v16','plain','full_side','真横・修正後'),
          ('v15','plain','full_oblique','斜め・修正前'),('v16','plain','full_oblique','斜め・修正後')]
    if diagnostic:
        cols=[('v15','checker','torso_oblique','チェック・修正前'),('v16','checker','torso_oblique','チェック・修正後'),
              ('v15','lines','torso_oblique','1px線・修正前'),('v16','lines','torso_oblique','1px線・修正後')]
    for ci,(_,_,_,title) in enumerate(cols):label(d,(gap+ci*(cw+gap)+12,28),title,30,True)
    for ri,code in enumerate(('B-M2','B-F2')):
        y=top+ri*rowh
        label(d,(gap+12,y),code+'  /  '+('男性' if ri==0 else '女性'),32,True)
        for ci,(ver,variant,view,_) in enumerate(cols):
            x=gap+ci*(cw+gap)
            d.rectangle((x,y+62,x+cw,y+62+ch),fill='white',outline=LINE,width=2)
            src=source(code,ver,variant,view);fac=paste(im,src,(x+4,y+66,cw-8,ch-8))
            panels.append({'row':ri,'column':ci,'source':src.name,'scale_factor':fac})
    save(im,name,panels)
grid('full-body-depth-comparison.png')
grid('abdomen-uv-comparison.png',True)

# Exact X=0 cross-section. The two breast boxes do not intersect the central
# plane (their inner X edges are +/-0.1u); head and limbs are outside this detail.
im=Image.new('RGBA',(1800,2020),BG);d=ImageDraw.Draw(im);panels=[]
label(d,(36,18),'中央断面 X=0 / 同縮尺 / 前 -Z は右',34,True)
for ri,code in enumerate(('B-M2','B-F2')):
    for ci,ver in enumerate(('v15','v16')):
        modelpath=V.parent/ver/'models'/f'LifeRP_{code}_relaxed_down_plain_{ver}.bbmodel'
        model=json.loads(modelpath.read_text());es={e['name']:e for e in model['elements']}
        x0=30+ci*890;top=95+ri*950
        d.rectangle((x0,top,x0+860,top+915),fill='white',outline=LINE,width=2)
        label(d,(x0+24,top+12),f'{code}  {ver}  '+('修正前' if ci==0 else '修正後'),31,True,INK if ci==0 else ACCENT)
        scale=81.; cx=x0+345; cy=top+850; ybase=13.4
        def xy(z,y):return (cx-z*scale,cy-(y-ybase)*scale)
        for k in range(13):
            yy=top+75+k*59
            d.line((cx,yy,cx,yy+28),fill='#d2dadd',width=2)
        for name,color in [('chest','#bcbfc1'),('abdomen','#a0a0a0'),('pelvis','#c9ccce')]:
            e=es[name];a=xy(e['to'][2],e['to'][1]);b=xy(e['from'][2],e['from'][1])
            d.rectangle((*a,*b),fill=color,outline=INK,width=3)
            w=e['to'][2]-e['from'][2]
            jp={'chest':'胸郭','abdomen':'胴','pelvis':'腰'}[name]
            label(d,(x0+565,(a[1]+b[1])/2-22),f'{jp} {w:.1f}u',29,True)
        for yy, neighbor in [(es['abdomen']['to'][1],'chest'),(es['abdomen']['from'][1],'pelvis')]:
            # The old abdomen is deeper than the pelvis. Draw the actual
            # intersection, not the entire abdomen edge, at that contact.
            zmax=min(es['abdomen']['to'][2],es[neighbor]['to'][2])
            zmin=max(es['abdomen']['from'][2],es[neighbor]['from'][2])
            a=xy(zmax,yy);b=xy(zmin,yy)
            d.line((*a,*b),fill=ACCENT,width=5)
            d.line((b[0]+5,b[1],x0+555,b[1]),fill=ACCENT,width=2)
            label(d,(x0+565,b[1]-19),'接合 0u',25,False,ACCENT)
        label(d,(x0+35,top+865),'Z中心 0u',24,False,MUTED)
        if ver=='v16':label(d,(x0+285,top+865),'腰より前後各0.1u内側',25,True,ACCENT)
        panels.append({'row':ri,'column':ci,'source':str(modelpath.relative_to(V.parent)),
          'source_sha256':hashlib.sha256(modelpath.read_bytes()).hexdigest(),'scale_px_per_u':scale,
          'plane':'X=0','elements':['chest','abdomen','pelvis']})
save(im,'torso-joint-sections.png',panels,diagram='Exact unrotated central cross-section from saved boxes; contact boundaries in teal.')
(V/'figure-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
records=[json.loads(p.read_text()) for p in sorted(R.glob('manifest-*.json'))]
merged={k:v for k,v in records[0].items() if k!='models'}
merged['models']=[m for record in records for m in record['models']]
(V/'render-manifest.json').write_text(json.dumps(merged,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'figures':len(manifest),'rendered_views':sum(len(m['views']) for m in merged['models'])}))
