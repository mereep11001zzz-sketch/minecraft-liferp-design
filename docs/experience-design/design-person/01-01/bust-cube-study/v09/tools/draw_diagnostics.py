#!/usr/bin/env python3
"""Exact before/after diagnosis of the upper and lower circled cube edges.

Uses saved BBModel solids and frozen v08 drawing primitives. No photograph,
source model, old diagram, or appearance render is edited. Planar sections and
orthographic projections are labelled separately; absent sections are N/A.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import itertools
import json
import math

import numpy as np
from scipy.spatial import ConvexHull
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
FROZEN_DRAW = HERE.parent / 'v08/tools/draw_diagnostics.py'
spec = importlib.util.spec_from_file_location('v08_frozen_drawing', FROZEN_DRAW)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
G = B.G
OUT = HERE / 'figures/diagnostics'
INK, MUTED, TEAL, RED = B.INK, B.MUTED, B.TEAL, B.RED
UPPER = '#89519b'
LOWER_OK = '#188875'
GRID = '#e8edef'
STYLE = B.STYLE
RECORDS = []
W, H = 1800, 1100
X_COMMON = 1.5546936409448706


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def txt(d, xy, text, size=26, color=INK, bold=False, anchor=None):
    B.txt(d, xy, text, size, color, bold, anchor)


def wrap(d, xy, text, width, size=24, color=INK, bold=False):
    return B.wrap(d, xy, text, width, size, color, bold)


def edge(e, kind):
    lo, hi = np.array(e['from']), np.array(e['to'])
    yz = (hi[1], hi[2]) if kind == 'upper' else (lo[1], lo[2])
    pp = B.world(e, [[lo[0], *yz], [hi[0], *yz]])
    # Order always inner -> outer on each side.
    return pp if e['name'] == 'breast_R' else pp[::-1]


def edge_plane_point(e, kind, axis, coordinate):
    a, b = edge(e, kind)
    if abs(b[axis] - a[axis]) < 1e-12:
        return None
    t = (coordinate - a[axis]) / (b[axis] - a[axis])
    return a + t * (b - a) if -1e-9 <= t <= 1 + 1e-9 else None


def margins(points, chest):
    lo, hi = np.array(chest['from'], float), np.array(chest['to'], float)
    p = np.array(points, float)
    return {
        'x_minus': float((p[:, 0] - lo[0]).min()),
        'x_plus': float((hi[0] - p[:, 0]).min()),
        'bottom': float((p[:, 1] - lo[1]).min()),
        'top': float((hi[1] - p[:, 1]).min()),
        'front': float((p[:, 2] - lo[2]).min()),
        'back': float((hi[2] - p[:, 2]).min()),
    }


def case_record(case):
    es = case['elements']
    checks = {}
    for name in ['breast_R', 'breast_L']:
        u, q = edge(es[name], 'upper'), edge(es[name], 'lower')
        mu, mq = margins(u, es['chest']), margins(q, es['chest'])
        down = B.face(es[name], 'down')
        md = margins(down, es['chest'])
        vv = B.vertices(es[name])
        checks[name] = {
            'upper_up_south_edge_u': u.tolist(),
            'lower_down_north_edge_u': q.tolist(),
            'Qinner_u': q[0].tolist(),
            'Qouter_u': q[1].tolist(),
            'whole_local_down_face_vertices_u': down.tolist(),
            'whole_local_down_face_margins_u': md,
            'whole_local_down_face_inside': min(md.values()) >= -1e-8,
            'upper_edge_margins_u': mu,
            'lower_edge_margins_u': mq,
            'entire_upper_edge_inside': min(mu.values()) >= -1e-8,
            'entire_lower_edge_inside': min(mq.values()) >= -1e-8,
            'whole_cube_min_y_u': float(vv[:, 1].min()),
            'whole_cube_bottom_clearance_u': float(vv[:, 1].min() - es['chest']['from'][1]),
            'whole_cube_front_projection_u': float(es['chest']['from'][2] - vv[:, 2].min()),
            'whole_cube_back_clearance_u': float(es['chest']['to'][2] - vv[:, 2].max()),
        }
    return {'id': case['id'], 'source_path': case['path'], 'source_sha256': sha(REPO / case['path']), 'edges': checks}


def new_figure(title, subtitle):
    im = Image.new('RGBA', (W, H), 'white')
    d = ImageDraw.Draw(im)
    txt(d, (35, 14), title, 38, TEAL, True)
    wrap(d, (35, 72), subtitle, W - 70, 25, MUTED)
    return im


def panel_title(im, index, case):
    d = ImageDraw.Draw(im)
    x = 40 + index * 900
    txt(d, (x, 128), '修正前' if index == 0 else '修正後', 31, TEAL, True)
    txt(d, (x, 174), case['id'], 24, INK, True)


def save(im, name, record):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    im.convert('RGB').save(path, optimize=True)
    RECORDS.append({**record, 'figure': str(path.relative_to(HERE)), 'image_sha256': sha(path), 'pixel_size': [W, H]})


def circle(d, center, color, radius=11):
    x, y = center
    d.ellipse((x - radius, y - radius, x + radius, y + radius), fill='white', outline=color, width=4)


def side_axes(im, index):
    # Identical scale and limits for both panels and every side diagnostic.
    d = ImageDraw.Draw(im)
    left = 80 + index * 900
    scale = 76.
    xy = lambda y, z: (left + (2.0 - z) * scale, 248 + (22.3 - y) * scale)
    for y in np.arange(15.5, 22.31, .5):
        d.line([xy(y, 2.), xy(y, -3.5)], fill=GRID, width=1)
        if abs(y - round(y)) < 1e-7:
            txt(d, (left - 15, xy(y, 0)[1] - 14), f'{y:.0f}', 21, MUTED, anchor='ra')
    for z in range(-3, 3):
        d.line([xy(15.5, z), xy(22.3, z)], fill=GRID, width=1)
        txt(d, (xy(22.3, z)[0], 214), z, 21, MUTED, anchor='ma')
    txt(d, (left - 30, 226), 'Y', 22, MUTED, True)
    txt(d, (left + 105, 790), '右が前 (-Z) / 76 px = 1u', 23, MUTED)
    return xy


def hull2(points):
    pp = np.unique(np.round(np.asarray(points), 12), axis=0)
    return pp[ConvexHull(pp).vertices] if len(pp) >= 3 and np.linalg.matrix_rank(pp - pp.mean(0)) == 2 else pp


def side_comparison(cases, axis_coordinate=None):
    is_projection = axis_coordinate is None
    title = '下側の白丸 / 真横の投影で位置を対応付ける' if is_projection else f'下側の白丸 / 実際の側面断面 X={axis_coordinate:.6f}u'
    subtitle = ('X軸方向の投影。赤・緑は down/north 辺、紫は以前の白丸の up/south 辺。断面ではない。'
                if is_projection else '同じX平面で保存原本を切断。Pは上側辺、Qは下側辺との交点。切断面にない部位は描かない。')
    im = new_figure(title, subtitle)
    rows = []
    for index, case in enumerate(cases):
        panel_title(im, index, case)
        es = case['elements']
        xy = side_axes(im, index)
        polys = {}
        for name in ['abdomen', 'chest', 'breast_L', 'breast_R']:
            poly = hull2(B.vertices(es[name])[:, [1, 2]]) if is_projection else B.section(es[name], 0, axis_coordinate)
            polys[name] = poly.tolist()
            B.fill_poly(im, [xy(*p) for p in poly], *STYLE[name], alpha=165)
        d = ImageDraw.Draw(im)
        for name in ['chest', 'abdomen']:
            pp = [xy(*p) for p in polys[name]]
            if len(pp) >= 3:
                d.line(pp + [pp[0]], fill=STYLE[name][1], width=4)
        e = es['breast_R']
        points = {}
        qedge = edge(e, 'lower')
        qmargin = margins(qedge, es['chest'])
        qcolor = LOWER_OK if min(qmargin.values()) >= -1e-8 else RED
        for kind, color, label, note_y in [('upper', UPPER, 'P / 上側', 275), ('lower', qcolor, 'Q / 下側', 492)]:
            ee = edge(e, kind)
            if is_projection:
                pts = [xy(*p[[1, 2]]) for p in ee]
                d.line(pts, fill=color, width=7)
                for p in pts:
                    circle(d, p, color, 7)
                pick = ee[1]
                points[kind] = {'projection_of_edge_u': ee.tolist(), 'marked_outer_vertex_u': pick.tolist()}
            else:
                pick = edge_plane_point(e, kind, 0, axis_coordinate)
                points[kind] = None if pick is None else {'section_intersection_u': pick.tolist()}
                if pick is None:
                    continue
            pos = xy(*pick[[1, 2]])
            circle(d, pos, color)
            ax = 552 + index * 900
            d.line([pos, (ax - 8, note_y + 16)], fill=color, width=2)
            txt(d, (ax, note_y), label, 26, color, True)
            txt(d, (ax, note_y + 44), f'Y = {pick[1]:.6f}u', 24, color, True)
            if kind == 'lower':
                bottom = float(B.vertices(e)[:, 1].min() - es['chest']['from'][1])
                wrap(d, (ax, note_y + 90), f'箱全体の下端余裕\n{bottom:+.6f}u\n正：胸郭底より上\n負：胸郭下へ露出', 302, 23, color)
            else:
                mu = margins(ee, es['chest'])
                wrap(d, (ax, note_y + 90), f'辺全体の前余裕\n{mu["front"]:+.6f}u', 302, 23, UPPER)
        d = ImageDraw.Draw(im)
        yline = xy(18.2, -3.5)[1]
        B.dashed(d, (80 + index * 900, yline), (498 + index * 900, yline), '#257e96', 2, 8)
        txt(d, (65 + index * 900, 835), '胸郭底 Y=18.200000u（固定）', 25, TEAL, True)
        if not is_projection and not len(polys['abdomen']):
            wrap(d, (40 + index * 900, 880), 'このXは胴の外側。灰の胴断面は存在しない。中央断面だけで隠れる露出を、この外側断面で確認する。', 820, 25, MUTED)
        else:
            wrap(d, (40 + index * 900, 880), '胸郭・胴は同じ形と位置。前へのふくらみと、胴が奥へ引く輪郭は無地レンダーでも別に確認する。', 820, 25, MUTED)
        rows.append({**case_record(case), 'polygons_yz_u': polys, 'marked_points': points})
    txt(ImageDraw.Draw(im), (35, 1035), '青：胸郭 / 灰：胴 / 黄：バスト（埋没部も表示）。位置の対応図であり、透過した線を外観の露出とは扱わない。', 24, MUTED)
    name = 'lower-circle-side-projection.png' if is_projection else ('side-section-central.png' if abs(axis_coordinate - X_COMMON) < 1e-6 else 'side-section-outer.png')
    save(im, name, {'kind': 'orthographic side projection' if is_projection else 'exact planar section', 'axis': None if is_projection else 'X', 'coordinate_u': axis_coordinate,
                     'equal_scale': True, 'pixels_per_u': 76., 'viewport_yz_u': [[15.5, -3.5], [22.3, 2.]], 'cases': rows, 'xray_not_appearance': True})


def horizontal_comparison(cases, coordinate):
    is_lower = coordinate <= 18.2
    title = f'下側の白丸 / 水平断面 Y={coordinate:.2f}u' if is_lower else 'ハの字の保持 / 水平断面 Y=20.00u'
    im = new_figure(title, '同じ高さ・同じ縮尺の正確な断面。断面がない場合はN/Aとし、空隙0の測定へ置き換えない。')
    rows = []
    for index, case in enumerate(cases):
        panel_title(im, index, case)
        es = case['elements']
        d = ImageDraw.Draw(im)
        x0 = 450 + index * 900
        xy = lambda x, z: (x0 + x * 90, 255 + (z + 3.3) * 90)
        for x in range(-4, 5):
            d.line([xy(x, -3.3), xy(x, 2.)], fill=GRID, width=1)
            txt(d, (xy(x, -3.3)[0], 220), x, 21, MUTED, anchor='ma')
        for z in range(-3, 3):
            d.line([xy(-4., z), xy(4., z)], fill=GRID, width=1)
            txt(d, (x0 - 374, xy(0, z)[1] - 14), z, 21, MUTED, anchor='ra')
        txt(d, (x0 + 237, 180), '上が前 (-Z)', 23, MUTED)
        polys = {}
        for name in ['abdomen', 'chest', 'breast_L', 'breast_R']:
            poly = B.section(es[name], 1, coordinate)
            polys[name] = poly.tolist()
            B.fill_poly(im, [xy(*p) for p in poly], *STYLE[name], alpha=175)
        d = ImageDraw.Draw(im)
        for name in ['chest', 'abdomen']:
            pp = [xy(*p) for p in polys[name]]
            if len(pp) >= 3:
                d.line(pp + [pp[0]], fill=STYLE[name][1], width=4)
        has_bust = any(len(polys[n]) >= 3 for n in ['breast_R', 'breast_L'])
        if is_lower:
            note = 'この高さにバスト断面あり' if has_bust else 'この高さにバスト断面なし / N/A'
            color = RED if has_bust else LOWER_OK
            txt(d, (40 + index * 900, 772), note, 29, color, True)
            bottom = min(float(B.vertices(es[n])[:, 1].min()) for n in ['breast_R', 'breast_L'])
            txt(d, (40 + index * 900, 820), f'箱全体の下端 Y={bottom:.6f}u', 26, color, True)
            txt(d, (40 + index * 900, 865), f'胸郭底との差 {bottom - 18.2:+.6f}u', 26, color, True)
            wrap(d, (40 + index * 900, 916), 'この断面1枚だけで合格とはしない。全8頂点の最小Yと、上側・下側の辺全体の胸郭内包を併せて検査する。', 820, 25, MUTED)
        else:
            for name in ['breast_R', 'breast_L']:
                geom = G.geometry(es[name])
                c = geom['center'][[0, 2]]
                v = -geom['r'][:, 2][[0, 2]]
                v /= np.linalg.norm(v)
                B.arrow(d, xy(*c), xy(*(c + .65 * v)), '#8b5b24', 3)
            txt(d, (40 + index * 900, 782), '一辺2.80u / 開き8°を左右鏡対称に保持', 28, TEAL, True)
            wrap(d, (40 + index * 900, 845), '中央奥の胸郭と、左右のハの字を確認。矢印はnorth先端面の法線の水平成分。黄の埋没部は外観の見える面ではない。', 820, 25, MUTED)
        rows.append({**case_record(case), 'polygons_xz_u': polys, 'bust_section_present': has_bust, 'absence_is_not_zero_air_gap': not has_bust})
    txt(ImageDraw.Draw(im), (35, 1035), '青：胸郭 / 灰：胴 / 黄：バスト。両パネルとも90 px = 1u。胸郭・胴の断面形状は固定。', 24, MUTED)
    suffix = str(coordinate).replace('.', '_')
    save(im, f'horizontal-section-y{suffix}.png', {'kind': 'exact planar section', 'axis': 'Y', 'coordinate_u': coordinate,
          'equal_scale': True, 'pixels_per_u': 90., 'viewport_xz_u': [[-4., -3.3], [4., 2.]], 'cases': rows, 'xray_not_appearance': True})


def lower_corner_closeup(cases):
    """A cropped exact cut makes the positive 0.020957u margin visible."""
    im = new_figure('下側Qの拡大 / 胸郭底との正の余裕を同じ縮尺で読む',
                    '実際の側面断面 X=2.750000u。両軸・両パネルとも530 px = 1u。Qはdown/north辺と切断面の交点。')
    scale, top = 530., 300.
    ymin, ymax, zmin, zmax = 17.95, 18.40, -.30, 1.15
    rows = []
    for index, case in enumerate(cases):
        panel_title(im, index, case)
        es = case['elements']
        left = 90 + index * 900
        xy = lambda y, z: (left + (zmax - z) * scale, top + (ymax - y) * scale)
        d = ImageDraw.Draw(im)
        for y in [18., 18.1, 18.2, 18.3, 18.4]:
            d.line([xy(y, zmax), xy(y, zmin)], fill=GRID, width=1)
            txt(d, (left - 12, xy(y, 0)[1] - 14), f'{y:.2f}', 20, MUTED, anchor='ra')
        for z in [1.1, .9, .7, .5, .3, .1, -.1, -.3]:
            d.line([xy(ymin, z), xy(ymax, z)], fill=GRID, width=1)
            txt(d, (xy(ymax, z)[0], top - 38), f'{z:.1f}', 20, MUTED, anchor='ma')
        txt(d, (left - 43, top - 41), 'Y', 22, MUTED, True)
        txt(d, (left + 500, 221), '右が前 (-Z)', 23, MUTED)
        # Clip the image only. The recorded sections retain the original full solids.
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        polys = {}
        for name in ['abdomen', 'chest', 'breast_L', 'breast_R']:
            poly = B.section(es[name], 0, 2.75)
            polys[name] = poly.tolist()
            B.fill_poly(layer, [xy(*p) for p in poly], *STYLE[name], alpha=110 if name == 'chest' else 150, width=2)
        assert not polys['abdomen'], 'The outer cut must not include abdomen.'
        crop_box = (left, int(top), math.ceil(left + (zmax - zmin) * scale), math.ceil(top + (ymax - ymin) * scale))
        im.alpha_composite(layer.crop(crop_box), dest=crop_box[:2])
        d = ImageDraw.Draw(im)
        d.rectangle(crop_box, outline='#bdcbd0', width=1)
        bottom = float(es['chest']['from'][1])
        d.line([xy(bottom, zmax), xy(bottom, zmin)], fill=TEAL, width=3)
        q = edge_plane_point(es['breast_R'], 'lower', 0, 2.75)
        delta = float(q[1] - bottom)
        color = LOWER_OK if delta >= 0 else RED
        qx, qy = xy(*q[[1, 2]])
        by = xy(bottom, q[2])[1]
        # Small solid marker leaves the after point visibly above the bottom line.
        d.ellipse((qx - 3, qy - 3, qx + 3, qy + 3), fill=color)
        dx = qx + 52
        d.line([(qx + 6, qy), (dx + 5, qy)], fill=color, width=1)
        d.line([(dx, qy), (dx, by)], fill=color, width=2)
        d.line([(dx - 6, qy), (dx + 6, qy)], fill=color, width=2)
        d.line([(dx - 6, by), (dx + 6, by)], fill=color, width=2)
        txt(d, (qx - 27, qy - 39), 'Q', 25, color, True)
        textx = 40 + index * 900
        txt(d, (textx, 574), '胸郭底 Y=18.200000u（青の実線・固定）', 25, TEAL, True)
        txt(d, (textx, 626), f'Q：Y={q[1]:.9f}u / Z={q[2]:.9f}u', 24, color, True)
        txt(d, (textx, 679), f'胸郭底との余裕 {delta:+.9f}u', 32, color, True)
        txt(d, (textx, 735), f'図上の距離 {abs(delta) * scale:.2f}px / 点の半径3px', 25, color)
        wrap(d, (textx, 795), '修正後のQは底線の上にあり、底辺には揃っていない。' if delta > 0 else '修正前のQは胸郭の下に露出。このXには胴がないため、胴で隠れない。', 820, 27, color, True)
        rows.append({**case_record(case), 'polygons_yz_u': polys,
                     'marked_Q_xyz_u': q.tolist(), 'bottom_clearance_u': delta,
                     'displayed_clearance_px': abs(delta) * scale,
                     'marker_radius_px': 3, 'abdomen_section_present': False})
    wrap(ImageDraw.Draw(im), (35, 929),
         '表示範囲をY17.95–18.40 / Z−0.30–1.15uへ切り取った拡大図。胸郭・箱は上枠の先にも続く。'
         '切り取り線は形状の境界ではなく、胸郭や胴の形状変更を示さない。青：胸郭 / 黄：箱（埋没部を含む）。',
         W - 70, 25, MUTED)
    save(im, 'lower-corner-closeup.png', {'kind': 'exact planar section, clipped closeup', 'axis': 'X', 'coordinate_u': 2.75,
         'equal_scale': True, 'pixels_per_u': scale, 'viewport_yz_u': [[ymin, zmin], [ymax, zmax]],
         'viewport_is_clipped_not_geometry_boundary': True, 'cases': rows, 'xray_not_appearance': True})


def spatial_edges(cases):
    im = new_figure('上下2本の辺と下面 / 胸郭内かを3Dで同時に照合する', '紫＝上側A–B。下側Qinner–Qouterとlocal down面は、赤＝内包不成立、緑＝胸郭内。破線の胸郭は固定。')
    cam = np.array([.72, .38, -1.])
    cam /= np.linalg.norm(cam)
    right = np.cross([0., 1., 0.], cam)
    right /= np.linalg.norm(right)
    up = np.cross(cam, right)
    center = np.array([1.1, 20., 0.])
    rows = []
    for index, case in enumerate(cases):
        panel_title(im, index, case)
        es = case['elements']
        d = ImageDraw.Draw(im)
        xy = lambda p: tuple(np.array([420 + index * 900, 480]) + 91 * np.array([(np.asarray(p) - center) @ right, -(np.asarray(p) - center) @ up]))
        vv = B.vertices(es['chest'])
        for i, p in enumerate(vv):
            for j in range(i + 1, 8):
                if i ^ j in [1, 2, 4]:
                    B.dashed(d, xy(p), xy(vv[j]), '#78a8b9', 2, 9)
        e = es['breast_R']
        cr = case_record(case)
        checks = cr['edges']['breast_R']
        ff = [(float(B.face(e, n).mean(0) @ cam), n, B.face(e, n)) for n in ['north', 'south', 'up', 'down', 'east', 'west']]
        for _, n, pp in sorted(ff):
            if n == 'down':
                fill, outline = ('#b8ded2', LOWER_OK) if checks['whole_local_down_face_inside'] else ('#eec1ba', RED)
                B.fill_poly(im, [xy(p) for p in pp], fill, outline, 195, 4)
            else:
                B.fill_poly(im, [xy(p) for p in pp], '#eacb95', '#ad7b35', 102, 2)
        d = ImageDraw.Draw(im)
        for i, p in enumerate(vv):
            for j in range(i + 1, 8):
                if i ^ j in [1, 2, 4]:
                    B.dashed(d, xy(p), xy(vv[j]), '#78a8b9', 2, 9)
        for kind, label_a, label_b in [('upper', 'A', 'B'), ('lower', 'Qinner', 'Qouter')]:
            ee = edge(e, kind)
            inside = checks['entire_' + kind + '_edge_inside']
            color = UPPER if kind == 'upper' else (LOWER_OK if inside else RED)
            pp = [xy(p) for p in ee]
            d.line(pp, fill=color, width=8)
            for lab, p in zip([label_a, label_b], pp):
                circle(d, p, color, 9)
                txt(d, (p[0] + 10, p[1] - 38), lab, 24, color, True)
        textx = 40 + index * 900
        color = LOWER_OK if checks['entire_lower_edge_inside'] else RED
        txt(d, (textx, 755), '上側A–B：胸郭内' if checks['entire_upper_edge_inside'] else '上側A–B：胸郭外', 29, UPPER, True)
        txt(d, (textx, 802), '下側Qinner–Qouter：胸郭内' if checks['entire_lower_edge_inside'] else '下側Qinner–Qouter：胸郭下へ露出', 28, color, True)
        txt(d, (textx, 851), f'下側辺の底余裕 {checks["lower_edge_margins_u"]["bottom"]:+.6f}u', 26, color, True)
        txt(d, (textx, 897), f'箱全体の背面余裕 {checks["whole_cube_back_clearance_u"]:+.6f}u', 26, TEAL, True)
        wrap(d, (textx, 944), 'local down面の4隅が胸郭内なら面全体も内側。辺の両端・下面4隅・箱の全8頂点を左右それぞれ照合する。', 820, 24, MUTED)
        rows.append(cr)
    save(im, 'upper-lower-edges-3d.png', {'kind': 'X-ray orthographic 3D projection', 'cases': rows,
        'projection': {'camera_direction': cam.tolist(), 'right': right.tolist(), 'up': up.tolist(), 'center_u': center.tolist(), 'pixels_per_u': 91.}, 'equal_scale': True, 'xray_not_appearance': True})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--before', type=Path, default=HERE.parent / 'v08/models/D-standard-v06.bbmodel')
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--closeup-only', action='store_true', help='Preserve the existing seven PNGs and append/update only the closeup record.')
    args = parser.parse_args()
    cases = []
    for path in [args.before, args.after]:
        path = path.resolve()
        model = json.loads(path.read_text())
        cases.append({'id': path.stem, 'path': str(path.relative_to(REPO)), 'elements': {e['name']: e for e in model['elements']}})
    # Keep source supports completely fixed, including their full serialized data.
    for name in ['chest', 'abdomen']:
        assert cases[0]['elements'][name] == cases[1]['elements'][name], name
    if args.closeup_only:
        prior = json.loads((HERE / 'data/section-records.json').read_text())
        expected = {c['id']: sha(REPO / c['path']) for c in cases}
        for row in prior['records']:
            for case in row['cases']:
                assert expected[case['id']] == case['source_sha256'], 'Existing diagnostic source differs.'
        RECORDS.extend(row for row in prior['records'] if row['figure'] != 'figures/diagnostics/lower-corner-closeup.png')
    else:
        side_comparison(cases)
        side_comparison(cases, X_COMMON)
        side_comparison(cases, 2.75)
        horizontal_comparison(cases, 18.1)
        horizontal_comparison(cases, 18.2)
        horizontal_comparison(cases, 20.)
        spatial_edges(cases)
    lower_corner_closeup(cases)
    (HERE / 'data').mkdir(parents=True, exist_ok=True)
    report = {'method': 'Exact saved-solid twelve-edge plane intersections; all endpoint/whole-cube extrema, no photograph measurement.',
              'coordinate_system': '+Y up, -Z front; 1 block = 1m = 16u',
              'inherited_geometry_and_draw_source': {'path': str(FROZEN_DRAW.relative_to(REPO)), 'sha256': sha(FROZEN_DRAW)},
              'same_scale_before_after': True, 'figure_count': len(RECORDS), 'records': RECORDS}
    (HERE / 'data/section-records.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'figures': len(RECORDS), 'output': str(OUT), 'source_cases': [c['id'] for c in cases]}))


if __name__ == '__main__':
    main()
