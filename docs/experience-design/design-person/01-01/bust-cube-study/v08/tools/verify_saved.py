#!/usr/bin/env python3
"""Independent static audit of saved v08 cubes; never imports the builder.

All geometry is reconstructed from saved from/to/origin/rotation. Frozen v06
convex primitives provide exact halfspace extrema. A buried south face proves
continuous attachment along every local south-to-north column, but does not
erase a visible side slit. Chest-front and lateral closure are checked too.
An abdomen-direction undercut on the free north rim is reported separately;
neither an absent domain nor a positive overlap volume becomes a zero-gap claim.
"""
from __future__ import annotations
import csv
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
V06 = HERE.parent / 'v06'
EPS = 1e-8
SOURCE_SHA = 'e7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d'
PRIMITIVE_SHA = '411008fb9a791c89bce25dd7c2e0b2397196c9428c606a4edac3ca731eaac574'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def near(a, b):
    return bool(np.allclose(a, b, atol=EPS, rtol=0))


primitive = V06 / 'tools/verify_saved.py'
if sha(primitive) != PRIMITIVE_SHA:
    raise AssertionError('Frozen v06 geometry primitive hash mismatch')
spec = importlib.util.spec_from_file_location('frozen_v06_geometry', primitive)
geom = importlib.util.module_from_spec(spec)
spec.loader.exec_module(geom)


def transformed(g, point):
    return g['origin'] + g['r'] @ (np.asarray(point) - g['origin'])


def up_south_edge(g, sign):
    lo, hi = g['lo'], g['hi']
    inner = lo[0] if sign == 1 else hi[0]
    outer = hi[0] if sign == 1 else lo[0]
    return np.array([transformed(g, [x, hi[1], hi[2]]) for x in [inner, outer]])


def south_face(g):
    lo, hi = g['lo'], g['hi']
    return np.array([transformed(g, q) for q in [
        [lo[0], lo[1], hi[2]], [lo[0], hi[1], hi[2]],
        [hi[0], hi[1], hi[2]], [hi[0], lo[1], hi[2]]]])


def containment(points, chest):
    margins = {
        'x_min': float(np.min(points[:, 0] - chest['lo'][0])),
        'x_max': float(np.min(chest['hi'][0] - points[:, 0])),
        'bottom': float(np.min(points[:, 1] - chest['lo'][1])),
        'top': float(np.min(chest['hi'][1] - points[:, 1])),
        'front': float(np.min(points[:, 2] - chest['lo'][2])),
        'back': float(np.min(chest['hi'][2] - points[:, 2])),
    }
    return {'all_points_inside': all(v >= -EPS for v in margins.values()),
            'margins_u': margins, 'minimum_margin_u': min(margins.values()),
            'convexity_certificate': 'AABB convexity: all segment/face vertices inside implies the full segment/face is inside.'}


def directional_gap(cube, support, axis, boundary, sign):
    r = geom.root_gap(cube, support, axis, boundary, sign)
    r['status'] = ('not_applicable_no_support_projection' if not r['domain_present']
                   else 'positive_directional_air_gap' if r['maximum_air_gap_u'] > EPS
                   else 'zero_in_present_domain')
    r['zero_gap_in_present_domain'] = None if not r['domain_present'] else r['maximum_air_gap_u'] <= EPS
    r['reported_gap_u'] = r['maximum_air_gap_u'] if r['domain_present'] else None
    r['maximum_locations'] = [p for p in r.get('evaluations', [])
        if abs(p['air_gap_u'] - r['maximum_air_gap_u']) <= EPS]
    return r


def zero_parent_rotations(nodes):
    return all(not isinstance(n, dict) or
        (near(n.get('rotation', [0, 0, 0]), [0, 0, 0]) and zero_parent_rotations(n.get('children', [])))
        for n in nodes or [])


def inspect_case(item, original, source_path, source_anchor):
    path = REPO / item['path']
    model = read(path)
    es = {e['name']: e for e in model['elements']}
    originals = {e['name']: e for e in original['elements']}
    chest, abdomen = geom.geometry(es['chest']), geom.geometry(es['abdomen'])
    mid = (chest['lo'] + chest['hi']) / 2
    structural = {
        'model_sha256_matches_case_record': sha(path) == item['sha256'],
        'same_29_elements_and_names': len(model['elements']) == len(original['elements']) == len(es) == 29 and set(es) == set(originals),
        'all_27_non_bust_elements_preserved': all(es.get(n) == e for n, e in originals.items() if n not in ['breast_R', 'breast_L']),
        'chest_preserved': es['chest'] == originals['chest'],
        'abdomen_preserved': es['abdomen'] == originals['abdomen'],
        'outliner_preserved': model.get('outliner') == original.get('outliner'),
        'groups_preserved': model.get('groups') == original.get('groups'),
        'textures_preserved': model.get('textures') == original.get('textures'),
        'parent_rotations_zero': zero_parent_rotations(model.get('outliner')),
        'support_rotations_zero': all(near(es[n].get('rotation', [0, 0, 0]), [0, 0, 0]) for n in ['chest', 'abdomen']),
        'source_copy_exact_if_declared': not item.get('byte_identical_source') or sha(path) == sha(source_path),
    }
    sides, cubes = {}, {}
    S, a, b = [float(item[k]) for k in ['edge_u', 'yaw_deg', 'pitch_deg']]
    delta = np.asarray(item['anchor_delta_u'], float)
    for name, sign in [('breast_R', 1), ('breast_L', -1)]:
        e = es[name]
        c = geom.geometry(e)
        cubes[name] = c
        vv, edge, root = c['vertices'], up_south_edge(c, sign), south_face(c)
        north = geom.north_face(c)
        normal = -c['r'][:, 2]
        actual_a = math.degrees(math.atan2(sign * normal[0], -normal[2]))
        actual_b = math.degrees(math.atan2(-normal[1], math.hypot(normal[0], normal[2])))
        expected_anchor = (source_anchor + delta) * [sign, 1, 1]
        front = directional_gap(c, chest, 2, chest['lo'][2], -1)
        side_boundary = chest['hi'][0] if sign > 0 else chest['lo'][0]
        lateral = directional_gap(c, chest, 0, side_boundary, sign)
        abdomen_front = directional_gap(c, abdomen, 2, abdomen['lo'][2], -1)
        abdomen_side = directional_gap(c, abdomen, 0, abdomen['hi'][0] if sign > 0 else abdomen['lo'][0], sign)
        edge_test, root_test = containment(edge, chest), containment(root, chest)
        visible = geom.frontal_visible_vertices(c, [chest, abdomen])
        anterior = geom.clipped_vertices(c, [([0, 0, 1], chest['lo'][2])] + geom.band_constraints(chest['lo'][1], chest['hi'][1]))
        band_records = {}
        for label, support in [('chest', chest), ('abdomen', abdomen)]:
            clipped = geom.clipped_vertices(c, geom.band_constraints(support['lo'][1], support['hi'][1]))
            clearance = float(support['hi'][2] - clipped[:, 2].max()) if len(clipped) else None
            band_records[label] = {
                'body_y_band_u': [float(support['lo'][1]), float(support['hi'][1])],
                'domain_present': bool(len(clipped)),
                'back_clearance_u': clearance,
                'no_back_protrusion_in_present_band': None if clearance is None else clearance >= -EPS,
            }
        lower = geom.clipped_vertices(c, [([0, 1, 0], chest['lo'][1])])
        earliest_tip_fraction = None
        if len(lower):
            local = (lower - c['origin']) @ c['r'] + c['origin']
            earliest_tip_fraction = float(np.min((c['hi'][2] - local[:, 2]) / S))
        exposure = geom.face_exposure(north, [chest, abdomen])
        structure = {
            'true_cube_equal_input_edges': e.get('type') == 'cube' and near(c['hi'] - c['lo'], [S] * 3),
            'six_original_faces_no_mesh': set(e.get('faces', {})) == {'north', 'south', 'east', 'west', 'up', 'down'} and 'vertices' not in e,
            'face_records_preserved': e.get('faces') == originals[name].get('faces'),
            'no_inflate_rescale_stretch': e.get('inflate', 0) == 0 and e.get('rescale') is False and near(e.get('stretch', [1, 1, 1]), [1, 1, 1]),
            'input_angles_match_saved_rotation': near(e.get('rotation'), [-b, -sign * a, 0]) and abs(actual_a - a) < EPS and abs(actual_b - b) < EPS,
            'anchor_and_declared_delta_exact': near(edge[0], expected_anchor),
            'authoring_metadata_anchor_matches': near(edge[0], item['sides'][name]['anchor_u']),
            'authoring_metadata_outer_edge_matches': near(edge[1], item['sides'][name]['outer_end_u']),
            'origin_is_anchor_if_declared': not item['sides'][name].get('anchor_saved_as_origin') or near(c['origin'], edge[0]),
        }
        no_side_protrusion = (vv[:, 0].max() <= chest['hi'][0] + EPS if sign > 0
                              else vv[:, 0].min() >= chest['lo'][0] - EPS)
        geometry_checks = {
            'whole_up_south_edge_inside_chest': edge_test['all_points_inside'],
            'whole_south_root_face_inside_chest': root_test['all_points_inside'],
            'positive_chest_volume_overlap': geom.overlap_volume(c, chest) > EPS,
            'chest_front_root_projection_present': front['domain_present'],
            'chest_front_closure': front['domain_present'] and front['maximum_air_gap_u'] <= EPS,
            'chest_side_closure_or_no_side_protrusion': (lateral['domain_present'] and lateral['maximum_air_gap_u'] <= EPS) or (not lateral['domain_present'] and no_side_protrusion),
            'back_inside_each_present_body_band': all(x['no_back_protrusion_in_present_band'] is not False for x in band_records.values()),
            'north_normal_forward': normal[2] < -EPS,
            'north_has_visible_area_from_front': exposure['torso_unoccluded_surface_area_u2'] > EPS,
            'positive_forward_protrusion': chest['lo'][2] - vv[:, 2].min() > EPS,
        }
        sides[name] = {
            'structure_checks': structure, 'geometry_checks': geometry_checks,
            'edge_lengths_u': (c['hi'] - c['lo']).tolist(), 'yaw_deg': actual_a, 'pitch_deg': actual_b,
            'world_center_u': c['center'].tolist(), 'origin_u': c['origin'].tolist(),
            'anchor_u': edge[0].tolist(), 'anchor_delta_u': (edge[0] * [sign, 1, 1] - source_anchor).tolist(),
            'up_south_edge_u': edge.tolist(), 'up_south_edge_containment': edge_test,
            'south_root_face_u': root.tolist(), 'south_root_containment': root_test,
            'local_root_columns': {'continuous_attachment_certified': root_test['all_points_inside'],
                'reason_ja': 'south面全体が凸な胸郭内にあるため、各ローカルXYでsouthからnorthへ進む線分は、付け根から胸郭退出点まで連続して胸郭内にある。側面から見た空隙は別に測定する。'},
            'bounds_u': [vv.min(0).tolist(), vv.max(0).tolist()],
            'north_normal': normal.tolist(), 'north_face_u': north.tolist(),
            'north_center_u': north.mean(0).tolist(), 'north_face_exposure': exposure,
            'forward_protrusion_u': float(chest['lo'][2] - vv[:, 2].min()),
            'chest_back_clearance_u': float(chest['hi'][2] - vv[:, 2].max()),
            'chest_overlap_volume_u3': geom.overlap_volume(c, chest),
            'anterior_root': front, 'lateral_root': lateral,
            'back_by_body_band': band_records,
            'lower_tip_diagnostic': {
                'below_chest_depth_u': max(0., float(chest['lo'][1] - vv[:, 1].min())),
                'below_chest_domain_present': bool(len(lower)),
                'earliest_root_to_north_fraction_below_chest': earliest_tip_fraction,
                'root_face_below_chest': bool(root[:, 1].min() < chest['lo'][1] - EPS),
                'abdomen_front_directional_separation': abdomen_front,
                'abdomen_side_directional_separation': abdomen_side,
                'appearance_review_required': bool(len(lower)),
                'interpretation_ja': '胴方向に正の離隔があればその値を残す。下側の張り出しと付け根の離脱を区別し、数値だけで外観合格にしない。'},
            'torso_unoccluded_front_bounds_u': geom.bounds_or_none(visible),
            'chest_front_exposed_bounds_u': geom.bounds_or_none(anterior),
        }
    rr, ll = sides['breast_R'], sides['breast_L']
    rg, lg = cubes['breast_R'], cubes['breast_L']
    reflected = rg['vertices'] * [-1, 1, 1] + [2 * mid[0], 0, 0]
    pair = {'left_right_mirrored': all(any(np.linalg.norm(p - q) < EPS for q in lg['vertices']) for p in reflected)}
    def slot(key):
        return float(rr[key][0][0] - ll[key][1][0]) if rr[key] and ll[key] else None
    visible_gap, chest_gap = slot('torso_unoccluded_front_bounds_u'), slot('chest_front_exposed_bounds_u')
    chest_hit = geom.ray_interval(chest, 2, mid[:2])
    hits = {n: geom.ray_interval(c, 2, mid[:2]) for n, c in cubes.items()}
    pair['positive_visible_central_gap'] = visible_gap is not None and visible_gap > EPS
    pair['positive_chest_front_central_gap'] = chest_gap is not None and chest_gap > EPS
    pair['center_ray_sees_chest_front'] = chest_hit is not None and all(h is None or h[0] >= chest['lo'][2] - EPS for h in hits.values())
    measurements = {
        'edge_u': S, 'yaw_deg': rr['yaw_deg'], 'pitch_deg': rr['pitch_deg'],
        'anchor_dx_u': delta[0], 'anchor_dy_u': delta[1], 'anchor_dz_u': delta[2],
        'projection_u': rr['forward_protrusion_u'], 'tip_center_y_u': rr['north_center_u'][1],
        'front_tip_edge_y_u': float(np.max(np.asarray(rr['north_face_u'])[:, 1])),
        'front_tip_delta_from_standard_u': float(np.max(np.asarray(rr['north_face_u'])[:, 1]) - np.max(geom.north_face(geom.geometry(originals['breast_R']))[:, 1])),
        'tip_center_z_u': rr['north_center_u'][2], 'top_y_u': rr['bounds_u'][1][1], 'bottom_y_u': rr['bounds_u'][0][1],
        'visible_center_gap_u': visible_gap, 'chest_front_center_gap_u': chest_gap,
        'minimum_edge_clearance_u': min(x['up_south_edge_containment']['minimum_margin_u'] for x in sides.values()),
        'edge_front_clearance_u': min(x['up_south_edge_containment']['margins_u']['front'] for x in sides.values()),
        'edge_top_clearance_u': min(x['up_south_edge_containment']['margins_u']['top'] for x in sides.values()),
        'edge_side_clearance_u': min(rr['up_south_edge_containment']['margins_u']['x_max'], ll['up_south_edge_containment']['margins_u']['x_min']),
        'back_clearance_u': min(x['chest_back_clearance_u'] for x in sides.values()),
        'front_root_gap_u': max(x['anterior_root']['maximum_air_gap_u'] for x in sides.values()),
        'side_root_gap_u': max((x['lateral_root']['reported_gap_u'] for x in sides.values() if x['lateral_root']['reported_gap_u'] is not None), default=None),
        'lower_tip_depth_u': max(x['lower_tip_diagnostic']['below_chest_depth_u'] for x in sides.values()),
        'lower_side_separation_u': max((x['lower_tip_diagnostic']['abdomen_side_directional_separation']['reported_gap_u'] for x in sides.values() if x['lower_tip_diagnostic']['abdomen_side_directional_separation']['reported_gap_u'] is not None), default=None),
        'north_front_visible_area_u2': rr['north_face_exposure']['torso_unoccluded_surface_area_u2'],
    }
    failures = [k for k, value in structural.items() if not value]
    failures += [f'{n}:{k}' for n, side in sides.items() for kind in ['structure_checks', 'geometry_checks'] for k, value in side[kind].items() if not value]
    failures += [k for k, value in pair.items() if not value]
    return {'id': item['id'], 'label_ja': item['label_ja'], 'path': item['path'], 'sha256': sha(path),
        'diagnostic_failure_declared': bool(item.get('diagnostic_failure')), 'stage': item.get('stage'),
        'structure_checks': structural, 'pair_checks': pair, 'sides': sides, 'measurements': measurements,
        'central_ray': {'xy_u': mid[:2].tolist(), 'chest_z_interval_u': chest_hit, 'cube_z_intervals_u': hits},
        'static_geometry_pass': not failures, 'failures': failures,
        'appearance_pass': None, 'formal_adoption': False}


def main():
    cases = read(HERE / 'data/cases.json')
    source = V06 / 'models/D-standard.bbmodel'
    if sha(source) != SOURCE_SHA:
        raise AssertionError('v06 D-standard changed')
    original = read(source)
    source_r = geom.geometry(next(e for e in original['elements'] if e['name'] == 'breast_R'))
    source_anchor = up_south_edge(source_r, 1)[0]
    rows = [inspect_case(item, original, source, source_anchor) for item in cases['cases']]
    result = {
        'edition': 'P01-01-BUST-ANCHOR-v08', 'independent_of_builder': True,
        'method': 'Saved cuboids; Rz@Ry@Rx; frozen convex halfspace intersections and exact support-projection extrema.',
        'source_commit': '02c1a698b8fe58d67ee79fdfc08a5811d5a0f416',
        'source_sha256': sha(source), 'source_preservation_pass': sha(source) == SOURCE_SHA,
        'primitive_path': str(primitive.relative_to(REPO)), 'primitive_sha256': sha(primitive),
        'tolerance_u': EPS, 'source_right_anchor_u': source_anchor.tolist(), 'cases': rows,
        'summary': {'case_count': len(rows), 'static_geometry_pass_count': sum(r['static_geometry_pass'] for r in rows),
                    'failed_ids': [r['id'] for r in rows if not r['static_geometry_pass']],
                    'appearance_gate_evaluated': False, 'formal_adoption': False},
        'limits_ja': [
            '全原本は静止幾何検査。Blockbench GUIでの保存往復・アニメーション・MOD実機は含めない。',
            'ルート面の埋没だけでは側面の見た目を合格にしない。胸郭前・脇の方向別空隙と無地図を併記する。',
            '胴方向の空隙は先端下面の張り出しを含む。正の測定値は残し、付け根と先端を図で区別する。',
            '支持領域なしはN/A。空隙ゼロを測定したことにはしない。',
            'north面は部分露出を測る。全面・四隅露出は今回の条件ではない。',
            '外観の合否および残りの代表点へ進む判断は別のレビュー記録で行う。'],
    }
    out = HERE / 'data/independent-geometry.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=lambda x: x.item()) + '\n')
    columns = ['id', 'label_ja', 'static_geometry_pass'] + list(rows[0]['measurements'])
    with (HERE / 'data/measurements.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({'id': row['id'], 'label_ja': row['label_ja'], 'static_geometry_pass': row['static_geometry_pass'], **row['measurements']})
    print(json.dumps(result['summary'], ensure_ascii=False))


if __name__ == '__main__':
    main()
