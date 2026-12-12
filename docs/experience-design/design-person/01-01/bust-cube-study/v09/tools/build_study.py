#!/usr/bin/env python3
"""One lower-edge correction of the unchanged v08/v06 standard D.

Rigid placement only. Explicit input, no fitting or automatic compensation.
The before model is copied byte for byte; the old editions are never written.
"""
from pathlib import Path
import copy, hashlib, itertools, json, math
import numpy as np

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
SOURCE = HERE.parent / 'v08/models/D-standard-v06.bbmodel'
SOURCE_SHA = 'e7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d'
CONTINUATION = '122a2436ec67d28d0c319654ed5c22a63f243fc9'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def rot(a, b, sign):
    a, b = math.radians(-sign * a), math.radians(-b)
    return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])

def main():
    assert sha(SOURCE) == SOURCE_SHA
    original = json.loads(SOURCE.read_text())
    e = next(e for e in original['elements'] if e['name'] == 'breast_R')
    o = np.array(e['origin'])
    A0 = o + rot(8, 65, 1) @ (np.array([e['from'][0], e['to'][1], e['to'][2]]) - o)
    plan = json.loads((HERE / 'data/plan.json').read_text())
    assert len(plan['cases']) == 2
    records = []
    for item in plan['cases']:
        before = item['id'] == 'D-standard-v08'
        S, a, b = [float(item[k]) for k in ('edge_u', 'yaw_deg', 'pitch_deg')]
        A = A0 + np.array(item['anchor_delta_u'])
        model = copy.deepcopy(original)
        if not before:
            for c in model['elements']:
                if c['name'] not in ('breast_R', 'breast_L'):
                    continue
                sign = 1 if c['name'] == 'breast_R' else -1
                anchor = A * [sign, 1, 1]
                c['origin'] = anchor.tolist()
                c['from'] = (anchor + ([0, -S, -S] if sign == 1 else [-S, -S, -S])).tolist()
                c['to'] = (anchor + ([S, 0, 0] if sign == 1 else [0, 0, 0])).tolist()
                c['rotation'] = [-b, -sign * a, 0.]
                c['rescale'], c['inflate'], c['stretch'], c['type'] = False, 0, [1, 1, 1], 'cube'
            model['name'] = 'LifeRP v09 D-standard lower edge correction / comparison only'
            model['model_identifier'] = 'liferp_bust_v09_d_standard_lower_edge_fix'
        assert len(model['elements']) == 29
        for c, previous in zip(model['elements'], original['elements']):
            if c['name'] not in ('breast_R', 'breast_L'):
                assert c == previous
        path = HERE / ('references' if before else 'models') / (item['id'] + '.bbmodel')
        path.parent.mkdir(parents=True, exist_ok=True)
        if before:
            path.write_bytes(SOURCE.read_bytes())
        else:
            dump(path, model)
        sides = {}
        for c in model['elements']:
            if c['name'] not in ('breast_R', 'breast_L'):
                continue
            sign = 1 if c['name'] == 'breast_R' else -1
            r = rot(a, b, sign)
            anchor = A * [sign, 1, 1]
            sides[c['name']] = {
                'anchor_u': anchor.tolist(),
                'upper_outer_u': (anchor + r @ np.array([sign * S, 0, 0])).tolist(),
                'lower_inner_u': (anchor + r @ np.array([0, -S, -S])).tolist(),
                'lower_outer_u': (anchor + r @ np.array([sign * S, -S, -S])).tolist(),
                'north_normal': (-r[:, 2]).tolist(),
                'anchor_saved_as_origin': not before,
            }
        records.append({**item, 'path': str(path.relative_to(REPO)), 'sha256': sha(path), 'sides': sides})
    dump(HERE / 'data/cases.json', {
        'edition': 'P01-01-BUST-LOWER-EDGE-v09', 'continuation_commit': CONTINUATION,
        'source_path': str(SOURCE.relative_to(REPO)), 'source_sha256': SOURCE_SHA,
        'source_right_anchor_u': A0.tolist(),
        'coordinate_system': '+Y up, -Z front; 1 block = 1 m = 16 u',
        'no_implicit_correction': True, 'new_models': 1, 'reference_copies': 1,
        'size_expansion_performed': False, 'formal_adoption': False,
        'cases': records,
    })
    print(json.dumps({'new_models': 1, 'before_copies': 1, 'source_anchor_u': A0.tolist(), 'case_hashes': {c['id']: c['sha256'] for c in records}}))

if __name__ == '__main__':
    main()
