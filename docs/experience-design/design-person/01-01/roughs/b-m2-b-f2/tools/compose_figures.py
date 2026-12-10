"""Compose annotated PNGs from exact-model orthographic renders.

Example: python tools/compose_figures.py --input /tmp/liferp-render
Annotations are projections of model coordinates, never changes to the mesh.
"""
import argparse
import hashlib
import json
import math
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser()
parser.add_argument('--input',type=Path,default=Path(tempfile.gettempdir())/'liferp-b-base-render-v02')
args=parser.parse_args()
RENDER=args.input.resolve()
OUT=ROOT/'v02'/'figures';OUT.mkdir(parents=True,exist_ok=True)
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
BG='#f7f9fb';INK='#20313f';SECOND='#546572';LINE='#ccd6df';ACCENT='#246d83'
S_COLOR='#237a5c';E_COLOR='#ca7026';W_COLOR='#2466a2';T_COLOR='#a84079'
COLORS={'S':S_COLOR,'E':E_COLOR,'W':W_COLOR}
X=[100,860,1620,2380]

def f(size,bold=False):return ImageFont.truetype(BOLD if bold else FONT,size)
def num(v,places=3):return f'{float(v):.{places}f}'.rstrip('0').rstrip('.')
def text(draw,xy,value,size=30,color=INK,bold=False,anchor=None):
    draw.text(xy,value,font=f(size,bold),fill=color,anchor=anchor)
def fit(draw,xy,value,maxwidth,size=30,color=SECOND,bold=False):
    while draw.textbbox((0,0),value,font=f(size,bold))[2]>maxwidth and size>18:size-=1
    text(draw,xy,value,size,color,bold)
def box_text(draw,xy,value,size=28,color=ACCENT,anchor='mm'):
    ff=f(size,True)
    bbox=draw.textbbox(xy,value,font=ff,anchor=anchor)
    draw.rounded_rectangle((bbox[0]-7,bbox[1]-3,bbox[2]+7,bbox[3]+5),radius=4,fill=BG)
    draw.text(xy,value,font=ff,fill=color,anchor=anchor)
def canvas(height,title,subtitle,width=3200):
    im=Image.new('RGBA',(width,height),BG);d=ImageDraw.Draw(im)
    text(d,(100,55),'LifeRP 01-01  /  採用前ラフ v02',34,SECOND,True)
    text(d,(100,115),title,62,INK,True)
    fit(d,(100,207),subtitle,width-200,30)
    d.line((100,258,width-100,258),fill=LINE,width=2)
    return im
def footer(im,extra=''):
    d=ImageDraw.Draw(im);h=im.height;w=im.width
    d.line((100,h-108,w-100,h-108),fill=LINE,width=2)
    fit(d,(100,h-87),extra or '提出 .bbmodel の座標・回転から描画。色付きの目印と寸法線は確認用注釈。',w-200,24)
    text(d,(100,h-45),'寸法：モデル単位（16 = 1 m）',23,SECOND)
    text(d,(w-100,h-45),'Blockbench 実開き未確認',24,SECOND,True,'ra')
def composite(im,entry,key,x,y):
    view=entry['views'][key]
    img=Image.open(RENDER/view['image']).convert('RGBA')
    assert img.size==(view['width'],view['height'])
    im.alpha_composite(img,(int(x),int(y)))
    return view
def project(view,p,xy=(0,0)):
    q=np.array(p)-np.array(view['center'])
    k=view['height']/view['span']
    return np.array([xy[0]+view['width']/2+np.dot(q,view['right'])*k,
                     xy[1]+view['height']/2-np.dot(q,view['up'])*k])
def arrow(draw,p1,p2,color=ACCENT,width=3,heads=True):
    a=np.array(p1,float);b=np.array(p2,float);draw.line((tuple(a),tuple(b)),fill=color,width=width)
    if heads:
        delta=b-a;length=np.linalg.norm(delta)
        if length<1:return
        u=delta/length;n=np.array([-u[1],u[0]])
        for p,v in [(a,u),(b,-u)]:
            draw.polygon([tuple(p),tuple(p+v*11+n*5),tuple(p+v*11-n*5)],fill=color)
def dimension(draw,p1,p2,label,vertical=False,label_offset=(0,-27),color=ACCENT):
    arrow(draw,p1,p2,color)
    middle=(np.array(p1)+np.array(p2))/2
    box_text(draw,tuple(middle+label_offset),label,27,color)
def point(draw,xy,label,color,offset=(21,0),radius=9):
    x,y=map(float,xy)
    draw.ellipse((x-radius-3,y-radius-3,x+radius+3,y+radius+3),fill=BG)
    draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill=color)
    box_text(draw,(x+offset[0],y+offset[1]),label,27,color,'lm' if offset[0]>0 else 'rm')
def projected_outline(element,view,offset):
    """Convex outline of the original cuboid after its actual Euler rotation."""
    x,y,z=np.radians(element.get('rotation',[0,0,0]))
    rx=np.array(((1,0,0),(0,math.cos(x),-math.sin(x)),(0,math.sin(x),math.cos(x))))
    ry=np.array(((math.cos(y),0,math.sin(y)),(0,1,0),(-math.sin(y),0,math.cos(y))))
    rz=np.array(((math.cos(z),-math.sin(z),0),(math.sin(z),math.cos(z),0),(0,0,1)))
    rotation=rz@ry@rx;origin=np.array(element['origin'],float)
    lo,hi=element['from'],element['to']
    vertices=[origin+rotation@(np.array((a,b,c))-origin)
              for a in (lo[0],hi[0]) for b in (lo[1],hi[1]) for c in (lo[2],hi[2])]
    points=sorted(set(tuple(round(float(v),7) for v in project(view,p,offset)) for p in vertices))
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    lower=[];upper=[]
    for p in points:
        while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=1e-6:lower.pop()
        lower.append(p)
    for p in reversed(points):
        while len(upper)>=2 and cross(upper[-2],upper[-1],p)<=1e-6:upper.pop()
        upper.append(p)
    return lower[:-1]+upper[:-1]
def dashed_outline(draw,points,color=T_COLOR,width=3,dash=12,gap=8):
    for a,b in zip(points,points[1:]+points[:1]):
        a=np.array(a);delta=np.array(b)-a;length=np.linalg.norm(delta)
        if length<1e-9:continue
        unit=delta/length
        for start in np.arange(0,length,dash+gap):
            draw.line((tuple(a+unit*start),tuple(a+unit*min(start+dash,length))),fill=color,width=width)
def dims(e):return np.array(e['to'])-np.array(e['from'])
def model_data(entry):return entry['data']
def metrics(entry):
    es=entry['elements'];s=np.array(es['arm_R_upper']['origin']);e=np.array(es['arm_R_lower']['origin']);w=np.array(es['hand_R_palm']['origin'])
    upper=np.linalg.norm(e-s);lower=np.linalg.norm(w-e)
    return {'abdomen':dims(es['abdomen'])[1],'pelvis':dims(es['pelvis'])[0],
            'upper':upper,'lower':lower,'total':upper+lower,'ratio':100*upper/(upper+lower),
            'finger':dims(es['hand_R_index'])[1], 'height':entry['bounds'][1][1]}

manifest=json.loads((RENDER/'manifest.json').read_text())
M={}
for entry in manifest['models']:
    p=ROOT/entry['model'];raw=p.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==entry['sha256'],'Render/source SHA mismatch'
    entry['data']=json.loads(raw)
    entry['elements']={e['name']:e for e in entry['data']['elements']}
    M[(entry['code'],entry['version'])]=entry

def body_annotations(im,entry,view,offset,key):
    d=ImageDraw.Draw(im);es=entry['elements']
    for label,name in [('S','arm_R_upper'),('E','arm_R_lower'),('W','hand_R_palm')]:
        point(d,project(view,es[name]['origin'],offset),label,COLORS[label],(-24,0) if key=='front' else (25,0),8)
    pelvis=es['pelvis'];lo=np.array(pelvis['from']);hi=np.array(pelvis['to']);mid=(lo+hi)/2
    if key=='front':
        a=[lo[0],mid[1],lo[2]];b=[hi[0],mid[1],lo[2]];label='腰幅 '+num(hi[0]-lo[0])
    else:
        a=[hi[0],mid[1],lo[2]];b=[hi[0],mid[1],hi[2]];label='腰奥行 '+num(hi[2]-lo[2])
    dimension(d,project(view,a,offset),project(view,b,offset),label,label_offset=(0,-26) if key=='front' else (0,32))
    abdomen=es['abdomen'];lo=np.array(abdomen['from']);hi=np.array(abdomen['to']);mid=(lo+hi)/2
    a=project(view,[mid[0],lo[1],mid[2]],offset);b=project(view,[mid[0],hi[1],mid[2]],offset)
    dimension(d,a,b,'胴 '+num(hi[1]-lo[1]),vertical=True,label_offset=(91,0))

for code in ('B-M2','B-F2'):
    before,after=M[(code,'v01')],M[(code,'v02')]
    a,b=metrics(before),metrics(after)
    im=canvas(2100,f'{code}  修正前後｜真正面・真横','姿勢・照明・縮尺・床線を共通化。S = 肩支点、E = 肘、W = 手首。')
    d=ImageDraw.Draw(im)
    columns=[(before,'front','修正前 v01｜真正面'),(after,'front','修正後 v02｜真正面'),
             (before,'right','修正前 v01｜右真横'),(after,'right','修正後 v02｜右真横')]
    for x,(entry,key,title) in zip(X,columns):
        text(d,(x+360,293),title,31,INK,True,'mm')
        view=composite(im,entry,key,x,330)
        body_annotations(im,entry,view,(x,330),key)
    d=ImageDraw.Draw(im)
    floor=project(columns[0][0]['views']['front'],[0,0,0],(X[0],330))[1]
    d.line((100,floor,3100,floor),fill='#a0b0bc',width=3)
    text(d,(100,floor+18),'共通床線 Y = 0',26,SECOND)
    text(d,(3100,floor+18),'男女・修正前後で同一倍率',26,SECOND,False,'ra')
    d.rounded_rectangle((100,1630,3100,1940),radius=16,fill='#e8eff4')
    text(d,(133,1654),f'胴長  {num(a["abdomen"])} → {num(b["abdomen"])}  （+{num(b["abdomen"]-a["abdomen"])}）',36,INK,True)
    text(d,(1640,1654),f'腰の3辺  {num(a["pelvis"])} → {num(b["pelvis"])}  （各 {num(b["pelvis"]-a["pelvis"])}）',36,INK,True)
    text(d,(133,1723),f'肩→手首  {num(a["total"])} → {num(b["total"])}  （全長を維持）',33,INK)
    text(d,(1640,1723),f'上腕：前腕  {num(a["ratio"],2)}：{num(100-a["ratio"],2)} → 55：45',33,INK)
    text(d,(133,1790),'脚6箱の形・長さ・座標は維持。胴の伸長を脚の短縮で相殺しない。',31,SECOND)
    text(d,(133,1845),'親指の根元・支点はすでに掌側面に接続済み。手の相対形状は維持。',31,SECOND)
    text(d,(133,1892),'55：45と今回の胴・腰寸法は比較用の試案。採用判断はレビュー待ち。',28,ACCENT,True)
    footer(im,f'原本 SHA-256  v01 {before["sha256"][:16]}  /  v02 {after["sha256"][:16]}')
    im.convert('RGB').save(OUT/f'{code}-before-after.png',optimize=True)

# Shoulder-aligned detail isolates the measurement used for the 55:45 trial.
im=canvas(2000,'腕の比率｜肩支点→肘→手首','右腕を肩基準で整列し、同じ倍率で比較。手は上腕・前腕の比率に含めない。')
d=ImageDraw.Draw(im)
panels=[M[('B-M2','v01')],M[('B-M2','v02')],M[('B-F2','v01')],M[('B-F2','v02')]]
for x,entry in zip(X,panels):
    mm=metrics(entry);es=entry['elements']
    text(d,(x+360,293),f'{entry["code"]}｜'+('修正前 v01' if entry['version']=='v01' else '修正後 v02'),31,INK,True,'mm')
    view=composite(im,entry,'arm',x,330);d=ImageDraw.Draw(im)
    points={letter:project(view,es[name]['origin'],(x,330)) for letter,name in [('S','arm_R_upper'),('E','arm_R_lower'),('W','hand_R_palm')]}
    for letter,p in points.items():
        d.line((x+95,p[1],p[0]-15,p[1]),fill=COLORS[letter],width=2)
        d.line((p[0]+15,p[1],x+555,p[1]),fill=COLORS[letter],width=2)
        point(d,p,letter,COLORS[letter],(-190,0),10)
    for top,bottom,value,label in [('S','E',mm['upper'],'上腕'),('E','W',mm['lower'],'前腕')]:
        p1=(x+555,points[top][1]);p2=(x+555,points[bottom][1]);arrow(d,p1,p2,ACCENT)
        yy=(p1[1]+p2[1])/2
        text(d,(x+578,yy-34),label,25,ACCENT,True)
        text(d,(x+578,yy+3),num(value),28,INK,True)
    d.rounded_rectangle((x,1570,x+720,1795),radius=12,fill='#e8eff4')
    text(d,(x+360,1607),f'{num(mm["ratio"],2)}：{num(100-mm["ratio"],2)}',40,ACCENT,True,'mm')
    text(d,(x+360,1671),f'肩→手首 {num(mm["total"])}',31,INK,True,'mm')
    text(d,(x+360,1728),'支点間の距離で計測',27,SECOND,False,'mm')
    text(d,(x+35,points['W'][1]+22),'手：比率に含めない',24,SECOND)
text(d,(100,1830),'肩支点は上腕箱の上端から0.3内側。箱の高さと支点間の長さを区別する。',29,SECOND)
footer(im,'55：45はユーザー指定の比較試案。参照動画の実測値・確定寸法ではない。')
im.convert('RGB').save(OUT/'arms-before-after.png',optimize=True)

# Two sides of each unchanged hand show the actual thumb origin.
im=canvas(1800,'親指の接合｜同じ右手の掌側・真横','v02の全身モデルと同じ手の6箱。W = 手首、T = 親指の支点。')
d=ImageDraw.Draw(im)
handpanels=[(M[('B-M2','v02')],'palm','B-M2｜掌側'),(M[('B-M2','v02')],'hand_side','B-M2｜真横'),
            (M[('B-F2','v02')],'palm','B-F2｜掌側'),(M[('B-F2','v02')],'hand_side','B-F2｜真横')]
for x,(entry,key,title) in zip(X,handpanels):
    text(d,(x+360,293),title,32,INK,True,'mm')
    view=composite(im,entry,key,x,330);d=ImageDraw.Draw(im)
    if key=='hand_side':
        dashed_outline(d,projected_outline(entry['elements']['hand_R_thumb'],view,(x,330)))
        text(d,(x+360,1348),'破線＝親指の投影（掌と重なる）',26,T_COLOR,True,'mm')
    for letter,name,color in [('W','hand_R_palm',W_COLOR),('T','hand_R_thumb',T_COLOR)]:
        p=project(view,entry['elements'][name]['origin'],(x,330))
        point(d,p,letter,color,(26,0),11)
    text(d,(x+360,1440),f'5本とも長さ {num(metrics(entry)["finger"])}・平行',30,INK,True,'mm')
d.rounded_rectangle((100,1510,3100,1658),radius=14,fill='#e8eff4')
text(d,(132,1530),'Tは手首寄りの手のひら側面上。親指の箱は掌へ直接接続し、前腕には付けない。',32,INK,True)
text(d,(132,1588),'v01で条件を満たしていたため、手の形・指長・支点の相対位置を維持。左右は鏡像。',31,SECOND)
footer(im,'根元の位置が異なるため、親指と他4指の先端を同じ高さに揃えない。')
im.convert('RGB').save(OUT/'hand-attachments.png',optimize=True)

# Exact side view with the arms hidden makes torso/pelvis changes legible.
im=canvas(1900,'胴・腰の接合｜腕を非表示にした真横','胸と胴の独立した2箱、腰の立方体を維持。女性胸の左右2立方体・X回転20°も維持。')
d=ImageDraw.Draw(im)
for x,entry in zip(X,panels):
    text(d,(x+360,293),f'{entry["code"]}｜'+('修正前 v01' if entry['version']=='v01' else '修正後 v02'),31,INK,True,'mm')
    view=composite(im,entry,'torso',x,330);d=ImageDraw.Draw(im);es=entry['elements']
    pel=es['pelvis'];lo=np.array(pel['from']);hi=np.array(pel['to']);mid=(lo+hi)/2
    dimension(d,project(view,[hi[0],mid[1],lo[2]],(x,330)),project(view,[hi[0],mid[1],hi[2]],(x,330)),
              '奥行 '+num(hi[2]-lo[2]),label_offset=(0,-28))
    p1=project(view,[hi[0],lo[1],hi[2]],(x,330));p2=project(view,[hi[0],hi[1],hi[2]],(x,330))
    p1[0]-=27;p2[0]-=27
    dimension(d,p1,p2,'高 '+num(hi[1]-lo[1]),vertical=True,label_offset=(-62,0))
    ab=es['abdomen'];lo=np.array(ab['from']);hi=np.array(ab['to']);mid=(lo+hi)/2
    p1=project(view,[mid[0],lo[1],mid[2]],(x,330));p2=project(view,[mid[0],hi[1],mid[2]],(x,330))
    dimension(d,p1,p2,'胴 '+num(hi[1]-lo[1]),vertical=True,label_offset=(98,0))
    mm=metrics(entry)
    text(d,(x+360,1490),f'腰 {num(mm["pelvis"])} × {num(mm["pelvis"])} × {num(mm["pelvis"])}',32,INK,True,'mm')
    text(d,(x+360,1545),f'胴長 {num(mm["abdomen"])}',30,SECOND,False,'mm')
d.rounded_rectangle((100,1622,3100,1755),radius=13,fill='#e8eff4')
text(d,(132,1640),'胴長は男女とも +1.6。腰の各辺は -0.8。脚の長さ・足裏の床高は維持。',32,INK,True)
text(d,(132,1694),'今回の数値はレビュー待ち。胴の伸長と腰の縮小により、胸・首・頭・肩・手首は床から +0.8。',30,SECOND)
footer(im)
im.convert('RGB').save(OUT/'torso-before-after.png',optimize=True)

# Cover illustration: no dimensions obscuring the edited silhouettes.
im=canvas(1700,'B-M2 / B-F2  無地素体 v02','モデル由来の採用前ラフ。箱の構成を保ち、胴・腰・腕の比率を比較する。',2400)
d=ImageDraw.Draw(im)
for x,code in [(150,'B-M2'),(1350,'B-F2')]:
    entry=M[(code,'v02')]
    text(d,(x+450,292),code+'｜'+('成人男性' if code=='B-M2' else '成人女性'),35,INK,True,'mm')
    view=composite(im,entry,'three_quarter',x,325)
    floor=project(view,[0,0,0],(x,325))[1]
d=ImageDraw.Draw(im)
d.line((100,floor,2300,floor),fill='#a0b0bc',width=3)
footer(im,'同じ単色・正投影・倍率・姿勢・床線。斜め前45°。')
im.convert('RGB').save(OUT/'v02-overview.png',optimize=True)

clean_manifest={k:v for k,v in manifest.items() if k!='models'}
clean_manifest['models']=[{k:v for k,v in e.items() if k not in ('data','elements')} for e in manifest['models']]
(ROOT/'v02'/'render-manifest.json').write_text(json.dumps(clean_manifest,ensure_ascii=False,indent=2))
for p in sorted(OUT.glob('*.png')):
    with Image.open(p) as image:
        print(p.name,image.size,p.stat().st_size)
