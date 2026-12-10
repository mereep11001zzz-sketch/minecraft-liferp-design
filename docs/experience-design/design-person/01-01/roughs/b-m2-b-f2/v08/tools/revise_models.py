"""Build the v08 A (hands) and B (A plus knee +0.5u) static cuboid trials.

Read the immutable v07 equal-length originals. Preserve every element identity,
material and non-target box. The arms-down pose uses the same rigid transform
as the submitted v07 arms-down original. No rigs or joints are introduced.
"""
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import warnings

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'v08'
SOURCE_COMMIT = '1aade4550ca83f81d56c8ecdaf8acc9f3c0bff47'
FINGERS = ('index', 'middle', 'ring', 'little')
OPEN_FAN = (10, 3, -3, -10)
RELAX_FAN = (3, 1, -1, -3)
RELAX_CURL = (15, 20, 23, 26)
PALM_TRANSFER = .85
ROOT_EMBED = .14
KNEE_RISE = .5
PARAMS = {
    'B-M2': dict(palm_length=1.25, palm_width=1.8, palm_depth=1.7,
                 finger_length=2.25, thumb_length=1.6,
                 thumb_proximal_offset=.28, thumb_embed=.15),
    'B-F2': dict(palm_length=1.15, palm_width=1.55, palm_depth=1.45,
                 finger_length=2.15, thumb_length=1.5,
                 thumb_proximal_offset=.26, thumb_embed=.14),
}


def clean(values):
    return [0.0 if abs(float(v)) < 1e-10 else round(float(v), 10) for v in values]


def rotation(element):
    return Rotation.from_euler('xyz', element.get('rotation', [0, 0, 0]), degrees=True).as_matrix()


def vertices(element):
    a, b, o = (np.asarray(element[k], float) for k in ('from', 'to', 'origin'))
    pts = np.array([[x, y, z] for x in (a[0], b[0])
                    for y in (a[1], b[1]) for z in (a[2], b[2])])
    return o + (pts - o) @ rotation(element).T


def revise_hand(model, code, relaxed=False):
    p = PARAMS[code]
    elements = {e['name']: e for e in model['elements']}
    for side, sign in [('R', 1), ('L', -1)]:
        palm = elements[f'hand_{side}_palm']
        wrist = np.asarray(palm['origin'], float)
        forearm = elements[f'arm_{side}_lower']
        arm_v = vertices(forearm)
        cross = arm_v.max(axis=0) - arm_v.min(axis=0)
        assert abs(cross[1] - p['palm_width']) < 1e-8
        assert abs(cross[2] - p['palm_depth']) < 1e-8
        assert abs((palm['to'][0] - palm['from'][0]) - p['palm_length'] - PALM_TRANSFER) < 1e-8
        endpoint = wrist[0] + sign * p['palm_length']
        palm.update({'from': clean([min(wrist[0], endpoint), wrist[1] - p['palm_width']/2, -p['palm_depth']/2]),
                     'to': clean([max(wrist[0], endpoint), wrist[1] + p['palm_width']/2, p['palm_depth']/2]),
                     'origin': clean(wrist), 'rotation': [0., 0., 0.]})
        for i, finger in enumerate((*FINGERS, 'thumb')):
            e = elements[f'hand_{side}_{finger}']
            old = np.subtract(e['to'], e['from'])
            width, depth = old[1], old[2]
            if finger == 'thumb':
                length = p['thumb_length']
                root = wrist + [sign*p['thumb_proximal_offset'], p['palm_width']/2-p['thumb_embed'], 0]
                fan, curl = (31, 18) if relaxed else (55, 0)
            else:
                length = p['finger_length']
                assert abs(length-old[0]-PALM_TRANSFER) < 1e-8
                root = wrist + [sign*(p['palm_length']-ROOT_EMBED), p['palm_width']*(.375-.25*i), 0]
                fan, curl = (RELAX_FAN[i], RELAX_CURL[i]) if relaxed else (OPEN_FAN[i], 0)
            e.update({'from': clean(root + [min(0, sign*length), -width/2, -depth/2]),
                      'to': clean(root + [max(0, sign*length), width/2, depth/2]),
                      'origin': clean(root), 'rotation': clean([0, sign*curl, sign*fan])})
    return model


def raise_knees(model):
    for e in model['elements']:
        if e['name'].endswith('_thigh'):
            e['from'][1] = round(e['from'][1] + KNEE_RISE, 10)
        elif e['name'].endswith('_shin'):
            e['to'][1] = round(e['to'][1] + KNEE_RISE, 10)
            e['origin'][1] = round(e['origin'][1] + KNEE_RISE, 10)
    return model


def lower_arms(model, baseline):
    originals = {e['name']: e for e in baseline['elements']}
    for side, sign in [('R', 1), ('L', -1)]:
        pivot = np.asarray(originals[f'arm_{side}_upper']['origin'], float)
        q = Rotation.from_euler('z', -80*sign, degrees=True).as_matrix() @ Rotation.from_euler('x', -90, degrees=True).as_matrix()
        for e in model['elements']:
            if not e['name'].startswith((f'arm_{side}_', f'hand_{side}_')):
                continue
            a, b, o = (np.asarray(e[k], float) for k in ('from', 'to', 'origin'))
            new_o = pivot + q @ (o-pivot)
            center, half = new_o + (a+b)/2-o, (b-a)/2
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', UserWarning)
                angles = Rotation.from_matrix(q @ rotation(e)).as_euler('xyz', degrees=True)
            e.update({'from': clean(center-half), 'to': clean(center+half),
                      'origin': clean(new_o), 'rotation': clean(angles)})
    return model


def hand_lengths(model):
    es = {e['name']: e for e in model['elements']}
    values = {}
    for side, sign in [('R', 1), ('L', -1)]:
        wrist = np.asarray(es[f'hand_{side}_palm']['origin'], float)
        tips, all_pts = [], []
        for finger in (*FINGERS, 'thumb'):
            e = es[f'hand_{side}_{finger}']
            a, b, o = (np.asarray(e[k], float) for k in ('from', 'to', 'origin'))
            end = (a+b)/2
            end[0] = b[0] if sign == 1 else a[0]
            tips.append(o + rotation(e) @ (end-o))
            all_pts.extend(vertices(e))
        tips, pts = np.asarray(tips), np.asarray(all_pts)
        values[side] = {
            'wrist_to_farthest_distal_face_center_u': float(np.linalg.norm(tips-wrist, axis=1).max()),
            'maximum_distal_center_x_reach_u': float(((tips-wrist)[:, 0]*sign).max()),
            'maximum_box_vertex_x_reach_u': float(((pts-wrist)[:, 0]*sign).max()),
        }
    return values


def main():
    (OUT/'models').mkdir(parents=True, exist_ok=True)
    records, measures = [], {}
    for code in PARAMS:
        src = ROOT/'v07/models'/f'LifeRP_{code}_open_v07.bbmodel'
        raw = src.read_bytes()
        old = json.loads(raw)
        down_src = ROOT/'v07/models'/f'LifeRP_{code}_relaxed_down_v07.bbmodel'
        old_down = json.loads(down_src.read_bytes())
        measures[code] = {'v07_open': hand_lengths(old)}
        for candidate in ('A', 'B'):
            for pose in ('open', 'relaxed_down'):
                m = revise_hand(deepcopy(old), code, relaxed=pose == 'relaxed_down')
                if candidate == 'B':
                    m = raise_knees(m)
                if pose == 'relaxed_down':
                    m = lower_arms(m, old)
                m['name'] = f'LifeRP {code} v08 {candidate} {pose} pre-adoption'
                m['model_identifier'] = f'liferp_{code.lower().replace("-", "_")}_v08_{candidate.lower()}_{pose}'
                assert not m.get('animations') and not m.get('groups')
                baseline = old if pose == 'open' else old_down
                changed = [e['name'] for e, b in zip(m['elements'], baseline['elements']) if e != b]
                allowed = {e['name'] for e in m['elements'] if e['name'].startswith('hand_')}
                if candidate == 'B':
                    allowed |= {e['name'] for e in m['elements'] if e['name'].endswith(('_thigh', '_shin'))}
                assert set(changed) == allowed, (code, candidate, pose, changed)
                path = OUT/'models'/f'LifeRP_{code}_{candidate}_{pose}_v08.bbmodel'
                path.write_text(json.dumps(m, ensure_ascii=False, indent=2)+'\n')
                records.append({'code': code, 'candidate': candidate, 'pose': pose,
                                'variant': candidate+'_'+pose, 'path': str(path.relative_to(ROOT)),
                                'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                                'source_path': str(src.relative_to(ROOT)),
                                'source_sha256': hashlib.sha256(raw).hexdigest(),
                                'comparison_source_path': str((src if pose == 'open' else down_src).relative_to(ROOT)),
                                'element_count': len(m['elements']), 'changed_elements': changed})
                if candidate == 'A' and pose == 'open':
                    measures[code]['A_open'] = hand_lengths(m)
    report = {
        'edition': 'LifeRP 01-01 v08 pre-adoption A and B silhouette comparisons',
        'source_commit': SOURCE_COMMIT, 'units': '16u=1m; 1 Minecraft block=1m',
        'parameters': PARAMS, 'palm_to_four_finger_transfer_u': PALM_TRANSFER,
        'four_finger_root_embedding_u': ROOT_EMBED, 'knee_rise_u': KNEE_RISE,
        'open_fan_degrees': dict(zip(FINGERS, OPEN_FAN)),
        'relaxed_fan_degrees': dict(zip(FINGERS, RELAX_FAN)),
        'relaxed_curl_degrees': dict(zip(FINGERS, RELAX_CURL)),
        'thumb_angles': {'open_fan': 55, 'open_curl': 0, 'relaxed_fan': 31, 'relaxed_curl': 18},
        'thumb_relaxed_correction': 'The longer thumb intersects the index finger at the old 20-degree fan. Use 31 degrees for clearance; retain its 18-degree inward curl.',
        'down_pose': 'Same v07 pose: Q=Rz(-80*side) @ Rx(-90), about v07 upper-arm origin. Side +1 is body right.',
        'open_hand_reach_measurements': measures, 'models': records,
        'adoption': 'pending', 'rig_or_animation': False,
    }
    (OUT/'metrics.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({'models': len(records), 'changed_counts': {r['code']+'_'+r['variant']: len(r['changed_elements']) for r in records}, 'hand_reach': measures}))


if __name__ == '__main__':
    main()
