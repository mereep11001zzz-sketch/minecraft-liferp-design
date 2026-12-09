#!/usr/bin/env python3
"""Add measured eye references to saved 01-01 contact illustrations.

Reads the preserved posed meshes; does not regenerate body, pose, or texture
originals. These are external dimension-comparison renders, not Blockbench or
Minecraft captures. Run from any directory: python tools/annotate_contacts.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from model_build import ROOT, FONT, box, project, render
from model_contact import SEAT, chair, dot_and_line

EYE_COLOR = (142, 88, 166)
BG = (240, 242, 237)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path):
    return json.loads(path.read_text())


def measured_eye(candidate, original, posed):
    """Use the head's saved translation to transform its standing landmark."""
    head0 = np.asarray(next(p for p in original['parts'] if p['name'] == 'head')['vertices'], float)
    head1 = np.asarray(next(p for p in posed['parts'] if p['name'] == 'head')['vertices'], float)
    delta = head1 - head0
    translation = delta.mean(axis=0)
    deviation = float(np.max(np.abs(delta - translation)))
    if deviation > 1e-7:
        raise ValueError('Head is not a pure translation; update the landmark transform explicitly')
    eye0 = np.asarray(candidate['anchors_u']['eye'], float)
    eye = np.round(eye0 + translation, 8)
    return {
        'eye_u': eye.tolist(),
        'eye_height_u': float(eye[1]),
        'eye_height_m': float(eye[1] / 16.0),
        'standing_eye_u': eye0.tolist(),
        'saved_head_translation_u': np.round(translation, 8).tolist(),
        'head_translation_max_deviation_u': deviation,
        'derivation': 'eye_u = candidates.anchors_u.eye + mean(saved posed head vertices - saved standing head vertices); all head vertices must have the same translation',
    }


def add_eye_reference(im, cam, measurement, view):
    eye = measurement['eye_u']
    # Horizontal lines belong to the same world-space Y plane as the marker.
    endpoint = [-8.5, eye[1], eye[2]] if view == 'front' else [eye[0], eye[1], -14.0]
    dot_and_line(im, cam, [(eye, EYE_COLOR)], [([eye, endpoint], EYE_COLOR)])
    q = project([eye], cam)[0]
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype(FONT, 20)
    metres = f"{measurement['eye_height_m']:.6f}".rstrip('0').rstrip('.')
    label = f'目線 {metres} m'
    bbox = draw.textbbox((0, 0), label, font=font)
    width, height = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = min(im.width - width - 20, int(q[0]) + (90 if view == 'front' else 24))
    y = max(16, int(q[1]) - height - 15)
    draw.rectangle((x - 5, y - 4, x + width + 5, y + height + 4), fill=BG)
    draw.text((x, y - bbox[1]), label, font=font, fill=EYE_COLOR)
    return im


def main():
    candidates = {c['id']: c for c in load(ROOT / 'candidates.json')['all_candidates']}
    contact = load(ROOT / 'contact-metrics.json')
    protected = [ROOT / 'candidates.json', ROOT / 'contact-metrics.json', ROOT / 'cameras.json', ROOT / 'geometry-checks.json']
    protected += sorted((ROOT / 'models').glob('*')) + sorted((ROOT / 'textures').glob('*'))
    protected = [p for p in protected if p.is_file()]
    before = {str(p.relative_to(ROOT)): sha256(p) for p in protected}
    comparisons = []
    files = []

    for row in contact['comparisons']:
        cid = row['id']
        original = load(ROOT / f'models/{cid}.json')
        p = original['parameters_u']
        atlas = Image.open(ROOT / f'textures/{cid}-texture.png')
        result = {'id': cid}
        for kind in ('seat', 'handle'):
            posed_path = ROOT / f'models/{cid}-{kind}-pose.json'
            if not posed_path.exists():
                continue
            posed = load(posed_path)
            if posed['source_geometry_sha256'] != original['geometry_sha256']:
                raise ValueError(f'{cid} {kind}: source geometry differs')
            m = row[kind]
            eye = measured_eye(candidates[cid], original, posed)
            eye['source_posed_model'] = str(posed_path.relative_to(ROOT))
            eye['source_posed_model_sha256'] = sha256(posed_path)
            eye['source_geometry_sha256'] = original['geometry_sha256']
            eye['figures'] = []

            if kind == 'seat':
                if posed['fixture'] != SEAT or posed['fixture'] != contact['chair_fixture']:
                    raise ValueError('Saved chair fixture differs from its rendering helper')
                fixture = posed['fixture']
                scene = posed['parts'] + chair()
                for view in ('side', 'front'):
                    cam = contact['cameras'][view]
                    im = render(scene, atlas, cam, False)
                    sole = [p['hip_span'] / 2, m['sole_y_u'], m['knee_z_u'] - .7]
                    points = [([p['hip_span'] / 2, fixture['top_y'], fixture['hip_z'] - .5], (46, 144, 112)), (sole, (214, 113, 43))]
                    floor = [[-10, 0, 0], [10, 0, 0]] if view == 'front' else [[0, 0, 8], [0, 0, -14]]
                    lines = [(floor, (141, 156, 147))]
                    if view == 'side':
                        lines.append(([sole, [sole[0], 0, sole[2]]], (214, 113, 43)))
                    dot_and_line(im, cam, points, lines)
                    add_eye_reference(im, cam, eye, view)
                    filename = f'figures/{cid}-seat-{view}.png'
                    im.save(ROOT / filename)
                    eye['figures'].append(filename)
                    files.append(filename)
            else:
                fixture = posed['fixture']
                if fixture != contact['handle_fixture']:
                    raise ValueError('Saved handle fixture differs from contact metrics')
                target = np.array(fixture['center'], float)
                half = np.array([fixture['width'], fixture['height'], fixture['depth']]) / 2
                handle = box('handle', (target - half).tolist(), (target + half).tolist())
                handle['color'] = [218, 134, 60]
                frame = box('handle support', [-6, 0, -12], [6, 28, -11])
                frame['color'] = [194, 190, 172]
                cam = contact['cameras']['side']
                im = render(posed['parts'] + [frame, handle], atlas, cam, False)
                points = [(m['shoulder_u'], (46, 144, 112)), (m['target_u'], (218, 134, 60)), (m['fingertip_bound_u'], (61, 103, 157))]
                lines = [([[0, 0, 8], [0, 0, -14]], (141, 156, 147)), ([m['fingertip_bound_u'], m['target_u']], (218, 134, 60))]
                dot_and_line(im, cam, points, lines)
                add_eye_reference(im, cam, eye, 'side')
                filename = f'figures/{cid}-handle-side.png'
                im.save(ROOT / filename)
                eye['figures'].append(filename)
                files.append(filename)
            result[kind] = eye
        comparisons.append(result)

    after = {str(p.relative_to(ROOT)): sha256(p) for p in protected}
    if before != after:
        raise RuntimeError('Protected original changed during annotation')
    if len(files) != 13 or len(set(files)) != 13:
        raise RuntimeError(f'Expected exactly 13 contact illustrations, received {len(files)}')
    output = {
        'schema': 'liferp-person-01-01-contact-eye-v1',
        'status': 'External dimension-comparison render / Blockbench未確認 / Minecraft未確認 / 未採用',
        'unit': '16 u = 1 m; eye heights measured above floor Y=0',
        'eye_marker_rgb': list(EYE_COLOR),
        'eye_line_meaning': 'Horizontal reference at the proposed eye landmark; not an adopted in-game camera or visibility test',
        'measurement_method': 'Transfer the standing eye landmark by the exact translation of the preserved posed head; body and pose originals remain unchanged',
        'comparisons': comparisons,
        'output_figure_count': len(files),
        'output_figures': {name: sha256(ROOT / name) for name in files},
        'protected_original_count': len(before),
        'protected_originals_sha256': before,
        'protected_originals_unchanged': before == after,
        'limitations': ['目線は比較用の提案点。一人称カメラ・視野・遮蔽の採用ではない。', '座る・掴む動作、関節可動域、接触成立は未確認。'],
    }
    (ROOT / 'contact-eye-metrics.json').write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'figure_count': len(files), 'protected_originals_unchanged': before == after, 'comparisons': [{'id': c['id'], **{k: c[k]['eye_height_m'] for k in ('seat', 'handle') if k in c}} for c in comparisons]}, ensure_ascii=False))


if __name__ == '__main__':
    main()
