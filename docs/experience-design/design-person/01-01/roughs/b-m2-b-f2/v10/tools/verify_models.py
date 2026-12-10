"""Independent static-geometry audit of saved v10 against saved v09.

This checker reads the four submitted JSON files directly. It never imports
revise_models.py or reads its metrics/changed-boxes data as evidence. Oriented
box transform, SAT and convex intersection helpers are carried forward from
the earlier independent verifier; the v10 requirements below are new.
"""
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import math
import sys
import numpy as np
from scipy.spatial import ConvexHull

BASE = Path(__file__).resolve().parents[2]
OUT = BASE / 'v10'
TOL = 2e-7
SOURCE_COMMIT = '02b3a24b02d5978a0372fe6106a66d7391708e2e'
PARAMETERS = {
    'B-M2': dict(count=27, pelvis=5.9, upper=[2.1,2.1], lower=[2.0,1.9],
                 finger=[.42,.60], thumb=[.49,.60], height=29.6),
    'B-F2': dict(count=29, pelvis=5.7, upper=[2.0,2.0], lower=[1.55,1.45],
                 finger=[.38,.55], thumb=[.45,.55], height=28.4),
}
FINGERS = ('index','middle','ring','little','thumb')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def matrix(e):
    """Blockbench XYZ Euler: column vectors use Rz @ Ry @ Rx."""
    x, y, z = [math.radians(float(v)) for v in e.get('rotation', [0, 0, 0])]
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rz @ ry @ rx


def transformed(e, local):
    o = np.asarray(e['origin'], float)
    return o + (np.asarray(local, float) - o) @ matrix(e).T


def vertices(e):
    a, b = np.asarray(e['from'], float), np.asarray(e['to'], float)
    return transformed(e, np.array(list(product(*zip(a, b)))))


def center(e):
    return transformed(e, (np.asarray(e['from']) + np.asarray(e['to'])) / 2)


def face_center(e, axis, upper):
    a, b = np.asarray(e['from'], float), np.asarray(e['to'], float)
    p = (a + b) / 2
    p[axis] = b[axis] if upper else a[axis]
    return transformed(e, p)


def sat(a, b):
    """Signed maximal separating-axis gap. Positive: disjoint; negative: overlap."""
    av, bv = vertices(a), vertices(b)
    aa, ba = matrix(a).T, matrix(b).T
    axes = [*aa, *ba, *(np.cross(x, y) for x in aa for y in ba)]
    gaps = []
    for axis in axes:
        n = np.linalg.norm(axis)
        if n < 1e-9:
            continue
        axis = axis / n
        ap, bp = av @ axis, bv @ axis
        gaps.append(float(max(bp.min() - ap.max(), ap.min() - bp.max())))
    return max(gaps)


def planes(e):
    c = center(e)
    half = (np.asarray(e['to'], float) - np.asarray(e['from'], float)) / 2
    normals, bounds = [], []
    for i, axis in enumerate(matrix(e).T):
        for sign in (-1, 1):
            n = sign * axis
            normals.append(n)
            bounds.append(float(n @ c + half[i]))
    return np.array(normals), np.array(bounds)


def intersection_volume(a, b):
    """Intersect all half-spaces; every vertex lies on at least three planes."""
    an, ab = planes(a)
    bn, bb = planes(b)
    ns, bs = np.concatenate([an, bn]), np.concatenate([ab, bb])
    points = []
    for ids in combinations(range(len(bs)), 3):
        selected = ns[list(ids)]
        if abs(np.linalg.det(selected)) < 1e-9:
            continue
        p = np.linalg.solve(selected, bs[list(ids)])
        if np.all(ns @ p <= bs + 1e-8):
            points.append(p)
    if not points:
        return 0.0
    points = np.unique(np.round(points, 9), axis=0)
    if len(points) < 4:
        return 0.0
    return float(ConvexHull(points).volume)


def point_visible_from_front(point, blockers):
    """Front camera looks along +Z. Check an infinite ray toward the camera."""
    direction = np.array([0., 0., -1.])
    for e in blockers:
        n, b = planes(e)
        tmin, tmax = 1e-8, float('inf')
        for normal, bound in zip(n, b):
            den = float(normal @ direction)
            residual = float(bound - normal @ point)
            if abs(den) < 1e-10:
                if residual < -1e-8:
                    tmin, tmax = 1., 0.
                    break
            elif den > 0:
                tmax = min(tmax, residual / den)
            else:
                tmin = max(tmin, residual / den)
        if tmax >= tmin:
            return False
    return True


class Audit:
    def __init__(self, code, pose):
        self.code, self.pose = code, pose
        self.checks = []

    def check(self, name, passed, observed=None, expected=None):
        row = dict(name=name, passed=bool(passed))
        if observed is not None:
            row['observed'] = native(observed)
        if expected is not None:
            row['expected'] = native(expected)
        self.checks.append(row)

    def close(self, name, observed, expected, tolerance=TOL):
        a, b = np.asarray(observed, float), np.asarray(expected, float)
        self.check(name, a.shape == b.shape and np.allclose(a, b, rtol=0, atol=tolerance), observed, expected)

    def exact(self, name, observed, expected):
        self.check(name, observed == expected)


def native(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, dict):
        return {k: native(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [native(v) for v in value]
    return value


def dims(e):
    return np.subtract(e['to'], e['from'])


def bounds(e):
    return np.array([e['from'], e['to']], float)


def center_local(e):
    return np.mean(bounds(e), axis=0)


def audit_model(code, pose):
    p = PARAMETERS[code]
    before_path = BASE / 'v09/models' / f'LifeRP_{code}_{pose}_v09.bbmodel'
    after_path = OUT / 'models' / f'LifeRP_{code}_{pose}_v10.bbmodel'
    before, after = [json.loads(x.read_text()) for x in (before_path, after_path)]
    old, new = [{e['name']: e for e in m['elements']} for m in (before, after)]
    a = Audit(code, pose)
    allowed = {'pelvis'} | {f'leg_{s}_thigh' for s in ('R','L')}
    allowed |= {f'arm_{s}_upper' for s in ('R','L')}
    allowed |= {f'hand_{s}_{f}' for s in ('R','L') for f in FINGERS}
    if code == 'B-M2':
        allowed |= {f'arm_{s}_lower' for s in ('R','L')}
    else:
        allowed |= {'abdomen','breast_R','breast_L'}
    changed = [n for n in old if new.get(n) != old[n]]
    a.check('cuboid_identity_and_order', len(new) == p['count'] and list(new)==list(old)
            and [e['uuid'] for e in new.values()]==[e['uuid'] for e in old.values()]
            and len({e['uuid'] for e in new.values()})==p['count']
            and all(e.get('type')=='cube' for e in new.values()))
    a.exact('only_authorized_elements_changed', sorted(changed), sorted(allowed))
    a.check('all_unmodified_elements_exactly_preserved', all(new[n]==old[n] for n in old if n not in allowed))
    a.check('model_structure_materials_and_animation_state_preserved',
            all(after.get(k)==before.get(k) for k in set(before)|set(after) if k not in ('name','model_identifier','elements')))
    a.check('every_element_metadata_field_preserved', all(
        {k:v for k,v in new[n].items() if k not in ('from','to')} ==
        {k:v for k,v in old[n].items() if k not in ('from','to')} for n in old))
    a.check('every_origin_exactly_preserved', all(new[n]['origin']==old[n]['origin'] for n in old))
    a.check('every_rotation_exactly_preserved', all(new[n]['rotation']==old[n]['rotation'] for n in old))
    a.check('all_boxes_have_positive_dimensions', all(np.all(dims(e)>TOL) for e in new.values()))

    pelvis, opelvis = new['pelvis'], old['pelvis']
    a.close('pelvis_width', dims(pelvis)[0], p['pelvis'])
    a.close('pelvis_only_X_boundaries_changed', bounds(pelvis)[:,1:], bounds(opelvis)[:,1:])
    a.close('pelvis_X_center_preserved', center_local(pelvis)[0], center_local(opelvis)[0])
    widths = {label:float(dims(new[label])[0]) for label in ('chest','abdomen','pelvis')}
    old_widths = {label:float(dims(old[label])[0]) for label in widths}
    contrasts = dict(chest_to_abdomen=widths['chest']-widths['abdomen'],
                     pelvis_to_abdomen=widths['pelvis']-widths['abdomen'])
    old_contrasts = dict(chest_to_abdomen=old_widths['chest']-old_widths['abdomen'],
                         pelvis_to_abdomen=old_widths['pelvis']-old_widths['abdomen'])
    if code == 'B-F2':
        a.close('female_abdomen_width', dims(new['abdomen'])[0], 5.0)
        a.close('female_abdomen_only_X_boundaries_changed', bounds(new['abdomen'])[:,1:], bounds(old['abdomen'])[:,1:])
        a.close('female_abdomen_X_center_preserved', center_local(new['abdomen'])[0], center_local(old['abdomen'])[0])
        a.check('female_chest_to_abdomen_width_contrast_reduced', 0 < contrasts['chest_to_abdomen'] < old_contrasts['chest_to_abdomen'], contrasts['chest_to_abdomen'], old_contrasts['chest_to_abdomen'])
        a.check('female_pelvis_to_abdomen_width_contrast_reduced', 0 < contrasts['pelvis_to_abdomen'] < old_contrasts['pelvis_to_abdomen'], contrasts['pelvis_to_abdomen'], old_contrasts['pelvis_to_abdomen'])

    limbs, hands, breasts = {}, {}, {}
    for side in ('R','L'):
        thigh, shin, foot = [new[f'leg_{side}_{x}'] for x in ('thigh','shin','foot')]
        ot = old[thigh['name']]
        outer_row, inner_row = (1,0) if side=='R' else (0,1)
        a.close(f'{side}/thigh_outer_X_matches_pelvis', bounds(thigh)[outer_row,0], bounds(pelvis)[outer_row,0])
        a.close(f'{side}/thigh_inner_X_preserved', bounds(thigh)[inner_row,0], bounds(ot)[inner_row,0])
        a.close(f'{side}/thigh_Y_Z_preserved', bounds(thigh)[:,1:], bounds(ot)[:,1:])
        a.check(f'{side}/thigh_root_fully_under_pelvis', thigh['from'][0]>=pelvis['from'][0]-TOL and thigh['to'][0]<=pelvis['to'][0]+TOL and thigh['from'][2]>=pelvis['from'][2]-TOL and thigh['to'][2]<=pelvis['to'][2]+TOL)
        a.close(f'{side}/pelvis_thigh_boundary_no_vertical_gap', thigh['to'][1], pelvis['from'][1])
        a.close(f'{side}/pelvis_thigh_actual_contact', sat(pelvis,thigh), 0)
        a.close(f'{side}/thigh_shin_actual_contact', sat(thigh,shin), 0)
        a.close(f'{side}/shin_foot_actual_contact', sat(shin,foot), 0)
        th, sh = float(dims(thigh)[1]), float(dims(shin)[1])
        a.close(f'{side}/leg_ratio_48_52_preserved', th/(th+sh), .48)
        a.check(f'{side}/leg_lengths_preserved_and_shin_longer', th==float(dims(ot)[1]) and sh==float(dims(old[shin['name']])[1]) and th<sh)

        upper, lower, palm = [new[f'{kind}_{side}_{part}'] for kind,part in (('arm','upper'),('arm','lower'),('hand','palm'))]
        shoulder, elbow, wrist = [np.array(e['origin'],float) for e in (upper,lower,palm)]
        ul,ll = float(np.linalg.norm(elbow-shoulder)),float(np.linalg.norm(wrist-elbow))
        a.close(f'{side}/arm_ratio_48_52_preserved', ul/(ul+ll), .48)
        a.check(f'{side}/forearm_longer_by_axis_and_box', ul<ll and dims(upper)[1]<dims(lower)[1])
        for label,e,expected in (('upper',upper,p['upper']),('lower',lower,p['lower'])):
            oe=old[e['name']]
            a.close(f'{side}/{label}_cross_section', dims(e)[[0,2]], expected)
            a.close(f'{side}/{label}_length_boundaries_preserved', bounds(e)[:,1], bounds(oe)[:,1])
            a.close(f'{side}/{label}_cross_section_center_preserved', center_local(e)[[0,2]], center_local(oe)[[0,2]])
        a.close(f'{side}/upper_distal_face_center_at_elbow', face_center(upper,1,False), elbow)
        a.close(f'{side}/forearm_distal_face_center_at_wrist', face_center(lower,1,False), wrist)
        a.close(f'{side}/upper_forearm_collinear', (elbow-shoulder)/ul, (wrist-elbow)/ll)
        a.close(f'{side}/elbow_boxes_actual_contact', sat(upper,lower), 0)
        a.close(f'{side}/wrist_boxes_actual_contact', sat(lower,palm), 0)
        a.check(f'{side}/shoulder_still_contacts_chest', sat(upper,new['chest'])<=TOL, sat(upper,new['chest']))
        neck_gap = sat(upper,new['neck'])
        a.check(f'{side}/upper_arm_clear_of_neck', neck_gap>TOL, neck_gap)
        if pose=='relaxed_down':
            a.check(f'{side}/upper_arm_below_neck_bottom', vertices(upper)[:,1].max()<=new['neck']['from'][1]+TOL, float(vertices(upper)[:,1].max()))
        elbow_jump=np.abs(dims(upper)[[0,2]]-dims(lower)[[0,2]])/2
        wrist_jump=np.abs(dims(lower)[[0,2]]-dims(palm)[[1,2]])/2
        if code=='B-M2':
            a.check(f'{side}/male_elbow_centered_edge_step_at_most_0_1u', np.all(elbow_jump<=.1+TOL), elbow_jump)
            a.check(f'{side}/male_wrist_centered_edge_step_at_most_0_1u', np.all(wrist_jump<=.1+TOL), wrist_jump)
            a.check(f'{side}/male_forearm_cross_section_not_larger_than_upper', np.all(dims(lower)[[0,2]]<=dims(upper)[[0,2]]+TOL))
        limbs[side]=dict(shoulder_u=shoulder,elbow_u=elbow,wrist_u=wrist,
                          upper_axis_u=ul,forearm_axis_u=ll,upper_box_u=float(dims(upper)[1]),forearm_box_u=float(dims(lower)[1]),
                          thigh_u=th,shin_u=sh,knee_Y_u=thigh['from'][1],
                          upper_cross_section_u=dims(upper)[[0,2]],forearm_cross_section_u=dims(lower)[[0,2]],
                          elbow_edge_steps_u=elbow_jump,wrist_edge_steps_u=wrist_jump,neck_gap_SAT_u=neck_gap)

        finger_details={}
        a.check(f'{side}/one_palm_and_five_distinct_fingers', sorted(n for n in new if n.startswith(f'hand_{side}_'))==sorted([palm['name']]+[f'hand_{side}_{f}' for f in FINGERS]))
        for f in FINGERS:
            e=new[f'hand_{side}_{f}']; oe=old[e['name']]
            expected=p['thumb'] if f=='thumb' else p['finger']
            a.close(f'{side}/{f}_long_axis_boundaries_preserved',bounds(e)[:,0],bounds(oe)[:,0])
            a.close(f'{side}/{f}_cross_section',dims(e)[[1,2]],expected)
            a.close(f'{side}/{f}_cross_section_center_preserved',center_local(e)[[1,2]],center_local(oe)[[1,2]])
            contact=sat(palm,e)
            a.check(f'{side}/{f}_root_contacts_palm',contact<=TOL,contact)
            finger_details[f]=dict(length_u=float(dims(e)[0]),cross_section_u=dims(e)[[1,2]],palm_contact_SAT_u=contact)
        gaps=[]
        for f,g in combinations(FINGERS,2):
            gap=sat(new[f'hand_{side}_{f}'],new[f'hand_{side}_{g}'])
            gaps.append(dict(fingers=[f,g],signed_SAT_gap_u=gap))
        min_gap=min(x['signed_SAT_gap_u'] for x in gaps)
        a.check(f'{side}/all_ten_finger_pairs_have_positive_clearance',min_gap>TOL,min_gap)
        thumb=new[f'hand_{side}_thumb']
        thumb_volume=intersection_volume(palm,thumb)
        a.check(f'{side}/thumb_palm_contact_has_positive_volume',thumb_volume>1e-5,thumb_volume)
        a.check(f'{side}/thumb_clear_of_forearm',sat(thumb,lower)>TOL,sat(thumb,lower))
        hands[side]=dict(fingers=finger_details,all_pair_gaps=gaps,minimum_finger_gap_SAT_u=min_gap,thumb_palm_intersection_u3=thumb_volume)

        if code=='B-F2':
            e,oe=new[f'breast_{side}'],old[f'breast_{side}']
            a.close(f'{side}/breast_cube_size',dims(e),[2.1]*3)
            a.close(f'{side}/breast_attachment_is_preserved_back_face_center',face_center(e,2,True),oe['origin'])
            a.close(f'{side}/breast_downward_rotation_preserved',e['rotation'],[-35,0,0])
            volume=intersection_volume(e,new['chest'])
            a.check(f'{side}/breast_positive_chest_overlap',volume>1e-5,volume)
            front=matrix(e)@np.array([0.,0.,-1.]);top=matrix(e)@np.array([0.,1.,0.])
            a.check(f'{side}/breast_front_downward_and_two_front_facing_planes',front[1]<0 and front[2]<0 and top[2]<0,dict(front=front,top=top))
            blockers=[v for n,v in new.items() if n!=e['name']]
            edge=transformed(e,[[x,e['to'][1],e['from'][2]] for x in (e['from'][0],e['to'][0])])
            visible=[point_visible_from_front(pnt,blockers) for pnt in (face_center(e,2,False),face_center(e,1,True),edge.mean(axis=0))]
            a.check(f'{side}/breast_front_top_and_shared_edge_samples_visible',all(visible),visible)
            breasts[side]=dict(dimensions_u=dims(e),attachment_u=e['origin'],rotation=e['rotation'],chest_overlap_u3=volume,front_normal=front,top_normal=top,visible_samples=visible)

    mirror_errors={}
    for name in new:
        if '_R' in name:
            rv=vertices(new[name])*[-1,1,1];lv=vertices(new[name.replace('_R','_L')])
            mirror_errors[name]=float(np.linalg.norm(rv[:,None,:]-lv[None,:,:],axis=2).min(axis=1).max())
    a.check('all_left_right_boxes_geometrically_mirrored',max(mirror_errors.values())<TOL,max(mirror_errors.values()))
    all_points=np.concatenate([vertices(e) for e in new.values()])
    a.close('floor_and_full_height_preserved',[all_points[:,1].min(),all_points[:,1].max()],[0,p['height']])
    return native(dict(code=code,pose=pose,source_path=str(before_path.relative_to(BASE)),source_sha256=digest(before_path),
                       model_path=str(after_path.relative_to(BASE)),model_sha256=digest(after_path),
                       changed_elements=changed,unchanged_elements=[n for n in old if n not in changed],
                       widths_u=widths,before_widths_u=old_widths,width_contrasts_u=contrasts,before_width_contrasts_u=old_contrasts,
                       limbs=limbs,hands=hands,breasts=breasts,mirror_max_error_u=max(mirror_errors.values()),
                       total_checks=len(a.checks),passed=sum(c['passed'] for c in a.checks),failed=sum(not c['passed'] for c in a.checks),checks=a.checks))


def main():
    rows=[audit_model(code,pose) for code in PARAMETERS for pose in ('open','relaxed_down')]
    pose_checks=[]
    for code in PARAMETERS:
        models=[json.loads((OUT/'models'/f'LifeRP_{code}_{pose}_v10.bbmodel').read_text()) for pose in ('open','relaxed_down')]
        es=[{e['name']:e for e in m['elements']} for m in models]
        shared_shapes={n:bool(np.allclose(dims(es[0][n]),dims(es[1][n]),rtol=0,atol=TOL)) for n in es[0]}
        pose_checks.append(dict(name=f'{code}/same_box_dimensions_in_both_poses',passed=all(shared_shapes.values()),failing_boxes=[n for n,v in shared_shapes.items() if not v]))
    report=dict(edition='LifeRP 01-01 v10 independent saved-model numeric audit',source_commit=SOURCE_COMMIT,source_candidate='v09',
                units='16u = 1m; 1 Minecraft block = 1m',tolerance_u=TOL,
                method='Direct saved JSON; no generator, metrics or changed-boxes table used as evidence. RzRyRx cuboid transforms, oriented-box separating-axis tests, convex intersection volumes, and frontal visibility samples. Geometric helper formulas carried forward from the independent v09 checker.',
                ratio_definition='Arm axes: shoulder to elbow and elbow to wrist. Arm boxes retain proximal 0.3u cap. Leg ratio: thigh and shin lengths excluding feet.',
                male_edge_step_limit_u=.1,
                edge_step_limit_note='A local trial criterion for centered adjacent rectangular sections; visual shoulder/elbow bulk is reviewed independently.',
                finger_gap_note='Positive SAT gap proves spatial separation, not a universal screen-pixel gap. Female natural hand minimum is small; enlarged figure review remains necessary.',
                scope='Static geometry only. Rendered appearance, PDF proofing, actual Blockbench application opening, adoption, animation and MOD behavior are separate.',
                models=rows,cross_pose_checks=pose_checks,
                total_checks=sum(x['total_checks'] for x in rows)+len(pose_checks),
                passed=sum(x['passed'] for x in rows)+sum(x['passed'] for x in pose_checks),
                failed=sum(x['failed'] for x in rows)+sum(not x['passed'] for x in pose_checks))
    report['pass']=report['failed']==0
    report['total_failures']=report['failed']
    (OUT/'numeric-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('total_checks','passed','failed')},ensure_ascii=False))
    for row in rows:
        for c in row['checks']:
            if not c['passed']:
                print(json.dumps(dict(code=row['code'],pose=row['pose'],**c),ensure_ascii=False))
    for c in pose_checks:
        if not c['passed']:
            print(json.dumps(c,ensure_ascii=False))
    if report['failed']:
        sys.exit(1)


if __name__=='__main__':
    main()
