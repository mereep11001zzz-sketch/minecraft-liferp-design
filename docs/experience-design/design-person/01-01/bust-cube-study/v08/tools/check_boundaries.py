#!/usr/bin/env python3
"""First failures on three declared straight parameter paths, not a full domain.

Each path has fixed rotation. Cuboid halfspace normals are constant and their
bounds are affine in t. Joint (X,Y,Z,t) linear programs therefore locate the
first contact/failure boundary and certify no earlier failure of the listed
constraints. This uses no parameter grid or broad sampling. Boundary probes
are validation only. Neither source models nor figures are written.
"""
from __future__ import annotations
import copy
import importlib.util
import json
import math
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
spec = importlib.util.spec_from_file_location('v08_independent', HERE / 'tools/verify_saved.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
geom = audit.geom
EPS = 1e-8
source_path = HERE.parent / 'v06/models/D-standard.bbmodel'
if audit.sha(source_path) != audit.SOURCE_SHA:
    raise AssertionError('Fixed v06 D-standard source hash mismatch')
source = audit.read(source_path)
es = {e['name']: e for e in source['elements']}
source_cube = geom.geometry(es['breast_R'])
anchor = audit.up_south_edge(source_cube, 1)[0]
chest, abdomen = geom.geometry(es['chest']), geom.geometry(es['abdomen'])
cases = {c['id']: c for c in audit.read(HERE / 'data/cases.json')['cases']}

PATHS = [
    {'id': 'fixed-anchor-shrink', 'start_id': 'D-standard-v06', 'end_id': 'D-small-fixed-anchor-fail',
     'S0': 2.8, 'dS': -.4, 'a': 8., 'b': 65., 'd0': [0., 0., 0.], 'dd': [0., 0., 0.],
     'formula': 'S=2.8-0.4t; a=8; b=65; anchor delta=(0,0,0)',
     'label_ja': '基準点を固定したまま一辺2.80→2.40u'},
    {'id': 'inward-anchor', 'start_id': 'D-standard-v06', 'end_id': 'D-inner',
     'S0': 2.8, 'dS': 0., 'a': 8., 'b': 65., 'd0': [0., 0., 0.], 'dd': [-.1, 0., 0.],
     'formula': 'S=2.8; a=8; b=65; anchor delta=(-0.1t,0,0)',
     'label_ja': '基準点だけ内へ0→0.10u'},
    {'id': 'outer-to-large-outer', 'start_id': 'D-outer', 'end_id': 'D-large-outer',
     'S0': 2.8, 'dS': .2, 'a': 14., 'b': 65., 'd0': [.1, 0., -.1], 'dd': [-.19, 0., -.08],
     'formula': 'S=2.8+0.2t; a=14; b=65; anchor delta=(0.1-0.19t,0,-0.1-0.08t)',
     'label_ja': '外寄りから大きめ補正を加算'},
]


def parameters(path, t):
    return {'edge_u': path['S0'] + path['dS'] * t, 'yaw_deg': path['a'], 'pitch_deg': path['b'],
            'anchor_delta_u': (np.asarray(path['d0']) + np.asarray(path['dd']) * t).tolist()}


def shape(path, t):
    p = parameters(path, t)
    S = p['edge_u']
    A = anchor + p['anchor_delta_u']
    e = copy.deepcopy(es['breast_R'])
    e.update(origin=A.tolist(), **{'from': (A + [0, -S, -S]).tolist(), 'to': (A + [S, 0, 0]).tolist()},
             rotation=[-path['b'], -path['a'], 0.])
    return geom.geometry(e)


def lp(objective, inequalities, bounds):
    A = np.asarray([row[0] for row in inequalities], float)
    b = np.asarray([row[1] for row in inequalities], float)
    r = linprog(np.asarray(objective, float), A_ub=A, b_ub=b, bounds=bounds, method='highs',
                options={'primal_feasibility_tolerance': 1e-9, 'dual_feasibility_tolerance': 1e-9})
    if r.status == 2:
        return None
    if not r.success:
        raise AssertionError(r.message)
    return r


def base_constraints(c0, c1):
    assert audit.near(c0['A'], c1['A'])
    db = c1['b'] - c0['b']
    rows = [(np.r_[n, -delta], float(b)) for n, b, delta in zip(c0['A'], c0['b'], db)]
    return rows, db


def add_bound(rows, axis, low, high):
    n = np.zeros(4)
    n[axis] = 1
    rows.extend([(n.copy(), float(high)), (-n, -float(low))])


BOUNDS = [(None, None), (None, None), (None, None), (0., 1.)]


def positivity_event(rows, h, const, label):
    """Earliest t with H>0 from the closure H>=0 after proving H>0 exists.

    Convexity in (position,t) means a zero-H point before a positive-H point
    admits positive-H points arbitrarily close after it. Thus the minimum t
    in the closed set gives the infimum of the strict-failure times.
    """
    r = lp(-h, rows, BOUNDS)
    if r is None:
        return {'constraint': label, 'domain_present_on_path': False, 'maximum_violation_u': None,
                'first_boundary_t': None}
    maximum = float(h @ r.x + const)
    if maximum <= EPS:
        return {'constraint': label, 'domain_present_on_path': True,
                'maximum_violation_u': max(0., maximum), 'first_boundary_t': None,
                'maximum_witness_xyzt': r.x.tolist()}
    earliest = lp([0, 0, 0, 1], rows + [(-h, const)], BOUNDS)
    assert earliest is not None
    return {'constraint': label, 'domain_present_on_path': True,
            'maximum_violation_u': maximum, 'first_boundary_t': min(1., max(0., float(earliest.x[3]))),
            'first_contact_xyzt': earliest.x.tolist(), 'maximum_witness_xyzt': r.x.tolist(),
            'failure_relation': 'strictly beyond contact, subject to recorded numeric tolerance'}


def root_boundary(c0, c1, support, axis, boundary, sign, label):
    rows, db = base_constraints(c0, c1)
    other = [i for i in range(3) if i != axis]
    for i in other:
        add_bound(rows, i, support['lo'][i], support['hi'][i])
    outside = np.zeros(4)
    outside[axis] = -sign
    rows.append((outside, -sign * float(boundary)))
    low_t, high_t = lp([0, 0, 0, 1], rows, BOUNDS), lp([0, 0, 0, -1], rows, BOUNDS)
    interval = [float(low_t.x[3]), float(high_t.x[3])] if low_t is not None else None
    facets = []
    for i, n in enumerate(c0['A']):
        if n[axis] * sign >= -1e-12:
            continue
        h = np.r_[n.copy(), -db[i]]
        h[axis] = 0
        const = -c0['b'][i] + n[axis] * boundary
        h, const = h / abs(n[axis]), const / abs(n[axis])
        facets.append(positivity_event(rows, h, const, f'{label}:facet-{i}'))
    event = min((f['first_boundary_t'] for f in facets if f['first_boundary_t'] is not None), default=None)
    return {'constraint': label, 'first_boundary_t': event,
            'support_projection_t_interval': interval, 'facets': facets,
            'N_A_rule': 'Outside the projection interval the root-direction test is N/A, never zero-gap pass.'}


def direct_vertex_events(c0, c1, name, getter):
    p0, p1 = getter(c0), getter(c1)
    all_rows = []
    for i, (q0, q1) in enumerate(zip(p0, p1)):
        for j, axis in enumerate('XYZ'):
            for boundary, inward, side in [(chest['lo'][j], 1, 'min'), (chest['hi'][j], -1, 'max')]:
                m0 = float(inward * (q0[j] - boundary))
                m1 = float(inward * (q1[j] - boundary))
                event = 0. if m0 < -EPS else m0 / (m0 - m1) if m1 < -EPS else None
                all_rows.append({'vertex_index': i, 'axis': axis, 'bound': side,
                    'margin_start_u': m0, 'margin_end_u': m1, 'first_boundary_t': event})
    event = min((r['first_boundary_t'] for r in all_rows if r['first_boundary_t'] is not None), default=None)
    return {'constraint': name, 'first_boundary_t': event, 'linear_vertex_margins': all_rows}


def back_boundary(c0, c1, support, name):
    rows, _ = base_constraints(c0, c1)
    add_bound(rows, 1, support['lo'][1], support['hi'][1])
    return positivity_event(rows, np.array([0., 0., 1., 0.]), -float(support['hi'][2]), name)


def gap_over_path(c0, c1, full):
    base, _ = base_constraints(c0, c1)
    parts = []
    for label, support in [('chest', chest), ('abdomen', abdomen)]:
        if not full and label != 'chest':
            continue
        band = list(base)
        add_bound(band, 1, support['lo'][1], support['hi'][1])
        directions = [('front', [0., 0., 1., 0.], support['lo'][2])]
        if full:
            directions += [('outside-right', [-1., 0., 0., 0.], -support['hi'][0]),
                           ('outside-left', [1., 0., 0., 0.], support['lo'][0])]
        for face, n, b in directions:
            rows = band + [(np.asarray(n), float(b))]
            r = lp([1, 0, 0, 0], rows, BOUNDS)
            event = positivity_event(rows, np.array([-1., 0., 0., 0.]), 0., f'{label}-{face}')
            parts.append({'piece': f'{label}-{face}', 'minimum_right_x_u': None if r is None else float(r.x[0]),
                          'witness_xyzt': None if r is None else r.x.tolist(), 'zero_crossing': event})
    if full:
        for name, n, b in [('above', [0., -1., 0., 0.], -chest['hi'][1]),
                           ('below', [0., 1., 0., 0.], abdomen['lo'][1])]:
            rows = base + [(np.asarray(n), float(b))]
            r = lp([1, 0, 0, 0], rows, BOUNDS)
            parts.append({'piece': name, 'minimum_right_x_u': None if r is None else float(r.x[0]),
                'witness_xyzt': None if r is None else r.x.tolist(),
                'zero_crossing': positivity_event(rows, np.array([-1., 0., 0., 0.]), 0., name)})
    minimum = min((p['minimum_right_x_u'] for p in parts if p['minimum_right_x_u'] is not None), default=None)
    return {'constraint': 'visible-center-gap' if full else 'chest-front-center-gap',
        'first_boundary_t': min((p['zero_crossing']['first_boundary_t'] for p in parts if p['zero_crossing']['first_boundary_t'] is not None), default=None),
        'minimum_center_gap_over_whole_path_u': None if minimum is None else 2 * minimum,
        'positive_on_whole_path': minimum is not None and minimum > EPS, 'convex_pieces': parts}


def probe(path, t):
    c = shape(path, t)
    edge = audit.containment(audit.up_south_edge(c, 1), chest)
    root = audit.containment(audit.south_face(c), chest)
    front = audit.directional_gap(c, chest, 2, chest['lo'][2], -1)
    side = audit.directional_gap(c, chest, 0, chest['hi'][0], 1)
    visible = geom.frontal_visible_vertices(c, [chest, abdomen])
    return {'t': t, 'parameters': parameters(path, t),
        'edge_min_margin_u': edge['minimum_margin_u'], 'south_min_margin_u': root['minimum_margin_u'],
        'front_root_gap_u': front['reported_gap_u'], 'lateral_root_gap_u': side['reported_gap_u'],
        'lateral_domain_present': side['domain_present'],
        'whole_cube_chest_back_margin_u': float(chest['hi'][2] - c['vertices'][:, 2].max()),
        'visible_center_gap_u': 2 * float(visible[:, 0].min()) if len(visible) else None}


def analyze(path):
    c0, c1 = shape(path, 0.), shape(path, 1.)
    endpoint_checks = {}
    for t, ident in [(0., path['start_id']), (1., path['end_id'])]:
        saved = audit.read(REPO / cases[ident]['path'])
        saved_g = geom.geometry(next(e for e in saved['elements'] if e['name'] == 'breast_R'))
        endpoint_checks[ident] = {'sha256': audit.sha(REPO / cases[ident]['path']),
            'world_geometry_matches_path_endpoint': audit.near(saved_g['vertices'], shape(path, t)['vertices'])}
    assert all(x['world_geometry_matches_path_endpoint'] for x in endpoint_checks.values())
    constraints = [
        direct_vertex_events(c0, c1, 'up-south-edge-containment', lambda c: audit.up_south_edge(c, 1)),
        direct_vertex_events(c0, c1, 'south-root-face-containment', audit.south_face),
        back_boundary(c0, c1, chest, 'chest-band-back'),
        back_boundary(c0, c1, abdomen, 'abdomen-band-back'),
        root_boundary(c0, c1, chest, 2, chest['lo'][2], -1, 'chest-front-root-gap'),
        root_boundary(c0, c1, chest, 0, chest['hi'][0], 1, 'chest-lateral-root-gap'),
        gap_over_path(c0, c1, False), gap_over_path(c0, c1, True),
    ]
    ordered = sorted([{'constraint': c['constraint'], 't': c['first_boundary_t'],
                       'parameters': parameters(path, c['first_boundary_t'])}
                      for c in constraints if c['first_boundary_t'] is not None], key=lambda c: c['t'])
    first_t = ordered[0]['t'] if ordered else None
    coincident = [e['constraint'] for e in ordered if abs(e['t'] - first_t) < 1e-7] if ordered else []
    probe_times = sorted(set([0., 1.] + [min(1., max(0., e['t'] + sign * 1e-6)) for e in ordered for sign in [-1, 1]]))
    validation = [probe(path, t) for t in probe_times]
    analytic = {}
    if path['id'] in ['fixed-anchor-shrink', 'inward-anchor']:
        a = math.radians(path['a'])
        x_root = anchor[0] + path['S0'] / math.cos(a) + math.tan(a) * (anchor[2] - chest['lo'][2])
        S_limit = (chest['hi'][0] - anchor[0] - math.tan(a) * (anchor[2] - chest['lo'][2])) * math.cos(a)
        analytic = {'equation': 'maxX at chest-front plane = Ax + S/cos(a) + tan(a)*(Az - chest.front)',
                    'source_outer_root_reach_x_u': float(x_root), 'source_outer_root_reach_margin_u': float(x_root - chest['hi'][0]),
                    'fixed_anchor_min_edge_before_slit_u': float(S_limit),
                    'maximum_inward_translation_before_slit_u': float(x_root - chest['hi'][0])}
    return {**path, 'endpoints': endpoint_checks, 'constraints': constraints,
        'first_failure_boundary_t': first_t, 'first_failure_constraints': coincident,
        'failure_order': ordered, 'first_boundary_parameters': None if first_t is None else parameters(path, first_t),
        'analytic_crosscheck': analytic, 'boundary_validation_probes': validation,
        'interpretation_ja': '境界値では接触。記載したtを越えると条件違反が始まる。これはこの直線経路だけの結果で、全入力域の証明ではない。'}


def main():
    rows = [analyze(p) for p in PATHS]
    result = {'edition': 'P01-01-BUST-ANCHOR-v08', 'source_sha256': audit.sha(source_path),
        'method': 'Fixed rotations, affine cuboid halfspace bounds in t; exact event formulas and 4D linear programming, without grid scans.',
        'numeric_tolerance_u': EPS, 'lp_feasibility_tolerance': 1e-9,
        'left_right': 'All paths preserve reflection symmetry; R-side event positions have mirrored L-side counterparts.',
        'paths': rows,
        'limits_ja': ['対象は明記した3本の経路のみ。未試験の他の基準点・角度経路や全パラメータ領域には一般化しない。',
                     '外観は別判定。正の胴方向離隔、先端下の張り出し、棚の見え方をこの境界検査で合格にしない。',
                     '側面支持領域が消えた後はN/A。数値0の側面接続合格に読み替えない。']}
    (HERE / 'data/failure-boundaries.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, default=lambda x: x.item()) + '\n')
    print(json.dumps([{'id': r['id'], 'first_t': r['first_failure_boundary_t'],
                       'first': r['first_failure_constraints'], 'parameters': r['first_boundary_parameters']} for r in rows], ensure_ascii=False))


if __name__ == '__main__':
    main()
