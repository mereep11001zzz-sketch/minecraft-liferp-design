#!/usr/bin/env python3
"""Compose v10 review plates from the submitted cuboid renders.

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
V10 = ROOT / 'v10'
FONT = os.environ.get('LIFERP_FONT_REGULAR', '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BOLD = os.environ.get('LIFERP_FONT_BOLD', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
BG, INK, SECOND, LINE, ACCENT, PALE = '#f7f9fb', '#20313f', '#546572', '#ccd6df', '#246d83', '#e8eff4'
CANDIDATES = ('v09', 'v10')
LABELS = {'v09': 'v09｜修正元', 'v10': 'v10｜採用前の次版'}
FULL_VIEWS = ('full_front', 'full_side', 'full_oblique')
VIEW_LABELS = {'torso_front': '正面', 'torso_side': '真横', 'torso_oblique': '斜め前',
               'arms_front': '正面', 'arms_side': '真横', 'arms_oblique': '斜め前',
               'pelvis_front': '正面', 'pelvis_oblique': '斜め前', 'full_front': '正面', 'full_side': '真横', 'full_oblique': '斜め前',
               'shoulder_front': '正面', 'shoulder_oblique': '斜め前',
               'legs_front': '正面', 'legs_side': '真横',
               'chest_front': '正面', 'chest_side': '真横', 'chest_oblique': '斜め前'}
FIGURE_NAMES = ('v10-overview.png', 'B-M2-full-body-comparison.png', 'B-F2-full-body-comparison.png',
                'B-M2-silhouette-comparison.png', 'B-F2-silhouette-comparison.png',
                'B-M2-open-hands-comparison.png', 'B-F2-open-hands-comparison.png',
                'B-F2-torso-comparison.png', 'B-M2-arms-comparison.png', 'pelvis-roots-comparison.png')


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
    text(d, (80, 38), 'LifeRP 01-01 / v09 → v10 / 採用前の次版', 30, SECOND, True)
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
    path = V10 / 'figures' / name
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
              '列は正面・真横・斜め前。上段はv09、下段はv10。同じ縮尺・姿勢・床線・照明。')
    d=ImageDraw.Draw(im);panels=[]
    for i,key in enumerate(FULL_VIEWS):text(d,(gap+i*(w+gap)+w/2,263),VIEW_LABELS[key],37,SECOND,True,'ma')
    for r,candidate in enumerate(CANDIDATES):
        y=ytop+r*(h+210)
        d.rounded_rectangle((70,y-53,width-70,y-3),radius=8,fill=PALE)
        text(d,(90,y-48),LABELS[candidate],30,ACCENT,True)
        for i,key in enumerate(FULL_VIEWS):
            panels.append(paste(im,render,getrow(rows,code,candidate),key,gap+i*(w+gap),y,silhouette=black,floor=True))
    detail=('同じ投影のalphaを黒に置換。首・胴腕間・腰と太ももの外形を確認。輪郭の補正なし。' if black else
            ('上腕を細く、前腕を太く。腰幅と太もも外側面を調整。肩・腕脚長・指の長さを維持。' if code=='B-M2' else
             '胸を小さく、胴幅をわずかに広げ、腰幅を絞る。上腕も細く。肩・腕脚長・指の長さを維持。'))
    footer(im,detail)
    save(im,f'{code}-'+('silhouette' if black else 'full-body')+'-comparison.png',records,panels)


def paired_wide_plate(render,rows,code,records):
    width,height=2900,1900;gap=60;w,h=650,520;ytop=414
    im=canvas(width,height,f'{code}｜開き手の断面を少し太くする',
              '上段は右手、下段は左手。正面と斜め前のそれぞれで、左がv09・右がv10。')
    d=ImageDraw.Draw(im);panels=[]
    for i,(view,candidate) in enumerate((v,c) for v in ('front','oblique') for c in CANDIDATES):
        fit(d,(gap+i*(w+gap)+w/2,265),('正面' if view=='front' else '斜め前')+'｜'+('v09 修正前' if candidate=='v09' else 'v10 修正後'),w-12,37,ACCENT,True,'ma')
    for r,side in enumerate(('R','L')):
        y=ytop+r*(h+220)
        text(d,(gap,y-76),('右手 R' if side=='R' else '左手 L')+'｜親指＋4指',42,INK,True)
        for i,(view,candidate) in enumerate((v,c) for v in ('front','oblique') for c in CANDIDATES):
            key=f'hand_{side}_{view}'
            old,new=(getrow(rows,code,c,'open') for c in CANDIDATES);camera_match(old,new,key)
            panels.append(paste(im,render,getrow(rows,code,candidate,'open'),key,gap+i*(w+gap),y,scale=.65))
    footer(im,'指の長さ・向き・付け根は同じ。掌は変更せず、5指の隙間と親指の接合を比べる。')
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


def pelvis_plate(render,rows,records):
    width,height=2900,1900;gap=60;w,h=650,520;ytop=414
    im=canvas(width,height,'腰と太ももの付け根｜外側面をそろえる',
              '上段は男性、下段は女性。腰は幅だけ縮小。太もも外側面も同じ境界に合わせる。')
    d=ImageDraw.Draw(im);panels=[]
    for i,(view,candidate) in enumerate((v,c) for v in ('front','oblique') for c in CANDIDATES):
        fit(d,(gap+i*(w+gap)+w/2,265),('正面' if view=='front' else '斜め前')+'｜'+('v09 修正前' if candidate=='v09' else 'v10 修正後'),w-12,37,ACCENT,True,'ma')
    for r,code in enumerate(('B-M2','B-F2')):
        y=ytop+r*(h+220)
        text(d,(gap,y-76),code+'｜'+('成人男性' if code=='B-M2' else '成人女性'),42,INK,True)
        for i,(view,candidate) in enumerate((v,c) for v in ('front','oblique') for c in CANDIDATES):
            key='pelvis_'+view
            old,new=(getrow(rows,code,c) for c in CANDIDATES);camera_match(old,new,key)
            panels.append(paste(im,render,getrow(rows,code,candidate),key,gap+i*(w+gap),y,scale=.65))
    footer(im,'腰の位置・高さ・奥行き、脚の長さと支点を維持。男女とも付け根の隙間・横への突出を確認。')
    save(im,'pelvis-roots-comparison.png',records,panels)


def overview(render,rows,records):
    im=canvas(2600,1460,'腰・指・腕の断面と、女性の胸・くびれを調整',
              '直前にレビューしたv09からの差分。肩位置と腕・脚の48：52を引き継ぐ採用前のv10。')
    d=ImageDraw.Draw(im);panels=[]
    for i,(code,candidate) in enumerate((c,v) for c in ('B-M2','B-F2') for v in CANDIDATES):
        x=60+i*630
        text(d,(x+300,270),f'{code}  {candidate}｜'+('修正前' if candidate=='v09' else '修正後'),33,ACCENT,True,'ma')
        panels.append(paste(im,render,getrow(rows,code,candidate),'full_front',x+20,325,scale=.73,floor=True))
    text(d,(80,1194),'最初はPDF 2頁（男性）→3頁（女性）。4-5頁で黒輪郭、6-7頁で開き手。',35,INK,True)
    footer(im,'同じ保存原本から全身・拡大・黒輪郭を作成。採用判断は未確定。')
    save(im,'v10-overview.png',records,panels)


def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True)
    p.add_argument('--proof-dir',type=Path,default=V10/'proof');args=p.parse_args()
    render=args.input.resolve();manifest,rows=load_sources(render)
    (V10/'figures').mkdir(parents=True,exist_ok=True);records=[]
    for code in ('B-M2','B-F2'):
        full_plate(render,rows,code,records)
        full_plate(render,rows,code,records,black=True)
        paired_wide_plate(render,rows,code,records)
    detail_plate(render,rows,'B-F2','torso','B-F2-torso-comparison.png',
                 'B-F2｜胸を控えめにし、くびれを弱める',
                 '正面・真横・斜め前。胸の下向きと付け根を保ち、胸・胴・腰の幅差を抑える。',
                 '胸2.4→2.1u、胴幅4.6→5.0u、腰幅6.2→5.7u。胸のX回転 -35°と支点は同じ。',records)
    detail_plate(render,rows,'B-M2','arms','B-M2-arms-comparison.png',
                 'B-M2｜肩をすっきり、前腕に厚みを出す',
                 '正面・真横・斜め前。上腕と前腕の断面差を小さくし、肘と手首のつながりを確認。',
                 '上腕2.4×2.4→2.1×2.1u、前腕1.8×1.7→2.0×1.9u。肩・肘・手首の支点は同じ。',records)
    pelvis_plate(render,rows,records);overview(render,rows,records)
    assert {Path(r['file']).name for r in records}==set(FIGURE_NAMES)
    report={'edition':'v10 pre-adoption comparison from v09','source_commit':'02b3a24b02d5978a0372fe6106a66d7391708e2e',
            'render_manifest_sha256':sha256(render/'manifest.json'),'figures':records,
            'silhouette_method':'Original rendered alpha retained; pure black RGB; no contour reshaping or interior lines.',
            'scale_policy':'Every before/after pair has the same projection, render dimensions, camera center and display scale.',
            'floor_policy':'Same Y=0 projection reference for all full-body comparisons.',
            'comparison_material':'Unchanged neutral gray from each submitted embedded texture; no semantic recoloring.',
            'all_model_hashes_checked':True,'all_render_hashes_checked':True,'adoption':'pending'}
    args.proof_dir.mkdir(parents=True,exist_ok=True)
    (args.proof_dir/'figure-composition.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    (V10/'render-manifest.json').write_bytes((render/'manifest.json').read_bytes())
    print(json.dumps({'figures':len(records),'files':[Path(r['file']).name for r in records]},ensure_ascii=False))

if __name__=='__main__':main()
