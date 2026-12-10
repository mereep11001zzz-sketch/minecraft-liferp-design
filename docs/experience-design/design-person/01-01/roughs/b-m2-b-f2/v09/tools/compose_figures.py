#!/usr/bin/env python3
"""Compose v09 review plates from the submitted cuboid renders.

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
V09 = ROOT / 'v09'
FONT = os.environ.get('LIFERP_FONT_REGULAR', '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BOLD = os.environ.get('LIFERP_FONT_BOLD', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
BG, INK, SECOND, LINE, ACCENT, PALE = '#f7f9fb', '#20313f', '#546572', '#ccd6df', '#246d83', '#e8eff4'
CANDIDATES = ('v08B', 'v09')
LABELS = {'v08B': 'v08 B｜修正元', 'v09': 'v09｜採用前の次版'}
FULL_VIEWS = ('full_front', 'full_side', 'full_oblique')
VIEW_LABELS = {'full_front': '正面', 'full_side': '真横', 'full_oblique': '斜め前',
               'shoulder_front': '正面', 'shoulder_oblique': '斜め前',
               'legs_front': '正面', 'legs_side': '真横',
               'chest_front': '正面', 'chest_side': '真横', 'chest_oblique': '斜め前'}
FIGURE_NAMES = ('v09-overview.png', 'B-M2-full-body-comparison.png', 'B-F2-full-body-comparison.png',
                'B-M2-silhouette-comparison.png', 'B-F2-silhouette-comparison.png',
                'shoulders-arms-comparison.png', 'pelvis-legs-comparison.png', 'B-F2-chest-comparison.png')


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
    text(d, (80, 38), 'LifeRP 01-01 / v08 B → v09 / 採用前の次版', 30, SECOND, True)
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
    candidate = row.get('candidate', row.get('version', row.get('variant', '')))
    if candidate in ('v08', 'v08_B', 'v08B', 'B') or str(candidate).startswith('v08'):
        candidate = 'v08B'
    elif candidate == 'v09' or str(candidate).startswith('v09'):
        candidate = 'v09'
    else:
        raise ValueError('Unknown candidate ' + str(candidate))
    return row['code'], candidate, row.get('pose', 'relaxed_down')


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


def getrow(rows, code, candidate):
    return rows[(code, candidate, 'relaxed_down')]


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
    path = V09 / 'figures' / name
    im.convert('RGB').save(path, optimize=True)
    records.append({'file': str(path.relative_to(ROOT)), 'sha256': sha256(path),
                    'width': im.width, 'height': im.height, 'panels': panels})


def full_plate(render, rows, code, records, black=False):
    old = getrow(rows, code, 'v08B'); new = getrow(rows, code, 'v09')
    for key in FULL_VIEWS:
        camera_match(old, new, key)
    w, h = view_for(old, 'full_front')['width'], view_for(old, 'full_front')['height']
    assert all((view_for(old, k)['width'], view_for(old, k)['height']) == (w, h) for k in FULL_VIEWS)
    gap, ytop = 70, 364
    width, height = 3 * w + 4 * gap, 2 * h + 780
    suffix = '黒一色の輪郭' if black else '腕を下ろした3方向'
    im = canvas(width, height, f'{code}｜{suffix}で比べる',
                '列は正面・真横・斜め前。上段はv08 B、下段はv09。同じ縮尺・姿勢・カメラで比較。')
    d = ImageDraw.Draw(im); panels = []
    for i, key in enumerate(FULL_VIEWS):
        text(d, (gap + i * (w + gap) + w / 2, 263), VIEW_LABELS[key], 37, SECOND, True, 'ma')
    for r, candidate in enumerate(CANDIDATES):
        y = ytop + r * (h + 210)
        d.rounded_rectangle((70, y - 53, width - 70, y - 3), radius=8, fill=PALE)
        text(d, (90, y - 48), LABELS[candidate], 30, ACCENT, True)
        row = getrow(rows, code, candidate)
        for i, key in enumerate(FULL_VIEWS):
            x = gap + i * (w + gap)
            panels.append(paste(im, render, row, key, x, y, silhouette=black, floor=True))
    detail = ('色・陰影・内部の境界線を外し、首・胴と腕の間・腰脚の外形を確認。黒は元画像のalphaと同一。' if black else
              'v09：肩+0.6u／腕軸+0.4u／腕と脚48：52。手・腰・足裏・全高を維持。')
    footer(im, detail)
    name = f'{code}-silhouette-comparison.png' if black else f'{code}-full-body-comparison.png'
    save(im, name, records, panels)


def two_sex_detail(render, rows, keys, name, title, subtitle, detail, records):
    sample = view_for(getrow(rows, 'B-M2', 'v08B'), keys[0])
    w, h = sample['width'], sample['height']
    gap, ytop = 70, 414
    width, height = 4 * w + 5 * gap, 2 * h + 810
    im = canvas(width, height, title, subtitle); d = ImageDraw.Draw(im); panels = []
    for i, (key, candidate) in enumerate((k, c) for k in keys for c in CANDIDATES):
        text(d, (gap + i * (w + gap) + w / 2, 259), f'{VIEW_LABELS[key]}｜{LABELS[candidate]}', 46, ACCENT, True, 'ma')
    for r, code in enumerate(('B-M2', 'B-F2')):
        y = ytop + r * (h + 220)
        text(d, (gap, y - 58), f'{code}  ' + ('成人男性' if code == 'B-M2' else '成人女性'), 45, INK, True)
        for i, (key, candidate) in enumerate((k, c) for k in keys for c in CANDIDATES):
            old, new = getrow(rows, code, 'v08B'), getrow(rows, code, 'v09')
            camera_match(old, new, key)
            view = view_for(getrow(rows, code, candidate), key)
            assert (view['width'], view['height']) == (w, h)
            panels.append(paste(im, render, getrow(rows, code, candidate), key, gap + i * (w + gap), y,
                                floor=key.startswith('legs_')))
    footer(im, detail); save(im, name, records, panels)


def chest_plate(render, rows, records):
    keys = ('chest_front', 'chest_side', 'chest_oblique')
    old, new = getrow(rows, 'B-F2', 'v08B'), getrow(rows, 'B-F2', 'v09')
    sample = view_for(old, keys[0]); w, h = sample['width'], sample['height']
    gap, ytop = 60, 356
    width, height = 3 * w + 4 * gap, 2 * h + 780
    im = canvas(width, height, 'B-F2｜同じ2箱を付け根で下向きに回す',
                '正面の手前の辺と二面、真横の下向き、斜め前の胸郭との接合を確認。')
    d = ImageDraw.Draw(im); panels = []
    for i, key in enumerate(keys):
        text(d, (gap + i * (w + gap) + w / 2, 263), VIEW_LABELS[key], 36, SECOND, True, 'ma')
    for r, candidate in enumerate(CANDIDATES):
        row = getrow(rows, 'B-F2', candidate); y = ytop + r * (h + 210)
        angle = row['elements']['breast_R']['rotation'][0]
        text(d, (gap, y - 60), f'{LABELS[candidate]}   X回転 {angle:g}°', 35, ACCENT, True)
        for i, key in enumerate(keys):
            camera_match(old, new, key)
            panels.append(paste(im, render, row, key, gap + i * (w + gap), y))
    footer(im, '2.4u立方体×2。箱の寸法と支点は同一。回転のみ変更し、面取り・追加部品なし。')
    save(im, 'B-F2-chest-comparison.png', records, panels)


def overview(render, rows, records):
    w, h = 2600, 1460
    im = canvas(w, h, '肩・腕・脚の配分と、女性の胸の向きを調整',
                'v08 Bを修正元にしたv09。A/Bの選び直しは行わず、次の採用前比較として提示。')
    d = ImageDraw.Draw(im); panels = []
    for i, (code, candidate) in enumerate((c, v) for c in ('B-M2', 'B-F2') for v in CANDIDATES):
        row = getrow(rows, code, candidate)
        x = 60 + i * 630
        text(d, (x + 300, 270), f'{code}  {LABELS[candidate]}', 32, ACCENT, True, 'ma')
        panels.append(paste(im, render, row, 'full_front', x + 20, 325, scale=.73, floor=True))
    text(d, (80, 1194), '最初はPDF 2頁（男性）→3頁（女性）。4-5頁で黒一色の輪郭を確認。', 37, INK, True)
    footer(im, '48：52は試作値。v08 Bからの差分と固定部位を実測し、見た目の採用判断を待つ。')
    save(im, 'v09-overview.png', records, panels)


def main():
    p = argparse.ArgumentParser(); p.add_argument('--input', type=Path, required=True)
    p.add_argument('--proof-dir', type=Path, default=V09 / 'proof'); args = p.parse_args()
    render = args.input.resolve(); manifest, rows = load_sources(render)
    (V09 / 'figures').mkdir(parents=True, exist_ok=True); records = []
    for code in ('B-M2', 'B-F2'):
        full_plate(render, rows, code, records)
        full_plate(render, rows, code, records, black=True)
    two_sex_detail(render, rows, ('shoulder_front', 'shoulder_oblique'), 'shoulders-arms-comparison.png',
                   '肩の付け根を上げ、腕全体と前腕の配分を調整',
                   '男女とも上腕の支点を+0.6u。腕の下ろし角は同じ。上腕：前腕は関節間で48：52。',
                   '首の見える高さと、腕・胴の間の抜けを確認。手はv08 Bの形と指姿勢を保持。', records)
    two_sex_detail(render, rows, ('legs_front', 'legs_side'), 'pelvis-legs-comparison.png',
                   '腰と足を固定し、太ももよりすねを長くする',
                   '足先を除く長さを48：52に配分。左右とも太もも・すね・足の3箱構成を維持。',
                   '男性の膝Y 6.3→7.492u／女性 6.0→7.132u。腰と太ももの前後面も一致。', records)
    chest_plate(render, rows, records); overview(render, rows, records)
    assert {Path(r['file']).name for r in records} == set(FIGURE_NAMES)
    report = {'edition': 'v09 pre-adoption comparison from v08 B', 'source_commit': '06d856dacf779cb2b1ab2909248f477d5ad7f274',
              'render_manifest_sha256': sha256(render / 'manifest.json'), 'figures': records,
              'silhouette_method': 'Use the original render alpha unchanged; pure black RGB; no internal lines.',
              'scale_policy': 'All comparison pairs use exactly the same projection, render dimensions and display scale.',
              'source_model_sha256': {str(row_key(r)): r['sha256'] for r in rows.values()},
              'v08_files_modified': False, 'aesthetic_adoption': 'pending'}
    args.proof_dir.mkdir(parents=True, exist_ok=True)
    (args.proof_dir / 'figure-composition.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'figures': len(records), 'files': [r['file'] for r in records]}, ensure_ascii=False))


if __name__ == '__main__':
    main()
