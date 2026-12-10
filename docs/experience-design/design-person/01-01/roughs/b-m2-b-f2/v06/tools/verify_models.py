"""Independently audit raw v05/v06 BBModel JSON against the v06 requirements.

Uses only Python's standard library. Never imports generators, metrics, or
render helpers. Source files are read-only. The optional output is a new
audit JSON, not a model. Actual named box geometry/UUIDs are compared;
renaming boxes, moving labels, or moving only pivots cannot pass.

Female breast/chest contact uses all OBB separating axes and an independent
exact YZ polygon clipping volume (valid after verifying X-only rotations).
No Blockbench application-opening claim is made.
"""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOL = 1e-7
SOURCE_COMMIT = '47e2f7b1c6579ebd168a9a75dfb5d09144f73db8'
SOURCE_HASHES = {
    'B-M2': '08e8615bbe2f66d8a10b65470bf78830c4f6a4f9243dd8f34a3a0fa136d10233',
    'B-F2': '944d7b3a814e303d785f9a40d3cd2e8ec238845d0fbb480a0a7ca9ae50e0d332',
}
FINGERS = ('index', 'middle', 'ring', 'little')
NEW_ORDER = ['thumb', 'index', 'middle', 'ring', 'little']
PELVIS_TARGETS = {'B-M2': [13.3, 14.8], 'B-F2': [12.7, 14.2]}



def clean(value):
    if isinstance(value, float):
        return round(value, 9)
    if isinstance(value, (list, tuple)):
        return [clean(item) for item in value]
    if isinstance(value, dict):
        return {key: clean(item) for key, item in value.items()}
    return value


def sub(a, b):
    return [x - y for x, y in zip(a, b)]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def close(a, b):
    return len(a) == len(b) and all(abs(x - y) <= TOL for x, y in zip(a, b))


def rotate(point, angles):
    x, y, z = point
    ax, ay, az = map(math.radians, angles)
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    return [x, y, z]


def point_world(element, point):
    origin = element['origin']
    rotated = rotate(sub(point, origin), element.get('rotation', [0, 0, 0]))
    return [a + b for a, b in zip(origin, rotated)]


def vertices(element):
    return [point_world(element, point) for point in itertools.product(*zip(element['from'], element['to']))]


def center(element):
    return [sum(axis) / 8 for axis in zip(*vertices(element))]


def bounds(element):
    points = vertices(element)
    return [list(map(min, zip(*points))), list(map(max, zip(*points)))]


def dimensions(element):
    return sub(element['to'], element['from'])


def same_points(a, b):
    return len(a) == len(b) and all(any(close(point, match) for match in b) for point in a)


def mirror_points(points):
    return [[-point[0], point[1], point[2]] for point in points]


def box_distance(a, b):
    alo, ahi = bounds(a)
    blo, bhi = bounds(b)
    return math.sqrt(sum(max(0., x0 - y1, y0 - x1) ** 2 for x0, x1, y0, y1 in zip(alo, ahi, blo, bhi)))


def contact(a, b):
    alo, ahi = bounds(a)
    blo, bhi = bounds(b)
    overlap = [min(a1, b1) - max(a0, b0) for a0, a1, b0, b1 in zip(alo, ahi, blo, bhi)]
    return {'overlap_xyz_u': overlap, 'positive_gap_u': max(0., -min(overlap)),
            'face_or_volume_contact': min(overlap) >= -TOL and sum(value > TOL for value in overlap) >= 2}


def obb_intersection(a, b):
    """Separating-axis theorem over 6 face axes and 9 cross-product axes."""
    basis = ([1., 0., 0.], [0., 1., 0.], [0., 0., 1.])
    axes_a = [rotate(axis, a['rotation']) for axis in basis]
    axes_b = [rotate(axis, b['rotation']) for axis in basis]
    candidates = axes_a + axes_b + [cross(aa, bb) for aa in axes_a for bb in axes_b]
    va, vb = vertices(a), vertices(b)
    records = []
    for axis in candidates:
        length = math.sqrt(dot(axis, axis))
        if length <= TOL:
            continue
        axis = [value / length for value in axis]
        pa, pb = [dot(point, axis) for point in va], [dot(point, axis) for point in vb]
        overlap = min(max(pa), max(pb)) - max(min(pa), min(pb))
        records.append({'axis': axis, 'projection_overlap_u': overlap})
    minimum = min(record['projection_overlap_u'] for record in records)
    return {'method': 'OBB separating-axis theorem: 3+3 face axes and 9 cross axes',
            'candidate_axis_count': len(candidates), 'nondegenerate_axis_count': len(records),
            'intersects': minimum >= -TOL, 'positive_volume_overlap': minimum > TOL,
            'minimum_projection_overlap_u': minimum, 'axes': records}


def clip_polygon(polygon, component, value, keep_greater):
    if not polygon:
        return []
    output = []
    def inside(point):
        return point[component] >= value if keep_greater else point[component] <= value
    for before, after in zip(polygon, polygon[1:] + polygon[:1]):
        a_in, b_in = inside(before), inside(after)
        if a_in != b_in:
            weight = (value - before[component]) / (after[component] - before[component])
            output.append([before[i] + weight * (after[i] - before[i]) for i in (0, 1)])
        if b_in:
            output.append(after)
    return output


def exact_x_rotation_intersection_volume(breast, chest):
    """Exact convex polygon clipping, with an explicit rotation applicability guard."""
    applicable = (close(chest['rotation'], [0, 0, 0])
                  and abs(breast['rotation'][1]) <= TOL and abs(breast['rotation'][2]) <= TOL)
    if not applicable:
        return {'applicable': False, 'volume_u3': None}
    lo, hi = breast['from'], breast['to']
    local = [(lo[0], lo[1], lo[2]), (lo[0], hi[1], lo[2]),
             (lo[0], hi[1], hi[2]), (lo[0], lo[1], hi[2])]
    polygon = [[point_world(breast, point)[1], point_world(breast, point)[2]] for point in local]
    clo, chi = bounds(chest)
    blo, bhi = bounds(breast)
    for axis, lower, upper in ((0, clo[1], chi[1]), (1, clo[2], chi[2])):
        polygon = clip_polygon(polygon, axis, lower, True)
        polygon = clip_polygon(polygon, axis, upper, False)
    area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(polygon, polygon[1:] + polygon[:1]))) / 2 if polygon else 0.
    width = max(0., min(bhi[0], chi[0]) - max(blo[0], clo[0]))
    return {'applicable': True, 'method': 'X-only oriented cube YZ polygon clipped by fixed chest rectangle; area × X overlap',
            'clipped_yz_polygon': polygon, 'cross_section_area_u2': area,
            'overlap_x_u': width, 'volume_u3': area * width}


def breast_measurement(element):
    normal = rotate([0, 0, -1], element['rotation'])
    midpoint = [(a + b) / 2 for a, b in zip(element['from'], element['to'])]
    front = midpoint[:]; front[2] = element['from'][2]
    rear = midpoint[:]; rear[2] = element['to'][2]
    return {'dimensions_u': dimensions(element), 'origin': element['origin'],
            'rotation_degrees': element['rotation'], 'world_center': center(element), 'world_bounds': bounds(element),
            'rear_face_world_center': point_world(element, rear),
            'front_face_world_center': point_world(element, front),
            'front_normal_world': normal, 'front_normal_elevation_degrees': math.degrees(math.atan2(normal[1], -normal[2]))}


def load(path):
    raw = path.read_bytes()
    return json.loads(raw), {'file': path.name, 'sha256': hashlib.sha256(raw).hexdigest(), 'size_bytes': len(raw)}


def audit_model(code, before_dir, after_dir):
    before, before_source = load(before_dir / f'LifeRP_{code}_plain_base_v05.bbmodel')
    after, after_source = load(after_dir / f'LifeRP_{code}_plain_base_v06.bbmodel')
    old = {e['name']: e for e in before['elements']}
    new = {e['name']: e for e in after['elements']}
    checks = []
    def check(name, passed, actual=None, expected=None):
        entry = {'check': name, 'pass': bool(passed)}
        if actual is not None:
            entry['actual'] = clean(actual)
        if expected is not None:
            entry['expected'] = clean(expected)
        checks.append(entry)

    check('v05_source_bytes_match_published_fixed_commit', before_source['sha256'] == SOURCE_HASHES[code], before_source['sha256'], SOURCE_HASHES[code])
    check('same_cube_count_and_unique_names_uuids',
          len(new) == len(old) == len(after['elements']) == (27 if code == 'B-M2' else 29)
          and len({e['uuid'] for e in after['elements']}) == len(new))
    check('same_name_uuid_pairs_in_same_order',
          [(e['name'], e['uuid']) for e in before['elements']] == [(e['name'], e['uuid']) for e in after['elements']])
    check('same_flat_outliner_and_no_parent_transforms', before['outliner'] == after['outliner']
          and all(isinstance(entry, str) for entry in after['outliner'])
          and sorted(after['outliner']) == sorted(e['uuid'] for e in after['elements'])
          and not after.get('groups') and not before.get('groups'))
    check('no_rig_or_animation', not after.get('animations') and not after.get('groups'))
    check('top_level_properties_unchanged_except_edition_identifiers_and_elements',
          {key: value for key, value in before.items() if key not in ('name', 'model_identifier', 'elements')}
          == {key: value for key, value in after.items() if key not in ('name', 'model_identifier', 'elements')})
    check('edition_name_and_identifier_are_v06', after['name'] == f'LifeRP_{code}_plain_base_v06'
          and after['model_identifier'] == f'liferp_{code.lower().replace("-", "_")}_plain_base_v06')
    check('generic_free_bbmodel', after['meta']['model_format'] == 'free')
    check('neutral_material_preserved', before['textures'] == after['textures'])
    expected = {'pelvis', 'abdomen', 'leg_R_thigh', 'leg_L_thigh'}
    if code == 'B-F2':
        expected |= {'breast_R', 'breast_L'}
    changed = {name for name in new if new[name] != old[name]}
    check('exact_changed_element_whitelist', changed == expected, sorted(changed), sorted(expected))
    check('exact_changed_count', len(changed) == (4 if code == 'B-M2' else 6), len(changed), 4 if code == 'B-M2' else 6)
    for name, e in new.items():
        check(f'{name}_unbevelled_valid_cube', e.get('type') == 'cube' and e.get('inflate', 0) == 0
              and not e.get('rescale', False) and e.get('stretch', [1, 1, 1]) == [1, 1, 1]
              and min(dimensions(e)) > 0
              and all(math.isfinite(v) for k in ('from', 'to', 'origin', 'rotation') for v in e[k]))
        allowed = ('rotation',) if name.startswith('breast_') else (('from',) if name == 'abdomen' else ('from', 'to', 'origin'))
        check(f'{name}_identity_surface_and_unmodified_properties_preserved',
              {key: value for key, value in old[name].items() if key not in allowed}
              == {key: value for key, value in e.items() if key not in allowed})
        if name not in expected:
            check(f'{name}_entire_element_unchanged', e == old[name])

    p0, p1 = old['pelvis'], new['pelvis']
    lower, upper = PELVIS_TARGETS[code]
    check('pelvis_exact_y_bounds', close([p1['from'][1], p1['to'][1]], [lower, upper])
          and close([bounds(p1)[0][1], bounds(p1)[1][1]], [lower, upper]),
          [bounds(p1)[0][1], bounds(p1)[1][1]], [lower, upper])
    check('pelvis_exact_height_1_5u', abs(dimensions(p1)[1] - 1.5) <= TOL, dimensions(p1)[1], 1.5)
    check('pelvis_upper_edge_rises_0_4u', abs(p1['to'][1] - p0['to'][1] - .4) <= TOL)
    check('pelvis_width_depth_and_x_z_planes_preserved',
          all(close([p1[k][0], p1[k][2]], [p0[k][0], p0[k][2]]) for k in ('from', 'to'))
          and close([dimensions(p1)[0], dimensions(p1)[2]], [dimensions(p0)[0], dimensions(p0)[2]]))
    check('pelvis_remains_axis_aligned_and_unrotated', close(p1['rotation'], [0, 0, 0]))
    check('pelvis_editor_pivot_recentered_inside_box_x_z_fixed',
          abs(p1['origin'][1] - (lower + upper)/2) <= TOL
          and close([p1['origin'][0], p1['origin'][2]], [p0['origin'][0], p0['origin'][2]])
          and all(a - TOL <= p <= b + TOL for a, p, b in zip(p1['from'], p1['origin'], p1['to'])),
          {'before': p0['origin'], 'after': p1['origin']})
    # Pivot changes alone must not supply any required shape change.
    recentered = dict(p1); recentered['origin'] = p0['origin']
    check('pelvis_pivot_recenter_has_zero_static_vertex_effect', same_points(vertices(p1), vertices(recentered)))

    a0, a1 = old['abdomen'], new['abdomen']
    check('abdomen_lower_edge_only_raised_0_4u', close(sub(a1['from'], a0['from']), [0, .4, 0])
          and a1['to'] == a0['to'] and a1['origin'] == a0['origin'] and a1['rotation'] == a0['rotation'])
    check('abdomen_height_reduced_0_4u_and_top_fixed', abs(dimensions(a0)[1] - dimensions(a1)[1] - .4) <= TOL
          and abs(bounds(a0)[1][1] - bounds(a1)[1][1]) <= TOL,
          {'before': dimensions(a0)[1], 'after': dimensions(a1)[1]})
    check('chest_entire_box_unchanged', old['chest'] == new['chest'])
    check('pelvis_abdomen_face_contact_without_gap', abs(bounds(p1)[1][1] - bounds(a1)[0][1]) <= TOL
          and contact(p1, a1)['face_or_volume_contact'])
    check('abdomen_chest_face_contact_without_gap', abs(bounds(a1)[1][1] - bounds(new['chest'])[0][1]) <= TOL
          and contact(a1, new['chest'])['face_or_volume_contact'])

    heights, world_bounds = {}, {}
    for label, elements in (('v05', old), ('v06', new)):
        all_points = [point for e in elements.values() for point in vertices(e)]
        lo, hi = list(map(min, zip(*all_points))), list(map(max, zip(*all_points)))
        heights[label] = hi[1] - lo[1]
        world_bounds[label] = [lo, hi]
    check('overall_height_and_floor_unchanged', abs(heights['v06'] - heights['v05']) <= TOL
          and abs(world_bounds['v06'][0][1]) <= TOL and abs(world_bounds['v05'][0][1]) <= TOL,
          heights['v06'], heights['v05'])
    check('full_body_width_head_top_and_floor_preserved',
          all(close(a[:2], b[:2]) for a, b in zip(world_bounds['v05'], world_bounds['v06'])),
          {'before_bounds': world_bounds['v05'], 'after_bounds': world_bounds['v06']},
          'X width and Y height/floor fixed; female breast rotation may change extreme Z')

    leg_reports, hand_reports = {}, {}
    for side, sign in (('R', 1), ('L', -1)):
        thigh, old_thigh = new[f'leg_{side}_thigh'], old[f'leg_{side}_thigh']
        shin, foot = new[f'leg_{side}_shin'], new[f'leg_{side}_foot']
        check(f'{side}_three_boxes_per_leg_preserved', sorted(name for name in new if name.startswith(f'leg_{side}_'))
              == sorted([f'leg_{side}_thigh', f'leg_{side}_shin', f'leg_{side}_foot']))
        check(f'{side}_thigh_upper_edge_and_root_pivot_reach_pelvis_lower_edge',
              abs(thigh['to'][1] - lower) <= TOL and abs(thigh['origin'][1] - lower) <= TOL
              and close([thigh['origin'][0], thigh['origin'][2]], [old_thigh['origin'][0], old_thigh['origin'][2]]))
        check(f'{side}_thigh_width_x_planes_and_knee_y_preserved',
              abs(dimensions(thigh)[0] - dimensions(old_thigh)[0]) <= TOL
              and all(abs(thigh[k][0] - old_thigh[k][0]) <= TOL for k in ('from', 'to'))
              and abs(thigh['from'][1] - old_thigh['from'][1]) <= TOL)
        check(f'{side}_thigh_depth_matches_pelvis', abs(dimensions(thigh)[2] - dimensions(p1)[2]) <= TOL,
              {'pelvis_depth': dimensions(p1)[2], 'thigh_depth': dimensions(thigh)[2]})
        check(f'{side}_thigh_front_and_back_world_planes_align_with_pelvis',
              close([bounds(thigh)[0][2], bounds(thigh)[1][2]], [bounds(p1)[0][2], bounds(p1)[1][2]])
              and close(thigh['rotation'], [0, 0, 0]),
              {'pelvis_z': [bounds(p1)[0][2], bounds(p1)[1][2]], 'thigh_z': [bounds(thigh)[0][2], bounds(thigh)[1][2]]})
        check(f'{side}_knee_shin_sole_and_foot_unchanged', abs(thigh['from'][1] - old_thigh['from'][1]) <= TOL
              and shin == old[f'leg_{side}_shin'] and foot == old[f'leg_{side}_foot'] and abs(bounds(foot)[0][1]) <= TOL)
        joint = contact(p1, thigh)
        vertical_gap = bounds(p1)[0][1] - bounds(thigh)[1][1]
        check(f'{side}_pelvis_thigh_face_contact_without_gap', joint['face_or_volume_contact'] and abs(vertical_gap) <= TOL,
              joint)
        check(f'{side}_pelvis_thigh_full_thigh_top_area_contact',
              abs(joint['overlap_xyz_u'][0] - dimensions(thigh)[0]) <= TOL
              and abs(joint['overlap_xyz_u'][2] - dimensions(thigh)[2]) <= TOL)
        check(f'{side}_thigh_shin_contact_preserved', contact(thigh, shin)['face_or_volume_contact'])
        leg_reports[side] = {'pelvis_bottom_y_u': bounds(p1)[0][1], 'thigh_top_y_u': bounds(thigh)[1][1],
                             'knee_y_u': thigh['from'][1], 'sole_y_u': bounds(foot)[0][1], 'vertical_gap_u': vertical_gap,
                             'thigh_dimensions_before_u': dimensions(old_thigh), 'thigh_dimensions_after_u': dimensions(thigh),
                             'pelvis_depth_u': dimensions(p1)[2],
                             'front_plane_step_before_u': old_thigh['from'][2] - p0['from'][2],
                             'back_plane_step_before_u': old_thigh['to'][2] - p0['to'][2],
                             'front_plane_step_after_u': thigh['from'][2] - p1['from'][2],
                             'back_plane_step_after_u': thigh['to'][2] - p1['to'][2],
                             'contact_area_u2': joint['overlap_xyz_u'][0] * joint['overlap_xyz_u'][2]}

        palm, thumb = new[f'hand_{side}_palm'], new[f'hand_{side}_thumb']
        old_centers = {part: center(old[f'hand_{side}_{part}']) for part in NEW_ORDER}
        new_centers = {part: center(new[f'hand_{side}_{part}']) for part in NEW_ORDER}
        old_order = sorted(NEW_ORDER, key=lambda part: -old_centers[part][1])
        new_order = sorted(NEW_ORDER, key=lambda part: -new_centers[part][1])
        check(f'{side}_v05_correct_named_finger_order_detected', old_order == NEW_ORDER, old_order, NEW_ORDER)
        check(f'{side}_v06_correct_named_finger_order_preserved', new_order == NEW_ORDER, new_order, NEW_ORDER)
        check(f'{side}_thumb_entire_box_and_anchor_unchanged', old[f'hand_{side}_thumb'] == thumb)
        check(f'{side}_palm_forearm_and_upper_arm_unchanged', old[f'hand_{side}_palm'] == palm
              and all(old[f'arm_{side}_{part}'] == new[f'arm_{side}_{part}'] for part in ('upper', 'lower')))
        deltas = {}
        for part in NEW_ORDER:
            b, a = old[f'hand_{side}_{part}'], new[f'hand_{side}_{part}']
            delta = sub(center(a), center(b))
            check(f'{side}_{part}_named_box_and_world_vertices_unchanged', a == b and same_points(vertices(a), vertices(b))
                  and close(delta, [0, 0, 0]), delta, [0, 0, 0])
            deltas[part] = delta
        distances = {part: box_distance(thumb, new[f'hand_{side}_{part}']) for part in FINGERS}
        nearest = min(distances, key=distances.get)
        check(f'{side}_index_is_immediately_next_and_geometrically_nearest_to_thumb', new_order[:2] == ['thumb', 'index'] and nearest == 'index',
              {'top_two': new_order[:2], 'closest': nearest})
        check(f'{side}_little_is_opposite_thumb_side', new_order[-1] == 'little' and nearest != 'little')
        all_parts = [new[f'hand_{side}_{part}'] for part in NEW_ORDER]
        lengths = [dimensions(e)[1] for e in all_parts]
        check(f'{side}_all_five_fingers_equal_length_parallel_and_outward', max(lengths) - min(lengths) <= TOL
              and all(close(rotate([0, -1, 0], e['rotation']), [sign, 0, 0]) for e in all_parts), lengths)
        clearance = bounds(thumb)[0][1] - max(bounds(new[f'hand_{side}_{part}'])[1][1] for part in FINGERS)
        check(f'{side}_thumb_remains_above_all_four', clearance > TOL, clearance)
        for part in NEW_ORDER:
            check(f'{side}_{part}_palm_contact_preserved', contact(palm, new[f'hand_{side}_{part}'])['face_or_volume_contact'])
        check(f'{side}_palm_faces_front', close(rotate([0, 0, -1], palm['rotation']), [0, 0, -1]))
        shoulder, elbow, wrist = new[f'arm_{side}_upper']['origin'], new[f'arm_{side}_lower']['origin'], palm['origin']
        check(f'{side}_horizontal_T_pose_preserved', abs(shoulder[1] - elbow[1]) <= TOL and abs(elbow[1] - wrist[1]) <= TOL
              and sign * (wrist[0] - shoulder[0]) > 0)
        hand_reports[side] = {'before_order_top_to_bottom': old_order, 'after_order_top_to_bottom': new_order,
                              'world_centers_before': old_centers, 'world_centers_after': new_centers,
                              'named_finger_world_translations_u': deltas, 'thumb_pivot': thumb['origin'],
                              'nearest_to_thumb': nearest, 'thumb_to_finger_distances_u': distances,
                              'thumb_above_four_clearance_u': clearance}
    for part in ('palm',) + tuple(NEW_ORDER):
        right, left = new[f'hand_R_{part}'], new[f'hand_L_{part}']
        check(f'{part}_left_right_world_geometry_and_pivots_mirror', same_points(mirror_points(vertices(right)), vertices(left))
              and close([-right['origin'][0], right['origin'][1], right['origin'][2]], left['origin']))
    for part in ('thigh', 'shin', 'foot'):
        right, left = new[f'leg_R_{part}'], new[f'leg_L_{part}']
        check(f'leg_{part}_left_right_world_geometry_and_pivots_mirror', same_points(mirror_points(vertices(right)), vertices(left))
              and close([-right['origin'][0], right['origin'][1], right['origin'][2]], left['origin']))

    breast_reports = {}
    if code == 'B-M2':
        check('male_chest_unchanged_and_no_breast_added', old['chest'] == new['chest'] and not any(name.startswith('breast_') for name in new))
    else:
        for side in ('R', 'L'):
            b, a = old[f'breast_{side}'], new[f'breast_{side}']
            bm, am = breast_measurement(b), breast_measurement(a)
            center_delta = sub(am['world_center'], bm['world_center'])
            root_delta = sub(am['rear_face_world_center'], bm['rear_face_world_center'])
            front_delta = sub(am['front_face_world_center'], bm['front_face_world_center'])
            check(f'{side}_breast_remains_same_2_4u_cube', close(dimensions(a), [2.4, 2.4, 2.4]) and close(dimensions(a), dimensions(b)))
            check(f'{side}_breast_local_bounds_and_pivot_completely_fixed', all(a[k] == b[k] for k in ('from', 'to', 'origin')))
            check(f'{side}_breast_only_x_rotation_changes_by_minus_10deg', close(b['rotation'], [-10, 0, 0])
                  and close(a['rotation'], [-20, 0, 0]) and close(sub(a['rotation'], b['rotation']), [-10, 0, 0]))
            check(f'{side}_breast_rear_attachment_world_center_fixed_at_v05_pivot', close(am['rear_face_world_center'], bm['rear_face_world_center'])
                  and close(am['rear_face_world_center'], b['origin']) and close(root_delta, [0, 0, 0]),
                  {'before': bm['rear_face_world_center'], 'after': am['rear_face_world_center'], 'delta': root_delta})
            check(f'{side}_breast_front_normal_down_20deg', abs(am['front_normal_elevation_degrees'] + 20) <= TOL
                  and am['front_normal_world'][1] < bm['front_normal_world'][1] < 0 and am['front_normal_world'][2] < 0,
                  {'before_degrees': bm['front_normal_elevation_degrees'], 'after_degrees': am['front_normal_elevation_degrees']})
            expected_drop = 2.4 * (math.sin(math.radians(-20)) - math.sin(math.radians(-10)))
            check(f'{side}_breast_actual_front_face_center_lowers_under_fixed_attachment', front_delta[1] < -TOL
                  and abs(front_delta[1] - expected_drop) <= TOL and abs(front_delta[0]) <= TOL,
                  front_delta, [0, expected_drop, 'rotation-induced Z change'])
            check(f'{side}_breast_center_change_is_rotation_about_fixed_root_not_translation',
                  abs(center_delta[1] - expected_drop/2) <= TOL
                  and abs(center_delta[0]) <= TOL and close(sub(a['origin'], b['origin']), [0, 0, 0]),
                  center_delta)
            front_b = [point_world(b, [x, y, b['from'][2]]) for x, y in itertools.product((b['from'][0], b['to'][0]), (b['from'][1], b['to'][1]))]
            front_a = [point_world(a, [x, y, a['from'][2]]) for x, y in itertools.product((a['from'][0], a['to'][0]), (a['from'][1], a['to'][1]))]
            front_vertex_deltas = [sub(pa, pb) for pa, pb in zip(front_a, front_b)]
            check(f'{side}_breast_all_front_face_vertices_lower', all(delta[1] < -TOL for delta in front_vertex_deltas), front_vertex_deltas)
            sat = obb_intersection(a, new['chest'])
            volume = exact_x_rotation_intersection_volume(a, new['chest'])
            before_volume = exact_x_rotation_intersection_volume(b, old['chest'])
            check(f'{side}_breast_real_oriented_chest_intersection_SAT', sat['positive_volume_overlap'], sat['minimum_projection_overlap_u'])
            check(f'{side}_breast_positive_exact_chest_intersection_volume', volume['applicable'] and volume['volume_u3'] > TOL,
                  volume['volume_u3'], 'positive exact oriented-cube intersection volume; no floating')
            breast_reports[side] = {'before': bm, 'after': am, 'world_center_delta': center_delta,
                                     'pivot_delta': sub(a['origin'], b['origin']), 'rear_attachment_delta': root_delta,
                                     'front_face_center_delta': front_delta, 'front_face_vertex_deltas': front_vertex_deltas,
                                     'chest_intersection_SAT': sat, 'chest_intersection_volume_before': before_volume,
                                     'chest_intersection_volume_after': volume}
        check('female_breast_geometry_and_pivots_left_right_mirror',
              same_points(mirror_points(vertices(new['breast_R'])), vertices(new['breast_L']))
              and close([-new['breast_R']['origin'][0], new['breast_R']['origin'][1], new['breast_R']['origin'][2]], new['breast_L']['origin']))
    failures = [entry['check'] for entry in checks if not entry['pass']]
    return clean({'model': code, 'pass': not failures, 'check_count': len(checks), 'failures': failures,
                  'before': before_source, 'after': after_source, 'changed_element_count': len(changed), 'changed_elements': sorted(changed),
                  'pelvis_dimensions_before_u': dimensions(p0), 'pelvis_dimensions_after_u': dimensions(p1),
                  'pelvis_y_bounds_before_u': [bounds(p0)[0][1], bounds(p0)[1][1]],
                  'pelvis_y_bounds_after_u': [bounds(p1)[0][1], bounds(p1)[1][1]],
                  'pelvis_editor_pivot_before_after_u': [p0['origin'], p1['origin']],
                  'abdomen_height_before_after_u': [dimensions(a0)[1], dimensions(a1)[1]],
                  'height_before_after_u': [heights['v05'], heights['v06']],
                  'full_body_bounds_before_after_u': [world_bounds['v05'], world_bounds['v06']],
                  'legs': leg_reports, 'hands': hand_reports, 'breasts': breast_reports, 'checks': checks})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before-dir', type=Path, default=ROOT / 'v05/models')
    parser.add_argument('--after-dir', type=Path, default=ROOT / 'v06/models')
    parser.add_argument('--output', type=Path, default=ROOT / 'v06/numeric-audit.json')
    args = parser.parse_args()
    reports = [audit_model(code, args.before_dir, args.after_dir) for code in ('B-M2', 'B-F2')]
    record = {'audit_version': 'B-base v06 independent saved-JSON requirements audit',
              'status': 'pre-adoption rough; dimensions are trials; adoption pending', 'pass': all(row['pass'] for row in reports),
              'source_commit': SOURCE_COMMIT, 'unit': 'u;16u=1m', 'tolerance_u': TOL,
              'coordinate_convention': '+Y up; -Z front; Rz@Ry@Rx',
              'total_checks': sum(row['check_count'] for row in reports),
              'total_failures': sum(len(row['failures']) for row in reports),
              'blockbench_application_opened': False, 'source_models_modified_by_audit': False,
              'false_positive_guards': ['Fixed v05 source hashes', 'Actual element UUID/name pairs retained',
                                       'Exact changed-element whitelist and strict changed-property sets',
                                       'Both explicit pelvis Y bounds and 1.5u height checked',
                                       'Thigh front/back world Z planes checked individually, not depth alone',
                                       'Every v05 hand/arm element and world vertex unchanged plus semantic order check',
                                       'Female local bounds and full pivot fixed; rear attachment world center fixed',
                                       'All front face vertices and true front normal checked separately from pivot',
                                       'Breast/chest SAT plus exact oriented polygon-clipping volume'],
              'pelvis_pivot_note': 'The pelvis editor pivot is recentered inside the resized box; this changes no static vertices and approves no rig or animation.',
              'models': reports}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'pass': record['pass'], 'total_checks': record['total_checks'], 'total_failures': record['total_failures'],
                      'models': [{key: row[key] for key in ('model', 'pass', 'check_count', 'failures', 'after', 'pelvis_dimensions_after_u', 'legs')} for row in reports]},
                     ensure_ascii=False, indent=2))
    return 0 if record['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())


