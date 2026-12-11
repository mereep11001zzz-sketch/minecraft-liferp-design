#!/usr/bin/env python3
"""Compose saved-model v16/v17 panels without altering rendered silhouettes."""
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


VIEWS=[('front','正面'),('side','真横 / 外側'),('oblique','斜め')]

def female_grid(name, subject):
    cw,ch=(640,900) if subject=='full' else (560,900)
    gap=22;top=75;rh=ch+102
    im=Image.new('RGBA',(3*cw+4*gap,top+2*rh+28),BG);d=ImageDraw.Draw(im);panels=[]
    for ci,(_,title) in enumerate(VIEWS):label(d,(gap+ci*(cw+gap)+20,16),title,31,True)
    for ri,ver in enumerate(('v16','v17')):
        yy=top+ri*rh
        title=f'{ver} '+('修正前 / 前腕 1.55 x 1.45u' if ver=='v16' else '修正後 / 前腕 1.904762 x 1.809524u')
        label(d,(gap+12,yy),title,31,True,INK if ver=='v16' else ACCENT)
        for ci,(view,_) in enumerate(VIEWS):
            x=gap+ci*(cw+gap)
            d.rectangle((x,yy+67,x+cw,yy+67+ch),fill='white',outline=LINE,width=2)
            src=source('B-F2',ver,'plain',subject+'_'+view)
            fac=paste(im,src,(x+4,yy+71,cw-8,ch-8))
            panels.append({'row':ri,'column':ci,'source':src.name,'scale_factor':fac})
    save(im,name,panels)

female_grid('B-F2-right-arm-comparison.png','arm_R')
female_grid('B-F2-left-arm-comparison.png','arm_L')
female_grid('B-F2-full-body-comparison.png','full')

# Unmodified male is a ratio reference, never a candidate model.
cw,ch,gap,top=560,900,22,100
im=Image.new('RGBA',(3*cw+4*gap,top+ch+40),BG);d=ImageDraw.Draw(im);panels=[]
for ci,(view,title) in enumerate(VIEWS):
    x=gap+ci*(cw+gap);label(d,(x+14,14),'B-M2 v16 / '+title,29,True)
    label(d,(x+14,56),'上腕 2.1 x 2.1 / 前腕 2.0 x 1.9u',23)
    d.rectangle((x,top,x+cw,top+ch),fill='white',outline=LINE,width=2)
    src=source('B-M2','v16','plain','arm_R_'+view);fac=paste(im,src,(x+4,top+4,cw-8,ch-8))
    panels.append({'row':0,'column':ci,'source':src.name,'scale_factor':fac})
save(im,'male-arm-ratio-reference.png',panels,role='Unmodified male right arm reference; both male sides have identical measured cross-sections.')

cw,ch,gap,top=500,800,18,88;rh=ch+85
im=Image.new('RGBA',(4*cw+5*gap,top+2*rh+25),BG);d=ImageDraw.Draw(im);panels=[]
cols=[('v16','checker','チェック / 前'),('v17','checker','チェック / 後'),('v16','lines','1px線 / 前'),('v17','lines','1px線 / 後')]
for ci,(_,_,title) in enumerate(cols):label(d,(gap+ci*(cw+gap)+10,20),title,29,True)
for ri,side in enumerate(('R','L')):
    yy=top+ri*rh;label(d,(gap+10,yy),'B-F2 '+('右腕' if side=='R' else '左腕'),30,True)
    for ci,(ver,variant,_) in enumerate(cols):
        x=gap+ci*(cw+gap);d.rectangle((x,yy+58,x+cw,yy+58+ch),fill='white',outline=LINE,width=2)
        src=source('B-F2',ver,variant,'arm_'+side+'_oblique');fac=paste(im,src,(x+4,yy+62,cw-8,ch-8))
        panels.append({'row':ri,'column':ci,'source':src.name,'scale_factor':fac})
save(im,'B-F2-forearm-uv-comparison.png',panels)

# Cross-sections are a precise data diagram rather than a perspective render.
# Upper/lower are local X/Z, palm-root is local Y/Z in the open source pose.
im=Image.new('RGBA',(1720,1760),BG);d=ImageDraw.Draw(im);panels=[]
label(d,(30,10),'接合面 / 幅 x 厚み / 右を表示・左右同寸',32,True)
for ci,ver in enumerate(('v16','v17')):
    path=V.parent/ver/'models'/f'LifeRP_B-F2_open_plain_{ver}.bbmodel';m=json.loads(path.read_text());es={e['name']:e for e in m['elements']}
    dims=lambda name:[b-a for a,b in zip(es[name]['from'],es[name]['to'])]
    upper=dims('arm_R_upper');lower=dims('arm_R_lower');palm=dims('hand_R_palm')
    for ri,joint in enumerate(('elbow','wrist')):
        x=24+ci*848;y=72+ri*830;w=824;h=805
        d.rectangle((x,y,x+w,y+h),fill='white',outline=LINE,width=2)
        label(d,(x+20,y+12),ver+' '+('修正前' if ci==0 else '修正後')+' / '+('肘' if ri==0 else '手首'),30,True,INK if ci==0 else ACCENT)
        outer=(upper[0],upper[2]) if joint=='elbow' else (lower[0],lower[2])
        inner=(lower[0],lower[2]) if joint=='elbow' else (palm[1],palm[2])
        cx=x+w/2;cy=y+360;sc=235
        def rectangle(size):return (cx-size[0]*sc/2,cy-size[1]*sc/2,cx+size[0]*sc/2,cy+size[1]*sc/2)
        d.rectangle(rectangle(outer),fill='#edf0f2',outline=INK,width=4)
        d.rectangle(rectangle(inner),fill='#a0a0a0',outline=ACCENT,width=4)
        label(d,(x+24,y+635),('外枠：上腕' if ri==0 else '外枠：前腕')+f' {outer[0]:.6f} x {outer[1]:.6f}u',24,True)
        label(d,(x+24,y+680),('灰色：前腕' if ri==0 else '灰色：掌')+f' {inner[0]:.6f} x {inner[1]:.6f}u',24,True)
        step=[(outer[k]-inner[k])/2 for k in range(2)]
        label(d,(x+24,y+728),f'片側段差 幅 {step[0]:.6f} / 厚み {step[1]:.6f}u',25,False,ACCENT)
        panels.append({'row':ri,'column':ci,'source':str(path.relative_to(V.parent)),'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
         'joint':joint,'outer_width_depth_u':outer,'inner_width_depth_u':inner,'scale_px_per_u':sc,'centered_step_each_side_u':step})
save(im,'B-F2-joint-contacts.png',panels,diagram='Exact cross-section dimensions from saved models, recentered for face comparison. Gaps and world-space coplanarity are independently measured in numeric audit.')

(V/'figure-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
records=[json.loads(p.read_text()) for p in sorted(R.glob('manifest-*.json'))]
merged={k:v for k,v in records[0].items() if k!='models'}
merged['models']=[m for record in records for m in record['models']]
(V/'render-manifest.json').write_text(json.dumps(merged,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'figures':len(manifest),'rendered_views':sum(len(m['views']) for m in merged['models'])}))
