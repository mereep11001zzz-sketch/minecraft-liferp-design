"""Build the limited v06 trial from immutable, published v05 BBModel bytes.

Pelvis height is 1.5u, upper edge +0.4u; lower abdomen and proximal thigh
edges meet it. Thigh Z planes match the pelvis exactly. Female breast cubes
rotate ten more degrees downward about the unchanged v05 rear attachment.
Every hand and arm element, including v05's corrected named fingers, stays
byte-for-byte equivalent as a JSON element. No pose transform is applied.
"""
import copy
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from model_geometry import clean, dimensions, measure_model, rotation_matrix, world_vertices

ROOT = Path(__file__).resolve().parents[2]
V06 = ROOT / 'v06'
SOURCE_COMMIT = '47e2f7b1c6579ebd168a9a75dfb5d09144f73db8'
SOURCE_HASHES = {
    'B-M2': '08e8615bbe2f66d8a10b65470bf78830c4f6a4f9243dd8f34a3a0fa136d10233',
    'B-F2': '944d7b3a814e303d785f9a40d3cd2e8ec238845d0fbb480a0a7ca9ae50e0d332',
}
PELVIS_Y = {'B-M2': [13.3, 14.8], 'B-F2': [12.7, 14.2]}
BREAST_ROTATION_X = -20.0


def world_point(element, point):
    origin = np.array(element['origin'], float)
    return clean(origin + rotation_matrix(element['rotation']) @ (np.array(point, float) - origin))


def breast_info(element):
    verts = world_vertices(element)
    normal = rotation_matrix(element['rotation']) @ np.array([0., 0., -1.])
    midpoint = (np.array(element['from']) + np.array(element['to'])) / 2
    front = midpoint.copy(); front[2] = element['from'][2]
    back = midpoint.copy(); back[2] = element['to'][2]
    angle = math.degrees(math.atan2(float(normal[1]), -float(normal[2])))
    return {'size_u': dimensions(element), 'pivot': element['origin'],
            'rotation_degrees': element['rotation'], 'world_center': clean(verts.mean(axis=0)),
            'world_bounds': [clean(verts.min(axis=0)), clean(verts.max(axis=0))],
            'rear_face_world_center': world_point(element, back),
            'front_face_world_center': world_point(element, front),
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
    source = ROOT / 'v05/models' / f'LifeRP_{code}_plain_base_v05.bbmodel'
    target = V06 / 'models' / f'LifeRP_{code}_plain_base_v06.bbmodel'
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SOURCE_HASHES[code], 'Published v05 source mismatch'
    original = json.loads(raw)
    model = copy.deepcopy(original)
    old = {e['name']: e for e in original['elements']}
    new = {e['name']: e for e in model['elements']}
    lower, upper = PELVIS_Y[code]
    pelvis = new['pelvis']
    pelvis['from'][1], pelvis['to'][1] = lower, upper
    pelvis['origin'][1] = round((lower + upper) / 2, 9)
    new['abdomen']['from'][1] = upper
    for side in ('R', 'L'):
        thigh = new[f'leg_{side}_thigh']
        thigh['to'][1] = lower
        thigh['origin'][1] = lower
        thigh['from'][2] = pelvis['from'][2]
        thigh['to'][2] = pelvis['to'][2]
        if code == 'B-F2':
            new[f'breast_{side}']['rotation'][0] = BREAST_ROTATION_X
    changed = ['pelvis', 'abdomen', 'leg_R_thigh', 'leg_L_thigh']
    if code == 'B-F2':
        changed += ['breast_R', 'breast_L']
    assert {name for name in new if new[name] != old[name]} == set(changed)
    model['name'] = f'LifeRP_{code}_plain_base_v06'
    model['model_identifier'] = f'liferp_{code.lower().replace("-", "_")}_plain_base_v06'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(model, ensure_ascii=False, indent=2) + '\n')
    reopened = json.loads(target.read_text())
    after = {e['name']: e for e in reopened['elements']}
    breast_changes = {}
    if code == 'B-F2':
        for side in ('R', 'L'):
            b, a = breast_info(old[f'breast_{side}']), breast_info(after[f'breast_{side}'])
            breast_changes[side] = {'before': b, 'after': a,
                                    'actual_world_center_delta': clean(np.array(a['world_center']) - b['world_center']),
                                    'pivot_delta': clean(np.array(a['pivot']) - b['pivot']),
                                    'rear_attachment_delta': clean(np.array(a['rear_face_world_center']) - b['rear_face_world_center']),
                                    'front_face_center_delta': clean(np.array(a['front_face_world_center']) - b['front_face_world_center'])}
    return {'code': code, 'before_path': source.relative_to(ROOT).as_posix(),
            'after_path': target.relative_to(ROOT).as_posix(),
            'before_sha256': hashlib.sha256(raw).hexdigest(),
            'after_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
            'sha256': {'before': hashlib.sha256(raw).hexdigest(), 'after': hashlib.sha256(target.read_bytes()).hexdigest()},
            'before': measure_model(original), 'after': measure_model(reopened),
            'pelvis_y_bounds_before_u': [old['pelvis']['from'][1], old['pelvis']['to'][1]],
            'pelvis_y_bounds_after_u': [lower, upper],
            'pelvis_lower_edge_rise_u': round(lower - old['pelvis']['from'][1], 9),
            'pelvis_upper_edge_rise_u': round(upper - old['pelvis']['to'][1], 9),
            'pelvis_height_before_after_u': [dimensions(old['pelvis'])[1], dimensions(pelvis)[1]],
            'pelvis_pivot_before_u': old['pelvis']['origin'], 'pelvis_pivot_after_u': pelvis['origin'],
            'pelvis_pivot_policy': 'Editor pivot is recentered inside resized pelvis, X/Z unchanged. No static-vertex effect with zero rotation; not animation/rig approval.',
            'abdomen_lower_edge_rise_u': round(after['abdomen']['from'][1] - old['abdomen']['from'][1], 9),
            'abdomen_pivot_unchanged': old['abdomen']['origin'] == after['abdomen']['origin'],
            'thigh_upper_edge_extension_u': round(lower - old['leg_R_thigh']['to'][1], 9),
            'thigh_planes': {side: {'before_from_z': old[f'leg_{side}_thigh']['from'][2],
                                     'before_to_z': old[f'leg_{side}_thigh']['to'][2],
                                     'after_from_z': after[f'leg_{side}_thigh']['from'][2],
                                     'after_to_z': after[f'leg_{side}_thigh']['to'][2],
                                     'pelvis_from_z': pelvis['from'][2], 'pelvis_to_z': pelvis['to'][2]}
                             for side in ('R', 'L')},
            'hands_before': {side: fingers_info(old, side) for side in ('R', 'L')},
            'hands_after': {side: fingers_info(after, side) for side in ('R', 'L')},
            'all_hand_and_arm_elements_unchanged': all(e == old[name] for name, e in after.items() if name.startswith(('hand_', 'arm_'))),
            'breast_changes': breast_changes,
            'changed_elements': sorted(changed),
            'unchanged_elements': sorted(name for name in new if old[name] == after[name])}


if __name__ == '__main__':
    models = [revise(code) for code in ('B-M2', 'B-F2')]
    record = {'edition': 'B-base v06', 'status': 'pre-adoption rough; trial dimensions; review pending',
              'units_per_metre': 16, 'source_commit': SOURCE_COMMIT,
              'pose_rule': 'Source and destination retain the same saved static T-pose; no pose or presentation transform.',
              'scope': 'Pelvis Y bounds/editor pivot, lower abdomen edge, proximal thigh edge and Z planes; female breast X rotation only.',
              'trial_values': {'pelvis_height_u': 1.5, 'pelvis_upper_edge_rise_u': .4,
                               'pelvis_y_bounds': PELVIS_Y, 'female_breast_rotation_x_degrees': BREAST_ROTATION_X,
                               'female_breast_additional_downward_rotation_degrees': 10.0},
              'coordinate_convention': '+Y up; -Z front; Rz@Ry@Rx',
              'hand_rule': 'Every hand and arm element is unchanged. Preserve named top-down order thumb,index,middle,ring,little.',
              'breast_rule': 'Only X rotation changes, -10 to -20 degrees. Local cube bounds and pivot fixed; rear-face center/attachment remains fixed in world space.',
              'models': models}
    (V06 / 'metrics.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    for row in models:
        print(json.dumps({'code': row['code'], 'after_path': row['after_path'], 'sha256': row['after_sha256'],
                          'changed_elements': row['changed_elements'], 'pelvis_before': row['before']['pelvis'],
                          'pelvis_after': row['after']['pelvis'], 'abdomen_after': row['after']['abdomen'],
                          'breast_changes': row['breast_changes']}, ensure_ascii=False))
