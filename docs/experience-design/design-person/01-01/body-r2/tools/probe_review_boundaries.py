#!/usr/bin/env python3
"""Finite adult BODY-R2 boundary study for this review, entirely in memory.

The authoring rules are the system under test. Independent saved-model review
helpers supply the rotation and geometric tests. A tested parameter rectangle
is never called an approved continuous domain. Newly requested configurations
with bounded arm/body contacts are NEEDS_VISUAL_CONTACT, even when their
parameters match one of the two saved and reviewed HH examples.
"""
from __future__ import annotations

import argparse
import copy
import itertools
import json
from pathlib import Path

import numpy as np

import review_rules as authoring
import verify_review as independent

EDITION = Path(__file__).resolve().parents[1]
BASE = EDITION.parent / 'body-r1'
EPS = 1e-7
GRID = (-1., -.5, 0., .5, 1.)


def protected_hashes():
    return {str(path.relative_to(EDITION.parent)): independent.digest(path)
            for folder in (BASE, EDITION) for path in (folder / 'models').glob('*.bbmodel')}


def expected_bust_front_error(model, bust):
    """Independently compare visible breast face relative to the chest front.

    These probes are adult standard height/frame. Only the source's local Y/Z
    bust scales are specified; shortening rear support cannot alter this face.
    """
    source = independent.load(independent.geometry.source_path('F', 'relaxed_down'))
    original, current = independent.body(source), independent.body(model)
    factors = np.array([1., 1.+bust*(.08 if bust >= 0 else .10),
                        1.+bust*(.22 if bust >= 0 else .28)])
    maximum = 0.
    for side in ('R', 'L'):
        part = copy.deepcopy(original['breast_' + side])
        origin = np.array(part['origin'])
        for field in ('from', 'to'):
            part[field] = (origin + (np.array(part[field])-origin)*factors).tolist()
        expected = independent.front_face(part)
        expected[:, 2] -= original['chest']['from'][2]
        actual = independent.front_face(current['breast_' + side])
        actual[:, 2] -= current['chest']['from'][2]
        maximum = max(maximum, independent.geometry.same_vertices(actual, expected))
    return maximum


def contact_family(first, second):
    pair = frozenset((first, second))
    for side in ('R', 'L'):
        if pair == frozenset(('abdomen', 'arm_' + side + '_upper')):
            return 'abdomen/upper-arm resting contact', .25
        if pair == frozenset(('arm_' + side + '_lower', 'leg_' + side + '_thigh')):
            return 'forearm/thigh resting contact', .15
    return None


def evaluate(identifier, sex, parameters, group, saved_cases, baseline_allowances):
    case = {'id': identifier, 'sex': sex, 'age': 25, 'parameters': parameters}
    row = {**case, 'group': group, 'pose': 'measurement', 'saved_case_generated': False,
           'requires_visual_review_for_new_use': True}
    try:
        model, _ = authoring.derive(sex, 'relaxed_down', 25, **parameters)
    except (ValueError, AssertionError) as exception:
        return {**row, 'classification': 'REJECTED_INPUT', 'errors': [str(exception)]}
    parts = independent.body(model)
    errors = []
    minimum_edge = min(float(independent.size(part).min()) for part in parts.values())
    if minimum_edge <= .02:
        errors.append('nonpositive/tiny local edge')
    world = np.concatenate([independent.vertices(part) for part in parts.values()])
    h = parameters.get('height', 0.)
    expected_height = (29.6 if sex == 'M' else 28.4) + h*(2.4 if h >= 0 else 3.2)
    if abs(float(world[:, 1].min())) > EPS or abs(float(world[:, 1].max())-expected_height) > EPS:
        errors.append('stature/floor mismatch')
    if independent.size(parts['arm_R_upper'])[0] - independent.size(parts['arm_R_lower'])[0] < .04-EPS:
        errors.append('upper-arm/forearm width margin')
    knee_margins = []
    for side in ('R', 'L'):
        thigh, shin = parts['leg_' + side + '_thigh'], parts['leg_' + side + '_shin']
        margins = [shin['from'][0]-thigh['from'][0], thigh['to'][0]-shin['to'][0]]
        knee_margins.extend(margins)
        if min(margins) < .04-EPS:
            errors.append('knee silhouette margin ' + side)
        if independent.size(thigh)[2]-independent.size(shin)[2] < .05-EPS:
            errors.append('thigh/shin depth margin ' + side)
    for part in ('thigh', 'shin', 'foot'):
        if parts['leg_R_' + part]['from'][0]-parts['leg_L_' + part]['to'][0] < .12-EPS:
            errors.append('left/right clearance ' + part)
    breast_clearances = []
    front_error = None
    if sex == 'F':
        for side in ('R', 'L'):
            rear = float(independent.vertices(parts['breast_' + side])[:, 2].max())
            clearance = parts['chest']['to'][2] - rear
            breast_clearances.append(clearance)
            if clearance < .1-EPS:
                errors.append('breast rear clearance ' + side)
        if parameters.get('height', 0) == 0 and parameters.get('shoulder', 0) == 0:
            front_error = expected_bust_front_error(model, parameters.get('bust', 0))
            if front_error > 1e-9:
                errors.append('visible bust face changed outside bust input')

    joints = independent.geometry.required_joints(parts)
    adjacent = {frozenset(pair) for pair in joints}
    joint_min = 1e9
    for first, second in joints:
        value = independent.geometry.sat_overlap(parts[first], parts[second])
        joint_min = min(joint_min, value)
        if value < -EPS:
            errors.append(f'joint gap {first}/{second}: {-value:.9g}u')
        elif abs(value) <= EPS and independent.geometry.contact_dimension(parts[first], parts[second]) < 2:
            errors.append('point/edge-only joint ' + first + '/' + second)

    contacts, rejected, inherited = [], [], []
    for first, second in itertools.combinations(parts, 2):
        if frozenset((first, second)) in adjacent:
            continue
        if any(first.startswith('hand_' + side + '_') and second.startswith('hand_' + side + '_')
               for side in ('R', 'L')):
            continue
        value = independent.geometry.sat_overlap(parts[first], parts[second])
        if value <= EPS:
            continue
        original_allowance = independent.geometry.find_allowance(case, 'measurement', (first, second), value, baseline_allowances)
        if original_allowance:
            inherited.append({'parts': [first, second], 'sat_overlap_u': value,
                              'limit_u': original_allowance['max_sat_overlap_u']})
            continue
        family = contact_family(first, second)
        if family:
            label, cap = family
            contact = {'parts': [first, second], 'family': label,
                       'sat_overlap_u': value, 'review_family_cap_u': cap,
                       'excess_over_cap_u': max(0., value-cap)}
            if value <= cap+EPS:
                contacts.append(contact)
            else:
                rejected.append(contact)
                errors.append(f'contact exceeds review-family cap {first}/{second}: {value:.9g}>{cap:.3g}u')
        else:
            rejected.append({'parts': [first, second], 'sat_overlap_u': value,
                             'review_family_cap_u': None})
            errors.append(f'undeclared nonadjacent contact {first}/{second}: {value:.9g}u')

    normalized = lambda p: {k: v for k, v in p.items() if v != 0}
    matches = [case['id'] for case in saved_cases if case['sex'] == sex and case['age'] == 25
               and normalized(case.get('parameters', {})) == normalized(parameters)]
    status = 'REJECTED_GEOMETRY' if errors else 'NEEDS_VISUAL_CONTACT' if contacts else 'CONTACT_FREE_NUMERIC'
    row.update(classification=status, minimum_local_edge_u=minimum_edge,
               minimum_joint_sat_u=joint_min, minimum_knee_edge_margin_u=min(knee_margins),
               breast_back_clearances_u=breast_clearances, visible_front_face_error_u=front_error,
               bounded_resting_contacts=contacts, rejected_contacts=rejected,
               inherited_mounting_contacts=inherited, same_parameters_as_saved_ids=matches,
               errors=errors)
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=EDITION / 'proof/review-boundary-audit.json')
    args = parser.parse_args()
    before = protected_hashes()
    manifest = independent.load(EDITION / 'data/cases.json')
    baseline_allowances = independent.load(BASE / 'data/cases.json')['collision_allowances']
    requests = []
    for sex in ('M', 'F'):
        for muscle, flesh in itertools.product(GRID, repeat=2):
            requests.append((f'{sex}-grid-m{muscle:g}-f{flesh:g}', sex,
                             {'muscle': muscle, 'flesh': flesh}, 'adult muscle/fat 5x5 grid'))
        for hip in GRID:
            requests.append((f'{sex}-lean-hip{hip:g}', sex,
                             {'muscle': -1., 'flesh': -1., 'hip': hip}, 'low muscle/fat hip sweep'))
    mass = {'standard': {}, 'lean': {'muscle': -.7, 'flesh': -1.},
            'lowboth': {'muscle': -1., 'flesh': -1.}}
    for thorax, bust, (name, parameters) in itertools.product((-1., 0., 1.), (-1., 0., 1.), mass.items()):
        requests.append((f'F-breast-t{thorax:g}-b{bust:g}-{name}', 'F',
                         {**parameters, 'thorax': thorax, 'bust': bust}, 'female thorax/bust/mass cross'))
    for sex in ('M', 'F'):
        requests.append((sex + '-counterexample-short-narrow-hh', sex,
                         {'height': -1., 'shoulder': -1., 'thorax': -1., 'hip': -1., 'muscle': 1., 'flesh': 1.},
                         'explicit short/narrow HH counterexample'))
    rows = [evaluate(identifier, sex, parameters, group, manifest['cases'], baseline_allowances)
            for identifier, sex, parameters, group in requests]
    after = protected_hashes()
    counts = {status: sum(row['classification'] == status for row in rows)
              for status in ('CONTACT_FREE_NUMERIC', 'NEEDS_VISUAL_CONTACT', 'REJECTED_GEOMETRY', 'REJECTED_INPUT')}
    counterexamples = [row for row in rows if row['group'] == 'explicit short/narrow HH counterexample']
    invariance_values = [row['visible_front_face_error_u'] for row in rows
                         if row.get('visible_front_face_error_u') is not None]
    clearances = [value for row in rows for value in row.get('breast_back_clearances_u', [])]
    knee_values = [row['minimum_knee_edge_margin_u'] for row in rows if 'minimum_knee_edge_margin_u' in row]
    report = {'version': 'P01-01-BODY-R2', 'status': 'COMPLETE' if before == after else 'FAIL',
              'scope': '89 finite in-memory adult age-25 requests: 50 muscle/fat grid, 10 lean/hip, 27 female thorax/bust/mass, 2 explicit invalid counterexamples. Existing 56 cases and all saved models are not regenerated.',
              'classification_meanings': {
                  'CONTACT_FREE_NUMERIC': 'No new nonadjacent contact beyond existing declared chest mounts; numeric result only, new use still requires visual review.',
                  'NEEDS_VISUAL_CONTACT': 'Fits the finite reviewed resting-contact family caps, but this new requested case ID has not been visually reviewed; never a saved-case allowance extension.',
                  'REJECTED_GEOMETRY': 'At least one declared numeric/contact condition fails; no silent parameter clamping.',
                  'REJECTED_INPUT': 'Authoring rejects the request before geometry evaluation.'},
              'limits': 'No continuous-domain or full multidimensional approval, no medical quantities, no joint-motion/engine validation. Parameter bounds [-1,1] alone do not imply acceptance.',
              'request_count': len(rows),
              'unique_sex_parameter_requests': len({(row['sex'], json.dumps({k:v for k,v in row['parameters'].items() if v != 0}, sort_keys=True)) for row in rows}),
              'result_counts': counts, 'all_saved_models_byte_unchanged': before == after,
              'protected_saved_model_files': len(before),
              'max_visible_front_face_error_u': max(invariance_values),
              'minimum_breast_back_clearance_u': min(clearances),
              'minimum_knee_edge_margin_u': min(knee_values),
              'counterexamples_rejected': all(row['classification'].startswith('REJECTED') for row in counterexamples),
              'same_parameters_different_id_hh_requires_visual': all(row['classification'] == 'NEEDS_VISUAL_CONTACT'
                  for row in rows if row['group'] == 'adult muscle/fat 5x5 grid' and row['parameters'] == {'muscle': 1., 'flesh': 1.}),
              'tool_sha256': {'probe_review_boundaries.py': independent.digest(__file__),
                              'review_rules.py': independent.digest(EDITION / 'tools/review_rules.py'),
                              'verify_review.py': independent.digest(EDITION / 'tools/verify_review.py')},
              'samples': rows}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('status', 'request_count', 'result_counts',
         'all_saved_models_byte_unchanged', 'max_visible_front_face_error_u',
         'minimum_breast_back_clearance_u', 'minimum_knee_edge_margin_u', 'counterexamples_rejected')}))
    return report['status'] == 'FAIL'


if __name__ == '__main__':
    raise SystemExit(main())
