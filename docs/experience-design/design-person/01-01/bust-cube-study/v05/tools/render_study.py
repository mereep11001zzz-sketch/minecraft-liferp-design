#!/usr/bin/env python3
"""Render saved v05 cube solids and their exact planar sections.

The immutable v04 renderer is imported read-only. All comparison cameras,
materials, and lights are identical. No boolean mesh, smoothing, retouching,
hidden support, shape substitutions, or image-generation system is used.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
V04_RENDERER = HERE.parent / 'v04/tools/render_analytic.py'
spec = importlib.util.spec_from_file_location('v04_exact_cuboids', V04_RENDERER)
renderer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renderer)
EDITION = 'P01-01-BUST-DEFORMATION-v05'
SELECTED = ['neck', 'chest', 'abdomen', 'pelvis', 'breast_R', 'breast_L']
VIEW_NAMES = [('front', '正面', [0, 0, -1]), ('side', '真横', [1, 0, 0]),
              ('under', '斜め下', [.70, -.50, -1])]
REG = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
INK = '#20323d'; MUTED = '#536774'; TEAL = '#08717c'; RED = '#a23f38'
BG = '#eff3f4'; LINE = '#d5dfe3'
SERIES_NAMES = {
    'outward': '外向き固定：小さい出幅から大きい出幅へ',
    'downward': '下向き固定：小さい出幅から大きい出幅へ',
    'mixed': '外向き＋下向き：左右間隔を変える',
}
FAILURE_JA = {
    'central_ray_chest_visible': '中央の奥に胸郭が見えない',
    'no_back_breakout': '背面へ突き抜ける',
    'no_front_or_lower_root_air_gap': '前または下の付け根に空き',
    'no_lateral_root_air_gap': '脇の付け根に空き',
    'visible_central_slot_positive': '左右の露出輪郭が重なる',
    'visible_outline_outside_chest': '外端が胸郭より外に出ない',
}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size)

TEXT_LOG = []
def text(im, xy, message, size=26, color=INK, bold=False):
    d = ImageDraw.Draw(im)
    box = d.textbbox(xy, message, font=font(size, bold))
    if box[0] < 0 or box[1] < 0 or box[2] > im.width or box[3] > im.height:
        raise ValueError((message, box, im.size))
    d.text(xy, message, font=font(size, bold), fill=color)
    im.info.setdefault('audit_text', []).append({'text': message, 'bbox_px': list(box)})

def paste_panel(target, panel, position):
    target.paste(panel, position)
    dx, dy = position
    for row in panel.info.get('audit_text', []):
        b = row['bbox_px']
        target.info.setdefault('audit_text', []).append({'text': row['text'],
            'bbox_px': [b[0] + dx, b[1] + dy, b[2] + dx, b[3] + dy]})

def wrap(im, xy, message, width, size=24, color=INK, bold=False, leading=None):
    x, y = xy; leading = leading or round(size * 1.5)
    d = ImageDraw.Draw(im); row = ''
    for c in message + '\n':
        if c == '\n' or d.textlength(row + c, font=font(size, bold)) > width:
            if row: text(im, (x, y), row, size, color, bold)
            y += leading; row = '' if c == '\n' else c
        else:
            row += c
    return y

def render_case(task):
    case, resolution, supersample = task
    path = REPO / case['path']; before = sha(path)
    model = json.loads(path.read_text())
    cubes = renderer.cubes_for(model, SELECTED)
    views = {}
    output = HERE / 'renders'; output.mkdir(parents=True, exist_ok=True)
    cache = output / f"{case['id']}__record.json"
    if cache.exists():
        old = json.loads(cache.read_text())
        if (old.get('sha256') == before and old.get('renderer_sha256') == sha(V04_RENDERER)
            and all(v.get('width') == resolution and v.get('supersample') == supersample
                    and v.get('center') == [0., 18.3, -.1] and v.get('span') == 10.6
                    and v.get('selected_names') == SELECTED
                    and (output / v['image']).exists() and sha(output / v['image']) == v['image_sha256']
                    for v in old.get('views', {}).values())
            and all(old.get('views', {}).get(name, {}).get('direction') == direction
                    for name, _, direction in VIEW_NAMES)):
            return old
    for name, label, direction in VIEW_NAMES:
        view = {'name': name, 'direction': direction, 'center': [0., 18.3, -.1],
                'span': 10.6, 'width': resolution, 'height': resolution,
                'selected_names': SELECTED}
        out = output / f"{case['id']}__{name}.png"
        views[name] = renderer.render(cubes, view, out, supersample)
    assert sha(path) == before, 'Rendering altered source geometry'
    record = {'id': case['id'], 'path': case['path'], 'sha256': before,
              'renderer_sha256': sha(V04_RENDERER), 'views': views}
    dump(cache, record)
    return record

def rotation(e):
    return renderer.rotation(e.get('rotation', [0, 0, 0]))

def cube_vertices(e):
    o = np.asarray(e['origin'], float)
    points = np.array(list(itertools.product(*zip(e['from'], e['to']))))
    return (points - o) @ rotation(e).T + o

def section(e, axis, coordinate):
    """All intersections of the original twelve cube edges with one plane."""
    vv = cube_vertices(e); points = []
    for i in range(8):
        if abs(vv[i, axis] - coordinate) < 1e-9:
            points.append(np.delete(vv[i], axis))
        for j in range(i + 1, 8):
            if i ^ j not in [1, 2, 4]: continue
            a, b = vv[i], vv[j]
            da, db = a[axis] - coordinate, b[axis] - coordinate
            if da * db < 0:
                points.append(np.delete(a + (b - a) * (-da) / (db - da), axis))
    if len(points) < 3: return []
    u = np.unique(np.round(points, 12), axis=0)
    if len(u) < 3: return []
    return u[ConvexHull(u).vertices].tolist()

SECTION_RECORDS = []
def section_panel(case, axis, coordinate, width=560, height=520):
    model = json.loads((REPO / case['path']).read_text())
    es = {e['name']: e for e in model['elements']}
    im = Image.new('RGB', (width, height), 'white'); d = ImageDraw.Draw(im)
    if axis == 0:
        # Coordinates on the panel are (Y,Z), with -Z to the right.
        scale = 54.
        def xy(y, z): return (width * .45 - z * scale, 35 + (22.7 - y) * scale)
        relevant = ['abdomen', 'chest', 'breast_L', 'breast_R']
        for y in [16, 17, 18, 19, 20, 21, 22]:
            a, b = xy(y, -3.3), xy(y, 2.)
            d.line((*a, *b), fill=LINE)
            text(im, (8, a[1] - 11), str(y), 18, MUTED)
        for z in [-3, -2, -1, 0, 1]:
            a, b = xy(15.5, z), xy(22.7, z)
            d.line((*a, *b), fill='#edf0f2')
            text(im, (b[0] - 10, 8), str(z), 18, MUTED)
        label = f'真横断面 X={coordinate:.3f}u'
        note = '右が前（−Z）／青線は胸郭'
    else:
        # World X right, world -Z up. No mirroring of either side.
        scale = 67.
        def xy(x, z): return (width / 2 + x * scale, 36 + (z + 3.3) * scale)
        relevant = ['chest', 'breast_L', 'breast_R']
        for x in [-3, -2, -1, 0, 1, 2, 3]:
            a, b = xy(x, -3.3), xy(x, 2.)
            d.line((*a, *b), fill='#edf0f2')
            text(im, (a[0] - 7, 8), str(x), 18, MUTED)
        for z in [-3, -2, -1, 0, 1]:
            a, b = xy(-3.8, z), xy(3.8, z)
            d.line((*a, *b), fill=LINE)
        label = f'水平断面 Y={coordinate:.3f}u'
        note = '上が前（−Z）／中央の奥は胸郭'
    colors = {'chest': ('#d1e6ed', '#4085a0'), 'abdomen': ('#dce3e6', '#8799a3'),
              'breast_R': ('#ecd3ab', '#af8039'), 'breast_L': ('#e4c8a4', '#af8039')}
    polygons = {}
    for name in relevant:
        poly = section(es[name], axis, coordinate); polygons[name] = poly
        if poly:
            points = [xy(*p) for p in poly]
            assert all(0 <= p[0] < width and 0 <= p[1] < height - 76 for p in points), (case['id'], axis, name, points)
            d.polygon(points, fill=colors[name][0]); d.line(points + points[:1], fill=colors[name][1], width=3)
    poly = polygons.get('chest')
    if poly:
        points = [xy(*p) for p in poly]
        d.line(points + points[:1], fill=colors['chest'][1], width=2)
    text(im, (18, height - 70), note, 20, MUTED)
    text(im, (18, height - 38), label, 24, TEAL, True)
    SECTION_RECORDS.append({'id': case['id'], 'axis': 'XYZ'[axis], 'coordinate_u': coordinate,
                            'polygons_u': polygons, 'source_sha256': sha(REPO / case['path'])})
    return im

def view_panel(case_id, name, size=560):
    src = Image.open(HERE / 'renders' / f'{case_id}__{name}.png').convert('RGBA')
    if src.size != (size, size):
        src = src.resize((size, size), Image.Resampling.LANCZOS)
    panel = Image.new('RGBA', (size, size), BG); panel.alpha_composite(src)
    return panel.convert('RGB')

def basic_measurements(case):
    es = {e['name']: e for e in json.loads((REPO / case['path']).read_text())['elements']}
    r, l = es['breast_R'], es['breast_L']
    vr, vl = cube_vertices(r), cube_vertices(l)
    normal = rotation(r) @ np.array([0., 0., -1.])
    return {'projection_u': es['chest']['from'][2] - min(vr[:, 2].min(), vl[:, 2].min()),
            'center_spacing_u': vr[:, 0].mean() - vl[:, 0].mean(),
            'outward_deg': math.degrees(math.atan2(normal[0], -normal[2])),
            'downward_deg': math.degrees(math.asin(-normal[1]))}

def labels(im, x, y, case, report=None, width=560):
    inp = case['input']; actual = report['measurements'] if report else basic_measurements(case)
    text(im, (x, y), case['id'], 25, INK, True)
    y += 40
    text(im, (x, y), f"入力 p={inp['projection_u']:.3f} D={inp['center_spacing_u']:.3f}u", 22, TEAL, True)
    y += 34
    text(im, (x, y), f"外={inp['outward_deg']:.1f}° 下={inp['downward_deg']:.1f}°", 22, MUTED)
    return y + 38

def footer_metrics(im, x, y, case, report=None, width=560):
    actual = report['measurements'] if report else basic_measurements(case)
    text(im, (x, y), f"実測 p={actual['projection_u']:.3f} D={actual['center_spacing_u']:.3f}u", 22, TEAL, True)
    text(im, (x, y + 34), f"面の角度 外={actual['outward_deg']:.1f}° 下={actual['downward_deg']:.1f}°", 22, MUTED)
    if report:
        text(im, (x, y + 68), f"露出間 {actual['exposed_gap_u']:.3f}／正面外端 {actual['visible_outboard_u']:.3f}u", 21, MUTED)
        text(im, (x, y + 102), f"空き 前・下{actual['anterior_root_gap_u']:.3f}・脇{actual['lateral_root_gap_u']:.3f}u", 21, MUTED)
        text(im, (x, y + 136), f"背面余裕 {actual['back_clearance_u']:.3f}u（負＝貫通）", 21, MUTED)
        passed = report['geometric_pass']
        text(im, (x, y + 172), '幾何条件：成立' if passed else '幾何条件：不成立', 23, TEAL if passed else RED, True)
        return y + 210
    return y + 82

def save_figure(im, name):
    annotations = im.info.get('audit_text', [])
    for row in annotations:
        a = row['bbox_px']
        assert 0 <= a[0] < a[2] <= im.width and 0 <= a[1] < a[3] <= im.height, (name, row)
    for i, row in enumerate(annotations):
        a = row['bbox_px']
        for other in annotations[i + 1:]:
            b = other['bbox_px']
            overlap_x = min(a[2], b[2]) - max(a[0], b[0])
            overlap_y = min(a[3], b[3]) - max(a[1], b[1])
            assert overlap_x <= 0 or overlap_y <= 0, (name, 'text overlap', row, other)
    TEXT_LOG.extend({'figure': name, **row} for row in annotations)
    path = HERE / 'figures' / name; path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, optimize=True)
    return {'path': str(path.relative_to(HERE)), 'sha256': sha(path),
            'annotation_count': len(annotations), 'text_in_bounds': True, 'text_overlap_count': 0,
            'width': im.width, 'height': im.height, 'size_bytes': path.stat().st_size}

def group_title(series, batch, cases):
    title = SERIES_NAMES.get('mixed' if series.startswith('mixed') else series, series)
    values = sorted(set(c['input']['projection_u'] for c in cases))
    if len(values) == 1: title += f'（出幅 {values[0]:.3f}u）'
    if batch: title += f' / {batch + 1}'
    return title

def compose(cases):
    global TEXT_LOG, SECTION_RECORDS
    TEXT_LOG = []; SECTION_RECORDS = []
    qa_file = HERE / 'data/independent-geometry.json'
    qa = {r['id']: r for r in json.loads(qa_file.read_text()).get('cases', [])} if qa_file.exists() else {}
    appearance_file = HERE / 'data/appearance-independent.json'
    appearance = {r['id']: r for r in json.loads(appearance_file.read_text()).get('cases', [])} if appearance_file.exists() else {}
    groups = {}
    for case in cases:
        series = case['series']
        # Each mixed size has one continuous spacing strip.
        key = (series, case['input']['projection_u']) if series.startswith('mixed') else (series, None)
        groups.setdefault(key, []).append(case)
    outputs = []
    for (series, size), members in groups.items():
        for batch, start in enumerate(range(0, len(members), 5)):
            subset = members[start:start + 5]
            columns = len(subset); cw = 560; gutter = 16; margin = 86
            width = margin + columns * (cw + gutter) + 26
            height = 2334
            im = Image.new('RGB', (width, height), 'white')
            title = group_title(series, batch, subset)
            wrap(im, (32, 22), 'LifeRP 01-01 v05｜' + title, width - 64, 36, INK, True, 48)
            text(im, (32, 80), '同じカメラ・同じ無地材質。入力値の補正や形の切り替えなし。', 25, MUTED)
            for i, case in enumerate(subset):
                x = margin + i * (cw + gutter)
                labels(im, x, 140, case, qa.get(case['id']))
                for j, (name, label, direction) in enumerate(VIEW_NAMES):
                    y = 284 + j * 580
                    im.paste(view_panel(case['id'], name, cw), (x, y))
                footer_metrics(im, x, 2040, case, qa.get(case['id']))
            for j, (_, label, _) in enumerate(VIEW_NAMES):
                text(im, (10, 300 + j * 580), label, 23, TEAL, True)
            verdict = ('掲載ケースは外観不合格・正式採用なし。幾何条件とは別に判定。'
                       if all(c['id'] in appearance and not appearance[c['id']]['appearance_pass'] for c in subset)
                       else '接続の数値判定と外観判定は別。外観合格・正式採用を意味しない。')
            text(im, (32, 2276), verdict, 26, RED, True)
            stem = series + (f'-p{size:.3f}'.replace('.', '_') if size is not None else '') + (f'-{batch + 1}' if batch else '')
            outputs.append(save_figure(im, f'{stem}-views.png'))
            # Two rows of true cross sections. All use the same scale.
            sim = Image.new('RGB', (width, 1680), 'white')
            wrap(sim, (32, 20), '実断面｜' + title, width - 64, 36, INK, True, 48)
            text(sim, (32, 80), '青＝胸郭／灰＝胴／黄＝左右の立方体。保存された12辺と切断面の交点から作図。', 24, MUTED)
            for i, case in enumerate(subset):
                x = margin + i * (cw + gutter)
                labels(sim, x, 140, case, qa.get(case['id']))
                actual = qa[case['id']]['measurements'] if case['id'] in qa else basic_measurements(case)
                paste_panel(sim, section_panel(case, 0, actual['center_spacing_u'] / 2), (x, 282))
                paste_panel(sim, section_panel(case, 1, 20.), (x, 824))
                footer_metrics(sim, x, 1370, case, qa.get(case['id']))
            text(sim, (32, 1620), '断面は補助図。空洞の全域判定は投影領域の極値を別計算する。', 24, RED, True)
            outputs.append(save_figure(sim, f'{stem}-sections.png'))
    # Self-contained per-case cards keep every sampled input directly reviewable.
    for case in cases:
        cw = 560; width = 1768; height = 1540
        im = Image.new('RGB', (width, height), 'white')
        text(im, (28, 16), f"LifeRP 01-01 v05｜{case['id']}｜{case['body']}", 32, INK, True)
        labels(im, 30, 74, case, qa.get(case['id']))
        actual = qa[case['id']]['measurements'] if case['id'] in qa else basic_measurements(case)
        for i, (name, label, _) in enumerate(VIEW_NAMES):
            x = 28 + i * 576
            text(im, (x, 212), label, 28, TEAL, True)
            im.paste(view_panel(case['id'], name), (x, 260))
        paste_panel(im, section_panel(case, 0, actual['center_spacing_u'] / 2), (28, 856))
        paste_panel(im, section_panel(case, 1, 20.), (604, 856))
        footer_metrics(im, 1180, 890, case, qa.get(case['id']))
        if case['id'] in qa:
            if 'anterior_outboard_u' in actual:
                text(im, (1180, 1102), f"前面より前の外端 {actual['anterior_outboard_u']:.3f}u", 22, MUTED)
            failures = qa[case['id']]['failures']
            y_reason = 1160
            if failures:
                y_reason = wrap(im, (1180, y_reason), '幾何の不成立：' + '／'.join(FAILURE_JA.get(f, f) for f in failures),
                                560, 23, RED, False, 36)
            if case['id'] in appearance:
                text(im, (1180, y_reason + 20), '外観：不合格', 24, RED, True)
                wrap(im, (1180, y_reason + 58), appearance[case['id']]['reasons_ja'][0],
                     560, 21, INK, False, 30)
        text(im, (28, 1470), '比較検証用・正式採用なし。幾何条件の成立と外観の合否を分けて記録。', 27, RED, True)
        outputs.append(save_figure(im, f"cards/{case['id']}.png"))
    dump(HERE / 'data/section-records.json', {'edition': EDITION, 'method': 'Original 12 cube edges intersected by exact plane', 'sections': SECTION_RECORDS})
    dump(HERE / 'data/figure-audit.json', {'edition': EDITION, 'figures': outputs, 'text_boxes': TEXT_LOG,
                                         'geometry_report_present': qa_file.exists()})
    return outputs

def audit_framing(cases):
    records = []
    for case in cases:
        for name, _, _ in VIEW_NAMES:
            path = HERE / 'renders' / f"{case['id']}__{name}.png"
            with Image.open(path) as im:
                box = im.getchannel('A').getbbox()
                assert box and box[0] > 0 and box[1] > 0 and box[2] < im.width and box[3] < im.height, (path, box)
                records.append({'id': case['id'], 'view': name, 'alpha_bbox_px': box,
                                'frame_size_px': list(im.size), 'unclipped': True,
                                'source_sha256': sha(path)})
    dump(HERE / 'data/render-framing-audit.json', {'edition': EDITION,
         'all_frames_unclipped': True, 'case_count': len(cases), 'view_count': len(records), 'frames': records})

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--resolution', type=int, default=600)
    parser.add_argument('--supersample', type=int, default=2)
    parser.add_argument('--ids', nargs='*')
    parser.add_argument('--compose-only', action='store_true')
    parser.add_argument('--render-only', action='store_true')
    args = parser.parse_args()
    cases = json.loads((HERE / 'data/cases.json').read_text())['cases']
    if args.ids: cases = [c for c in cases if c['id'] in args.ids]
    records = []
    if not args.compose_only:
        tasks = [(c, args.resolution, args.supersample) for c in cases]
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for record in pool.map(render_case, tasks):
                records.append(record)
                print(json.dumps({'rendered': record['id'], 'view_count': len(record['views'])}), flush=True)
                dump(HERE / 'data/render-manifest.json', {
                    'edition': EDITION, 'renderer_source': str(V04_RENDERER.relative_to(REPO)),
                    'renderer_sha256': sha(V04_RENDERER), 'lights': renderer.LIGHTS,
                    'material': renderer.CLAY_LINEAR.tolist(), 'ambient': renderer.AMBIENT,
                    'camera_center_u': [0, 18.3, -.1], 'span_u': 10.6, 'selected_names': SELECTED,
                    'method': 'Exact opaque cuboid ray/slab intersections; original solids and all six faces; no geometry modifications',
                    'models': records})
    if not args.render_only:
        figures = compose(cases)
        print(json.dumps({'figures': len(figures), 'case_count': len(cases)}), flush=True)
    audit_framing(cases)

if __name__ == '__main__': main()
