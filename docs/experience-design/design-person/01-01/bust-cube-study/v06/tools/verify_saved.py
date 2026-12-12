#!/usr/bin/env python3
"""Independent v06 measurement of saved Blockbench cubes.

This module never imports the model generator or trusts its measured metadata.
The v04 halfspace/ray-domain method is reproduced here. The central slot uses
the chest-front halfspace. The frontal outer edge also includes cube parts
outside the chest X footprint: those cannot be occluded by the chest even if
behind its front plane. Anterior-only and actual frontal measures are separate.
"""
from __future__ import annotations

import csv
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
EPS = 1e-8
OUTBOARD_U = .10
ROOT_DEPTH_RATIO = .35
BACK_MARGIN_U = .12
TOP_MARGIN_U = .02
FROZEN_SOURCE_COMMIT = '2464ec789f7f8e29516c972f2070544ecb0b00c7'
# Read independently with git show at the frozen v05 source commit.
FROZEN_SOURCE_SHA256 = {
    'standard': '2c0adb2c84c32ee9e1f066c6c22fc888d8a84f09606216b66e052f967751b65a',
    'thin': '68127e755161774f6c1ed108282819e429db150bcdacacef30a86437bad05271',
    'lean': '6469f448b10b72380509bb01a8aaa41f2bd032d5531b6b447d328b94b495c1e9',
}


def near(a, b):
    return bool(np.allclose(a, b, atol=EPS, rtol=0))


def rotate(angles):
    x, y, z = map(math.radians, angles)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
            @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
            @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def geometry(element):
    lo, hi, origin = [np.asarray(element[k], dtype=float) for k in ('from', 'to', 'origin')]
    r = rotate(element.get('rotation', [0, 0, 0]))
    vv = np.array([origin + r @ (np.asarray(p) - origin) for p in itertools.product(*zip(lo, hi))])
    normals, bounds = [], []
    for i in range(3):
        n = r[:, i]
        normals += [n, -n]
        bounds += [float(n @ origin + hi[i] - origin[i]), float(-n @ origin - lo[i] + origin[i])]
    return {'lo': lo, 'hi': hi, 'origin': origin, 'r': r,
            'center': origin + r @ ((lo + hi) / 2 - origin), 'vertices': vv,
            'A': np.asarray(normals), 'b': np.asarray(bounds)}


def intersection_vertices(a, b):
    result = []
    for ids in itertools.combinations(range(len(a)), 3):
        aa, bb = a[list(ids)], b[list(ids)]
        if abs(np.linalg.det(aa)) < 1e-12:
            continue
        p = np.linalg.solve(aa, bb)
        if np.all(a @ p <= b + EPS) and not any(np.linalg.norm(p-q) < 1e-10 for q in result):
            result.append(p)
    return np.asarray(result)


def hull2(points):
    values = sorted(set(tuple(float(x) for x in p) for p in points))
    if len(values) <= 2:
        return [np.asarray(p) for p in values]

    def cross(o, a, b):
        return (a[0]-o[0]) * (b[1]-o[1]) - (a[1]-o[1]) * (b[0]-o[0])

    low, up = [], []
    for p in values:
        while len(low) >= 2 and cross(low[-2], low[-1], p) <= 1e-15:
            low.pop()
        low.append(p)
    for p in reversed(values):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 1e-15:
            up.pop()
        up.append(p)
    return [np.asarray(p) for p in low[:-1] + up[:-1]]


def clip(poly, axis, value, keep_greater):
    output = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        pin = p[axis] >= value-EPS if keep_greater else p[axis] <= value+EPS
        qin = q[axis] >= value-EPS if keep_greater else q[axis] <= value+EPS
        if pin:
            output.append(p)
        if pin != qin:
            output.append(p + (q-p) * (value-p[axis]) / (q[axis]-p[axis]))
    return output


def ray_interval(g, axis, pair):
    other = [i for i in range(3) if i != axis]
    p = np.zeros(3)
    p[other] = pair
    low, high = -math.inf, math.inf
    for n, b in zip(g['A'], g['b']):
        rest = b - n @ p
        if abs(n[axis]) < 1e-12:
            if rest < -EPS:
                return None
        elif n[axis] > 0:
            high = min(high, rest/n[axis])
        else:
            low = max(low, rest/n[axis])
    return None if low > high + EPS else (float(low), float(high))


def root_gap(g, support, axis, boundary, outward_sign):
    """Maximum air gap over the complete support-face projection polygon.

    The positive inward-ray gap is a convex piecewise-affine function. Its
    maximum on this clipped convex polygon occurs at a polygon vertex. Thus
    this check is not limited to the cross-sections shown in the review PDF.
    """
    other = [i for i in range(3) if i != axis]
    normal = np.zeros(3)
    normal[axis] = -outward_sign
    vv = intersection_vertices(np.vstack([g['A'], normal]), np.r_[g['b'], -outward_sign*boundary])
    if not len(vv):
        return {'maximum_air_gap_u': 0., 'domain_present': False, 'evaluations': []}
    poly = hull2(vv[:, other])
    for k, j in enumerate(other):
        poly = clip(poly, k, support['lo'][j], True)
        if not poly:
            break
        poly = clip(poly, k, support['hi'][j], False)
        if not poly:
            break
    values = []
    for p in poly:
        interval = ray_interval(g, axis, p)
        if interval is None:
            raise AssertionError('Projection polygon vertex has no cube ray interval')
        raw = interval[0]-boundary if outward_sign > 0 else boundary-interval[1]
        values.append({'projection_coordinates_u': p.tolist(), 'ray_interval_u': list(interval),
                       'air_gap_u': max(0., float(raw))})
    maximum = max((p['air_gap_u'] for p in values), default=0.)
    return {'maximum_air_gap_u': 0. if maximum < EPS else maximum,
            'domain_present': bool(poly), 'projection_axes': ['XYZ'[i] for i in other],
            'support_face_u': float(boundary), 'domain_polygon_u': [p.tolist() for p in poly],
            'evaluations': values}


def north_face(g):
    a, b = g['lo'], g['hi']
    local = [[a[0], a[1], a[2]], [a[0], b[1], a[2]],
             [b[0], b[1], a[2]], [b[0], a[1], a[2]]]
    return np.asarray([g['origin'] + g['r'] @ (np.asarray(p)-g['origin']) for p in local])


def polygon_area(poly):
    if len(poly) < 3:
        return 0.
    return sum(float(np.linalg.norm(np.cross(poly[i]-poly[0], poly[i+1]-poly[0])))/2
               for i in range(1, len(poly)-1))


def clipped_face_area(face, front_z):
    return polygon_area(clip(list(face), 2, front_z, False))


def unoccluded_north_face_area(face, chest):
    # A front-facing north surface is chest-occluded exactly where it lies
    # behind chest-front and within the chest's frontal X/Y footprint.
    occluded = clip(list(face), 2, chest['lo'][2], True)
    for axis in (0, 1):
        occluded = clip(occluded, axis, chest['lo'][axis], True)
        occluded = clip(occluded, axis, chest['hi'][axis], False)
    return max(0., polygon_area(list(face))-polygon_area(occluded))


def resolve(path):
    p = Path(path)
    return p if p.is_absolute() else REPO / p


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def clipped_vertices(g, constraints):
    """Intersect saved cube with independent halfspaces (normal, bound)."""
    aa = [g['A']]
    bb = [g['b']]
    for normal, bound in constraints:
        aa.append(np.asarray([normal], float))
        bb.append(np.asarray([bound], float))
    return intersection_vertices(np.vstack(aa), np.concatenate(bb))


def bounds_or_none(points):
    return [points.min(0).tolist(), points.max(0).tolist()] if len(points) else None


def band_constraints(lo, hi):
    return [([0, -1, 0], -float(lo)), ([0, 1, 0], float(hi))]


def frontal_visible_vertices(g, supports):
    """Closure of the torso-unoccluded front silhouette, by horizontal band.

    The unchanged chest and abdomen occupy adjacent, non-overlapping Y bands.
    Inside a band, a cube point is front-visible relative to that support when
    it is anterior to its front plane OR outside its X footprint. The method
    collects vertices of those convex portions, so an inner-X extreme does not
    count a buried rear vertex. It does not remove mutual breast occlusion;
    negative silhouette separation explicitly identifies that overlap.
    """
    pieces = []
    for support in supports:
        band = band_constraints(support['lo'][1], support['hi'][1])
        for face in [([0, 0, 1], support['lo'][2]),
                     ([-1, 0, 0], -support['hi'][0]),
                     ([1, 0, 0], support['lo'][0])]:
            p = clipped_vertices(g, band+[face])
            if len(p):
                pieces.append(p)
    top = max(s['hi'][1] for s in supports)
    bottom = min(s['lo'][1] for s in supports)
    for outside in [([0, -1, 0], -top), ([0, 1, 0], bottom)]:
        p = clipped_vertices(g, [outside])
        if len(p):
            pieces.append(p)
    return np.vstack(pieces) if pieces else np.empty((0, 3))


def face_vertices(g, face):
    lo, hi = g['lo'], g['hi']
    if face == 'north':
        return north_face(g)
    fixed = hi[1] if face == 'up' else lo[1]
    local = [[lo[0], fixed, lo[2]], [hi[0], fixed, lo[2]],
             [hi[0], fixed, hi[2]], [lo[0], fixed, hi[2]]]
    return np.asarray([g['origin']+g['r']@(np.asarray(p)-g['origin']) for p in local])


def area_xy(poly):
    if len(poly) < 3:
        return 0.
    p = np.asarray(poly)
    return abs(float(np.dot(p[:, 0], np.roll(p[:, 1], -1))-
                     np.dot(p[:, 1], np.roll(p[:, 0], -1))))/2


def face_exposure(face, supports):
    surface, projected = polygon_area(list(face)), area_xy(face)
    occluded_surface = occluded_projected = 0.
    for support in supports:
        poly = clip(list(face), 2, support['lo'][2], True)
        for axis in (0, 1):
            poly = clip(poly, axis, support['lo'][axis], True)
            poly = clip(poly, axis, support['hi'][axis], False)
        occluded_surface += polygon_area(poly)
        occluded_projected += area_xy(poly)
    return {'torso_unoccluded_surface_area_u2': max(0., surface-occluded_surface),
            'torso_unoccluded_front_projected_area_u2': max(0., projected-occluded_projected),
            'whole_surface_area_u2': surface,
            'whole_front_projected_area_u2': projected}


def overlap_volume(g, support):
    points = intersection_vertices(np.vstack([g['A'], support['A']]),
                                   np.r_[g['b'], support['b']])
    if len(points) < 4 or np.linalg.matrix_rank(points-points.mean(0)) < 3:
        return 0.
    return float(ConvexHull(points).volume)


def evaluate_model(model, inputs, source):
    """Reconstruct all geometry without importing the v06 generator."""
    elements = {e['name']: e for e in model['elements']}
    original = {e['name']: e for e in source['elements']}
    chest, abdomen = geometry(elements['chest']), geometry(elements['abdomen'])
    supports = [chest, abdomen]
    mid = (chest['lo']+chest['hi'])/2
    zf, zb = chest['lo'][2], chest['hi'][2]
    size, opening, downward = inputs['edge_u'], inputs['opening_deg'], inputs['downward_deg']
    checks = {
        'same_element_names_and_count': (set(elements) == set(original) and
            len(model['elements']) == len(source['elements']) == len(elements)),
        'all_non_bust_element_values_identical': all(elements.get(k) == v
            for k, v in original.items() if k not in ('breast_R', 'breast_L')),
        'chest_identical_to_source': elements['chest'] == original['chest'],
        'abdomen_identical_to_source': elements['abdomen'] == original['abdomen'],
        'outliner_preserved': model.get('outliner') == source.get('outliner'),
        'groups_preserved': model.get('groups') == source.get('groups'),
        'textures_preserved': model.get('textures') == source.get('textures'),
        'chest_unrotated': near(elements['chest'].get('rotation', [0, 0, 0]), [0, 0, 0]),
        'abdomen_unrotated': near(elements['abdomen'].get('rotation', [0, 0, 0]), [0, 0, 0]),
        'support_y_bands_adjacent': abs(abdomen['hi'][1]-chest['lo'][1]) < EPS,
    }
    # Source groups must not silently add a transform to any reconstructed cube.
    def transforms_zero(nodes):
        for node in nodes or []:
            if isinstance(node, dict):
                if not near(node.get('rotation', [0, 0, 0]), [0, 0, 0]):
                    return False
                if not transforms_zero(node.get('children', [])):
                    return False
        return True
    checks['no_nonzero_parent_group_transform'] = transforms_zero(model.get('outliner'))
    shapes, sides = {}, {}
    for name, sign in [('breast_R', 1), ('breast_L', -1)]:
        e = elements[name]
        g = geometry(e)
        shapes[name] = g
        points, center, pivot = g['vertices'], g['center'], g['origin']
        low, high = points.min(0), points.max(0)
        half = (high-low)/2
        normal = g['r'] @ np.array([0., 0., -1.])
        actual_open = math.degrees(math.atan2(sign*normal[0], -normal[2]))
        actual_down = math.degrees(math.atan2(-normal[1], math.hypot(normal[0], normal[2])))
        nominal_z = zf+ROOT_DEPTH_RATIO*size
        limited_z = zb-half[2]-BACK_MARGIN_U
        expected_center = np.array([mid[0]+sign*((chest['hi'][0]-chest['lo'][0])/2+OUTBOARD_U-half[0]),
            chest['hi'][1]-TOP_MARGIN_U-half[1], min(nominal_z, limited_z)])
        ray = ray_interval(g, 2, center[:2])
        overlap_ray = (max(ray[0], zf), min(ray[1], zb)) if ray is not None else None
        ray_valid = overlap_ray is not None and overlap_ray[1] > overlap_ray[0]+2*EPS
        expected_pivot = np.r_[center[:2], sum(overlap_ray)/2] if ray_valid else None
        root_inside = bool(np.all(g['A']@pivot < g['b']-EPS) and np.all(chest['A']@pivot < chest['b']-EPS))
        front_gap = root_gap(g, chest, 2, zf, -1)
        side_gap = root_gap(g, chest, 0, chest['hi'][0] if sign > 0 else chest['lo'][0], sign)
        # This is an exact directional separation, not an assertion of detached
        # geometry. A hanging underside can have positive Z separation from a
        # recessed abdomen while its root remains inside the chest.
        abdomen_front = root_gap(g, abdomen, 2, abdomen['lo'][2], -1)
        abdomen_lateral = root_gap(g, abdomen, 0, abdomen['hi'][0] if sign > 0 else abdomen['lo'][0], sign)
        below = clipped_vertices(g, band_constraints(abdomen['lo'][1], abdomen['hi'][1]))
        below_back_clearance = float(abdomen['hi'][2]-below[:, 2].max()) if len(below) else None
        anterior = clipped_vertices(g, [([0, 0, 1], zf)])
        chest_anterior = clipped_vertices(g, [([0, 0, 1], zf)]+band_constraints(chest['lo'][1], chest['hi'][1]))
        visible = frontal_visible_vertices(g, supports)
        north = face_vertices(g, 'north')
        broad = face_vertices(g, 'up' if downward >= 0 else 'down')
        north_exposure, broad_exposure = face_exposure(north, supports), face_exposure(broad, supports)
        outboard = float(high[0]-chest['hi'][0] if sign > 0 else chest['lo'][0]-low[0])
        volume = overlap_volume(g, chest)
        side_checks = {
            'exact_input_equal_cube_edges': e.get('type') == 'cube' and near(g['hi']-g['lo'], [size]*3),
            'six_named_faces_no_mesh': set(e.get('faces', {})) == {'north', 'south', 'east', 'west', 'up', 'down'} and 'vertices' not in e,
            'rescale_explicitly_false': e.get('rescale') is False,
            'no_inflate_or_stretch': e.get('inflate', 0) == 0 and near(e.get('stretch', [1, 1, 1]), [1, 1, 1]),
            'input_opening_angle_exact': abs(actual_open-opening) < EPS,
            'input_vertical_angle_exact': abs(actual_down-downward) < EPS,
            'saved_xyz_euler_matches_Rz_Ry_Rx': near(e.get('rotation'), [-downward, -sign*opening, 0.]),
            'continuous_position_formula_exact': near(center, expected_center),
            'pivot_strictly_inside_chest_and_cube': root_inside,
            'pivot_at_centerline_overlap_midpoint': ray_valid and near(pivot, expected_pivot),
            'positive_chest_overlap_volume': volume > EPS,
            'positive_forward_projection': zf-low[2] > EPS,
            'north_face_normal_forward': normal[2] < -EPS,
            'north_face_has_torso_unoccluded_area': north_exposure['torso_unoccluded_surface_area_u2'] > EPS,
            'outer_edge_matches_0_10u_margin': abs(outboard-OUTBOARD_U) < EPS,
            'top_matches_0_02u_clearance': abs(chest['hi'][1]-high[1]-TOP_MARGIN_U) < EPS,
            'no_cube_behind_chest_back_plane': high[2] <= zb+EPS,
            'no_cube_behind_abdomen_back_plane_in_lower_y_band': below_back_clearance is None or below_back_clearance >= -EPS,
            'no_chest_front_attachment_gap': front_gap['maximum_air_gap_u'] <= EPS,
            'no_chest_side_attachment_gap': side_gap['maximum_air_gap_u'] <= EPS,
        }
        sides[name] = {
            'checks': {k: bool(v) for k, v in side_checks.items()},
            'edge_lengths_u': (g['hi']-g['lo']).tolist(), 'world_center_u': center.tolist(),
            'pivot_u': pivot.tolist(), 'bounds_u': [low.tolist(), high.tolist()],
            'front_face_normal': normal.tolist(), 'front_face_vertices_u': north.tolist(),
            'opening_deg': actual_open, 'downward_deg': actual_down,
            'projection_u': float(zf-low[2]), 'front_face_center_projection_u': float(zf-north.mean(0)[2]),
            'visible_outboard_u': outboard, 'back_clearance_u': float(zb-high[2]),
            'top_clearance_u': float(chest['hi'][1]-high[1]), 'bottom_clearance_u': float(low[1]-chest['lo'][1]),
            'lower_band_back_clearance_u': below_back_clearance,
            'nominal_center_z_u': float(nominal_z), 'back_limited_center_z_u': float(limited_z),
            'forward_backstop_correction_u': float(nominal_z-center[2]),
            'centerline_overlap_z_u': list(overlap_ray) if overlap_ray is not None else None,
            'chest_overlap_volume_u3': volume, 'abdomen_overlap_volume_u3': overlap_volume(g, abdomen),
            'front_exposed_bounds_u': bounds_or_none(anterior),
            'chest_band_front_exposed_bounds_u': bounds_or_none(chest_anterior),
            'torso_unoccluded_front_bounds_u': bounds_or_none(visible),
            'north_face_exposure': north_exposure, 'broad_face_name': 'up' if downward >= 0 else 'down',
            'broad_face_exposure': broad_exposure,
            'anterior_root': front_gap, 'lateral_root': side_gap,
            'abdomen_front_directional_separation': abdomen_front,
            'abdomen_side_directional_separation_diagnostic_only': abdomen_lateral,
        }
    rg, lg = shapes['breast_R'], shapes['breast_L']
    rr, ll = sides['breast_R'], sides['breast_L']
    def separation(key):
        return float(rr[key][0][0]-ll[key][1][0]) if rr[key] and ll[key] else None
    exposed_gap = separation('front_exposed_bounds_u')
    chest_gap = separation('chest_band_front_exposed_bounds_u')
    visible_gap = separation('torso_unoccluded_front_bounds_u')
    torso_ray = ray_interval(chest, 2, mid[:2])
    central_hits = [ray_interval(g, 2, mid[:2]) for g in (rg, lg)]
    checks['positive_chest_anterior_central_slot'] = chest_gap is not None and chest_gap > EPS
    checks['positive_torso_unoccluded_front_silhouette_separation'] = visible_gap is not None and visible_gap > EPS
    checks['central_ray_sees_chest_at_its_front'] = (torso_ray is not None and abs(torso_ray[0]-zf) < EPS
        and all(hit is None or hit[0] >= zf-EPS for hit in central_hits))
    reflected = rg['vertices']*[-1, 1, 1]+[2*mid[0], 0, 0]
    checks['left_right_mirrored_world_geometry'] = all(any(np.linalg.norm(p-q) < EPS for q in lg['vertices']) for p in reflected)
    failures = [key for key, value in checks.items() if not value]
    failures += sorted(set(key for side in sides.values() for key, value in side['checks'].items() if not value))
    measures = {
        'edge_u': size, 'opening_deg': rr['opening_deg'], 'downward_deg': rr['downward_deg'],
        'projection_u': rr['projection_u'], 'center_spacing_u': float(rg['center'][0]-lg['center'][0]),
        'center_y_u': rr['world_center_u'][1], 'center_z_u': rr['world_center_u'][2],
        'top_y_u': rr['bounds_u'][1][1], 'bottom_y_u': rr['bounds_u'][0][1],
        'front_face_center_projection_u': rr['front_face_center_projection_u'],
        'front_face_gap_u': float(north_face(rg)[:, 0].min()-north_face(lg)[:, 0].max()),
        'exposed_gap_u': exposed_gap, 'chest_band_exposed_gap_u': chest_gap,
        'torso_unoccluded_front_gap_u': visible_gap,
        'whole_cube_gap_u': float(rg['vertices'][:, 0].min()-lg['vertices'][:, 0].max()),
        'visible_outboard_u': min(s['visible_outboard_u'] for s in sides.values()),
        'back_clearance_u': min(s['back_clearance_u'] for s in sides.values()),
        'lower_band_back_clearance_u': min((s['lower_band_back_clearance_u'] for s in sides.values()
            if s['lower_band_back_clearance_u'] is not None), default=None),
        'top_clearance_u': min(s['top_clearance_u'] for s in sides.values()),
        'bottom_clearance_u': min(s['bottom_clearance_u'] for s in sides.values()),
        'anterior_root_gap_u': max(s['anterior_root']['maximum_air_gap_u'] for s in sides.values()),
        'lateral_root_gap_u': max(s['lateral_root']['maximum_air_gap_u'] for s in sides.values()),
        'abdomen_front_directional_separation_u': max(s['abdomen_front_directional_separation']['maximum_air_gap_u'] for s in sides.values()),
        'abdomen_side_directional_separation_u': max(s['abdomen_side_directional_separation_diagnostic_only']['maximum_air_gap_u'] for s in sides.values()),
        'chest_overlap_volume_u3': min(s['chest_overlap_volume_u3'] for s in sides.values()),
        'abdomen_overlap_volume_u3': min(s['abdomen_overlap_volume_u3'] for s in sides.values()),
        'north_face_visible_area_u2': min(s['north_face_exposure']['torso_unoccluded_surface_area_u2'] for s in sides.values()),
        'north_face_front_projected_area_u2': min(s['north_face_exposure']['torso_unoccluded_front_projected_area_u2'] for s in sides.values()),
        'broad_face_visible_area_u2': min(s['broad_face_exposure']['torso_unoccluded_surface_area_u2'] for s in sides.values()),
        'broad_face_front_projected_area_u2': min(s['broad_face_exposure']['torso_unoccluded_front_projected_area_u2'] for s in sides.values()),
        'forward_backstop_correction_u': rr['forward_backstop_correction_u'],
    }
    return {'checks': {k: bool(v) for k, v in checks.items()}, 'geometric_pass': not failures,
            'failures': failures, 'measurements': measures, 'sides': sides,
            'lower_profile_review_required': measures['abdomen_front_directional_separation_u'] > EPS,
            'abdomen_front_zero_separation': measures['abdomen_front_directional_separation_u'] <= EPS,
            'central_chest_ray': {'xy_u': mid[:2].tolist(), 'chest_z_interval_u': torso_ray,
                                 'bust_z_intervals_u': central_hits}}


def evaluate_case(case):
    path, source = resolve(case['path']), resolve(case['source'])
    result = evaluate_model(json.loads(path.read_text()), case['input'], json.loads(source.read_text()))
    hashes = {'case_hash_matches_manifest': sha(path) == case['sha256'],
              'source_hash_matches_manifest': sha(source) == case['source_sha256'],
              'source_hash_matches_frozen_v05_commit': sha(source) == FROZEN_SOURCE_SHA256.get(case['body'])}
    result['checks'].update(hashes)
    result['failures'] += [k for k, v in hashes.items() if not v]
    result['geometric_pass'] = not result['failures']
    return {**{k: case[k] for k in ('id', 'body', 'series', 'path', 'source', 'input')},
            'sha256': sha(path), 'source_sha256': sha(source), **result}


def main():
    manifest = json.loads((HERE/'data/cases.json').read_text())
    records = [evaluate_case(c) for c in manifest['cases']]
    regression_path = HERE.parent/'v03/models/F-current__measurement.bbmodel'
    old = {e['name']: e for e in json.loads(regression_path.read_text())['elements']}
    chest = geometry(old['chest'])
    regression_gap = root_gap(geometry(old['breast_R']), chest, 2, chest['lo'][2], -1)['maximum_air_gap_u']
    expected_gap = .01883429175394946
    if abs(regression_gap-expected_gap) >= EPS:
        raise AssertionError('Known v03 root gap was not recovered')
    failed = [r['id'] for r in records if not r['geometric_pass']]
    output = {
        'edition': 'P01-01-BUST-SIZE-SHAPE-v06',
        'method': 'Independent reconstruction from saved from/to/origin/rotation; Rz @ Ry @ Rx; convex halfspaces and projected-domain extrema; no authoring module import',
        'tolerance_u': EPS, 'case_count': len(records), 'cases': records,
        'frozen_source_commit': FROZEN_SOURCE_COMMIT,
        'frozen_source_sha256': FROZEN_SOURCE_SHA256,
        'geometric_pass_definition': [
            'Source bodies, chest, abdomen, outliner, groups and textures preserved except the two breast cubes.',
            'Exactly two equal-edge six-face cubes, input size/yaw/pitch and documented position compensation recovered from saved JSON; no rescale, inflate, stretch or inherited group rotation.',
            'Each pivot lies strictly inside chest and cube; positive chest overlap; both chest-front and chest-side support projection domains have zero ray separation.',
            'Both frontal outside extents are +0.10u; top is 0.02u below chest top; no point passes the chest back plane or the abdomen back plane in the lower Y band.',
            'The chest-front exposed slot and torso-unoccluded frontal silhouettes remain separated; the center ray sees the chest.',
            'Positive abdomen-front directional separation is measured separately and requires lower-profile review. It is not automatically classified as a detached root, nor certified as an acceptable underside.',
        ],
        'summary': {'geometric_pass_count': len(records)-len(failed), 'geometric_fail_count': len(failed),
                    'failed_case_ids': failed,
                    'lower_profile_review_case_ids': [r['id'] for r in records if r['lower_profile_review_required']]},
        'known_gap_regression': {'source': str(regression_path.relative_to(REPO)), 'source_sha256': sha(regression_path),
                                'expected_gap_u': expected_gap, 'recovered_gap_u': regression_gap, 'pass': True},
        'limits': [
            'Static geometry only. No appearance approval, formal adoption, Blockbench GUI import, animation, clothing or Minecraft runtime validation is asserted.',
            'No condition requires the cube bottom to equal the chest bottom. Signed bottom clearance and the lower portion are measured explicitly.',
            'The abdomen front and side diagnostics measure directional separation from a recessed support face. Side separation is not included in pass/fail; an overhanging attached solid can have positive directional clearance.',
            'Front visibility includes both chest and abdomen with their original widths/depths. Other body parts are not occluders in the isolated torso comparison.',
            'Visible face areas are unoccluded by the torso only; mutual bust occlusion is not removed. A negative silhouette gap flags overlap separately.',
            'The exact ray tests inspect all vertices of the full convex projected support domain, not only illustrated cross-sections. Numerical tolerance is 1e-8u.',
        ],
    }
    (HERE/'data/independent-geometry.json').write_text(json.dumps(output, ensure_ascii=False, indent=2)+'\n')
    rows = [{'id': r['id'], 'body': r['body'], 'series': r['series'], **r['measurements'],
             'geometric_pass': r['geometric_pass'], 'lower_profile_review_required': r['lower_profile_review_required'],
             'failures': '|'.join(r['failures'])} for r in records]
    with (HERE/'data/measurements.csv').open('w', newline='') as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(output['summary'], ensure_ascii=False))


if __name__ == '__main__':
    main()
