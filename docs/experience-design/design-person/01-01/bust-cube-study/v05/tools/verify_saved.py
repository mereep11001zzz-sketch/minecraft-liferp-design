#!/usr/bin/env python3
"""Independent v05 measurement of saved Blockbench cubes.

This module never imports the model generator or trusts its measured metadata.
The v04 halfspace/ray-domain method is reproduced here. The central slot uses
the chest-front halfspace. The frontal outer edge also includes cube parts
outside the chest X footprint: those cannot be occluded by the chest even if
behind its front plane. Anterior-only and actual frontal measures are separate.
"""
from __future__ import annotations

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
EDGE_U = 2.8
CHEST_NARROWING_U = .4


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


def evaluate_model(model, input, source=None):
    """Measure one in-memory model without importing any authoring module.

    Source is an optional parsed source-model dict. Omit it for numeric probes;
    the result then explicitly says source preservation was not checked.
    """
    base = source
    elements = {e['name']: e for e in model['elements']}
    inp = input
    chest = geometry(elements['chest'])
    zf, zb = chest['lo'][2], chest['hi'][2]
    mid = (chest['lo']+chest['hi'])/2
    checks = {'chest_unrotated': near(elements['chest'].get('rotation', [0, 0, 0]), [0, 0, 0])}
    if base is not None:
        original = {e['name']: e for e in base['elements']}
        expected_chest = json.loads(json.dumps(original['chest']))
        expected_chest['from'][0] += CHEST_NARROWING_U/2
        expected_chest['to'][0] -= CHEST_NARROWING_U/2
        checks.update({
            'same_element_names': set(elements) == set(original),
            'unmodified_body_except_chest_and_breasts': all(elements.get(k) == v for k, v in original.items()
                                                           if k not in ('chest', 'breast_R', 'breast_L')),
            'chest_only_total_width_narrowed_0_40u': elements['chest'] == expected_chest,
            'abdomen_preserved': elements.get('abdomen') == original.get('abdomen'),
            'outliner_preserved': model.get('outliner') == base.get('outliner'),
            'groups_preserved': model.get('groups') == base.get('groups'),
            'textures_preserved': model.get('textures') == base.get('textures'),
        })
    sides, shapes = {}, {}
    for name, sign in [('breast_R', 1), ('breast_L', -1)]:
        e = elements[name]
        g = geometry(e)
        shapes[name] = g
        vv, c, pivot = g['vertices'], g['center'], g['origin']
        low, high = vv.min(0), vv.max(0)
        face = north_face(g)
        face_anterior_area = clipped_face_area(face, zf)
        face_visible_area = unoccluded_north_face_area(face, chest)
        normal = g['r'] @ np.asarray([0., 0., -1.])
        azimuth = math.degrees(math.atan2(sign*normal[0], -normal[2]))
        elevation = math.degrees(math.atan2(-normal[1], math.hypot(normal[0], normal[2])))
        exposure = intersection_vertices(np.vstack([g['A'], [0, 0, 1]]), np.r_[g['b'], zf])
        exp_low, exp_high = (exposure.min(0), exposure.max(0)) if len(exposure) else (None, None)
        anterior_outboard = (exp_high[0]-chest['hi'][0] if sign > 0 else chest['lo'][0]-exp_low[0]) if len(exposure) else None
        # If the whole-cube extreme is beyond the chest X footprint, its
        # frontal ray cannot intersect the chest. A negative margin means no
        # outside crossing; anterior-only clipping must not hide side strips.
        outboard = high[0]-chest['hi'][0] if sign > 0 else chest['lo'][0]-low[0]
        front = root_gap(g, chest, 2, zf, -1)
        lateral = root_gap(g, chest, 0, chest['hi'][0] if sign > 0 else chest['lo'][0], sign)
        cube_ray = ray_interval(g, 2, c[:2])
        overlap_ray = None
        if cube_ray is not None:
            overlap_ray = (max(cube_ray[0], zf), min(cube_ray[1], zb))
        strict_root = bool(np.all(g['A'] @ pivot < g['b'] - EPS)
                           and np.all(chest['A'] @ pivot < chest['b'] - EPS))
        ray_valid = overlap_ray is not None and overlap_ray[1] > overlap_ray[0]+2*EPS
        expected_pivot = np.r_[c[:2], sum(overlap_ray)/2] if ray_valid else None
        overlap = intersection_vertices(np.vstack([g['A'], chest['A']]), np.r_[g['b'], chest['b']])
        overlap_volume = 0.
        if len(overlap) >= 4 and np.linalg.matrix_rank(overlap-overlap.mean(0)) == 3:
            overlap_volume = float(ConvexHull(overlap).volume)
        side_checks = {
            'one_unmodified_cube_edge_2_8u': e.get('type') == 'cube' and near(g['hi']-g['lo'], [EDGE_U]*3),
            'six_faces_no_mesh': set(e.get('faces', {})) == {'north', 'south', 'east', 'west', 'up', 'down'},
            'no_inflate_or_stretch': e.get('inflate', 0) == 0 and near(e.get('stretch', [1, 1, 1]), [1, 1, 1]),
            'input_projection_exact': abs(float(zf-low[2])-inp['projection_u']) < EPS,
            'input_half_spacing_exact': abs(float(c[0]-mid[0])-sign*inp['center_spacing_u']/2) < EPS,
            'input_face_azimuth_exact': abs(azimuth-inp['outward_deg']) < EPS,
            'input_face_elevation_exact': abs(elevation-inp['downward_deg']) < EPS,
            'specified_euler_frame_exact': near(e.get('rotation'), [-inp['downward_deg'], -sign*inp['outward_deg'], 0]),
            'center_y_at_chest_midpoint': abs(c[1]-mid[1]) < EPS,
            'pivot_strictly_inside_chest_and_cube': strict_root,
            'pivot_is_centerline_overlap_midpoint': ray_valid and near(pivot, expected_pivot),
            'positive_chest_overlap_volume': overlap_volume > EPS,
            'positive_forward_projection': zf-low[2] > EPS,
            'north_normal_faces_forward': normal[2] < -EPS,
            'north_face_has_positive_exposed_area': face_visible_area > EPS,
            'visible_outline_outside_chest': outboard is not None and outboard > EPS,
            'no_back_breakout': high[2] <= zb+EPS,
            'no_front_or_lower_root_air_gap': front['maximum_air_gap_u'] <= EPS,
            'no_lateral_root_air_gap': lateral['maximum_air_gap_u'] <= EPS,
            'study_vertical_span_inside_chest': low[1] >= chest['lo'][1]-EPS and high[1] <= chest['hi'][1]+EPS,
        }
        sides[name] = {
            'checks': {k: bool(v) for k, v in side_checks.items()},
            'world_center_u': c.tolist(), 'pivot_u': pivot.tolist(), 'bounds_u': [low.tolist(), high.tolist()],
            'front_face_vertices_u': face.tolist(), 'front_face_normal': normal.tolist(),
            'projection_u': float(zf-low[2]), 'outward_deg': azimuth, 'downward_deg': elevation,
            'front_face_center_projection_u': float(zf-face.mean(0)[2]),
            'north_face_visible_area_u2': face_visible_area,
            'north_face_visible_area_fraction': face_visible_area/(EDGE_U*EDGE_U),
            'north_face_anterior_area_u2': face_anterior_area,
            'north_face_anterior_area_fraction': face_anterior_area/(EDGE_U*EDGE_U),
            'front_exposed_bounds_u': [exp_low.tolist(), exp_high.tolist()] if len(exposure) else None,
            'visible_outboard_u': None if outboard is None else float(outboard),
            'anterior_outboard_u': None if anterior_outboard is None else float(anterior_outboard),
            'whole_cube_outboard_u': float(high[0]-chest['hi'][0] if sign > 0 else chest['lo'][0]-low[0]),
            'back_clearance_u': float(zb-high[2]), 'top_clearance_u': float(chest['hi'][1]-high[1]),
            'bottom_clearance_u': float(low[1]-chest['lo'][1]), 'chest_overlap_volume_u3': overlap_volume,
            'centerline_overlap_z_u': None if overlap_ray is None else list(overlap_ray),
            'anterior_root': front, 'lateral_root': lateral,
        }
    rr, ll = sides['breast_R'], sides['breast_L']
    rg, lg = shapes['breast_R'], shapes['breast_L']
    exposed_gap = (rr['front_exposed_bounds_u'][0][0]-ll['front_exposed_bounds_u'][1][0]
                   if rr['front_exposed_bounds_u'] and ll['front_exposed_bounds_u'] else None)
    face_gap = float(north_face(rg)[:, 0].min()-north_face(lg)[:, 0].max())
    whole_gap = float(rg['vertices'][:, 0].min()-lg['vertices'][:, 0].max())
    back_ray = ray_interval(chest, 2, mid[:2])
    central_hits = [ray_interval(g, 2, mid[:2]) for g in (rg, lg)]
    checks['visible_central_slot_positive'] = exposed_gap is not None and exposed_gap > EPS
    checks['central_ray_chest_visible'] = (back_ray is not None and abs(back_ray[0]-zf) < EPS
        and all(hit is None or hit[0] >= zf-EPS for hit in central_hits))
    checks['actual_center_spacing_exact'] = abs((rg['center'][0]-lg['center'][0])-inp['center_spacing_u']) < EPS
    reflected = rg['vertices'] * [-1, 1, 1] + [2*mid[0], 0, 0]
    checks['mirrored_world_geometry'] = all(any(np.linalg.norm(p-q) < EPS for q in lg['vertices']) for p in reflected)
    failures = [key for key, good in checks.items() if not good]
    failures += sorted(set(key for side in sides.values() for key, good in side['checks'].items() if not good))
    measurements = {
        'projection_u': rr['projection_u'], 'center_spacing_u': float(rg['center'][0]-lg['center'][0]),
        'outward_deg': rr['outward_deg'], 'downward_deg': rr['downward_deg'],
        'front_face_center_projection_u': rr['front_face_center_projection_u'],
        'north_face_visible_area_u2': min(s['north_face_visible_area_u2'] for s in sides.values()),
        'north_face_visible_area_fraction': min(s['north_face_visible_area_fraction'] for s in sides.values()),
        'north_face_anterior_area_u2': min(s['north_face_anterior_area_u2'] for s in sides.values()),
        'north_face_anterior_area_fraction': min(s['north_face_anterior_area_fraction'] for s in sides.values()),
        'front_face_gap_u': face_gap, 'exposed_gap_u': None if exposed_gap is None else float(exposed_gap),
        'whole_cube_gap_u': whole_gap,
        'visible_outboard_u': min(s['visible_outboard_u'] for s in sides.values()) if all(s['visible_outboard_u'] is not None for s in sides.values()) else None,
        'anterior_outboard_u': min(s['anterior_outboard_u'] for s in sides.values()) if all(s['anterior_outboard_u'] is not None for s in sides.values()) else None,
        'back_clearance_u': min(s['back_clearance_u'] for s in sides.values()),
        'anterior_root_gap_u': max(s['anterior_root']['maximum_air_gap_u'] for s in sides.values()),
        'lateral_root_gap_u': max(s['lateral_root']['maximum_air_gap_u'] for s in sides.values()),
        'top_clearance_u': min(s['top_clearance_u'] for s in sides.values()),
        'bottom_clearance_u': min(s['bottom_clearance_u'] for s in sides.values()),
    }
    return {'checks': {k: bool(v) for k, v in checks.items()}, 'geometric_pass': not failures,
            'source_preservation_checked': source is not None,
            'failures': failures, 'measurements': measurements, 'sides': sides}


def evaluate_case(case):
    path, source = resolve(case['path']), resolve(case['source'])
    model, base = json.loads(path.read_text()), json.loads(source.read_text())
    return {**{k: case[k] for k in ('id', 'body', 'series', 'path', 'source', 'input')},
            'sha256': sha(path), 'source_sha256': sha(source),
            **evaluate_model(model, case['input'], source=base)}


def main():
    manifest = json.loads((HERE/'data/cases.json').read_text())
    records = [evaluate_case(c) for c in manifest['cases']]
    failed = [r['id'] for r in records if not r['geometric_pass']]
    regression_source = HERE.parent/'v03/models/F-current__measurement.bbmodel'
    regression_model = {e['name']: e for e in json.loads(regression_source.read_text())['elements']}
    old_chest = geometry(regression_model['chest'])
    regression_gap = root_gap(geometry(regression_model['breast_R']), old_chest, 2, old_chest['lo'][2], -1)['maximum_air_gap_u']
    regression_expected = .01883429175394946
    regression_pass = abs(regression_gap-regression_expected) < EPS
    if not regression_pass:
        raise AssertionError('Known v03 small root-gap regression failed')
    output = {
        'edition': 'P01-01-BUST-DEFORMATION-v05',
        'method': 'Independent saved JSON reconstruction; analytic convex halfspaces; all support projection-polygon vertices; no generator import',
        'tolerance_u': EPS, 'case_count': len(records), 'cases': records,
        'summary': {'geometric_pass_count': len(records)-len(failed), 'geometric_fail_count': len(failed), 'failed_case_ids': failed},
        'known_gap_regression': {'source': str(regression_source.relative_to(REPO)), 'source_sha256': sha(regression_source),
                                 'expected_gap_u': regression_expected, 'recovered_gap_u': regression_gap, 'pass': regression_pass},
        'limits': [
            'Static measurement posture only. Geometric pass is not appearance approval, formal adoption, animation validation or game validation.',
            'Vertical containment in the chest Y range is a conservative v05 placement condition, not a user requirement that the bottom heights coincide.',
            'Actual frontal outboard includes cube parts outside the chest X footprint even when behind the chest-front plane; the chest cannot occlude those rays. The anterior-only outboard is reported separately and is not a user-condition gate.',
            'Visible central gap clips Z <= chest-front within the chest-supported projection; buried rear overlap is not treated as central-gap occlusion.',
            'Visible north-face area subtracts the chest-occluded polygon (behind chest-front and within chest X/Y). Anterior-only area is reported separately. Arms and other body parts are not included as occluders in this isolated chest comparison.',
            'Hidden rear overlap of the two cubes is allowed. A positive visible central slot and a ray to the chest are checked separately.',
            'Root air gaps are evaluated over the full applicable chest-front and chest-side domains, not just the illustrated sections.',
            'Failure means this exact requested input and fixed-size placement fail. No clamping, shape switch, size-dependent angle or substitute geometry is applied.',
        ],
    }
    (HERE/'data/independent-geometry.json').write_text(json.dumps(output, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(output['summary'], ensure_ascii=False))


if __name__ == '__main__':
    main()
