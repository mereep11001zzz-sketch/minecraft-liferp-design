"""Apply the three limited v04 changes to immutable saved v03 T-pose models.

Move the whole pelvis upward, shorten the abdomen from below, and extend
only the proximal thigh ends to meet the raised pelvis. Reflect each thumb
solid and pivot to the palm's head-side face without rotating any arm/hand.
"""
import copy
import hashlib
import json
from pathlib import Path

import numpy as np

from model_geometry import clean, dimensions, measure_model, move, rotation_matrix, world_vertices

ROOT=Path(__file__).resolve().parents[2]
V04=ROOT/'v04'
PELVIS_RISE=.8


def upper_thumb(thumb,palm):
    """Reflect solid vertices and pivot about the palm's world horizontal midplane.

    The thumb's rotation is unchanged. Re-encode the reflected cuboid using
    the same local axes, preserving its dimensions and distal direction.
    """
    assert thumb['rotation'] in ([0,0,90],[0,0,-90])
    center_y=palm['origin'][1]
    verts=world_vertices(thumb)
    verts[:,1]=2*center_y-verts[:,1]
    origin=np.array(thumb['origin'],float)
    origin[1]=2*center_y-origin[1]
    inverse=rotation_matrix(thumb['rotation']).T
    local=(inverse@(verts-origin).T).T+origin
    thumb['from']=clean(local.min(axis=0))
    thumb['to']=clean(local.max(axis=0))
    thumb['origin']=clean(origin)


def thumb_info(model,side):
    e={x['name']:x for x in model['elements']}
    palm=e[f'hand_{side}_palm'];thumb=e[f'hand_{side}_thumb']
    v=world_vertices(thumb)
    fingers=np.concatenate([world_vertices(e[f'hand_{side}_{n}']) for n in ('index','middle','ring','little')])
    info=measure_model(model)['hands'][side]
    return {'world_pivot':thumb['origin'],'world_center':clean(v.mean(axis=0)),
            'world_bounds':[clean(v.min(axis=0)),clean(v.max(axis=0))],
            'palm_world_origin':palm['origin'],
            'palm_local_pivot':info['parts']['thumb']['pivot'],
            'palm_local_center':info['parts']['thumb']['center'],
            'root_distance_from_wrist':info['thumb_root_distance_from_wrist'],
            'min_thumb_y_minus_max_four_fingers_y':round(float(v[:,1].min()-fingers[:,1].max()),9),
            'distal_direction_world':clean(rotation_matrix(thumb['rotation'])@np.array([0,-1,0]))}


def revise(code):
    src=ROOT/'v03/models'/f'LifeRP_{code}_plain_base_v03.bbmodel'
    original=json.loads(src.read_text());model=copy.deepcopy(original)
    before={e['name']:e for e in original['elements']};after={e['name']:e for e in model['elements']}
    move(after['pelvis'],[0,PELVIS_RISE,0])
    abdomen=after['abdomen']
    abdomen['from'][1]=round(abdomen['from'][1]+PELVIS_RISE,9)
    abdomen['origin'][1]=round((abdomen['from'][1]+abdomen['to'][1])/2,9)
    for side in ('R','L'):
        thigh=after[f'leg_{side}_thigh']
        thigh['to'][1]=round(thigh['to'][1]+PELVIS_RISE,9)
        thigh['origin'][1]=round(thigh['origin'][1]+PELVIS_RISE,9)
        upper_thumb(after[f'hand_{side}_thumb'],after[f'hand_{side}_palm'])
    changed=[name for name in before if before[name]!=after[name]]
    allowed=['abdomen','pelvis','hand_R_thumb','hand_L_thumb','leg_R_thigh','leg_L_thigh']
    assert set(changed)==set(allowed)
    assert model['textures']==original['textures']
    model['name']=f'LifeRP_{code}_plain_base_v04'
    model['model_identifier']=f'liferp_{code.lower().replace("-","_")}_plain_base_v04'
    dst=V04/'models'/f'LifeRP_{code}_plain_base_v04.bbmodel'
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n')
    reopened=json.loads(dst.read_text())
    thumb_changes={}
    for side in ('R','L'):
        b=thumb_info(original,side);a=thumb_info(reopened,side)
        thumb_changes[side]={'before':b,'after':a,
            'world_pivot_delta':clean(np.array(a['world_pivot'])-b['world_pivot']),
            'world_box_center_delta':clean(np.array(a['world_center'])-b['world_center']),
            'operation':'Reflect actual vertices and pivot through palm-center world-Y plane; keep rotation unchanged. Not a uniform translation.'}
    return {'code':code,'before_path':src.relative_to(ROOT).as_posix(),'after_path':dst.relative_to(ROOT).as_posix(),
            'before_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'after_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),
            'sha256':{'before':hashlib.sha256(src.read_bytes()).hexdigest(),'after':hashlib.sha256(dst.read_bytes()).hexdigest()},
            'before':measure_model(original),'after':measure_model(reopened),
            'pelvis_rise':PELVIS_RISE,'abdomen_lower_edge_rise':PELVIS_RISE,
            'thigh_upper_edge_extension':PELVIS_RISE,'changed_elements':changed,
            'unchanged_elements':[name for name in before if before[name]==after[name]],
            'thumb_changes':thumb_changes}


if __name__=='__main__':
    V04.mkdir(exist_ok=True)
    record={'edition':'B-base v04','status':'pre-adoption rough; review pending','units_per_metre':16,
            'source_commit':'ee01b21f699782b9e7cf10649fb3a1694386f38a',
            'scope':'Only pelvis height, lower abdomen length, proximal thigh connection and thumb upper-side placement. Other elements unchanged.',
            'pelvis_rise_trial':PELVIS_RISE,
            'pose_rule':'Both source and delivered models are the same static T-pose; no presentation posing or forearm twisting.',
            'hand_rule':'World +Y is head-side; palm faces -Z; four fingers point outward (+X right, -X left); both thumb solids and pivots are on the palm upper side near the wrist.',
            'ratio_note':'55:45 remains a comparison trial, not an adopted dimension.',
            'models':[revise('B-M2'),revise('B-F2')]}
    (V04/'metrics.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    for m in record['models']:
        print(m['code'],'abdomen',m['before']['abdomen'],'->',m['after']['abdomen'],
              'height',m['before']['height'],'->',m['after']['height'],
              'thumb R',m['thumb_changes']['R']['world_pivot_delta'],m['thumb_changes']['R']['world_box_center_delta'],
              'above-four',m['thumb_changes']['R']['after']['min_thumb_y_minus_max_four_fingers_y'])
