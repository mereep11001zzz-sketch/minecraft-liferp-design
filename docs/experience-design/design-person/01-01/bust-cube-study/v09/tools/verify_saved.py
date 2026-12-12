#!/usr/bin/env python3
"""Independently audit the two saved v09 originals against the new lower contract.

The authoring script is never imported. Frozen v08/v06 checkers reconstruct
saved from/to/origin/rotation and compute convex directional-gap extrema.
The former v08 geometry result is retained separately: it did not forbid the
free down/north rim below the chest. v09 requires both lower edge and entire
local down face inside the unchanged chest, with positive bottom clearance.
"""
from __future__ import annotations
import copy
import csv
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
STUDY = HERE.parent
EPS = 1e-8
V08_CHECKER_SHA = '0ebbdfc0acc5aeb470b6743930a14266da1d35c407551667c326123200fdbc9c'
SOURCE_SHA = 'e7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d'
SOURCE = STUDY / 'v06/models/D-standard.bbmodel'
EXPECTED = {
    'D-standard-v08': (2.8, 8., 65., [0., 0., 0.]),
    'D-standard-lower-edge-fix': (2.8, 8., 71., [.02, 0., -.08]),
}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read(path):
    return json.loads(Path(path).read_text())

checker = STUDY / 'v08/tools/verify_saved.py'
assert sha(checker) == V08_CHECKER_SHA, 'Frozen v08 checker changed'
spec = importlib.util.spec_from_file_location('frozen_v08_saved_geometry', checker)
v08 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v08)
geom = v08.geom

def down_north_edge(g, sign):
    lo, hi = g['lo'], g['hi']
    xx = [lo[0], hi[0]] if sign == 1 else [hi[0], lo[0]]
    return np.array([v08.transformed(g, [x, lo[1], lo[2]]) for x in xx])

def down_face(g, sign):
    lo, hi = g['lo'], g['hi']
    inner, outer = (lo[0], hi[0]) if sign == 1 else (hi[0], lo[0])
    return np.array([v08.transformed(g, q) for q in [
        [inner, lo[1], lo[2]], [outer, lo[1], lo[2]],
        [outer, lo[1], hi[2]], [inner, lo[1], hi[2]],
    ]])

def inside(p, box):
    return bool(np.all(p >= box['lo'] - EPS) and np.all(p <= box['hi'] + EPS))

def edge_cut(edge, x):
    if x < edge[:, 0].min() - EPS or x > edge[:, 0].max() + EPS:
        return None
    t = (x - edge[0, 0]) / (edge[1, 0] - edge[0, 0])
    return edge[0] + t * (edge[1] - edge[0])

def inspect(item, original, source_anchor):
    S, a, b, delta = EXPECTED[item['id']]
    assert v08.near([item['edge_u'], item['yaw_deg'], item['pitch_deg']], [S, a, b])
    assert v08.near(item['anchor_delta_u'], delta), 'Undeclared input correction'
    # Only adapt the v09 metadata field name to the frozen helper's schema.
    old_item = copy.deepcopy(item)
    for side in old_item['sides'].values():
        side['outer_end_u'] = side['upper_outer_u']
    result = v08.inspect_case(old_item, original, SOURCE, source_anchor)
    model = read(REPO / item['path'])
    es = {e['name']: e for e in model['elements']}
    chest, abdomen = geom.geometry(es['chest']), geom.geometry(es['abdomen'])
    new_failures = []
    for name, sign in [('breast_R', 1), ('breast_L', -1)]:
        g = geom.geometry(es[name])
        q, face = down_north_edge(g, sign), down_face(g, sign)
        q_test, face_test = v08.containment(q, chest), v08.containment(face, chest)
        old = result['sides'][name]
        clearance = float(g['vertices'][:, 1].min() - chest['lo'][1])
        cuts = []
        for absolute_x in [1.5546936409448706, 2.75]:
            p = edge_cut(q, sign * absolute_x)
            cuts.append({'section_x_u': sign * absolute_x,
                'edge_intersection_u': None if p is None else p.tolist(),
                'point_inside_chest': None if p is None else inside(p, chest),
                'point_inside_abdomen': None if p is None else inside(p, abdomen),
                'point_inside_body_union': None if p is None else inside(p, chest) or inside(p, abdomen)})
        new_checks = {
            'old_up_south_edge_entirely_inside_chest': old['up_south_edge_containment']['all_points_inside'],
            'new_down_north_edge_entirely_inside_chest': q_test['all_points_inside'],
            'entire_local_down_face_inside_chest': face_test['all_points_inside'],
            'global_bottom_above_chest_bottom_with_positive_clearance': clearance > EPS,
            'no_bottom_alignment': abs(clearance) > EPS,
            'entire_south_root_face_inside_chest': old['south_root_containment']['all_points_inside'],
            'chest_front_support_domain_present': old['anterior_root']['domain_present'],
            'chest_front_directional_air_gap_zero': old['anterior_root']['domain_present'] and old['anterior_root']['maximum_air_gap_u'] <= EPS,
            'chest_side_support_domain_present': old['lateral_root']['domain_present'],
            'chest_side_directional_air_gap_zero': old['lateral_root']['domain_present'] and old['lateral_root']['maximum_air_gap_u'] <= EPS,
            'no_rear_protrusion_in_present_support_bands': all(z['no_back_protrusion_in_present_band'] is not False for z in old['back_by_body_band'].values()),
            'positive_forward_bulge': old['forward_protrusion_u'] > EPS,
            'north_face_forward_and_partly_exposed': old['north_normal'][2] < -EPS and old['north_face_exposure']['torso_unoccluded_surface_area_u2'] > EPS,
            'recorded_lower_points_match_saved_geometry': v08.near(q[0], item['sides'][name]['lower_inner_u']) and v08.near(q[1], item['sides'][name]['lower_outer_u']),
            'unchanged_y_anchor': abs(old['anchor_delta_u'][1]) <= EPS,
        }
        old.update({'down_north_edge_u': q.tolist(), 'down_north_edge_labels': ['Q_inner', 'Q_outer'],
            'down_north_edge_containment': q_test, 'down_face_u': face.tolist(),
            'down_face_containment': face_test, 'lower_global_y_clearance_u': clearance,
            'lower_edge_side_cut_points': cuts, 'new_contract_checks': new_checks,
            'new_contract_pass': all(new_checks.values()),
            'lower_contract_certificate_ja': '胸郭は凸な直方体。下側共有辺の両端とdown面の4隅が胸郭内なら、辺全体と面全体も胸郭内。8頂点の最小Yに正の底余裕があれば箱全体が胸郭底より上にあり、下側露出は存在しない。'})
        new_failures += [name + ':' + k for k, ok in new_checks.items() if not ok]
    structural_failures = [k for k, ok in result['structure_checks'].items() if not ok]
    pair_failures = [k for k, ok in result['pair_checks'].items() if not ok]
    new_failures += structural_failures + pair_failures
    result['new_contract_checks'] = {
        'both_sides_new_contract_pass': all(s['new_contract_pass'] for s in result['sides'].values()),
        'preserved_source_and_structure': not structural_failures,
        'left_right_and_central_chest_visible': not pair_failures,
        'old_v08_geometry_conditions_pass': result['static_geometry_pass'],
    }
    result['new_contract_pass'] = all(result['new_contract_checks'].values())
    result['new_contract_failures'] = new_failures
    result['static_geometry_contract_ja'] = 'static_geometry_passは旧v08条件だけの再照合。下側露出禁止を加えた今回の合否はnew_contract_pass。'
    result['role'] = item['role']
    result['appearance_pass'] = None
    sides = list(result['sides'].values())
    result['measurements'].update({
        'lower_edge_bottom_clearance_u': min(s['down_north_edge_containment']['margins_u']['bottom'] for s in sides),
        'lower_global_y_clearance_u': min(s['lower_global_y_clearance_u'] for s in sides),
        'down_face_minimum_clearance_u': min(s['down_face_containment']['minimum_margin_u'] for s in sides),
        'lower_edge_front_clearance_u': min(s['down_north_edge_containment']['margins_u']['front'] for s in sides),
        'lower_edge_back_clearance_u': min(s['down_north_edge_containment']['margins_u']['back'] for s in sides),
        'lower_edge_side_clearance_u': min(result['sides']['breast_R']['down_north_edge_containment']['margins_u']['x_max'], result['sides']['breast_L']['down_north_edge_containment']['margins_u']['x_min']),
        'chest_to_abdomen_front_retreat_u': float(abdomen['lo'][2] - chest['lo'][2]),
        'bulge_to_abdomen_front_retreat_u': float(abdomen['lo'][2] - min(s['bounds_u'][0][2] for s in sides)),
    })
    return result

def main():
    assert sha(SOURCE) == SOURCE_SHA
    original = read(SOURCE)
    source_r = geom.geometry(next(e for e in original['elements'] if e['name'] == 'breast_R'))
    source_anchor = v08.up_south_edge(source_r, 1)[0]
    source_record = read(STUDY / 'v08/data/source-register.json')
    protected = []
    for source in source_record['sources']:
        if '/v03/' in source['path']:
            continue
        path = REPO / source['path']
        protected.append({'path': source['path'], 'expected_sha256': source['sha256'],
            'observed_sha256': sha(path), 'unchanged': sha(path) == source['sha256']})
    current_source = STUDY / 'v08/models/D-standard-v06.bbmodel'
    protected.append({'path': str(current_source.relative_to(REPO)), 'expected_sha256': SOURCE_SHA,
        'observed_sha256': sha(current_source), 'unchanged': sha(current_source) == SOURCE_SHA})
    assert all(r['unchanged'] for r in protected)
    authored = read(HERE / 'data/cases.json')
    assert len(authored['cases']) == 2 and set(c['id'] for c in authored['cases']) == set(EXPECTED)
    assert authored['new_models'] == 1 and not authored['size_expansion_performed']
    reports = [inspect(c, original, source_anchor) for c in authored['cases']]
    by_id = {c['id']: c for c in reports}
    before, after = [by_id[k] for k in EXPECTED]
    assert before['static_geometry_pass'] and not before['new_contract_pass']
    assert after['new_contract_pass'], after['new_contract_failures']
    bm, am = before['measurements'], after['measurements']
    comparison = {
        'before_id': before['id'], 'after_id': after['id'],
        'edge_length_unchanged_u': 2.8, 'opening_unchanged_deg': 8.,
        'pitch_before_after_deg': [65., 71.],
        'right_anchor_delta_u': [.02, 0., -.08],
        'left_anchor_delta_u': [-.02, 0., -.08],
        'forward_projection_delta_u': am['projection_u'] - bm['projection_u'],
        'forward_projection_reduction_percent': 100. * (bm['projection_u'] - am['projection_u']) / bm['projection_u'],
        'central_visible_gap_delta_u': am['visible_center_gap_u'] - bm['visible_center_gap_u'],
        'lower_global_y_change_u': am['bottom_y_u'] - bm['bottom_y_u'],
        'no_uniform_bottom_alignment': abs(am['lower_global_y_clearance_u']) > EPS,
        'no_y_translation': am['anchor_dy_u'] == 0.,
        'forward_bulge_preserved_but_not_same_amount': am['projection_u'] > EPS and am['projection_u'] < bm['projection_u'],
        'body_retreat_unchanged_u': am['chest_to_abdomen_front_retreat_u'],
        'size_expansion_performed': False,
        'appearance_review_required': True,
    }
    result = {'edition': 'P01-01-BUST-LOWER-EDGE-v09', 'cases': reports,
        'source_preservation_pass': all(r['unchanged'] for r in protected), 'protected_sources': protected,
        'method': 'Saved BBModel reconstruction using hash-frozen v08/v06 geometry primitives; no authoring-script import.',
        'frozen_checker_sha256': V08_CHECKER_SHA, 'frozen_primitive_sha256': v08.PRIMITIVE_SHA,
        'tolerance_u': EPS, 'new_models': 1, 'reference_copies': 1,
        'baseline_vs_candidate': comparison,
        'new_contract_summary': {'before_pass': before['new_contract_pass'], 'candidate_pass': after['new_contract_pass'],
            'before_old_v08_conditions_pass': before['static_geometry_pass'],
            'candidate_old_v08_conditions_pass': after['static_geometry_pass']},
        'formal_adoption': False, 'appearance_pass': None, 'size_expansion_performed': False,
        'scope_ja': '新規は基準Dの複製1体。胸郭・胴・残る27要素を保持。新条件の数値照合は見た目の完成・正式採用を意味しない。'}
    (HERE / 'data/independent-geometry.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, default=lambda x: x.item()) + '\n')
    columns = ['id', 'old_v08_geometry_pass', 'new_lower_contract_pass'] + list(reports[0]['measurements'])
    with (HERE / 'data/measurements.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for r in reports:
            writer.writerow({'id': r['id'], 'old_v08_geometry_pass': r['static_geometry_pass'],
                'new_lower_contract_pass': r['new_contract_pass'], **r['measurements']})
    print(json.dumps({'new_contract_summary': result['new_contract_summary'],
        'before': bm, 'after': am, 'source_preservation_pass': result['source_preservation_pass']}, ensure_ascii=False))

if __name__ == '__main__':
    main()
