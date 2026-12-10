"""Compose seven v05/v06 comparison sheets from exact submitted-model renders.

  python v06/tools/compose_figures.py --input /tmp/liferp-v06-render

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
V06=ROOT/'v06'
parser=argparse.ArgumentParser()
parser.add_argument('--input',type=Path,default=Path(tempfile.gettempdir())/'liferp-v06-render')
args=parser.parse_args()
RENDER=args.input.resolve(); OUT=V06/'figures'; OUT.mkdir(parents=True,exist_ok=True)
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
    text(d,(100,55),'LifeRP 01-01  /  採用前ラフ v06',36,SECOND,True)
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

# Whole-body comparisons use the saved pose and common scale/floor.
for code in ('B-M2','B-F2'):
    before,after=models[(code,'v05')],models[(code,'v06')]
    im=canvas(2800,f'{code}  v05 → v06｜腰の高さと脚の伸び',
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
            if entry['version']=='v06':
                old=before['es']['pelvis']
                for value in (old['from'][1],old['to'][1]):
                    old_y=project(view,[0,value,0],(xx,yy))[1]
                    dashed(d,[(xx+820,old_y),(xx+1030,old_y)],color=OLD,width=2)
                text(d,(xx+1070,hi-68),'上端 +0.4u',34,ACCENT,True)
                text(d,(xx+1070,lo+48),'下端 +'+num(pelvis['from'][1]-old['from'][1])+'u',34,ACCENT,True)
            floor=project(view,[0,0,0],(xx,yy))[1]
            fit(d,(xx+720,floor+53),f'腰 {size_string(dims(pelvis))} ／ 太もも高 {num(dims(thigh)[1])}',1400,37,INK,True,'mm')
        d.line((100,floor,3100,floor),fill='#a0b0bc',width=3); text(d,(105,floor+10),'Y=0',26,SECOND)
    fit(d,(100,2608),'胸郭・膝・足裏・全高は固定。胴を下から0.4u短縮。太ももの奥行きは腰へ合わせる。',3000,40,INK,True)
    footer(im,f'原本SHA-256  v05 {before["sha256"][:16]}  /  v06 {after["sha256"][:16]}')
    figures.append(save(im,f'{code}-before-after.png'))

# Full pelvis-to-foot view: vertical extent and unchanged knees and soles.
im=canvas(3100,'腰と脚｜腰高1.5u・上端を0.4u上へ',
          '腰・胴・脚のみ選択表示。腰下端と腿上端をそろえる。頭・腕・胸は非表示、保存形状の変形なし。')
d=ImageDraw.Draw(im)
panels=[models[(code,version)] for code in ('B-M2','B-F2') for version in ('v05','v06')]
for ri,(key,label) in enumerate([('pelvis_front','真正面'),('pelvis_side','真横')]):
    yy=350+1330*ri
    for xx,entry in zip((100,860,1620,2380),panels):
        text(d,(xx+360,yy-55),entry['code']+'｜'+entry['version']+' '+label,36,INK,True,'mm')
        view=composite(im,entry,key,xx,yy); d=ImageDraw.Draw(im)
        p=entry['es']['pelvis']; t=entry['es']['leg_R_thigh']
        hi=project(view,[0,p['to'][1],0],(xx,yy))[1]
        lo=project(view,[0,p['from'][1],0],(xx,yy))[1]
        knee=project(view,[0,t['from'][1],0],(xx,yy))[1]
        floor=project(view,[0,0,0],(xx,yy))[1]
        d.line((xx+170,lo,xx+548,lo),fill=ACCENT,width=3)
        d.line((xx+170,hi,xx+548,hi),fill=ACCENT,width=2)
        dimension(d,(xx+552,lo),(xx+552,hi),num(dims(p)[1])+'u',offset=(70,0),size=34)
        dashed(d,[(xx+170,knee),(xx+548,knee)],color=SECOND,width=2)
        box_text(d,(xx+360,knee+28),'膝 Y='+num(t['from'][1]),30,SECOND)
        if entry['version']=='v06':
            old=models[(entry['code'],'v05')]['es']['pelvis']
            for value in (old['from'][1],old['to'][1]):
                y=project(view,[0,value,0],(xx,yy))[1]
                dashed(d,[(xx+170,y),(xx+548,y)],color=OLD,width=2)
        text(d,(xx+360,floor+49),f'腰上端 {num(p["to"][1])} ／ 下端 {num(p["from"][1])}',32,INK,True,'mm')
        text(d,(xx+360,floor+95),f'腰高 {num(dims(p)[1])} ／ 腿高 {num(dims(t)[1])}',34,SECOND,False,'mm')
    d.line((100,floor,3100,floor),fill='#a0b0bc',width=3); text(d,(105,floor+8),'Y=0',25,SECOND)
fit(d,(100,2915),'青線＝腰の上下端。下端は腿上端と一致（隙間0）。破線＝v05の腰。膝と足裏は同じ高さ。',3000,38,INK,True)
footer(im,'胴下端は男女とも +0.4u。腿上端は男性 +1.1u・女性 +0.9u。太ももの幅は固定。')
figures.append(save(im,'pelvis-legs-before-after.png'))

# True side view isolates actual pelvis and thigh front/back planes.
im=canvas(1900,'腰と太もも｜前面・背面の段差をそろえる',
          '男女それぞれを真横 +X から比較。腰・左右太ももだけを選択表示し、同じ倍率を使用。')
d=ImageDraw.Draw(im)
for xx,entry in zip((100,860,1620,2380),panels):
    yy=350
    text(d,(xx+360,yy-55),entry['code']+'｜'+entry['version']+' 真横',38,INK,True,'mm')
    view=composite(im,entry,'pelvis_thigh_depth',xx,yy);d=ImageDraw.Draw(im)
    p=entry['es']['pelvis'];t=entry['es']['leg_R_thigh']
    assert t['from'][1] < t['to'][1]
    for z in (p['from'][2],p['to'][2]):
        top=project(view,[0,p['to'][1]+.25,z],(xx,yy))
        bottom=project(view,[0,t['from'][1]-.25,z],(xx,yy))
        dashed(d,[top,bottom],color=ACCENT,width=3,dash=13,gap=10)
    # Dimensions lie above/below the saved silhouette, not across its faces.
    pa=project(view,[0,p['to'][1]+.65,p['from'][2]],(xx,yy))
    pb=project(view,[0,p['to'][1]+.65,p['to'][2]],(xx,yy))
    dimension(d,pa,pb,'腰 '+num(dims(p)[2])+'u',offset=(0,-42),size=35)
    ta=project(view,[0,t['from'][1]-.65,t['from'][2]],(xx,yy))
    tb=project(view,[0,t['from'][1]-.65,t['to'][2]],(xx,yy))
    dimension(d,ta,tb,'腿 '+num(dims(t)[2])+'u',offset=(0,42),size=35)
    # Short dashed segment marks the actual joining plane.
    ca=project(view,[0,p['from'][1],min(t['from'][2],p['from'][2])-.1],(xx,yy))
    cb=project(view,[0,p['from'][1],max(t['to'][2],p['to'][2])+.1],(xx,yy))
    d.line((tuple(ca),tuple(cb)),fill=SECOND,width=2)
    step=max(abs(t['from'][2]-p['from'][2]),abs(t['to'][2]-p['to'][2]))
    text(d,(xx+360,1515),'前面Z '+num(p['from'][2])+' ／ 腿 '+num(t['from'][2]),32,SECOND,False,'mm')
    text(d,(xx+360,1565),'背面Z '+num(p['to'][2])+' ／ 腿 '+num(t['to'][2]),32,SECOND,False,'mm')
    caption='前後面の段差 0u' if step<1e-8 else '腿の張り出し 前後各 '+num(step)+'u'
    text(d,(xx+360,1630),caption,38,ACCENT if step<1e-8 else OLD,True,'mm')
text(d,(100,1725),'青い破線＝腰の前後面。v06は腿も同じ面に一致し、付け根の隙間・段差は0u。',40,INK,True)
footer(im,'画面右が前（-Z）、左が後ろ（+Z）。前後の形状は実頂点から描画し、モデルの輪郭を画像上で加工していない。')
figures.append(save(im,'pelvis-thigh-depth-before-after.png'))

# Chest: same attachment/pivot, lower front face, true face normals.
before,after=models[('B-F2','v05')],models[('B-F2','v06')]
im=canvas(2800,'B-F2｜付け根を固定して前側を下へ',
          '同じ正投影・倍率。胸郭・首・胴と胸2箱だけを選択表示。頭・腕・腰・脚は非表示。')
d=ImageDraw.Draw(im)
for ri,(key,label) in enumerate([('chest_side','真横'),('chest_oblique','斜め前（正投影）')]):
    yy=350+1090*ri
    for xx,entry in [(100,before),(1660,after)]:
        text(d,(xx+720,yy-58),entry['version']+'｜'+label,48,INK,True,'mm')
        view=composite(im,entry,key,xx,yy); d=ImageDraw.Draw(im)
        e=entry['es']['breast_R'];cen=center(e);normal=rotation(e['rotation'])@np.array((0,0,-1))
        front=cen+normal*dims(e)[2]/2; rear=cen-normal*dims(e)[2]/2
        attach=project(view,rear,(xx,yy));cp=project(view,front,(xx,yy))
        tip=project(view,front+normal*1.25,(xx,yy));elevation=math.degrees(math.asin(normal[1]))
        assert np.allclose(rear,e['origin'],atol=1e-8)
        assert np.allclose(e['origin'],before['es']['breast_R']['origin'],atol=1e-8)
        if key=='chest_side':
            dashed(d,[(xx+90,attach[1]),(attach[0],attach[1])],color=ACCENT,width=2)
            marker(d,attach,ACCENT,9)
            box_text(d,(xx+175,attach[1]-42),'付け根 Y '+num(rear[1],3)+' 固定',33,ACCENT,anchor='lm')
            arrow(d,cp,tip,NORMAL,width=5,both=False)
            horiz=project(view,front+np.array((0,0,-1.25)),(xx,yy))
            dashed(d,[cp,horiz],color=SECOND,width=2);marker(d,cp,NORMAL,7)
            fit(d,(xx+1040,yy+160),'前面の法線',340,37,NORMAL,True)
            fit(d,(xx+1040,yy+212),f'下向き {abs(elevation):.0f}°',340,43,NORMAL,True)
            arrow(d,(xx+1070,yy+285),tip,NORMAL,width=2,heads=False)
            box_text(d,(xx+1090,cp[1]+95),'前面中心 Y '+num(front[1],3),34,NORMAL)
            arrow(d,cp,(xx+1040,cp[1]+68),NORMAL,width=2,heads=False)
        else:
            for side in ('R','L'):
                se=entry['es']['breast_'+side];sc=center(se)
                sn=rotation(se['rotation'])@np.array((0,0,-1));sf=sc+sn*dims(se)[2]/2
                point=project(view,sf,(xx,yy));marker(d,point,NORMAL,8)
                box_text(d,tuple(point+np.array((0,-35))),side,31,NORMAL)
            box_text(d,(xx+720,yy+842),'左右の付け根を固定・同じ角度で下向き',35,ACCENT)
        text(d,(xx+720,yy+955),f'前面中心 Y {num(front[1],3)} ／ 下向き {abs(elevation):.0f}° ／ 立方体 2.4u',42,INK,True,'mm')
d.rounded_rectangle((100,2525,3100,2675),radius=14,fill=PALE)
text(d,(135,2541),'v06：付け根は動かさず、v05より10°下へ回す試案。前面中心は約0.404u下降。',42,INK,True)
text(d,(135,2602),'胸郭・立方体の寸法・支点座標・左右対称を維持。接合を浮かせず、追加の上下移動はしない。',37,SECOND)
footer(im,'青丸＝背面中心の付け根（回転支点）。紫丸＝前面の中心。紫矢印＝実際の前面法線。すべて実頂点・回転から算出。')
figures.append(save(im,'B-F2-chest-before-after.png'))

# Four hands are unchanged; show all saved v06 hands and their actual identities.
im=canvas(3100,'左右の指順｜v05の修正を4手とも維持',
          'v06の男女・左右を真正面から表示。上段は無地、下段は名前・UUIDに固定した確認用の識別色。')
d=ImageDraw.Draw(im)
for ri,code in enumerate(('B-M2','B-F2')):
    before,entry=models[(code,'v05')],models[(code,'v06')]
    yy=350+1260*ri
    for xx,side,label in [(100,'R','右手'),(1660,'L','左手')]:
        text(d,(xx+720,yy-58),code+' v06｜'+label+'（本人基準）',43,INK,True,'mm')
        view=composite(im,entry,f'hand_{side}_front',xx,yy);d=ImageDraw.Draw(im)
        text(d,(xx+45,yy+25),'無地原本',33,SECOND,True)
        arrow(d,(xx+1350,yy+120),(xx+1350,yy+50),SECOND,width=3,both=False)
        text(d,(xx+1305,yy+135),'+Y',30,SECOND,True)
        iy=yy+490
        identity=composite(im,entry,f'hand_{side}_identity',xx,iy);d=ImageDraw.Draw(im)
        text(d,(xx+720,iy-22),'識別色は確認用・原本は無地',34,SECOND,True,'mm')
        rows=[]
        for name in ('thumb','index','middle','ring','little'):
            e=entry['es'][f'hand_{side}_{name}'];old=before['es'][f'hand_{side}_{name}']
            assert e==old, f'{code} {side} {name}: changed hand element'
            point=project(identity,center(e),(xx,iy));rows.append((name,point,center(e)[1]))
            colour=COLORS[name];marker(d,point,colour,5)
            if side=='R':
                label_xy=(xx+90,point[1]);end=(xx+335,point[1]);anchor='lm'
            else:
                label_xy=(xx+1350,point[1]);end=(xx+1105,point[1]);anchor='rm'
            d.line((tuple(point),end),fill=colour,width=3);box_text(d,label_xy,JAPANESE[name],34,colour,anchor)
        order=[n for n,p,y in sorted(rows,key=lambda r:-r[2])]
        assert order==['thumb','index','middle','ring','little']
        text(d,(xx+720,yy+1040),'上から 親 → 人 → 中 → 薬 → 小',43,ACCENT,True,'mm')
    text(d,(1600,yy+1110),code+'：全指・掌・前腕の要素はv05と完全一致。回転や並べ替えなし。',36,SECOND,False,'mm')
d.rounded_rectangle((100,2865,3100,2968),radius=14,fill=PALE)
fit(d,(135,2884),'親指の根元と支点、指の等長・平行、左右鏡像を維持。確認色を除き原本と同じ箱。',2920,38,INK,True)
footer(im,'各ラベルの引出線は実際の箱中心。色・名前・UUID・座標はv05/v06で一致することを確認。')
figures.append(save(im,'hands-preserved.png'))

# Overview of submitted v06 models at shared scale and floor.
im=canvas(1600,'B-M2・B-F2｜採用前ラフ v06',
          '腰高1.5u、腰と太ももの前後面を統一。女性の胸は付け根を固定して下向きへ。指順はv05を維持。')
d=ImageDraw.Draw(im)
for xx,code in [(100,'B-M2'),(1660,'B-F2')]:
    entry=models[(code,'v06')]
    text(d,(xx+720,296),code+'｜保存Tポーズ・斜め前45°',46,INK,True,'mm')
    view=composite(im,entry,'three_quarter',xx,330);d=ImageDraw.Draw(im)
    floor=project(view,[0,0,0],(xx,330))[1];p=entry['es']['pelvis']
    text(d,(xx+720,1380),f'全高 {num(entry["bounds"][1][1])} ／ 腰 {size_string(dims(p))}u',40,INK,True,'mm')
d.line((100,floor,3100,floor),fill='#a0b0bc',width=3);text(d,(105,floor+10),'Y=0',26,SECOND)
footer(im,'男女の提出 .bbmodel を同倍率・同じ床で描画。採用確定・リグ・アニメーション・MOD実装は対象外。')
figures.append(save(im,'v06-overview.png'))

clean={k:v for k,v in manifest.items() if k!='models'}
clean['models']=[{k:v for k,v in e.items() if k not in ('data','es')} for e in manifest['models']]
clean['figures']=figures
clean['annotation_policy']='Projected vertices, actual front/rear face centres and face normals from saved sources. Hand colours are fixed-name/UUID display-only identity colours. No raster shape edits.'
(V06/'render-manifest.json').write_text(json.dumps(clean,ensure_ascii=False,indent=2)+'\n')
print('Composed seven v06 comparison figures:',OUT)

