#!/usr/bin/env python3
"""Author only the six BODY-R5 skeleton representatives.

R4 skeleton and belly controls remain independently editable. These names are
readable example settings, not a three-class body system. No historical file is
written. New arms-down, T and seated fixtures are saved only in BODY-R5.
"""
from __future__ import annotations
import argparse
import copy
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

EDITION = Path(__file__).resolve().parents[1]
R4 = EDITION.parent / 'body-r4'
sys.path.insert(0, str(R4 / 'tools'))
import additional_rules as inherited
import verify_additional as independent

VERSION = 'P01-01-BODY-R5'
BASE_COMMIT = '495d2918afa94d94121449c887861a70cd4ad9da'
POSES = ('measurement', 'T', 'seat')
PRESETS = {
    'wave': {
        'label': 'ウェーブ',
        'parameters': {'shoulder_span': -.6, 'rib_width': -.6, 'rib_depth': -.4,
                       'pelvis_width': .7, 'torso_leg': 0., 'arm_length': 0.},
        'description': {
            'state': '肩と胸郭を控えめにした骨格の代表例。',
            'changed': '肩幅・胸郭幅と奥行き・骨盤幅。',
            'held': '同じ性別内の身長、筋肉量、体脂肪、姿勢、無地。女性のバスト寸法と前方突出。',
            'look': '肩と胸郭に対して骨盤の横幅が目立つこと。肩と上腕の接合。',
        },
    },
    'straight': {
        'label': 'ストレート',
        'parameters': {'shoulder_span': 0., 'rib_width': .2, 'rib_depth': .8,
                       'pelvis_width': 0., 'torso_leg': .25, 'arm_length': 0.},
        'description': {
            'state': '胸郭に前後の厚みを持たせ、胴をやや短くした骨格の代表例。',
            'changed': '胸郭幅と奥行き、胴脚配分。',
            'held': '同じ性別内の身長、筋肉量、体脂肪、姿勢、無地。女性のバスト寸法と前方突出。',
            'look': '真横の胸郭の厚みと、胴の短さ。バストの増量ではないこと。',
        },
    },
    'natural': {
        'label': 'ナチュラル',
        'parameters': {'shoulder_span': .9, 'rib_width': .2, 'rib_depth': 0.,
                       'pelvis_width': 0., 'torso_leg': .7, 'arm_length': .5},
        'description': {
            'state': '肩幅を出し、同じ全高の中で腕と脚をやや長くした骨格の代表例。',
            'changed': '肩幅・胸郭幅・胴脚配分・腕の長さ。腕長0.5は肩から手首を5%延長。',
            'held': '同じ性別内の身長、筋肉量、体脂肪、四肢の断面、掌と指の寸法、姿勢、無地。女性のバスト寸法と前方突出。',
            'look': '肩幅と手首・股下の位置。筋肉や脂肪による太さの差に置き換えていないこと。',
        },
    },
}


def write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def translated(part, delta):
    result = copy.deepcopy(part)
    inherited.translate(result, np.asarray(delta, float))
    return result


def preserve_female_bust(model, standard):
    """Keep effective standard bust size/projection, not merely its input zero.

    R4 torso_leg also scales the old breast local height. For this controlled
    skeleton comparison that would be a confound. A copied standard breast is
    translated with the chest front and chest upper edge, never scaled/rotated.
    """
    result = copy.deepcopy(model)
    parts, source = inherited.base.elems(result), inherited.base.elems(standard)
    if 'breast_R' not in parts:
        return result, {'applied': False}
    delta = np.array([0., parts['chest']['to'][1] - source['chest']['to'][1],
                      parts['chest']['from'][2] - source['chest']['from'][2]])
    for side in ('R', 'L'):
        name = 'breast_' + side
        replacement = translated(source[name], delta)
        parts[name].clear()
        parts[name].update(replacement)
    return result, {'applied': True, 'translation_u': inherited.base.clean(delta),
                    'fixed': ['local_size', 'rotation', 'chest_front_projection',
                              'central_gap', 'upper_chest_relative_attachment'],
                    'source': 'same-pose saved female standard, bust input 0'}


def apply_arm_length(model, value=0.):
    """Scale shoulder-elbow and elbow-wrist distances by 1 + .10*value.

    Shoulder roots, arm cross sections, the upper shoulder overlap cap, all hand
    dimensions and rotations stay fixed. Hand parts translate as one rigid set.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not -1 <= value <= 1:
        raise ValueError('arm_length must be a finite number in [-1,1]; no clamping')
    result = copy.deepcopy(model)
    if value == 0:
        return result, {'input': 0., 'scale': 1., 'zero_geometry_identity': True, 'sides': []}
    parts = inherited.base.elems(result)
    scale = 1. + .10 * value
    rows = []
    for side in ('R', 'L'):
        upper, lower, palm = (parts['arm_' + side + '_upper'], parts['arm_' + side + '_lower'], parts['hand_' + side + '_palm'])
        shoulder, elbow, wrist = (np.asarray(x['origin'], float) for x in (upper, lower, palm))
        ul, ll = float(np.linalg.norm(elbow - shoulder)), float(np.linalg.norm(wrist - elbow))
        new_elbow = shoulder + scale * (elbow - shoulder)
        new_wrist = new_elbow + scale * (wrist - elbow)
        # The small upper-arm cap above its pivot supports the shoulder. Keep it.
        upper['from'][1] = round(float(shoulder[1] + (upper['from'][1] - shoulder[1]) * scale), 12)
        inherited.translate(lower, new_elbow - elbow)
        lower['from'][1] = round(float(new_elbow[1] + (lower['from'][1] - new_elbow[1]) * scale), 12)
        for name, part in parts.items():
            if name.startswith('hand_' + side + '_'):
                inherited.translate(part, new_wrist - wrist)
        rows.append({'side': side, 'shoulder_u': inherited.base.clean(shoulder),
                     'elbow_before_u': inherited.base.clean(elbow), 'elbow_after_u': inherited.base.clean(new_elbow),
                     'wrist_before_u': inherited.base.clean(wrist), 'wrist_after_u': inherited.base.clean(new_wrist),
                     'upper_link_before_u': ul, 'lower_link_before_u': ll,
                     'upper_link_after_u': ul * scale, 'lower_link_after_u': ll * scale,
                     'upper_to_lower_ratio': ul / ll,
                     'shoulder_overlap_cap_unchanged': True})
    return result, {'input': value, 'scale': scale, 'zero_geometry_identity': False, 'sides': rows}


def derive_one(sex, pose='measurement', parameters=None):
    """Produce one controlled skeleton sample; its six inputs are independent."""
    parameters = copy.deepcopy(parameters or {})
    supported = {'shoulder_span', 'rib_width', 'rib_depth', 'pelvis_width', 'torso_leg', 'arm_length'}
    if set(parameters) - supported:
        raise ValueError('Controlled skeleton samples accept only: ' + ', '.join(sorted(supported)))
    arm = parameters.pop('arm_length', 0.)
    model, source_record = inherited.derive_one(sex, pose, 25, **parameters)
    standard, _ = inherited.derive_one(sex, pose, 25)
    model, bust_record = preserve_female_bust(model, standard) if sex == 'F' else (model, {'applied': False})
    before_arm = copy.deepcopy(model)
    model, arm_record = apply_arm_length(model, arm)
    return model, {'source': source_record, 'fixed_bust': bust_record, 'arm_length': arm_record}, before_arm


def measure(model):
    p = inherited.base.elems(model)
    points = np.concatenate([independent.vertices(e) for e in p.values()])
    allhands = np.concatenate([independent.vertices(e) for n, e in p.items() if n.startswith('hand_')])
    m = independent.model_metrics(model)
    m.update(chest_height_u=float(inherited.base.size(p['chest'])[1]),
             abdomen_height_u=float(inherited.base.size(p['abdomen'])[1]),
             chest_and_abdomen_height_u=float(inherited.base.size(p['chest'])[1] + inherited.base.size(p['abdomen'])[1]),
             pelvis_top_y_u=float(p['pelvis']['to'][1]),
             crotch_reference_y_u=float(p['leg_R_thigh']['origin'][1]),
             thigh_length_u=float(inherited.base.size(p['leg_R_thigh'])[1]),
             shin_length_u=float(inherited.base.size(p['leg_R_shin'])[1]),
             shoulder_to_elbow_u=float(np.linalg.norm(np.asarray(p['arm_R_lower']['origin']) - p['arm_R_upper']['origin'])),
             elbow_to_wrist_u=float(np.linalg.norm(np.asarray(p['hand_R_palm']['origin']) - p['arm_R_lower']['origin'])),
             lowest_hand_y_u=float(allhands[:, 1].min()),
             floor_min_y_u=float(points[:, 1].min()),
             world_bounds_u=[points.min(0).tolist(), points.max(0).tolist()])
    m['arm_link_ratio'] = m['shoulder_to_elbow_u'] / m['elbow_to_wrist_u']
    m['shoulder_to_wrist_chain_u'] = m['shoulder_to_elbow_u'] + m['elbow_to_wrist_u']
    return m


def independent_invariants(model, before_arm, standard, parameters, pose):
    p, b, s = map(inherited.base.elems, (model, before_arm, standard))
    errors = []
    factor = 1. + .10 * parameters.get('arm_length', 0.)
    for name in p:
        if not name.startswith(('arm_', 'hand_')):
            for field in ('from', 'to', 'origin', 'rotation'):
                if not np.allclose(p[name][field], b[name][field], atol=1e-10, rtol=0):
                    errors.append('arm length changed unrelated geometry ' + name + '/' + field)
    for side in ('R', 'L'):
        up, lo, hand = 'arm_' + side + '_upper', 'arm_' + side + '_lower', 'hand_' + side + '_palm'
        if p[up]['origin'] != b[up]['origin']:
            errors.append('arm length moved shoulder pivot ' + side)
        for name in (up, lo):
            if not np.allclose(inherited.base.size(p[name])[[0, 2]], inherited.base.size(b[name])[[0, 2]], atol=1e-10, rtol=0):
                errors.append('arm length changed cross section ' + name)
            if p[name]['rotation'] != b[name]['rotation']:
                errors.append('arm length changed pose ' + name)
        for name in p:
            if name.startswith('hand_' + side + '_'):
                if not np.allclose(inherited.base.size(p[name]), inherited.base.size(b[name]), atol=1e-10, rtol=0) or p[name]['rotation'] != b[name]['rotation']:
                    errors.append('arm length changed hand size/pose ' + name)
        for first, second in ((up, lo), (lo, hand)):
            old = float(np.linalg.norm(np.asarray(b[second]['origin']) - b[first]['origin']))
            new = float(np.linalg.norm(np.asarray(p[second]['origin']) - p[first]['origin']))
            if abs(new - factor * old) > 1e-9:
                errors.append('arm link scaling mismatch ' + first)
    if 'breast_R' in p:
        for side in ('R', 'L'):
            name = 'breast_' + side
            if not np.allclose(inherited.base.size(p[name]), inherited.base.size(s[name]), atol=1e-10, rtol=0) or p[name]['rotation'] != s[name]['rotation']:
                errors.append('female bust size/angle changed ' + side)
            a = independent.model_metrics(model)['breasts'][side]['front_projection_u']
            z = independent.model_metrics(standard)['breasts'][side]['front_projection_u']
            if abs(a - z) > 1e-9:
                errors.append('female bust projection changed ' + side)
    # Natural has no pelvis-width input: its complete limb cross sections must
    # match the standard; changing only length never makes it more muscular.
    if parameters.get('arm_length', 0.) > 0 and not parameters.get('pelvis_width', 0.):
        for name in p:
            if name.startswith(('arm_', 'leg_')):
                if not np.allclose(inherited.base.size(p[name])[[0, 2]], inherited.base.size(s[name])[[0, 2]], atol=1e-9, rtol=0):
                    errors.append('natural limb cross section changed ' + name)
    mm = measure(model)
    if abs(mm['floor_min_y_u']) > 1e-8:
        errors.append('body leaves floor plane')
    if mm['lowest_hand_y_u'] <= 0:
        errors.append('hand reaches or crosses floor')
    if pose == 'measurement' and abs(mm['stature_u'] - independent.model_metrics(standard)['stature_u']) > 1e-8:
        errors.append('skeleton comparison changes stature')
    return {'pass': not errors, 'errors': errors, 'arm_factor': factor,
            'fixed_inputs': {'age': 25, 'height': 0, 'muscle': 0, 'flesh': 0, 'belly': 0, 'bust': 0},
            'same_stature_scope': 'within each sex; retained male/female standards differ',
            'metrics': mm}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--replace', action='store_true', help='Replace this explicitly enumerated six-example R5 output only.')
    args = parser.parse_args()
    planned = [EDITION / 'models' / f'R5-{sex}-{key}__{pose}.bbmodel' for sex in ('M', 'F') for key in PRESETS for pose in POSES]
    if not args.replace and any(p.exists() for p in planned):
        raise FileExistsError('R5 skeleton originals exist; use --replace only for this selective revision')
    pool = []
    for sex in ('M', 'F'):
        for key, preset in PRESETS.items():
            case = {'id': f'R5-{sex}-{key}', 'sex': sex, 'age': 25, 'label': preset['label'],
                    'parameters': copy.deepcopy(preset['parameters']),
                    'fixed_inputs': {'height': 0., 'muscle': 0., 'flesh': 0., 'belly': 0., 'bust': 0.},
                    'role': 'readable skeleton representative; independent controls remain available',
                    'description': copy.deepcopy(preset['description']), 'models': {}, 'model_files': {}}
            for pose in POSES:
                model, record, before = derive_one(sex, pose, case['parameters'])
                pool.append((case, pose, model, record, before))
    layout = inherited.extended_layout(model for _, _, model, _, _ in pool)
    layout.update(version='BODY-R5-SKELETON-UV', purpose='six new skeleton representatives only')
    write(EDITION / 'data/skeleton-atlas-layout.json', layout)
    cases = {}
    measurements, audits, edits = [], [], []
    for case, pose, model, record, before in pool:
        model, uv, png = inherited.base.apply_atlas(model, layout)
        model['name'] = f'LifeRP {VERSION} {case["id"]} {pose}'
        model['model_identifier'] = case['id'].lower().replace('-', '_') + '_' + pose.lower()
        model['textures'][0]['name'] = model['textures'][0]['name'].replace('BODY-R1', 'BODY-R5-skeleton')
        path = EDITION / 'models' / f'{case["id"]}__{pose}.bbmodel'
        write(path, model)
        rel = str(path.relative_to(EDITION))
        case['models'][pose] = rel
        case['model_files'][pose] = {'path': rel, 'sha256': sha(path)}
        if pose == 'measurement':
            (EDITION / 'textures' / (case['id'] + '-plain.png')).write_bytes(png)
        actual = json.loads(path.read_text())
        audit = independent.audit_model(case, pose, path, model=actual)
        standard, _ = inherited.derive_one(case['sex'], pose, 25)
        inv = independent_invariants(actual, before, standard, case['parameters'], pose)
        audit['R5_invariants'] = inv
        audit['pass'] = audit['pass'] and inv['pass']
        audit['errors'] += inv['errors']
        audits.append(audit)
        measurements.append({'case_id': case['id'], 'pose': pose, 'parameters': copy.deepcopy(case['parameters']),
                             'model_path': rel, 'sha256': sha(path), **measure(actual)})
        edits.append({'case_id': case['id'], 'pose': pose, 'record': record})
        cases[case['id']] = case
    cross_pose = []
    for cid, case in cases.items():
        sizes = []
        for pose in POSES:
            model = json.loads((EDITION / case['models'][pose]).read_text())
            sizes.append({n: inherited.base.size(e) for n, e in inherited.base.elems(model).items()})
        errors = [name for name in sizes[0] if any(not np.allclose(sizes[0][name], sample[name], atol=1e-9, rtol=0) for sample in sizes[1:])]
        cross_pose.append({'case_id': cid, 'pass': not errors, 'different_local_sizes': errors})
    # Zero must be a no-op for the new arm control; explicit intermediate values
    # also preserve the shoulder root, cross sections and upper/lower link ratio.
    control_checks = []
    for sex in ('M', 'F'):
        standard, _ = inherited.derive_one(sex, 'measurement', 25)
        for value in (-1., -.5, 0., .25, .5, .75, 1.):
            result, _ = apply_arm_length(standard, value)
            inv = independent_invariants(result, standard, standard, {'arm_length': value}, 'measurement')
            same = result == standard
            control_checks.append({'sex': sex, 'arm_length': value, 'zero_identity': same if value == 0 else None,
                                   'pass': inv['pass'] and (same if value == 0 else True), 'errors': inv['errors']})
    rejects = []
    for value in (True, float('nan'), -1.01, 1.01, '0.5'):
        try:
            apply_arm_length(standard, value)
            rejects.append({'input': repr(value), 'rejected': False})
        except ValueError as exc:
            rejects.append({'input': repr(value), 'rejected': True, 'reason': str(exc)})
    failures = [r for r in audits if not r['pass']]
    passed = not failures and all(r['pass'] for r in cross_pose + control_checks) and all(r['rejected'] for r in rejects)
    write(EDITION / 'data/skeleton-cases.json', {'version': VERSION, 'base_commit': BASE_COMMIT,
          'case_count': len(cases), 'new_original_count': len(planned), 'case_names_are_examples_not_classes': True,
          'cases': list(cases.values())})
    write(EDITION / 'data/skeleton-measurements.json', {'version': VERSION, 'unit': '1 block = 1 m = 16 u', 'values': measurements})
    flat_keys = [k for k, value in measurements[0].items() if isinstance(value, (str, int, float))]
    with (EDITION / 'data/skeleton-measurements.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=flat_keys)
        writer.writeheader()
        writer.writerows({k: row.get(k) for k in flat_keys} for row in measurements)
    write(EDITION / 'data/skeleton-edits.json', {'version': VERSION, 'cases': edits})
    write(EDITION / 'proof/skeleton-audit.json', {'version': VERSION, 'base_commit': BASE_COMMIT,
          'status': 'PASS' if passed else 'FAIL', 'case_count': len(cases), 'saved_original_count': len(planned),
          'model_reviews': audits, 'pose_local_dimension_consistency': cross_pose,
          'arm_control_finite_checks': control_checks, 'rejected_inputs': rejects,
          'scope': 'Six explicit adult skeleton examples, three static fixtures each. No continuous-domain or dynamic-motion guarantee.',
          'historical_models_written': False, 'failures': [{'case_id': r['case_id'], 'pose': r['pose'], 'errors': r['errors']} for r in failures]})
    print(json.dumps({'status': 'PASS' if passed else 'FAIL', 'cases': len(cases), 'models': len(planned),
                      'failures': [{'case_id': r['case_id'], 'pose': r['pose'], 'errors': r['errors']} for r in failures]}, ensure_ascii=False))
    if not passed:
        raise AssertionError('Skeleton originals require correction before publication')


if __name__ == '__main__':
    main()
