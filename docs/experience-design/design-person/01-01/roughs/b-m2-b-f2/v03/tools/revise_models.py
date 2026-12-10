"""Create the pre-adoption v03 trial from the immutable v02 source models.

Keep cuboid counts, chest/shoulder/thigh masses, leg lengths, finger lengths,
and the 55:45 arm trial. Reshape the pelvis as a low, wide, shallow cuboid.
The thumb solid and pivot move together by 0.25u proximally in palm axes.
The saved v03 model is a static T-pose, with no rig or animation.
"""
import copy
import hashlib
import json
from pathlib import Path

import numpy as np

from model_geometry import clean, dimensions, measure_model, move, rotation_matrix, to_t_pose

ROOT = Path(__file__).resolve().parents[2]
V03 = ROOT / 'v03'
TRIALS = {
    'B-M2': {'abdomen': [5.4,5.4,2.4], 'pelvis': [6.4,3.0,2.8],
             'forearm': [1.8,1.7], 'shin': [2.3,2.5], 'foot_width': 2.6},
    'B-F2': {'abdomen': [4.6,5.2,2.1], 'pelvis': [6.2,2.8,2.6],
             'forearm': [1.55,1.45], 'shin': [2.1,2.3], 'foot_width': 2.4},
}


def set_box(element, size, bottom):
    w,h,d = size
    element['from'] = clean([-w/2,bottom,-d/2])
    element['to'] = clean([w/2,bottom+h,d/2])
    element['origin'] = clean([0,bottom+h/2,0])


def resize_cross_section(element, width=None, depth=None):
    # Intrinsic local X/Z dimensions; longitudinal Y and the pivot stay fixed.
    if width is not None:
        center = (element['from'][0] + element['to'][0]) / 2
        element['from'][0] = round(center-width/2,9)
        element['to'][0] = round(center+width/2,9)
    if depth is not None:
        center = (element['from'][2] + element['to'][2]) / 2
        element['from'][2] = round(center-depth/2,9)
        element['to'][2] = round(center+depth/2,9)


def revise(code):
    src = ROOT / 'v02/models' / f'LifeRP_{code}_plain_base_v02.bbmodel'
    original = json.loads(src.read_text())
    model = copy.deepcopy(original)
    elements = {e['name']: e for e in model['elements']}
    old_elements = {e['name']: e for e in original['elements']}
    trial = TRIALS[code]
    pelvis_bottom = elements['pelvis']['from'][1]
    set_box(elements['pelvis'], trial['pelvis'], pelvis_bottom)
    set_box(elements['abdomen'], trial['abdomen'], elements['pelvis']['to'][1])
    dy = round(elements['abdomen']['to'][1] - old_elements['abdomen']['to'][1],9)
    assert abs(dy+1.2)<1e-8
    for name,e in elements.items():
        if name in ('head','neck','chest') or name.startswith(('breast_','arm_','hand_')):
            move(e,[0,dy,0])
    for side in ('R','L'):
        resize_cross_section(elements[f'arm_{side}_lower'], *trial['forearm'])
        resize_cross_section(elements[f'leg_{side}_shin'], *trial['shin'])
        resize_cross_section(elements[f'leg_{side}_foot'], width=trial['foot_width'])
        palm = elements[f'hand_{side}_palm']
        delta = rotation_matrix(palm['rotation']) @ np.array([0,.25,0])
        move(elements[f'hand_{side}_thumb'],delta)
    model, pose_record = to_t_pose(model)
    model['name'] = f'LifeRP_{code}_plain_base_v03'
    model['model_identifier'] = f'liferp_{code.lower().replace("-","_")}_plain_base_v03'
    for e in model['elements']:
        for key in ('from','to','origin','rotation'):
            e[key] = clean(e[key])
    assert len(model['elements']) == len(original['elements'])
    assert model['textures'] == original['textures']
    dst = V03 / 'models' / f'LifeRP_{code}_plain_base_v03.bbmodel'
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n')
    reopened = json.loads(dst.read_text())
    before_t, before_pose = to_t_pose(original)
    b,a = measure_model(original),measure_model(reopened)
    thumb_delta = {}
    for side in ('R','L'):
        bt = b['hands'][side]['parts']['thumb']; at = a['hands'][side]['parts']['thumb']
        thumb_delta[side] = {'palm_local_pivot': clean(np.array(at['pivot'])-bt['pivot']),
                             'palm_local_box_center': clean(np.array(at['center'])-bt['center']),
                             'root_distance_before': b['hands'][side]['thumb_root_distance_from_wrist'],
                             'root_distance_after': a['hands'][side]['thumb_root_distance_from_wrist']}
    return {'code':code, 'before_path':src.relative_to(ROOT).as_posix(),
            'after_path':dst.relative_to(ROOT).as_posix(),
            'before_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
            'after_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),
            'sha256':{'before':hashlib.sha256(src.read_bytes()).hexdigest(),'after':hashlib.sha256(dst.read_bytes()).hexdigest()},
            'before':b, 'after':a, 'before_T':measure_model(before_t),
            'pose_transform_before':before_pose, 'pose_transform_after_from_A':pose_record,
            'upper_body_shape_translation':[0,dy,0], 'thumb_delta':thumb_delta,
            'trial':trial, 'leg_longitudinal_lengths_preserved':True,
            'chest_upper_arm_and_thigh_dimensions_preserved':True}


if __name__=='__main__':
    V03.mkdir(exist_ok=True)
    record={'edition':'B-base v03','status':'pre-adoption rough; review pending',
            'units_per_metre':16,'source_commit':'58ac960ff4337e79675407417a1f4a841f899b52',
            'pelvis_rule':'The previous cube requirement is cancelled; one wide, low, shallow cuboid.',
            'ratio_note':'55:45 remains a comparison trial, not an adopted dimension.',
            'pose_rule':'Both editions use a rigid T-pose placement: shoulder x=±(chest width/2+0.2), y=chest top-upperarm width/2; arm Z=±90 degrees. The v02 source bytes remain untouched.',
            'arm_measurement':'shoulder pivot to elbow, elbow to wrist; hand excluded',
            'models':[revise('B-M2'),revise('B-F2')]}
    (V03/'metrics.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    for m in record['models']:
        print(m['code'],m['before']['height'],'->',m['after']['height'],
              'pelvis',m['after']['pelvis'],'thumb',m['thumb_delta']['R'])
