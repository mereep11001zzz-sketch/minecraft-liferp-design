#!/usr/bin/env python3
"""Independently inspect saved v16 models against immutable v15 inputs.

This script does not import the generator or trust its measurements. It reads
the 12 delivered JSON files, their explicit UVs, and embedded PNG bytes afresh.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import io
import json
import math
from pathlib import Path

from PIL import Image

V = Path(__file__).resolve().parents[1]
BASE = V.parent / 'v15'
SOURCE_COMMIT = 'a50db0b7861843d8cea28abb2317787bfb6942ed'
CODES = ('B-M2', 'B-F2')
POSES = ('open', 'relaxed_down')
VARIANTS = ('plain', 'checker', 'lines')
FACES = ('north', 'east', 'south', 'west', 'up', 'down')
TARGETS = {
    'B-M2': {'width': 5.3, 'height': 3.2, 'depth': 2.2, 'pelvis_depth': 2.4, 'count': 27},
    'B-F2': {'width': 4.9, 'height': 3.0, 'depth': 2.0, 'pelvis_depth': 2.2, 'count': 29},
}
EXPECTED_UVS = {
    'east': [14, 46, 16, 49],
    'west': [24, 46, 26, 49],
    'up': [23, 44, 18, 42],
    'down': [29, 42, 24, 44],
}
TOL = 1e-9


def digest(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def dimensions(element):
    return [round(b - a, 10) for a, b in zip(element['from'], element['to'])]


def close(a, b):
    return math.isclose(a, b, rel_tol=0, abs_tol=TOL)


def differences(a, b, path=''):
    """Return leaf-level changes, retaining exact old/new values."""
    if type(a) is not type(b):
        # Int/float representations with equal numeric values are not edits.
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and a == b:
            return []
        return [{'path': path, 'before': a, 'after': b}]
    if isinstance(a, dict):
        out = []
        for key in sorted(set(a) | set(b)):
            p = path + '/' + str(key)
            if key not in a or key not in b:
                out.append({'path': p, 'before': a.get(key), 'after': b.get(key)})
            else:
                out.extend(differences(a[key], b[key], p))
        return out
    if isinstance(a, list):
        if len(a) != len(b):
            return [{'path': path, 'before': a, 'after': b}]
        return [item for i, (x, y) in enumerate(zip(a, b)) for item in differences(x, y, path + '/' + str(i))]
    return [] if a == b else [{'path': path, 'before': a, 'after': b}]


def joint_measurements(model):
    elements = {e['name']: e for e in model['elements']}
    out = []
    for lower_name, upper_name in [('abdomen', 'chest'), ('pelvis', 'abdomen')]:
        lower, upper = elements[lower_name], elements[upper_name]
        assert lower['rotation'] == [0, 0, 0] and upper['rotation'] == [0, 0, 0]
        overlap = [max(0.0, min(lower['to'][axis], upper['to'][axis]) -
                       max(lower['from'][axis], upper['from'][axis])) for axis in (0, 2)]
        out.append({
            'joint': lower_name + '_to_' + upper_name,
            'lower_top_y_u': lower['to'][1],
            'upper_bottom_y_u': upper['from'][1],
            'vertical_gap_u': round(upper['from'][1] - lower['to'][1], 10),
            'contact_width_x_u': round(overlap[0], 10),
            'contact_depth_z_u': round(overlap[1], 10),
            'contact_area_u2': round(overlap[0] * overlap[1], 10),
            'axis_aligned_static_boxes': True,
        })
    return out


def check_uvs(model, variant_index):
    rectangles, errors = [], []
    for e in model['elements']:
        if e.get('box_uv', False):
            errors.append({'element': e['name'], 'issue': 'box_uv enabled'})
        for face in FACES:
            data = e['faces'][face]
            uv = data['uv']
            if len(uv) != 4 or any(not isinstance(x, (int, float)) or not float(x).is_integer() for x in uv):
                errors.append({'element': e['name'], 'face': face, 'issue': 'noninteger UV'})
            if data.get('rotation', 0) != 0 or data['texture'] != variant_index:
                errors.append({'element': e['name'], 'face': face, 'issue': 'rotation or texture mismatch'})
            x0, y0, x1, y1 = min(uv[0], uv[2]), min(uv[1], uv[3]), max(uv[0], uv[2]), max(uv[1], uv[3])
            if not (0 <= x0 < x1 <= 48 and 0 <= y0 < y1 <= 96):
                errors.append({'element': e['name'], 'face': face, 'issue': 'out of bounds or empty UV'})
            rectangles.append((e['name'], face, x0, y0, x1, y1))
    minimum_gap = float('inf')
    for i, a in enumerate(rectangles):
        for b in rectangles[i + 1:]:
            overlap_x = min(a[4], b[4]) - max(a[2], b[2])
            overlap_y = min(a[5], b[5]) - max(a[3], b[3])
            if overlap_x > 0 and overlap_y > 0:
                errors.append({'faces': [a[:2], b[:2]], 'issue': 'UV overlap'})
            gap_x = max(a[2] - b[4], b[2] - a[4], 0)
            gap_y = max(a[3] - b[5], b[3] - a[5], 0)
            gap = max(gap_x, gap_y)
            minimum_gap = min(minimum_gap, gap)
            if gap < 1:
                errors.append({'faces': [a[:2], b[:2]], 'issue': 'less than one pixel separation'})
    return {'face_count': len(rectangles), 'pair_count': len(rectangles) * (len(rectangles) - 1) // 2,
            'minimum_axis_separation_px': minimum_gap, 'errors': errors}


def main():
    checks, rows = [], []
    def check(name, passed, model=None, detail=None):
        entry = {'check': name, 'passed': bool(passed)}
        if model is not None:
            entry['model'] = model
        if detail is not None:
            entry['detail'] = detail
        checks.append(entry)

    model_files = sorted((V / 'models').glob('*.bbmodel'))
    check('exactly_twelve_editable_model_files', len(model_files) == 12, detail=len(model_files))
    unique_uv_changes = {}
    for code in CODES:
        target = TARGETS[code]
        for pose in POSES:
            for variant_index, variant in enumerate(VARIANTS):
                file = f'LifeRP_{code}_{pose}_{variant}_v16.bbmodel'
                old_file = BASE / 'models' / file.replace('_v16.', '_v15.')
                new_file = V / 'models' / file
                old_bytes, new_bytes = old_file.read_bytes(), new_file.read_bytes()
                before, after = json.loads(old_bytes), json.loads(new_bytes)
                old_elements = {e['name']: e for e in before['elements']}
                elements = {e['name']: e for e in after['elements']}
                old_abdomen, abdomen, pelvis = old_elements['abdomen'], elements['abdomen'], elements['pelvis']
                expected = copy.deepcopy(before)
                expected['name'] = after['name']
                expected['model_identifier'] = after['model_identifier']
                expected_abdomen = next(e for e in expected['elements'] if e['name'] == 'abdomen')
                expected_abdomen['from'][2] = -target['depth'] / 2
                expected_abdomen['to'][2] = target['depth'] / 2
                for face, uv in EXPECTED_UVS.items():
                    expected_abdomen['faces'][face]['uv'] = uv
                unexpected = differences(expected, after)
                check('only_authorized_model_fields_changed', not unexpected, file, unexpected)
                check('top_level_keys_preserved', set(before) == set(after), file)
                check('edition_metadata_identifies_v16', 'v16' in after['name'] and 'v16' in after['model_identifier'], file)
                check('element_order_and_identifiers_preserved',
                      [(e['name'], e['uuid']) for e in before['elements']] ==
                      [(e['name'], e['uuid']) for e in after['elements']], file)
                check('element_count_preserved', len(after['elements']) == target['count'], file)
                check('abdomen_dimensions', dimensions(abdomen) == [target['width'], target['height'], target['depth']], file,
                      {'before_u': dimensions(old_abdomen), 'after_u': dimensions(abdomen)})
                check('abdomen_depth_center_preserved',
                      close((abdomen['from'][2] + abdomen['to'][2]) / 2, 0) and
                      close((old_abdomen['from'][2] + old_abdomen['to'][2]) / 2, 0), file)
                check('abdomen_front_and_back_inset_each_0_3u',
                      close(abdomen['from'][2] - old_abdomen['from'][2], .3) and
                      close(old_abdomen['to'][2] - abdomen['to'][2], .3), file)
                check('abdomen_pivot_and_rotation_preserved',
                      abdomen['origin'] == old_abdomen['origin'] and abdomen['rotation'] == old_abdomen['rotation'], file)
                check('pelvis_full_record_preserved', pelvis == old_elements['pelvis'], file)
                check('abdomen_0_2u_shallower_than_existing_pelvis',
                      close(dimensions(pelvis)[2], target['pelvis_depth']) and
                      close(dimensions(pelvis)[2] - dimensions(abdomen)[2], .2), file)
                other_unchanged = all(e == old_elements[name] for name, e in elements.items() if name != 'abdomen')
                check('every_other_element_fully_preserved', other_unchanged, file)
                check('groups_outliner_and_animation_preserved',
                      all(before[k] == after[k] for k in ['groups', 'outliner', 'animations']), file)
                check('head_face_frame_8x8_preserved',
                      elements['head']['faces']['north']['uv'] == [8, 8, 16, 16] and elements['head'] == old_elements['head'], file)
                check('entire_embedded_texture_records_preserved', before['textures'] == after['textures'], file)
                check('atlas_resolution_preserved', before['resolution'] == after['resolution'] == {'width': 48, 'height': 96}, file)
                textures = []
                for index, texture in enumerate(after['textures']):
                    old_texture = before['textures'][index]
                    data = base64.b64decode(texture['source'].split(',', 1)[1], validate=True)
                    old_data = base64.b64decode(old_texture['source'].split(',', 1)[1], validate=True)
                    im = Image.open(io.BytesIO(data)); im.load()
                    check('embedded_png_exact_and_valid_' + VARIANTS[index],
                          data == old_data and im.size == (48, 96) and im.format == 'PNG', file)
                    textures.append({'variant': VARIANTS[index], 'sha256': digest(data), 'size_px': list(im.size)})
                changed_faces = []
                for name, e in elements.items():
                    for face in FACES:
                        uv, old_uv = e['faces'][face]['uv'], old_elements[name]['faces'][face]['uv']
                        if uv != old_uv:
                            changed_faces.append({'element': name, 'face': face, 'before': old_uv, 'after': uv})
                            unique_uv_changes[(code, name, face)] = changed_faces[-1]
                check('only_four_abdomen_uv_faces_changed',
                      {(r['element'], r['face']) for r in changed_faces} == {('abdomen', f) for f in EXPECTED_UVS}, file)
                check('uv_orientation_and_minimum_corner_preserved', all(
                    [(a < b) for a, b in zip(r['before'][:2], r['before'][2:])] ==
                    [(a < b) for a, b in zip(r['after'][:2], r['after'][2:])] and
                    [min(r['before'][0], r['before'][2]), min(r['before'][1], r['before'][3])] ==
                    [min(r['after'][0], r['after'][2]), min(r['after'][1], r['after'][3])]
                    for r in changed_faces), file)
                uv_report = check_uvs(after, variant_index)
                check('integer_uv_bounds_nonoverlap_and_1px_gap', not uv_report['errors'], file, uv_report)
                old_joints, new_joints = joint_measurements(before), joint_measurements(after)
                for stage, joints in [('before', old_joints), ('after', new_joints)]:
                    check(stage + '_static_joints_have_zero_gap_and_positive_contact',
                          all(close(j['vertical_gap_u'], 0) and j['contact_width_x_u'] > 0 and j['contact_depth_z_u'] > 0 for j in joints),
                          file, joints)
                for container in ['chest', 'pelvis']:
                    e = elements[container]
                    check('abdomen_footprint_inside_' + container,
                          all(e['from'][i] <= abdomen['from'][i] < abdomen['to'][i] <= e['to'][i] for i in (0, 2)), file)
                rows.append({'model': file, 'code': code, 'pose': pose, 'variant': variant,
                             'source': str(old_file.relative_to(V.parent)), 'source_sha256': digest(old_bytes), 'source_git_blob': blob(old_bytes),
                             'candidate': str(new_file.relative_to(V)), 'candidate_sha256': digest(new_bytes), 'candidate_git_blob': blob(new_bytes),
                             'abdomen_before_dimensions_u': dimensions(old_abdomen), 'abdomen_after_dimensions_u': dimensions(abdomen),
                             'pelvis_dimensions_u': dimensions(pelvis), 'uv_changed_faces': changed_faces,
                             'before_joints': old_joints, 'after_joints': new_joints, 'textures': textures,
                             'all_actual_leaf_changes': differences(before, after)})
    check('eight_unique_uv_faces_changed_across_sexes', len(unique_uv_changes) == 8, detail=len(unique_uv_changes))
    for code in CODES:
        for variant in VARIANTS:
            name = f'{code}-{variant}-48x96.png'
            check('external_texture_bytes_preserved_' + name,
                  (BASE / 'textures' / name).read_bytes() == (V / 'textures' / name).read_bytes())
    failures = [c for c in checks if not c['passed']]
    result = {
        'edition': 'v16', 'source_commit': SOURCE_COMMIT,
        'method': 'Independent saved-file comparison; no generator imports or generated metric inputs.',
        'scope': 'Static editable cuboids, exact embedded texture bytes and explicit UV rectangles; no GUI or MOD execution.',
        'model_count': len(rows), 'unique_geometry_pose_count': 4, 'unique_sex_face_count': 336,
        'unique_changed_uv_face_count': len(unique_uv_changes),
        'changed_uv_face_records_across_12_models': sum(len(r['uv_changed_faces']) for r in rows),
        'check_count': len(checks), 'passed_count': len(checks) - len(failures), 'failure_count': len(failures),
        'all_checks_passed': not failures, 'failures': failures,
        'models': rows, 'checks': checks,
        'limitations': ['Static model contacts only; articulation is not evaluated.',
                        'Blockbench application GUI import and Minecraft runtime are not executed.',
                        'Checker parity across UV cut edges is not claimed continuous.'],
    }
    target = V / 'proof' / 'numeric-audit.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['model_count', 'check_count', 'passed_count', 'failure_count', 'unique_changed_uv_face_count']}, ensure_ascii=False))
    if failures:
        print(json.dumps(failures, ensure_ascii=False, indent=2))
        raise SystemExit(1)


if __name__ == '__main__':
    main()
