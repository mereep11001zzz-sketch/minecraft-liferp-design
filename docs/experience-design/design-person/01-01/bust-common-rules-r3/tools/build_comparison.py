#!/usr/bin/env python3
"""Index recovered models and the exact approved small visual reference.

No model is created, fitted, or overwritten. Earlier small/middle comparison
originals remain historical references and are not active curve endpoints.
"""
from pathlib import Path
from functools import lru_cache
import copy
import json
import math
import sys

HERE = Path(__file__).resolve().parents[1]
BASE = HERE.parent
REPO = next(p for p in HERE.parents if (p / '.git').exists())
sys.path.insert(0, str(BASE / 'final-review-r1/tools'))
import final_geometry as g

EDITION = 'P01-01-BUST-COMMON-RULES-R3'
REVISION = 'APPROVED_SMALL_REFERENCE_INTEGRATION'
APPROVED_SMALL_SHA256 = '64afe9390ce329ff5173d2cb2d9ab3beea2625d9658816f80d23366de6b0d398'
ANCHOR_X = .25
INPUT_KEYS = ('edge_u', 'yaw_deg', 'pitch_deg', 'anchor_x_u',
              'top_clearance_u', 'front_inset_u')


def rel(path):
    return str(Path(path).resolve().relative_to(REPO))


def source_index():
    body = {c['id']: c for c in g.load(BASE / 'final-review-r1/data/body-cases.json')['cases']}
    source = {k: BASE / 'final-review-r1' / c['models']['measurement'] for k, c in body.items()}
    source['old-s180'] = BASE / 'final-review-r2/models/bust-s180-fixed-direction__measurement.bbmodel'
    return source


def _saved_inputs(model):
    """Read D parameters from a saved comparison original."""
    from scipy.spatial.transform import Rotation
    import numpy as np
    es = g.elems(model)
    chest, breast = es['chest'], es['breast_R']
    rc = g.rot(chest)
    center = (np.asarray(chest['from']) + chest['to']) / 2
    origin = (np.asarray(breast['origin']) - chest['origin']) @ rc + chest['origin']
    euler = Rotation.from_matrix(rc.T @ g.rot(breast)).as_euler('xyz', degrees=True)
    return dict(edge_u=float(breast['to'][0] - breast['from'][0]),
                yaw_deg=float(-euler[1]), pitch_deg=float(-euler[0]),
                anchor_x_u=float(origin[0] - center[0]),
                top_clearance_u=float(chest['to'][1] - origin[1]),
                front_inset_u=float(origin[2] - chest['from'][2]))


@lru_cache(maxsize=1)
def _active_nodes():
    record = g.load(HERE / 'data/comparison-cases.json')
    if record.get('revision') != REVISION:
        raise ValueError('Rebuild comparison index before using the updated trajectory.')
    return record['proposed_rule']['nodes']


def continuous_family(t):
    """Piecewise C1 interpolation of five saved nodes; never a fitted input."""
    t = float(t)
    if not math.isfinite(t) or not 0 <= t <= 2:
        raise ValueError('Review trajectory is defined on finite t in [0,2] only.')
    nodes = _active_nodes()
    for node in nodes:
        if t == node['t']:
            return copy.deepcopy(node['inputs'])
    interval = min(int(math.floor(t * 2)), len(nodes) - 2)
    first, second = nodes[interval], nodes[interval + 1]
    u = (t - first['t']) / (second['t'] - first['t'])
    weight = u * u * (3 - 2 * u)
    return {key: first['inputs'][key] + weight * (second['inputs'][key] - first['inputs'][key])
            for key in INPUT_KEYS}


def _reference(cid, label, path, *, source=None, role='reference-preserved', inputs=None):
    import common_audit as ca
    path = Path(path).resolve()
    source = Path(source).resolve() if source is not None else path
    model = g.load(path)
    audit = ca.audit_model(model, include_contacts=True)
    status = ('旧小さめは外観不採用' if cid.startswith('old-')
              else '共通規則を適用・外観の個別判断は未実施')
    return dict(id=cid, label=label, path=rel(path), sha256=g.sha(path),
                source=rel(source), source_sha256=g.sha(source),
                inputs=copy.deepcopy(inputs) if inputs is not None else _saved_inputs(model),
                role=role, model_reused_unchanged=True, application_status='未実施',
                formal_adoption=False, appearance_status=status, audit=audit,
                geometry_status=audit['geometry_gate']['status'],
                proposed_breadth_status=audit['proposed_broad_root_gate']['status'],
                static_contact_status=audit['contact_gate']['status'])


def main():
    paths = source_index()
    derivatives = {r.get('id'): r for r in g.load(HERE / 'data/derivative-cases.json')['rows'] if r.get('id')}
    small, middle = derivatives['R3-D134'], derivatives['R3-D011']
    small_path = REPO / small['current_path']
    if g.sha(small_path) != APPROVED_SMALL_SHA256:
        raise ValueError('Approved small bytes do not match; replacement or reconstruction is forbidden.')
    snapshots = {}
    cases = []
    for cid, label, key in [
        ('old-s180', '旧小さめ S1.80', 'old-s180'),
        ('old-s220', '旧小さめ S2.20', 'F-control-standard'),
        ('current-standard', '現行標準・原本保持', 'F-standard'),
        ('large-retained', '大きめ・既存形保持', 'F-cube-large'),
        ('large-middle-retained', '標準と大きめの中間・保持', 'F-cube-large-mid'),
    ]:
        cases.append(_reference(cid, label, paths[key]))

    small_case = _reference('small-broad-root', '承認小さめ・右案そのまま', small_path,
                            source=REPO / small['source_path'],
                            role='approved-small-visual-reference', inputs=small['inputs'])
    small_case.update(appearance_status='小さめの見た目の基準として承認',
                      visual_reference_approved=True, approved_exact_sha256=APPROVED_SMALL_SHA256,
                      approval_scope='Exact displayed small original only; not formal adoption of all cases.',
                      recovered_derivative_id='R3-D134')
    assert small_case['sha256'] == small['sha256'] == APPROVED_SMALL_SHA256
    cases.append(small_case)
    middle_case = _reference('middle-broad-root', '中間・旧S2.20の出幅を保持',
                             REPO / middle['current_path'], source=REPO / middle['source_path'],
                             role='recovered-common-rule-candidate', inputs=middle['inputs'])
    middle_case['recovered_derivative_id'] = 'R3-D011'
    cases.append(middle_case)
    for cid, label, role, params in [
        ('standard-junction', '標準・脇の接合だけ修正', 'review-candidate',
         {**g.STANDARD, 'anchor_x_u': ANCHOR_X}),
        ('large-extension', '大きめの先・出幅比較', 'boundary-probe',
         {**g.STANDARD, 'edge_u': 2.5, 'pitch_deg': 50.}),
    ]:
        cases.append(_reference(cid, label, HERE / 'models/comparison' / (cid + '__measurement.bbmodel'),
                                source=paths['F-standard'], role=role, inputs=params))

    historical_cases = []
    for cid, label in [('small-broad-root', '承認前の小さめ比較・履歴'),
                       ('middle-broad-root', '承認前の中間比較・履歴')]:
        row = _reference('preapproval-' + cid, label,
                         HERE / 'models/comparison' / (cid + '__measurement.bbmodel'),
                         source=paths['F-standard'], role='preapproval-history')
        row.update(active_endpoint=False, appearance_status='承認対象ではない・履歴として保持',
                   reason='Current comparison uses recovered D134/D011 originals instead.')
        historical_cases.append(row)

    index = {c['id']: c for c in cases}
    nodes = []
    for t, cid in [(0., 'small-broad-root'), (.5, 'middle-broad-root'), (1., 'standard-junction'),
                   (1.5, 'large-middle-retained'), (2., 'large-retained')]:
        case = index[cid]
        nodes.append(dict(t=t, case_id=cid, path=case['path'], sha256=case['sha256'],
                          inputs=copy.deepcopy(case['inputs']),
                          projection_u=case['audit']['sides']['R']['projection_u']))
    for c in cases + historical_cases:
        snapshots[c['path']] = c['sha256']
    rule = dict(kind='piecewise_smoothstep_saved_nodes', trajectory_t_domain=[0., 2.],
                nodes=nodes, parameter_keys=list(INPUT_KEYS),
                formulas=dict(u='(t-t_i)/(t_(i+1)-t_i)', w='u*u*(3-2*u)',
                              parameters='p(t)=p_i+w*(p_(i+1)-p_i)',
                              projection='P=S*cos(alpha)*cos(phi)-d; degrees converted to radians'),
                endpoint_values_exact=True, parameter_continuity='C1',
                root_entry_and_return_fixed=False, opening_deg=8.,
                meaning='Exact recovered small reference and four saved nodes; six inputs interpolate. Root entry/return vary continuously.',
                runtime_automatic_fitting=False, arbitrary_size_domain_verified=False,
                appearance_scope='Only exact D134 small original is approved as a visual reference.',
                extension_outside_trajectory='large-extension is a separately checked single input, not an extension of this interval.')
    record = dict(edition=EDITION, revision=REVISION,
                  source_ref='dafd59e0ae6ac4e33a49600fdb83ed5815727683',
                  unit='1 block = 1 m = 16 u',
                  comparison_order=['old-s180', 'old-s220', 'small-broad-root', 'middle-broad-root',
                                    'current-standard', 'large-retained'],
                  cases=cases, historical_cases=historical_cases, proposed_rule=rule,
                  approved_small_reference=dict(path=small_case['path'], sha256=APPROVED_SMALL_SHA256,
                                                source='User approval of the exact right-hand comparison',
                                                scope='small_visual_reference', formal_adoption=False),
                  model_write_count=0, originals_and_recovered_models_unchanged=True,
                  formal_adoption=False, application_roundtrip='未実施')
    assert all(g.sha(REPO / p) == sha for p, sha in snapshots.items())
    g.save(HERE / 'data/comparison-cases.json', record)
    _active_nodes.cache_clear()
    assert continuous_family(0.) == small['inputs']
    assert continuous_family(.5) == middle['inputs']
    print(json.dumps(dict(active_comparison_cases=len(cases), historical_comparison_cases=len(historical_cases),
                          trajectory_nodes=len(nodes), model_writes=0,
                          approved_small_sha256=APPROVED_SMALL_SHA256), ensure_ascii=False))


if __name__ == '__main__':
    main()
