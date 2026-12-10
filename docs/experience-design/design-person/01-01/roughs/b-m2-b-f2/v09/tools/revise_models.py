"""Create the v09 pre-adoption silhouette revision directly from four v08 B originals.

The saved pose is preserved. Hand elements undergo one common translation per
side; their relative shape, orientation, finger arrangement and pivots are kept.
No mesh substitution, rig, bevel or added part is introduced.
"""
from copy import deepcopy
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'v09'
SOURCE_COMMIT = '06d856dacf779cb2b1ab2909248f477d5ad7f274'
PARAMETERS = {
    'shoulder_rise_u': .6,
    'arm_axis_extension_u': .4,
    'upper_arm_axis_fraction': .48,
    'thigh_fraction_without_foot': .48,
    'female_breast_rotation_x_degrees': -35.,
}


def clean(v):
    return [0. if abs(float(x)) < 1e-10 else round(float(x), 10) for x in v]


def rotation(e):
    x, y, z = np.radians(e.get('rotation', (0., 0., 0.)))
    rx = np.array(((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x))))
    ry = np.array(((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))))
    rz = np.array(((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1)))
    return rz @ ry @ rx


def vertices(e):
    pivot = np.asarray(e['origin'], float)
    points = np.array(list(itertools.product(*zip(e['from'], e['to']))), float)
    return pivot + (points-pivot) @ rotation(e).T


def translate(e, delta):
    for key in ('from', 'to', 'origin'):
        e[key] = clean(np.asarray(e[key], float) + delta)


def measure(model):
    es = {e['name']: e for e in model['elements']}
    pts = np.concatenate([vertices(e) for e in model['elements']])
    result = {'element_count': len(es), 'bounds_u': [clean(pts.min(0)), clean(pts.max(0))],
              'height_u': round(float(np.ptp(pts[:, 1])), 10), 'arms': {}, 'legs': {}}
    for side in ('R', 'L'):
        upper, lower, palm = (es[f'{prefix}_{side}_{suffix}'] for prefix, suffix in
                              (('arm', 'upper'), ('arm', 'lower'), ('hand', 'palm')))
        shoulder, elbow, wrist = (np.array(e['origin'], float) for e in (upper, lower, palm))
        u, f = (float(np.linalg.norm(a-b)) for a, b in ((elbow, shoulder), (wrist, elbow)))
        result['arms'][side] = {
            'shoulder_u': clean(shoulder), 'elbow_u': clean(elbow), 'wrist_u': clean(wrist),
            'upper_axis_u': round(u, 10), 'forearm_axis_u': round(f, 10),
            'axis_total_u': round(u+f, 10), 'upper_axis_fraction': round(u/(u+f), 10),
            'upper_box_length_u': round(upper['to'][1]-upper['from'][1], 10),
            'forearm_box_length_u': round(lower['to'][1]-lower['from'][1], 10),
            'upper_box_top_world_y_u': round(float(vertices(upper)[:, 1].max()), 10),
        }
        thigh, shin, foot = (es[f'leg_{side}_{part}'] for part in ('thigh', 'shin', 'foot'))
        t, s = (float(e['to'][1]-e['from'][1]) for e in (thigh, shin))
        result['legs'][side] = {
            'thigh_u': round(t, 10), 'shin_u': round(s, 10),
            'thigh_fraction': round(t/(t+s), 10), 'knee_y_u': thigh['from'][1],
            'thigh_top_y_u': thigh['to'][1], 'shin_bottom_y_u': shin['from'][1],
            'sole_y_u': foot['from'][1],
        }
    result['breasts'] = [{k: e[k] for k in ('name', 'from', 'to', 'origin', 'rotation')}
                         for e in model['elements'] if e['name'].startswith('breast_')]
    return result


def revise(source, code):
    model = deepcopy(source)
    es = {e['name']: e for e in model['elements']}
    for side in ('R', 'L'):
        upper, lower, palm = es[f'arm_{side}_upper'], es[f'arm_{side}_lower'], es[f'hand_{side}_palm']
        old_shoulder, old_elbow, old_wrist = (np.array(e['origin'], float) for e in (upper, lower, palm))
        old_total = round(float(np.linalg.norm(old_elbow-old_shoulder)+np.linalg.norm(old_wrist-old_elbow)), 8)
        total = round(old_total+PARAMETERS['arm_axis_extension_u'], 8)
        u, f = total * PARAMETERS['upper_arm_axis_fraction'], total * (1-PARAMETERS['upper_arm_axis_fraction'])
        direction = rotation(upper) @ np.array([0., -1., 0.])
        shoulder = old_shoulder + [0., PARAMETERS['shoulder_rise_u'], 0.]
        elbow, wrist = shoulder + direction*u, shoulder + direction*total
        cap = upper['to'][1]-upper['origin'][1]
        translate(upper, shoulder-old_shoulder)
        upper['from'][1] = round(upper['origin'][1]-u, 10)
        upper['to'][1] = round(upper['origin'][1]+cap, 10)
        translate(lower, elbow-old_elbow)
        lower['from'][1] = round(lower['origin'][1]-f, 10)
        lower['to'][1] = lower['origin'][1]
        for e in model['elements']:
            if e['name'].startswith(f'hand_{side}_'):
                translate(e, wrist-old_wrist)
        thigh, shin = es[f'leg_{side}_thigh'], es[f'leg_{side}_shin']
        leg_total = thigh['to'][1]-shin['from'][1]
        knee = round(shin['from'][1]+leg_total*(1-PARAMETERS['thigh_fraction_without_foot']), 10)
        thigh['from'][1] = knee
        shin['to'][1] = knee
        shin['origin'][1] = knee
    if code == 'B-F2':
        for name in ('breast_R', 'breast_L'):
            es[name]['rotation'][0] = PARAMETERS['female_breast_rotation_x_degrees']
    return model


def main():
    (OUT/'models').mkdir(parents=True, exist_ok=True)
    rows = []
    for code in ('B-M2', 'B-F2'):
        for pose in ('open', 'relaxed_down'):
            source_path = ROOT/'v08/models'/f'LifeRP_{code}_B_{pose}_v08.bbmodel'
            source_bytes = source_path.read_bytes()
            source = json.loads(source_bytes)
            model = revise(source, code)
            model['name'] = f'LifeRP {code} v09 {pose} pre-adoption'
            model['model_identifier'] = f'liferp_{code.lower().replace("-", "_")}_v09_{pose}'
            path = OUT/'models'/f'LifeRP_{code}_{pose}_v09.bbmodel'
            path.write_text(json.dumps(model, ensure_ascii=False, indent=2)+'\n')
            changed = [e['name'] for e, previous in zip(model['elements'], source['elements']) if e != previous]
            rows.append({'code': code, 'pose': pose, 'model': str(path.relative_to(ROOT)),
                         'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                         'source_model': str(source_path.relative_to(ROOT)),
                         'source_sha256': hashlib.sha256(source_bytes).hexdigest(),
                         'changed_elements': changed,
                         'before': measure(source), 'after': measure(model)})
    report = {'edition': 'LifeRP 01-01 v09 pre-adoption', 'source_commit': SOURCE_COMMIT,
              'units': '16u = 1m; 1 Minecraft block = 1m', 'parameters': PARAMETERS,
              'arm_ratio_definition': 'Euclidean shoulder pivot to elbow pivot versus elbow pivot to wrist pivot. Proximal upper-arm cap is separately included in box length.',
              'leg_ratio_definition': 'Thigh cuboid height versus shin cuboid height, excluding the foot cuboid.',
              'hand_preservation': 'Same-pose v08 B original, one translation shared by palm and five fingers on each side; rotations and all hand-relative geometry are unchanged.',
              'pose': 'Every saved element rotation retained except the female breast X rotation. No pose substitution.',
              'adoption': 'pending', 'rig_or_animation': False, 'models': rows}
    (OUT/'metrics.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({'models': len(rows), 'measurements': {r['code']:{'arms':r['after']['arms']['R'], 'legs':r['after']['legs']['R']} for r in rows if r['pose']=='open'}},ensure_ascii=False))


if __name__ == '__main__':
    main()
