"""Make the limited v05 trial from the immutable c6e87a8 v04 model bytes.

Pelvis: keep upper edge/width/depth/pivot, raise lower edge 0.8u; extend
only proximal thighs 0.8u. Female: raise actual breast-cube centers 0.4u
and point front normals 10 degrees downward by rotating about back pivots.
Hands: physically translate each named/UUID-preserved finger box so index
neighbors the unchanged upper thumb. No renaming, new pose, or forearm twist.
"""
import copy
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from model_geometry import clean, dimensions, measure_model, move, rotation_matrix, world_vertices

ROOT = Path(__file__).resolve().parents[2]
V05 = ROOT / 'v05'
SOURCE_COMMIT = 'c6e87a87a633340f6b9b1424a02a8966ec51611f'
PELVIS_SHORTENING = 0.8
BREAST_CENTER_RISE = 0.4
BREAST_ROTATION_X = -10.0
FINGER_DELTAS = {
    'B-M2': {'index': 1.5, 'middle': 0.5, 'ring': -0.5, 'little': -1.5},
    'B-F2': {'index': 1.44, 'middle': 0.48, 'ring': -0.48, 'little': -1.44},
}


def breast_info(element):
    vertices = world_vertices(element)
    normal = rotation_matrix(element['rotation']) @ np.array([0., 0., -1.])
    angle = math.degrees(math.atan2(float(normal[1]), -float(normal[2])))
    return {'size_u': dimensions(element), 'pivot': element['origin'],
            'rotation_degrees': element['rotation'], 'world_center': clean(vertices.mean(axis=0)),
            'world_bounds': [clean(vertices.min(axis=0)), clean(vertices.max(axis=0))],
            'front_normal_world': clean(normal), 'front_normal_elevation_degrees': round(angle, 9)}


def fingers_info(elements, side):
    names = ['thumb', 'index', 'middle', 'ring', 'little']
    rows = {part: {'name': elements[f'hand_{side}_{part}']['name'],
                   'uuid': elements[f'hand_{side}_{part}']['uuid'],
                   'world_center': clean(world_vertices(elements[f'hand_{side}_{part}']).mean(axis=0)),
                   'pivot': elements[f'hand_{side}_{part}']['origin']}
            for part in names}
    return {'parts': rows, 'order_top_to_bottom': sorted(names, key=lambda part: -rows[part]['world_center'][1])}


def revise(code):
    source = ROOT / 'v04/models' / f'LifeRP_{code}_plain_base_v04.bbmodel'
    target = V05 / 'models' / f'LifeRP_{code}_plain_base_v05.bbmodel'
    raw = source.read_bytes()
    original = json.loads(raw)
    model = copy.deepcopy(original)
    old = {element['name']: element for element in original['elements']}
    new = {element['name']: element for element in model['elements']}
    new['pelvis']['from'][1] = round(new['pelvis']['from'][1] + PELVIS_SHORTENING, 9)
    for side in ('R', 'L'):
        thigh = new[f'leg_{side}_thigh']
        thigh['to'][1] = round(thigh['to'][1] + PELVIS_SHORTENING, 9)
        thigh['origin'][1] = round(thigh['origin'][1] + PELVIS_SHORTENING, 9)
        for part, delta in FINGER_DELTAS[code].items():
            move(new[f'hand_{side}_{part}'], [0, delta, 0])
        if code == 'B-F2':
            breast = new[f'breast_{side}']
            half_depth = dimensions(breast)[2] / 2
            old_angle = math.radians(breast['rotation'][0])
            new_angle = math.radians(BREAST_ROTATION_X)
            pivot_rise = BREAST_CENTER_RISE + half_depth * (math.sin(old_angle) - math.sin(new_angle))
            move(breast, [0, pivot_rise, 0])
            breast['rotation'] = [BREAST_ROTATION_X, 0.0, 0.0]
    changed = ['pelvis', 'leg_R_thigh', 'leg_L_thigh']
    changed += [f'hand_{side}_{part}' for side in ('R', 'L') for part in FINGER_DELTAS[code]]
    if code == 'B-F2':
        changed += ['breast_R', 'breast_L']
    assert {name for name in new if new[name] != old[name]} == set(changed)
    assert len(changed) == (11 if code == 'B-M2' else 13)
    model['name'] = f'LifeRP_{code}_plain_base_v05'
    model['model_identifier'] = f'liferp_{code.lower().replace("-", "_")}_plain_base_v05'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(model, ensure_ascii=False, indent=2) + '\n')
    reopened = json.loads(target.read_text())
    after = {element['name']: element for element in reopened['elements']}
    return {'code': code, 'before_path': source.relative_to(ROOT).as_posix(),
            'after_path': target.relative_to(ROOT).as_posix(),
            'before_sha256': hashlib.sha256(raw).hexdigest(),
            'after_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
            'sha256': {'before': hashlib.sha256(raw).hexdigest(), 'after': hashlib.sha256(target.read_bytes()).hexdigest()},
            'before': measure_model(original), 'after': measure_model(reopened),
            'pelvis_shortening_u': PELVIS_SHORTENING,
            'pelvis_lower_edge_rise_u': PELVIS_SHORTENING, 'pelvis_upper_edge_rise_u': 0,
            'pelvis_pivot_unchanged': old['pelvis']['origin'] == after['pelvis']['origin'],
            'thigh_upper_edge_extension_u': PELVIS_SHORTENING,
            'finger_world_y_translations_u': FINGER_DELTAS[code],
            'hands_before': {side: fingers_info(old, side) for side in ('R', 'L')},
            'hands_after': {side: fingers_info(after, side) for side in ('R', 'L')},
            'breast_changes': {side: {'before': breast_info(old[f'breast_{side}']),
                                     'after': breast_info(after[f'breast_{side}']),
                                     'actual_world_center_delta': clean(world_vertices(after[f'breast_{side}']).mean(0) - world_vertices(old[f'breast_{side}']).mean(0)),
                                     'pivot_delta': clean(np.array(after[f'breast_{side}']['origin']) - old[f'breast_{side}']['origin'])}
                               for side in ('R', 'L')} if code == 'B-F2' else {},
            'changed_elements': sorted(changed),
            'unchanged_elements': sorted(name for name in new if old[name] == after[name])}


if __name__ == '__main__':
    models = [revise(code) for code in ('B-M2', 'B-F2')]
    record = {'edition': 'B-base v05', 'status': 'pre-adoption rough; trial dimensions; review pending',
              'units_per_metre': 16, 'source_commit': SOURCE_COMMIT,
              'pose_rule': 'Source and destination are the same saved static T-pose; no pose or presentation transform.',
              'scope': 'Only pelvis lower edge, proximal thighs, named four-finger translations, and female breast cube placement/rotation.',
              'trial_values': {'pelvis_height_shortening_u': PELVIS_SHORTENING, 'female_breast_world_center_rise_u': BREAST_CENTER_RISE,
                               'female_breast_rotation_x_degrees': BREAST_ROTATION_X},
              'coordinate_convention': '+Y up; -Z front; Rz@Ry@Rx',
              'hand_rule': 'Named/UUID-preserved boxes physically translated into thumb,index,middle,ring,little top-down order. Thumb, palm, forearm unchanged.',
              'breast_rule': 'Female cubes remain 2.4u on all edges, back pivot X/Z fixed; world-center rise controlled separately from pivot rise.',
              'models': models}
    (V05 / 'metrics.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    for row in models:
        print(json.dumps({'code': row['code'], 'after_path': row['after_path'], 'sha256': row['after_sha256'],
                          'changed_elements': row['changed_elements'], 'pelvis_before': row['before']['pelvis'],
                          'pelvis_after': row['after']['pelvis'], 'hands_after': row['hands_after'],
                          'breast_changes': row['breast_changes']}, ensure_ascii=False))
