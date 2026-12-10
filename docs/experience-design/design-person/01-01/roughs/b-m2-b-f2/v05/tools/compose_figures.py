"""Compose seven v04/v05 comparison sheets from exact submitted-model renders.

  python v05/tools/compose_figures.py --input /tmp/liferp-v05-render

All annotations refer to saved cuboid vertices. The supplementary hand colours
identify the SAME named elements across versions; they are not model textures.
No shape, silhouette, pose, perspective or model part is painted or replaced.
"""
import argparse
import hashlib
import json
import math
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[2]
V05=ROOT/'v05'
parser=argparse.ArgumentParser()
parser.add_argument('--input',type=Path,default=Path(tempfile.gettempdir())/'liferp-v05-render')
args=parser.parse_args()
RENDER=args.input.resolve(); OUT=V05/'figures'; OUT.mkdir(parents=True,exist_ok=True)
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
BG,INK,SECOND,LINE,ACCENT,PALE='#f7f9fb','#20313f','#546572','#ccd6df','#246d83','#e8eff4'
OLD='#a47c87'; NORMAL='#a44979'
COLORS={'thumb':'#4579ad','index':'#208e89','middle':'#c08a24','ring':'#8b5da6','little':'#c45b5b'}
JAPANESE={'thumb':'親指','index':'人差し指','middle':'中指','ring':'薬指','little':'小指'}
SHORT={'thumb':'親','index':'人','middle':'中','ring':'薬','little':'小'}


def font(size,bold=False): return ImageFont.truetype(BOLD if bold else FONT,size)
def num(v,places=3): return f'{float(v):.{places}f}'.rstrip('0').rstrip('.')
def text(d,xy,value,size=40,color=INK,bold=False,anchor=None):
    d.text(xy,value,font=font(size,bold),fill=color,anchor=anchor)
def fit(d,xy,value,maxwidth,size=40,color=SECOND,bold=False,anchor=None):
    while d.textbbox((0,0),value,font=font(size,bold))[2]>maxwidth and size>22: size-=1
    text(d,xy,value,size,color,bold,anchor)
def box_text(d,xy,value,size=36,color=ACCENT,anchor='mm'):
    ft=font(size,True); b=d.textbbox(xy,value,font=ft,anchor=anchor)
    d.rounded_rectangle((b[0]-8,b[1]-3,b[2]+8,b[3]+5),radius=4,fill=BG)
    d.text(xy,value,font=ft,fill=color,anchor=anchor)
def canvas(height,title,subtitle,width=3200):
    im=Image.new('RGBA',(width,height),BG); d=ImageDraw.Draw(im)
    text(d,(100,55),'LifeRP 01-01  /  採用前ラフ v05',36,SECOND,True)
    text(d,(100,115),title,62,INK,True)
    fit(d,(100,207),subtitle,width-200,34)
    d.line((100,258,width-100,258),fill=LINE,width=2)
    return im
def footer(im,extra=''):
    d=ImageDraw.Draw(im); w,h=im.size
    d.line((100,h-108,w-100,h-108),fill=LINE,width=2)
    fit(d,(100,h-87),extra or '保存 .bbmodel の箱をそのまま描画。線・点・数値は実座標からの確認用注記。',w-200,27)
    text(d,(100,h-44),'寸法単位 u：16u = 1m',25,SECOND)
    text(d,(w-100,h-44),'Blockbench 実開き未確認',26,SECOND,True,'ra')
def rotation(values):
    x,y,z=np.radians(values)
    rx=np.array(((1,0,0),(0,math.cos(x),-math.sin(x)),(0,math.sin(x),math.cos(x))))
    ry=np.array(((math.cos(y),0,math.sin(y)),(0,1,0),(-math.sin(y),0,math.cos(y))))
    rz=np.array(((math.cos(z),-math.sin(z),0),(math.sin(z),math.cos(z),0),(0,0,1)))
    return rz@ry@rx
def vertices(e):
    o=np.array(e['origin']); r=rotation(e.get('rotation',[0,0,0])); lo,hi=e['from'],e['to']
    return np.array([o+r@(np.array((x,y,z))-o) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])
def center(e): return vertices(e).mean(axis=0)
def dims(e): return np.round(np.array(e['to'])-np.array(e['from']),9)
def size_string(v): return ' × '.join(num(x) for x in v)
def project(view,p,offset=(0,0)):
    q=np.array(p)-np.array(view['center']); k=view['height']/view['span']
    return np.array([offset[0]+view['width']/2+np.dot(q,view['right'])*k,
                     offset[1]+view['height']/2-np.dot(q,view['up'])*k])
def composite(im,entry,key,x,y):
    view=entry['views'][key]; rendered=Image.open(RENDER/view['image']).convert('RGBA')
    assert rendered.size==(view['width'],view['height'])
    im.alpha_composite(rendered,(int(x),int(y))); return view
def arrow(d,a,b,color=ACCENT,width=3,heads=True,both=True):
    a,b=np.array(a,float),np.array(b,float); d.line((tuple(a),tuple(b)),fill=color,width=width)
    length=np.linalg.norm(b-a)
    if not heads or length<1: return
    u=(b-a)/length; n=np.array([-u[1],u[0]]); head=min(13,length*.34)
    for p,v in ([(a,u),(b,-u)] if both else [(b,-u)]):
        d.polygon([tuple(p),tuple(p+v*head+n*5),tuple(p+v*head-n*5)],fill=color)
def dimension(d,a,b,label,offset=(0,-35),color=ACCENT,size=35):
    arrow(d,a,b,color); box_text(d,tuple((np.array(a)+np.array(b))/2+offset),label,size,color)
def marker(d,p,color,r=7):
    x,y=map(float,p); d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),fill=BG); d.ellipse((x-r,y-r,x+r,y+r),fill=color)
def dashed(d,points,color=OLD,width=3,dash=12,gap=8):
    for a,b in zip(points,points[1:]):
        a=np.array(a); delta=np.array(b)-a; length=np.linalg.norm(delta)
        if length<1e-8: continue
        u=delta/length
        for t in np.arange(0,length,dash+gap): d.line((tuple(a+u*t),tuple(a+u*min(t+dash,length))),fill=color,width=width)
def save(im,name):
    im.convert('RGB').save(OUT/name,optimize=True)
    return {'file':str((OUT/name).relative_to(ROOT)),'sha256':hashlib.sha256((OUT/name).read_bytes()).hexdigest(),'width':im.width,'height':im.height}

manifest=json.loads((RENDER/'manifest.json').read_text())
models={}
for entry in manifest['models']:
    raw=(ROOT/entry['model']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==entry['sha256'],'Model changed after rendering'
    entry['data']=json.loads(raw); entry['es']={e['name']:e for e in entry['data']['elements']}
    models[(entry['code'],entry['version'])]=entry
assert len(models)==4
figures=[]

# Whole bodies: exact same pose, camera, pixel scale and floor.
for code in ('B-M2','B-F2'):
    before,after=models[(code,'v04')],models[(code,'v05')]
    im=canvas(2800,f'{code}  v04 → v05｜腰の厚みと脚のつながり',
              '両版の保存Tポーズを、同じ正投影カメラ・縮尺・照明・床線で比較。')
    d=ImageDraw.Draw(im)
    for ri,(key,label) in enumerate([('front','真正面'),('right','真横')]):
        yy=350+1150*ri
        for xx,entry in [(100,before),(1660,after)]:
            text(d,(xx+720,yy-58),f'{entry["version"]}｜{label}',48,INK,True,'mm')
            view=composite(im,entry,key,xx,yy); d=ImageDraw.Draw(im)
            pelvis=entry['es']['pelvis']; thigh=entry['es']['leg_R_thigh']
            lo=project(view,[0,pelvis['from'][1],0],(xx,yy))[1]
            hi=project(view,[0,pelvis['to'][1],0],(xx,yy))[1]
            d.line((xx+820,hi,xx+1040,hi),fill=SECOND,width=2)
            dimension(d,(xx+1010,lo),(xx+1010,hi),f'腰高 {num(dims(pelvis)[1])}',offset=(135,0),size=40)
            if entry['version']=='v05':
                old_y=project(view,[0,before['es']['pelvis']['from'][1],0],(xx,yy))[1]
                dashed(d,[(xx+820,old_y),(xx+1030,old_y)],color=OLD,width=2)
                fit(d,(xx+1070,lo+38),'下端 +0.8u',330,35,ACCENT,True)
            floor=project(view,[0,0,0],(xx,yy))[1]
            fit(d,(xx+720,floor+53),f'腰 {size_string(dims(pelvis))} ／ 太もも高 {num(dims(thigh)[1])}',1400,37,INK,True,'mm')
        d.line((100,floor,3100,floor),fill='#a0b0bc',width=3); text(d,(105,floor+10),'Y=0',26,SECOND)
    note='固定：腰上端・胴・胸郭・膝・足裏・全高。腰の幅と奥行きは維持。'
    if code=='B-F2': note+=' 胸下の箱は別図で確認。'
    fit(d,(100,2608),note,3000,40,INK,True)
    footer(im,f'原本SHA-256  v04 {before["sha256"][:16]}  /  v05 {after["sha256"][:16]}')
    figures.append(save(im,f'{code}-before-after.png'))

# Pelvis and legs: both sexes, same full-to-floor crop, with actual contacts marked.
im=canvas(3100,'腰と脚｜下端を上げて腰を薄くする',
          '腰上端と胴は固定。腰下端 +0.8u・腿上端 +0.8u。腰・胴・脚のみ表示し、腕と頭・胸を非表示。')
d=ImageDraw.Draw(im)
panels=[models[(code,version)] for code in ('B-M2','B-F2') for version in ('v04','v05')]
for ri,(key,view_label) in enumerate([('pelvis_front','真正面'),('pelvis_side','真横')]):
    yy=350+1330*ri
    for xx,entry in zip((100,860,1620,2380),panels):
        text(d,(xx+360,yy-55),entry['code']+'｜'+entry['version']+' '+view_label,36,INK,True,'mm')
        view=composite(im,entry,key,xx,yy); d=ImageDraw.Draw(im)
        pelvis=entry['es']['pelvis']; thigh=entry['es']['leg_R_thigh']
        ytop=project(view,[0,pelvis['to'][1],0],(xx,yy))[1]
        ylow=project(view,[0,pelvis['from'][1],0],(xx,yy))[1]
        knee=project(view,[0,thigh['from'][1],0],(xx,yy))[1]
        floor=project(view,[0,0,0],(xx,yy))[1]
        d.line((xx+170,ylow,xx+548,ylow),fill=ACCENT,width=3)
        dimension(d,(xx+552,ylow),(xx+552,ytop),num(dims(pelvis)[1])+'u',offset=(70,0),size=34)
        dashed(d,[(xx+170,knee),(xx+548,knee)],color=SECOND,width=2)
        box_text(d,(xx+360,knee+28),'膝 Y='+num(thigh['from'][1]),30,SECOND)
        if entry['version']=='v05':
            old=models[(entry['code'],'v04')]['es']['pelvis']
            old_y=project(view,[0,old['from'][1],0],(xx,yy))[1]
            dashed(d,[(xx+170,old_y),(xx+548,old_y)],color=OLD,width=2)
        text(d,(xx+360,floor+49),f'腰下端＝腿上端 Y {num(pelvis["from"][1])}',32,INK,True,'mm')
        text(d,(xx+360,floor+95),f'腰高 {num(dims(pelvis)[1])} ／ 腿高 {num(dims(thigh)[1])}',34,SECOND,False,'mm')
    d.line((100,floor,3100,floor),fill='#a0b0bc',width=3); text(d,(105,floor+8),'Y=0',25,SECOND)
fit(d,(100,2915),'青線＝実際の腰・腿の接合面（隙間0）。破線＝v04の腰下端。膝と足裏は同じ高さ。',3000,39,INK,True)
footer(im,'モデルの箱を選択表示した詳細図。箱の位置・回転・寸法はそのまま。v04/v05で各視点のカメラと倍率を共通化。')
figures.append(save(im,'pelvis-legs-before-after.png'))

# Chest: side silhouette plus front-oblique. Centres and face normals are real.
before,after=models[('B-F2','v04')],models[('B-F2','v05')]
im=canvas(2800,'B-F2｜胸下2立方体の実中心と向き',
          '同じ正投影・倍率で比較。腕・頭・腰・脚は非表示。胸郭・首・胴と胸下の2箱を表示。')
d=ImageDraw.Draw(im)
for ri,(key,label) in enumerate([('chest_side','真横'),('chest_oblique','斜め前（正投影）')]):
    yy=350+1090*ri
    for xx,entry in [(100,before),(1660,after)]:
        text(d,(xx+720,yy-58),entry['version']+'｜'+label,48,INK,True,'mm')
        view=composite(im,entry,key,xx,yy); d=ImageDraw.Draw(im)
        e=entry['es']['breast_R']; cen=center(e)
        normal=rotation(e['rotation'])@np.array((0,0,-1))
        front_face=cen+normal*dims(e)[2]/2
        cy=project(view,cen,(xx,yy)); cp=project(view,front_face,(xx,yy)); tip=project(view,front_face+normal*1.25,(xx,yy))
        elevation=math.degrees(math.asin(normal[1]))
        if key=='chest_side':
            dashed(d,[(xx+90,cy[1]),(cy[0],cy[1])],color=ACCENT,width=2)
            marker(d,cy,ACCENT,9)
            box_text(d,(xx+180,cy[1]+40),'実中心 Y '+num(cen[1],3),35,ACCENT,anchor='lm')
            arrow(d,cp,tip,NORMAL,width=5,both=False)
            horizontal=project(view,front_face+np.array((0,0,-1.25)),(xx,yy))
            dashed(d,[cp,horizontal],color=SECOND,width=2)
            marker(d,cp,NORMAL,5)
            fit(d,(xx+1040,yy+170),'正面の法線',340,37,NORMAL,True)
            fit(d,(xx+1040,yy+222),f'仰角 {elevation:+.0f}°',340,43,NORMAL,True)
            arrow(d,(xx+1070,yy+294),tip,NORMAL,width=2,heads=False)
        else:
            for side in ('R','L'):
                ce=center(entry['es']['breast_'+side]); point=project(view,ce,(xx,yy))
                marker(d,point,ACCENT,8)
                box_text(d,tuple(point+np.array((0,-35))),side,31,ACCENT)
            box_text(d,(xx+720,yy+842),'2箱の実中心は同じ高さ・左右対称',37,ACCENT)
        text(d,(xx+720,yy+955),f'実中心 Y {num(cen[1],3)} ／ 正面法線 {elevation:+.0f}° ／ 箱 2.4 × 2.4 × 2.4u',42,INK,True,'mm')
d.rounded_rectangle((100,2525,3100,2675),radius=14,fill=PALE)
text(d,(135,2541),'v05：箱の実中心 +0.4u（2.5cm）。正面が水平から下へ10°向く。',43,INK,True)
text(d,(135,2602),'回転だけで高さをごまかさず、実頂点から中心を測定。胸郭の位置・形、2立方体の寸法は維持。',37,SECOND)
footer(im,'丸点＝回転後8頂点の平均（実中心）。紫矢印＝実際の前面法線。破線＝水平の向き。支点の角度だけの表示ではない。')
figures.append(save(im,'B-F2-chest-before-after.png'))

# Both front hand closeups: uniform source plus fixed-name identity colours.
for code in ('B-M2','B-F2'):
    before,after=models[(code,'v04')],models[(code,'v05')]
    im=canvas(3300,f'{code}  v04 → v05｜左右の指の並び',
              '両手とも真正面。世界 +Y＝頭側を上に固定。上段は原本の無地、下段は同じ箱に付けた確認用の識別色。')
    d=ImageDraw.Draw(im)
    for ri,(side,label) in enumerate([('R','右手'),('L','左手')]):
        yy=350+1370*ri
        for xx,entry in [(100,before),(1660,after)]:
            text(d,(xx+720,yy-58),entry['version']+'｜'+label+'（本人基準）',45,INK,True,'mm')
            view=composite(im,entry,f'hand_{side}_front',xx,yy); d=ImageDraw.Draw(im)
            text(d,(xx+45,yy+35),'無地原本',33,SECOND,True)
            arrow(d,(xx+1350,yy+125),(xx+1350,yy+55),SECOND,width=3,both=False)
            text(d,(xx+1305,yy+142),'+Y',30,SECOND,True)
            identity_y=yy+610
            text(d,(xx+720,identity_y-42),'識別色｜同じ名前・同じUUIDの箱を追跡',35,SECOND,True,'mm')
            identity=composite(im,entry,f'hand_{side}_identity',xx,identity_y); d=ImageDraw.Draw(im)
            rows=[]
            for identity_name in ('thumb','index','middle','ring','little'):
                element=entry['es'][f'hand_{side}_{identity_name}']
                source=before['es'][f'hand_{side}_{identity_name}']
                assert element['uuid']==source['uuid'],'Named finger identity changed'
                point=project(identity,center(element),(xx,identity_y))
                rows.append((identity_name,point,center(element)[1]))
            for identity_name,point,world_y in rows:
                color=COLORS[identity_name]; marker(d,point,color,5)
                # Leaders end outside the fingertips. The labels use actual box centres.
                if side=='R':
                    label_xy=(xx+90,point[1]); end=(xx+335,point[1]); anchor='lm'
                else:
                    label_xy=(xx+1350,point[1]); end=(xx+1105,point[1]); anchor='rm'
                d.line((tuple(point),end),fill=color,width=3)
                box_text(d,label_xy,JAPANESE[identity_name],34,color,anchor)
            order=[n for n,p,y in sorted(rows,key=lambda r:-r[2])]
            order_text=' → '.join(SHORT[n] for n in order)
            caption=('不一致：' if entry['version']=='v04' else 'v05試案：')+'上から '+order_text
            text(d,(xx+720,yy+1180),caption,44,OLD if entry['version']=='v04' else ACCENT,True,'mm')
    d.rounded_rectangle((100,3000,3100,3168),radius=14,fill=PALE)
    text(d,(135,3015),'識別色は確認用・原本は無地。色は指の名前とUUIDで固定し、箱そのものの移動を示す。',40,INK,True)
    text(d,(135,3076),'4指は同寸法のため無地の輪郭は同じ。v05は名前の付け替えではなく実箱を移動。親指・掌・前腕は不変。',36,SECOND)
    footer(im,f'保存原本の実箱を描画。 v04 {before["sha256"][:16]}  /  v05 {after["sha256"][:16]} ／ 引出線は回転後の箱中心。')
    figures.append(save(im,f'{code}-hands-before-after.png'))

# Overview: existing saved pose, neutral uniform material and a common ground.
im=canvas(1600,'B-M2・B-F2｜採用前ラフ v05',
          'v04から腰を縦に薄くし、女性胸下の高さ・向きと、左右の実際の指順を修正した比較試案。')
d=ImageDraw.Draw(im)
for xx,code in [(100,'B-M2'),(1660,'B-F2')]:
    entry=models[(code,'v05')]
    text(d,(xx+720,296),code+'｜保存Tポーズ・斜め前45°',46,INK,True,'mm')
    view=composite(im,entry,'three_quarter',xx,330); d=ImageDraw.Draw(im)
    floor=project(view,[0,0,0],(xx,330))[1]
    p=entry['es']['pelvis']
    text(d,(xx+720,1380),f'全高 {num(entry["bounds"][1][1])} ／ 腰 {size_string(dims(p))}u',40,INK,True,'mm')
d.line((100,floor,3100,floor),fill='#a0b0bc',width=3); text(d,(105,floor+10),'Y=0',26,SECOND)
footer(im,'男女の提出 .bbmodel を同倍率・同じ床で描画。採用確定・リグ・アニメーション・MOD実装は対象外。')
figures.append(save(im,'v05-overview.png'))

clean={k:v for k,v in manifest.items() if k!='models'}
clean['models']=[{k:v for k,v in e.items() if k not in ('data','es')} for e in manifest['models']]
clean['figures']=figures
clean['annotation_policy']='Projected vertices/true centres/face normals from the identical saved source; fixed-name UUID-checked hand colours only in labelled supplementary views. No raster shape edits.'
(V05/'render-manifest.json').write_text(json.dumps(clean,ensure_ascii=False,indent=2)+'\n')
print('Composed seven v05 comparison figures:',OUT)
