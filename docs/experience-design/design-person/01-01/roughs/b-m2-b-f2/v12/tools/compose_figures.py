#!/usr/bin/env python3
"""Compose v12 review plates from the submitted cuboid renders.

The original render pixels are never retouched. Black silhouettes use the same
render alpha, with RGB replaced by pure black. Every panel records its source,
display scale and projected floor reference for independent reproduction.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
V12 = ROOT / 'v12'
FONT = os.environ.get('LIFERP_FONT_REGULAR', '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BOLD = os.environ.get('LIFERP_FONT_BOLD', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
BG, INK, SECOND, LINE, ACCENT, PALE = '#f7f9fb', '#20313f', '#546572', '#ccd6df', '#246d83', '#e8eff4'
CANDIDATES = ('v11', 'v12')
LABELS = {'v11': 'v11｜修正元', 'v12': 'v12｜採用前の次版'}
FULL_VIEWS = ('full_front', 'full_side', 'full_oblique')
VIEW_LABELS = {'torso_front': '正面', 'torso_side': '真横', 'torso_oblique': '斜め前',
               'arms_front': '正面', 'arms_side': '真横', 'arms_oblique': '斜め前',
               'pelvis_front': '正面', 'pelvis_side': '真横', 'pelvis_oblique': '斜め前', 'full_front': '正面', 'full_side': '真横', 'full_oblique': '斜め前',
               'shoulder_front': '正面', 'shoulder_oblique': '斜め前',
               'legs_front': '正面', 'legs_side': '真横',
               'chest_front': '正面', 'chest_side': '真横', 'chest_oblique': '斜め前'}
FIGURE_NAMES = ('v12-overview.png', 'B-M2-full-body-comparison.png', 'B-F2-full-body-comparison.png',
                'B-M2-silhouette-comparison.png', 'B-F2-silhouette-comparison.png',
                'B-M2-open-hands-comparison.png', 'B-F2-open-hands-comparison.png',
                'B-F2-torso-comparison.png', 'B-M2-arms-comparison.png', 'B-F2-arms-comparison.png', 'B-M2-pelvis-comparison.png', 'B-F2-pelvis-comparison.png')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, round(size))


def text(draw, xy, value, size=35, color=INK, bold=False, anchor=None):
    draw.text(xy, str(value), font=font(size, bold), fill=color, anchor=anchor)


def fit(draw, xy, value, width, size=35, color=SECOND, bold=False, anchor=None):
    while draw.textlength(str(value), font=font(size, bold)) > width and size > 20:
        size -= 1
    assert draw.textlength(str(value), font=font(size, bold)) <= width, value
    text(draw, xy, value, size, color, bold, anchor)


def canvas(width, height, title, subtitle):
    im = Image.new('RGBA', (round(width), round(height)), BG)
    d = ImageDraw.Draw(im)
    text(d, (80, 38), 'LifeRP 01-01 / v11 → v12 / 採用前の次版', 30, SECOND, True)
    fit(d, (80, 90), title, width - 160, 55, INK, True)
    fit(d, (80, 174), subtitle, width - 160, 29)
    d.line((80, 228, width - 80, 228), fill=LINE, width=2)
    return im


def footer(im, detail):
    d = ImageDraw.Draw(im); w, h = im.size
    d.line((80, h - 115, w - 80, h - 115), fill=LINE, width=2)
    fit(d, (80, h - 97), detail, w - 160, 27)
    text(d, (80, h - 47), '保存原本の実箱から描画 / 16u = 1m', 25, SECOND)
    text(d, (w - 80, h - 47), '静止比較・採用未確定', 25, SECOND, True, 'ra')


def row_key(row):
    return row['code'], row['candidate'], row['pose']


def load_sources(render):
    manifest = json.loads((render / 'manifest.json').read_text())
    rows = {}
    for row in manifest['models']:
        key = row_key(row)
        assert key not in rows
        path = ROOT / row['model']
        assert sha256(path) == row['sha256'], f'Model changed after rendering: {path}'
        row['elements'] = {e['name']: e for e in json.loads(path.read_bytes())['elements']}
        rows[key] = row
    for code in ('B-M2', 'B-F2'):
        for candidate in CANDIDATES:
            assert (code, candidate, 'relaxed_down') in rows
    return manifest, rows


def getrow(rows, code, candidate, pose='relaxed_down'):
    return rows[(code, candidate, pose)]


def view_for(row, key):
    view = row['views'][key]
    assert view['source_sha256'] == row['sha256']
    return view


def camera_match(a, b, key):
    va, vb = view_for(a, key), view_for(b, key)
    for k in ('width', 'height', 'span', 'center', 'right', 'up'):
        assert np.allclose(va[k], vb[k], atol=1e-8), (key, k)


def read_view(render, row, key):
    v = view_for(row, key); path = render / v['image']
    assert sha256(path) == v['image_sha256'], path
    im = Image.open(path).convert('RGBA')
    assert im.size == (v['width'], v['height'])
    return im, v


def paste(im, render, row, key, x, y, scale=1, silhouette=False, floor=False):
    src, view = read_view(render, row, key)
    if silhouette:
        alpha = src.getchannel('A')
        src = Image.new('RGBA', src.size, (0, 0, 0, 0)); src.putalpha(alpha)
    if scale != 1:
        src = src.resize((round(src.width * scale), round(src.height * scale)), Image.Resampling.LANCZOS)
    x, y = round(x), round(y)
    assert x >= 0 and y >= 0 and x + src.width <= im.width and y + src.height <= im.height
    if floor:
        fy = y + view['floor_line_y_px'] * scale
        d = ImageDraw.Draw(im)
        d.line((x + 12, fy, x + src.width - 12, fy), fill=LINE, width=2)
    im.alpha_composite(src, (x, y))
    return {'code': row['code'], 'candidate': row_key(row)[1], 'pose': row_key(row)[2],
            'view': key, 'image': view['image'], 'source_sha256': row['sha256'],
            'image_sha256': view['image_sha256'], 'scale': scale, 'x': x, 'y': y,
            'silhouette': silhouette, 'floor_reference': floor,
            'display_floor_y_px': y + view['floor_line_y_px'] * scale if floor else None}


def save(im, name, records, panels):
    path = V12 / 'figures' / name
    im.convert('RGB').save(path, optimize=True)
    records.append({'file': str(path.relative_to(ROOT)), 'sha256': sha256(path),
                    'width': im.width, 'height': im.height, 'panels': panels})


def full_plate(render, rows, code, records, black=False):
    old,new=(getrow(rows,code,c) for c in CANDIDATES)
    for key in FULL_VIEWS:camera_match(old,new,key)
    w,h=800,1100;gap,ytop=70,364
    width,height=2680,2980
    suffix='黒一色の輪郭' if black else '腕を下ろした3方向'
    im=canvas(width,height,f'{code}｜{suffix}で比べる',
              '列は正面・真横・斜め前。上段はv11、下段はv12。同じ縮尺・姿勢・床線・照明。')
    d=ImageDraw.Draw(im);panels=[]
    for i,key in enumerate(FULL_VIEWS):text(d,(gap+i*(w+gap)+w/2,263),VIEW_LABELS[key],37,SECOND,True,'ma')
    for r,candidate in enumerate(CANDIDATES):
        y=ytop+r*(h+210)
        d.rounded_rectangle((70,y-53,width-70,y-3),radius=8,fill=PALE)
        text(d,(90,y-48),LABELS[candidate],30,ACCENT,True)
        for i,key in enumerate(FULL_VIEWS):
            panels.append(paste(im,render,getrow(rows,code,candidate),key,gap+i*(w+gap),y,silhouette=black,floor=True))
    detail=('同じ投影のalphaを黒に置換。首・胴腕間・腰と太ももの外形を確認。輪郭の補正なし。' if black else
            ('胴−1.0u／太もも＋1.0u。胴と腰に幅・奥行きの段差。肩・手首・膝・全高は固定。' if code=='B-M2' else
             '胸郭6.4uに対し、胸は左右3.2u立方体。胴を短く広げ、腰との境目を出す。'))
    footer(im,detail)
    save(im,f'{code}-'+('silhouette' if black else 'full-body')+'-comparison.png',records,panels)


def paired_wide_plate(render,rows,code,records):
    width,height=2900,1900;gap=60;w,h=650,520;ytop=414
    im=canvas(width,height,f'{code}｜太くした指と開き手を維持',
              '上段は右手、下段は左手。正面と斜め前のそれぞれで、左がv11・右がv12。')
    d=ImageDraw.Draw(im);panels=[]
    for i,(view,candidate) in enumerate((v,c) for v in ('front','oblique') for c in CANDIDATES):
        fit(d,(gap+i*(w+gap)+w/2,265),('正面' if view=='front' else '斜め前')+'｜'+('v11 修正前' if candidate=='v11' else 'v12 修正後'),w-12,37,ACCENT,True,'ma')
    for r,side in enumerate(('R','L')):
        y=ytop+r*(h+220)
        text(d,(gap,y-76),('右手 R' if side=='R' else '左手 L')+'｜親指＋4指',42,INK,True)
        for i,(view,candidate) in enumerate((v,c) for v in ('front','oblique') for c in CANDIDATES):
            key=f'hand_{side}_{view}'
            old,new=(getrow(rows,code,c,'open') for c in CANDIDATES);camera_match(old,new,key)
            panels.append(paste(im,render,getrow(rows,code,candidate,'open'),key,gap+i*(w+gap),y,scale=.65))
    footer(im,'指太化はv10で反映済み。長さ・向き・断面・付け根をすべて維持。左右の5指と親指の接合を確認。')
    save(im,f'{code}-open-hands-comparison.png',records,panels)


def detail_plate(render,rows,code,prefix,name,title,subtitle,detail,records):
    keys=tuple(f'{prefix}_{v}' for v in ('front','side','oblique'))
    old,new=(getrow(rows,code,c) for c in CANDIDATES)
    for key in keys:camera_match(old,new,key)
    sample=view_for(old,keys[0]);scale=.9 if prefix=='torso' else .8
    w,h=round(sample['width']*scale),round(sample['height']*scale)
    gap,ytop=60,356;width,height=3*w+4*gap,2*h+740
    im=canvas(width,height,title,subtitle);d=ImageDraw.Draw(im);panels=[]
    for i,key in enumerate(keys):text(d,(gap+i*(w+gap)+w/2,263),VIEW_LABELS[key],37,SECOND,True,'ma')
    for r,candidate in enumerate(CANDIDATES):
        y=ytop+r*(h+190)
        text(d,(gap,y-62),LABELS[candidate],35,ACCENT,True)
        for i,key in enumerate(keys):panels.append(paste(im,render,getrow(rows,code,candidate),key,gap+i*(w+gap),y,scale=scale))
    footer(im,detail);save(im,name,records,panels)


def project(view,point,x,y,scale):
    point=np.array(point,float)-np.array(view['center'],float)
    ppu=view['height']/view['span']
    return (x+scale*(view['width']/2+float(np.dot(point,view['right']))*ppu),
            y+scale*(view['height']/2-float(np.dot(point,view['up']))*ppu))


def tag(draw,xy,label,size=25,color=ACCENT,anchor='mm'):
    f=font(size,True)
    box=draw.textbbox(xy,label,font=f,anchor=anchor)
    draw.rounded_rectangle((box[0]-9,box[1]-4,box[2]+9,box[3]+5),radius=5,fill='#f7f9fbe8')
    draw.text(xy,label,font=f,fill=color,anchor=anchor)


def dimension(draw,a,b,label,offset=(0,0),label_offset=(0,0),size=26):
    aa=(a[0]+offset[0],a[1]+offset[1]);bb=(b[0]+offset[0],b[1]+offset[1])
    draw.line((a,aa),fill=ACCENT,width=2);draw.line((b,bb),fill=ACCENT,width=2)
    draw.line((aa,bb),fill=ACCENT,width=3)
    v=np.array(bb)-np.array(aa);length=np.linalg.norm(v)
    if length:
        n=np.array([-v[1],v[0]])/length*8
        for p in (aa,bb):draw.line((tuple(np.array(p)-n),tuple(np.array(p)+n)),fill=ACCENT,width=3)
    center=((aa[0]+bb[0])/2+label_offset[0],(aa[1]+bb[1])/2+label_offset[1])
    tag(draw,center,label,size)


def dnum(v):
    return f'{float(v):.4f}'.rstrip('0').rstrip('.')


def size_of(e):
    return np.subtract(e['to'],e['from'])


def pelvis_plate(render,rows,records):
    for code in ('B-M2','B-F2'):
        width,height=2940,2660;gap=60;scale=.9;w=h=900;ytop=355
        im=canvas(width,height,f'{code}｜胴の短縮分を太ももの上側へ',
                  '上段v11、下段v12。上下方向は胴の下端・腰・太ももの上端を移し、膝は固定。')
        d=ImageDraw.Draw(im);panels=[]
        for i,key in enumerate(('pelvis_front','pelvis_side','pelvis_oblique')):
            text(d,(gap+i*(w+gap)+w/2,263),VIEW_LABELS[key],37,SECOND,True,'ma')
        for r,candidate in enumerate(CANDIDATES):
            y=ytop+r*(h+220)
            text(d,(gap,y-65),LABELS[candidate],35,ACCENT,True)
            row=getrow(rows,code,candidate);e=row['elements'];abd=e['abdomen'];pel=e['pelvis'];th=e['leg_R_thigh']
            for i,key in enumerate(('pelvis_front','pelvis_side','pelvis_oblique')):
                x=gap+i*(w+gap)
                camera_match(getrow(rows,code,'v11'),getrow(rows,code,'v12'),key)
                panels.append(paste(im,render,row,key,x,y,scale=scale))
                v=view_for(row,key)
                def pt(q):return project(v,q,x,y,scale)
                if key=='pelvis_front':
                    a=pt([3.7,abd['from'][1],0]);b=pt([3.7,abd['to'][1],0])
                    dimension(d,a,b,'胴 '+dnum(size_of(abd)[1])+'u',label_offset=(-2,0),size=25)
                    a=pt([-3.9,th['from'][1],0]);b=pt([-3.9,th['to'][1],0])
                    dimension(d,a,b,'腿 '+dnum(size_of(th)[1])+'u',label_offset=(0,0),size=25)
                    # A thin witness line records the unchanged knee boundary.
                    a=pt([-3.2,th['from'][1],0]);b=pt([3.2,th['from'][1],0])
                    d.line((a,b),fill=ACCENT,width=2)
                    tag(d,(x+w/2,y+h-25),'膝 Y='+dnum(th['from'][1])+'u 固定',25)
                elif key=='pelvis_side':
                    center_y=(abd['from'][1]+abd['to'][1])/2
                    dimension(d,pt([0,center_y,abd['from'][2]]),pt([0,center_y,abd['to'][2]]),
                              '胴 D'+dnum(size_of(abd)[2])+'u',offset=(0,-28),label_offset=(0,-28),size=25)
                    center_y=(pel['from'][1]+pel['to'][1])/2
                    dimension(d,pt([0,center_y,pel['from'][2]]),pt([0,center_y,pel['to'][2]]),
                              '腰 D'+dnum(size_of(pel)[2])+'u',offset=(0,20),label_offset=(0,28),size=25)
                    tag(d,(x+w/2,y+h-25),'腰の高さ 1.5u / 腿の奥行き '+dnum(size_of(th)[2])+'u',25)
                else:
                    tag(d,(x+w/2,y+h-25),'胴 W'+dnum(size_of(abd)[0])+'u / 腰 W'+dnum(size_of(pel)[0])+'u',25)
        footer(im,'胴 −1.0u ＝ 太もも ＋1.0u。腰は箱ごと＋1.0u。前後・外側の腰腿段差0.2u、接合隙間0u。')
        save(im,f'{code}-pelvis-comparison.png',records,panels)


def arms_plate(render,rows,code,records):
    detail_plate(render,rows,code,'arms',f'{code}-arms-comparison.png',
                 f'{code}｜上腕を少し伸ばし、共通比率へ',
                 '正面・真横・斜め前。肩と手首を固定し、肘の位置を変える。断面の男女差は維持。'+
                 ('腕を見せるため胸パーツ2箱は非表示。' if code=='B-F2' else ''),
                 ('関節軸：4.08／4.42 → 4.25／4.25u。実箱長：4.38／4.42 → 4.55／4.25u。' if code=='B-M2' else
                  '関節軸：3.84／4.16 → 4.00／4.00u。実箱長：4.14／4.16 → 4.30／4.00u。'),records)


def overview(render,rows,records):
    im=canvas(2600,1460,'胴と太ももを再配分し、胸・腰・腕を統合',
              '直前のv11編集原本を修正したv12。v08 Bからの後続修正は引き継ぎ、採用前の次版として比較。')
    d=ImageDraw.Draw(im);panels=[]
    for i,(code,candidate) in enumerate((c,v) for c in ('B-M2','B-F2') for v in CANDIDATES):
        x=60+i*630
        text(d,(x+300,270),f'{code}  {candidate}｜'+('修正前' if candidate=='v11' else '修正後'),33,ACCENT,True,'ma')
        panels.append(paste(im,render,getrow(rows,code,candidate),'full_front',x+20,325,scale=.73,floor=True))
    text(d,(80,1194),'最初はPDF 2頁（男性）→3頁（女性）。6-10頁で寸法と接続を拡大。',35,INK,True)
    footer(im,'胴−1.0u／太もも＋1.0u。胸3.2u立方体。腕の関節間50：50。採用判断は未確定。')
    save(im,'v12-overview.png',records,panels)


def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True)
    p.add_argument('--proof-dir',type=Path,default=V12/'proof');args=p.parse_args()
    render=args.input.resolve();manifest,rows=load_sources(render)
    (V12/'figures').mkdir(parents=True,exist_ok=True);records=[]
    for code in ('B-M2','B-F2'):
        full_plate(render,rows,code,records)
        full_plate(render,rows,code,records,black=True)
        paired_wide_plate(render,rows,code,records)
    female=getrow(rows,'B-F2','v12')['elements']
    breast=female['breast_R']
    cube=dnum(size_of(breast)[0]);chest=dnum(size_of(female['chest'])[0])
    detail_plate(render,rows,'B-F2','torso','B-F2-torso-comparison.png',
                 'B-F2｜胸郭幅の半分を一辺にする',
                 '左右とも3辺が等しい立方体。箱の寸法は保ち、取り付け位置と下向き回転で納める。',
                 f'胸郭幅{chest}u × 0.5 ＝ 一辺{cube}u。左右1箱ずつ、X回転{dnum(breast["rotation"][0])}°。輪郭の追加や面取りなし。',records)
    for code in ('B-M2','B-F2'):arms_plate(render,rows,code,records)
    pelvis_plate(render,rows,records);overview(render,rows,records)
    assert {Path(r['file']).name for r in records}==set(FIGURE_NAMES)
    report={'edition':'v12 pre-adoption comparison from v11','source_commit':'a975d880d90d763bf01179d1d96b00afae0843ad',
            'render_manifest_sha256':sha256(render/'manifest.json'),'figures':records,
            'silhouette_method':'Original rendered alpha retained; pure black RGB; no contour reshaping or interior lines.',
            'scale_policy':'Every before/after pair has the same projection, render dimensions, camera center and display scale.',
            'floor_policy':'Same Y=0 projection reference for all full-body comparisons.',
            'comparison_material':'Unchanged neutral gray from each submitted embedded texture; no semantic recoloring.',
            'all_model_hashes_checked':True,'all_render_hashes_checked':True,'adoption':'pending'}
    args.proof_dir.mkdir(parents=True,exist_ok=True)
    (args.proof_dir/'figure-composition.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    (V12/'render-manifest.json').write_bytes((render/'manifest.json').read_bytes())
    print(json.dumps({'figures':len(records),'files':[Path(r['file']).name for r in records]},ensure_ascii=False))

if __name__=='__main__':main()
