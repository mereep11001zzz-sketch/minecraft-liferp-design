"""Compose v02/v03 comparison sheets from exact cuboid renders.

Run: python v03/tools/compose_figures.py --input /tmp/liferp-v03-render
All measurement marks and previous-thumb outlines are model projections.
"""
import argparse
import hashlib
import json
import math
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[2];V03=ROOT/'v03'
parser=argparse.ArgumentParser();parser.add_argument('--input',type=Path,default=Path(tempfile.gettempdir())/'liferp-v03-render')
args=parser.parse_args();RENDER=args.input.resolve();OUT=V03/'figures';OUT.mkdir(parents=True,exist_ok=True)
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
BG='#f7f9fb';INK='#20313f';SECOND='#546572';LINE='#ccd6df';ACCENT='#246d83';PALE='#e8eff4'
W_COLOR='#2466a2';T_COLOR='#a84079';OLD='#a5849a'
X=[100,860,1620,2380]

def f(size,bold=False):return ImageFont.truetype(BOLD if bold else FONT,size)
def num(v,places=3):return f'{float(v):.{places}f}'.rstrip('0').rstrip('.')
def text(d,xy,value,size=40,color=INK,bold=False,anchor=None):d.text(xy,value,font=f(size,bold),fill=color,anchor=anchor)
def fit(d,xy,value,maxwidth,size=40,color=SECOND,bold=False,anchor=None):
    while d.textbbox((0,0),value,font=f(size,bold))[2]>maxwidth and size>26:size-=1
    text(d,xy,value,size,color,bold,anchor)
def box_text(d,xy,value,size=38,color=ACCENT,anchor='mm'):
    font=f(size,True);b=d.textbbox(xy,value,font=font,anchor=anchor)
    d.rounded_rectangle((b[0]-8,b[1]-3,b[2]+8,b[3]+5),radius=4,fill=BG);d.text(xy,value,font=font,fill=color,anchor=anchor)
def canvas(height,title,subtitle,width=3200):
    im=Image.new('RGBA',(width,height),BG);d=ImageDraw.Draw(im)
    text(d,(100,55),'LifeRP 01-01  /  採用前ラフ v03',36,SECOND,True)
    text(d,(100,115),title,62,INK,True);fit(d,(100,207),subtitle,width-200,34)
    d.line((100,258,width-100,258),fill=LINE,width=2);return im
def footer(im,extra=''):
    d=ImageDraw.Draw(im);w,h=im.size;d.line((100,h-108,w-100,h-108),fill=LINE,width=2)
    fit(d,(100,h-87),extra or '提出モデルから描画。寸法線・点・破線は実座標からの確認用注釈。',w-200,27)
    text(d,(100,h-44),'寸法単位 u：16u = 1m',25,SECOND)
    text(d,(w-100,h-44),'Blockbench 実開き未確認',26,SECOND,True,'ra')
def rotation(values):
    x,y,z=np.radians(values)
    rx=np.array(((1,0,0),(0,math.cos(x),-math.sin(x)),(0,math.sin(x),math.cos(x))))
    ry=np.array(((math.cos(y),0,math.sin(y)),(0,1,0),(-math.sin(y),0,math.cos(y))))
    rz=np.array(((math.cos(z),-math.sin(z),0),(math.sin(z),math.cos(z),0),(0,0,1)))
    return rz@ry@rx
def side_of(name):return 'R' if name.startswith(('arm_R_','hand_R_')) else 'L' if name.startswith(('arm_L_','hand_L_')) else None
def display_point(entry,name,p):
    side=side_of(name)
    if side is None:return np.array(p,float)
    t=entry['display_transforms'][side]
    return np.array(t['target_shoulder'])+rotation(t['delta_rotation_deg'])@(np.array(p)-np.array(t['source_shoulder']))
def display_rotation(entry,e):
    side=side_of(e['name']);r=rotation(e.get('rotation',[0,0,0]))
    return rotation(entry['display_transforms'][side]['delta_rotation_deg'])@r if side else r
def vertices(entry,e):
    o=np.array(e['origin']);r=rotation(e.get('rotation',[0,0,0]));lo,hi=e['from'],e['to']
    return [display_point(entry,e['name'],o+r@(np.array((x,y,z))-o)) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]
def dims(e):return np.round(np.array(e['to'])-np.array(e['from']),9)
def size_string(values):return ' × '.join(num(x) for x in values)
def project(view,p,offset=(0,0)):
    q=np.array(p)-np.array(view['center']);k=view['height']/view['span']
    return np.array([offset[0]+view['width']/2+np.dot(q,view['right'])*k,offset[1]+view['height']/2-np.dot(q,view['up'])*k])
def composite(im,entry,key,x,y):
    v=entry['views'][key];render=Image.open(RENDER/v['image']).convert('RGBA');assert render.size==(v['width'],v['height'])
    im.alpha_composite(render,(int(x),int(y)));return v
def arrow(d,a,b,color=ACCENT,width=3,heads=True):
    a,b=np.array(a,float),np.array(b,float);d.line((tuple(a),tuple(b)),fill=color,width=width)
    length=np.linalg.norm(b-a)
    if not heads or length<1:return
    u=(b-a)/length;n=np.array([-u[1],u[0]])
    for p,v in [(a,u),(b,-u)]:d.polygon([tuple(p),tuple(p+v*12+n*5),tuple(p+v*12-n*5)],fill=color)
def dimension(d,a,b,label,offset=(0,-38),color=ACCENT,size=38):
    arrow(d,a,b,color);box_text(d,tuple((np.array(a)+np.array(b))/2+offset),label,size,color)
def marker(d,p,color,r=10):
    x,y=map(float,p);d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),fill=BG);d.ellipse((x-r,y-r,x+r,y+r),fill=color)
def hull(points):
    pts=sorted(set(tuple(round(float(a),6) for a in p) for p in points))
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    lower=[];upper=[]
    for p in pts:
        while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=1e-6:lower.pop()
        lower.append(p)
    for p in pts[::-1]:
        while len(upper)>=2 and cross(upper[-2],upper[-1],p)<=1e-6:upper.pop()
        upper.append(p)
    return lower[:-1]+upper[:-1]
def dashed(d,points,color=OLD,width=4,dash=12,gap=8):
    for a,b in zip(points,points[1:]+points[:1]):
        a=np.array(a);delta=np.array(b)-a;length=np.linalg.norm(delta)
        if length<1e-8:continue
        u=delta/length
        for t in np.arange(0,length,dash+gap):d.line((tuple(a+u*t),tuple(a+u*min(t+dash,length))),fill=color,width=width)
def wrist(entry):return display_point(entry,'hand_R_palm',entry['es']['hand_R_palm']['origin'])
def palm_rotation(entry):return display_rotation(entry,entry['es']['hand_R_palm'])
def thumb_palm_local(entry):return palm_rotation(entry).T@(display_point(entry,'hand_R_thumb',entry['es']['hand_R_thumb']['origin'])-wrist(entry))

manifest=json.loads((RENDER/'manifest.json').read_text());models={}
for e in manifest['models']:
    raw=(ROOT/e['model']).read_bytes();assert hashlib.sha256(raw).hexdigest()==e['sha256'],'Source differs from render'
    e['data']=json.loads(raw);e['es']={x['name']:x for x in e['data']['elements']};models[(e['code'],e['version'])]=e
panels=[models[(c,v)] for c in ('B-M2','B-F2') for v in ('v02','v03')]

for code in ('B-M2','B-F2'):
    before,after=models[(code,'v02')],models[(code,'v03')]
    im=canvas(3900,f'{code}  v02 → v03｜Tポーズで全身比較','同一縮尺・正投影カメラ・照明。各行の修正前後は共通床線 Y=0。')
    d=ImageDraw.Draw(im)
    for i,(key,label) in enumerate([('front','真正面'),('right','真横'),('three_quarter','斜め前45°')]):
        yy=350+1150*i
        for xx,entry in [(100,before),(1660,after)]:
            text(d,(xx+720,yy-58),f'{entry["version"]}｜{label}',42,INK,True,'mm')
            view=composite(im,entry,key,xx,yy);d=ImageDraw.Draw(im)
            floor=project(view,[0,0,0],(xx,yy))[1]
            if key=='front':
                p=entry['es']['pelvis'];lo,hi=np.array(p['from']),np.array(p['to']);mid=(lo+hi)/2
                dimension(d,project(view,[lo[0],mid[1],lo[2]],(xx,yy)),project(view,[hi[0],mid[1],lo[2]],(xx,yy)),f'腰幅 {num(hi[0]-lo[0])}',offset=(0,-38),size=38)
                caption='腰：幅 × 高 × 奥行  '+size_string(dims(p))
            elif key=='right':
                caption='厚み：胸 '+num(dims(entry['es']['chest'])[2])+' ／ 胴 '+num(dims(entry['es']['abdomen'])[2])+' ／ 腰 '+num(dims(entry['es']['pelvis'])[2])
            else:
                caption='上腕：前腕 55：45 ／ '+('比較元の形状を維持してT配置' if entry['version']=='v02' else '胸・肩・太ももの量感を維持')
            fit(d,(xx+720,floor+56),caption,1400,37,INK,True,'mm')
        d.line((100,floor,3100,floor),fill='#a0b0bc',width=3)
        text(d,(105,floor+10),'Y=0',26,SECOND)
    text(d,(100,3715),'v02は腕・手を一体で剛体配置してT化。v03は保存されたTポーズをそのまま表示。',31,SECOND)
    footer(im,f'原本SHA-256  v02 {before["sha256"][:16]}  /  v03 {after["sha256"][:16]}')
    im.convert('RGB').save(OUT/f'{code}-before-after.png',optimize=True)

# Torso and upper thigh expose the actual pelvis/leg contact in exact side view.
im=canvas(2000,'胸・胴・腰の厚み｜腕を隠した真横','胸の厚みを残し、胴と腰を薄く。腰は幅のある低い直方体。太ももとの接合も表示。')
d=ImageDraw.Draw(im)
for xx,e in zip(X,panels):
    text(d,(xx+360,296),e['code']+'｜'+e['version'],41,INK,True,'mm')
    view=composite(im,e,'torso',xx,330);d=ImageDraw.Draw(im)
    for name,jp in [('chest','胸'),('abdomen','胴'),('pelvis','腰')]:
        el=e['es'][name];lo,hi=np.array(el['from']),np.array(el['to']);mid=(lo+hi)/2
        dimension(d,project(view,[hi[0],mid[1],lo[2]],(xx,330)),project(view,[hi[0],mid[1],hi[2]],(xx,330)),jp+' '+num(hi[2]-lo[2]),offset=(0,-38))
    p=e['es']['pelvis'];lo,hi=np.array(p['from']),np.array(p['to'])
    a=project(view,[hi[0],lo[1],hi[2]],(xx,330));b=project(view,[hi[0],hi[1],hi[2]],(xx,330));a[0]-=28;b[0]-=28
    dimension(d,a,b,'高 '+num(hi[1]-lo[1]),offset=(-76,0),size=37)
    text(d,(xx+360,1535),'腰 '+size_string(dims(p)),39,INK,True,'mm')
    text(d,(xx+360,1600),'胴 '+size_string(dims(e['es']['abdomen'])),37,SECOND,False,'mm')
d.rounded_rectangle((100,1690,3100,1855),radius=14,fill=PALE)
text(d,(135,1710),'寸法の並び：幅 × 高さ × 奥行き。3辺が等しい腰の条件はv03で撤回。',39,INK,True)
text(d,(135,1780),'胸の形と女性胸下の回転2立方体、太ももの形・脚の長さを維持。',37,SECOND)
footer(im,'同じ正投影カメラ・倍率。箱の斜面化や面取りは行わない。')
im.convert('RGB').save(OUT/'torso-before-after.png',optimize=True)

# Hands are aligned by the same wrist/palm frame, not by global body coordinates.
im=canvas(2000,'親指を手首寄りへ｜箱本体と支点を一緒に移動','全身と同じ右手＋前腕端を斜め表示。掌・手首を基準に前後を整列。W=手首、T=親指支点。')
d=ImageDraw.Draw(im)
for xx,e in zip(X,panels):
    text(d,(xx+360,296),e['code']+'｜'+e['version'],41,INK,True,'mm')
    view=composite(im,e,'hand',xx,330);d=ImageDraw.Draw(im);w=wrist(e);r=palm_rotation(e)
    if e['version']=='v03':
        old=models[(e['code'],'v02')];oldr=palm_rotation(old);oldw=wrist(old)
        aligned=[w+r@(oldr.T@(p-oldw)) for p in vertices(old,old['es']['hand_R_thumb'])]
        dashed(d,hull([project(view,p,(xx,330)) for p in aligned]))
        oldt=w+r@thumb_palm_local(old);newt=display_point(e,'hand_R_thumb',e['es']['hand_R_thumb']['origin'])
        a=project(view,oldt,(xx,330));b=project(view,newt,(xx,330));arrow(d,a,b,T_COLOR,4)
    pp=project(view,w,(xx,330));marker(d,pp,W_COLOR)
    d.line((xx+65,pp[1]-28,pp[0]-17,pp[1]-4),fill=W_COLOR,width=3)
    box_text(d,(xx+42,pp[1]-28),'W',40,W_COLOR)
    tp=project(view,display_point(e,'hand_R_thumb',e['es']['hand_R_thumb']['origin']),(xx,330));marker(d,tp,T_COLOR)
    d.line((tp[0]+17,tp[1],xx+640,tp[1]+35),fill=T_COLOR,width=3);box_text(d,(xx+665,tp[1]+35),'T',40,T_COLOR)
    distance=-thumb_palm_local(e)[1]
    text(d,(xx+360,1517),'手首面→親指根元 '+num(distance),38,INK,True,'mm')
    if e['version']=='v03':
        text(d,(xx+360,1582),'破線＝掌基準で重ねたv02の箱',30,OLD,True,'mm')
    else:
        text(d,(xx+360,1582),'親指の元の箱と支点',32,SECOND,False,'mm')
d.rounded_rectangle((100,1680,3100,1855),radius=14,fill=PALE)
text(d,(135,1701),'掌基準の移動：男女とも手首側へ +0.25u。根元距離は 0.35 → 0.10u。',40,INK,True)
text(d,(135,1775),'掌・他4指は同じ。親指の箱8頂点と支点を同量移動し、掌側面に接続。',36,SECOND)
footer(im,'手全体の移動ではない。5本は等長・平行、左右鏡像。親指は前腕に接続しない。')
im.convert('RGB').save(OUT/'hand-before-after.png',optimize=True)

# Limbs: same shoulder and thigh mass, deliberately different terminal sections.
im=canvas(3000,'腕・脚の先端差｜肩と太ももの量感を残す','同一縮尺の部分拡大。右腕は肩基準、右脚は床基準。寸法は幅 × 奥行き。')
d=ImageDraw.Draw(im)
for xx,e in zip(X,panels):
    text(d,(xx+360,296),e['code']+'｜'+e['version'],41,INK,True,'mm')
    composite(im,e,'arm',xx,350);d=ImageDraw.Draw(im)
    upper=dims(e['es']['arm_R_upper']);fore=dims(e['es']['arm_R_lower'])
    text(d,(xx+360,1420),'上腕 '+size_string(upper[[0,2]]),38,INK,True,'mm')
    text(d,(xx+360,1482),'前腕 '+size_string(fore[[0,2]]),38,ACCENT,True,'mm')
    text(d,(xx+360,1545),'支点間 55：45（試案を維持）',31,SECOND,False,'mm')
    text(d,(xx+360,1638),'太もも → すね → 足',38,INK,True,'mm')
    view=composite(im,e,'leg',xx,1685);d=ImageDraw.Draw(im)
    floor=project(view,[e['es']['leg_R_thigh']['origin'][0],0,-.3],(xx,1685))[1]
    d.line((xx,floor,xx+720,floor),fill='#a0b0bc',width=3)
    thigh=dims(e['es']['leg_R_thigh']);shin=dims(e['es']['leg_R_shin']);foot=dims(e['es']['leg_R_foot'])
    text(d,(xx+360,2737),'太もも '+size_string(thigh[[0,2]]),36,INK,True,'mm')
    text(d,(xx+360,2798),'すね '+size_string(shin[[0,2]])+' ／ 足幅 '+num(foot[0]),34,ACCENT,True,'mm')
footer(im,'上腕・太ももは維持。前腕・すね・足幅を段階的に変更。脚3箱の長さと接合を維持。')
im.convert('RGB').save(OUT/'limbs-before-after.png',optimize=True)

im=canvas(1600,'B-M2 / B-F2  無地素体 v03','胸・肩・太ももの量感を保ち、胴・腰・先端の幅と厚みに差を付けた採用前ラフ。')
d=ImageDraw.Draw(im)
for xx,code in [(100,'B-M2'),(1660,'B-F2')]:
    e=models[(code,'v03')];text(d,(xx+720,300),code+'｜'+('成人男性' if code=='B-M2' else '成人女性'),43,INK,True,'mm')
    view=composite(im,e,'three_quarter',xx,360);d=ImageDraw.Draw(im)
    floor=project(view,[0,0,0],(xx,360))[1];d.line((xx,floor,xx+1440,floor),fill='#a0b0bc',width=3)
text(d,(100,1424),'男女共通の正投影カメラ・縮尺・床線。v03保存Tポーズ、斜め前45°。',35,SECOND)
footer(im,'箱数：男性27・女性29。無地単色。顔・肌・髪・服・可動リグは追加しない。')
im.convert('RGB').save(OUT/'v03-overview.png',optimize=True)

clean={k:v for k,v in manifest.items() if k!='models'}
clean['models']=[{k:v for k,v in e.items() if k not in ('data','es')} for e in manifest['models']]
(V03/'render-manifest.json').write_text(json.dumps(clean,ensure_ascii=False,indent=2)+'\n')
for p in sorted(OUT.glob('*.png')):
    with Image.open(p) as image:print(p.name,image.size,p.stat().st_size)
