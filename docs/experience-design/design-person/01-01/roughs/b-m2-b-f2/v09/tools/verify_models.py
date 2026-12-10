"""Independently audit the saved v09 cuboids against the immutable v08 B files.

This checker reads JSON only. It does not import the model generator, old
verification modules, or metrics.json. Vertex transforms, convex intersections,
joint distances and the frontal chest-face checks are computed here afresh.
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
OUT = BASE / 'v09'
TOL = 2e-7
SOURCE_COMMIT = '06d856dacf779cb2b1ab2909248f477d5ad7f274'
PARAMETERS = {
    'B-M2': dict(count=27, total_arm=8.5, total_leg=12.1,
                 knee=7.492, height=29.6, chest_top=22.8,
                 shoulder_y=22.2, foot_top=1.2, hip_y=13.3),
    'B-F2': dict(count=29, total_arm=8.0, total_leg=11.6,
                 knee=7.132, height=28.4, chest_top=21.8,
                 shoulder_y=21.3, foot_top=1.1, hip_y=12.7),
}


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


def audit_model(code, pose):
    p = PARAMETERS[code]
    before_path = BASE / 'v08/models' / f'LifeRP_{code}_B_{pose}_v08.bbmodel'
    after_path = OUT / 'models' / f'LifeRP_{code}_{pose}_v09.bbmodel'
    before = json.loads(before_path.read_text())
    after = json.loads(after_path.read_text())
    a = Audit(code, pose)
    old = {e['name']: e for e in before['elements']}
    new = {e['name']: e for e in after['elements']}
    a.exact('element_count', len(after['elements']), p['count'])
    a.exact('element_name_order', list(new), list(old))
    a.exact('element_UUID_order', [e['uuid'] for e in after['elements']], [e['uuid'] for e in before['elements']])
    a.exact('UUIDs_unique', len(set(e['uuid'] for e in after['elements'])), p['count'])
    for k in ('meta', 'groups', 'outliner', 'textures', 'animations', 'resolution'):
        a.exact(f'model_{k}_unchanged', after.get(k), before.get(k))
    a.check('no_animations_or_groups_added', not after.get('animations') and not after.get('groups'))
    a.check('all_elements_are_cuboids', all(e.get('type') == 'cube' for e in after['elements']))

    changed = [name for name in old if old[name] != new.get(name)]
    allowed = {name for name in old if name.startswith(('arm_', 'hand_')) or name.endswith(('_thigh', '_shin'))}
    if code == 'B-F2':
        allowed |= {'breast_R', 'breast_L'}
    a.exact('exact_changed_element_set', sorted(changed), sorted(allowed))
    for name in old:
        if name not in allowed:
            a.exact(f'fixed_element/{name}', new[name], old[name])
        # Geometry coordinates may move; all identity, materials and box metadata stay.
        for k in old[name]:
            if k not in ('from', 'to', 'origin', 'rotation'):
                a.exact(f'element_metadata/{name}/{k}', new[name].get(k), old[name][k])

    measured_arms = {}
    measured_hands = {}
    measured_legs = {}
    for side in ('R', 'L'):
        upper, lower, palm = [new[f'{prefix}_{side}_{part}'] for prefix, part in [('arm', 'upper'), ('arm', 'lower'), ('hand', 'palm')]]
        ou, ol, op = [old[e['name']] for e in (upper, lower, palm)]
        shoulder, elbow, wrist = [np.asarray(e['origin'], float) for e in (upper, lower, palm)]
        old_shoulder = np.asarray(ou['origin'], float)
        ul, ll = float(np.linalg.norm(elbow - shoulder)), float(np.linalg.norm(wrist - elbow))
        box_ul = float(upper['to'][1] - upper['from'][1])
        box_ll = float(lower['to'][1] - lower['from'][1])
        a.close(f'{side}/shoulder_shift', shoulder - old_shoulder, [0, .6, 0])
        a.close(f'{side}/shoulder_Y', shoulder[1], p['shoulder_y'])
        a.close(f'{side}/arm_total_joint_length', ul + ll, p['total_arm'])
        a.close(f'{side}/arm_joint_ratio', ul / (ul + ll), .48)
        a.check(f'{side}/upper_joint_shorter_than_forearm', ul < ll, [ul, ll])
        a.check(f'{side}/upper_box_shorter_than_forearm', box_ul < box_ll, [box_ul, box_ll])
        a.close(f'{side}/upper_proximal_overlap', upper['to'][1] - upper['origin'][1], .3)
        a.close(f'{side}/elbow_on_upper_distal_face_center', face_center(upper, 1, False), elbow)
        a.close(f'{side}/wrist_on_forearm_distal_face_center', face_center(lower, 1, False), wrist)
        a.close(f'{side}/upper_forearm_collinear', (elbow - shoulder) / ul, (wrist - elbow) / ll)
        for e, oe in ((upper, ou), (lower, ol)):
            a.close(f'{side}/{e["name"]}/rotation_unchanged', e['rotation'], oe['rotation'])
            dims = np.subtract(e['to'], e['from'])
            old_dims = np.subtract(oe['to'], oe['from'])
            a.close(f'{side}/{e["name"]}/cross_section_unchanged', dims[[0, 2]], old_dims[[0, 2]])
        arm_top = float(vertices(upper)[:, 1].max())
        arm_neck_gap = sat(upper, new['neck'])
        a.check(f'{side}/arm_does_not_intersect_neck', arm_neck_gap > TOL, arm_neck_gap)
        if pose == 'relaxed_down':
            a.check(f'{side}/shoulder_top_below_neck_bottom', arm_top < new['neck']['from'][1] + TOL, arm_top, new['neck']['from'][1])
            a.check(f'{side}/shoulder_top_near_chest_top', 0 <= p['chest_top'] - arm_top < .15, p['chest_top'] - arm_top)
        measured_arms[side] = dict(shoulder=shoulder, elbow=elbow, wrist=wrist,
                                  upper_joint_u=ul, forearm_joint_u=ll,
                                  total_joint_u=ul+ll, upper_joint_fraction=ul/(ul+ll),
                                  upper_box_u=box_ul, forearm_box_u=box_ll,
                                  upper_box_fraction=box_ul/(box_ul+box_ll),
                                  shoulder_top_y_u=arm_top, neck_separation_sat_u=arm_neck_gap)

        hand_delta = wrist - np.asarray(op['origin'], float)
        hand_details = {}
        hand_names = [f'hand_{side}_{part}' for part in ('palm', 'index', 'middle', 'ring', 'little', 'thumb')]
        a.exact(f'{side}/hand_cuboid_count', len([n for n in new if n.startswith(f'hand_{side}_')]), 6)
        for name in hand_names:
            e, oe = new[name], old[name]
            a.close(f'{name}/same_translation_from', np.subtract(e['from'], oe['from']), hand_delta)
            a.close(f'{name}/same_translation_to', np.subtract(e['to'], oe['to']), hand_delta)
            a.close(f'{name}/same_translation_pivot', np.subtract(e['origin'], oe['origin']), hand_delta)
            a.close(f'{name}/rotation_preserved', e['rotation'], oe['rotation'])
            a.close(f'{name}/dimensions_preserved', np.subtract(e['to'], e['from']), np.subtract(oe['to'], oe['from']))
            a.close(f'{name}/world_vertices_relative_to_wrist_preserved', vertices(e)-wrist, vertices(oe)-np.asarray(op['origin']))
            hand_details[name] = dict(relative_pivot=np.asarray(e['origin'])-wrist,
                                      dimensions=np.subtract(e['to'], e['from']), rotation=e['rotation'])
        a.close(f'{side}/thumb_pivot_relative_to_palm_preserved',
                np.asarray(new[f'hand_{side}_thumb']['origin'])-wrist,
                np.asarray(old[f'hand_{side}_thumb']['origin'])-np.asarray(op['origin']))
        for name in hand_names[1:]:
            gap = sat(palm, new[name])
            a.check(f'{name}/root_still_contacts_palm', gap <= TOL, gap)
        for n1, n2 in combinations(hand_names[1:], 2):
            gap = sat(new[n1], new[n2])
            a.check(f'{n1}/{n2}/finger_boxes_nonintersecting', gap >= -TOL, gap)
        a.close(f'{side}/palm_wrist_center_matches_forearm', face_center(palm, 0, side == 'L'), wrist)
        measured_hands[side] = dict(translation=hand_delta, elements=hand_details)

        thigh, shin, foot = [new[f'leg_{side}_{part}'] for part in ('thigh', 'shin', 'foot')]
        ot, os, of = [old[e['name']] for e in (thigh, shin, foot)]
        th, sh = thigh['to'][1]-thigh['from'][1], shin['to'][1]-shin['from'][1]
        a.close(f'{side}/leg_total_without_foot', th+sh, p['total_leg'])
        a.close(f'{side}/leg_ratio_thigh_fraction', th/(th+sh), .48)
        a.check(f'{side}/thigh_shorter_than_shin', th < sh, [th, sh])
        a.close(f'{side}/knee_height', thigh['from'][1], p['knee'])
        a.close(f'{side}/knee_joint_no_gap', thigh['from'][1], shin['to'][1])
        a.close(f'{side}/shin_pivot_at_knee', shin['origin'][1], p['knee'])
        a.close(f'{side}/thigh_pelvis_no_gap', thigh['to'][1], new['pelvis']['from'][1])
        a.close(f'{side}/shin_foot_no_gap', shin['from'][1], foot['to'][1])
        a.close(f'{side}/thigh_hip_fixed', thigh['to'][1], p['hip_y'])
        a.close(f'{side}/shin_bottom_fixed', shin['from'][1], p['foot_top'])
        a.close(f'{side}/foot_floor', vertices(foot)[:, 1].min(), 0)
        a.exact(f'{side}/foot_complete_element_fixed', foot, of)
        a.exact(f'{side}/thigh_pivot_fixed', thigh['origin'], ot['origin'])
        a.close(f'{side}/pelvis_thigh_front_plane', thigh['from'][2], new['pelvis']['from'][2])
        a.close(f'{side}/pelvis_thigh_back_plane', thigh['to'][2], new['pelvis']['to'][2])
        for e, oe in ((thigh, ot), (shin, os)):
            a.close(f'{e["name"]}/X_and_Z_bounds_fixed', np.array([e['from'], e['to']])[:, [0, 2]], np.array([oe['from'], oe['to']])[:, [0, 2]])
            a.exact(f'{e["name"]}/rotation_fixed', e['rotation'], oe['rotation'])
        a.exact(f'{side}/three_leg_cuboids', sorted(n for n in new if n.startswith(f'leg_{side}_')), sorted([thigh['name'], shin['name'], foot['name']]))
        measured_legs[side] = dict(thigh_u=th, shin_u=sh, total_without_foot_u=th+sh,
                                  thigh_fraction=th/(th+sh), knee_y_u=thigh['from'][1],
                                  knee_rise_from_v08_B_u=thigh['from'][1]-ot['from'][1])

    # Compare geometry sets under X reflection; Euler-angle representations may differ.
    mirror_errors = {}
    for name in new:
        if '_R' not in name:
            continue
        counterpart = name.replace('_R', '_L')
        rv = vertices(new[name]) * [-1, 1, 1]
        lv = vertices(new[counterpart])
        error = float(np.linalg.norm(rv[:, None, :]-lv[None, :, :], axis=2).min(axis=1).max())
        a.check(f'mirror/{name}', error < TOL, error)
        mirror_errors[name] = error
    all_points = np.concatenate([vertices(e) for e in new.values()])
    a.close('full_height', all_points[:, 1].max()-all_points[:, 1].min(), p['height'])
    a.close('floor_Y', all_points[:, 1].min(), 0)
    a.close('top_of_head', all_points[:, 1].max(), p['height'])
    a.close('neck_height_unchanged', new['neck']['to'][1]-new['neck']['from'][1], .8)

    chest_report = {}
    if code == 'B-F2':
        camera = np.array([0., 0., -1.])
        for side in ('R', 'L'):
            e, oe = new[f'breast_{side}'], old[f'breast_{side}']
            for key in ('from', 'to', 'origin'):
                a.exact(f'{e["name"]}/{key}_fixed', e[key], oe[key])
            a.close(f'{e["name"]}/only_X_rotation_changed', e['rotation'], [-35, 0, 0])
            a.close(f'{e["name"]}/cube_dimensions', np.subtract(e['to'], e['from']), [2.4]*3)
            a.close(f'{e["name"]}/pivot_is_back_face_center', face_center(e, 2, True), e['origin'])
            gap, volume = sat(e, new['chest']), intersection_volume(e, new['chest'])
            a.check(f'{e["name"]}/thorax_overlap_SAT', gap < -TOL, gap)
            a.check(f'{e["name"]}/thorax_positive_intersection_volume', volume > 1e-5, volume)
            front_normal = matrix(e) @ [0., 0., -1.]
            top_normal = matrix(e) @ [0., 1., 0.]
            front_center, top_center = face_center(e, 2, False), face_center(e, 1, True)
            a.check(f'{e["name"]}/front_normal_downward', front_normal[1] < 0, front_normal)
            a.check(f'{e["name"]}/front_face_faces_front_camera', front_normal @ camera > 0, front_normal @ camera)
            a.check(f'{e["name"]}/top_face_faces_front_camera', top_normal @ camera > 0, top_normal @ camera)
            edge_local = [[x, e['to'][1], e['from'][2]] for x in (e['from'][0], e['to'][0])]
            edge = transformed(e, edge_local)
            a.close(f'{e["name"]}/shared_edge_is_frontmost', edge[:, 2], [vertices(e)[:, 2].min()]*2)
            a.check(f'{e["name"]}/front_and_top_project_on_opposite_sides_of_edge', front_center[1] < edge[0, 1] < top_center[1], [front_center[1], edge[0, 1], top_center[1]])
            blockers = [x for name, x in new.items() if name != e['name']]
            a.check(f'{e["name"]}/front_face_center_visible_without_occlusion', point_visible_from_front(front_center, blockers), front_center)
            a.check(f'{e["name"]}/top_face_center_visible_without_occlusion', point_visible_from_front(top_center, blockers), top_center)
            a.check(f'{e["name"]}/shared_edge_midpoint_visible_without_occlusion', point_visible_from_front(edge.mean(axis=0), blockers), edge.mean(axis=0))
            chest_report[side] = dict(rotation=e['rotation'], fixed_pivot=e['origin'],
                                      front_normal=front_normal, top_normal=top_normal,
                                      front_face_center=front_center, top_face_center=top_center,
                                      shared_front_edge=edge,
                                      projected_front_height_u=2.4*abs(front_normal[2]),
                                      projected_top_height_u=2.4*abs(top_normal[2]),
                                      thorax_SAT_signed_gap_u=gap,
                                      thorax_intersection_volume_u3=volume,
                                      caveat='Projected full face heights exclude occlusion. Visibility checks sample face centers and the shared edge; rendered views are reviewed separately.')

    return native(dict(code=code, pose=pose, source_path=str(before_path.relative_to(BASE)),
                       source_sha256=digest(before_path), model_path=str(after_path.relative_to(BASE)),
                       model_sha256=digest(after_path), changed_elements=changed,
                       measured_arms=measured_arms, measured_hands=measured_hands,
                       measured_legs=measured_legs, chest=chest_report,
                       mirror_max_errors_u=mirror_errors,
                       total_checks=len(a.checks), passed=sum(x['passed'] for x in a.checks),
                       failed=sum(not x['passed'] for x in a.checks), checks=a.checks))


def main():
    rows = [audit_model(code, pose) for code in PARAMETERS for pose in ('open', 'relaxed_down')]
    source_hashes = {}
    for row in rows:
        source_hashes[row['source_path']] = row['source_sha256']
        source_hashes[row['model_path']] = row['model_sha256']
    report = dict(edition='LifeRP 01-01 v09 independent saved-model numeric audit',
                  source_commit=SOURCE_COMMIT, source_candidate='v08 B',
                  units='16u = 1m; 1 Minecraft block = 1m',
                  tolerance_u=TOL,
                  method='Direct saved JSON reads; independent RzRyRx transforms, oriented-box SAT, half-space convex intersection volumes, joint distances and frontal visibility rays. No generator, metrics file or prior audit module imported.',
                  ratio_definition='Arms: shoulder pivot to elbow pivot and elbow pivot to wrist, with separate cuboid-length measurements including the upper-arm 0.3u proximal cap. Legs: thigh and shin lengths excluding the foot cuboid.',
                  total_checks=sum(x['total_checks'] for x in rows),
                  passed=sum(x['passed'] for x in rows), failed=sum(x['failed'] for x in rows),
                  total_failures=sum(x['failed'] for x in rows),
                  sources=[dict(path=path, sha256=sha) for path, sha in sorted(source_hashes.items())],
                  models=rows,
                  scope='Static geometry only. Visual silhouette review, PDF inspection, actual Blockbench opening, adoption, rigs, animation and MOD behavior are separate checks.')
    report['pass'] = report['failed'] == 0
    path = OUT / 'numeric-audit.json'
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({k: report[k] for k in ('total_checks', 'passed', 'failed')}, ensure_ascii=False))
    for row in rows:
        for check in row['checks']:
            if not check['passed']:
                print(json.dumps(dict(code=row['code'], pose=row['pose'], **check), ensure_ascii=False))
    if report['failed']:
        sys.exit(1)


if __name__ == '__main__':
    main()
