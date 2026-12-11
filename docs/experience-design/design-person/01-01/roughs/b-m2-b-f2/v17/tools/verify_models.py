#!/usr/bin/env python3
"""Independent v17 saved-file geometry, contact, UV, and PNG inspection.

No generator imports. Reads six female candidates and immutable male/female v16
sources. Joint checks transform every saved box by Rz @ Ry @ Rx and evaluate
coplanarity, contact footprints, and all nondegenerate OBB separating axes.
"""
from __future__ import annotations

import base64
import copy
import csv
import hashlib
import io
import itertools
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np
from PIL import Image

V = Path(__file__).resolve().parents[1]
BASE = V.parent / 'v16'
REPO = next(p for p in V.parents if (p / '.git').exists())
SOURCE_COMMIT = 'b42f7be1ed75e7387c18abb28658470c83c97e14'
POSES = ('open', 'relaxed_down')
VARIANTS = ('plain', 'checker', 'lines')
FACES = ('north', 'east', 'south', 'west', 'up', 'down')
TOL = 1e-8
NUM_TOL = 2e-9
EXPECTED_UVS = {
    'arm_R_lower': {'east': [35, 64, 37, 68], 'west': [41, 64, 43, 68],
                    'up': [40, 63, 38, 61], 'down': [43, 61, 41, 63]},
    'arm_L_lower': {'east': [1, 73, 3, 77], 'west': [7, 73, 9, 77],
                    'up': [6, 72, 4, 70], 'down': [9, 70, 7, 72]},
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def close(a, b, tol=NUM_TOL):
    return math.isclose(float(a), float(b), rel_tol=0, abs_tol=tol)


def dims(e):
    return [round(float(b - a), 12) for a, b in zip(e['from'], e['to'])]


def centre(e):
    return (np.array(e['from']) + np.array(e['to'])) / 2


def face_size(e, face):
    w, h, d = dims(e)
    return {'north': [w, h], 'south': [w, h], 'east': [d, h],
            'west': [d, h], 'up': [w, d], 'down': [w, d]}[face]


def differences(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        return [row for key in sorted(set(a) | set(b)) for row in
                differences(a.get(key), b.get(key), path + '/' + str(key))]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [row for i, (x, y) in enumerate(zip(a, b)) for row in differences(x, y, path + '/' + str(i))]
    if a == b:
        return []
    if path.endswith('/source'):
        return [{'path': path, 'before_string_sha256': sha(str(a).encode()), 'after_string_sha256': sha(str(b).encode())}]
    return [{'path': path, 'before': a, 'after': b}]


def rotation(e):
    x, y, z = np.radians(e['rotation'])
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @
            np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @
            np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def transform(e, point):
    origin = np.array(e['origin'])
    return origin + rotation(e) @ (np.array(point) - origin)


def vertices(e):
    return np.array([transform(e, p) for p in itertools.product(*zip(e['from'], e['to']))])


def face_vertices(e, axis, value):
    endpoints = [[e['from'][i], e['to'][i]] if i != axis else [value] for i in range(3)]
    return np.array([transform(e, p) for p in itertools.product(*endpoints)])


def sat_gap(a, b):
    av, bv, ar, br = vertices(a), vertices(b), rotation(a), rotation(b)
    axes = [ar[:, i] for i in range(3)] + [br[:, i] for i in range(3)]
    axes += [np.cross(ar[:, i], br[:, j]) for i in range(3) for j in range(3)]
    gaps = []
    for axis in axes:
        norm = np.linalg.norm(axis)
        if norm < 1e-8:
            continue
        axis = axis / norm
        ap, bp = av @ axis, bv @ axis
        gaps.append(float(max(bp.min() - ap.max(), ap.min() - bp.max())))
    return max(gaps), len(gaps)


def contacts(elements, side):
    upper, lower, palm = [elements[f'{kind}_{side}_{part}'] for kind, part in
                          [('arm', 'upper'), ('arm', 'lower'), ('hand', 'palm')]]
    basis = rotation(lower)
    out = []
    for name, a, b, af, bf in [
        ('elbow', upper, lower, face_vertices(upper, 1, upper['from'][1]), face_vertices(lower, 1, lower['to'][1])),
        ('wrist', lower, palm, face_vertices(lower, 1, lower['from'][1]),
         face_vertices(palm, 0, palm['from'][0] if side == 'R' else palm['to'][0])),
    ]:
        overlaps = []
        alignment_errors = []
        for axis in (0, 2):
            ap, bp = af @ basis[:, axis], bf @ basis[:, axis]
            overlaps.append(max(0., float(min(ap.max(), bp.max()) - max(ap.min(), bp.min()))))
            for values in [ap, bp]:
                alignment_errors.append(max(min(abs(v - values.min()), abs(v - values.max())) for v in values))
        an, bn = af @ basis[:, 1], bf @ basis[:, 1]
        gap, axes_count = sat_gap(a, b)
        out.append({'joint': name, 'side': side,
                    'plane_center_gap_u': float(abs(an.mean() - bn.mean())),
                    'face_planarity_error_u': float(max(np.ptp(an), np.ptp(bn))),
                    'in_plane_alignment_error_u': float(max(alignment_errors)),
                    'center_distance_u': float(np.linalg.norm(af.mean(axis=0) - bf.mean(axis=0))),
                    'contact_width_u': overlaps[0], 'contact_depth_u': overlaps[1],
                    'contact_area_u2': overlaps[0] * overlaps[1],
                    'max_sat_separation_u': gap, 'sat_axes_evaluated': axes_count,
                    'nominal_gap_u_at_tolerance': 0 if max(abs(gap), abs(an.mean() - bn.mean())) < TOL else gap})
    return out


def uv_report(model, active_texture_index):
    rectangles, errors = [], []
    for e in model['elements']:
        for face in FACES:
            f = e['faces'][face]; u = f['uv']
            rect = [min(u[0], u[2]), min(u[1], u[3]), max(u[0], u[2]), max(u[1], u[3])]
            if not all(isinstance(x, (int, float)) and float(x).is_integer() for x in u):
                errors.append([e['name'], face, 'noninteger'])
            if not (0 <= rect[0] < rect[2] <= 48 and 0 <= rect[1] < rect[3] <= 96):
                errors.append([e['name'], face, 'empty or out of bounds'])
            if f.get('rotation', 0) != 0 or f['texture'] != active_texture_index or e.get('box_uv', False):
                errors.append([e['name'], face, 'mapping metadata'])
            rectangles.append((e['name'], face, *rect))
    minimum = float('inf')
    for i, a in enumerate(rectangles):
        for b in rectangles[i + 1:]:
            gap_x = max(a[2] - b[4], b[2] - a[4], 0)
            gap_y = max(a[3] - b[5], b[3] - a[5], 0)
            gap = max(gap_x, gap_y)
            minimum = min(minimum, gap)
            if gap < 1:
                errors.append([a[:2], b[:2], 'overlap or less than 1px gutter'])
    return {'faces': len(rectangles), 'face_pairs': len(rectangles) * (len(rectangles) - 1) // 2,
            'minimum_axis_separation_px': minimum, 'errors': errors}


def rect_pixels(uv):
    return {(x, y) for x in range(min(uv[0], uv[2]), max(uv[0], uv[2]))
            for y in range(min(uv[1], uv[3]), max(uv[1], uv[3]))}


def main():
    checks, models, male_sources, source_cache = [], [], [], {}
    def check(name, passed, model=None, detail=None):
        row = {'check': name, 'passed': bool(passed)}
        if model is not None: row['model'] = model
        if detail is not None: row['detail'] = detail
        checks.append(row)

    def source_matches_commit(path):
        key = str(path)
        if key not in source_cache:
            committed = subprocess.check_output(['git', 'show', f'{SOURCE_COMMIT}:{path.relative_to(REPO)}'], cwd=REPO)
            data = path.read_bytes()
            source_cache[key] = {'path': str(path.relative_to(REPO)), 'sha256': sha(data), 'git_blob': blob(data),
                                 'matches_fixed_commit': committed == data}
        return source_cache[key]

    candidates = sorted((V / 'models').glob('*.bbmodel'))
    check('exactly_six_female_models_no_male_copies', len(candidates) == 6 and all('B-F2' in p.name for p in candidates))
    check('exactly_three_female_pngs', len(list((V / 'textures').glob('*.png'))) == 3 and
          all('B-F2' in p.name for p in (V / 'textures').glob('*.png')))
    ref_open = json.loads((BASE / 'models/LifeRP_B-M2_open_plain_v16.bbmodel').read_text())
    ref_elements = {e['name']: e for e in ref_open['elements']}
    fw, fd = Fraction(2), Fraction(2)
    male_upper = dims(ref_elements['arm_R_upper'])
    male_lower = dims(ref_elements['arm_R_lower'])
    width_ratio = Fraction(str(male_lower[0])) / Fraction(str(male_upper[0]))
    depth_ratio = Fraction(str(male_lower[2])) / Fraction(str(male_upper[2]))
    width, depth = float(fw * width_ratio), float(fd * depth_ratio)
    check('measured_male_reference_ratios', width_ratio == Fraction(20, 21) and depth_ratio == Fraction(19, 21),
          detail={'width_fraction': str(width_ratio), 'depth_fraction': str(depth_ratio)})
    for pose in POSES:
        for variant in VARIANTS:
            p = BASE / 'models' / f'LifeRP_B-M2_{pose}_{variant}_v16.bbmodel'
            evidence = source_matches_commit(p)
            check('male_reference_exactly_matches_source_commit', evidence['matches_fixed_commit'], p.name)
            male_sources.append(evidence)
            d = json.loads(p.read_bytes()); elements = {e['name']: e for e in d['elements']}
            for side in ('R', 'L'):
                up, low = dims(elements[f'arm_{side}_upper']), dims(elements[f'arm_{side}_lower'])
                check('male_cross_sections_identical_in_every_source', up[0] == up[2] == 2.1 and low[0] == 2 and low[2] == 1.9, p.name)
    for variant in VARIANTS:
        p = BASE / 'textures' / f'B-M2-{variant}-48x96.png'
        check('male_texture_reference_exactly_matches_source_commit', source_matches_commit(p)['matches_fixed_commit'], p.name)

    unique_changed, unique_physical = set(), set()
    stored = {}
    for pose in POSES:
        for variant_index, variant in enumerate(VARIANTS):
            name = f'LifeRP_B-F2_{pose}_{variant}_v17.bbmodel'
            old_file, new_file = BASE / 'models' / name.replace('_v17.', '_v16.'), V / 'models' / name
            old_bytes, new_bytes = old_file.read_bytes(), new_file.read_bytes()
            before, after = json.loads(old_bytes), json.loads(new_bytes)
            old_elements = {e['name']: e for e in before['elements']}
            elements = {e['name']: e for e in after['elements']}
            evidence = source_matches_commit(old_file)
            check('female_source_exactly_matches_fixed_commit', evidence['matches_fixed_commit'], name)
            expected = copy.deepcopy(before)
            expected['name'] = before['name'].replace('v16', 'v17')
            expected['model_identifier'] = before['model_identifier'].replace('v16', 'v17')
            for e in expected['elements']:
                if e['name'] in EXPECTED_UVS:
                    c = centre(old_elements[e['name']])
                    for axis, extent in [(0, width), (2, depth)]:
                        e['from'][axis], e['to'][axis] = round(float(c[axis] - extent / 2), 12), round(float(c[axis] + extent / 2), 12)
                    for face, uv in EXPECTED_UVS[e['name']].items():
                        e['faces'][face]['uv'] = uv
            for old_texture, texture in zip(expected['textures'], after['textures']):
                old_texture['source'] = texture['source']
            unexpected = differences(expected, after)
            check('only_authorized_json_fields_changed', not unexpected, name, unexpected)
            check('element_order_names_and_uuids_preserved',
                  [(e['name'], e['uuid']) for e in before['elements']] == [(e['name'], e['uuid']) for e in after['elements']], name)
            check('all_27_other_element_records_preserved',
                  all(e == old_elements[n] for n, e in elements.items() if n not in EXPECTED_UVS) and len(elements) == 29, name)
            check('groups_outliner_animations_preserved', all(before[k] == after[k] for k in ['groups', 'outliner', 'animations']), name)
            check('face_8x8_frame_and_v16_abdomen_preserved',
                  elements['head']['faces']['north']['uv'] == [8, 8, 16, 16] and
                  elements['head'] == old_elements['head'] and elements['abdomen'] == old_elements['abdomen'] and close(dims(elements['abdomen'])[2], 2.0), name)
            check('atlas_resolution_preserved', before['resolution'] == after['resolution'] == {'width': 48, 'height': 96}, name)
            actual_changes = differences(before, after)
            geom_changes = [r for r in actual_changes if '/elements/' in r['path'] and ('/from/' in r['path'] or '/to/' in r['path'])]
            check('exactly_eight_geometry_coordinates_changed', len(geom_changes) == 8, name)
            contacts_before, contacts_after = [], []
            side_metrics = []
            for side in ('R', 'L'):
                e, old = elements[f'arm_{side}_lower'], old_elements[f'arm_{side}_lower']
                up, palm = elements[f'arm_{side}_upper'], elements[f'hand_{side}_palm']
                d, up_d, palm_d = dims(e), dims(up), dims(palm)
                check('female_upper_reference_remains_2x2_' + side, up_d[0] == 2 and up_d[2] == 2, name)
                check('lower_cross_sections_follow_exact_male_ratios_' + side,
                      close(d[0] / up_d[0], float(width_ratio)) and close(d[2] / up_d[2], float(depth_ratio)), name)
                check('lower_length_center_pivot_rotation_preserved_' + side,
                      close(d[1], 4) and np.allclose(centre(e), centre(old), rtol=0, atol=1e-11) and
                      e['origin'] == old['origin'] and e['rotation'] == old['rotation'] and
                      e['from'][1] == old['from'][1] and e['to'][1] == old['to'][1], name)
                metrics = {'side': side, 'before_dimensions_u': dims(old), 'after_dimensions_u': d,
                           'center_local_u': list(centre(e)), 'width_ratio': d[0] / up_d[0], 'depth_ratio': d[2] / up_d[2],
                           'elbow_steps_each_side_u': [(up_d[0] - d[0]) / 2, (up_d[2] - d[2]) / 2],
                           'wrist_steps_each_side_u': [(d[0] - palm_d[1]) / 2, (d[2] - palm_d[2]) / 2]}
                check('elbow_steps_' + side, all(close(a, b) for a, b in zip(metrics['elbow_steps_each_side_u'], [1/21, 2/21])), name)
                check('fixed_palm_wrist_steps_' + side,
                      all(close(a, b) for a, b in zip(metrics['wrist_steps_each_side_u'], [.1773809523809524, .1797619047619047])), name)
                side_metrics.append(metrics)
                cb, ca = contacts(old_elements, side), contacts(elements, side)
                contacts_before.extend(cb); contacts_after.extend(ca)
                for stage, values in [('before', cb), ('after', ca)]:
                    for row in values:
                        check(stage + '_coplanar_positive_contact_no_sat_gap_' + side + '_' + row['joint'],
                              row['plane_center_gap_u'] < TOL and row['face_planarity_error_u'] < TOL and
                              row['in_plane_alignment_error_u'] < TOL and row['contact_width_u'] > 0 and row['contact_depth_u'] > 0 and
                              abs(row['max_sat_separation_u']) < TOL, name, row)
                check('candidate_contact_areas_' + side,
                      close(ca[0]['contact_area_u2'], width * depth) and close(ca[1]['contact_area_u2'], 1.55 * 1.45), name)
            changed_faces = []
            for n, e in elements.items():
                for face in FACES:
                    if e['faces'][face]['uv'] != old_elements[n]['faces'][face]['uv']:
                        changed_faces.append({'element': n, 'face': face, 'before': old_elements[n]['faces'][face]['uv'], 'after': e['faces'][face]['uv']})
                        unique_changed.add(('B-F2', n, face))
                    if not all(close(a, b) for a, b in zip(face_size(e, face), face_size(old_elements[n], face))):
                        unique_physical.add(('B-F2', n, face))
            check('exactly_eight_uv_faces_changed', len(changed_faces) == 8, name)
            check('uv_orientations_and_min_corner_preserved', all(
                  [(a < b) for a, b in zip(r['before'][:2], r['before'][2:])] == [(a < b) for a, b in zip(r['after'][:2], r['after'][2:])] and
                  [min(r['before'][0], r['before'][2]), min(r['before'][1], r['before'][3])] ==
                  [min(r['after'][0], r['after'][2]), min(r['after'][1], r['after'][3])] for r in changed_faces), name)
            uv = uv_report(after, variant_index)
            check('integer_positive_uvs_in_bounds_disjoint_with_1px_gutters', not uv['errors'], name, uv)
            textures = []
            for ti, variant_name in enumerate(VARIANTS):
                texture, old_texture = after['textures'][ti], before['textures'][ti]
                data = base64.b64decode(texture['source'].split(',', 1)[1], validate=True)
                old_data = base64.b64decode(old_texture['source'].split(',', 1)[1], validate=True)
                im = Image.open(io.BytesIO(data)); im.load()
                file_data = (V / 'textures' / f'B-F2-{variant_name}-48x96.png').read_bytes()
                check('embedded_png_matches_external_and_valid_' + variant_name,
                      im.format == 'PNG' and im.size == (48, 96) and data == file_data, name)
                check('texture_metadata_unchanged_' + variant_name,
                      {k:v for k,v in texture.items() if k != 'source'} == {k:v for k,v in old_texture.items() if k != 'source'}, name)
                textures.append({'variant': variant_name, 'before_sha256': sha(old_data), 'after_sha256': sha(data)})
            models.append({'model': name, 'pose': pose, 'variant': variant,
                           'source_sha256': sha(old_bytes), 'source_git_blob': blob(old_bytes),
                           'candidate_sha256': sha(new_bytes), 'candidate_git_blob': blob(new_bytes),
                           'side_metrics': side_metrics, 'before_contacts': contacts_before, 'after_contacts': contacts_after,
                           'changed_uv_faces': changed_faces, 'textures': textures, 'all_actual_leaf_changes': actual_changes})
            stored[(pose, variant)] = (before, after)
    check('eight_unique_uv_faces_and_twelve_physical_faces', len(unique_changed) == 8 and len(unique_physical) == 12)

    before, after = stored[('open', 'plain')]
    old_elements, elements = ({e['name']: e for e in d['elements']} for d in [before, after])
    new_pixels = {}
    for name, faces in EXPECTED_UVS.items():
        for face, uv in faces.items():
            old_uv = old_elements[name]['faces'][face]['uv']
            for pixel in rect_pixels(uv) - rect_pixels(old_uv):
                new_pixels[pixel] = (name, face, old_uv)
    check('exactly_24_new_uv_pixels', len(new_pixels) == 24)
    texture_checks = []
    for variant in VARIANTS:
        filename = f'B-F2-{variant}-48x96.png'
        old_file, new_file = BASE / 'textures' / filename, V / 'textures' / filename
        old, new = Image.open(old_file).convert('RGBA'), Image.open(new_file).convert('RGBA')
        changed = {(x,y) for y in range(96) for x in range(48) if old.getpixel((x,y)) != new.getpixel((x,y))}
        check('texture_source_exactly_matches_fixed_commit_' + variant, source_matches_commit(old_file)['matches_fixed_commit'])
        check('only_24_new_pixels_change_' + variant, changed == set(new_pixels), detail={'changed_count': len(changed)})
        check('all_24_pixels_previously_transparent_now_opaque_' + variant,
              all(old.getpixel(p)[3] == 0 and new.getpixel(p)[3] == 255 for p in new_pixels))
        expected_errors = []
        for pixel, (name, face, old_uv) in new_pixels.items():
            x,y = pixel
            neighbor = (x-1,y) if face in ('east','west') else (x,y-1)
            if variant == 'plain': expected = (160,160,160,255)
            elif variant == 'checker':
                adjacent = old.getpixel(neighbor)
                expected = (80,80,80,255) if adjacent == (224,224,224,255) else (224,224,224,255)
                if adjacent not in [(224,224,224,255),(80,80,80,255)]:
                    expected_errors.append({'pixel':pixel,'issue':'unexpected old checker color'})
            else:
                expected = old.getpixel(neighbor) if face in ('east','west') else (216,216,216,255)
            if new.getpixel(pixel) != expected:
                expected_errors.append({'pixel':pixel,'expected':expected,'actual':new.getpixel(pixel)})
        check('new_pixels_continue_existing_diagnostic_' + variant, not expected_errors, detail=expected_errors)
        texture_checks.append({'variant':variant,'changed_pixel_count':len(changed),'changed_pixels':sorted(changed),'before_sha256':sha(old_file.read_bytes()),'after_sha256':sha(new_file.read_bytes())})

    ledger = json.loads((V / 'uv-faces.json').read_text())
    changed_ledger = json.loads((V / 'uv-changed-faces.json').read_text())
    physical_ledger = json.loads((V / 'uv-physical-changed-faces.json').read_text())
    check('ledger_has_336_unique_faces', len(ledger) == 336 and len({(r['code'],r['element'],r['face']) for r in ledger}) == 336)
    check('ledger_changed_faces_match_saved_uvs', {(r['code'],r['element'],r['face']) for r in changed_ledger} == unique_changed)
    check('ledger_physical_faces_match_saved_dimensions', {(r['code'],r['element'],r['face']) for r in physical_ledger} == unique_physical)
    all_elements = {'B-M2':ref_elements,'B-F2':elements}
    old_all_elements = {'B-M2':ref_elements,'B-F2':old_elements}
    ledger_errors = []
    for row in ledger:
        e = all_elements[row['code']][row['element']]; old = old_all_elements[row['code']][row['element']]
        face = row['face']; uv = e['faces'][face]['uv']; expected = face_size(e,face)
        px = [abs(uv[2]-uv[0]),abs(uv[3]-uv[1])]
        if row['uv'] != uv or not close(row['width_u'],expected[0]) or not close(row['height_u'],expected[1]) or [row['width_px'],row['height_px']] != px:
            ledger_errors.append({'code':row['code'],'element':row['element'],'face':face,'issue':'geometry/UV mismatch'})
        if not all(close(a,b) for a,b in zip(row['u_per_px'],[expected[i]/px[i] for i in (0,1)])):
            ledger_errors.append({'code':row['code'],'element':row['element'],'face':face,'issue':'density mismatch'})
        physical_changed = not all(close(a,b) for a,b in zip(expected,face_size(old,face)))
        if row['physical_dimensions_changed'] != physical_changed or row['uv_preserved_from_v16'] != (uv == old['faces'][face]['uv']):
            ledger_errors.append({'code':row['code'],'element':row['element'],'face':face,'issue':'change flags mismatch'})
    check('all_ledger_measurements_and_flags_match_saved_models', not ledger_errors, detail=ledger_errors)
    for name, rows in [('uv-faces',ledger),('uv-changed-faces',changed_ledger),('uv-physical-changed-faces',physical_ledger)]:
        with (V / (name+'.csv')).open(newline='') as f: csv_rows=list(csv.DictReader(f))
        expected_by_key={(r['code'],r['element'],r['face']):r for r in rows}
        errors=[]
        if len(csv_rows)!=len(rows): errors.append({'issue':'row count'})
        for row in csv_rows:
            key=(row['code'],row['element'],row['face']); expected=expected_by_key.get(key)
            if expected is None: errors.append({'key':key,'issue':'unexpected row'}); continue
            for field in ['width_u','height_u','width_px','height_px']:
                if not close(float(row[field]),expected[field]):errors.append({'key':key,'field':field})
            if all(k in row for k in ['u0','v0','u1','v1']) and [float(row[k]) for k in ['u0','v0','u1','v1']] != expected['uv']:
                errors.append({'key':key,'issue':'UV mismatch'})
        check(name+'_csv_matches_json', not errors, detail=errors)

    failures = [c for c in checks if not c['passed']]
    result = {'edition':'v17','source_commit':SOURCE_COMMIT,
              'method':'Independent inspection of saved JSON/PNG files, fixed git objects, UV ledgers and rotated box contacts; no generator imports.',
              'scope':'Six female model variants; six unchanged male v16 reference models; static model geometry only.',
              'tolerance_u':TOL,'measurement_comparison_tolerance':NUM_TOL,
              'model_count':len(models),'male_reference_model_count':len(male_sources),'unique_geometry_pose_count':2,
              'unique_sex_face_count':336,'unique_changed_uv_face_count':len(unique_changed),'unique_physical_changed_face_count':len(unique_physical),
              'check_count':len(checks),'passed_count':len(checks)-len(failures),'failure_count':len(failures),'all_checks_passed':not failures,
              'measured_reference':{'male_upper_width_depth_u':[male_upper[0],male_upper[2]],'male_lower_width_depth_u':[male_lower[0],male_lower[2]],
                                    'width_ratio_fraction':str(width_ratio),'depth_ratio_fraction':str(depth_ratio),
                                    'female_target_width_fraction':str(fw*width_ratio),'female_target_depth_fraction':str(fd*depth_ratio),
                                    'female_target_width_depth_u':[width,depth]},
              'models':models,'male_sources':male_sources,'source_files':list(source_cache.values()),'texture_checks':texture_checks,
              'checks':checks,'failures':failures,
              'limitations':['Static contacts only; movement not evaluated.',
                             'Existing approximately 1e-10u pose-coordinate rounding remains and is reported, not silently corrected.',
                             'Blockbench GUI import and Minecraft runtime not executed.',
                             'Checker parity across UV cuts is not claimed continuous.']}
    target=V/'proof/numeric-audit.json';target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['model_count','male_reference_model_count','check_count','passed_count','failure_count','unique_changed_uv_face_count','unique_physical_changed_face_count']},ensure_ascii=False))
    if failures:
        print(json.dumps(failures,ensure_ascii=False,indent=2))
        raise SystemExit(1)


if __name__ == '__main__':
    main()
