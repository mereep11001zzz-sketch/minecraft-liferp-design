#!/usr/bin/env python3
"""Targeted six-pose coverage of current comparison and thin/Lean originals.

Only the two saved D cubes are rigidly transported into immutable source poses.
No arm, body, or support-foot adjustment is made to obtain a pass.  Matching
current R3 posture derivatives are reused.  Failed static examples are saved as
diagnostics and are never counted as allowed candidates.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import copy
import json
import math
import os
from pathlib import Path
import sys

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parents[1]
BASE = HERE.parent
REPO = next(p for p in HERE.parents if (p / '.git').exists())
R1, R2 = BASE / 'final-review-r1', BASE / 'final-review-r2'
sys.path.insert(0, str(R1 / 'tools'))
import final_geometry as g
import build_postures as p1
import uv_audit as uv
import render_final as renderer
import common_audit as ca
from build_derivatives import extract_inputs, apply_inputs

EDITION = 'P01-01-BUST-COMMON-RULES-R3'
KEYS = ['natural', 'upright', 'forward', 'imposing', 'weight_shift', 'braced']
NAMES = dict(natural='自然立ち', upright='直立', forward='前かがみ',
             imposing='胸張り', weight_shift='片足支持', braced='身構え')
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'


def rel(path):
    return str(Path(path).resolve().relative_to(REPO))


def _geometry_equal(one, two):
    a, b = g.elems(one), g.elems(two)
    if set(a) != set(b):
        return False
    return all(np.allclose(g.points(a[n]), g.points(b[n]), atol=1e-8, rtol=0)
               for n in a)


def _body_index(derivatives):
    original = {c['id']: c for c in g.load(R1 / 'data/body-cases.json')['cases']}
    by_source = {r['source_path']: r for r in derivatives['rows']}
    result = {}
    for key, row in original.items():
        source = rel(R1 / row['models']['measurement'])
        current = by_source.get(source, {})
        result[key] = dict(source_path=source,
                           current_path=current.get('current_path', source),
                           derivative_record=current)
    return result, by_source


def _families(body_index):
    comparison = {r['id']: r for r in g.load(HERE / 'data/comparison-cases.json')['cases']}
    out = []
    for cid in ['small-broad-root', 'middle-broad-root', 'standard-junction',
                'large-retained', 'large-extension']:
        row = comparison[cid]
        current = row['path']
        # The derivative and comparison junction shapes match.  Using the
        # body derivative retains its UV mapping and permits exact reuse of
        # already-written current R3 standard poses.
        if cid == 'standard-junction':
            candidate = body_index['F-standard']['current_path']
            if _geometry_equal(g.load(REPO / candidate), g.load(REPO / current)):
                current = candidate
        out.append(dict(id=cid, label_ja=row['label'], body_kind='standard',
                        current_body_path=current, comparison_path=row['path'],
                        source_case_id='F-standard'))
    for kind, prefix, label in [('lean', 'F-lean-cube-', 'Lean'),
                                 ('thin', 'F-thorax-low-cube-', '薄い胸郭')]:
        for size, size_label in [('small', '小さめ'), ('middle', '中間'), ('large', '大きめ')]:
            cid = prefix + size
            out.append(dict(id=cid, label_ja=label + ' / ' + size_label,
                            body_kind=kind, current_body_path=body_index[cid]['current_path'],
                            source_case_id=cid,
                            measurement_revision=body_index[cid]['derivative_record'].get('decision', 'RETAINED')))
    return out


def _source_poses():
    rows = g.load(R1 / 'data/postures.json')['poses']
    result = {
        'standard': {r['posture_key']: r for r in rows
                     if r['sex'] == 'F' and r['source_body_case'] == 'F-standard'},
        'lean': {r['posture_key']: r for r in rows
                 if r['sex'] == 'F' and r['source_body_case'] == 'F-lean'},
        'thin': {r['posture_key']: r for r in g.load(R2 / 'data/posture-cases.json')['poses']
                 if r['body_case'] == 'bust-thin-s280-explicit-opening0p5'},
    }
    for kind in result:
        assert set(result[kind]) == set(KEYS), (kind, list(result[kind]))
    return result


def build():
    derivatives = g.load(HERE / 'data/derivative-cases.json')
    body_index, by_source = _body_index(derivatives)
    families, source_poses = _families(body_index), _source_poses()
    rows, snapshots = [], {}
    for family in families:
        body_path = REPO / family['current_body_path']
        body = g.load(body_path)
        family['current_body_sha256'] = g.sha(body_path)
        family['inputs'] = extract_inputs(body)
        family['pose_ids'] = []
        snapshots[rel(body_path)] = g.sha(body_path)
        for key in KEYS:
            source_record = source_poses[family['body_kind']][key]
            source_path = REPO / source_record['model_path']
            source = g.load(source_path)
            snapshots[rel(source_path)] = g.sha(source_path)
            expected = p1.replace_bust_in_pose(source, body)
            pose_id = 'pose-' + family['id'] + '-' + key
            existing = by_source.get(rel(source_path), {}).get('current_path')
            reusable = None
            if existing:
                candidate = g.load(REPO / existing)
                if _geometry_equal(candidate, expected):
                    audit = p1.audit_pose(candidate, source, body, source_record)
                    if not any('faces do not match' in e for e in audit['errors']):
                        reusable = REPO / existing
            if reusable:
                model, destination = g.load(reusable), reusable
                mode = 'REUSED_CURRENT_R3_OR_PRESERVED_POSE'
            else:
                model = expected
                model['name'] = 'LifeRP ' + EDITION + ' ' + pose_id
                model['model_identifier'] = 'liferp_r3_' + pose_id.replace('-', '_')
                mode = 'NEW_TWO_CUBE_TRANSPORT_ONLY'
            pose_audit = p1.audit_pose(model, source, body, source_record)
            common = ca.audit_model(model, include_contacts=True)
            allowed = (pose_audit['status'] == 'PASS' and
                       common['geometry_gate']['pass'] is True and
                       common['proposed_broad_root_gate']['pass'] is True and
                       common['contact_gate']['pass'] is True)
            if not reusable:
                destination = HERE / ('models/postures' if allowed else 'diagnostics/postures') / (pose_id + '.bbmodel')
                g.save(destination, model)
            uv_result = uv.audit_model(destination)
            if not uv_result['pass']:
                raise AssertionError((pose_id, uv_result['issues']))
            no_faces = lambda e: {k: v for k, v in e.items() if k != 'faces'}
            preserved = all(no_faces(g.elems(model)[n]) == no_faces(e)
                            for n, e in g.elems(source).items() if not n.startswith('breast_'))
            if not preserved:
                raise AssertionError('Unexpected non-bust geometry change: ' + pose_id)
            row = dict(id=pose_id, family_id=family['id'], family_label_ja=family['label_ja'],
                       body_kind=family['body_kind'], posture_key=key, posture_label_ja=NAMES[key],
                       current_body_path=rel(body_path), current_body_sha256=g.sha(body_path),
                       chest_inputs=family['inputs'], source_pose_path=rel(source_path),
                       source_pose_sha256=g.sha(source_path), source_pose_id=source_record['id'],
                       model_path=rel(destination), model_sha256=g.sha(destination), mode=mode,
                       allowed=allowed, status='NUMERIC_PASS_REVIEW_REQUIRED' if allowed else 'STATIC_FAILURE_DIAGNOSTIC',
                       non_bust_geometry_exactly_preserved=preserved,
                       non_bust_face_uv_changes=pose_audit['nonbreast_uv_face_changes'],
                       source_standard_braced_arm_extra_2deg_inherited=family['body_kind'] == 'standard' and key == 'braced',
                       no_new_arm_adjustment=True, pose_audit=pose_audit, common_audit=common,
                       UV_pass=True, appearance_status='REVIEW_REQUIRED',
                       application_roundtrip='NOT_EXECUTED', formal_adoption=False)
            rows.append(row); family['pose_ids'].append(pose_id)
            print(pose_id, row['status'], mode, flush=True)
        family['pass_count'] = sum(r['allowed'] for r in rows if r['family_id'] == family['id'])
        family['failure_count'] = 6 - family['pass_count']
    for path, digest in snapshots.items():
        if g.sha(REPO / path) != digest:
            raise AssertionError('Source changed: ' + path)
    result = dict(edition=EDITION, source_ref='dafd59e0ae6ac4e33a49600fdb83ed5815727683',
                  scope='Eleven explicitly selected body/bust families, six existing static pose shapes each. Not a complete size/body/age/pose Cartesian domain.',
                  families=families, poses=rows, family_count=len(families), posture_count=len(rows),
                  new_posture_count=sum(r['mode'].startswith('NEW_') for r in rows),
                  reused_posture_count=sum(r['mode'].startswith('REUSED_') for r in rows),
                  passed_count=sum(r['allowed'] for r in rows),
                  failure_count=sum(not r['allowed'] for r in rows),
                  new_candidate_count=sum(r['mode'].startswith('NEW_') and r['allowed'] for r in rows),
                  new_diagnostic_count=sum(r['mode'].startswith('NEW_') and not r['allowed'] for r in rows),
                  all_source_hashes_preserved=True, all_non_bust_geometry_preserved=True,
                  formal_adoption=False, application_roundtrip='NOT_EXECUTED',
                  physical_center_of_mass_tested=False, dynamic_contact_tested=False,
                  implicit_arm_adjustments=False, figures=[])
    g.save(HERE / 'data/pose-coverage.json', result)
    return result


def build_approved_reference_families():
    """Update only the two comparison families after the D134 appearance review.

    The previous twelve pose files remain immutable history.  Exact derivative
    poses are reused; only missing shapes receive an approved-reference suffix.
    This is deliberately separate from ``build()`` so unrelated coverage and
    the retained thin-large failure are never regenerated during this update.
    """
    data = g.load(HERE / 'data/pose-coverage.json')
    derivatives = g.load(HERE / 'data/derivative-cases.json')
    derivative_index = {r.get('id'): r for r in derivatives['rows'] if r.get('id')}
    comparison = {r['id']: r for r in g.load(HERE / 'data/comparison-cases.json')['cases']}
    targets = {'small-broad-root': 'R3-D134', 'middle-broad-root': 'R3-D011'}
    if data.get('approved_reference_integration'):
        # A repeated render/review invocation must not turn the current files
        # into their own history or rewrite completed original/derived files.
        for family_id, reference_id in targets.items():
            family = next(f for f in data['families'] if f['id'] == family_id)
            reference = derivative_index[reference_id]
            assert family['current_body_path'] == reference['current_path']
            assert family['current_body_sha256'] == g.sha(REPO / reference['current_path'])
            assert _geometry_equal(g.load(REPO / reference['current_path']),
                                   g.load(REPO / comparison[family_id]['path']))
        assert all(g.sha(REPO / r['model_path']) == r['model_sha256'] for r in data['poses'])
        return data
    before_rows = {r['id']: copy.deepcopy(r) for r in data['poses']}
    before_families = {f['id']: copy.deepcopy(f) for f in data['families']}
    immutable = {r['source_path']: r['source_sha256'] for r in derivatives['rows']}
    immutable.update({r['current_path']: r['sha256'] for r in derivatives['rows']
                      if r.get('id', '').startswith('R3-D')})
    for path, digest in immutable.items():
        assert g.sha(REPO / path) == digest, ('source mismatch before update', path)
    source_poses = _source_poses()['standard']
    reusable_paths = sorted({r['current_path'] for r in derivatives['rows']
                             if r.get('current_path') and 'posture' in r['current_path']})
    reusable_models = [(path, g.load(REPO / path)) for path in reusable_paths]
    changed_rows, new_paths, reused_paths, previous_models = {}, [], [], []
    for family_id, reference_id in targets.items():
        reference = derivative_index[reference_id]
        body_path = REPO / reference['current_path']
        body = g.load(body_path)
        c = comparison[family_id]
        assert _geometry_equal(body, g.load(REPO / c['path'])), (
            'Comparison update must be complete before pose integration', family_id)
        family = next(f for f in data['families'] if f['id'] == family_id)
        family.update(label_ja=c['label'], current_body_path=rel(body_path),
                      current_body_sha256=g.sha(body_path), comparison_path=c['path'],
                      inputs=extract_inputs(body), reference_derivative_id=reference_id,
                      revision_label_ja='R3 承認基準反映版',
                      measurement_appearance_approved=reference_id == 'R3-D134',
                      pose_appearance_approved=False, formal_adoption=False)
        for key in KEYS:
            pose_id = 'pose-' + family_id + '-' + key
            old = before_rows[pose_id]
            source_record = source_poses[key]
            source_path = REPO / source_record['model_path']
            source = g.load(source_path)
            expected = p1.replace_bust_in_pose(source, body)
            reusable = None
            for path, candidate in reusable_models:
                if _geometry_equal(candidate, expected):
                    pa = p1.audit_pose(candidate, source, body, source_record)
                    if pa['status'] == 'PASS':
                        reusable = (path, candidate)
                        break
            if reusable:
                destination = REPO / reusable[0]
                model = reusable[1]
                mode = 'REUSED_CURRENT_R3_OR_PRESERVED_POSE'
                reused_paths.append(rel(destination))
            else:
                model = expected
                model['name'] = 'LifeRP R3 approved reference ' + pose_id
                model['model_identifier'] = 'liferp_r3_approved_' + pose_id.replace('-', '_')
                mode = 'NEW_TWO_CUBE_TRANSPORT_ONLY_APPROVED_REFERENCE'
            pose_audit = p1.audit_pose(model, source, body, source_record)
            common = ca.audit_model(model, include_contacts=True)
            allowed = (pose_audit['status'] == 'PASS' and
                       common['geometry_gate']['pass'] is True and
                       common['proposed_broad_root_gate']['pass'] is True and
                       common['contact_gate']['pass'] is True)
            if not reusable:
                destination = HERE / ('models/postures' if allowed else 'diagnostics/postures') / (
                    pose_id + '-approved-reference.bbmodel')
                g.save(destination, model)
                new_paths.append(rel(destination))
            uv_result = uv.audit_model(destination)
            assert uv_result['pass'], (pose_id, uv_result['issues'])
            no_faces = lambda element: {k: v for k, v in element.items() if k != 'faces'}
            non_bust_exact = all(no_faces(g.elems(model)[n]) == no_faces(e)
                                 for n, e in g.elems(source).items() if not n.startswith('breast_'))
            assert non_bust_exact, ('Unexpected non-bust element change', pose_id)
            assert allowed, ('Approved reference static pose failed', pose_id,
                             pose_audit['errors'], common['contact_gate'])
            row = dict(id=pose_id, family_id=family_id, family_label_ja=family['label_ja'],
                       body_kind='standard', posture_key=key, posture_label_ja=NAMES[key],
                       current_body_path=rel(body_path), current_body_sha256=g.sha(body_path),
                       chest_inputs=family['inputs'], source_pose_path=rel(source_path),
                       source_pose_sha256=g.sha(source_path), source_pose_id=source_record['id'],
                       model_path=rel(destination), model_sha256=g.sha(destination), mode=mode,
                       allowed=allowed, status='NUMERIC_PASS_REVIEW_REQUIRED',
                       non_bust_geometry_exactly_preserved=True,
                       non_bust_face_uv_changes=pose_audit['nonbreast_uv_face_changes'],
                       non_bust_element_dictionaries_exact=not pose_audit['nonbreast_uv_face_changes'],
                       uv_mapping_contract='Use the exact current measured body face UVs and embedded images; preserve all source pose geometry excluding faces.',
                       all_face_mappings_match_current_body=pose_audit['all_faces_match_current_body'],
                       all_embedded_images_match_current_body=model['textures'] == body['textures'],
                       source_standard_braced_arm_extra_2deg_inherited=key == 'braced',
                       no_new_arm_adjustment=True, pose_audit=pose_audit, common_audit=common,
                       UV_pass=True, appearance_status='REVIEW_REQUIRED',
                       application_roundtrip='NOT_EXECUTED', formal_adoption=False,
                       reference_derivative_id=reference_id,
                       previous_model_path=old['model_path'], previous_model_sha256=old['model_sha256'],
                       revision_label_ja='R3 承認基準反映版')
            changed_rows[pose_id] = row
            previous_models.append(dict(pose_id=pose_id, family_id=family_id,
                                         path=old['model_path'], sha256=old['model_sha256'],
                                         status='PREAPPROVAL_HISTORY_ONLY',
                                         current_path=row['model_path'], current_sha256=row['model_sha256']))
            print(pose_id, row['status'], mode, flush=True)
        family.update(pass_count=6, failure_count=0)
    data['poses'] = [changed_rows.get(r['id'], r) for r in data['poses']]
    unaffected = [r for r in data['poses'] if r['family_id'] not in targets]
    assert len(unaffected) == 60 and all(r == before_rows[r['id']] for r in unaffected)
    assert all(f == before_families[f['id']] for f in data['families'] if f['id'] not in targets)
    for path, digest in immutable.items():
        assert g.sha(REPO / path) == digest, ('Source changed', path)
    for item in previous_models:
        assert g.sha(REPO / item['path']) == item['sha256'], ('History changed', item['path'])
    integration = dict(revision_label_ja='R3 承認基準反映版',
                       approved_measurement_reference_id='R3-D134',
                       approved_measurement_reference_path=derivative_index['R3-D134']['current_path'],
                       approved_measurement_reference_sha256=derivative_index['R3-D134']['sha256'],
                       affected_family_ids=list(targets), affected_pose_count=12,
                       unaffected_family_count=10, unaffected_pose_count=60,
                       newly_created_pose_count=len(new_paths), new_pose_paths=new_paths,
                       reused_exact_pose_count=len(reused_paths), reused_pose_paths=reused_paths,
                       previous_pose_models=previous_models, source_original_count=351,
                       unchanged_derivative_count=150, all_original_and_derivative_hashes_preserved=True,
                       non_bust_pose_geometry_scope='All 27 elements excluding faces; exact source dictionaries remain unchanged on disk.',
                       affected_pose_uv_changes={pid: row['non_bust_face_uv_changes']
                                                for pid, row in changed_rows.items()},
                       uv_mapping_contract='Transport each current saved body atlas and all its face mappings together; no newly remapped or generated atlas.',
                       appearance_approval_scope='D134 measurement appearance only; posed appearances remain review required',
                       formal_adoption=False, application_roundtrip='NOT_EXECUTED')
    data.update(revision_label_ja='R3 承認基準反映版', approved_reference_integration=integration,
                family_count=len(data['families']), posture_count=len(data['poses']),
                new_posture_count=sum(r['mode'].startswith('NEW_') for r in data['poses']),
                reused_posture_count=sum(r['mode'].startswith('REUSED_') for r in data['poses']),
                passed_count=sum(r['allowed'] for r in data['poses']),
                failure_count=sum(not r['allowed'] for r in data['poses']),
                new_candidate_count=sum(r['mode'].startswith('NEW_') and r['allowed'] for r in data['poses']),
                new_diagnostic_count=sum(r['mode'].startswith('NEW_') and not r['allowed'] for r in data['poses']))
    assert data['family_count'] == 12 and data['posture_count'] == 72
    assert data['passed_count'] == 71 and data['failure_count'] == 1
    g.save(HERE / 'data/pose-coverage.json', data)
    g.save(HERE / 'data/approved-pose-integration-audit.json', integration)
    return data


def build_thin_large_alternative(data):
    """One explicit all-pose input after the previously missing failure.

    The original input and its five passing/one failing poses remain in the
    coverage table.  The alternative is a different recorded body input for
    measurement, T, seat and every one of the six static poses.
    """
    if data.get('thin_large_position_alternative'):
        return data
    before = next(r for r in data['poses'] if r['id'] == 'pose-F-thorax-low-cube-large-braced')
    original_body_path = REPO / before['current_body_path']
    original_body = g.load(original_body_path)
    source_braced = g.load(REPO / before['source_pose_path'])
    original_inputs = extract_inputs(original_body)

    def trial(anchor):
        inputs = {**original_inputs, 'anchor_x_u': float(anchor)}
        body = apply_inputs(original_body, inputs)
        model = p1.replace_bust_in_pose(source_braced, body)
        audit = ca.audit_model(model, include_contacts=True)
        contact = audit['contact_gate']
        outside = contact['external_intersections']
        arm_pairs = [r for r in contact['positive_volume_intersections']
                     if any(n.startswith('arm_') for n in r['parts'])]
        return dict(anchor_x_u=float(anchor), geometry_pass=audit['geometry_gate']['pass'],
                    breadth_pass=audit['proposed_broad_root_gate']['pass'],
                    contact_pass=contact['pass'],
                    exterior_intersection_max_u=max((r['outside_chest_u'] for r in outside), default=0.0),
                    arm_intersection_max_signed_chest_plane_distance_u=max(
                        (r['maximum_signed_chest_plane_distance_u'] for r in arm_pairs), default=None),
                    external_intersections=[{k: v for k, v in r.items() if k != 'vertices_u'} for r in outside])

    grid = [trial(a) for a in [.28, .26, .24, .22, .20, .18, .15, .10, .05]]
    assert all(r['geometry_pass'] and r['breadth_pass'] for r in grid)
    assert all(not r['contact_pass'] for r in grid[:3]) and all(r['contact_pass'] for r in grid[3:])
    low, high, bisected = .22, .24, []
    for _ in range(18):
        middle = (low + high) * .5
        result = trial(middle); bisected.append(result)
        if result['contact_pass']:
            low = middle
        else:
            high = middle
    chosen = .22
    params = {**original_inputs, 'anchor_x_u': chosen}
    source_case = next(c for c in g.load(R1 / 'data/body-cases.json')['cases']
                       if c['id'] == 'F-thorax-low-cube-large')
    bodies = []
    measurement = None
    for pose in ['measurement', 'T', 'seat']:
        source_path = R1 / source_case['models'][pose]
        source = g.load(source_path)
        model = apply_inputs(source, params)
        model['name'] = 'LifeRP ' + EDITION + ' thin large explicit a0.22 ' + pose
        model['model_identifier'] = 'liferp_r3_thin_large_a022_' + pose.lower()
        destination = HERE / 'models/postures' / ('body-thin-large-position-alternative__' + pose + '.bbmodel')
        audit = ca.audit_model(model, include_contacts=True)
        allowed = (audit['geometry_gate']['pass'] is True and
                   audit['proposed_broad_root_gate']['pass'] is True and
                   audit['contact_gate']['pass'] is True)
        assert allowed, (pose, audit['contact_gate'])
        assert all(g.elems(model)[n] == e for n, e in g.elems(source).items() if not n.startswith('breast_'))
        g.save(destination, model)
        uv_result = uv.audit_model(destination)
        assert uv_result['pass'], uv_result['issues']
        bodies.append(dict(mode=pose, path=rel(destination), sha256=g.sha(destination),
                           source_path=rel(source_path), source_sha256=g.sha(source_path),
                           inputs=params, changed_input_only='anchor_x_u',
                           non_bust_elements_exactly_preserved=True, UV_pass=True,
                           UV_and_embedded_images_unchanged=True, audit=audit,
                           application_roundtrip='NOT_EXECUTED', formal_adoption=False))
        if pose == 'measurement':
            measurement = (destination, model)
    assert measurement is not None
    body_path, body = measurement
    family = dict(id='thin-large-position-alternative', label_ja='薄い胸郭 / 大きめ・基準角a=0.22u',
                  body_kind='thin', current_body_path=rel(body_path), current_body_sha256=g.sha(body_path),
                  source_case_id='F-thorax-low-cube-large', inputs=params, pose_ids=[],
                  changed_input_only='anchor_x_u', original_anchor_x_u=original_inputs['anchor_x_u'],
                  same_input_for_every_pose=True, implicit_pose_fitting=False)
    sources = _source_poses()['thin']
    for key in KEYS:
        reference = sources[key]
        source_path = REPO / reference['model_path']
        source = g.load(source_path)
        model = p1.replace_bust_in_pose(source, body)
        pose_id = 'pose-thin-large-position-alternative-' + key
        model['name'] = 'LifeRP ' + EDITION + ' ' + pose_id
        model['model_identifier'] = 'liferp_r3_' + pose_id.replace('-', '_')
        pose_audit = p1.audit_pose(model, source, body, reference)
        common = ca.audit_model(model, include_contacts=True)
        allowed = (pose_audit['status'] == 'PASS' and common['geometry_gate']['pass'] is True and
                   common['proposed_broad_root_gate']['pass'] is True and common['contact_gate']['pass'] is True)
        assert allowed, (key, pose_audit['errors'], common['contact_gate'])
        destination = HERE / 'models/postures' / (pose_id + '.bbmodel')
        g.save(destination, model)
        uv_result = uv.audit_model(destination)
        assert uv_result['pass'], uv_result['issues']
        row = dict(id=pose_id, family_id=family['id'], family_label_ja=family['label_ja'],
                   body_kind='thin', posture_key=key, posture_label_ja=NAMES[key],
                   current_body_path=rel(body_path), current_body_sha256=g.sha(body_path),
                   chest_inputs=params, source_pose_path=rel(source_path), source_pose_sha256=g.sha(source_path),
                   source_pose_id=reference['id'], model_path=rel(destination), model_sha256=g.sha(destination),
                   mode='NEW_TWO_CUBE_TRANSPORT_ONLY', allowed=True, status='NUMERIC_PASS_REVIEW_REQUIRED',
                   non_bust_geometry_exactly_preserved=True, non_bust_face_uv_changes=pose_audit['nonbreast_uv_face_changes'],
                   source_standard_braced_arm_extra_2deg_inherited=False, no_new_arm_adjustment=True,
                   pose_audit=pose_audit, common_audit=common, UV_pass=True,
                   appearance_status='REVIEW_REQUIRED', application_roundtrip='NOT_EXECUTED', formal_adoption=False,
                   explicit_position_alternative=True, changed_input_only='anchor_x_u', same_input_for_every_pose=True)
        data['poses'].append(row); family['pose_ids'].append(pose_id)
    family.update(pass_count=6, failure_count=0)
    data['families'].append(family)
    data['thin_large_position_alternative'] = dict(
        original_inputs=original_inputs, new_inputs=params, changed_input_only='anchor_x_u',
        original_braced_diagnostic=before['model_path'], original_braced_sha256=before['model_sha256'],
        original_five_passing_poses_and_failure_retained=True, original_body_exports_not_overwritten=True,
        grid_trials=grid, bisection_trials=bisected,
        observed_transition_bracket_u=[low, high],
        bracket_scope='Finite braced-pose tests on this exact source pose, not a proof of a global monotone or all-body domain.',
        chosen_anchor_x_u=chosen, parameter_margin_from_observed_transition_u=low - chosen,
        choice_reason='Largest passing value on the declared 0.02u grid, at least 0.01u inside the observed passing boundary.',
        chosen_braced_contact_measurement=trial(chosen), body_exports=bodies,
        all_six_same_input_pose_ids=family['pose_ids'], all_six_numeric_pass=True,
        automatic_input_clamping=False, arm_or_body_pose_changed=False,
        application_roundtrip='NOT_EXECUTED', formal_adoption=False)
    data.update(family_count=len(data['families']), posture_count=len(data['poses']),
                new_posture_count=sum(r['mode'].startswith('NEW_') for r in data['poses']),
                reused_posture_count=sum(r['mode'].startswith('REUSED_') for r in data['poses']),
                passed_count=sum(r['allowed'] for r in data['poses']),
                failure_count=sum(not r['allowed'] for r in data['poses']),
                new_candidate_count=sum(r['mode'].startswith('NEW_') and r['allowed'] for r in data['poses']),
                new_diagnostic_count=sum(r['mode'].startswith('NEW_') and not r['allowed'] for r in data['poses']),
                additional_body_export_count=len(bodies),
                scope='Eleven initially selected families plus one explicit thin-large position alternative; six existing static pose shapes each. Not a complete Cartesian domain.')
    g.save(HERE / 'data/pose-coverage.json', data)
    print('THIN_LARGE_ALTERNATIVE', json.dumps({'chosen_a': chosen, 'observed_bracket': [low, high],
                                             'pose_count': 6, 'body_exports': 3}), flush=True)
    return data


def full_view(view):
    return dict(name=view, direction=renderer.DIRECTIONS[view], center=[0, 15, 0],
                span=33., width=440, height=660)


def contact_view(view):
    return dict(name=view, direction=renderer.DIRECTIONS[view], center=[0, 18.0, 0],
                span=15., width=660, height=660,
                selected_names=['neck', 'chest', 'abdomen', 'breast_R', 'breast_L',
                                'arm_R_upper', 'arm_L_upper', 'arm_R_fore', 'arm_L_fore'])


def render_one(task):
    path, output, view = task
    record = renderer.render_model(REPO / path, HERE / output, view)
    if record['clipped_vertex_count']:
        raise AssertionError((output, 'clipped vertices', record['clipped_vertex_count']))
    return dict(output=rel(HERE / output), **record)


def _font(size):
    return ImageFont.truetype(FONT, size)


def compose_sheet(path, title, rows, close=False, cols_override=None,
                  subtitle=None, footer_notes=None):
    cols = cols_override or (3 if close else 2)
    width = 1800 if close else 1500
    margin, gap = 26, 16
    cw = (width - 2 * margin - gap * (cols - 1)) // cols
    ch = 680 if close else 820
    header, footer = 176, 112
    nrows = math.ceil(len(rows) / cols)
    height = header + nrows * ch + (nrows - 1) * gap + footer
    sheet = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(sheet)
    draw.text((margin, 22), title, font=_font(39), fill='#193640')
    draw.text((margin, 79), subtitle or '保存原本の同縮尺・正投影 / 身体・腕・足の姿勢は固定', font=_font(27), fill='#476571')
    draw.text((margin, 120), '数値通過と外観採用を区別 / Blockbench再読込は未実施', font=_font(25), fill='#476571')
    for i, row in enumerate(rows):
        x, y = margin + (i % cols) * (cw + gap), header + (i // cols) * (ch + gap)
        draw.rounded_rectangle((x, y, x + cw, y + ch), radius=10, fill='#f4f7f8', outline='#d9e3e6', width=2)
        status = '数値通過・外観要判断' if row['allowed'] else '未成立 / 接触診断'
        draw.text((x + 16, y + 12), row['label'], font=_font(30), fill='#193640')
        draw.text((x + 16, y + 56), status, font=_font(25), fill='#147d70' if row['allowed'] else '#a03c36')
        image = Image.open(REPO / row['image']).convert('RGBA')
        available = (cw - 22, ch - 112)
        scale = min(available[0] / image.width, available[1] / image.height)
        size = (round(image.width * scale), round(image.height * scale))
        image = image.resize(size, Image.Resampling.LANCZOS)
        px, py = x + (cw - size[0]) // 2, y + 100 + (ch - 112 - size[1]) // 2
        if not close:
            rec = g.load((REPO / row['image']).with_suffix('.json'))
            fy = py + rec['floor_origin_px'][1] * scale
            draw.line((x + 14, fy, x + cw - 14, fy), fill='#8a9da6', width=2)
            draw.text((x + 18, fy + 4), 'Y=0', font=_font(19), fill='#476571')
        sheet.paste(image, (px, py), image)
        for marker in row.get('markers', []):
            bx0, by0, bx1, by1 = marker['bbox_px']
            box = (px + bx0 * scale, py + by0 * scale, px + bx1 * scale, py + by1 * scale)
            draw.rectangle(box, outline=marker.get('color', '#d7393b'), width=4)
            for point in marker.get('points_px', []):
                ox, oy = px + point[0] * scale, py + point[1] * scale
                draw.ellipse((ox - 4, oy - 4, ox + 4, oy + 4), fill=marker.get('color', '#d7393b'))
    notes = footer_notes or ['同じ胸の版で6姿勢を照合。腕の交差が残る原本は診断へ分離。',
                             '静止形状の範囲。動作・物理重心・関節可動域の合格にはしない。']
    draw.text((margin, height - 84), notes[0], font=_font(25), fill='#476571')
    draw.text((margin, height - 44), notes[1], font=_font(24), fill='#476571')
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, optimize=True)


def render_coverage(data, workers, family_ids=None):
    tasks, figures = [], []
    selected = set(family_ids) if family_ids else None
    old_figures = data.get('figures', [])
    old_records = data.get('render_records', [])
    by_id = {r['id']: r for r in data['poses']}
    for row in data['poses']:
        if selected is not None and row['family_id'] not in selected:
            continue
        for view in ['front', 'side']:
            output = 'renders/' + row['id'] + '-' + view + '.png'
            tasks.append((row['model_path'], output, full_view(view)))
        if not row['allowed']:
            # All conflicting arms plus chest/bust are retained in this crop;
            # no intersecting shape is masked to make the failure look passed.
            model = g.load(REPO / row['model_path'])
            names = {e['name'] for e in model['elements']}
            for view in ['front', 'side', 'under']:
                spec = contact_view(view)
                spec['selected_names'] = [n for n in spec['selected_names'] if n in names]
                for overlap in row['common_audit']['contact_gate'].get('external_intersections', []):
                    for name in overlap['parts']:
                        if name not in spec['selected_names']:
                            spec['selected_names'].append(name)
                tasks.append((row['model_path'], 'renders/' + row['id'] + '-contact-' + view + '.png', spec))
    detail_specs = {}
    if selected is None and data.get('thin_large_position_alternative'):
        before = by_id['pose-F-thorax-low-cube-large-braced']
        after = by_id['pose-thin-large-position-alternative-braced']
        for view in ['front', 'side', 'under']:
            spec = contact_view(view)
            spec.update(center=[0, 18.0, -.3], span=12.)
            names = set(g.elems(g.load(REPO / before['model_path'])))
            spec['selected_names'] = [n for n in spec['selected_names'] if n in names]
            detail_specs[view] = spec
            for stage, row in [('before', before), ('after', after)]:
                tasks.append((row['model_path'], 'renders/pose-thin-large-' + stage + '-' + view + '.png', spec))
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        render_records = list(pool.map(render_one, tasks))
    for family in data['families']:
        if selected is not None and family['id'] not in selected:
            continue
        for half in range(2):
            items, ids = [], family['pose_ids'][half * 3:half * 3 + 3]
            for pid in ids:
                row = by_id[pid]
                for view, viewname in [('front', '正面'), ('side', '真横')]:
                    items.append(dict(label=row['posture_label_ja'] + ' / ' + viewname,
                                      image=rel(HERE / 'renders' / (pid + '-' + view + '.png')),
                                      allowed=row['allowed']))
            path = HERE / 'figures' / ('pose-' + family['id'] + '-six-' + str(half + 1) + '.png')
            compose_sheet(path, family['label_ja'] + ' / 6姿勢 ' + ('1-3' if half == 0 else '4-6'), items)
            figures.append(dict(id=path.stem, path=rel(path), sha256=g.sha(path),
                                family_id=family['id'], title_ja=family['label_ja'] + ' / 6姿勢 ' + ('1-3' if half == 0 else '4-6'),
                                pose_ids=ids, source_models=[by_id[p]['model_path'] for p in ids],
                                source_sha256={by_id[p]['model_path']: by_id[p]['model_sha256'] for p in ids},
                                camera=full_view('front'), same_scale=True, kind='six_pose_sheet'))
        failures = [by_id[pid] for pid in family['pose_ids'] if not by_id[pid]['allowed']]
        if failures:
            items = []
            for row in failures:
                for view, viewname in [('front', '正面'), ('side', '真横'), ('under', '斜め下')]:
                    items.append(dict(label=row['posture_label_ja'] + ' / ' + viewname,
                                      image=rel(HERE / 'renders' / (row['id'] + '-contact-' + view + '.png')), allowed=False))
            path = HERE / 'figures' / ('pose-' + family['id'] + '-contact-failures.png')
            compose_sheet(path, family['label_ja'] + ' / 胸郭外の接触が残る姿勢', items, close=True)
            figures.append(dict(id=path.stem, path=rel(path), sha256=g.sha(path),
                                family_id=family['id'], title_ja=family['label_ja'] + ' / 胸郭外の接触が残る姿勢',
                                pose_ids=[r['id'] for r in failures],
                                source_models=[r['model_path'] for r in failures],
                                source_sha256={r['model_path']: r['model_sha256'] for r in failures},
                                kind='contact_failure_detail', same_scale=True))
    if selected is None and data.get('thin_large_position_alternative'):
        from scipy.spatial import ConvexHull
        before = by_id['pose-F-thorax-low-cube-large-braced']
        after = by_id['pose-thin-large-position-alternative-braced']
        chest = g.elems(g.load(REPO / before['model_path']))['chest']
        planes = ConvexHull(g.points(chest)).equations
        outside_vertices = []
        for overlap in before['common_audit']['contact_gate']['external_intersections']:
            vertices = np.asarray(overlap['vertices_u'])
            points = vertices[(vertices @ planes[:, :3].T + planes[:, 3]).max(axis=1) > 1e-8]
            outside_vertices.append(points)
        items = []
        for view, label in [('front', '正面'), ('side', '真横'), ('under', '斜め下')]:
            spec = detail_specs[view]
            right, up, normal = renderer.camera_basis(spec['direction'])
            center = np.asarray(spec['center']); markers = []
            for vertices in outside_vertices:
                pp = vertices - center
                px = (pp @ right / spec['span'] + .5) * spec['width']
                py = (.5 - pp @ up / spec['span']) * spec['height']
                padding = 11
                markers.append(dict(bbox_px=[float(px.min() - padding), float(py.min() - padding),
                                             float(px.max() + padding), float(py.max() + padding)],
                                    points_px=np.column_stack([px, py]).tolist(), color='#d7393b'))
            items.append(dict(label='変更前 a0.28256u / ' + label,
                              image=rel(HERE / 'renders' / ('pose-thin-large-before-' + view + '.png')),
                              allowed=False, markers=markers))
            items.append(dict(label='位置候補 a0.22000u / ' + label,
                              image=rel(HERE / 'renders' / ('pose-thin-large-after-' + view + '.png')),
                              allowed=True, markers=[{**r, 'color': '#17846b', 'points_px': []} for r in markers]))
        path = HERE / 'figures/pose-thin-large-anchor-before-after.png'
        compose_sheet(path, '薄い胸郭・大きめ / 基準角だけを変更', items, close=True,
                      cols_override=2,
                      subtitle='S2.60u・開き8°・面角60°・出幅1.252766u・同じ身構え',
                      footer_notes=['赤枠：胸郭外の交差頂点の位置。緑枠：同じ位置を比較する目印。',
                                    '胸郭外への交差 0.041299u → なし。a0.22uを同じ入力で6姿勢に使用。'])
        figures.append(dict(id=path.stem, path=rel(path), sha256=g.sha(path),
                            title_ja='薄い胸郭・大きめ / 基準角だけの変更前後',
                            source_models=[before['model_path'], after['model_path']],
                            source_sha256={r['model_path']: r['model_sha256'] for r in [before, after]},
                            kind='explicit_position_alternative_before_after',
                            annotations='Projected exterior intersection vertices marked red; same positions green in the alternative. No geometry or pixel retouching.',
                            cameras=detail_specs, same_scale=True))
    if selected is not None:
        new_figures = {r['id']: r for r in figures}
        new_records = {r['output']: r for r in render_records}
        figures = [new_figures.pop(r['id'], r) for r in old_figures] + list(new_figures.values())
        render_records = [new_records.pop(r['output'], r) for r in old_records] + list(new_records.values())
    data.update(figures=figures, figure_count=len(figures), render_count=len(render_records),
                renderer_sha256=g.sha(Path(renderer.__file__)), render_records=render_records)
    g.save(HERE / 'data/pose-coverage.json', data)
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--render-only', action='store_true')
    parser.add_argument('--alternative-only', action='store_true')
    parser.add_argument('--approved-families-only', action='store_true',
                        help='Update only D134 small and D011 middle; preserve other families and prior files')
    args = parser.parse_args()
    if args.approved_families_only:
        data = build_approved_reference_families()
        if not args.build_only:
            data = render_coverage(data, args.workers, ['small-broad-root', 'middle-broad-root'])
        print(json.dumps({k: data[k] for k in ['family_count', 'posture_count', 'new_posture_count',
                                             'reused_posture_count', 'passed_count', 'failure_count',
                                             'new_candidate_count', 'new_diagnostic_count']}, ensure_ascii=False), flush=True)
        return
    data = g.load(HERE / 'data/pose-coverage.json') if args.render_only or args.alternative_only else build()
    if not args.render_only or args.alternative_only:
        data = build_thin_large_alternative(data)
    if not args.build_only:
        data = render_coverage(data, args.workers)
    print(json.dumps({k: data[k] for k in ['family_count', 'posture_count', 'new_posture_count',
                                         'reused_posture_count', 'passed_count', 'failure_count',
                                         'new_candidate_count', 'new_diagnostic_count']}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
