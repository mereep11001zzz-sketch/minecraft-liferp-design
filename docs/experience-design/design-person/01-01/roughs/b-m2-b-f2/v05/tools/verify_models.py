"""Independently audit raw v04/v05 BBModel JSON against the v05 requirements.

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
SOURCE_COMMIT = 'c6e87a87a633340f6b9b1424a02a8966ec51611f'
SOURCE_HASHES = {
    'B-M2': '15e76fe34f7af28545a06631c8760b94aa814192eb76338af00e6f86387ef77e',
    'B-F2': 'e4e9f9f9cf3847d53515f2a689ec531b96b36c38e311143d127e0864b31e0283',
}
FINGERS = ('index', 'middle', 'ring', 'little')
OLD_ORDER = ['thumb', 'little', 'ring', 'middle', 'index']
NEW_ORDER = ['thumb', 'index', 'middle', 'ring', 'little']
FINGER_DELTAS = {
    'B-M2': {'index': 1.5, 'middle': .5, 'ring': -.5, 'little': -1.5},
    'B-F2': {'index': 1.44, 'middle': .48, 'ring': -.48, 'little': -1.44},
}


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
    return {'dimensions_u': dimensions(element), 'origin': element['origin'],
            'rotation_degrees': element['rotation'], 'world_center': center(element), 'world_bounds': bounds(element),
            'front_normal_world': normal, 'front_normal_elevation_degrees': math.degrees(math.atan2(normal[1], -normal[2]))}


def load(path):
    raw = path.read_bytes()
    return json.loads(raw), {'file': path.name, 'sha256': hashlib.sha256(raw).hexdigest(), 'size_bytes': len(raw)}


def audit_model(code, before_dir, after_dir):
    before, before_source = load(before_dir / f'LifeRP_{code}_plain_base_v04.bbmodel')
    after, after_source = load(after_dir / f'LifeRP_{code}_plain_base_v05.bbmodel')
    old = {element['name']: element for element in before['elements']}
    new = {element['name']: element for element in after['elements']}
    checks = []
    def check(name, passed, actual=None, expected=None):
        entry = {'check': name, 'pass': bool(passed)}
        if actual is not None:
            entry['actual'] = clean(actual)
        if expected is not None:
            entry['expected'] = clean(expected)
        checks.append(entry)

    check('v04_source_bytes_match_published_recovery', before_source['sha256'] == SOURCE_HASHES[code], before_source['sha256'], SOURCE_HASHES[code])
    check('same_cube_count_and_unique_names_uuids',
          len(new) == len(old) == len(after['elements']) == (27 if code == 'B-M2' else 29)
          and len({element['uuid'] for element in after['elements']}) == len(new))
    check('same_name_uuid_pairs_in_same_order',
          [(element['name'], element['uuid']) for element in before['elements']]
          == [(element['name'], element['uuid']) for element in after['elements']])
    check('same_flat_outliner_and_no_parent_transforms', before['outliner'] == after['outliner']
          and all(isinstance(entry, str) for entry in after['outliner'])
          and sorted(after['outliner']) == sorted(element['uuid'] for element in after['elements'])
          and not after.get('groups') and not before.get('groups'))
    check('no_rig_or_animation', not after.get('animations') and not after.get('groups'))
    check('top_level_properties_unchanged_except_edition_identifiers_and_elements',
          {key: value for key, value in before.items() if key not in ('name', 'model_identifier', 'elements')}
          == {key: value for key, value in after.items() if key not in ('name', 'model_identifier', 'elements')})
    check('generic_free_bbmodel', after['meta']['model_format'] == 'free')
    check('neutral_material_preserved', before['textures'] == after['textures'])
    expected = {'pelvis', 'leg_R_thigh', 'leg_L_thigh'} | {f'hand_{side}_{part}' for side in ('R', 'L') for part in FINGERS}
    if code == 'B-F2':
        expected |= {'breast_R', 'breast_L'}
    changed = {name for name in new if new[name] != old[name]}
    check('exact_changed_element_whitelist', changed == expected, sorted(changed), sorted(expected))
    check('exact_changed_count', len(changed) == (11 if code == 'B-M2' else 13), len(changed), 11 if code == 'B-M2' else 13)
    for name, element in new.items():
        check(f'{name}_unbevelled_valid_cube', element.get('type') == 'cube' and element.get('inflate', 0) == 0
              and not element.get('rescale', False) and element.get('stretch', [1, 1, 1]) == [1, 1, 1]
              and min(dimensions(element)) > 0)
        allowed = ('from', 'to', 'origin', 'rotation') if name.startswith('breast_') else ('from', 'to', 'origin')
        check(f'{name}_identity_surface_rotation_properties_preserved',
              {key: value for key, value in old[name].items() if key not in allowed}
              == {key: value for key, value in element.items() if key not in allowed})
        if name not in expected:
            check(f'{name}_entire_element_unchanged', element == old[name])

    p0, p1 = old['pelvis'], new['pelvis']
    check('pelvis_lower_edge_only_raised_0_8u', close(sub(p1['from'], p0['from']), [0, .8, 0])
          and p1['to'] == p0['to'] and p1['origin'] == p0['origin'],
          {'from_delta': sub(p1['from'], p0['from']), 'to_delta': sub(p1['to'], p0['to']), 'origin_delta': sub(p1['origin'], p0['origin'])})
    check('pelvis_width_depth_and_top_height_preserved', close([dimensions(p1)[0], dimensions(p1)[2]], [dimensions(p0)[0], dimensions(p0)[2]])
          and abs(bounds(p1)[1][1] - bounds(p0)[1][1]) <= TOL)
    check('pelvis_height_shortened_0_8u', abs(dimensions(p0)[1] - dimensions(p1)[1] - .8) <= TOL,
          [dimensions(p0)[1], dimensions(p1)[1]], [3., 2.2] if code == 'B-M2' else [2.8, 2.])
    check('abdomen_entire_box_unchanged', old['abdomen'] == new['abdomen'])
    check('chest_entire_box_unchanged', old['chest'] == new['chest'])
    check('pelvis_abdomen_face_contact_without_gap', abs(bounds(p1)[1][1] - bounds(new['abdomen'])[0][1]) <= TOL
          and contact(p1, new['abdomen'])['face_or_volume_contact'])
    heights = {}
    for label, elements in (('v04', old), ('v05', new)):
        all_y = [point[1] for element in elements.values() for point in vertices(element)]
        heights[label] = max(all_y) - min(all_y)
    check('overall_height_and_floor_unchanged', abs(heights['v05'] - heights['v04']) <= TOL,
          heights['v05'], heights['v04'])
    leg_reports = {}
    hand_reports = {}
    for side, sign in (('R', 1), ('L', -1)):
        thigh, old_thigh = new[f'leg_{side}_thigh'], old[f'leg_{side}_thigh']
        shin, foot = new[f'leg_{side}_shin'], new[f'leg_{side}_foot']
        check(f'{side}_three_boxes_per_leg_preserved', sorted(name for name in new if name.startswith(f'leg_{side}_'))
              == sorted([f'leg_{side}_thigh', f'leg_{side}_shin', f'leg_{side}_foot']))
        check(f'{side}_thigh_upper_edge_and_pivot_extended_0_8u_only',
              close(sub(thigh['to'], old_thigh['to']), [0, .8, 0]) and close(sub(thigh['origin'], old_thigh['origin']), [0, .8, 0])
              and thigh['from'] == old_thigh['from'])
        check(f'{side}_knee_shin_sole_and_foot_unchanged', thigh['from'] == old_thigh['from']
              and shin == old[f'leg_{side}_shin'] and foot == old[f'leg_{side}_foot'] and abs(bounds(foot)[0][1]) <= TOL)
        joint = contact(p1, thigh)
        vertical_gap = bounds(p1)[0][1] - bounds(thigh)[1][1]
        check(f'{side}_pelvis_thigh_face_contact_without_gap', joint['face_or_volume_contact'] and abs(vertical_gap) <= TOL
              and close(p1['rotation'], [0, 0, 0]) and close(thigh['rotation'], [0, 0, 0]), joint)
        check(f'{side}_thigh_shin_contact_preserved', contact(thigh, shin)['face_or_volume_contact'])
        leg_reports[side] = {'pelvis_bottom_y_u': bounds(p1)[0][1], 'thigh_top_y_u': bounds(thigh)[1][1],
                             'knee_y_u': thigh['from'][1], 'sole_y_u': bounds(foot)[0][1], 'vertical_gap_u': vertical_gap,
                             'contact_area_u2': joint['overlap_xyz_u'][0] * joint['overlap_xyz_u'][2]}
        palm, thumb = new[f'hand_{side}_palm'], new[f'hand_{side}_thumb']
        old_centers = {part: center(old[f'hand_{side}_{part}']) for part in NEW_ORDER}
        new_centers = {part: center(new[f'hand_{side}_{part}']) for part in NEW_ORDER}
        old_order = sorted(NEW_ORDER, key=lambda part: -old_centers[part][1])
        new_order = sorted(NEW_ORDER, key=lambda part: -new_centers[part][1])
        check(f'{side}_v04_known_wrong_order_detected', old_order == OLD_ORDER, old_order, OLD_ORDER)
        check(f'{side}_v05_correct_named_finger_order', new_order == NEW_ORDER, new_order, NEW_ORDER)
        check(f'{side}_thumb_entire_box_and_anchor_unchanged', old[f'hand_{side}_thumb'] == thumb)
        check(f'{side}_palm_forearm_and_upper_arm_unchanged', old[f'hand_{side}_palm'] == palm
              and all(old[f'arm_{side}_{part}'] == new[f'arm_{side}_{part}'] for part in ('upper', 'lower')))
        deltas = {}
        for part in FINGERS:
            b, a = old[f'hand_{side}_{part}'], new[f'hand_{side}_{part}']
            expected_delta = [0, FINGER_DELTAS[code][part], 0]
            actual_delta = sub(center(a), center(b))
            check(f'{side}_{part}_actual_named_box_translation',
                  all(close(sub(a[key], b[key]), expected_delta) for key in ('from', 'to', 'origin'))
                  and close(actual_delta, expected_delta) and a['name'] == b['name'] and a['uuid'] == b['uuid'],
                  {'world_center_delta': actual_delta, 'from_delta': sub(a['from'], b['from']), 'origin_delta': sub(a['origin'], b['origin'])},
                  expected_delta)
            check(f'{side}_{part}_dimensions_rotation_and_length_preserved', close(dimensions(a), dimensions(b)) and a['rotation'] == b['rotation'])
            deltas[part] = actual_delta
        distances = {part: box_distance(thumb, new[f'hand_{side}_{part}']) for part in FINGERS}
        nearest = min(distances, key=distances.get)
        check(f'{side}_index_is_immediately_next_and_geometrically_nearest_to_thumb', new_order[:2] == ['thumb', 'index'] and nearest == 'index',
              {'top_two': new_order[:2], 'closest': nearest})
        check(f'{side}_little_is_opposite_thumb_side', new_order[-1] == 'little' and nearest != 'little')
        all_parts = [new[f'hand_{side}_{part}'] for part in NEW_ORDER]
        lengths = [dimensions(element)[1] for element in all_parts]
        check(f'{side}_all_five_fingers_equal_length_parallel_and_outward', max(lengths) - min(lengths) <= TOL
              and all(close(rotate([0, -1, 0], element['rotation']), [sign, 0, 0]) for element in all_parts), lengths)
        four_points_before = [point for part in FINGERS for point in vertices(old[f'hand_{side}_{part}'])]
        four_points_after = [point for part in FINGERS for point in vertices(new[f'hand_{side}_{part}'])]
        check(f'{side}_four_finger_geometric_union_preserved_while_ids_move', same_points(four_points_before, four_points_after))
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

    breast_reports = {}
    if code == 'B-M2':
        check('male_chest_unchanged_and_no_breast_added', old['chest'] == new['chest'] and not any(name.startswith('breast_') for name in new))
    else:
        for side in ('R', 'L'):
            b, a = old[f'breast_{side}'], new[f'breast_{side}']
            bm, am = breast_measurement(b), breast_measurement(a)
            delta = sub(am['world_center'], bm['world_center'])
            pivot_delta = sub(a['origin'], b['origin'])
            needed_pivot_rise = .4 + 1.2 * (math.sin(math.radians(20)) - math.sin(math.radians(-10)))
            check(f'{side}_breast_remains_same_2_4u_cube', close(dimensions(a), [2.4, 2.4, 2.4]) and close(dimensions(a), dimensions(b)))
            check(f'{side}_breast_actual_world_center_raised_0_4u', abs(delta[1] - .4) <= TOL and abs(delta[0]) <= TOL, delta)
            check(f'{side}_breast_pivot_and_local_box_translate_together',
                  all(close(sub(a[key], b[key]), [0, needed_pivot_rise, 0]) for key in ('from', 'to', 'origin')),
                  pivot_delta, [0, needed_pivot_rise, 0])
            check(f'{side}_breast_back_pivot_x_z_fixed', close([a['origin'][0], a['origin'][2]], [b['origin'][0], -.9])
                  and abs(a['to'][2] - a['origin'][2]) <= TOL)
            check(f'{side}_breast_front_normal_down_10deg', close(a['rotation'], [-10., 0., 0.])
                  and abs(am['front_normal_elevation_degrees'] + 10.) <= TOL and am['front_normal_world'][1] < 0 and am['front_normal_world'][2] < 0,
                  {'rotation': a['rotation'], 'front_normal': am['front_normal_world'], 'front_elevation': am['front_normal_elevation_degrees']})
            check(f'{side}_breast_both_world_y_bounds_higher', am['world_bounds'][0][1] > bm['world_bounds'][0][1] + TOL
                  and am['world_bounds'][1][1] > bm['world_bounds'][1][1] + TOL,
                  {'lower_delta': am['world_bounds'][0][1] - bm['world_bounds'][0][1], 'upper_delta': am['world_bounds'][1][1] - bm['world_bounds'][1][1]})
            sat = obb_intersection(a, new['chest'])
            volume = exact_x_rotation_intersection_volume(a, new['chest'])
            before_volume = exact_x_rotation_intersection_volume(b, old['chest'])
            check(f'{side}_breast_real_oriented_chest_intersection_SAT', sat['positive_volume_overlap'], sat['minimum_projection_overlap_u'])
            check(f'{side}_breast_positive_exact_chest_intersection_volume', volume['applicable'] and volume['volume_u3'] > TOL,
                  volume['volume_u3'], 'positive oriented-cube intersection volume; no floating')
            breast_reports[side] = {'before': bm, 'after': am, 'world_center_delta': delta, 'pivot_delta': pivot_delta,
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
                  'abdomen_height_u': dimensions(new['abdomen'])[1], 'height_before_after_u': [heights['v04'], heights['v05']],
                  'legs': leg_reports, 'hands': hand_reports, 'breasts': breast_reports, 'checks': checks})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before-dir', type=Path, default=ROOT / 'v04/models')
    parser.add_argument('--after-dir', type=Path, default=ROOT / 'v05/models')
    parser.add_argument('--output', type=Path, default=ROOT / 'v05/numeric-audit.json')
    args = parser.parse_args()
    reports = [audit_model(code, args.before_dir, args.after_dir) for code in ('B-M2', 'B-F2')]
    record = {'audit_version': 'B-base v05 independent saved-JSON requirements audit',
              'status': 'pre-adoption rough; dimensions are trials; adoption pending', 'pass': all(row['pass'] for row in reports),
              'source_commit': SOURCE_COMMIT, 'unit': 'u;16u=1m', 'tolerance_u': TOL,
              'coordinate_convention': '+Y up; -Z front; Rz@Ry@Rx',
              'total_checks': sum(row['check_count'] for row in reports),
              'total_failures': sum(len(row['failures']) for row in reports),
              'blockbench_application_opened': False, 'source_models_modified_by_audit': False,
              'false_positive_guards': ['Fixed v04 source hashes', 'Actual element UUID/name pairs retained',
                                       'Exact changed-element whitelist and unchanged dictionaries',
                                       'Every named finger from/to/origin AND world center translation checked',
                                       'v04 known wrong order explicitly detected',
                                       'Thumb entire dictionary must remain unchanged',
                                       'Female true world-center rise and real front normal checked separately from pivot',
                                       'Breast/chest SAT plus exact oriented polygon-clipping volume'],
              'models': reports}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'pass': record['pass'], 'total_checks': record['total_checks'], 'total_failures': record['total_failures'],
                      'models': [{key: row[key] for key in ('model', 'pass', 'check_count', 'failures', 'after', 'pelvis_dimensions_after_u', 'legs')} for row in reports]},
                     ensure_ascii=False, indent=2))
    return 0 if record['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
