#!/usr/bin/env python3
"""Independent, read-only geometry audit for LifeRP P01-01-BODY-R1.

This module deliberately does not import the model generator.  It reads the four
immutable source files and the models enumerated in --case-manifest.  It checks
oriented boxes with a separating-axis test, source identity, symmetry, permitted
axis changes, pose-pair sizes, and the actual seated/supine fixture geometry.

Input: a list of cases, or {"cases": [...], "collision_allowances": [...]}.
Each case: {id, sex, age, parameters, models: {measurement, T, seat?, supine?}}.
Paths are relative to body-r1 (absolute and repository-relative paths also work).

An explicit collision allowance is {pairs: [[part_a,part_b], ...], reason: str,
max_sat_overlap_u: number, poses?: [..], sex?: "F", case_ids?: [..]}.
The SAT scalar is the minimum overlap of the normalized separating-axis
projections.  It is not a physical tissue penetration depth.  Merely inheriting
an overlap from an input never makes an undocumented overlap a passed check.

The reported scope is the manifest's samples, not the continuous input domain.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation


EDITION = Path(__file__).resolve().parents[1]
REPO = next(p for p in EDITION.parents if (p / '.git').exists())
SOURCE_COMMIT = '1475ccd6198ae43c02f816faca284fc6b1ed46e9'
SOURCE_HASHES = {
    ('M', 'open'): ('b172de19f8b5bddb18372699ad401a4dd117cb24bebc3909d6e0bf41820e567f', '70bb06caa79b9ee0134412bc80e57d0c61178239'),
    ('M', 'relaxed_down'): ('e0b81a2fdb7497e9c93565ce30325cec3cf903ed9c056491f8dac3c9bc99c764', '0f9e58ad0d9a0fd28a7973db7564cca72d74f1eb'),
    ('F', 'open'): ('832dd18e650aaa377f89820830e60b76dcdae88a7ab7fb676019bf64dc5a055e', 'ca8f08b7dbd31f2533b6b31e5918b4caa82be192'),
    ('F', 'relaxed_down'): ('3fee1e5c5dd6c6b06cd0a9f8261d0447d33fda75e35fea5926a557b38295d633', '0f46cd77a5609b2996768e24b88364e0b57ea513'),
}
AXES = ('height', 'shoulder', 'thorax', 'hip', 'leg_ratio', 'muscle', 'flesh')
GEOMETRY_FIELDS = ('from', 'to', 'origin', 'rotation')
DIGITS = ('index', 'middle', 'ring', 'little', 'thumb')
EPS = 1e-7

# Independent specification values: height, head side, uniform hand scale.
# These are design anchors; they are not anthropometric measurements.
ANCHORS = {
    'M': [(0, 8., 3., .30), (0.5, 10.8, 3.8, .40), (3, 15.2, 4.8, .56), (6, 19.2, 5.1, .67),
          (10, 22.4, 5.5, .79), (16, 28.4, 5.9, .97), (25, 29.6, 6., 1.),
          (70, 29.6, 6., 1.), (100, 29.6, 6., 1.)],
    'F': [(0, 7.84, 3., .31), (0.5, 10.6, 3.8, .41), (3, 15.0, 4.7, .57), (6, 19.0, 5., .68),
          (10, 22.4, 5.4, .80), (16, 27.6, 5.7, .98), (25, 28.4, 5.8, 1.),
          (70, 28.4, 5.8, 1.), (100, 28.4, 5.8, 1.)],
}
HEIGHT_SPANS = [(0, .6, .6), (0.5, .8, .8), (3, 1.2, 1.2), (6, 1.6, 1.6), (10, 2., 2.),
                (16, 2.8, 2.4), (25, 3.2, 2.4), (100, 3.2, 2.4)]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_blob_sha(path):
    data = Path(path).read_bytes()
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def source_path(sex, pose):
    version = 'v16' if sex == 'M' else 'v17'
    return EDITION.parent / 'roughs/b-m2-b-f2' / version / 'models' / f'LifeRP_B-{sex}2_{pose}_plain_{version}.bbmodel'


def read_model(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def elements(model):
    return {e['name']: e for e in model['elements']}


def dimensions(e):
    return np.asarray(e['to'], float) - np.asarray(e['from'], float)


def basis(e):
    # scipy's extrinsic xyz convention independently supplies Rz * Ry * Rx.
    return Rotation.from_euler('xyz', e.get('rotation', [0, 0, 0]), degrees=True).as_matrix()


def vertices(e):
    lo, hi = np.asarray(e['from'], float), np.asarray(e['to'], float)
    pivot = np.asarray(e.get('origin', [0, 0, 0]), float)
    local = np.array(list(itertools.product(*zip(lo, hi))))
    return (basis(e) @ (local - pivot).T).T + pivot


def obb(e):
    lo, hi = np.asarray(e['from'], float), np.asarray(e['to'], float)
    pivot = np.asarray(e.get('origin', [0, 0, 0]), float)
    rotation = basis(e)
    center = pivot + rotation @ ((lo + hi) / 2 - pivot)
    return center, (hi - lo) / 2, rotation


def sat_overlap(a, b):
    """Negative => separated, zero => tangency, positive => volumetric overlap."""
    ac, ah, ar = obb(a)
    bc, bh, br = obb(b)
    cross_axes = np.cross(ar.T[:, None, :], br.T[None, :, :]).reshape(9, 3)
    candidates = np.vstack((ar.T, br.T, cross_axes))
    lengths = np.linalg.norm(candidates, axis=1)
    axes = candidates[lengths > 1e-10] / lengths[lengths > 1e-10, None]
    a_radius = np.abs(axes @ ar) @ ah
    b_radius = np.abs(axes @ br) @ bh
    return float(np.min(a_radius + b_radius - np.abs(axes @ (bc - ac))))


def same_vertices(a, b):
    """Hausdorff distance avoids depending on the generator's corner ordering."""
    distances = np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2)
    return float(max(distances.min(axis=0).max(), distances.min(axis=1).max()))


def contact_dimension(a, b):
    """Dimension of the intersection of two boxes (0 point, 1 edge, 2 face).

    This supplements SAT at tangent joints: a single touching point or edge is
    insufficient for a solid mounting face. Edge/plane intersections are
    evaluated in the two OBB local systems, not by AABB overlap.
    """
    boxes = (obb(a), obb(b))
    corners = (vertices(a), vertices(b))

    def inside(point, box):
        center, half, rotation = box
        return bool(np.all(np.abs((point - center) @ rotation) <= half + EPS))

    points = []
    for index in (0, 1):
        current, other = corners[index], boxes[1 - index]
        points.extend(point for point in current if inside(point, other))
        center, half, rotation = other
        for left in range(8):
            for bit in (1, 2, 4):
                right = left ^ bit
                if right < left:
                    continue
                start, end = current[left], current[right]
                delta = end - start
                for axis in range(3):
                    normal = rotation[:, axis]
                    denominator = float(delta @ normal)
                    if abs(denominator) < 1e-12:
                        continue
                    for sign in (-1, 1):
                        value = (sign * half[axis] - float((start - center) @ normal)) / denominator
                        if -EPS <= value <= 1 + EPS:
                            point = start + value * delta
                            if inside(point, boxes[0]) and inside(point, boxes[1]):
                                points.append(point)
    if not points:
        return -1
    unique = np.unique(np.asarray(points).round(9), axis=0)
    return int(np.linalg.matrix_rank(unique - unique.mean(axis=0), tol=EPS))


def interpolate(rows, age):
    for left, right in zip(rows, rows[1:]):
        if left[0] <= age <= right[0]:
            weight = (age - left[0]) / (right[0] - left[0])
            return np.array(left[1:]) * (1 - weight) + np.array(right[1:]) * weight
    raise ValueError(f'age {age} outside [0,100]')


def required_joints(names):
    pairs = [('head', 'neck'), ('neck', 'chest'), ('chest', 'abdomen'), ('abdomen', 'pelvis')]
    for side in ('R', 'L'):
        pairs += [('chest', f'arm_{side}_upper'),
                  (f'arm_{side}_upper', f'arm_{side}_lower'),
                  (f'arm_{side}_lower', f'hand_{side}_palm'),
                  ('pelvis', f'leg_{side}_thigh'),
                  (f'leg_{side}_thigh', f'leg_{side}_shin'),
                  (f'leg_{side}_shin', f'leg_{side}_foot')]
        pairs += [(f'hand_{side}_palm', f'hand_{side}_{digit}') for digit in DIGITS]
        if f'breast_{side}' in names:
            pairs.append(('chest', f'breast_{side}'))
    return pairs


def resolve_path(raw, manifest_path):
    path = Path(raw)
    if path.is_absolute():
        return path
    for base in (EDITION, REPO, manifest_path.parent):
        candidate = base / path
        if candidate.exists():
            return candidate
    return EDITION / path


def allowed_dimensions(name, active):
    allowed = set()
    if 'height' in active and (name in ('chest', 'abdomen') or name.startswith(('arm_', 'breast_')) or name.endswith(('_thigh', '_shin'))):
        allowed.add(1)
    if 'leg_ratio' in active and (name in ('chest', 'abdomen') or name.startswith('breast_') or name.endswith(('_thigh', '_shin'))):
        allowed.add(1)
    if 'shoulder' in active and (name == 'chest' or name.startswith('breast_')):
        allowed.add(0)
    if 'thorax' in active and name == 'chest':
        allowed.add(2)
    if 'hip' in active and (name == 'pelvis' or name.endswith('_thigh')):
        allowed.add(0)
    if 'muscle' in active:
        if name == 'chest':
            allowed.add(2)
        if name.startswith('arm_') or name.endswith(('_thigh', '_shin')):
            allowed.update((0, 2))
    if 'flesh' in active:
        if name == 'chest':
            allowed.add(2)
        if name in ('abdomen', 'pelvis') or name.startswith('arm_') or name.endswith(('_thigh', '_shin')):
            allowed.update((0, 2))
    return allowed


def allowed_boxes(active, names):
    result = set()
    for axis in active:
        if axis in ('height', 'leg_ratio'):
            result |= {n for n in names if not n.endswith('_foot')}
        elif axis == 'shoulder':
            result |= {n for n in names if n == 'chest' or n.startswith(('arm_', 'hand_', 'breast_'))}
        elif axis == 'thorax':
            result |= {n for n in names if n == 'chest' or n.startswith('breast_')}
        elif axis == 'hip':
            result |= {n for n in names if n == 'pelvis' or n.startswith('leg_')}
        elif axis == 'muscle':
            result |= {n for n in names if n == 'chest' or n.startswith(('arm_', 'breast_')) or n.endswith(('_thigh', '_shin'))}
        elif axis == 'flesh':
            result |= {n for n in names if n in ('chest', 'abdomen', 'pelvis') or n.startswith(('arm_', 'breast_')) or n.endswith(('_thigh', '_shin'))}
    return result


def find_allowance(case, pose, pair, value, allowances):
    for allowance in allowances:
        if not allowance.get('reason'):
            continue
        if allowance.get('sex') not in (None, case['sex']):
            continue
        if 'poses' in allowance and pose not in allowance['poses']:
            continue
        if 'case_ids' in allowance and case['id'] not in allowance['case_ids']:
            continue
        if float(case['age']) < allowance.get('age_min', -math.inf) or float(case['age']) > allowance.get('age_max', math.inf):
            continue
        pairs = allowance.get('pairs', [allowance.get('pair', [])])
        if frozenset(pair) not in {frozenset(p) for p in pairs}:
            continue
        maximum = allowance.get('max_sat_overlap_u')
        if maximum is not None and math.isfinite(float(maximum)) and value <= float(maximum) + EPS:
            return allowance
    return None


def audit_model(case, pose, model, path, source, allowances):
    failures, review = [], []
    em, sm = elements(model), elements(source)
    check_count = 0

    def check(condition, message):
        nonlocal check_count
        check_count += 1
        if not condition:
            failures.append(message)

    check(len(em) == len(model['elements']), 'duplicate element name')
    check(set(em) == set(sm), 'source part-name set differs')
    check({e['uuid'] for e in model['elements']} == {e['uuid'] for e in source['elements']}, 'source UUID set differs')
    check(len({e['uuid'] for e in model['elements']}) == len(model['elements']), 'duplicate element UUID')
    check(not model.get('groups'), 'nonempty group transforms unsupported by this audit')
    check(all(isinstance(x, str) for x in model.get('outliner', [])), 'nested outliner transforms unsupported')
    check(set(model.get('outliner', [])) == {e['uuid'] for e in model['elements']}, 'outliner differs from part UUID set')
    if set(em) != set(sm):
        return {'case_id': case['id'], 'pose': pose, 'path': str(path), 'status': 'FAIL', 'failures': failures}

    parameters = case.get('parameters', {})
    check(not set(parameters) - set(AXES), 'unknown independent parameter')
    check(all(math.isfinite(float(x)) and abs(float(x)) <= 1 for x in parameters.values()), 'parameter outside [-1,1]')
    active = {k for k, value in parameters.items() if abs(float(value)) > EPS}
    age = float(case['age'])
    check(0 <= age <= 100, 'age outside supported design domain')
    if age < 3 and pose in ('measurement', 'relaxed_down'):
        check(abs(float(em['arm_R_upper']['rotation'][2]) - 90) <= EPS, 'below age3 only open axial-length measurement jig is admitted')
    check(not (age < 3 and pose == 'seat'), 'seated measurement fixture is not admitted below age3')
    upright = pose not in ('seat', 'supine')
    modified_parts = []
    geometry_values = []
    for name, element in em.items():
        size = dimensions(element)
        check(bool(np.all(np.isfinite(size)) and np.all(size > 0)), f'{name}: nonpositive/nonfinite size')
        check(element['uuid'] == sm[name]['uuid'], f'{name}: changed UUID association')
        for field in GEOMETRY_FIELDS:
            check(len(element.get(field, [])) == 3 and bool(np.all(np.isfinite(element.get(field, [])))), f'{name}.{field}: invalid coordinate')
        changed = [field for field in GEOMETRY_FIELDS if np.max(np.abs(np.array(element[field]) - sm[name][field])) > EPS]
        if changed:
            modified_parts.append(name)
            geometry_values.append({'part': name, 'fields': changed, 'size_delta_u': (size - dimensions(sm[name])).round(9).tolist()})
        if upright and abs(age - 25) <= EPS:
            allowed = allowed_dimensions(name, active)
            for dimension in set(range(3)) - allowed:
                check(abs(size[dimension] - dimensions(sm[name])[dimension]) <= EPS, f'{name}: unauthorized local size axis {dimension}')
            if name not in allowed_boxes(active, set(em)):
                check(not changed, f'{name}: geometry changed outside declared active axes')
        if upright and not name.startswith('breast_'):
            check(np.max(np.abs(np.array(element['rotation']) - sm[name]['rotation'])) <= EPS, f'{name}: source pose rotation changed')
        if upright and name.startswith('breast_'):
            exposure = 0. if age <= 10 else .82 * (age - 10) / 6 if age <= 16 else .82 + .18 * (age - 16) / 9 if age < 25 else 1.
            check(np.max(np.abs(np.array(element['rotation']) - [-35 * exposure, 0, 0])) <= EPS, f'{name}: chest adjunct rotation differs from declared age interpolation')
            if age >= 25:
                expected_y = dimensions(sm[name])[1] * dimensions(em['chest'])[1] / dimensions(sm['chest'])[1]
                check(abs(size[1] - expected_y) <= EPS, f'{name}: local height does not follow thorax-height coupling')
        if name.startswith('hand_'):
            hand_scale = interpolate(ANCHORS[case['sex']], age)[2]
            check(np.max(np.abs(size - dimensions(sm[name]) * hand_scale)) <= EPS, f'{name}: hand size changed independently of age rule')

    for side in ('R', 'L'):
        hand_names = {n.removeprefix(f'hand_{side}_') for n in em if n.startswith(f'hand_{side}_')}
        check(hand_names == {'palm', *DIGITS}, f'{side}: hand is not palm plus exactly five named digits')

    all_vertices = np.vstack([vertices(e) for e in em.values()])
    check(abs(float(all_vertices[:, 1].min())) <= EPS, 'floor/support Y minimum is not zero')
    if pose != 'supine':
        for side in ('R', 'L'):
            check(abs(float(vertices(em[f'leg_{side}_foot'])[:, 1].min())) <= EPS, f'{side}: sole is off floor')
    if upright:
        anchor = interpolate(ANCHORS[case['sex']], age)
        lower, upper = interpolate(HEIGHT_SPANS, age)
        height_input = float(parameters.get('height', 0))
        expected_height = anchor[0] + height_input * (upper if height_input >= 0 else lower)
        check(abs(float(vertices(em['head'])[:, 1].max()) - expected_height) <= EPS, 'head height differs from declared height rule')
        check(np.max(np.abs(dimensions(em['head']) - anchor[1])) <= EPS, 'head size differs from independent age anchor')

    symmetry_max = 0.
    for name, element in em.items():
        if '_R_' in name:
            counterpart = name.replace('_R_', '_L_')
        elif name == 'breast_R':
            counterpart = 'breast_L'
        else:
            continue
        reflected = vertices(element) * np.array([-1, 1, 1])
        error = same_vertices(reflected, vertices(em[counterpart]))
        symmetry_max = max(symmetry_max, error)
        check(error <= EPS, f'{name}: left/right transformed geometry mismatch {error:g}u')

    joints, joint_keys = [], set()
    for a, b in required_joints(em):
        value = sat_overlap(em[a], em[b])
        rank = contact_dimension(em[a], em[b]) if abs(value) <= EPS else (3 if value > EPS else -1)
        joint_keys.add(frozenset((a, b)))
        joints.append({'parts': [a, b], 'sat_overlap_u': round(value, 9), 'contact_dimension': rank, 'connected': value >= -EPS and rank >= 2})
        check(value >= -EPS, f'gap between {a} and {b}: SAT separation {-value:g}u')
        check(rank >= 2, f'{a} / {b}: contact has no positive face area')

    overlaps = []
    for a, b in itertools.combinations(em, 2):
        key = frozenset((a, b))
        if key in joint_keys:
            continue
        value = sat_overlap(em[a], em[b])
        if value <= EPS:
            continue
        source_comparable = upright or pose == 'supine' or (pose == 'seat' and not a.startswith('leg_') and not b.startswith('leg_'))
        inherited = sat_overlap(sm[a], sm[b]) if source_comparable else None
        same_hand = any(a.startswith(f'hand_{side}_') and b.startswith(f'hand_{side}_') for side in ('R', 'L'))
        allowance = find_allowance(case, pose, (a, b), value, allowances)
        declared_allowance = allowance or find_allowance(case, pose, (a, b), -math.inf, allowances)
        status = 'DOCUMENTED_ALLOWANCE' if allowance else ('ALLOWANCE_EXCEEDED' if declared_allowance else 'REVIEW_REQUIRED')
        reason = declared_allowance.get('reason') if declared_allowance else None
        if same_hand:
            # The complete hand undergoes one uniform age scale; relative part
            # rotations/positions are checked below against the saved source.
            status = 'SOURCE_HAND_ROOT_OVERLAP'
            reason = 'same-hand root construction retained, not a body collision exemption'
        record = {'parts': [a, b], 'sat_overlap_u': round(value, 9), 'status': status, 'reason': reason}
        if declared_allowance:
            record['allowance_max_sat_overlap_u'] = declared_allowance['max_sat_overlap_u']
        if inherited is not None:
            record.update(source_sat_overlap_u=round(inherited, 9), overlap_delta_u=round(value - inherited, 9))
        if status == 'REVIEW_REQUIRED':
            if inherited is not None and inherited > EPS:
                review.append(f'undocumented inherited overlap {a} / {b}: {value:g}u')
            else:
                record['status'] = 'UNEXPECTED_COLLISION'
                failures.append(f'new nonadjacent overlap {a} / {b}: {value:g}u')
        elif status == 'ALLOWANCE_EXCEEDED':
            failures.append(f'overlap cap exceeded {a} / {b}: {value:g}u > {declared_allowance["max_sat_overlap_u"]}u')
        overlaps.append(record)

    # World-space distances inside each hand must be a uniform transformed copy.
    # That prohibits gluing/moving digit roots while claiming unchanged hands.
    for side in ('R', 'L'):
        hand_scale = interpolate(ANCHORS[case['sex']], age)[2]
        source_points = np.vstack([vertices(sm[f'hand_{side}_{n}']) for n in ('palm', *DIGITS)])
        current_points = np.vstack([vertices(em[f'hand_{side}_{n}']) for n in ('palm', *DIGITS)])
        src_distance = np.linalg.norm(source_points[:, None] - source_points[None, :], axis=2)
        now_distance = np.linalg.norm(current_points[:, None] - current_points[None, :], axis=2)
        check(np.max(np.abs(now_distance - src_distance * hand_scale)) <= EPS, f'{side}: internal hand geometry is not uniform source scaling')

    return {'case_id': case['id'], 'pose': pose, 'path': str(path.relative_to(EDITION)) if path.is_relative_to(EDITION) else str(path),
            'sha256': sha256(path), 'check_count': check_count,
            'status': 'FAIL' if failures else ('REVIEW_REQUIRED' if review else 'PASS'),
            'failures': failures, 'review_required': review, 'parts': len(em),
            'modified_parts_against_source': modified_parts, 'geometry_deltas_against_source': geometry_values,
            'bounds_u': {'min': all_vertices.min(axis=0).round(9).tolist(), 'max': all_vertices.max(axis=0).round(9).tolist()},
            'max_mirror_error_u': symmetry_max, 'joints': joints, 'nonadjacent_overlaps': overlaps}


def audit_fixture(case, standing, fixture, pose):
    errors = []
    sm, fm = elements(standing), elements(fixture)
    if set(sm) != set(fm):
        return {'case_id': case['id'], 'pose': pose, 'status': 'FAIL', 'failures': ['fixture part set differs']}
    for name in sm:
        if np.max(np.abs(dimensions(sm[name]) - dimensions(fm[name]))) > EPS:
            errors.append(f'{name}: fixture changed local dimensions')
    if pose == 'supine':
        original = np.vstack([vertices(e) for e in sm.values()])
        current = np.vstack([vertices(fm[n]) for n in sm])
        # Supine is a whole-body rigid rotation; pairwise distances are invariant.
        dis_a = np.linalg.norm(original[:, None] - original[None, :], axis=2)
        dis_b = np.linalg.norm(current[:, None] - current[None, :], axis=2)
        if np.max(np.abs(dis_a - dis_b)) > EPS:
            errors.append('supine fixture is not a rigid copy of measurement model')
        length = float(current[:, 2].max() - current[:, 2].min())
        expected_length = float(original[:, 1].max() - original[:, 1].min())
        if abs(length - expected_length) > EPS:
            errors.append('recumbent longitudinal length differs from upright measurement length')
        return {'case_id': case['id'], 'pose': pose, 'status': 'FAIL' if errors else 'PASS',
                'failures': errors, 'recumbent_length_u': length, 'ability_claim': False}

    shift = dimensions(sm['leg_R_thigh'])[1]
    lift = max(0., dimensions(sm['leg_R_thigh'])[2] / 2 - dimensions(sm['pelvis'])[1])
    for side in ('R', 'L'):
        thigh = fm[f'leg_{side}_thigh']
        if np.linalg.norm(basis(thigh)[:, 1] - np.array([0., 0., 1.])) > EPS:
            errors.append(f'{side}: thigh long axis is not horizontal toward front')
        for part in ('shin', 'foot'):
            name = f'leg_{side}_{part}'
            if np.max(np.abs(basis(fm[name]) - basis(sm[name]))) > EPS:
                errors.append(f'{name}: lower leg/foot rotation changed')
        expected_seat_y = float(np.array(sm[f'leg_{side}_thigh']['origin'])[1] - shift - dimensions(sm[f'leg_{side}_thigh'])[2] / 2)
        actual_seat_y = float(vertices(thigh)[:, 1].min())
        if abs(expected_seat_y - actual_seat_y) > EPS:
            errors.append(f'{side}: seat is not the horizontal thigh underside')
    for name in sm:
        if name.startswith('leg_'):
            continue
        expected = vertices(sm[name]) + np.array([0., -shift + lift, 0.])
        if same_vertices(expected, vertices(fm[name])) > EPS:
            errors.append(f'{name}: upper body is not the declared rigid seat translation plus clearance lift')
    seat_y = min(float(vertices(fm[f'leg_{s}_thigh'])[:, 1].min()) for s in ('R', 'L'))
    top_y = float(vertices(fm['head'])[:, 1].max())
    pelvis_y = float(vertices(sm['pelvis'])[:, 1].min())
    standing_top_y = float(vertices(sm['head'])[:, 1].max())
    return {'case_id': case['id'], 'pose': pose, 'status': 'FAIL' if errors else 'PASS', 'failures': errors,
            'seat_y_u': seat_y, 'head_y_u': top_y, 'sitting_height_u': top_y - seat_y,
            'upper_body_clearance_lift_u': lift,
            'standing_head_minus_pelvis_bottom_u': standing_top_y - pelvis_y,
            'support_definition': 'horizontal proximal-thigh underside, rigid uncompressed measurement jig',
            'joint_motion_or_seating_ability_claim': False}


def audit(manifest, manifest_path):
    cases = manifest if isinstance(manifest, list) else manifest['cases']
    allowances = [] if isinstance(manifest, list) else manifest.get('collision_allowances', [])
    source_records, sources, records, fixture_records, pair_records = [], {}, [], [], []
    for key, expected in SOURCE_HASHES.items():
        path = source_path(*key)
        actual = sha256(path), git_blob_sha(path)
        source_records.append({'sex': key[0], 'pose': key[1], 'path': str(path.relative_to(REPO)),
                               'commit': SOURCE_COMMIT, 'sha256': actual[0], 'git_blob_sha1': actual[1],
                               'unchanged': actual == expected})
        sources[key] = read_model(path)
    for case in cases:
        loaded = {}
        for pose, raw in case['models'].items():
            if pose not in ('measurement', 'T', 'seat', 'supine', 'open', 'relaxed_down'):
                continue
            if not raw:
                continue
            path = resolve_path(raw, manifest_path)
            model = read_model(path)
            source_pose = 'open' if pose in ('T', 'open') else case.get('measurement_source_pose', 'relaxed_down')
            if pose == 'seat' and (case.get('seatbase') == 'T' or case.get('seat_source_pose') == 'open'):
                source_pose = 'open'
            source_pose = case.get('pose_sources', {}).get(pose, source_pose)
            if source_pose not in ('open', 'relaxed_down'):
                raise ValueError(f"{case['id']}: invalid source pose {source_pose}")
            loaded[pose] = model
            record = audit_model(case, pose, model, path, sources[case['sex'], source_pose], allowances)
            record['source_pose'] = source_pose
            record['source_sha256'] = SOURCE_HASHES[case['sex'], source_pose][0]
            records.append(record)
        measurement = loaded.get('measurement', loaded.get('relaxed_down'))
        t_model = loaded.get('T', loaded.get('open'))
        if measurement and t_model:
            left, right = elements(measurement), elements(t_model)
            differences = [name for name in left if np.max(np.abs(dimensions(left[name]) - dimensions(right[name]))) > EPS]
            pair_records.append({'case_id': case['id'], 'status': 'FAIL' if differences else 'PASS', 'size_difference_parts': differences})
        for pose in ('seat', 'supine'):
            if pose in loaded and measurement:
                fixture_base = t_model if pose == 'seat' and (case.get('seatbase') == 'T' or case.get('seat_source_pose') == 'open') else measurement
                fixture_records.append(audit_fixture(case, fixture_base, loaded[pose], pose))
    # Hash the inputs again after all reads, so mutation during an audit is visible.
    for record in source_records:
        record['unchanged_after_audit'] = sha256(REPO / record['path']) == record['sha256']
    failures = sum(r['status'] == 'FAIL' for r in records + fixture_records + pair_records)
    review_count = sum(r['status'] == 'REVIEW_REQUIRED' for r in records)
    inputs_ok = all(r['unchanged'] and r['unchanged_after_audit'] for r in source_records)
    status = 'FAIL' if failures or not inputs_ok else 'REVIEW_REQUIRED' if review_count else 'PASS'
    return {'audit_version': 'BODY-R1-independent-geometry-v1', 'status': status,
            'scope': 'Enumerated manifest files only. No exhaustive claim for the continuous parameter domain, animations, mass, physical stability or engine rendering.',
            'method': 'Independent scipy rotations, 15-axis oriented-box SAT, source hash and parameter invariants; no generator import.',
            'tolerance_u': EPS, 'manifest_sha256': sha256(manifest_path) if manifest_path.exists() else None,
            'case_count': len(cases), 'model_count': len(records), 'failed_records': failures,
            'review_required_records': review_count, 'sources': source_records, 'models': records,
            'pose_dimension_pairs': pair_records, 'fixtures': fixture_records,
            'technical_status_is_not_user_adoption': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case-manifest', required=True, type=Path)
    parser.add_argument('--output', default='-', help='JSON output path, or - for stdout')
    args = parser.parse_args()
    manifest_path = args.case_manifest.resolve()
    report = audit(json.loads(manifest_path.read_text(encoding='utf-8')), manifest_path)
    encoded = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    if args.output == '-':
        print(encoded, end='')
    else:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(encoded, encoding='utf-8')
        print(json.dumps({k: report[k] for k in ('status', 'case_count', 'model_count', 'failed_records', 'review_required_records')}, ensure_ascii=False))
    return 1 if report['status'] == 'FAIL' else 2 if report['status'] == 'REVIEW_REQUIRED' else 0


if __name__ == '__main__':
    raise SystemExit(main())
