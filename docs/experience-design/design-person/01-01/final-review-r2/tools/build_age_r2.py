#!/usr/bin/env python3
"""Add only missing age/height/composition intersections to saved R1 bodies.

The 51 R1 age cases remain read-only. Fourteen new candidate cases receive
measurement/seat originals; one failed input receives a measurement diagnostic.
This is design-authoring tooling, never a MOD/runtime implementation.
"""
from __future__ import annotations
import copy, csv, hashlib, importlib.util, itertools, json, math, os, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parents[1]
P01 = HERE.parent
R1 = P01 / 'final-review-r1'
REPO = next(p for p in HERE.parents if (p / '.git').exists())
sys.path.insert(0, str(R1 / 'tools'))
import final_geometry as geo
import uv_audit as uv
import measure_models as measurements
import build_postures as collision


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


age_rules = module('final_r2_age_source', R1 / 'tools/build_age.py')
composition = module('final_r2_current_composition', P01 / 'body-r3/tools/composition_rules.py')
bust_rules = module('final_r2_explicit_bust_domain', HERE / 'tools/build_bust_r2.py')
base = composition.base
independent = composition.r2.independent
EPS = 1e-8


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    def scalar(item):
        if isinstance(item, np.ndarray):
            return item.tolist()
        if isinstance(item, np.generic):
            return item.item()
        raise TypeError(type(item).__name__)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False, default=scalar) + '\n')


def rel(path):
    return str(Path(path).resolve().relative_to(REPO))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def explicit_parameters(parameters):
    values = {name: 0.0 for name in base.AXES}
    values.update(parameters)
    if set(values) != set(base.AXES):
        raise ValueError('unknown shape input')
    if any(not math.isfinite(v) or abs(v) > 1 for v in values.values()):
        raise ValueError('nonfinite/out-of-range shape input; no clamping')
    return values


def apply_current_delta(source, sex, age, pose, before, after):
    """Only apply R3 requested-minus-source nonbreast coordinate deltas."""
    original, _ = composition.derive_one(sex, pose, age, **before)
    requested, rule_record = composition.derive_one(sex, pose, age, **after)
    old, new = geo.elems(original), geo.elems(requested)
    model = copy.deepcopy(source)
    changes = []
    for element in model['elements']:
        name = element['name']
        if name.startswith('breast_'):
            continue
        d = {}
        for key in ('from', 'to', 'origin'):
            delta = np.asarray(new[name][key]) - old[name][key]
            if np.max(np.abs(delta)) > 1e-10:
                element[key] = (np.asarray(element[key]) + delta).tolist()
                d[key] = delta.tolist()
        if d:
            changes.append({'element': name, 'coordinate_delta_u': d})
        assert element['rotation'] == geo.elems(source)[name]['rotation']
    return model, {'current_rules': rel(P01 / 'body-r3/tools/composition_rules.py'),
                   'method': 'saved R1 age source plus current R3 requested-minus-source geometry delta; breast excluded',
                   'before_parameters': before, 'after_parameters': after,
                   'nonbreast_pose_rotations_unchanged': True,
                   'changes': changes,
                   'current_rule_record': rule_record}


def audit_geometry(model, source, sex, age, height, pose, expected_h):
    m, sm = geo.elems(model), geo.elems(source)
    points = np.vstack([independent.vertices(e) for e in model['elements']])
    failures = []
    if set(m) != set(sm) or {e['uuid'] for e in m.values()} != {e['uuid'] for e in sm.values()}:
        failures.append('part IDs changed')
    if any(e['rotation'] != sm[n]['rotation'] for n, e in m.items() if not n.startswith('breast_')):
        failures.append('nonbreast pose changed')
    if not all(np.min(np.asarray(e['to']) - e['from']) > 0 for e in m.values()):
        failures.append('nonpositive part size')
    floors = {s: float(independent.vertices(m[f'leg_{s}_foot'])[:, 1].min()) for s in ('R', 'L')}
    if any(abs(v) > EPS for v in floors.values()):
        failures.append('foot off floor')
    head_forward = independent.basis(m['head']) @ np.array([0., 0., -1.])
    if not np.allclose(head_forward, [0., 0., -1.], atol=EPS, rtol=0):
        failures.append('head is not forward')
    if pose == 'measurement' and abs(float(points[:, 1].max() - points[:, 1].min()) - expected_h) > EPS:
        failures.append('height changed by body composition')
    dimension_errors = composition.r2.dimensional_reasons(model, sex, age)
    failures.extend(dimension_errors)
    joints = []
    joint_pairs = {frozenset(pair) for pair in independent.required_joints(m)}
    for a, b in independent.required_joints(m):
        overlap = independent.sat_overlap(m[a], m[b])
        rank = independent.contact_dimension(m[a], m[b]) if abs(overlap) < 1e-7 else (3 if overlap > 0 else -1)
        connected = overlap >= -1e-7 and rank >= 2
        joints.append({'parts': [a, b], 'sat_overlap_u': overlap, 'contact_dimension': rank, 'connected': connected})
        if not connected:
            failures.append('disconnected joint: ' + a + '/' + b)
    overlaps = []
    for a, b in itertools.combinations(m, 2):
        if frozenset((a, b)) in joint_pairs:
            continue
        if any(a.startswith('hand_' + s) and b.startswith('hand_' + s) for s in ('R', 'L')):
            continue  # Each complete saved hand is only translated, never reshaped.
        depth = independent.sat_overlap(m[a], m[b])
        if depth <= 1e-7:
            continue
        detail = None
        if a.startswith('breast_') or b.startswith('breast_'):
            detail = collision.overlap_detail(m[a], m[b], m['chest'])
        contained = bool(detail and detail.get('inside_chest'))
        overlaps.append({'parts': [a, b], 'sat_overlap_u': depth,
                         'entire_intersection_inside_chest': contained,
                         'intersection_detail': detail})
        if not contained:
            failures.append('external nonjoint intersection: ' + a + '/' + b)
    mirrors = []
    for name, element in m.items():
        peer = name.replace('_R_', '_L_') if '_R_' in name else ('breast_L' if name == 'breast_R' else None)
        if peer:
            error = independent.same_vertices(independent.vertices(element) * [-1, 1, 1], independent.vertices(m[peer]))
            mirrors.append({'part': name, 'error_u': error})
            if error > 1e-7:
                failures.append('left-right mirror failure: ' + name)
    bust = geo.audit_bust(model) if sex == 'F' else None
    if bust and not bust['pass']:
        failures.extend(bust['failures'])
    return {'pass': not failures, 'failures': failures, 'floor_y_u': floors,
            'head_forward': head_forward.tolist(), 'joint_checks': joints,
            'nonjoint_intersections': overlaps, 'mirror_checks': mirrors,
            'dimensional_failures': dimension_errors, 'bust': bust,
            'world_bounds_u': [points.min(0).tolist(), points.max(0).tolist()],
            'scope': 'finite saved static originals only; no continuous-domain or dynamic-contact approval'}


def transformed_model(source, sex, age, pose, previous, requested, inset=None):
    model, delta = apply_current_delta(source, sex, age, pose, previous, requested)
    bust_record = None
    bust_inputs = None
    if sex == 'F':
        bust_inputs, stage = age_rules.age_bust_inputs(age, 2.20 if age >= 16 else None)
        if inset is not None:
            bust_inputs['front_inset_u'] = inset
        model, bust_record = geo.apply_bust(model, **bust_inputs)
        bust_record['age_stage'] = stage
        bust_record['anchor_domain'] = bust_rules.anchor_domain(geo.elems(model)['chest'], **{k: bust_inputs[k] for k in ('edge_u', 'yaw_deg', 'pitch_deg')})
        bust_record['explicit_front_inset_override_u'] = inset
    model, body_uv = uv.add_changed_face_texture(model)
    bust_uv = None
    if sex == 'F':
        model, bust_uv = uv.add_bust_texture(model)
    return model, delta, bust_inputs, bust_record, {'body': body_uv, 'bust': bust_uv}


def build_cases():
    index = {c['id']: c for c in read(R1 / 'data/age-cases.json')['cases']}
    sources = {}
    cases = []
    diagnostic = []
    specs = []
    for sex in ('M', 'F'):
        for age in (6, 16, 70):
            for sign in (-1, 1):
                height_name = 'low' if sign < 0 else 'high'
                amount_name = 'lean' if sign < 0 else 'mass'
                specs.append({'id': f'age-{sex}-{age}-{height_name}-{amount_name}',
                              'source_id': f'AGE-{sex}-{age}-{height_name}', 'sex': sex, 'age': age,
                              'parameters': {'height': sign, 'muscle': sign, 'flesh': sign},
                              'group': 'age_height_composition',
                              'label_ja': f'{sex} {age}歳・' + ('低身長・筋肉/脂肪とも少' if sign < 0 else '高身長・筋肉/脂肪とも多')})
    specs += [
        {'id': 'age-M-16-low-lean-skeleton-end', 'source_id': 'AGE-M-16-low', 'sex': 'M', 'age': 16,
         'parameters': {'height': -1, 'muscle': -1, 'flesh': -1, 'shoulder': -1, 'thorax': -1, 'hip': -1, 'leg_ratio': 1},
         'group': 'age_height_composition_skeleton', 'label_ja': 'M 16歳・低身長細身＋狭幅/薄胸/狭腰/脚長配分'},
        {'id': 'age-M-70-high-mass-skeleton-end', 'source_id': 'AGE-M-70-high', 'sex': 'M', 'age': 70,
         'parameters': {'height': 1, 'muscle': 1, 'flesh': 1, 'shoulder': 1, 'thorax': 1, 'hip': 1, 'leg_ratio': -1},
         'group': 'age_height_composition_skeleton', 'label_ja': 'M 70歳・高身長量感＋広幅/厚胸/広腰/胴長配分'},
    ]
    for spec in specs:
        sex, age = spec['sex'], spec['age']
        source_case = index[spec['source_id']]
        previous = explicit_parameters(source_case['parameters'])
        requested = explicit_parameters(spec['parameters'])
        row = {**copy.deepcopy(spec), 'parameters': requested, 'body_parameters': requested,
               'source_parameters': previous, 'models': {}, 'sources': {}, 'model_files': {}, 'checks': {},
               'version': 'P01-01-FINAL-REVIEW-R2', 'formal_adoption': False,
               'appearance_status': '要判断', 'implicit_input_adjustment': False,
               'unmodified_existing_case': False}
        expected_h = base.age_values(sex, age)['H'] + requested['height'] * base.height_span(age)[0 if requested['height'] < 0 else 1]
        special = spec['id'] == 'age-F-16-low-lean'
        for pose in ('measurement', 'seat'):
            source_path = (R1 / source_case['models'][pose]).resolve()
            source_hash = sha(source_path)
            assert source_hash == source_case['model_files'][pose]['sha256']
            sources[rel(source_path)] = source_hash
            source = read(source_path)
            if special and pose == 'measurement':
                failed, delta, inputs, bust_record, uv_record = transformed_model(source, sex, age, pose, previous, requested)
                failed_audit = audit_geometry(failed, source, sex, age, requested['height'], pose, expected_h)
                assert not failed_audit['pass'] and not bust_record['audit']['pass']
                failed['name'] = 'LifeRP FINAL-R2 age-F-16-low-lean-default-anchor REJECTED'
                failed['model_identifier'] = 'liferp_r2_age_f_16_low_lean_default_anchor_rejected'
                target = HERE / 'diagnostics/age-F-16-low-lean-default-anchor-REJECTED.bbmodel'
                write(target, failed)
                uv_result = uv.audit_model(target)
                assert uv_result['pass']
                diagnostic.append({'id': 'age-F-16-low-lean-default-anchor-REJECTED', 'sex': sex, 'age': age,
                    'parameters': requested, 'bust_inputs': inputs, 'model_path': rel(target), 'sha256': sha(target),
                    'status': '未成立・候補へ含めない', 'source': rel(source_path), 'source_sha256': source_hash,
                    'audit': failed_audit, 'bust_record': bust_record,
                    'reason_ja': '一辺・方向は成立域に入るが年齢既定の基準角Zが深すぎる。背面へ0.024693176789u出る。サイズは縮めずこの入力を不成立として残す。'})
            model, delta, inputs, bust_record, uv_record = transformed_model(source, sex, age, pose, previous, requested, .12 if special else None)
            model['name'] = 'LifeRP FINAL-R2 ' + spec['id'] + ' ' + pose
            model['model_identifier'] = 'liferp_r2_' + spec['id'].replace('-', '_').lower() + '_' + pose
            target = HERE / 'models' / (spec['id'] + '__' + pose + '.bbmodel')
            write(target, model)
            saved = read(target)
            audit = audit_geometry(saved, source, sex, age, requested['height'], pose, expected_h)
            uv_result = uv.audit_model(target)
            audit['uv'] = {k: v for k, v in uv_result.items() if k != 'rows'}
            if not audit['pass'] or not uv_result['pass']:
                raise ValueError((spec['id'], pose, audit['failures'], uv_result.get('issues')))
            row['models'][pose] = rel(target)
            row['model_files'][pose] = {'path': rel(target), 'sha256': sha(target)}
            row['sources'][pose] = {'path': rel(source_path), 'sha256': source_hash}
            row['checks'][pose] = {'audit': audit, 'delta': delta, 'bust': bust_record, 'uv_authoring': uv_record}
            if inputs:
                row['bust_inputs'] = inputs
        row['numeric_status'] = '確認済み（保存した有限代表）'
        if special:
            row['explicit_candidate_change'] = {'front_inset_u': .12, 'previous_front_inset_u': diagnostic[-1]['bust_inputs']['front_inset_u'],
                'same_edge_and_orientation': True, 'before_diagnostic_id': diagnostic[-1]['id'],
                'decision_ja': '基準角Zを胸郭前面から内側0.12uに明示指定。胸郭・一辺・開き・面角は変えない。年齢既定規則の自動補正ではない。'}
        row['measurement'] = measurements.measure_case(row, HERE)
        cases.append(row)
    assert all(sha(REPO / p) == h for p, h in sources.items())
    write(HERE / 'data/age-cases.json', {'edition': 'P01-01-FINAL-REVIEW-R2', 'cases': cases,
          'new_case_count': len(cases), 'new_candidate_original_count': sum(len(c['models']) for c in cases),
          'unchanged_r1_case_count': 51, 'unchanged_source_file_count': len(sources), 'unchanged_source_hashes': sources,
          'all_originals_regenerated': False, 'all_parameter_combinations_verified': False,
          'all_candidate_numeric_checks_pass': True, 'all_candidate_appearance_checks_adopted': False})
    write(HERE / 'data/age-rejected-inputs.json', {'cases': diagnostic, 'new_diagnostic_original_count': len(diagnostic),
          'not_in_candidate_catalog': True, 'input_values_not_clamped': True})
    rows = [c['measurement'] for c in cases]
    write(HERE / 'data/age-measurements.json', {'values': rows, 'unit': '1 block = 1 m = 16 u',
          'method': 'read-back of the saved measurement and seat originals; independent of requested height labels'})
    with (HERE / 'data/age-inputs-measurements.csv').open('w', encoding='utf-8-sig', newline='') as f:
        fields = ['id', 'sex', 'age', *base.AXES, 'bust_edge_u', 'bust_yaw_deg', 'bust_pitch_deg', 'bust_front_inset_u',
                  'height_u', 'head_u', 'head_count', 'static_sitting_height_u', 'measurement_model', 'seat_model', 'status']
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for c in cases:
            mm = c['measurement']; bi = c.get('bust_inputs', {})
            writer.writerow({'id': c['id'], 'sex': c['sex'], 'age': c['age'], **c['parameters'],
                'bust_edge_u': bi.get('edge_u'), 'bust_yaw_deg': bi.get('yaw_deg'), 'bust_pitch_deg': bi.get('pitch_deg'),
                'bust_front_inset_u': bi.get('front_inset_u'), 'height_u': mm['height_or_length_u'],
                'head_u': mm['head_height_u'], 'head_count': mm['head_count'], 'static_sitting_height_u': mm['static_sitting_height_u'],
                'measurement_model': c['models']['measurement'], 'seat_model': c['models']['seat'], 'status': '数値成立・外観要判断'})
    return cases, diagnostic


def continuity_probe():
    """Finite convergence probes around every existing age/height control point."""
    def neutral_probe(sex, age, height):
        # The retired R2 breast-rear trimming function rejects the first tiny
        # post-age-10 legacy slab. It is not part of the current v09 design and
        # must not be called to evaluate nonbreast continuity. Current neutral
        # nonbreast geometry = the retained R1 age rules + the explicit R2 knee
        # envelope below; R3 muscle/fat deltas are zero at neutral inputs.
        model, _ = base.derive(sex, 'open', age, height=height)
        es = geo.elems(model)
        edge = composition.r2.KNEE_EDGE_MARGIN * base.age_values(sex, age)['limb']
        for side in ('R', 'L'):
            thigh, shin = es[f'leg_{side}_thigh'], es[f'leg_{side}_shin']
            width = max(base.size(thigh)[0], base.size(shin)[0] + 2 * edge)
            centre = (thigh['from'][0] + thigh['to'][0]) / 2
            low = shin['to'][0] + edge - width / 2
            high = shin['from'][0] - edge + width / 2
            target = max(low, min(high, centre))
            thigh['from'][0] = round(float(target - width / 2), 12)
            thigh['to'][0] = round(float(target + width / 2), 12)
        return model

    anchors = [0, .5, 3, 6, 10, 16, 25, 70, 100]
    delta_big, delta_small = .001, .00001
    rows = []
    checks = []
    for sex in ('M', 'F'):
        for height in (-1., 0., 1.):
            for age in anchors:
                # Always T, so the age-three measuring-fixture switch does not
                # masquerade as a morphology discontinuity.
                centre = neutral_probe(sex, age, height)
                middle = geo.elems(centre)
                for sign in (-1, 1):
                    if not 0 <= age + sign * delta_big <= 100:
                        continue
                    distances = []
                    for step in (delta_big, delta_small):
                        near_age = age + sign * step
                        near = neutral_probe(sex, near_age, height)
                        es = geo.elems(near)
                        error = max(float(np.max(np.abs(np.asarray(es[n][key]) - middle[n][key])))
                                    for n in middle if not n.startswith('breast_') for key in ('from', 'to', 'origin', 'rotation'))
                        distances.append(error)
                    # C0 convergence is tested, not equal growth slopes.
                    passed = distances[1] <= distances[0] * .021 + 1e-9 and distances[1] < .001
                    row = {'sex': sex, 'height_input': height, 'anchor_age': age, 'side': 'below' if sign < 0 else 'above',
                           'large_step_year': delta_big, 'small_step_year': delta_small,
                           'large_step_max_nonbreast_coordinate_delta_u': distances[0],
                           'small_step_max_nonbreast_coordinate_delta_u': distances[1],
                           'pass': passed, 't_pose_for_morphology_comparison': True}
                    if sex == 'F':
                        # Inputs from the age mapping converge too. Infeasible
                        # standard-size combinations are separately labelled;
                        # they are never silently made into accepted models.
                        a0, _ = age_rules.age_bust_inputs(age)
                        values = []
                        for step in (delta_big, delta_small):
                            a1, _ = age_rules.age_bust_inputs(age + sign * step)
                            values.append(max(abs(a1[k] - a0[k]) for k in a0))
                        row['bust_input_large_step_delta'] = values[0]
                        row['bust_input_small_step_delta'] = values[1]
                        row['bust_mapping_converges'] = values[1] <= values[0] * .021 + 1e-10
                        row['pass'] = row['pass'] and row['bust_mapping_converges']
                    rows.append(row)
                H = base.age_values(sex, age)['H'] + height * base.height_span(age)[0 if height < 0 else 1]
                actual = float(max(independent.vertices(e)[:, 1].max() for n, e in middle.items() if not n.startswith('breast_')))
                nonbreast = {'positive': all(np.min(np.asarray(e['to']) - e['from']) > 0 for n, e in middle.items() if not n.startswith('breast_')),
                            'height_matches': abs(actual - H) < EPS,
                            'gaze_forward': np.allclose(independent.basis(middle['head']) @ [0, 0, -1], [0, 0, -1], atol=EPS, rtol=0)}
                chest_record = None
                if sex == 'F':
                    inp, _ = age_rules.age_bust_inputs(age)
                    _, chest_record = geo.apply_bust(centre, **inp)
                checks.append({'sex': sex, 'age': age, 'height_input': height, 'expected_H_u': H, 'actual_H_u': actual,
                    'nonbreast_checks': {k: bool(v) for k, v in nonbreast.items()}, 'nonbreast_pass': all(nonbreast.values()),
                    'default_bust_inputs': chest_record['inputs'] if chest_record else None,
                    'default_bust_pass': chest_record['audit']['pass'] if chest_record else None,
                    'default_bust_failures': chest_record['audit']['failures'] if chest_record else [],
                    'not_an_exported_or_accepted_case': True})
    if not all(r['pass'] for r in rows) or not all(c['nonbreast_pass'] for c in checks):
        write(HERE / 'data/age-continuity-failure.json', {'probes': rows, 'anchors': checks})
        raise ValueError('age boundary convergence/height probe failed')
    # A neutral older body is identical to the neutral adult. The R1 saved
    # older example's muscle/fat values remain an individual choice.
    older = []
    for sex in ('M', 'F'):
        adult = neutral_probe(sex, 25, 0)
        adult_e = geo.elems(adult)
        for age in (70, 100):
            model = neutral_probe(sex, age, 0)
            maximum = max(float(np.max(np.abs(np.asarray(e[k]) - adult_e[e['name']][k])))
                          for e in model['elements'] if not e['name'].startswith('breast_') for k in ('from', 'to', 'origin', 'rotation'))
            older.append({'sex': sex, 'age': age, 'all_body_inputs_zero': True,
                          'maximum_nonbreast_geometry_difference_from_age25_u': maximum,
                          'pass': maximum < EPS, 'posture_automatically_changed': False})
    assert all(x['pass'] for x in older)
    output = {'edition': 'P01-01-FINAL-REVIEW-R2', 'anchors': checks, 'boundary_probes': rows,
              'boundary_probe_count': len(rows), 'anchor_shape_count': len(checks),
              'all_boundary_convergence_checks_pass': True, 'old_age_neutral_comparisons': older,
              'rules_are_C0_piecewise_continuous': True, 'equal_growth_slopes_claimed': False,
              'standard_bust_feasibility_is_not_implied_by_continuity': True,
              'default_bust_failed_anchor_count': sum(c['default_bust_pass'] is False for c in checks),
              'whole_continuous_multiaxis_domain_verified': False,
              'model_export_policy': 'No duplicate ±epsilon models are exported; saved control-point originals plus numerical convergence records are retained.'}
    write(HERE / 'data/age-boundary-audit.json', output)
    return output


def comparison_plan(cases, diagnostic):
    groups = []
    index = {c['id']: c for c in read(R1 / 'data/age-cases.json')['cases']}
    for sex in ('M', 'F'):
        for age in (6, 16, 70):
            rows = []
            for end, typ in [('low', 'lean'), ('high', 'mass')]:
                old = index[f'AGE-{sex}-{age}-{end}']
                new = next(c for c in cases if c['id'] == f'age-{sex}-{age}-{end}-{typ}')
                rows += [{'id': old['id'], 'label_ja': ('低身長' if end == 'low' else '高身長') + '・R1体格',
                          'model': rel((R1 / old['models']['measurement']).resolve()), 'reused': True},
                         {'id': new['id'], 'label_ja': new['label_ja'], 'model': new['models']['measurement'], 'reused': False}]
            groups.append({'id': f'age-{sex}-{age}-composition-comparison', 'sex': sex, 'age': age,
                'panels': rows, 'views': ['front', 'side'], 'same_camera': {'span_u': 34, 'center_u': [0, 16, 0], 'width': 600, 'height': 900},
                'read_ja': '同じ身長のR1原本とR2の筋肉/脂肪端を隣接表示。年齢差を成人一律縮小と取り違えない。'})
    before = diagnostic[0]
    after = next(c for c in cases if c['id'] == 'age-F-16-low-lean')
    groups.append({'id': 'age-F-16-low-lean-anchor-before-after',
        'panels': [{'id': before['id'], 'model': before['model_path'], 'label_ja': '年齢既定基準角・未成立'},
                   {'id': after['id'], 'model': after['models']['measurement'], 'label_ja': '基準角Zのみ明示変更・候補'}],
        'views': ['side', 'back', 'oblique', 'lower_oblique'], 'section_required': True,
        'read_ja': '一辺2.20u、開き8°、面角71°は同一。胸郭前面からの基準角Zだけ0.161215u→0.120000u。背面の外れと修正後余白を断面で示す。'})
    for cid, parent in [('age-M-16-low-lean-skeleton-end', 'age-M-16-low-lean'), ('age-M-70-high-mass-skeleton-end', 'age-M-70-high-mass')]:
        a, b = [next(c for c in cases if c['id'] == ident) for ident in (parent, cid)]
        groups.append({'id': cid + '-comparison', 'panels': [{'id': c['id'], 'model': c['models']['measurement'], 'label_ja': c['label_ja']} for c in (a, b)],
                       'views': ['front', 'side'], 'same_camera': {'span_u': 34, 'center_u': [0, 16, 0], 'width': 600, 'height': 900},
                       'read_ja': '年齢・身長・筋肉・脂肪は固定し、肩/胸郭奥行/腰/胴脚配分の端を重ねた時の接合を比較。'})
    write(HERE / 'data/age-comparisons.json', {'groups': groups, 'candidate_case_ids': [c['id'] for c in cases],
        'first_read': ['age-F-16-low-lean-anchor-before-after', 'age-M-6-composition-comparison', 'age-F-70-composition-comparison'],
        'standard_r1_age51_files_are_read_only': True})


def render_one_age(task):
    import render_final
    path, out, view = task
    record = render_final.render_model(path, out, view, variant='plain', supersample=1)
    return {'path': rel(out), **record}


def build_figures():
    """Render the actual 29 new originals/reused comparisons, never substitutes."""
    from concurrent.futures import ProcessPoolExecutor
    from PIL import Image, ImageDraw, ImageFont
    font_path = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    font_bold = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
    ft = lambda n: ImageFont.truetype(font_path, n)
    fb = lambda n: ImageFont.truetype(font_bold, n)
    r1_cases = {c['id']: c for c in read(R1 / 'data/age-cases.json')['cases']}
    cases = {c['id']: c for c in read(HERE / 'data/age-cases.json')['cases']}
    diagnostic = read(HERE / 'data/age-rejected-inputs.json')['cases'][0]
    comparisons = read(HERE / 'data/age-comparisons.json')['groups']
    tasks = {}
    images = {}
    full_views = {'front': [0, 0, -1], 'side': [1, 0, 0]}

    def need(cid, model, view_name, view):
        key = (cid, view_name)
        path = HERE / 'figures' / ('age-render-' + cid + '-' + view_name + '.png')
        task = (str(REPO / model), str(path), {'name': view_name, **view})
        if key in tasks:
            assert tasks[key] == task
        tasks[key] = task
        images[key] = path

    for group in comparisons:
        if group['id'] == 'age-F-16-low-lean-anchor-before-after':
            continue
        age = group.get('age', 16 if '-16-' in group['id'] else 70)
        span, centre = (23, [0, 11, 0]) if age == 6 else (34, [0, 16, 0])
        for panel in group['panels']:
            for vn, direction in full_views.items():
                need(panel['id'], panel['model'], vn, {'direction': direction, 'center': centre, 'span': span, 'width': 600, 'height': 900})
    focus = [
        {'id': diagnostic['id'], 'model': diagnostic['model_path'], 'label_ja': '既定位置・未成立'},
        {'id': 'age-F-16-low-lean', 'model': cases['age-F-16-low-lean']['models']['measurement'], 'label_ja': '基準角Z変更・候補'},
    ]
    selected = ['chest', 'abdomen', 'breast_R', 'breast_L']
    for panel in focus:
        for vn, direction in [('focus-side', [1, 0, 0]), ('focus-under', [.7, -.50, -1]), ('focus-back', [0, 0, 1])]:
            need(panel['id'], panel['model'], vn, {'direction': direction, 'center': [0, 16.6, -.1], 'span': 9.5, 'width': 800, 'height': 800, 'selected_names': selected})
    seat_ids = ['age-M-6-low-lean', 'age-F-16-low-lean', 'age-M-70-high-mass-skeleton-end', 'age-F-70-high-mass']
    for cid in seat_ids:
        need(cid, cases[cid]['models']['seat'], 'seat-side', {'direction': [1, 0, 0], 'center': [0, 16, -4], 'span': 34., 'width': 600, 'height': 900})
    with ProcessPoolExecutor(max_workers=2) as pool:
        rendered = list(pool.map(render_one_age, tasks.values()))
    if any(r['clipped_vertex_count'] for r in rendered):
        clipped = [{'path': r['path'], 'clipped_vertex_count': r['clipped_vertex_count']} for r in rendered if r['clipped_vertex_count']]
        write(HERE / 'data/age-figure-clipping.json', {'records': clipped})
        raise ValueError('age comparison render clipping: ' + str(clipped))
    previous_clipping = HERE / 'data/age-figure-clipping.json'
    if previous_clipping.exists():
        previous = read(previous_clipping)
        write(previous_clipping, {'initial_records': previous.get('initial_records', previous.get('records', [])),
              'resolved': True, 'final_clipped_vertex_count': 0,
              'correction': 'Both before/after torso crops use the same expanded 9.5u span; no model geometry change.'})

    def wrap(draw, text, font, width):
        lines = []
        current = ''
        for char in text:
            trial = current + char
            if draw.textbbox((0, 0), trial, font=font)[2] > width and current:
                lines.append(current)
                current = char
            else:
                current = trial
        if current:
            lines.append(current)
        return lines

    figures = []
    color = '#173e48'

    def params(cid):
        if cid in cases:
            c = cases[cid]
            return {'body': c['parameters'], 'bust': c.get('bust_inputs'), 'status': c['numeric_status'] + '／外観要判断'}
        if cid == diagnostic['id']:
            return {'body': diagnostic['parameters'], 'bust': diagnostic['bust_inputs'], 'status': '未成立'}
        c = r1_cases[cid]
        return {'body': c['parameters'], 'bust_override': c.get('bust_edge_override_u'), 'status': 'R1の無変更保存原本'}

    def metadata(path, title, desc, panels, view_names, proof='same-camera exact saved-model ray/slab render'):
        unique = {p['id']: p for p in panels}
        figures.append({'id': path.stem, 'path': rel(path), 'image': rel(path), 'sha256': sha(path), 'title_ja': title,
                        'description_ja': desc, 'caption_ja': desc, 'case_ids': list(unique),
                        'models': [p['model'] for p in unique.values()],
                        'criteria': [2, 5] if 'static-seat' in path.stem else [2, 3],
                        'source_models': [{'id': p['id'], 'path': p['model'], 'sha256': sha(REPO / p['model']), 'inputs': params(p['id'])} for p in unique.values()],
                        'views': view_names, 'status_ja': '原本から描画済み。形状の数値判定は台帳参照、外観採否は要判断。',
                        'method': proof, 'image_retouching': False})

    def full_sheet(name, title, subtitle, panels, view_names, footer):
        assert len(panels) == 4 and len(view_names) == 4
        image = Image.new('RGB', (2520, 1190), 'white')
        draw = ImageDraw.Draw(image)
        draw.text((40, 20), title, font=fb(50), fill=color)
        draw.text((40, 87), subtitle, font=ft(30), fill='#516a72')
        for i, (panel, vn) in enumerate(zip(panels, view_names)):
            x = 30 + i * 625
            label = panel.get('label_ja', panel['id'])
            label_lines = wrap(draw, label, fb(30), 570)
            for k, line in enumerate(label_lines[:2]):
                draw.text((x + 15, 140 + 36 * k), line, font=fb(30), fill=color)
            source_image = Image.open(images[(panel['id'], vn)]).convert('RGBA')
            image.paste(source_image, (x, 220), source_image)
            rec = read(images[(panel['id'], vn)].with_suffix('.json'))
            floor_y = 220 + rec['floor_origin_px'][1]
            draw.line((x + 45, floor_y, x + 555, floor_y), fill='#a4b6bd', width=2)
            if i < 3:
                draw.line((x + 612, 135, x + 612, 1124), fill='#dbe3e6', width=2)
        draw.text((40, 1140), footer, font=ft(27), fill='#526b73')
        path = HERE / 'figures' / name
        image.save(path, optimize=True)
        metadata(path, title, subtitle + ' ' + footer, panels, view_names)

    for group in comparisons:
        if group['id'] == 'age-F-16-low-lean-anchor-before-after':
            continue
        if group['id'].endswith('composition-comparison'):
            sex = '男性' if group['sex'] == 'M' else '女性'
            age = group['age']
            panels = copy.deepcopy(group['panels'])
            for i, panel in enumerate(panels):
                panel['label_ja'] = ['低身長・R1体格', '同じ身長・筋肉/脂肪 -1', '高身長・R1体格', '同じ身長・筋肉/脂肪 +1'][i]
                if panel['id'] == 'age-F-16-low-lean':
                    panel['label_ja'] += '／基準角Z変更'
            for vn, label in [('front', '正面'), ('side', '真横')]:
                title = f'{sex}{age}歳｜身長を固定して体格を重ねる・{label}'
                subtitle = 'R1の低め/高めをそのまま参照し、筋肉・脂肪の端だけを加えた実原本比較。'
                footer = '全て同じ縮尺・床・照明。S=2.20u明示固定（女性16/70歳）。外観は要判断。' if group['sex'] == 'F' and age >= 16 else '全て同じ縮尺・床・照明。身長・頭・手・足の大きさは同年齢の比較元から保持。外観は要判断。'
                full_sheet(group['id'] + '-' + vn + '.png', title, subtitle, panels, [vn] * 4, footer)
        else:
            a, b = group['panels']
            age = 16 if '-16-' in group['id'] else 70
            panels = [{**a, 'label_ja': '体格端・正面'}, {**b, 'label_ja': '骨格も重ねる・正面'},
                      {**a, 'label_ja': '体格端・真横'}, {**b, 'label_ja': '骨格も重ねる・真横'}]
            title = f'男性{age}歳｜年齢・身長・体格に骨格端を重ねる'
            full_sheet(group['id'] + '.png', title, '年齢・身長・筋肉・脂肪は同じ。肩幅/胸郭奥行/腰幅/胴脚配分だけを追加。',
                       panels, ['front', 'front', 'side', 'side'], '全高・頭・手・足・姿勢を保持。接合・床・視線・整数UVは保存原本で確認。外観は要判断。')

    # Six torso views, not eight full bodies in a single sheet.
    image = Image.new('RGB', (2520, 1900), 'white')
    draw = ImageDraw.Draw(image)
    title = '女性16歳・低身長細身｜同じ一辺と方向のまま基準角Zを変える'
    draw.text((40, 20), title, font=fb(45), fill=color)
    draw.text((40, 82), '上段：年齢既定位置 d=0.161215u（未成立）／下段：明示候補 d=0.120000u', font=ft(31), fill='#516a72')
    views = [('focus-side', '真横'), ('focus-under', '斜め下'), ('focus-back', '背面')]
    for row, panel in enumerate(focus):
        for col, (vn, label) in enumerate(views):
            x, y = 40 + col * 830, 150 + row * 850
            draw.text((x + 10, y), panel['label_ja'] + '｜' + label, font=fb(32), fill='#9d4039' if row == 0 else color)
            im = Image.open(images[(panel['id'], vn)]).convert('RGBA')
            image.paste(im, (x, y + 42), im)
    draw.text((40, 1850), 'S=2.20u・開き8°・面角71°・基準角X・上余白・胸郭を保持。微小な背面余白は別の実断面で確認。', font=ft(29), fill='#516a72')
    path = HERE / 'figures/age-F-16-low-lean-anchor-views.png'
    image.save(path, optimize=True)
    metadata(path, title, '同一の非胸原本を使い、基準角Zの差だけを比べる。背面余白 -0.024693u → +0.016522u。', focus, [v[0] for v in views])

    panels = [{'id': cid, 'model': cases[cid]['models']['seat'], 'label_ja': label} for cid, label in zip(seat_ids,
        ['男性6歳・低身長細身', '女性16歳・基準角Z候補', '男性70歳・量感＋骨格端', '女性70歳・高身長量感'])]
    full_sheet('age-static-seat-extremes.png', '追加した静的座位｜寸法を読むための原本',
               '保存された座位の太もも下面から頭頂までを測定。実際の椅子や動作接触の合格とは分ける。',
               panels, ['seat-side'] * 4, '静的座高：11.804475u ／14.383950u ／20.010000u ／18.410000u。1m=16u。')

    # Actual section at the rightmost rear corner; full view and zoom share
    # the same section plane and axis scales in each row.
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import Polygon
    from scipy.spatial import ConvexHull
    font = FontProperties(fname=font_path)

    def section(element, axis, value):
        verts = geo.points(element); keep = [k for k in range(3) if k != axis]; hits = []
        for i in range(8):
            if abs(verts[i, axis] - value) < 1e-9:
                hits.append(verts[i, keep])
            for bit in (1, 2, 4):
                k = i ^ bit
                if k <= i:
                    continue
                a, b = verts[i], verts[k]
                da, db = a[axis] - value, b[axis] - value
                if da * db < 0:
                    hits.append((a + (b - a) * (-da / (db - da)))[keep])
        if len(hits) < 3:
            return None
        p = np.unique(np.asarray(hits).round(12), axis=0)
        return p[ConvexHull(p).vertices] if len(p) >= 3 else None

    models = [read(REPO / panel['model']) for panel in focus]
    before = geo.elems(models[0]); right_points = geo.points(before['breast_R'])
    rear_vertex = right_points[np.argmax(right_points[:, 2])]
    x_plane = float(rear_vertex[0])
    figure, axes = plt.subplots(2, 2, figsize=(16, 12), dpi=180)
    for col, (model, panel) in enumerate(zip(models, focus)):
        es = geo.elems(model); rear = es['chest']['to'][2]
        bust = geo.audit_bust(model)['sides']['R']
        for row in (0, 1):
            ax = axes[row, col]
            for name, face, edge in [('chest', '#dce5e9', '#849da7'), ('abdomen', '#eef3f4', '#a8b9c0'), ('breast_R', '#a6dbd0', '#0e806e')]:
                poly = section(es[name], 0, x_plane)
                if poly is not None:
                    ax.add_patch(Polygon(poly[:, [1, 0]], facecolor=face, edgecolor=edge, alpha=.75, linewidth=1.8))
            ax.axvline(rear, color='#9d4039', linewidth=1.5, linestyle='--')
            if row == 0:
                ax.set_xlim(-1.95, 1.50); ax.set_ylim(15.15, 18.50)
                ax.axhline(es['chest']['from'][1], color='#9d4039', linewidth=1., linestyle=':')
                ax.set_title(panel['label_ja'] + f"\n背面余白 {bust['rear_clearance_u']:+.9f}u", fontproperties=font, fontsize=18)
            else:
                ax.set_xlim(1.18, 1.31); ax.set_ylim(17.48, 17.63)
                ax.set_title('同じ断面の背面拡大', fontproperties=font, fontsize=17)
            ax.set_aspect('equal'); ax.grid(color='#dbe5e9', linewidth=.5)
            ax.set_xlabel('前 ← Z [u] → 後', fontproperties=font, fontsize=14)
            ax.set_ylabel('Y [u]', fontproperties=font, fontsize=14)
            for tick in ax.get_xticklabels() + ax.get_yticklabels():
                tick.set_fontproperties(font); tick.set_fontsize(12)
    section_title = '胸郭の背面を越える角を実断面で確認｜基準角Zのみの比較'
    figure.suptitle(section_title + f'\nX={x_plane:.9f}u。赤破線=胸郭背面。上下各行で同じ座標範囲。', fontproperties=font, fontsize=20, y=.98)
    figure.tight_layout(rect=[0, 0, 1, .93])
    path = HERE / 'figures/age-F-16-low-lean-anchor-sections.png'
    figure.savefig(path, facecolor='white'); plt.close(figure)
    metadata(path, section_title, '全体と背面の拡大は保存した回転立方体の辺と平面の交点を使う。同じ断面の縮尺で未成立と候補を比較。', focus,
             ['sagittal', 'rear-corner-detail'], proof='exact saved OBB edge-plane intersection; X=' + str(x_plane) + 'u; diagnostic transparency')

    write(HERE / 'data/age-figures.json', {'edition': 'P01-01-FINAL-REVIEW-R2', 'figures': figures,
          'figure_count': len(figures), 'renders': rendered, 'render_count': len(rendered),
          'same_comparison_same_camera': True, 'all_original_hashes_verified': True,
          'all_renders_unclipped': True, 'images_are_actual_model_renders': True,
          'pixel_labels_minimum': 27, 'main_sheet_width_px': 2520,
          'not_a_blockbench_application_check': True})
    print(json.dumps({'age_figure_count': len(figures), 'render_count': len(rendered), 'all_renders_unclipped': True}, ensure_ascii=False))


def main():
    if '--figures' in sys.argv:
        build_figures()
        return
    cases, diagnostic = build_cases()
    boundary = continuity_probe()
    comparison_plan(cases, diagnostic)
    print(json.dumps({'candidate_cases': len(cases), 'candidate_originals': sum(len(c['models']) for c in cases),
                      'rejected_diagnostic_originals': len(diagnostic), 'boundary_probes': boundary['boundary_probe_count'],
                      'candidate_numeric_pass': True}, ensure_ascii=False))


if __name__ == '__main__':
    main()
