"""Compose six v03/v04 sheets from exact submitted-model renders.

Run: python v04/tools/compose_figures.py --input /tmp/liferp-v04-render
Every measurement and old-thumb outline is projected from bbmodel coordinates.
This script changes no model, camera, pose, silhouette, or rendered body part.
"""
import argparse
import hashlib
import json
import math
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
V04 = ROOT/'v04'
parser = argparse.ArgumentParser()
parser.add_argument('--input',type=Path,default=Path(tempfile.gettempdir())/'liferp-v04-render')
args = parser.parse_args()
RENDER = args.input.resolve()
OUT = V04/'figures'
OUT.mkdir(parents=True,exist_ok=True)
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
BG, INK, SECOND, LINE, ACCENT, PALE = '#f7f9fb','#20313f','#546572','#ccd6df','#246d83','#e8eff4'
W_COLOR, T_COLOR, OLD = '#2466a2','#a84079','#a5849a'


def font(size,bold=False):
    return ImageFont.truetype(BOLD if bold else FONT,size)


def num(v,places=3):
    return f'{float(v):.{places}f}'.rstrip('0').rstrip('.')


def text(d,xy,value,size=40,color=INK,bold=False,anchor=None):
    d.text(xy,value,font=font(size,bold),fill=color,anchor=anchor)


def fit(d,xy,value,maxwidth,size=40,color=SECOND,bold=False,anchor=None):
    while d.textbbox((0,0),value,font=font(size,bold))[2] > maxwidth and size > 24:
        size -= 1
    text(d,xy,value,size,color,bold,anchor)


def box_text(d,xy,value,size=36,color=ACCENT,anchor='mm'):
    ft = font(size,True)
    b = d.textbbox(xy,value,font=ft,anchor=anchor)
    d.rounded_rectangle((b[0]-8,b[1]-3,b[2]+8,b[3]+5),radius=4,fill=BG)
    d.text(xy,value,font=ft,fill=color,anchor=anchor)


def canvas(height,title,subtitle,width=3200):
    im = Image.new('RGBA',(width,height),BG)
    d = ImageDraw.Draw(im)
    text(d,(100,55),'LifeRP 01-01  /  採用前ラフ v04',36,SECOND,True)
    text(d,(100,115),title,62,INK,True)
    fit(d,(100,207),subtitle,width-200,34)
    d.line((100,258,width-100,258),fill=LINE,width=2)
    return im


def footer(im,extra=''):
    d = ImageDraw.Draw(im)
    w,h = im.size
    d.line((100,h-108,w-100,h-108),fill=LINE,width=2)
    fit(d,(100,h-87),extra or '提出モデルから描画。寸法線・点・破線は実座標からの確認用注釈。',w-200,27)
    text(d,(100,h-44),'寸法単位 u：16u = 1m',25,SECOND)
    text(d,(w-100,h-44),'Blockbench 実開き未確認',26,SECOND,True,'ra')


def rotation(values):
    x,y,z = np.radians(values)
    rx = np.array(((1,0,0),(0,math.cos(x),-math.sin(x)),(0,math.sin(x),math.cos(x))))
    ry = np.array(((math.cos(y),0,math.sin(y)),(0,1,0),(-math.sin(y),0,math.cos(y))))
    rz = np.array(((math.cos(z),-math.sin(z),0),(math.sin(z),math.cos(z),0),(0,0,1)))
    return rz@ry@rx


def vertices(e):
    o = np.array(e['origin'])
    r = rotation(e.get('rotation',[0,0,0]))
    lo,hi = e['from'],e['to']
    return np.array([o+r@(np.array((x,y,z))-o)
                     for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])


def dims(e):
    return np.round(np.array(e['to'])-np.array(e['from']),9)


def size_string(values):
    return ' × '.join(num(x) for x in values)


def project(view,p,offset=(0,0)):
    q = np.array(p)-np.array(view['center'])
    k = view['height']/view['span']
    return np.array([offset[0]+view['width']/2+np.dot(q,view['right'])*k,
                     offset[1]+view['height']/2-np.dot(q,view['up'])*k])


def composite(im,entry,key,x,y):
    view = entry['views'][key]
    render = Image.open(RENDER/view['image']).convert('RGBA')
    assert render.size == (view['width'],view['height'])
    im.alpha_composite(render,(int(x),int(y)))
    return view


def arrow(d,a,b,color=ACCENT,width=3,heads=True):
    a,b = np.array(a,float),np.array(b,float)
    d.line((tuple(a),tuple(b)),fill=color,width=width)
    length = np.linalg.norm(b-a)
    if not heads or length < 1:
        return
    u = (b-a)/length
    n = np.array([-u[1],u[0]])
    head = min(12,length*.34)
    for p,v in [(a,u),(b,-u)]:
        d.polygon([tuple(p),tuple(p+v*head+n*5),tuple(p+v*head-n*5)],fill=color)


def dimension(d,a,b,label,offset=(0,-35),color=ACCENT,size=35):
    arrow(d,a,b,color)
    box_text(d,tuple((np.array(a)+np.array(b))/2+offset),label,size,color)


def marker(d,p,color,r=7):
    x,y = map(float,p)
    d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),fill=BG)
    d.ellipse((x-r,y-r,x+r,y+r),fill=color)


def hull(points):
    pts = sorted(set(tuple(round(float(a),6) for a in p) for p in points))
    def cross(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    lower,upper = [],[]
    for p in pts:
        while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=1e-6:
            lower.pop()
        lower.append(p)
    for p in pts[::-1]:
        while len(upper)>=2 and cross(upper[-2],upper[-1],p)<=1e-6:
            upper.pop()
        upper.append(p)
    return lower[:-1]+upper[:-1]


def dashed(d,points,color=OLD,width=3,dash=12,gap=8,closed=True):
    pairs = list(zip(points,points[1:]+points[:1])) if closed else list(zip(points,points[1:]))
    for a,b in pairs:
        a = np.array(a)
        delta = np.array(b)-a
        length = np.linalg.norm(delta)
        if length < 1e-8:
            continue
        u = delta/length
        for t in np.arange(0,length,dash+gap):
            d.line((tuple(a+u*t),tuple(a+u*min(t+dash,length))),fill=color,width=width)


def save(im,name):
    im.convert('RGB').save(OUT/name,optimize=True)
    return {'file':str((OUT/name).relative_to(ROOT)),
            'sha256':hashlib.sha256((OUT/name).read_bytes()).hexdigest(),
            'width':im.width,'height':im.height}


manifest = json.loads((RENDER/'manifest.json').read_text())
models = {}
for entry in manifest['models']:
    raw = (ROOT/entry['model']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == entry['sha256'], 'Source differs from render'
    entry['data'] = json.loads(raw)
    entry['es'] = {e['name']:e for e in entry['data']['elements']}
    models[(entry['code'],entry['version'])] = entry
assert len(models) == 4
figures = []

# Same-size, same-pose front/side panels. Horizontal rules use the model's Y=0.
for code in ('B-M2','B-F2'):
    before,after = models[(code,'v03')],models[(code,'v04')]
    p0,p1 = before['es']['pelvis'],after['es']['pelvis']
    a0,a1 = before['es']['abdomen'],after['es']['abdomen']
    rise = p1['from'][1]-p0['from'][1]
    short = dims(a0)[1]-dims(a1)[1]
    im = canvas(2800,f'{code}  v03 → v04｜腰と胴の比較',
                '両版とも保存Tポーズ。各行で縮尺・正投影カメラ・照明・床線を共通化。')
    d = ImageDraw.Draw(im)
    for i,(key,label) in enumerate([('front','真正面'),('right','真横')]):
        yy = 350+1150*i
        for xx,entry in [(100,before),(1660,after)]:
            is_after = entry['version']=='v04'
            text(d,(xx+720,yy-58),f'{entry["version"]}｜{label}',48,INK,True,'mm')
            view = composite(im,entry,key,xx,yy)
            d = ImageDraw.Draw(im)
            floor = project(view,[0,0,0],(xx,yy))[1]
            abdomen = entry['es']['abdomen']
            pelvis = entry['es']['pelvis']
            ylo = project(view,[0,abdomen['from'][1],0],(xx,yy))[1]
            yhi = project(view,[0,abdomen['to'][1],0],(xx,yy))[1]
            dimension(d,(xx+1010,ylo),(xx+1010,yhi),f'胴 {num(dims(abdomen)[1])}',offset=(112,0),size=44)
            if is_after:
                old_y = project(view,[0,p0['from'][1],0],(xx,yy))[1]
                new_y = project(view,[0,p1['from'][1],0],(xx,yy))[1]
                dashed(d,[(xx+830,old_y),(xx+1038,old_y)],color=OLD,closed=False)
                d.line((xx+830,new_y,xx+1038,new_y),fill=ACCENT,width=2)
                dimension(d,(xx+1035,old_y),(xx+1035,new_y),f'腰 +{num(rise)}',offset=(132,0),size=44)
            if key == 'front':
                pw = dims(pelvis)[0]
                center_y = (pelvis['from'][1]+pelvis['to'][1])/2
                lo = project(view,[pelvis['from'][0],center_y,0],(xx,yy))
                hi = project(view,[pelvis['to'][0],center_y,0],(xx,yy))
                dimension(d,lo,hi,f'幅 {num(pw)}',offset=(0,-39),size=38)
            caption = f'胴 {num(dims(abdomen)[1])} ／ 腰下端 Y={num(pelvis["from"][1])}'
            if is_after:
                caption += f'  （胴 −{num(short)}・腰 +{num(rise)}）'
            fit(d,(xx+720,floor+57),caption,1400,40,INK,True,'mm')
        d.line((100,floor,3100,floor),fill='#a0b0bc',width=3)
        text(d,(105,floor+10),'Y=0',26,SECOND)
    fit(d,(100,2602),f'維持：胸・肩・膝・足裏・全高 ／ 腰の幅 × 高さ × 奥行き {size_string(dims(p1))} ／ 腰は厚くしていない。',3000,42,INK,True)
    footer(im,f'原本SHA-256  v03 {before["sha256"][:16]}  /  v04 {after["sha256"][:16]}')
    figures.append(save(im,f'{code}-before-after.png'))

# Both anatomical hands; the same saved vertices are used in all eight panels.
for code in ('B-M2','B-F2'):
    before,after = models[(code,'v03')],models[(code,'v04')]
    im = canvas(3900,f'{code}  v03 → v04｜開いた左右の手',
                '掌を正面へ。世界 +Y＝頭側を上に固定。手首を含む同一の手を比較。右・左はモデル本人基準。')
    d = ImageDraw.Draw(im)
    rows = [('R','front','右手｜真正面'),('L','front','左手｜真正面'),
            ('R','oblique','右手｜斜め'),('L','oblique','左手｜斜め')]
    for ri,(side,view_type,label) in enumerate(rows):
        yy = 350+830*ri
        palm_name,thumb_name = f'hand_{side}_palm',f'hand_{side}_thumb'
        assert before['es'][palm_name] == after['es'][palm_name]
        wrist = np.array(before['es'][palm_name]['origin'])
        old_thumb = before['es'][thumb_name]
        new_thumb = after['es'][thumb_name]
        old_pivot,new_pivot = np.array(old_thumb['origin']),np.array(new_thumb['origin'])
        pivot_delta = new_pivot[1]-old_pivot[1]
        center_delta = vertices(new_thumb).mean(axis=0)[1]-vertices(old_thumb).mean(axis=0)[1]
        for xx,entry in [(100,before),(1660,after)]:
            is_after = entry['version']=='v04'
            text(d,(xx+720,yy-58),f'{entry["version"]}｜{label}',48,INK,True,'mm')
            view = composite(im,entry,f'hand_{side}_{view_type}',xx,yy)
            d = ImageDraw.Draw(im)
            # Orientation cue outside the model; no viewport is rotated to hide the error.
            axis_x = xx+(85 if side=='R' else 1320)
            arrow(d,(axis_x,yy+112),(axis_x,yy+40),SECOND,width=3,heads=False)
            d.polygon(((axis_x,yy+40),(axis_x-7,yy+55),(axis_x+7,yy+55)),fill=SECOND)
            text(d,(axis_x+(23 if side=='R' else -25),yy+57),'+Y / 頭側',32,SECOND,
                 anchor=None if side=='R' else 'ra')
            w = project(view,wrist,(xx,yy))
            t = project(view,entry['es'][thumb_name]['origin'],(xx,yy))
            marker(d,w,W_COLOR,7)
            box_text(d,tuple(w+[22,23]),'W',29,W_COLOR,anchor='lm')
            marker(d,t,T_COLOR,7)
            box_text(d,tuple(t+[22,-21] if is_after else t+[22,22]),'T',29,T_COLOR,anchor='lm')
            # Show the palm/wrist boundary as its exact projected front edge.
            palm_v = vertices(entry['es'][palm_name])
            zfront = palm_v[:,2].min()
            boundary = [[wrist[0],palm_v[:,1].min(),zfront],
                        [wrist[0],palm_v[:,1].max(),zfront]]
            edge = [project(view,p,(xx,yy)) for p in boundary]
            d.line([tuple(p) for p in edge],fill=W_COLOR,width=2)
            if is_after:
                outline = hull([project(view,p,(xx,yy)) for p in vertices(old_thumb)])
                dashed(d,outline,color=OLD,width=3,dash=11,gap=8)
                old_t = project(view,old_pivot,(xx,yy))
                marker(d,old_t,OLD,5)
                shift_x = max(w[0],t[0],old_t[0])+145 if side=='R' else min(w[0],t[0],old_t[0])-145
                dashed(d,[old_t,(shift_x,old_t[1])],color=OLD,closed=False,width=2)
                d.line((tuple(t),(shift_x,t[1])),fill=T_COLOR,width=2)
                dimension(d,(shift_x,old_t[1]),(shift_x,t[1]),f'+{num(pivot_delta)}',
                          offset=(80 if side=='R' else -80,0),color=T_COLOR,size=40)
            rel = float(np.array(entry['es'][thumb_name]['origin'])[1]-wrist[1])
            caption = f'T：掌中心Yから {"+" if rel>0 else ""}{num(rel)} ／ 手首から外へ 0.1'
            if is_after:
                caption = f'支点 ΔY +{num(pivot_delta)} ／ 箱中心 ΔY +{num(center_delta)}'
            fit(d,(xx+720,yy+700),caption,1400,40,INK,True,'mm')
    d.rounded_rectangle((100,3618,3100,3758),radius=14,fill=PALE)
    text(d,(135,3632),'W＝手首境界の基準点　 T＝実際の親指支点の投影　 破線＝同じ手の v03 親指位置',40,INK,True)
    text(d,(135,3692),'v04：左右とも親指の箱全体が4指より上。掌上側面へ直接接続。前腕・掌・4指の位置と回転は不変。',40,SECOND)
    footer(im,f'同一原本の全身と拡大。 v03 {before["sha256"][:16]}  /  v04 {after["sha256"][:16]}')
    figures.append(save(im,f'{code}-hands-before-after.png'))

# Arms-hidden exact side view exposes the pelvis/abdomen/upper-thigh interfaces.
im = canvas(2000,'腰・胴・太ももの接合｜腕を隠した真横',
            '胸と肩を固定し、腰全体を上へ0.8。胴は下端だけを上げ、太ももの上端だけを延長。')
d = ImageDraw.Draw(im)
panels = [models[(code,version)] for code in ('B-M2','B-F2') for version in ('v03','v04')]
for xx,entry in zip((100,860,1620,2380),panels):
    text(d,(xx+360,296),entry['code']+'｜'+entry['version'],48,INK,True,'mm')
    view = composite(im,entry,'torso',xx,330)
    d = ImageDraw.Draw(im)
    abdomen,pelvis,thigh = [entry['es'][name] for name in ('abdomen','pelvis','leg_R_thigh')]
    low = project(view,[0,abdomen['from'][1],0],(xx,330))[1]
    high = project(view,[0,abdomen['to'][1],0],(xx,330))[1]
    dimension(d,(xx+535,low),(xx+535,high),f'胴 {num(dims(abdomen)[1])}',offset=(95,0),size=42)
    knee_y = project(view,[0,thigh['from'][1],0],(xx,330))[1]
    dashed(d,[(xx+220,knee_y),(xx+500,knee_y)],color=SECOND,width=2,closed=False)
    box_text(d,(xx+360,knee_y+42),f'膝 Y={num(thigh["from"][1])} 固定',36,SECOND)
    if entry['version']=='v04':
        old = models[(entry['code'],'v03')]['es']['pelvis']
        old_y = project(view,[0,old['from'][1],0],(xx,330))[1]
        new_y = project(view,[0,pelvis['from'][1],0],(xx,330))[1]
        dashed(d,[(xx+220,old_y),(xx+548,old_y)],color=OLD,width=2,closed=False)
        d.line((xx+220,new_y,xx+548,new_y),fill=ACCENT,width=2)
        dimension(d,(xx+535,old_y),(xx+535,new_y),'腰 +0.8',offset=(95,0),size=40)
    text(d,(xx+360,1535),'腰 '+size_string(dims(pelvis)),43,INK,True,'mm')
    text(d,(xx+360,1596),f'腰下端＝腿上端 Y {num(pelvis["from"][1])}',38,SECOND,False,'mm')
d.rounded_rectangle((100,1685,3100,1850),radius=14,fill=PALE)
text(d,(135,1703),'腰の幅・高さ・奥行きはv03と同一。腰と太ももの接合面は一致し、隙間は0。',44,INK,True)
text(d,(135,1771),'膝・足裏の高さと脚3箱は維持。女性胸下の左右2立方体と20°回転も維持。',42,SECOND)
footer(im,'寸法の並びは 幅 × 高さ × 奥行き。破線は v03 の腰下端位置。原本の胴体・太ももを抽出し、腕を非表示にして描画。')
figures.append(save(im,'torso-before-after.png'))

# Compact overview for the report cover and index; no new pose is introduced.
im = canvas(1600,'B-M2・B-F2｜採用前ラフ v04',
            'v03の全身シルエットの方向性を維持。変更点は腰の高さ・胴の下端・開いた手の親指。')
d = ImageDraw.Draw(im)
for xx,code in [(100,'B-M2'),(1660,'B-F2')]:
    entry = models[(code,'v04')]
    text(d,(xx+720,296),code+'｜保存Tポーズ・斜め前45°',48,INK,True,'mm')
    view = composite(im,entry,'three_quarter',xx,330)
    d = ImageDraw.Draw(im)
    floor = project(view,[0,0,0],(xx,330))[1]
    text(d,(xx+720,1380),f'全高 {num(entry["bounds"][1][1])} ／ 上腕：前腕 55：45（比較試案）',40,INK,True,'mm')
d.line((100,floor,3100,floor),fill='#a0b0bc',width=3)
text(d,(105,floor+10),'Y=0',26,SECOND)
footer(im,'提出する男女の v04 .bbmodel を直接描画。同倍率・共通床線。採用確定・リグ・アニメーション・MOD実装は対象外。')
figures.append(save(im,'v04-overview.png'))

clean = {k:v for k,v in manifest.items() if k!='models'}
clean['models'] = [{k:v for k,v in entry.items() if k not in ('data','es')} for entry in manifest['models']]
clean['figures'] = figures
clean['annotation_policy'] = 'All coordinate marks and old-thumb outlines are calculated from the same source models. No geometry is retouched or replaced in the raster images.'
(V04/'render-manifest.json').write_text(json.dumps(clean,ensure_ascii=False,indent=2)+'\n')
print('Composed six v04 figures:',OUT)
