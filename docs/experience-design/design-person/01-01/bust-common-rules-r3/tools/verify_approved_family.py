#!/usr/bin/env python3
"""Fresh, independent finite check of the recovered five-node trajectory.

The checker reconstructs rotations and front-plane intersections independently;
it does not call build_comparison.continuous_family or the candidate solver.
Only the evidence JSON is written. No model or source is altered.
"""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import itertools
import json
import math
import sys

import numpy as np

HERE = Path(__file__).resolve().parents[1]
BASE = HERE.parent
REPO = next(p for p in HERE.parents if (p / '.git').exists())
sys.path.insert(0, str(BASE / 'final-review-r1/tools'))
import final_geometry as g

EPS = 1e-8
EXPECTED_SMALL_SHA = '64afe9390ce329ff5173d2cb2d9ab3beea2625d9658816f80d23366de6b0d398'
UNIT = np.asarray(list(itertools.product([0., 1.], [-1., 0.], [-1., 0.])))
EDGES = [(i, i ^ b) for i in range(8) for b in [1, 2, 4] if (i ^ b) > i]


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def json_digest(value):
    return digest_bytes(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                  ensure_ascii=False).encode())


def right_vertices(p):
    alpha, phi = math.radians(p['yaw_deg']), math.radians(p['pitch_deg'])
    ca, sa, cp, sp = math.cos(alpha), math.sin(alpha), math.cos(phi), math.sin(phi)
    # Ry(-alpha) Rx(-phi), evaluated directly rather than through the authoring code.
    rot = np.array([[ca, sa * sp, -sa * cp], [0., cp, sp], [sa, -ca * sp, ca * cp]])
    return (UNIT * p['edge_u']) @ rot.T + [p['anchor_x_u'], -p['top_clearance_u'], p['front_inset_u']]


def section(v):
    hits = [point for point in v if abs(point[2]) < 1e-12]
    for i, j in EDGES:
        a, b = v[i], v[j]
        if a[2] * b[2] < 0:
            hits.append(a + (b - a) * (-a[2] / (b[2] - a[2])))
    return np.asarray(hits, float).reshape((-1, 3))


def evaluate(p, dim):
    halfwidth, height, depth = dim
    v = right_vertices(p)
    root = section(v)
    inside = np.vstack([v[v[:, 2] >= 0], root])
    outside = np.vstack([v[v[:, 2] <= 0], root])
    root_face = v[np.isclose(UNIT[:, 2], 0)]
    down_face = v[np.isclose(UNIT[:, 1], -1)]
    lo, hi = np.array([-halfwidth, -height, 0.]), np.array([halfwidth, 0., depth])
    face_margin = min(float(np.min(f - lo)) for f in [root_face, down_face])
    face_margin = min(face_margin, *(float(np.min(hi - f)) for f in [root_face, down_face]))
    projection = -float(v[:, 2].min())
    if len(root) < 3:
        raise AssertionError('Missing positive attachment section')
    width, root_height = float(np.ptp(root[:, 0])), float(np.ptp(root[:, 1]))
    returned, started = float(root[:, 1].min() + height), float(-root[:, 1].max())
    flank = halfwidth - float(np.abs(inside[:, 0]).max())
    bottom, top, rear = float(v[:, 1].min() + height), float(-v[:, 1].max()), float(depth - v[:, 2].max())
    margins = dict(front_inset=p['front_inset_u'], top_anchor=p['top_clearance_u'],
                   bottom=bottom, top=top, rear=rear, root_and_down_faces=face_margin,
                   flank=flank, central_half_gap=float(outside[:, 0].min()) - .04,
                   root_width=width - .75 * halfwidth,
                   root_height=root_height - .60 * height,
                   return_height=.30 * height - returned,
                   start_depth=.25 * height - started)
    # Search buffers are documented separately from the actual geometric margins.
    buffered = [value - (.001 if key == 'flank' else 0. if key == 'central_half_gap' else .00001)
                for key, value in margins.items()]
    return dict(projection_u=projection, bottom_clearance_u=bottom, top_clearance_u=top,
                rear_clearance_u=rear, front_inset_u=p['front_inset_u'],
                side_clearance_u=flank,
                root_width_over_chest_halfwidth=width / halfwidth,
                root_height_over_chest_height=root_height / height,
                return_height_above_bottom_over_chest_height=returned / height,
                start_depth_below_top_over_chest_height=started / height,
                minimum_geometric_and_screen_margin_u=min(margins.values()),
                minimum_search_constraint_u=min(buffered),
                all_geometric_and_screen_constraints_pass=min(margins.values()) >= -EPS,
                all_explicit_search_buffers_pass=min(buffered) >= -EPS,
                margins_u=margins)


def interpolate(first, second, u):
    if u == 0:
        return dict(first)
    if u == 1:
        return dict(second)
    weight = u * u * (3 - 2 * u)
    return {k: first[k] + weight * (second[k] - first[k]) for k in first}


def main():
    data = g.load(HERE / 'data/comparison-cases.json')
    rule = data['proposed_rule']
    assert data['revision'] == 'APPROVED_SMALL_REFERENCE_INTEGRATION'
    assert rule['kind'] == 'piecewise_smoothstep_saved_nodes'
    nodes = rule['nodes']
    assert [x['t'] for x in nodes] == [0., .5, 1., 1.5, 2.]
    assert nodes[0]['sha256'] == EXPECTED_SMALL_SHA
    dimensions = None
    node_checks = []
    for node in nodes:
        path = REPO / node['path']
        assert g.sha(path) == node['sha256']
        model = g.load(path)
        es = g.elems(model)
        chest = es['chest']
        dim = [float(chest['to'][0]), float(chest['to'][1] - chest['from'][1]),
               float(chest['to'][2] - chest['from'][2])]
        dimensions = dim if dimensions is None else dimensions
        assert np.allclose(dimensions, dim, rtol=0, atol=EPS)
        origin = np.array([0., chest['to'][1], chest['from'][2]])
        expected_right = right_vertices(node['inputs'])
        errors = {}
        for side in ['R', 'L']:
            element = es['breast_' + side]
            size = np.asarray(element['to']) - element['from']
            assert np.allclose(size, node['inputs']['edge_u'], rtol=0, atol=EPS)
            assert element.get('type', 'cube') == 'cube'
            assert not element.get('inflate', 0) and not element.get('rescale', False)
            assert np.allclose(element.get('stretch', [1, 1, 1]), [1, 1, 1])
            expected = expected_right.copy()
            if side == 'L':
                expected[:, 0] *= -1
            actual = g.points(element) - origin
            # Corner order can be mirrored in the saved left cube; compare sets.
            errors[side] = float(max(np.linalg.norm(actual - point, axis=1).min() for point in expected))
            assert errors[side] <= EPS, (node['case_id'], side, errors[side])
        measured = evaluate(node['inputs'], dim)
        assert abs(measured['projection_u'] - node['projection_u']) <= EPS
        node_checks.append(dict(case_id=node['case_id'], t=node['t'], path=node['path'],
                                sha256=node['sha256'], saved_true_cubes_match_inputs=True,
                                maximum_corner_set_error_u=max(errors.values()),
                                projection_error_u=abs(measured['projection_u'] - node['projection_u'])))

    results, witness, all_samples = [], [], []
    for first, second in zip(nodes[:-1], nodes[1:]):
        rows = []
        for u in np.linspace(0., 1., 1501):
            t = first['t'] + float(u) * (second['t'] - first['t'])
            params = interpolate(first['inputs'], second['inputs'], float(u))
            metrics = evaluate(params, dimensions)
            row = dict(t=t, inputs=params, **metrics)
            rows.append(row)
        assert all(r['all_geometric_and_screen_constraints_pass'] for r in rows)
        assert all(r['all_explicit_search_buffers_pass'] for r in rows)
        monotone = all(b['projection_u'] >= a['projection_u'] - EPS for a, b in zip(rows[:-1], rows[1:]))
        assert monotone
        results.append(dict(trajectory_t_interval=[first['t'], second['t']], sample_count=len(rows),
                            minimum_search_constraint_u=min(r['minimum_search_constraint_u'] for r in rows),
                            minimum_geometric_and_screen_margin_u=min(r['minimum_geometric_and_screen_margin_u'] for r in rows),
                            all_sampled_geometric_and_proposed_screen_constraints_pass=True,
                            minimum_flank_clearance_u=min(r['side_clearance_u'] for r in rows),
                            minimum_bottom_clearance_u=min(r['bottom_clearance_u'] for r in rows),
                            minimum_rear_clearance_u=min(r['rear_clearance_u'] for r in rows),
                            minimum_front_inset_u=min(r['front_inset_u'] for r in rows),
                            minimum_root_width_over_halfwidth=min(r['root_width_over_chest_halfwidth'] for r in rows),
                            minimum_root_height_over_height=min(r['root_height_over_chest_height'] for r in rows),
                            maximum_return_gap_over_height=max(r['return_height_above_bottom_over_chest_height'] for r in rows),
                            maximum_start_depth_over_height=max(r['start_depth_below_top_over_chest_height'] for r in rows),
                            projection_range_u=[rows[0]['projection_u'], rows[-1]['projection_u']],
                            projection_monotone_on_finite_samples=monotone,
                            samples_sha256=json_digest(rows)))
        chosen = [rows[i] for i in [0, 375, 750, 1125, 1500]]
        chosen.extend([min(rows, key=lambda r: r[key]) for key in ['bottom_clearance_u', 'side_clearance_u', 'rear_clearance_u']])
        witness.extend(chosen)
        all_samples.extend(rows)
    unique = {round(r['t'], 12): r for r in all_samples}
    assert len(unique) == 6001 and len(all_samples) == 6004
    assert all(g.sha(REPO / node['path']) == node['sha256'] for node in nodes)
    evidence = dict(edition=data['edition'], revision=data['revision'],
                    independent_check='Direct trigonometric D-cube construction and exact plane/edge intersections; no authoring interpolation or optimizer called.',
                    recorded_at_utc=datetime.now(timezone.utc).isoformat(),
                    source_ref=data['source_ref'],
                    comparison_rule_sha256=json_digest(rule),
                    approved_small_visual_reference_sha256=EXPECTED_SMALL_SHA,
                    chest_dimensions_u=dict(half_width=dimensions[0], height=dimensions[1], depth=dimensions[2]),
                    trajectory_t_domain=[0., 2.], sample_count_including_shared_endpoints=len(all_samples),
                    unique_sample_count=len(unique), tolerance_u=EPS,
                    interpolation='All six inputs use smoothstep u*u*(3-2*u) on four half-unit intervals through five exact saved nodes.',
                    C1_parameter_continuity='The parameter values equal the saved nodes at every join; each interval has zero endpoint first derivatives.',
                    root_entry_and_return_fixed=False, finite_samples_only=True,
                    arbitrary_body_input_domain_verified=False, contacts_checked_in_this_sweep=False,
                    dynamic_contact_tested=False, appearance_adopted=False,
                    appearance_scope='Exact D134 small visual reference approved; other generated inputs are not individually appearance-approved.',
                    formal_adoption=False, application_roundtrip='NOT_EXECUTED',
                    node_checks=node_checks, results=results,
                    witness_samples=list({round(r['t'], 12): r for r in witness}.values()),
                    complete_sample_sequence_sha256=json_digest(all_samples),
                    independent_solver_sha256=g.sha(Path(__file__)),
                    model_write_count=0, all_source_hashes_unchanged=True)
    g.save(HERE / 'data/family-sweep-independent.json', evidence)
    print(json.dumps(dict(unique_samples=len(unique), intervals=len(results),
                          passed=True, saved_nodes_match=True,
                          projection_range_u=[all_samples[0]['projection_u'], all_samples[-1]['projection_u']],
                          minimum_bottom_clearance_u=min(x['minimum_bottom_clearance_u'] for x in results)), ensure_ascii=False))


if __name__ == '__main__':
    main()
