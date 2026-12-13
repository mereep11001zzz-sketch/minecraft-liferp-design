#!/usr/bin/env python3
"""Independent saved-file checks for the approved-reference pose update.

Reconstructs rotation matrices and clipped cube vertices without calling the
authoring or common-audit modules.  Static-contact evidence is retained only
when the associated saved model hash matches.  No source/model is written.
"""
from pathlib import Path
import hashlib
import itertools
import json
import numpy as np

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
EPS = 1e-8


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rotation(values):
    x, y, z = np.radians(values)
    cx, cy, cz = np.cos([x, y, z])
    sx, sy, sz = np.sin([x, y, z])
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @
            np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @
            np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def raw(element):
    return np.asarray(list(itertools.product(*zip(element['from'], element['to']))))


def vertices(element):
    origin = np.asarray(element['origin'])
    return (raw(element) - origin) @ rotation(element.get('rotation', [0, 0, 0])).T + origin


def elements(model):
    return {e['name']: e for e in model['elements']}


def local_vertices(model, name):
    es = elements(model)
    chest = es['chest']
    return ((vertices(es[name]) - vertices(chest).mean(axis=0)) @
            rotation(chest.get('rotation', [0, 0, 0])))


def clipped_back(v, z):
    points = [p for p in v if p[2] >= z - 1e-12]
    for i in range(8):
        for bit in (1, 2, 4):
            j = i ^ bit
            if j > i and (v[i, 2] - z) * (v[j, 2] - z) < 0:
                points.append(v[i] + (v[j] - v[i]) * ((z - v[i, 2]) / (v[j, 2] - v[i, 2])))
    return np.asarray(points)


def main():
    data_path = HERE / 'data/pose-coverage.json'
    data = read(data_path)
    derivatives = read(HERE / 'data/derivative-cases.json')
    integration = data['approved_reference_integration']
    issues, source_records, derivative_records, rows = [], [], [], []
    for row in derivatives['rows']:
        path = REPO / row['source_path']
        ok = sha(path) == row['source_sha256']
        source_records.append(dict(path=row['source_path'], sha256=sha(path), match=ok))
        if not ok:
            issues.append('source hash mismatch: ' + row['source_path'])
        if row.get('id', '').startswith('R3-D'):
            path = REPO / row['current_path']
            ok = sha(path) == row['sha256']
            derivative_records.append(dict(id=row['id'], path=row['current_path'], sha256=sha(path), match=ok))
            if not ok:
                issues.append('derivative hash mismatch: ' + row['current_path'])
    no_faces = lambda e: {k: v for k, v in e.items() if k != 'faces'}
    for record in data['poses']:
        model_path = REPO / record['model_path']
        model = read(model_path)
        source = read(REPO / record['source_pose_path'])
        body = read(REPO / record['current_body_path'])
        es, ss, bs = elements(model), elements(source), elements(body)
        chsize = np.asarray(es['chest']['to']) - es['chest']['from']
        lo, hi = -chsize / 2, chsize / 2
        non_bust_changed = [n for n in ss if not n.startswith('breast_') and no_faces(es[n]) != no_faces(ss[n])]
        uv_changed = [n for n in ss if not n.startswith('breast_') and es[n]['faces'] != ss[n]['faces']]
        checks = dict(saved_model_hash_matches=sha(model_path) == record['model_sha256'],
                      source_pose_hash_matches=sha(REPO / record['source_pose_path']) == record['source_pose_sha256'],
                      body_hash_matches=sha(REPO / record['current_body_path']) == record['current_body_sha256'],
                      non_bust_geometry_unchanged=not non_bust_changed,
                      all_face_uvs_match_current_saved_body=all(es[n]['faces'] == bs[n]['faces'] for n in es),
                      all_embedded_images_match_current_saved_body=model['textures'] == body['textures'],
                      no_group_transforms=not model.get('groups'),
                      only_two_named_breast_cubes=sum(n.startswith('breast_') for n in es) == 2)
        sides, local_error = {}, 0.0
        for side in ('R', 'L'):
            name = 'breast_' + side
            e = es[name]
            dims = np.asarray(e['to']) - e['from']
            v, reference = local_vertices(model, name), local_vertices(body, name)
            local_error = max(local_error, float(np.abs(v - reference).max()))
            backing = clipped_back(v, lo[2])
            coords = raw(e)
            root = v[abs(coords[:, 2] - e['to'][2]) < 1e-10]
            down = v[abs(coords[:, 1] - e['from'][1]) < 1e-10]
            margins = dict(bottom=float(v[:, 1].min() - lo[1]), top=float(hi[1] - v[:, 1].max()),
                           rear=float(hi[2] - v[:, 2].max()),
                           backing_flank=float(hi[0] - np.abs(backing[:, 0]).max()))
            contained = lambda p: bool((p >= lo - EPS).all() and (p <= hi + EPS).all())
            side_checks = dict(true_cube=np.ptp(dims) < EPS and dims.min() > EPS and e.get('type', 'cube') == 'cube',
                               no_shape_modifiers=e.get('inflate', 0) == 0 and not e.get('rescale', False) and
                               e.get('stretch', [1, 1, 1]) == [1, 1, 1],
                               no_below_above_rear_or_buried_flank_protrusion=min(margins.values()) >= -EPS,
                               south_face_contained=contained(root), down_face_contained=contained(down))
            sides[side] = dict(edge_u=float(dims[0]), projection_u=float(lo[2] - v[:, 2].min()),
                               clearance_u=margins, checks={k: bool(v) for k, v in side_checks.items()})
            checks.update({side + ':' + k: bool(value) for k, value in side_checks.items()})
        reflected = local_vertices(model, 'breast_R') * np.array([-1, 1, 1])
        left = local_vertices(model, 'breast_L')
        distance = np.linalg.norm(reflected[:, None, :] - left[None, :, :], axis=2)
        mirror_error = max(float(distance.min(0).max()), float(distance.min(1).max()))
        checks.update(same_saved_two_cubes_in_chest_frame=local_error < EPS, mirrored_cubes=mirror_error < EPS)
        contact = record['common_audit']['contact_gate']
        expected_diagnostic = record['id'] == 'pose-F-thorax-low-cube-large-braced'
        checks['contact_outcome_is_pass_or_explicit_retained_failure'] = (
            (not expected_diagnostic and contact['pass'] is True and record['allowed']) or
            (expected_diagnostic and contact['pass'] is False and not record['allowed']))
        failures = [k for k, value in checks.items() if not value]
        if failures:
            issues.append(dict(id=record['id'], failures=failures))
        rows.append(dict(id=record['id'], model_path=record['model_path'], model_sha256=sha(model_path),
                         reference_body_path=record['current_body_path'], checks=checks, sides=sides,
                         maximum_chest_local_vertex_error_u=local_error, mirror_error_u=mirror_error,
                         non_bust_geometry_changes=non_bust_changed, non_bust_face_uv_changes=uv_changed,
                         recorded_static_contact_status=contact['status'], retained_diagnostic=expected_diagnostic,
                         pass_=not failures))
    history = []
    active_paths = {r['model_path'] for r in data['poses']}
    for row in integration['previous_pose_models']:
        ok = sha(REPO / row['path']) == row['sha256'] and row['path'] not in active_paths
        history.append({**row, 'unchanged_and_not_active': ok})
        if not ok:
            issues.append('history changed or active: ' + row['path'])
    result = dict(edition='P01-01-BUST-COMMON-RULES-R3', revision_label_ja='R3 承認基準反映版',
                  audit_type='independent rotation / halfspace / preserved-file verification',
                  pose_coverage_sha256=sha(data_path), original_source_count=len(source_records),
                  unchanged_derivative_count=len(derivative_records), active_family_count=data['family_count'],
                  active_pose_count=len(rows), approved_measurement_reference_id='R3-D134',
                  approved_reference_sha256=integration['approved_measurement_reference_sha256'],
                  updated_pose_count=12, newly_created_pose_files=integration['newly_created_pose_count'],
                  exact_derivative_pose_reuses=integration['reused_exact_pose_count'],
                  unchanged_other_pose_rows=60, new_count=data['new_posture_count'],
                  reused_count=data['reused_posture_count'], numeric_pass_count=data['passed_count'],
                  retained_static_failure_count=data['failure_count'],
                  contact_scope='Changed twelve rows were recomputed by exact static SAT/convex intersection in the update; unchanged sixty retain evidence only with matching saved hashes. This independent audit checks saved transforms/containment, not a second contact implementation.',
                  all_original_source_hashes_preserved=all(r['match'] for r in source_records),
                  all_150_derivative_hashes_preserved=all(r['match'] for r in derivative_records),
                  source_records=source_records, derivative_records=derivative_records,
                  poses=rows, preapproval_history=history, formal_adoption=False,
                  application_roundtrip='NOT_EXECUTED', dynamic_contact_tested=False,
                  finite_static_scope_only=True, sources_or_models_written=False,
                  issues=issues, pass_=not issues)
    result['pass'] = not issues
    (HERE / 'data/approved-reference-independent-audit.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    print(json.dumps({k: result[k] for k in ['active_pose_count', 'newly_created_pose_files',
                                           'exact_derivative_pose_reuses', 'numeric_pass_count',
                                           'retained_static_failure_count', 'issues', 'pass_']}, ensure_ascii=False))
    if issues:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
