#!/usr/bin/env python3
"""Independently measure saved v12 Blockbench JSON against the exact v11 source.

The generator and its metrics are deliberately not imported or used as evidence.
Only the four source/candidate .bbmodel files are read.  Cuboids use the saved
free-format ZYX Euler convention (column vectors: Rz @ Ry @ Rx).  This audit
does not certify application opening, animation or subjective adoption.
"""
from __future__ import annotations

from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import math
import sys

import numpy as np
from scipy.spatial import ConvexHull

BASE = Path(__file__).resolve().parents[2]
OUT = BASE / 'v12'
SOURCE_COMMIT = 'a975d880d90d763bf01179d1d96b00afae0843ad'
TOL = 2e-7
FINGERS = ('index', 'middle', 'ring', 'little', 'thumb')
EXPECTED = {
    'B-M2': dict(count=27, height=29.6, abdomen=[5.9, 3.2, 2.8],
                 pelvis=[5.5, 1.5, 2.4], arm_axis=4.25, knee=7.492,
                 upper=[2.1, 2.1], lower=[2.0, 1.9]),
    'B-F2': dict(count=29, height=28.4, abdomen=[5.7, 3.0, 2.6],
                 pelvis=[5.3, 1.5, 2.2], arm_axis=4.0, knee=7.132,
                 upper=[2.0, 2.0], lower=[1.55, 1.45]),
}
SOURCE_HASHES = {
    ('B-M2', 'open'): 'e8912eb5aab294cce486aa3ec29d233850338d2c280f346587de33ae080d096b',
    ('B-M2', 'relaxed_down'): '873dd2c89f0cf142e306bf17f933e46b08e5d9ee5d68ecc3852fb206efe9eaef',
    ('B-F2', 'open'): '60f7f4392a3cc7d87e79f60a96aa135d76e5599c41580da79795581170732274',
    ('B-F2', 'relaxed_down'): 'bdfb64c8fb0fdd5e251fddf9660133eecd089fa39dbf7ee538523630797f1a2d',
}


def native(value):
    if isinstance(value, np.ndarray): return value.tolist()
    if isinstance(value, (np.floating, np.integer, np.bool_)): return value.item()
    if isinstance(value, dict): return {key: native(v) for key, v in value.items()}
    if isinstance(value, (list, tuple)): return [native(v) for v in value]
    return value


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def dims(element): return np.subtract(element['to'], element['from'])
def center(element): return np.mean([element['from'], element['to']], axis=0)


def matrix(element):
    x, y, z = np.radians(element.get('rotation', [0, 0, 0]))
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
            @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
            @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def transform(element, points):
    origin = np.asarray(element['origin'], dtype=float)
    return origin + (np.asarray(points, dtype=float) - origin) @ matrix(element).T


def vertices(element):
    return transform(element, list(product(*zip(element['from'], element['to']))))


def face_center(element, axis, upper):
    point = center(element)
    point[axis] = element['to' if upper else 'from'][axis]
    return transform(element, point)


def planes(element):
    world_center = transform(element, center(element))
    half = dims(element) / 2
    normals, distances = [], []
    for i, axis in enumerate(matrix(element).T):
        for sign in (-1, 1):
            normal = sign * axis
            normals.append(normal)
            distances.append(normal @ world_center + half[i])
    return np.asarray(normals), np.asarray(distances)


def sat(first, second):
    """Maximum signed separating-axis gap; positive proves separation."""
    a, b = vertices(first), vertices(second)
    aa, ba = matrix(first).T, matrix(second).T
    gaps = []
    for axis in [*aa, *ba, *(np.cross(u, v) for u in aa for v in ba)]:
        norm = np.linalg.norm(axis)
        if norm < 1e-9: continue
        axis = axis / norm
        ap, bp = a @ axis, b @ axis
        gaps.append(max(bp.min() - ap.max(), ap.min() - bp.max()))
    return float(max(gaps))


def intersection_volume(first, second):
    an, ad = planes(first)
    bn, bd = planes(second)
    normals, distances = np.concatenate([an, bn]), np.concatenate([ad, bd])
    points = []
    for ids in combinations(range(len(distances)), 3):
        ns = normals[list(ids)]
        if abs(np.linalg.det(ns)) < 1e-9: continue
        point = np.linalg.solve(ns, distances[list(ids)])
        if np.all(normals @ point <= distances + 1e-8): points.append(point)
    if not points: return 0.0
    points = np.unique(np.round(points, 9), axis=0)
    if len(points) < 4 or np.linalg.matrix_rank(points - points[0], tol=1e-8) < 3: return 0.0
    return float(ConvexHull(points).volume)


def visible_from_front(point, blockers):
    direction = np.array([0.0, 0.0, -1.0])
    for normals, distances in blockers:
        low, high = 1e-8, float('inf')
        for normal, distance in zip(normals, distances):
            denominator = float(normal @ direction)
            residual = float(distance - normal @ point)
            if abs(denominator) < 1e-10:
                if residual < -1e-8:
                    low, high = 1.0, 0.0
                    break
            elif denominator > 0:
                high = min(high, residual / denominator)
            else:
                low = max(low, residual / denominator)
        if high >= low: return False
    return True


def visibility_fraction(element, axis, upper, blockers, resolution=17):
    axes = [i for i in range(3) if i != axis]
    visible = []
    for s, t in product(np.linspace(.03, .97, resolution), repeat=2):
        point = center(element)
        point[axis] = element['to' if upper else 'from'][axis]
        for i, fraction in zip(axes, (s, t)):
            point[i] = element['from'][i] + fraction * dims(element)[i]
        visible.append(visible_from_front(transform(element, point), blockers))
    return sum(visible) / len(visible)


def section_on_chest_front(element, chest):
    x = center(element)[0]
    ya, yb = element['from'][1], element['to'][1]
    za, zb = element['from'][2], element['to'][2]
    polygon = transform(element, [[x, ya, za], [x, yb, za], [x, yb, zb], [x, ya, zb]])
    plane_z, crossings = chest['from'][2], []
    for start, end in zip(polygon, np.roll(polygon, -1, axis=0)):
        if (start[2] - plane_z) * (end[2] - plane_z) < 0:
            crossings.append(start + (plane_z - start[2]) / (end[2] - start[2]) * (end - start))
    return polygon, sorted(crossings, key=lambda point: point[1])


class Audit:
    def __init__(self): self.rows = []

    def check(self, name, condition, observed=None, expected=None):
        row = {'name': name, 'passed': bool(condition)}
        if observed is not None: row['observed'] = native(observed)
        if expected is not None: row['expected'] = native(expected)
        self.rows.append(row)

    def close(self, name, actual, expected):
        a, b = np.asarray(actual, dtype=float), np.asarray(expected, dtype=float)
        self.check(name, a.shape == b.shape and np.allclose(a, b, atol=TOL, rtol=0), actual, expected)


def audit_model(code, pose):
    required = EXPECTED[code]
    source = BASE / 'v11/models' / f'LifeRP_{code}_{pose}_v11.bbmodel'
    candidate = OUT / 'models' / f'LifeRP_{code}_{pose}_v12.bbmodel'
    before, after = (json.loads(path.read_bytes()) for path in (source, candidate))
    old, new = ({element['name']: element for element in model['elements']} for model in (before, after))
    a = Audit()
    a.check('source_is_exact_previously_saved_v11_bytes', digest(source) == SOURCE_HASHES[(code, pose)], digest(source), SOURCE_HASHES[(code, pose)])
    a.check('element_order_names_UUIDs_and_count_preserved', list(old) == list(new)
            and len(new) == required['count']
            and [e['uuid'] for e in old.values()] == [e['uuid'] for e in new.values()]
            and len({e['uuid'] for e in new.values()}) == required['count'])
    a.check('all_elements_remain_positive_uninflated_cuboids', all(e.get('type') == 'cube'
            and e.get('inflate', 0) == 0 and np.all(dims(e) > TOL) for e in new.values()))
    a.check('structure_materials_UVs_animations_and_outliner_preserved', all(before.get(k) == after.get(k)
            for k in set(before) | set(after) if k not in ('name', 'model_identifier', 'elements'))
            and after.get('groups') == []
            and all({k: v for k, v in new[n].items() if k not in ('from', 'to', 'origin', 'rotation')}
                    == {k: v for k, v in old[n].items() if k not in ('from', 'to', 'origin', 'rotation')} for n in old))
    allowed = {'abdomen', 'pelvis', 'leg_R_thigh', 'leg_L_thigh',
               'arm_R_upper', 'arm_R_lower', 'arm_L_upper', 'arm_L_lower'}
    if code == 'B-F2': allowed |= {'breast_R', 'breast_L'}
    changed = [name for name in old if old[name] != new[name]]
    a.check('only_authorized_elements_changed', set(changed) == allowed, changed, sorted(allowed))
    fixed = [name for name in old if name not in allowed]
    a.check('head_neck_chest_shins_feet_and_all_hand_elements_exactly_preserved', all(new[n] == old[n] for n in fixed), fixed)
    a.check('body_and_limb_rotations_preserved', all(new[n]['rotation'] == old[n]['rotation'] for n in old if not n.startswith('breast_')))

    abdomen, pelvis, chest = new['abdomen'], new['pelvis'], new['chest']
    short = float(dims(old['abdomen'])[1] - dims(abdomen)[1])
    a.close('abdomen_dimensions', dims(abdomen), required['abdomen'])
    a.close('abdomen_shortened_from_lower_end_by_one_u', [short, abdomen['from'][1] - old['abdomen']['from'][1], abdomen['to'][1] - old['abdomen']['to'][1]], [1, 1, 0])
    a.close('abdomen_stays_centered_on_X_Z', center(abdomen)[[0, 2]], [0, 0])
    a.close('pelvis_dimensions_preserved_including_one_point_five_u_height', dims(pelvis), required['pelvis'])
    a.close('pelvis_translated_up_by_exact_torso_shortening', [np.subtract(pelvis[k], old['pelvis'][k]) for k in ('from', 'to', 'origin')], [[0, short, 0]] * 3)
    a.close('chest_abdomen_and_abdomen_pelvis_contacts_remain_closed', [sat(chest, abdomen), sat(abdomen, pelvis)], [0, 0])
    torso_steps = (dims(abdomen)[[0, 2]] - dims(pelvis)[[0, 2]]) / 2
    a.close('abdomen_pelvis_readable_step_in_front_and_side', torso_steps, [.2, .2])
    a.check('abdomen_is_not_more_pinched', np.all(dims(abdomen)[[0, 2]] >= dims(old['abdomen'])[[0, 2]])
            and dims(chest)[0] - dims(abdomen)[0] < dims(chest)[0] - dims(old['abdomen'])[0])

    limbs, hands, breasts, waist_contacts = {}, {}, {}, {}
    for side in ('R', 'L'):
        thigh, shin, foot = [new[f'leg_{side}_{part}'] for part in ('thigh', 'shin', 'foot')]
        old_thigh = old[thigh['name']]
        thigh_added = float(dims(thigh)[1] - dims(old_thigh)[1])
        a.close(f'{side}/thigh_length_added_only_at_root', [thigh_added, thigh['to'][1] - old_thigh['to'][1], thigh['from'][1] - old_thigh['from'][1]], [short, short, 0])
        a.close(f'{side}/thigh_width_depth_positions_and_rotation_preserved', [thigh['from'][0], thigh['from'][2], thigh['to'][0], thigh['to'][2], *thigh['rotation']], [old_thigh['from'][0], old_thigh['from'][2], old_thigh['to'][0], old_thigh['to'][2], *old_thigh['rotation']])
        a.close(f'{side}/thigh_root_pivot_follows_pelvis_only', np.subtract(thigh['origin'], old_thigh['origin']), [0, short, 0])
        a.close(f'{side}/knee_and_all_lower_leg_boxes_fixed', [thigh['from'][1], shin['to'][1]], [required['knee'], required['knee']])
        a.check(f'{side}/shin_and_foot_exact_JSON_inherited', shin == old[shin['name']] and foot == old[foot['name']])
        a.close(f'{side}/pelvis_thigh_knee_ankle_contacts_closed', [sat(pelvis, thigh), sat(thigh, shin), sat(shin, foot)], [0, 0, 0])
        overlap = np.minimum(pelvis['to'], thigh['to']) - np.maximum(pelvis['from'], thigh['from'])
        outer = thigh['to'][0] - pelvis['to'][0] if side == 'R' else pelvis['from'][0] - thigh['from'][0]
        front, back = pelvis['from'][2] - thigh['from'][2], thigh['to'][2] - pelvis['to'][2]
        a.check(f'{side}/pelvis_thigh_root_has_nonzero_contact_area', overlap[0] > TOL and overlap[2] > TOL, overlap[[0, 2]])
        a.close(f'{side}/existing_pelvis_thigh_steps_preserved_without_repeat_shrinking', [outer, front, back], [.2, .2, .2])
        waist_contacts[side] = dict(contact_area_u2=float(overlap[0] * overlap[2]), outer_step_u=outer,
                                   front_step_u=front, back_step_u=back, thigh_dimensions_u=dims(thigh),
                                   thigh_added_u=thigh_added, torso_shortened_u=short)

        upper, lower, palm = [new[f'{kind}_{side}_{part}'] for kind, part in [('arm', 'upper'), ('arm', 'lower'), ('hand', 'palm')]]
        old_upper, old_lower, old_palm = [old[e['name']] for e in (upper, lower, palm)]
        shoulder, elbow, wrist = [np.asarray(e['origin'], dtype=float) for e in (upper, lower, palm)]
        ul, ll = float(np.linalg.norm(elbow - shoulder)), float(np.linalg.norm(wrist - elbow))
        old_ul = float(np.linalg.norm(np.subtract(old_lower['origin'], old_upper['origin'])))
        old_ll = float(np.linalg.norm(np.subtract(old_palm['origin'], old_lower['origin'])))
        a.close(f'{side}/shoulder_and_wrist_fixed', [shoulder, wrist], [old_upper['origin'], old_palm['origin']])
        a.close(f'{side}/common_joint_axis_lengths_and_fifty_fifty_ratio', [ul, ll, ul / (ul + ll)], [required['arm_axis'], required['arm_axis'], .5])
        a.close(f'{side}/shoulder_to_wrist_total_length_preserved', ul + ll, old_ul + old_ll)
        a.check(f'{side}/upper_arm_actually_longer_than_source', ul > old_ul + TOL and dims(upper)[1] > dims(old_upper)[1] + TOL, [ul - old_ul, dims(upper)[1] - dims(old_upper)[1]])
        a.close(f'{side}/upper_shoulder_cap_and_actual_box_lengths', [dims(upper)[1], dims(lower)[1], upper['to'][1] - upper['origin'][1]], [ul + .3, ll, .3])
        a.close(f'{side}/sex_specific_arm_thickness_inherited', [*dims(upper)[[0, 2]], *dims(lower)[[0, 2]]], [*required['upper'], *required['lower']])
        a.close(f'{side}/actual_faces_meet_at_elbow_and_wrist', [face_center(upper, 1, False), face_center(lower, 1, True), face_center(lower, 1, False)], [elbow, elbow, wrist])
        a.close(f'{side}/elbow_and_wrist_closed_without_added_boxes', [sat(upper, lower), sat(lower, palm)], [0, 0])
        a.check(f'{side}/shoulder_contacts_chest_and_clears_neck', sat(upper, chest) <= TOL and sat(upper, new['neck']) > TOL,
                {'chest_SAT_gap_u': sat(upper, chest), 'neck_SAT_gap_u': sat(upper, new['neck'])})
        if pose == 'relaxed_down':
            a.check(f'{side}/lowered_shoulder_does_not_bury_neck', vertices(upper)[:, 1].max() <= new['neck']['from'][1] + TOL)
        box_ratio = dims(upper)[1] / (dims(upper)[1] + dims(lower)[1])
        limbs[side] = dict(shoulder_u=shoulder, elbow_u=elbow, wrist_u=wrist,
                           before_upper_axis_u=old_ul, before_forearm_axis_u=old_ll,
                           upper_axis_u=ul, forearm_axis_u=ll, joint_axis_ratio_percent=[ul / (ul + ll) * 100, ll / (ul + ll) * 100],
                           upper_box_length_u=float(dims(upper)[1]), forearm_box_length_u=float(dims(lower)[1]),
                           actual_box_ratio_percent=[float(box_ratio * 100), float((1 - box_ratio) * 100)],
                           shoulder_cap_u=.3, thigh_u=float(dims(thigh)[1]), shin_u=float(dims(shin)[1]), knee_Y_u=thigh['from'][1],
                           leg_ratio_percent=[float(dims(thigh)[1] / (dims(thigh)[1] + dims(shin)[1]) * 100), float(dims(shin)[1] / (dims(thigh)[1] + dims(shin)[1]) * 100)])

        hand_names = [f'hand_{side}_{part}' for part in ('palm', *FINGERS)]
        a.check(f'{side}/palm_fingers_thumb_pivot_and_poses_exactly_preserved', all(new[name] == old[name] for name in hand_names))
        gaps = {f'{f}-{g}': sat(new[f'hand_{side}_{f}'], new[f'hand_{side}_{g}']) for f, g in combinations(FINGERS, 2)}
        a.check(f'{side}/all_five_fingers_remain_spatially_separate', min(gaps.values()) > TOL, min(gaps.values()))
        root_gaps = {finger: sat(new[f'hand_{side}_{finger}'], palm) for finger in FINGERS}
        a.check(f'{side}/all_finger_roots_contact_palm', max(root_gaps.values()) <= TOL, root_gaps)
        thumb = new[f'hand_{side}_thumb']
        thumb_volume = intersection_volume(thumb, palm)
        a.check(f'{side}/thumb_has_positive_palm_overlap_and_clears_forearm', thumb_volume > 1e-5 and sat(thumb, lower) > TOL,
                {'palm_overlap_u3': thumb_volume, 'forearm_SAT_gap_u': sat(thumb, lower)})
        a.check(f'{side}/short_palm_long_fingers_preserved', dims(palm)[0] < min(dims(new[f'hand_{side}_{finger}'])[0] for finger in FINGERS if finger != 'thumb'))
        hands[side] = dict(exact_JSON_inherited=all(new[name] == old[name] for name in hand_names), minimum_pair_SAT_gap_u=min(gaps.values()), pair_SAT_gaps_u=gaps,
                           finger_palm_SAT_gaps_u=root_gaps, thumb_palm_volume_u3=thumb_volume,
                           palm_dimensions_u=dims(palm), finger_dimensions_u={f: dims(new[f'hand_{side}_{f}']) for f in FINGERS})

        if code == 'B-F2':
            breast = new[f'breast_{side}']
            old_breast = old[breast['name']]
            cube_side = float(dims(chest)[0] * .5)
            a.close(f'{side}/breast_is_full_cube_half_chest_width', dims(breast), [cube_side] * 3)
            bv = vertices(breast)
            volume = intersection_volume(breast, chest)
            a.check(f'{side}/breast_has_positive_actual_chest_overlap', volume > 1e-5, volume)
            neck_gap, head_gap = sat(breast, new['neck']), sat(breast, new['head'])
            a.check(f'{side}/breast_clears_neck_and_head_without_through_back', neck_gap > TOL and head_gap > TOL and bv[:, 2].max() <= chest['to'][2] + TOL,
                    {'neck_SAT_gap_u': neck_gap, 'head_SAT_gap_u': head_gap, 'rear_Z_u': float(bv[:, 2].max()), 'chest_back_Z_u': chest['to'][2]})
            blockers = [planes(e) for n, e in new.items() if n != breast['name']]
            front_fraction = visibility_fraction(breast, 2, False, blockers)
            top_fraction = visibility_fraction(breast, 1, True, blockers)
            front_normal = matrix(breast) @ np.array([0., 0., -1.])
            top_normal = matrix(breast) @ np.array([0., 1., 0.])
            edge = [transform(breast, [breast['from'][0] + fraction * cube_side, breast['to'][1], breast['from'][2]]) for fraction in np.linspace(.05, .95, 19)]
            edge_fraction = sum(visible_from_front(point, blockers) for point in edge) / len(edge)
            a.check(f'{side}/breast_front_faces_downward_and_top_faces_forward', front_normal[1] < -TOL and front_normal[2] < -TOL and top_normal[2] < -TOL,
                    {'front_normal': front_normal, 'top_normal': top_normal})
            a.check(f'{side}/both_breast_planes_and_shared_edge_visible_after_occlusion', front_fraction > .1 and top_fraction > .1 and edge_fraction > .5,
                    {'front_face_fraction': front_fraction, 'top_face_fraction': top_fraction, 'ridge_fraction': edge_fraction},
                    '17x17 interior ray samples per face; both >10%; 19 ridge samples >50%; visual review remains separate')
            protrusion = float(chest['from'][2] - bv[:, 2].min())
            a.check(f'{side}/breast_front_protrusion_positive', protrusion > TOL, protrusion)
            section, roots = section_on_chest_front(breast, chest)
            breasts[side] = dict(cube_edge_u=cube_side, chest_width_u=float(dims(chest)[0]), actual_dimensions_u=dims(breast),
                                 origin_u=breast['origin'], rotation_deg=breast['rotation'], bounds_u=[bv.min(0), bv.max(0)],
                                 before_protrusion_u=float(chest['from'][2] - vertices(old_breast)[:, 2].min()), after_protrusion_u=protrusion,
                                 chest_overlap_u3=volume, abdomen_overlap_u3=intersection_volume(breast, abdomen),
                                 neck_SAT_gap_u=neck_gap, head_SAT_gap_u=head_gap,
                                 front_face_visible_fraction=front_fraction, top_face_visible_fraction=top_fraction, shared_edge_visible_fraction=edge_fraction,
                                 front_normal=front_normal, top_normal=top_normal, section_points_u=section, chest_front_roots_u=roots,
                                 below_chest_u=max(0., float(chest['from'][1] - bv[:, 1].min())),
                                 lateral_overhang_u=max(0., float(bv[:, 0].max() - chest['to'][0]), float(chest['from'][0] - bv[:, 0].min())),
                                 vertical_overlap_note='Full-size cube may extend into upper abdomen; this is measured, not treated as a failed obsolete chest-height containment rule.')

    mirror_errors = {}
    for name in new:
        if '_R' not in name: continue
        right = vertices(new[name]) * [-1, 1, 1]
        left = vertices(new[name.replace('_R', '_L')])
        mirror_errors[name] = float(np.linalg.norm(right[:, None, :] - left[None, :, :], axis=2).min(axis=1).max())
    a.check('all_left_right_cuboids_remain_mirrored', max(mirror_errors.values()) < TOL, max(mirror_errors.values()))
    all_points = np.concatenate([vertices(element) for element in new.values()])
    a.close('sole_plane_and_full_height_unchanged', [all_points[:, 1].min(), all_points[:, 1].max()], [0, required['height']])
    breast_pair_gap = sat(new['breast_R'], new['breast_L']) if code == 'B-F2' else None
    return native(dict(code=code, pose=pose, source_path=str(source.relative_to(BASE)), source_sha256=digest(source),
                       model_path=str(candidate.relative_to(BASE)), model_sha256=digest(candidate),
                       changed_elements=changed, exact_preserved_elements=fixed,
                       widths_u={name: float(dims(new[name])[0]) for name in ('chest', 'abdomen', 'pelvis')},
                       depths_u={name: float(dims(new[name])[2]) for name in ('chest', 'abdomen', 'pelvis')},
                       torso=dict(shortened_u=short, abdomen_dimensions_u=dims(abdomen), pelvis_dimensions_u=dims(pelvis),
                                  abdomen_pelvis_per_side_steps_X_Z_u=torso_steps, pelvis_Y_u=[pelvis['from'][1], pelvis['to'][1]]),
                       waist_contacts=waist_contacts, limbs=limbs, hands=hands, breasts=breasts, breast_pair_SAT_gap_u=breast_pair_gap,
                       checks=a.rows, total_checks=len(a.rows), passed=sum(row['passed'] for row in a.rows), failed=sum(not row['passed'] for row in a.rows)))


def main():
    rows = [audit_model(code, pose) for code in EXPECTED for pose in ('open', 'relaxed_down')]
    cross = Audit()
    saved_sections = {}
    for code in EXPECTED:
        models = [json.loads((OUT / 'models' / f'LifeRP_{code}_{pose}_v12.bbmodel').read_bytes()) for pose in ('open', 'relaxed_down')]
        elements = [{e['name']: e for e in m['elements']} for m in models]
        saved_sections[code] = dims(elements[0]['arm_R_lower'])[[0, 2]]
        cross.check(f'{code}/both_poses_have_same_box_dimensions', all(np.allclose(dims(elements[0][n]), dims(elements[1][n]), rtol=0, atol=TOL) for n in elements[0]))
        body = [name for name in elements[0] if not name.startswith(('arm_', 'hand_'))]
        cross.check(f'{code}/static_body_is_identical_between_poses', all(elements[0][n] == elements[1][n] for n in body))
    ratios = [m['limbs'][s]['joint_axis_ratio_percent'] for m in rows for s in ('R', 'L')]
    cross.close('male_female_both_sides_and_both_poses_share_joint_axis_standard', ratios, [[50, 50]] * len(ratios))
    cross.check('male_forearms_keep_sex_specific_larger_section', np.all(saved_sections['B-M2'] > saved_sections['B-F2']), saved_sections)
    checks = [check for row in rows for check in row['checks']] + cross.rows
    failed = [dict(code=row['code'], pose=row['pose'], **check) for row in rows for check in row['checks'] if not check['passed']]
    failed += [check for check in cross.rows if not check['passed']]
    report = dict(edition='LifeRP 01-01 v12 independent saved-model numeric audit', source_commit=SOURCE_COMMIT,
                  source_candidate='v11', units='16u = 1m; 1 Minecraft block = 1m', tolerance_u=TOL,
                  method='Independent saved JSON comparison, ZYX cuboid transforms, separating-axis contacts, convex intersection volumes and front-view occlusion ray samples. No generator, metrics table or renderer is used as evidence.',
                  ratio_definition='Standard uses shoulder-to-elbow and elbow-to-wrist joint distances. Actual box lengths and percentages are reported separately; upper box includes the unchanged 0.3u shoulder cap.',
                  breast_definition='Each breast is an unthinned cube whose edge is half the unchanged chest width. Mount and downward rotation are measured, not hardwired; no obsolete all-vertices-inside-chest-height constraint.',
                  scope='Static cuboid geometry only. Numerical face visibility does not replace visual review. Blockbench application opening, rigging, animation, gameplay and adoption are outside this result.',
                  cautions=['Female finger clearance is positive but small: enlarged hand review is required to assess screen readability.',
                            'Larger breast cubes intentionally overlap upper abdomen. Their exposed contour must be assessed in matched front, side and oblique images.',
                            'Breast center separation and lateral overhang are measured from the saved cuboids; placement can be reviewed without thinning the mandated cube dimensions.'],
                  models=rows, cross_pose_checks=cross.rows, total_checks=len(checks), passed=sum(c['passed'] for c in checks),
                  failed=len(failed), total_failures=len(failed), pass_status=not failed, failures=failed)
    report['pass'] = not failed
    (OUT / 'numeric-audit.json').write_text(json.dumps(native(report), ensure_ascii=False, indent=2) + '\n')
    preservation = dict(edition='LifeRP 01-01 v12 source and invariant preservation audit', source_commit=SOURCE_COMMIT,
                        method='Exact source SHA-256 and per-element JSON equality; immutable element fields also checked in numeric-audit.json.',
                        scope='Four v11 source model files and four v12 candidate files. Repository-wide history preservation and remote reopen are checked by the publication process.',
                        models=[{k: r[k] for k in ('code', 'pose', 'source_path', 'source_sha256', 'model_path', 'model_sha256', 'changed_elements', 'exact_preserved_elements')} for r in rows],
                        numeric_audit_sha256=digest(OUT / 'numeric-audit.json'), pass_status=not failed,
                        adopted=False, implementation=False)
    preservation['pass'] = not failed
    (OUT / 'preservation-audit.json').write_text(json.dumps(preservation, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'models': len(rows), 'passed': not failed, 'failed_requirements': failed}, ensure_ascii=False))
    for row in rows:
        print(json.dumps({'code': row['code'], 'pose': row['pose'], 'torso': row['torso'], 'right_limb': row['limbs']['R'],
                          'breasts': row['breasts'], 'minimum_finger_gap_u': min(hand['minimum_pair_SAT_gap_u'] for hand in row['hands'].values())}, ensure_ascii=False))
    return 0 if not failed else 1


if __name__ == '__main__':
    sys.exit(main())
