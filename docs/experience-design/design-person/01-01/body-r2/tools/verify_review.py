#!/usr/bin/env python3
"""Independent saved-model review for BODY-R2 (finite samples only).

Does not import the BODY-R2 model or posture generators. It reuses the R1
independent OBB/contact implementation, reads saved files, and independently
checks the specific review contracts: preserved inputs, connected cuboids,
breast rear containment, knee silhouette, comparison controls and flat soles.
Only the report named by --output is written. No model is regenerated.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

EDITION = Path(__file__).resolve().parents[1]
BASE = EDITION.parent / 'body-r1'
REPO = next(p for p in EDITION.parents if (p / '.git').exists())
sys.path.insert(0, str(BASE / 'tools'))
import verify_geometry as geometry

EPS = 1e-7
GEOMETRY_FIELDS = ('from', 'to', 'origin', 'rotation')


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def resolve(raw):
    path = Path(raw)
    if path.is_absolute():
        return path
    for root in (EDITION, EDITION.parent, REPO, BASE):
        candidate = root / path
        if candidate.exists():
            return candidate
    raise FileNotFoundError(raw)


def body(model):
    return {part['name']: part for part in model['elements']}


def size(part):
    return np.array(part['to'], dtype=float) - part['from']


def vertices(part):
    # scipy supplies the independent extrinsic xyz rotation convention.
    rotation = Rotation.from_euler('xyz', part.get('rotation', [0, 0, 0]), degrees=True).as_matrix()
    local = np.array(list(itertools.product(*zip(part['from'], part['to']))))
    origin = np.array(part.get('origin', [0, 0, 0]), dtype=float)
    return (local - origin) @ rotation.T + origin


def front_face(part):
    local = np.array([[x, y, part['from'][2]] for x, y in itertools.product(
        (part['from'][0], part['to'][0]), (part['from'][1], part['to'][1]))])
    rotation = Rotation.from_euler('xyz', part.get('rotation', [0, 0, 0]), degrees=True).as_matrix()
    origin = np.array(part.get('origin', [0, 0, 0]), dtype=float)
    return (local - origin) @ rotation.T + origin


def same_geometry(first, second):
    return all(np.allclose(first[field], second[field], atol=1e-9, rtol=0)
               for field in GEOMETRY_FIELDS)


def age_scale(sex, age, key):
    controls = load(BASE / 'data/age-anchors.json')
    columns = controls['columns'][1:]
    values = geometry.interpolate(controls['anchors'][sex], age)
    return float(values[columns.index(key)])


def unchanged_r1():
    """Compare every tracked R1 blob with the start-of-review checkout."""
    prefix = str(BASE.relative_to(REPO))
    process = subprocess.run(['git', 'ls-tree', '-r', 'HEAD', '--', prefix],
                             cwd=REPO, capture_output=True, text=True, check=True)
    checked = 0
    changed = []
    for line in process.stdout.splitlines():
        metadata, relative = line.split('\t', 1)
        expected = metadata.split()[2]
        path = REPO / relative
        if not path.exists() or geometry.git_blob_sha(path) != expected:
            changed.append(relative)
        checked += 1
    return {'checked_tracked_files': checked, 'changed_files': changed, 'pass': not changed}


def frozen_inputs():
    rows = []
    for (sex, pose), (expected, blob) in geometry.SOURCE_HASHES.items():
        path = geometry.source_path(sex, pose)
        actual = digest(path)
        rows.append({'sex': sex, 'pose': pose, 'path': str(path.relative_to(REPO)),
                     'sha256': actual, 'expected_sha256': expected,
                     'pass': actual == expected and geometry.git_blob_sha(path) == blob})
    return rows


def uv_errors(model):
    errors, rectangles = [], []
    width, height = model['resolution']['width'], model['resolution']['height']
    for part in model['elements']:
        for name, face in part['faces'].items():
            uv = face['uv']
            if any(not math.isfinite(value) or abs(value - round(value)) > EPS for value in uv):
                errors.append('noninteger UV ' + part['name'] + '/' + name)
            x0, x1 = sorted((uv[0], uv[2]))
            y0, y1 = sorted((uv[1], uv[3]))
            if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
                errors.append('outside/empty UV ' + part['name'] + '/' + name)
            if part['name'] == 'head' and name == 'north' and (x1-x0, y1-y0) != (8, 8):
                errors.append('face is not 8 x 8 pixels')
            rectangles.append((part['name'] + '/' + name, x0, y0, x1, y1))
    for a, b in itertools.combinations(rectangles, 2):
        if min(a[3], b[3]) > max(a[1], b[1]) and min(a[4], b[4]) > max(a[2], b[2]):
            errors.append('UV overlap ' + a[0] + '/' + b[0])
    return errors


def model_review(case, pose, path, allowances):
    model = load(path)
    parts = body(model)
    errors = []
    expected_count = 27 if case['sex'] == 'M' else 29
    if len(parts) != expected_count:
        errors.append('unexpected cuboid count')
    if any(part.get('type', 'cube') != 'cube' for part in parts.values()):
        errors.append('noncuboid element')
    minimum = min(float(size(part).min()) for part in parts.values())
    if minimum <= .02:
        errors.append('nonpositive/tiny local edge')
    source = body(load(geometry.source_path(case['sex'], 'open')))
    if set(parts) != set(source) or any(parts[name]['uuid'] != source[name]['uuid'] for name in parts):
        errors.append('source topology/UUID differs')
    if case['age'] == 25 and not any(case.get('parameters', {}).values()) and pose in ('measurement', 'T'):
        standard_pose = 'open' if pose == 'T' else 'relaxed_down'
        frozen = body(load(geometry.source_path(case['sex'], standard_pose)))
        if any(not same_geometry(parts[name], frozen[name]) for name in frozen):
            errors.append('standard geometry differs from immutable source')

    points = np.concatenate([vertices(part) for part in parts.values()])
    minimum_y = float(points[:, 1].min())
    if abs(minimum_y) > EPS:
        errors.append('ground is not Y=0')
    if pose == 'measurement':
        anchor = geometry.interpolate(geometry.ANCHORS[case['sex']], case['age'])
        lo, hi = geometry.interpolate(geometry.HEIGHT_SPANS, case['age'])
        h = case.get('parameters', {}).get('height', 0)
        expected_height = float(anchor[0] + h * (hi if h >= 0 else lo))
        if abs(points[:, 1].max() - expected_height) > EPS:
            errors.append('measurement stature mismatch')

    joints = geometry.required_joints(parts)
    adjacent = {frozenset(pair) for pair in joints}
    minimum_joint = 1e9
    for first, second in joints:
        overlap = geometry.sat_overlap(parts[first], parts[second])
        minimum_joint = min(minimum_joint, overlap)
        if overlap < -EPS:
            errors.append(f'gap {first}/{second}: {-overlap:.9g}u')
        elif abs(overlap) <= EPS and geometry.contact_dimension(parts[first], parts[second]) < 2:
            errors.append('point/edge-only joint ' + first + '/' + second)
    allowed_contacts = []
    for first, second in itertools.combinations(parts, 2):
        if frozenset((first, second)) in adjacent:
            continue
        if any(first.startswith('hand_' + side + '_') and second.startswith('hand_' + side + '_')
               for side in ('R', 'L')):
            continue
        overlap = geometry.sat_overlap(parts[first], parts[second])
        if overlap <= EPS:
            continue
        allowance = geometry.find_allowance(case, pose, (first, second), overlap, allowances)
        if allowance is None:
            errors.append(f'undeclared overlap {first}/{second}: {overlap:.9g}u')
        else:
            allowed_contacts.append({'parts': [first, second], 'sat_overlap_u': overlap,
                                     'limit_u': allowance['max_sat_overlap_u']})

    knees = []
    breasts = []
    if pose in ('measurement', 'T'):
        knee_margin = .04 * age_scale(case['sex'], case['age'], 'limb')
        for side in ('R', 'L'):
            thigh, shin = parts['leg_' + side + '_thigh'], parts['leg_' + side + '_shin']
            low = shin['from'][0] - thigh['from'][0]
            high = thigh['to'][0] - shin['to'][0]
            contained = min(low, high) >= knee_margin-EPS
            knees.append({'side': side, 'left_margin_u': low, 'right_margin_u': high,
                          'required_margin_u': knee_margin,
                          'shin_contained_in_thigh_x': contained})
            if not contained:
                errors.append('knee X silhouette margin below 0.04*limb ' + side)
        if case['sex'] == 'F':
            chest = parts['chest']
            required_clearance = min(.10 * age_scale('F', case['age'], 'frame'), .10 * size(chest)[2])
            for side in ('R', 'L'):
                breast = parts['breast_' + side]
                rear = float(vertices(breast)[:, 2].max())
                clearance = chest['to'][2] - rear
                breasts.append({'side': side, 'rear_z_u': rear, 'chest_back_z_u': chest['to'][2],
                                'rear_clearance_u': clearance, 'required_clearance_u': required_clearance})
                if clearance < required_clearance-EPS:
                    errors.append('breast rear clearance below specified minimum ' + side)
    errors.extend(uv_errors(model))
    return {'case_id': case['id'], 'pose': pose, 'path': str(path.relative_to(REPO)),
            'sha256': digest(path), 'element_count': len(parts), 'minimum_local_edge_u': minimum,
            'floor_min_y_u': minimum_y, 'minimum_joint_sat_u': minimum_joint,
            'knee_outline': knees, 'breast_back': breasts, 'declared_nonadjacent_contacts': allowed_contacts,
            'errors': errors, 'pass': not errors}


def posture_reviews():
    path = EDITION / 'data/postures.json'
    if not path.exists():
        return []
    rows = []
    for item in load(path)['poses']:
        model = load(resolve(item['model_path']))
        original = load(resolve(item['source_model']))
        parts, source = body(model), body(original)
        errors = []
        if set(parts) != set(source):
            errors.append('posture topology differs')
        maximum_size_error = max(float(np.abs(size(parts[n]) - size(source[n])).max()) for n in source)
        if maximum_size_error > 1e-9:
            errors.append('posture changes body dimensions')
        fixed = [n for n in source if n == 'pelvis' or n.startswith('leg_')]
        if any(parts[n] != source[n] for n in fixed):
            errors.append('pelvis/legs/feet changed')
        if model['textures'] != original['textures'] or any(parts[n]['faces'] != source[n]['faces'] for n in source):
            errors.append('posture changes UV/texture')
        angle = float(item['forward_degrees'])
        transform = Rotation.from_euler('x', -angle, degrees=True).as_matrix()
        pivot = np.array([0., source['pelvis']['to'][1], source['abdomen']['to'][2]])
        vertex_error = 0.
        for name in parts:
            expected = vertices(source[name])
            if name not in fixed:
                expected = (expected - pivot) @ transform.T + pivot
            vertex_error = max(vertex_error, geometry.same_vertices(vertices(parts[name]), expected))
        if vertex_error > 1e-9:
            errors.append('posture differs from documented rigid transform')
        feet = {}
        for side in ('R', 'L'):
            points = vertices(parts['leg_' + side + '_foot'])
            bottom = points[np.abs(points[:, 1] - points[:, 1].min()) < EPS]
            feet[side] = {'bottom_corner_count': len(bottom), 'bottom_y_u': bottom[:, 1].tolist()}
            if len(bottom) != 4 or np.abs(bottom[:, 1]).max() > EPS:
                errors.append('sole is not a flat four-corner contact ' + side)
        for first, second in geometry.required_joints(parts):
            overlap = geometry.sat_overlap(parts[first], parts[second])
            if overlap < -EPS or (abs(overlap) <= EPS and geometry.contact_dimension(parts[first], parts[second]) < 2):
                errors.append('posture disconnected ' + first + '/' + second)
        # Any changed contact across the moving/fixed interface must be the
        # declared abdomen/pelvis mounting seam, not a new limb collision.
        interface = []
        for first, second in itertools.combinations(parts, 2):
            if (first in fixed) == (second in fixed):
                continue
            new = geometry.sat_overlap(parts[first], parts[second])
            old = geometry.sat_overlap(source[first], source[second])
            if new > EPS and abs(new-old) > EPS:
                interface.append({'parts': [first, second], 'before_u': old, 'after_u': new})
                if set((first, second)) != {'abdomen', 'pelvis'}:
                    errors.append('unexpected posture contact ' + first + '/' + second)
        rows.append({'id': item['id'], 'source_sha256': digest(resolve(item['source_model'])),
                     'model_sha256': digest(resolve(item['model_path'])), 'max_size_error_u': maximum_size_error,
                     'max_documented_transform_error_u': vertex_error, 'soles': feet,
                     'changed_interface_contacts': interface, 'errors': errors, 'pass': not errors})
    return rows


def legacy_change_scope(cases):
    original = {case['id']: case for case in load(BASE / 'data/cases.json')['cases']}
    rows = []
    for case in cases:
        if case['id'] not in original:
            continue
        errors, changes = [], []
        for pose, old_raw in original[case['id']]['models'].items():
            old_path = BASE / old_raw
            if pose not in case['models']:
                errors.append('missing preserved pose ' + pose)
                continue
            new_path = resolve(case['models'][pose])
            before, after = body(load(old_path)), body(load(new_path))
            for name in before:
                changed = []
                for field in GEOMETRY_FIELDS:
                    delta = np.array(after[name][field], float) - before[name][field]
                    for axis in np.where(np.abs(delta) > 1e-9)[0]:
                        allowed = ((name.startswith('breast_') and field == 'to' and axis == 2 and delta[axis] < 0)
                                   or (name.endswith('_thigh') and field in ('from', 'to') and axis == 0))
                        changed.append({'field': field, 'axis': int(axis), 'delta_u': float(delta[axis])})
                        if not allowed:
                            errors.append(f'outside review scope {pose}/{name}/{field}/{axis}')
                if changed:
                    changes.append({'pose': pose, 'element': name, 'changes': changed})
        rows.append({'id': case['id'], 'changed_elements': changes, 'errors': errors, 'pass': not errors})
    if len(rows) != 56:
        rows.append({'id': 'saved-56-coverage', 'changed_elements': [],
                     'errors': [f'expected all 56 previous cases, found {len(rows)}'], 'pass': False})
    return rows


def comparison_reviews(cases):
    """Discover comparisons from parameters, independent of case-ID spelling."""
    rows = []
    matrix = {}
    for case in cases:
        parameters = case.get('parameters', {})
        if case['age'] != 25 or 'measurement' not in case['models']:
            continue
        muscle, flesh = parameters.get('muscle', 0), parameters.get('flesh', 0)
        rest = {k: v for k, v in parameters.items() if k not in ('muscle', 'flesh') and v != 0}
        if muscle in (-1, 1) and flesh in (-1, 1) and not rest:
            matrix[case['sex'], muscle, flesh] = case
    for sex in ('M', 'F'):
        selected = [matrix.get((sex, m, f)) for m, f in itertools.product((-1, 1), repeat=2)]
        errors = []
        if any(case is None for case in selected):
            rows.append({'id': sex + '-muscle-fat-matrix', 'pass': False, 'errors': ['four matrix cases missing']})
            continue
        bodies = {(m, f): body(load(resolve(matrix[sex, m, f]['models']['measurement'])))
                  for m, f in itertools.product((-1, 1), repeat=2)}
        baseline = bodies[-1, -1]
        for (m, f), current in bodies.items():
            for name in baseline:
                if name in ('head', 'neck') or name.startswith('hand_') or name.endswith('_foot'):
                    if not same_geometry(current[name], baseline[name]):
                        errors.append('fixed comparison part changed: ' + name)
                if abs(size(current[name])[1]-size(baseline[name])[1]) > 1e-9:
                    errors.append('fixed comparison length changed: ' + name)
                if not np.allclose(current[name]['rotation'], baseline[name]['rotation'], atol=1e-9, rtol=0):
                    errors.append('comparison posture changed: ' + name)
            if sex == 'F':
                # Hidden rear support may change. Visible local front-face
                # vertices relative to the chest front must stay identical.
                for side in ('R', 'L'):
                    now = front_face(current['breast_' + side]).copy()
                    ref = front_face(baseline['breast_' + side]).copy()
                    now[:, 2] -= current['chest']['from'][2]
                    ref[:, 2] -= baseline['chest']['from'][2]
                    if geometry.same_vertices(now, ref) > 1e-9:
                        errors.append('female matrix visible bust not fixed ' + side)
        for f in (-1, 1):
            for name in ('abdomen', 'pelvis'):
                if not same_geometry(bodies[-1, f][name], bodies[1, f][name]):
                    errors.append('muscle changes fat-only region ' + name)
        for m in (-1, 1):
            for axis in (0, 2):
                if not size(bodies[m, 1]['abdomen'])[axis] > size(bodies[m, -1]['abdomen'])[axis]:
                    errors.append('fat does not increase abdomen width/depth')
        for f in (-1, 1):
            for name in ('arm_R_upper', 'leg_R_thigh'):
                if not size(bodies[1, f][name])[0] > size(bodies[-1, f][name])[0]:
                    errors.append('muscle does not increase visible limb width ' + name)
        rows.append({'id': sex + '-muscle-fat-matrix', 'case_ids': [case['id'] for case in selected],
                     'errors': sorted(set(errors)), 'pass': not errors})

    bust_groups = {}
    for case in cases:
        p = case.get('parameters', {})
        b = p.get('bust', p.get('breast', 0))
        if case['sex'] != 'F' or case['age'] != 25 or b not in (-1, 0, 1):
            continue
        key = json.dumps({k: v for k, v in p.items() if k not in ('bust', 'breast') and v != 0}, sort_keys=True)
        bust_groups.setdefault(key, {})[b] = case
    for key, group in bust_groups.items():
        if set(group) != {-1, 0, 1}:
            continue
        models = {b: body(load(resolve(case['models']['measurement']))) for b, case in group.items()}
        ref = models[0]
        errors = []
        for b, current in models.items():
            for name in ref:
                if not name.startswith('breast_') and not same_geometry(current[name], ref[name]):
                    errors.append('bust changes non-bust part ' + name)
        projections = [float(-vertices(models[b]['breast_R'])[:, 2].min())
                       for b in (-1, 0, 1)]
        if not projections[0] < projections[1] < projections[2]:
            errors.append('bust front projection is not ordered small/standard/large')
        rows.append({'id': 'bust-group-' + key, 'case_ids': [group[b]['id'] for b in (-1, 0, 1)],
                     'front_projection_u': projections, 'errors': sorted(set(errors)), 'pass': not errors})
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest', type=Path, default=EDITION / 'data/cases.json')
    parser.add_argument('--output', type=Path, default=EDITION / 'proof/review-geometry-audit.json')
    args = parser.parse_args()
    manifest = load(args.manifest)
    cases = manifest if isinstance(manifest, list) else manifest['cases']
    allowances = (manifest.get('collision_allowances') if isinstance(manifest, dict) else None)
    if allowances is None:
        allowances = load(BASE / 'data/cases.json')['collision_allowances']
    sources = frozen_inputs()
    preserved = unchanged_r1()
    model_rows = []
    local_size_errors = []
    for case in cases:
        reference = None
        for pose, raw in case['models'].items():
            path = resolve(raw)
            model_rows.append(model_review(case, pose, path, allowances))
            current = body(load(path))
            if reference is None:
                reference = current
            elif any(not np.allclose(size(current[n]), size(reference[n]), atol=1e-9, rtol=0) for n in reference):
                local_size_errors.append(case['id'] + '/' + pose)
    posture_rows = posture_reviews()
    comparisons = comparison_reviews(cases)
    change_scope = legacy_change_scope(cases)
    failures = ([row['case_id'] + '/' + row['pose'] for row in model_rows if not row['pass']]
                + [row['id'] for row in posture_rows + comparisons + change_scope if not row['pass']])
    if not all(row['pass'] for row in sources):
        failures.append('immutable original source changed')
    if not preserved['pass']:
        failures.append('R1 archive changed')
    if local_size_errors:
        failures.append('case pose local dimensions differ')
    report = {'version': 'P01-01-BODY-R2', 'status': 'FAIL' if failures else 'PASS',
              'scope': 'Saved cases and six selected static poses only. No continuous-domain, motion, engine, medical or adoption claim.',
              'method': 'Saved bbmodels re-read; no R2 authoring module imported; independent scipy rotation and R1 independent OBB/contact evaluator.',
              'case_manifest_sha256': digest(args.manifest), 'verifier_sha256': digest(__file__),
              'case_count': len(cases), 'model_count': len(model_rows), 'posture_count': len(posture_rows),
              'immutable_inputs': sources, 'R1_archive_preservation': preserved,
              'pose_local_size_mismatches': local_size_errors, 'model_reviews': model_rows,
              'posture_reviews': posture_rows, 'comparison_reviews': comparisons,
              'previous_56_change_scope': change_scope, 'failures': failures}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('status', 'case_count', 'model_count', 'posture_count', 'failures')}))
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
