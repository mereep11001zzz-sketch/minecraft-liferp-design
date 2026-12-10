"""Independent v04 audit, reading only saved v03/v04 BBModel JSON files.

No generator, render helper, or metrics file is imported. Coordinates are
reconstructed here from cuboid bounds, pivots, and Euler rotations.
"""
import base64
import hashlib
import io
import itertools
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parents[2]
TOL = 1e-7
LIFT = .8
PARTS = ('index', 'middle', 'ring', 'little', 'thumb')


def clean(value):
    if isinstance(value, np.ndarray):
        return clean(value.tolist())
    if isinstance(value, (list, tuple)):
        return [clean(x) for x in value]
    if isinstance(value, (float, np.floating)):
        return round(float(value), 9)
    if isinstance(value, (np.integer,)):
        return int(value)
    return value


def rot(angles):
    x, y, z = [math.radians(v) for v in angles]
    rx = np.array(((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x))))
    ry = np.array(((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))))
    rz = np.array(((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1)))
    return rz @ ry @ rx


def verts(e):
    origin = np.array(e['origin'], float)
    r = rot(e['rotation'])
    return np.array([origin + r @ (np.array(p)-origin)
                     for p in itertools.product(*zip(e['from'], e['to']))])


def dims(e):
    return np.array(e['to'])-np.array(e['from'])


def close(actual, expected):
    return bool(np.max(np.abs(np.array(actual, dtype=float)-np.array(expected, dtype=float))) <= TOL)


def same_points(a, b):
    a, b = np.array(a), np.array(b)
    return len(a) == len(b) and all(np.min(np.linalg.norm(b-p, axis=1)) <= TOL for p in a)


def bounds(e):
    v = verts(e)
    return v.min(axis=0), v.max(axis=0)


def contact(a, b):
    amin, amax = bounds(a); bmin, bmax = bounds(b)
    overlap = np.minimum(amax, bmax)-np.maximum(amin, bmin)
    positive_gap = float(max(0.0, -overlap.min()))
    return positive_gap <= TOL and np.sum(overlap > TOL) >= 2, overlap, positive_gap


def local(palm, points):
    return (rot(palm['rotation']).T @ (np.array(points)-np.array(palm['origin'])).T).T


def read(path):
    raw = path.read_bytes()
    data = json.loads(raw)
    return data, hashlib.sha256(raw).hexdigest()


def audit_model(code):
    before_path = BASE/'v03/models'/f'LifeRP_{code}_plain_base_v03.bbmodel'
    after_path = BASE/'v04/models'/f'LifeRP_{code}_plain_base_v04.bbmodel'
    before, before_sha = read(before_path)
    after, after_sha = read(after_path)
    old = {e['name']: e for e in before['elements']}
    new = {e['name']: e for e in after['elements']}
    checks = []

    def check(name, passed, actual=None, expected=None):
        entry = {'check': name, 'pass': bool(passed)}
        if actual is not None: entry['actual'] = clean(actual)
        if expected is not None: entry['expected'] = clean(expected)
        checks.append(entry)

    expected_count = 27 if code == 'B-M2' else 29
    check('same_box_count', len(new) == len(old) == expected_count, len(new), expected_count)
    check('same_element_names', set(new) == set(old))
    check('same_element_order_and_uuid', [(e['name'],e['uuid']) for e in before['elements']] == [(e['name'],e['uuid']) for e in after['elements']])
    check('same_outliner_and_groups', before['outliner'] == after['outliner'] and before.get('groups', []) == after.get('groups', []) == [])
    check('no_rig_or_animation', not after.get('groups') and not after.get('animations'))
    check('generic_bbmodel_format', after['meta']['model_format'] == 'free')
    check('metadata_unchanged', before['meta'] == after['meta'])
    check('single_unchanged_material', before['textures'] == after['textures'] and len(after['textures']) == 1)
    texture = after['textures'][0]['source']
    with Image.open(io.BytesIO(base64.b64decode(texture.split(',',1)[1]))) as im:
        colors = im.convert('RGBA').getcolors(im.width*im.height)
    check('uniform_neutral_color', len(colors) == 1 and colors[0][1] == (152,165,178,255), colors[0][1])

    changed = {'abdomen','pelvis','leg_R_thigh','leg_L_thigh','hand_R_thumb','hand_L_thumb'}
    check('only_six_requested_elements_change', {n for n in old if old[n] != new[n]} == changed,
          sorted(n for n in old if old[n] != new[n]), sorted(changed))
    for name, e in new.items():
        check(name+'_is_unbevelled_cube', e.get('type') == 'cube' and e.get('inflate',0) == 0
              and e.get('stretch',[1,1,1]) == [1,1,1] and not e.get('rescale',False) and np.all(dims(e)>0))
        check(name+'_surface_properties_unchanged', {k:v for k,v in old[name].items() if k not in ('from','to','origin')} == {k:v for k,v in e.items() if k not in ('from','to','origin')})
        if name not in changed:
            check(name+'_entire_element_unchanged', old[name] == e)

    p0,p1=old['pelvis'],new['pelvis']
    check('pelvis_dimensions_unchanged', close(dims(p1),dims(p0)),dims(p1),dims(p0))
    check('pelvis_remains_wide_low_shallow_cuboid', dims(p1)[0] > dims(p1)[1] and dims(p1)[0] > dims(p1)[2])
    for key in ('from','to','origin'):
        check('pelvis_'+key+'_raised_as_whole_box', close(np.array(p1[key])-p0[key],[0,LIFT,0]),np.array(p1[key])-p0[key],[0,LIFT,0])

    a0,a1=old['abdomen'],new['abdomen']
    check('abdomen_only_lower_edge_raised', close(np.array(a1['from'])-a0['from'],[0,LIFT,0]))
    check('abdomen_upper_edge_fixed', a1['to'] == a0['to'])
    check('abdomen_width_depth_fixed', close(dims(a1)[[0,2]],dims(a0)[[0,2]]))
    check('abdomen_height_shortened_by_lift', abs((dims(a0)[1]-dims(a1)[1])-LIFT) <= TOL,dims(a1)[1],dims(a0)[1]-LIFT)
    check('abdomen_origin_remains_box_center', close(a1['origin'],(np.array(a1['from'])+a1['to'])/2))
    check('abdomen_still_narrower_than_chest', dims(a1)[0] < dims(new['chest'])[0] and dims(a1)[2] < dims(new['chest'])[2])

    leg_contacts = {}
    for side in ('R','L'):
        t0,t1=old[f'leg_{side}_thigh'],new[f'leg_{side}_thigh']
        check(side+'_thigh_knee_edge_fixed', t1['from'] == t0['from'])
        check(side+'_thigh_only_upper_edge_extended', close(np.array(t1['to'])-t0['to'],[0,LIFT,0]))
        check(side+'_thigh_hip_origin_raised', close(np.array(t1['origin'])-t0['origin'],[0,LIFT,0]))
        check(side+'_thigh_width_depth_fixed', close(dims(t1)[[0,2]],dims(t0)[[0,2]]))
        check(side+'_thigh_height_extension_is_only_joint_adjustment', abs(dims(t1)[1]-dims(t0)[1]-LIFT) <= TOL)
        check(side+'_shin_entire_element_fixed', old[f'leg_{side}_shin']==new[f'leg_{side}_shin'])
        check(side+'_foot_entire_element_fixed', old[f'leg_{side}_foot']==new[f'leg_{side}_foot'])
        check(side+'_floor_stays_zero', abs(new[f'leg_{side}_foot']['from'][1]) <= TOL)
        ok,overlap,gap=contact(p1,t1)
        area=float(overlap[0]*overlap[2])
        check(side+'_pelvis_thigh_face_connected',ok,{'overlap_xyz':clean(overlap),'positive_gap':gap})
        check(side+'_pelvis_bottom_equals_thigh_top',abs(p1['from'][1]-t1['to'][1]) <= TOL)
        leg_contacts[side]={'area_u2':round(area,9),'positive_gap_u':gap,'vertical_gap_u':round(p1['from'][1]-t1['to'][1],9)}

    contacts=[('head','neck'),('neck','chest'),('chest','abdomen'),('abdomen','pelvis')]
    for side in ('R','L'):
        contacts += [('chest',f'arm_{side}_upper'),(f'arm_{side}_upper',f'arm_{side}_lower'),
                     (f'arm_{side}_lower',f'hand_{side}_palm'),
                     (f'leg_{side}_thigh',f'leg_{side}_shin'),(f'leg_{side}_shin',f'leg_{side}_foot')]
        contacts += [(f'hand_{side}_palm',f'hand_{side}_{p}') for p in PARTS]
    for a,b in contacts:
        ok,overlap,gap=contact(new[a],new[b])
        check('contact_'+a+'__'+b,ok,{'positive_gap_u':gap,'overlap_xyz':clean(overlap)})

    hand_reports={}
    for side,sign in (('R',1),('L',-1)):
        palm=new[f'hand_{side}_palm'];thumb=new[f'hand_{side}_thumb'];old_thumb=old[f'hand_{side}_thumb']
        palm_min,palm_max=bounds(palm);v0,v1=verts(old_thumb),verts(thumb)
        reflection_y=float((palm_min[1]+palm_max[1])/2)
        reflected=v0.copy();reflected[:,1]=2*reflection_y-reflected[:,1]
        reflected_origin=np.array(old_thumb['origin']);reflected_origin[1]=2*reflection_y-reflected_origin[1]
        check(side+'_thumb_solid_is_upper_side_mirror',same_points(v1,reflected))
        check(side+'_thumb_pivot_is_upper_side_mirror',close(thumb['origin'],reflected_origin),thumb['origin'],reflected_origin)
        check(side+'_thumb_dimensions_fixed',close(dims(thumb),dims(old_thumb)),dims(thumb),dims(old_thumb))
        check(side+'_thumb_rotation_fixed',thumb['rotation']==old_thumb['rotation'])
        check(side+'_palm_and_forearm_not_twisted',palm==old[f'hand_{side}_palm'] and new[f'arm_{side}_lower']==old[f'arm_{side}_lower'])
        check(side+'_palm_normal_faces_front',close(rot(palm['rotation'])@np.array([0,0,-1]),[0,0,-1]))
        check(side+'_palm_upper_face_contains_thumb_pivot',
              abs(thumb['origin'][1]-palm_max[1]) <= TOL and
              palm_min[0]-TOL <= thumb['origin'][0] <= palm_max[0]+TOL and
              palm_min[2]-TOL <= thumb['origin'][2] <= palm_max[2]+TOL)
        lpivot=local(palm,[thumb['origin']])[0]
        old_lpivot=local(palm,[old_thumb['origin']])[0]
        check(side+'_thumb_wrist_near_distance_fixed',abs(lpivot[1]+.1) <= TOL and abs(lpivot[1]-old_lpivot[1]) <= TOL,lpivot[1],-.1)
        check(side+'_thumb_on_upper_side_in_palm_coordinates',abs(lpivot[0]-sign*dims(palm)[0]/2) <= TOL,lpivot[0],sign*dims(palm)[0]/2)
        lengths=[dims(new[f'hand_{side}_{part}'])[1] for part in PARTS]
        directions=[rot(new[f'hand_{side}_{part}']['rotation'])@np.array([0,-1,0]) for part in PARTS]
        check(side+'_five_equal_finger_lengths',max(lengths)-min(lengths) <= TOL,lengths)
        check(side+'_five_parallel_outward_fingers',all(close(d,[sign,0,0]) for d in directions),directions)
        other_max=max(float(verts(new[f'hand_{side}_{p}'])[:,1].max()) for p in PARTS if p!='thumb')
        clearance=float(v1[:,1].min()-other_max)
        check(side+'_entire_thumb_is_above_all_four_fingers',clearance > TOL,clearance)
        fore_min,fore_max=bounds(new[f'arm_{side}_lower']);thumb_min,thumb_max=bounds(thumb)
        axis_gaps=np.maximum(fore_min-thumb_max,thumb_min-fore_max)
        check(side+'_thumb_does_not_touch_forearm',bool(np.any(axis_gaps>TOL)),axis_gaps)
        check(side+'_thumb_is_inside_palm_side_of_wrist',(-lpivot[1]) > TOL and (-lpivot[1]) < dims(palm)[1]/2)
        shoulder=np.array(new[f'arm_{side}_upper']['origin']);elbow=np.array(new[f'arm_{side}_lower']['origin']);wrist=np.array(palm['origin'])
        up=float(np.linalg.norm(elbow-shoulder));lo=float(np.linalg.norm(wrist-elbow))
        check(side+'_arm_ratio_55_45_trial_preserved',abs(up/(up+lo)-.55)<=TOL,[up,lo,up/(up+lo)])
        check(side+'_arm_horizontal_T_preserved',abs(shoulder[1]-elbow[1])<=TOL and abs(elbow[1]-wrist[1])<=TOL
              and close((wrist-shoulder)/np.linalg.norm(wrist-shoulder),[sign,0,0]))
        check(side+'_arm_total_length_preserved',abs(up+lo-(8.1 if code=='B-M2' else 7.6))<=TOL,up+lo)
        hand_reports[side]={'world_pivot_before':clean(old_thumb['origin']),'world_pivot_after':clean(thumb['origin']),
                            'world_pivot_delta':clean(np.array(thumb['origin'])-old_thumb['origin']),
                            'world_box_center_delta':clean(v1.mean(0)-v0.mean(0)),
                            'palm_local_pivot_before':clean(old_lpivot),'palm_local_pivot_after':clean(lpivot),
                            'thumb_world_min_y':float(v1[:,1].min()),'four_fingers_world_max_y':other_max,
                            'above_four_fingers_clearance_u':clearance,
                            'root_distance_from_wrist_u':round(-lpivot[1],9),'forearm_separation_axes':clean(axis_gaps)}

    for part in ('palm',)+PARTS:
        right=verts(new[f'hand_R_{part}']);mirrored=right.copy();mirrored[:,0]*=-1
        check(part+'_hands_are_world_X_mirrors',same_points(mirrored,verts(new[f'hand_L_{part}'])))
        rp=np.array(new[f'hand_R_{part}']['origin']);rp[0]*=-1
        check(part+'_pivots_are_world_X_mirrors',close(rp,new[f'hand_L_{part}']['origin']))
    for name in ('pelvis','abdomen'):
        vv=verts(new[name]);mirror=vv.copy();mirror[:,0]*=-1
        check(name+'_centered_and_symmetric',same_points(vv,mirror))
    if code=='B-F2':
        for side in ('R','L'):
            be=new[f'breast_{side}']
            check(side+'_breast_cube_preserved',close(dims(be),[2.4,2.4,2.4]) and be==old[f'breast_{side}'])
            check(side+'_breast_rotation_preserved',be['rotation']==[20.0,0.0,0.0])
    all_before=np.concatenate([verts(e) for e in old.values()]);all_after=np.concatenate([verts(e) for e in new.values()])
    check('overall_height_preserved',abs(np.ptp(all_before[:,1])-np.ptp(all_after[:,1]))<=TOL,float(np.ptp(all_after[:,1])))
    check('head_and_chest_world_bounds_fixed',same_points(verts(old['head']),verts(new['head'])) and same_points(verts(old['chest']),verts(new['chest'])))
    failures=[c['check'] for c in checks if not c['pass']]
    return {'model':code,'pass':not failures,'check_count':len(checks),'failures':failures,
            'before':{'path':str(before_path.relative_to(BASE)),'sha256':before_sha},
            'after':{'path':str(after_path.relative_to(BASE)),'sha256':after_sha},
            'pelvis_lift_u':LIFT,'abdomen_shortening_u':round(float(dims(a0)[1]-dims(a1)[1]),9),
            'abdomen_height_before_after_u':[round(float(dims(a0)[1]),9),round(float(dims(a1)[1]),9)],
            'pelvis_dimensions_u':clean(dims(p1)),'leg_contacts':leg_contacts,'hands':hand_reports,'checks':checks}


if __name__=='__main__':
    reports=[audit_model('B-M2'),audit_model('B-F2')]
    data={'audit_version':'B-base v04 independent saved-JSON audit',
          'scope':'Only hip translation, lower abdomen shortening, proximal thigh extension, and upper-side thumb solids/pivots; no generation helper or metrics imported.',
          'unit':'u;16u=1m','coordinate_convention':'+Y up/head side, -Z front; Rz@Ry@Rx',
          'tolerance_u':TOL,'pass':all(r['pass'] for r in reports),'total_checks':sum(r['check_count'] for r in reports),
          'thumb_measurement':'World-Y reflection about each unchanged palm center plane. Solid and pivot both move to the upper side; their translation amounts differ because the attachment side reverses.',
          'models':reports}
    output=BASE/'v04/numeric-audit.json';output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pass':data['pass'],'total_checks':data['total_checks'],
                      'models':[{k:r[k] for k in ('model','pass','check_count','failures','before','after','pelvis_lift_u','abdomen_height_before_after_u','leg_contacts','hands')} for r in reports]},ensure_ascii=False,indent=2))
    if not data['pass']:raise SystemExit(1)
