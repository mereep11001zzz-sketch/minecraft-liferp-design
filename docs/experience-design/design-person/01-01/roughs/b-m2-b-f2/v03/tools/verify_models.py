#!/usr/bin/env python3
"""Independently check saved v02/v03 cuboids; never import the generator.

Run with Python 3, numpy and Pillow. Writes ../numeric-audit.json only.
The v02 comparison pose is an analytical rigid transform, not an edited v02
asset. JSON/geometry checks do not establish opening in Blockbench itself.
"""
import base64
import copy
import hashlib
import io
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
EPS = 1e-7
FINGERS = ('index', 'middle', 'ring', 'little', 'thumb')
BODY_SHIFT = np.array([0., -1.2, 0.])
THUMB_LOCAL_SHIFT = np.array([0., .25, 0.])
EXPECTED = {
    'B-M2': {
        'count': 27, 'v02_sha256': '095db74a8eb48e1d58a308aa2f18a7d704a096f7b78345664956e79ec826c419',
        'abdomen': [5.4, 5.4, 2.4], 'pelvis': [6.4, 3., 2.8],
        'forearm_cross': [1.8, 1.7], 'shin_cross': [2.3, 2.5], 'foot_width': 2.6,
        'arm_segments': [4.455, 3.645], 'arm_total': 8.1, 'finger_length': 1.4,
        'height': 29.6,
    },
    'B-F2': {
        'count': 29, 'v02_sha256': '3f094b02e6a3ee33ec19d519a48112f7b7bab40715072d7327031e62b1051d23',
        'abdomen': [4.6, 5.2, 2.1], 'pelvis': [6.2, 2.8, 2.6],
        'forearm_cross': [1.55, 1.45], 'shin_cross': [2.1, 2.3], 'foot_width': 2.4,
        'arm_segments': [4.18, 3.42], 'arm_total': 7.6, 'finger_length': 1.3,
        'height': 28.4,
    },
}


def close(a, b):
    return bool(np.allclose(a, b, atol=EPS, rtol=0))


def dimensions(e):
    return np.asarray(e['to'], float) - np.asarray(e['from'], float)


def rotation(e):
    x, y, z = np.radians(e.get('rotation', [0, 0, 0]))
    rx = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    rz = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return rz @ ry @ rx


def world_point(e, p):
    o = np.asarray(e['origin'], float)
    return o + rotation(e) @ (np.asarray(p, float) - o)


def relative_point(e, p):
    """Point in the cube's unrotated coordinate axes, relative to its pivot."""
    return rotation(e).T @ (np.asarray(p, float) - np.asarray(e['origin'], float))


def vertices(e):
    return np.array([world_point(e, p) for p in itertools.product(*zip(e['from'], e['to']))])


def relative_vertices(e, frame):
    return np.array([relative_point(frame, p) for p in vertices(e)])


def obb(e):
    lo, hi = np.asarray(e['from'], float), np.asarray(e['to'], float)
    return world_point(e, (lo+hi)/2), rotation(e), (hi-lo)/2


def sat(a, b):
    ca, ra, ha = obb(a)
    cb, rb, hb = obb(b)
    axes = [ra[:, i] for i in range(3)] + [rb[:, i] for i in range(3)]
    axes += [np.cross(ra[:, i], rb[:, j]) for i in range(3) for j in range(3)]
    gaps = []
    for axis in axes:
        norm = np.linalg.norm(axis)
        if norm < 1e-10:
            continue
        axis = axis / norm
        radii = np.dot(ha, np.abs(ra.T @ axis)) + np.dot(hb, np.abs(rb.T @ axis))
        gaps.append(float(abs(np.dot(cb-ca, axis)) - radii))
    gap = max(gaps)
    return {'connected': gap <= EPS, 'max_separating_axis_gap_u': gap,
            'minimum_penetration_u': max(0., -gap)}


def point_distance(e, point):
    local = relative_point(e, point) + np.asarray(e['origin'])
    outside = np.maximum(np.maximum(np.asarray(e['from']) - local, local - np.asarray(e['to'])), 0)
    return float(np.linalg.norm(outside))


def read_model(path):
    raw = (ROOT / path).read_bytes()
    data = json.loads(raw)
    return data, {e['name']: e for e in data['elements']}, hashlib.sha256(raw).hexdigest()


def tpose_copy(before):
    """Common comparison pose derived independently from the saved v02 data."""
    out = copy.deepcopy(before)
    transforms = []
    for side, sign in [('R', 1), ('L', -1)]:
        upper = before[f'arm_{side}_upper']
        old_s = np.asarray(upper['origin'], float)
        target_s = np.array([sign * (dimensions(before['chest'])[0]/2 + .2),
                             before['chest']['to'][1] - dimensions(upper)[0]/2, 0.])
        delta = sign * 90 - upper['rotation'][2]
        q = rotation({'rotation': [0, 0, delta]})
        names = [n for n in before if n.startswith(f'arm_{side}_') or n.startswith(f'hand_{side}_')]
        for n in names:
            e = out[n]
            o = np.asarray(before[n]['origin'])
            new_o = target_s + q @ (o-old_s)
            offset = new_o-o
            for field in ('from', 'to', 'origin'):
                e[field] = (np.asarray(before[n][field])+offset).tolist()
            e['rotation'][2] += delta
        transforms.append({'side': side, 'rotation_about_original_shoulder_degrees': delta,
                           'original_shoulder_u': old_s.tolist(), 'target_shoulder_u': target_s.tolist(),
                           'parts': names})
    return out, transforms


def unchanged_except_translation(old, new, shift):
    exclude = ('from', 'to', 'origin')
    return ({k:v for k,v in old.items() if k not in exclude} == {k:v for k,v in new.items() if k not in exclude}
            and all(close(np.asarray(new[k])-np.asarray(old[k]), shift) for k in exclude))


def shape_in_frame_preserved(old, new, old_frame, new_frame):
    return (close(relative_vertices(old, old_frame), relative_vertices(new, new_frame))
            and close(relative_point(old_frame, old['origin']), relative_point(new_frame, new['origin'])))


def intended_pairs(elements):
    pairs = [('head','neck'), ('neck','chest'), ('chest','abdomen'), ('abdomen','pelvis')]
    for side in ('R','L'):
        upper, lower, palm = [f'{prefix}_{side}_{part}' for prefix,part in [('arm','upper'),('arm','lower'),('hand','palm')]]
        thigh, shin, foot = [f'leg_{side}_{part}' for part in ('thigh','shin','foot')]
        pairs += [('chest', upper), (upper,lower), (lower,palm)]
        pairs += [(palm, f'hand_{side}_{finger}') for finger in FINGERS]
        pairs += [('pelvis',thigh), (thigh,shin), (shin,foot)]
    pairs += [('chest', n) for n in elements if n.startswith('breast_')]
    return pairs


def verify(code):
    exp = EXPECTED[code]
    old_path = f'v02/models/LifeRP_{code}_plain_base_v02.bbmodel'
    new_path = f'v03/models/LifeRP_{code}_plain_base_v03.bbmodel'
    old, before, old_sha = read_model(old_path)
    new, after, new_sha = read_model(new_path)
    before_t, pose_transforms = tpose_copy(before)
    checks = []

    def check(label, passed, **details):
        checks.append({'check': label, 'pass': bool(passed), **details})

    check('v02_source_bytes_unchanged', old_sha == exp['v02_sha256'])
    check('same_number_and_names_of_cuboids', len(old['elements']) == len(new['elements']) == exp['count'] and set(before) == set(after), count=len(after))
    check('unique_names_uuids_editable_cubes', len(after) == len(new['elements']) and len({e['uuid'] for e in after.values()}) == len(after)
          and all(e.get('type') == 'cube' and not e.get('locked',False) and e.get('visibility',True) for e in after.values()))
    check('uuid_identity_preserved', all(before[n]['uuid'] == after[n]['uuid'] for n in before))
    check('generic_model_no_rig_no_animation', new['meta'] == old['meta'] and new['meta']['model_format'] == 'free'
          and not new.get('groups') and not new.get('animations') and not new.get('animation_controllers'))
    check('flat_complete_outliner', len(new['outliner']) == len(after) and set(new['outliner']) == {e['uuid'] for e in after.values()})
    check('finite_unscaled_unbeveled_positive_boxes', all(np.isfinite(np.array([e['from'],e['to'],e['origin'],e['rotation']])).all()
          and np.all(dimensions(e)>0) and e.get('inflate',0)==0 and not e.get('rescale',False) and close(e.get('stretch',[1,1,1]),[1,1,1]) for e in after.values()))
    im = Image.open(io.BytesIO(base64.b64decode(new['textures'][0]['source'].split(',',1)[1]))).convert('RGBA')
    colors = im.getcolors(im.width*im.height)
    check('same_single_plain_embedded_material', old['textures'] == new['textures'] and len(new['textures']) == 1
          and len(colors) == 1 and colors[0][1] == (152,165,178,255), rgba=list(colors[0][1]))
    check('face_materials_preserved', all(before[n]['faces'] == after[n]['faces'] for n in before))

    for n in ('head','neck','chest'):
        check(n+'_shape_preserved_translation_only', unchanged_except_translation(before[n],after[n],BODY_SHIFT), translation_u=BODY_SHIFT.tolist(), dimensions_u=dimensions(after[n]).tolist())
    check('head_single_cube_preserved', close(dimensions(after['head']),dimensions(before['head'])) and close(dimensions(after['head']),[dimensions(after['head'])[0]]*3))
    check('abdomen_trial_dimensions', close(dimensions(after['abdomen']),exp['abdomen']), before_u=dimensions(before['abdomen']).tolist(), after_u=dimensions(after['abdomen']).tolist())
    check('abdomen_longer_narrower_thinner', dimensions(after['abdomen'])[1] > dimensions(before['abdomen'])[1]
          and dimensions(after['abdomen'])[1] > dimensions(after['chest'])[1]
          and dimensions(after['abdomen'])[0] < dimensions(after['chest'])[0]
          and dimensions(after['abdomen'])[2] < dimensions(after['chest'])[2])
    check('pelvis_single_wide_low_thin_cuboid', close(dimensions(after['pelvis']), exp['pelvis'])
          and dimensions(after['pelvis'])[0] > max(dimensions(after['pelvis'])[[1,2]])
          and dimensions(after['pelvis'])[1] < dimensions(before['pelvis'])[1]
          and dimensions(after['pelvis'])[2] < dimensions(before['pelvis'])[2],
          before_u=dimensions(before['pelvis']).tolist(), after_u=dimensions(after['pelvis']).tolist())
    check('pelvis_bottom_and_centerline_preserved', close(after['pelvis']['from'][1],before['pelvis']['from'][1])
          and close((np.asarray(after['pelvis']['from'])+np.asarray(after['pelvis']['to']))[[0,2]],[0,0]))
    check('distinct_chest_abdomen_pelvis_depths', dimensions(after['chest'])[2] > dimensions(after['pelvis'])[2] > dimensions(after['abdomen'])[2])
    breasts = sorted(n for n in after if n.startswith('breast_'))
    check('sex_specific_breast_count', len(breasts) == (2 if code=='B-F2' else 0))
    for n in breasts:
        check(n+'_rotated_cube_preserved', unchanged_except_translation(before[n],after[n],BODY_SHIFT)
              and close(dimensions(after[n]),[2.4]*3) and close(after[n]['rotation'],[20,0,0]), edges_u=dimensions(after[n]).tolist(), rotation_deg=after[n]['rotation'])

    arms, hands, contacts = [], [], []
    for side,sign in [('R',1),('L',-1)]:
        un,ln,pn = f'arm_{side}_upper',f'arm_{side}_lower',f'hand_{side}_palm'
        u,l,p = after[un],after[ln],after[pn]
        s,e,w = [np.asarray(q['origin']) for q in (u,l,p)]
        lengths = [float(np.linalg.norm(e-s)),float(np.linalg.norm(w-e))]
        target = [sign*(dimensions(after['chest'])[0]/2+.2), after['chest']['to'][1]-dimensions(u)[0]/2, 0]
        check(side+'_true_T_pose_horizontal_segments', close(u['rotation'],[0,0,sign*90]) and close(l['rotation'],[0,0,sign*90])
              and close(e-s,[sign*exp['arm_segments'][0],0,0]) and close(w-e,[sign*exp['arm_segments'][1],0,0]))
        check(side+'_arm_total_and_55_45_preserved', close(lengths,exp['arm_segments']) and close(sum(lengths),exp['arm_total']) and close(lengths[0]/sum(lengths),.55), segment_lengths_u=lengths, total_u=sum(lengths), upper_fraction=lengths[0]/sum(lengths))
        check(side+'_shoulder_pose_placement_matches_common_rule', close(s,target), target_u=target, actual_u=s.tolist())
        check(side+'_upper_arm_box_shape_preserved', close(dimensions(before[un]),dimensions(u))
              and close(vertices(u),vertices(before_t[un])+BODY_SHIFT))
        check(side+'_upper_arm_top_aligns_chest_top', close(vertices(u)[:,1].max(),after['chest']['to'][1]))
        check(side+'_forearm_cross_section_reduced', close(dimensions(l)[[0,2]],exp['forearm_cross'])
              and np.all(dimensions(l)[[0,2]] < dimensions(before[ln])[[0,2]])
              and close(dimensions(l)[1],dimensions(before[ln])[1]), before_u=dimensions(before[ln])[[0,2]].tolist(), after_u=dimensions(l)[[0,2]].tolist())
        check(side+'_pivot_centrelines_preserved_in_comparison_pose', close(e,np.asarray(before_t[ln]['origin'])+BODY_SHIFT)
              and close(w,np.asarray(before_t[pn]['origin'])+BODY_SHIFT))
        check(side+'_elbow_wrist_on_distal_faces', close(world_point(u,[u['origin'][0],u['from'][1],u['origin'][2]]),e)
              and close(world_point(l,[l['origin'][0],l['from'][1],l['origin'][2]]),w))
        check(side+'_palm_same_shape_in_same_arm_pose', close(vertices(p),vertices(before_t[pn])+BODY_SHIFT)
              and close(p['origin'],np.asarray(before_t[pn]['origin'])+BODY_SHIFT))
        fingers=[after[f'hand_{side}_{f}'] for f in FINGERS]
        finger_lengths=[float(dimensions(f)[1]) for f in fingers]
        directions=[rotation(f)@np.array([0,-1,0]) for f in fingers]
        check(side+'_five_fingers_equal_length_parallel', close(finger_lengths,[exp['finger_length']]*5)
              and all(close(v,directions[0]) for v in directions), lengths_u=finger_lengths, direction=directions[0].tolist())
        check(side+'_other_four_fingers_preserved_relative_to_palm', all(shape_in_frame_preserved(before[f'hand_{side}_{f}'],after[f'hand_{side}_{f}'],before[pn],p) for f in FINGERS[:-1]))
        thumb = after[f'hand_{side}_thumb']; old_thumb = before[f'hand_{side}_thumb']
        old_pivot = relative_point(before[pn],old_thumb['origin']); new_pivot = relative_point(p,thumb['origin'])
        vdeltas = relative_vertices(thumb,p)-relative_vertices(old_thumb,before[pn])
        check(side+'_thumb_entire_box_and_pivot_move_proximally', close(new_pivot-old_pivot,THUMB_LOCAL_SHIFT)
              and close(vdeltas,np.tile(THUMB_LOCAL_SHIFT,(8,1))) and close(dimensions(thumb),dimensions(old_thumb)),
              pivot_delta_palm_axes_u=(new_pivot-old_pivot).tolist(), every_vertex_delta_palm_axes_u=vdeltas.tolist())
        check(side+'_thumb_wrist_distance_035_to_010', close(-old_pivot[1],.35) and close(-new_pivot[1],.10), before_u=float(-old_pivot[1]),after_u=float(-new_pivot[1]))
        inner = (p['from'][0] if side=='R' else p['to'][0])-p['origin'][0]
        check(side+'_thumb_origin_on_proximal_palm_side', close(new_pivot[0],inner)
              and -.5*dimensions(p)[1] < new_pivot[1] < 0 and abs(new_pivot[2]) <= dimensions(p)[2]/2)
        check(side+'_thumb_attaches_to_palm_not_forearm', sat(p,thumb)['connected'] and not sat(l,thumb)['connected']
              and point_distance(l,thumb['origin']) > EPS, thumb_palm_contact=sat(p,thumb), thumb_forearm=sat(l,thumb))
        roots=[relative_point(p,f['origin']) for f in fingers[:-1]]
        check(side+'_four_distal_finger_roots_on_palm', all(close(q[1],-dimensions(p)[1]) and abs(q[0]) <= dimensions(p)[0]/2 and abs(q[2]) <= dimensions(p)[2]/2 for q in roots))
        arms.append({'side':side,'shoulder_u':s.tolist(),'elbow_u':e.tolist(),'wrist_u':w.tolist(),'segments_u':lengths,'upper_fraction':lengths[0]/sum(lengths)})
        hands.append({'side':side,'old_thumb_pivot_relative_to_palm_u':old_pivot.tolist(),'new_thumb_pivot_relative_to_palm_u':new_pivot.tolist(),
                      'thumb_pivot_delta_palm_axes_u':(new_pivot-old_pivot).tolist(),'thumb_box_vertex_deltas_palm_axes_u':vdeltas.tolist(),
                      'finger_lengths_u':finger_lengths,'direction':directions[0].tolist()})
        tn,sn,fn=[f'leg_{side}_{part}' for part in ('thigh','shin','foot')]
        thigh,shin,foot=after[tn],after[sn],after[fn]
        check(side+'_thigh_box_entirely_preserved', before[tn]==thigh)
        check(side+'_three_leg_boxes_and_all_lengths_preserved', len([n for n in after if n.startswith(f'leg_{side}_')])==3
              and all(close([after[n][f][1] for f in ('from','to','origin')],[before[n][f][1] for f in ('from','to','origin')]) for n in (tn,sn,fn)))
        check(side+'_shin_narrower_thinner_with_same_axis', close(dimensions(shin)[[0,2]],exp['shin_cross'])
              and np.all(dimensions(shin)[[0,2]]<dimensions(thigh)[[0,2]]) and close(shin['origin'],before[sn]['origin']), cross_section_u=dimensions(shin)[[0,2]].tolist())
        check(side+'_foot_width_trial_length_and_floor_preserved', close(dimensions(foot)[0],exp['foot_width'])
              and close(dimensions(foot)[[1,2]],dimensions(before[fn])[[1,2]]) and close(foot['from'][1],0)
              and close([foot['from'][2],foot['to'][2]],[before[fn]['from'][2],before[fn]['to'][2]])
              and close(foot['origin'],before[fn]['origin']))
        pelvis=after['pelvis']; overlap=[max(0.,min(thigh['to'][i],pelvis['to'][i])-max(thigh['from'][i],pelvis['from'][i])) for i in (0,2)]
        gap=pelvis['from'][1]-thigh['to'][1]; area=overlap[0]*overlap[1]
        outer=thigh['to'][0]-pelvis['to'][0] if side=='R' else pelvis['from'][0]-thigh['from'][0]
        check(side+'_pelvis_thigh_positive_face_contact_no_gap', close(gap,0) and area>0 and close(outer,0), vertical_gap_u=gap, contact_xz_u=overlap, area_u2=area, outer_overhang_u=outer)
        contacts.append({'side':side,'vertical_gap_u':gap,'contact_xz_u':overlap,'area_u2':area,'outer_overhang_u':outer,'thigh_top_coverage':area/float(dimensions(thigh)[0]*dimensions(thigh)[2])})

    for part in ('palm',)+FINGERS:
        right,left=after[f'hand_R_{part}'],after[f'hand_L_{part}']
        reflected=vertices(right)*np.array([-1,1,1]); lv=vertices(left)
        err=max(min(np.linalg.norm(v-p) for p in lv) for v in reflected)
        pe=float(np.linalg.norm(np.asarray(right['origin'])*[-1,1,1]-np.asarray(left['origin'])))
        check('mirror_hands_'+part,err<EPS and pe<EPS,max_vertex_error_u=float(err),pivot_error_u=pe)

    full_vertices=np.concatenate([vertices(e) for e in after.values()])
    height=float(full_vertices[:,1].max()-full_vertices[:,1].min())
    check('expected_height_with_original_floor', close(height,exp['height']) and close(full_vertices[:,1].min(),0), height_u=height)
    required=[]; pairs=intended_pairs(after)
    for a,b in pairs:
        result=sat(after[a],after[b]);required.append({'parts':[a,b],**result})
        check('contact_'+a+'_'+b,result['connected'],**result)
    approved={frozenset(pair) for pair in pairs};extra=[]
    for a,b in itertools.combinations(after,2):
        if frozenset((a,b)) in approved:continue
        new_contact=sat(after[a],after[b])
        if new_contact['connected']:
            old_contact=sat(before_t[a],before_t[b])
            increased=(not old_contact['connected'] or new_contact['minimum_penetration_u']>old_contact['minimum_penetration_u']+EPS)
            extra.append({'parts':[a,b],'before_T':old_contact,'after_T':new_contact,'new_or_increased':increased})
    check('no_new_unrelated_intersections_against_common_T_pose',not any(x['new_or_increased'] for x in extra),additional_contacts=extra)
    failures=[c for c in checks if not c['pass']]
    return {'model':code,'pass':not failures,'check_count':len(checks),
            'before':{'file':old_path,'sha256':old_sha},'after':{'file':new_path,'sha256':new_sha},
            'v02_comparison_pose_transforms':pose_transforms,'checks':checks,'failures':failures,
            'arm_measurements':arms,'hand_measurements':hands,'pelvis_thigh_contacts':contacts,
            'required_contacts':required,'additional_contacts':extra,
            'maximum_positive_contact_roundoff_u':max(0.,max(r['max_separating_axis_gap_u'] for r in required))}


def main():
    reports=[verify(code) for code in ('B-M2','B-F2')]
    cross=[]
    male=read_model('v03/models/LifeRP_B-M2_plain_base_v03.bbmodel')[1]
    female=read_model('v03/models/LifeRP_B-F2_plain_base_v03.bbmodel')[1]
    for part in ('chest','arm_R_upper','leg_R_thigh'):
        cross.append({'check':'sex_specific_mass_retained_'+part,'pass':bool(np.all(dimensions(male[part])[[0,2]]>dimensions(female[part])[[0,2]])),
                      'male_width_depth_u':dimensions(male[part])[[0,2]].tolist(),'female_width_depth_u':dimensions(female[part])[[0,2]].tolist()})
    passed=all(r['pass'] for r in reports) and all(x['pass'] for x in cross)
    audit={'audit_version':1,'scope':'Independent re-read of saved v02/v03 JSON, without importing or reading the generator. Cuboid geometry and an analytical common T pose; no Blockbench application launch or image inspection.',
           'unit':'16 u = 1 m = 1 block','coordinate_convention':'+Y up, -Z front, right +X, Euler Rz @ Ry @ Rx',
           'tolerance_u':EPS,'pass':passed,'total_checks':sum(r['check_count'] for r in reports)+len(cross),
           'arm_measurement':'Euclidean shoulder pivot to elbow to wrist. Upper cuboid includes a 0.3 u proximal cap.',
           'thumb_measurement':'All eight cuboid vertices and origin are expressed in the actual palm local frame relative to the wrist origin. The expected proximal displacement is [0,+0.25,0] u.',
           'comparison_pose':'v02 arm and hand sets undergo a single rigid +/-82.5 degree shoulder rotation, then shoulder placement x=+/- (chest_width/2+0.2), y=chest_top-upper_arm_width/2, z=0; no shape edits to v02.',
           'models':reports,'cross_model_checks':cross}
    target=ROOT/'v03/numeric-audit.json';target.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pass':passed,'total_checks':audit['total_checks'],'output':'v03/numeric-audit.json',
                      'models':[{'model':r['model'],'pass':r['pass'],'checks':r['check_count'],'failures':r['failures'],'sha256_after':r['after']['sha256'],
                                 'max_contact_roundoff_u':r['maximum_positive_contact_roundoff_u'],'pelvis_thigh_contacts':r['pelvis_thigh_contacts']} for r in reports],
                      'cross_model_checks':cross},ensure_ascii=False,indent=2))
    return 0 if passed else 1


if __name__=='__main__':
    sys.exit(main())
