#!/usr/bin/env python3
"""Compose one exact R5/cube comparison, without changing either saved model.

Optional six-view render:
  python tools/compose_comparison.py --renders /path/to/raw-renders --render
Recompose from existing raw renders:
  python tools/compose_comparison.py --renders /path/to/raw-renders

The existing BODY-R5 Blender renderer supplies the three appearance views.
The fourth view is a plane/face intersection, retaining mesh triangle corners.
Only this study's two jobs are rendered; the body catalog and PDF are untouched.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

STUDY = Path(__file__).resolve().parents[1]
BASE = STUDY.parent.parent
REPO = next(p for p in STUDY.parents if (p / '.git').exists())
SOURCE = BASE / 'body-r5/models/F-bust-small__measurement.bbmodel'
CANDIDATE = STUDY / 'models/F-small-cube__measurement.bbmodel'
RENDERER = BASE / 'body-r5/tools/render_models.py'
FONT = Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
BOLD = Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
BG = '#f2f5f7'
INK = '#172b38'
MUTED = '#526670'
TEAL = '#236879'
AMBER = '#a25e20'
BLUE = (54, 140, 165)
ORANGE = (221, 143, 65)
X_PLANE = 1.4


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def font(size, bold=False):
    return ImageFont.truetype(str(BOLD if bold and BOLD.exists() else FONT), size)


def text(draw, xy, content, size=28, fill=INK, bold=False, **kw):
    draw.text(xy, content, font=font(size, bold), fill=fill, **kw)


def center_text(draw, x, y, content, size=28, fill=INK, bold=False):
    f = font(size, bold)
    w = draw.textlength(content, font=f)
    draw.text((x - w / 2, y), content, font=f, fill=fill)


def rotation(values):
    x, y, z = map(math.radians, values)
    rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return rz @ ry @ rx


def points_faces(element):
    """Apply the same flat-source Rz @ Ry @ Rx as the verified renderer."""
    origin = np.asarray(element.get('origin', [0, 0, 0]), dtype=float)
    r = rotation(element.get('rotation', [0, 0, 0]))
    if element.get('type') == 'mesh':
        keys = list(element['vertices'])
        index = {k: i for i, k in enumerate(keys)}
        points = np.asarray(list(element['vertices'].values()), dtype=float) @ r.T + origin
        faces = [[index[k] for k in face['vertices']] for face in element['faces'].values()]
    else:
        a, b, c = element['from']
        d, e, f = element['to']
        raw = np.asarray([(a, b, c), (d, b, c), (d, e, c), (a, e, c),
                          (a, b, f), (d, b, f), (d, e, f), (a, e, f)], dtype=float)
        points = (raw - origin) @ r.T + origin
        faces = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 4, 7, 3],
                 [1, 2, 6, 5], [0, 1, 5, 4], [3, 7, 6, 2]]
    return points, faces


def exact_section(element, x=X_PLANE):
    """Stitch true face/plane segments; do not replace a mesh by its hull."""
    points, faces = points_faces(element)
    segments = []
    for face in faces:
        hits = []
        for i, j in zip(face, face[1:] + face[:1]):
            a, b = points[i], points[j]
            da, db = a[0] - x, b[0] - x
            if abs(da) < 1e-9:
                hits.append(tuple(np.round(a[1:], 10)))
            if da * db < -1e-18:
                hits.append(tuple(np.round((a + (b - a) * (-da / (db - da)))[1:], 10)))
        hits = list(dict.fromkeys(hits))
        if not hits:
            continue
        if len(hits) != 2:
            raise ValueError(f'Non-transversal section: {element["name"]}: {hits}')
        segments.append(tuple(hits))
    if not segments:
        return []
    neighbors = {}
    for a, b in segments:
        neighbors.setdefault(a, []).append(b)
        neighbors.setdefault(b, []).append(a)
    if any(len(v) != 2 for v in neighbors.values()):
        raise ValueError(f'Section is not a closed simple polygon: {element["name"]}')
    start = min(neighbors)
    ordered = [start]
    previous = None
    current = start
    while True:
        choices = neighbors[current]
        following = choices[0] if choices[0] != previous else choices[1]
        if following == start:
            break
        if following in ordered:
            raise ValueError('Multiple section loops')
        ordered.append(following)
        previous, current = current, following
    if len(ordered) != len(neighbors):
        raise ValueError('Disconnected section')
    return [list(p) for p in ordered]


def dashed(draw, a, b, fill, width=1, step=9):
    ax, ay = a
    bx, by = b
    length = math.hypot(bx - ax, by - ay)
    if length == 0:
        return
    for k in range(0, int(length), step * 2):
        t0, t1 = k / length, min((k + step) / length, 1)
        draw.line((ax + (bx - ax) * t0, ay + (by - ay) * t0,
                   ax + (bx - ax) * t1, ay + (by - ay) * t1), fill=fill, width=width)


def arrow(draw, a, b, fill=INK, width=2, head=7, both=False):
    draw.line((*a, *b), fill=fill, width=width)
    def end(p, q):
        angle = math.atan2(q[1] - p[1], q[0] - p[0])
        wings = [(q[0] - head * math.cos(angle + d), q[1] - head * math.sin(angle + d)) for d in (-.5, .5)]
        draw.line((*wings[0], *q, *wings[1]), fill=fill, width=width)
    end(a, b)
    if both:
        end(b, a)


def label_box(draw, xy, lines, size=22, fill=INK, padding=7):
    f = font(size)
    line_height = size + 7
    width = max(draw.textlength(line, font=f) for line in lines)
    x, y = xy
    draw.rounded_rectangle((x - padding, y - padding, x + width + padding,
                            y + line_height * len(lines) + padding - 3), 5, fill='white')
    for i, line in enumerate(lines):
        draw.text((x, y + i * line_height), line, font=f, fill=fill)


def section_panel(path, candidate=False):
    data = read(path)
    if data.get('groups'):
        raise ValueError('Only the verified flat model is supported')
    elements = {e['name']: e for e in data['elements']}
    polys = {name: exact_section(elements[name]) for name in ('chest', 'abdomen', 'breast_R')}
    # Equal scale on both axes. Front (-Z) is image-right, matching the side view.
    ppu, origin_x, origin_y, base_y = 75.0, 350.0, 640.0, 15.6
    def xy(y, z):
        return origin_x - z * ppu, origin_y - (y - base_y) * ppu
    im = Image.new('RGBA', (720, 720), BG)
    dr = ImageDraw.Draw(im)
    for y in range(16, 24):
        yy = xy(y, 0)[1]
        if 66 < yy < 650:
            dr.line((70, yy, 650, yy), fill='#dce4e8', width=1)
            text(dr, (22, yy - 13), str(y), size=20, fill=MUTED)
    for z in range(-3, 4):
        xx = xy(0, z)[0]
        dr.line((xx, 66, xx, 650), fill='#e2e8eb', width=1)
    dr.line((70, 66, 70, 650), fill='#92a5af', width=1)
    text(dr, (18, 25), 'Y (u)', size=22, fill=MUTED)
    center_text(dr, 365, 12, 'X=1.40u の実断面', size=27, bold=True)

    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    for name, rgb, alpha, outline in [('abdomen', (157, 171, 182), 90, '#7d919b'),
                                      ('chest', BLUE, 90, '#358396'),
                                      ('breast_R', ORANGE, 140, '#a5682c')]:
        polygon = [xy(*p) for p in polys[name]]
        if not polygon:
            continue
        dl.polygon(polygon, fill=(*rgb, alpha))
    im = Image.alpha_composite(im, layer)
    dr = ImageDraw.Draw(im)
    for name, color in [('abdomen', '#7d919b'), ('chest', '#358396'), ('breast_R', '#a5682c')]:
        polygon = [xy(*p) for p in polys[name]]
        if polygon:
            dr.line(polygon + [polygon[0]], fill=color, width=3)
    chest = elements['chest']
    front, rear = chest['from'][2], chest['to'][2]
    for z in (front, rear):
        dashed(dr, (xy(0, z)[0], 65), (xy(0, z)[0], 650), '#5795a6', width=2)
    label_box(dr, (139, 60), ['背面 +1.60u'], size=21, fill=TEAL)
    label_box(dr, (430, 60), ['前面 −1.60u'], size=21, fill=TEAL)
    ridge = min(polys['breast_R'], key=lambda p: p[1])
    rp = xy(*ridge)
    dr.ellipse((rp[0] - 5, rp[1] - 5, rp[0] + 5, rp[1] + 5), fill=AMBER)
    # The common protrusion dimension is measured from the chest's front plane.
    dim_y = 22.55
    a, b = xy(dim_y, front), xy(dim_y, -2.24)
    arrow(dr, a, b, TEAL, both=True)
    center_text(dr, (a[0] + b[0]) / 2, a[1] - 32, '0.64u', size=23, fill=TEAL, bold=True)
    if candidate:
        pts, _ = points_faces(elements['breast_R'])
        lo = pts[int(np.argmin(pts[:, 1]))]
        back = pts[int(np.argmax(pts[:, 2]))]
        low_pt, back_pt = xy(lo[1], lo[2]), xy(back[1], back[2])
        dr.line((*rp, 593, rp[1], 593, 270), fill=AMBER, width=2)
        label_box(dr, (507, 278), ['最前辺', 'Y20.6200', 'Z−2.2400'], size=20, fill=AMBER)
        dr.line((*low_pt, 485, 465, 485, 490), fill=AMBER, width=2)
        label_box(dr, (415, 500), ['最下点 Y18.3018u', '下端まで 0.1018u'], size=21, fill=AMBER)
        dr.line((*back_pt, 190, 440, 190, 468), fill=AMBER, width=2)
        label_box(dr, (90, 478), ['最後端 Z+0.6994u', '背面まで 0.9006u'], size=21, fill=AMBER)
    else:
        dr.line((*rp, 595, rp[1], 595, 320), fill=AMBER, width=2)
        label_box(dr, (510, 330), ['最前辺', 'Z−2.2400'], size=21, fill=AMBER)
        label_box(dr, (122, 508), ['メッシュの実際の切断線', '面の分割による折れも保持'], size=22, fill=MUTED)
    # Section legend and direction are separate from the appearance views.
    dr.rounded_rectangle((103, 657, 127, 681), 3, fill=(*BLUE, 255))
    text(dr, (138, 650), '胸郭', size=23, fill=TEAL)
    dr.rounded_rectangle((235, 657, 259, 681), 3, fill=(*ORANGE, 255))
    text(dr, (270, 650), '胸', size=23, fill=AMBER)
    text(dr, (405, 650), '前方（−Z）→', size=23, fill=MUTED)
    text(dr, (103, 687), '塗りの重なり = 胸郭内への入り込み', size=21, fill=MUTED)
    return im, {'plane_x_u': X_PLANE, 'polygons_yz_u': polys,
                'method': 'Actual saved face/plane intersection segments stitched in adjacency order; no convex-hull simplification',
                'pixels_per_u': ppu, 'origin_x_px': origin_x, 'origin_y_px': origin_y,
                'base_y_u': base_y, 'foremost_section_point_yz_u': ridge}


def render_jobs():
    views = [{'name': name, 'direction': direction, 'center': [0, 19.2, -.3],
              'span': 8., 'width': 720, 'height': 720,
              'selected_names': ['chest', 'abdomen', 'neck', 'breast_R', 'breast_L']}
             for name, direction in [('front', [0, 0, -1]), ('side', [1, 0, 0]), ('oblique', [.65, .12, -1])]]
    return {'edition': 'P01-01-BUST-CUBE-STUDY-v01', 'jobs': [
        {'id': id_, 'pose': 'measurement', 'model_path': str(path.relative_to(REPO)), 'views': views}
        for id_, path in [('R5-reference', SOURCE), ('small-cube-study', CANDIDATE)]]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--renders', type=Path, required=True)
    ap.add_argument('--render', action='store_true')
    args = ap.parse_args()
    args.renders = args.renders.resolve()
    for p in (SOURCE, CANDIDATE, RENDERER, FONT):
        if not p.exists():
            raise FileNotFoundError(p)
    (STUDY / 'data').mkdir(parents=True, exist_ok=True)
    (STUDY / 'figures').mkdir(parents=True, exist_ok=True)
    job_path = STUDY / 'data/render-jobs.json'
    job_path.write_text(json.dumps(render_jobs(), ensure_ascii=False, indent=2) + '\n')
    if args.render:
        subprocess.run(['blender', '-b', '--python', str(RENDERER), '--', '--input', str(job_path),
                        '--output', str(args.renders), '--samples', '32', '--threads', '8', '--resume'],
                       cwd=REPO, check=True)
    raw_manifest = read(args.renders / 'render-manifest.json')
    by_id = {row['id']: row for row in raw_manifest['models']}
    rows = [('R5-reference', SOURCE, False), ('small-cube-study', CANDIDATE, True)]
    for id_, source, _ in rows:
        if by_id[id_]['source_sha256'] != sha(source):
            raise ValueError('Rendered model hash mismatch: ' + id_)
        for view in ('front', 'side', 'oblique'):
            rec = by_id[id_]['views'][view]
            if rec['image_sha256'] != sha(args.renders / rec['image']):
                raise ValueError('Raw image hash mismatch')
    # A square 720px image occupies each unadorned appearance cell.
    w, h = 3280, 2070
    canvas = Image.new('RGBA', (w, h), '#ffffff')
    dr = ImageDraw.Draw(canvas)
    text(dr, (48, 28), 'LifeRP 01-01  |  小さめバスト・立方体の比較 01', size=56, bold=True)
    text(dr, (48, 105), '同じ出幅で、立方体の付け根だけを胸郭へ収めた', size=42, fill=TEAL, bold=True)
    text(dr, (48, 168), '女性の標準胸郭／小さめ／測定直立　・　出幅は両方 0.64u　・　各方向は同じカメラ・縮尺・照明', size=28, fill=MUTED)
    col_x = [48 + i * 802 for i in range(4)]
    titles = [('正面', '最前辺の向きと横幅'), ('真横', '上面・下面と胸郭への戻り'),
              ('斜め', '横・下のつながりと別パーツ感'), ('断面', '付け根の重なりと背面の余裕')]
    for x, (title, subtitle) in zip(col_x, titles):
        center_text(dr, x + 389, 224, title, size=36, bold=True)
        center_text(dr, x + 389, 272, subtitle, size=26, fill=MUTED)
    row_top = [370, 1180]
    labels = [('比較元｜BODY-R5', '左右のメッシュ　／　最前辺は外側へ +15°　／　Z = −2.24u'),
              ('試作｜立方体 01', '2.40u の立方体 × 左右1個　／　X軸 −15°　／　最前辺は水平・Y = 20.62u')]
    records = []
    for (id_, path, is_candidate), top, (label, detail) in zip(rows, row_top, labels):
        accent = TEAL if is_candidate else '#5d6872'
        dr.rounded_rectangle((48, top - 58, 3232, top - 8), 8, fill='#edf4f6' if is_candidate else '#eef1f3')
        text(dr, (66, top - 58), label, size=32, fill=accent, bold=True)
        text(dr, (495, top - 55), detail, size=29, fill=INK)
        for x in col_x:
            dr.rounded_rectangle((x, top, x + 778, top + 720), 14, fill=BG)
        for column, view in enumerate(('front', 'side', 'oblique')):
            rec = by_id[id_]['views'][view]
            raw = Image.open(args.renders / rec['image']).convert('RGBA')
            if raw.size != (720, 720):
                raise ValueError('Unexpected raw render dimensions')
            canvas.alpha_composite(raw, (col_x[column] + 29, top))
        section, section_record = section_panel(path, is_candidate)
        canvas.alpha_composite(section, (col_x[3] + 29, top))
        records.append({'id': id_, 'source': str(path.relative_to(REPO)), 'source_sha256': sha(path),
                        'appearance': by_id[id_], 'section': section_record})
    dr = ImageDraw.Draw(canvas)
    text(dr, (48, 1931), '表示：首・胸郭・胸・腹部の拡大。頭・腕は図だけ省略、腹部下端は一部画面外。編集原本は全身を保持。断面のみ色分け。', size=27, fill=MUTED)
    text(dr, (48, 1974), '寸法は成立。正面・斜めでは四角い平面と別パーツ感が残るため、輪郭はレビュー待ち。', size=28, fill=INK, bold=True)
    text(dr, (48, 2017), '断面の補足：試作の最下点には胸郭前面より 0.0188u 前に出る短い辺端が残る。寸法の成立と輪郭の採否は別に判断。', size=26, fill=MUTED)
    dest = STUDY / 'figures/R5-vs-small-cube.png'
    canvas.convert('RGB').save(dest, optimize=True)
    manifest = {'edition': 'P01-01-BUST-CUBE-STUDY-v01', 'source_commit': '7d661358c497f54c7fb5433826ce6929d6701178',
                'figure': str(dest.relative_to(STUDY)), 'figure_sha256': sha(dest), 'figure_size_px': [w, h],
                'composition_script_sha256': sha(__file__), 'renderer': raw_manifest['renderer'],
                'light_rig': raw_manifest['light_rig'], 'world_strength': raw_manifest['world_strength'],
                'font_file': str(FONT), 'font_sha256': sha(FONT), 'comparison': records,
                'appearance_policy': 'Exact saved surfaces, same embedded plain material, no outlines, no bevel, no smoothing, no added chest geometry',
                'display_omissions': 'Head and limbs omitted in the diagram only; lower abdomen at/below frame edge is an intentional partial-body crop. Source model retains every body element.',
                'visual_judgment': 'Not adopted. Broad lower planar face remains; appearance requires user review.'}
    (STUDY / 'data/render-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'figure': str(dest), 'sha256': sha(dest), 'size_px': [w, h],
                      'models': 2, 'appearance_views': 6, 'section_views': 2}, ensure_ascii=False))


if __name__ == '__main__':
    main()
