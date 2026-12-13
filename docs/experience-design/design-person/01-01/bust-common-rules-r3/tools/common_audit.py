#!/usr/bin/env python3
"""Read saved cubes and audit a shared geometric attachment contract.

This module does not author or modify models.  All measurements use the actual
serialized vertices in a frame centered on the posed chest, so a translated
weight-shift pose has the same local attachment result as its source body.

Public API: ``audit_model(model, include_contacts=True)``.  The returned dict is
JSON serializable.  Proposed breadth/height thresholds are a separate design
screen, never anatomical standards or a substitute for appearance review.

Running this file audits the immutable 351-entry R2 inventory and writes only
``data/inherited-audit.json`` and ``data/inherited-audit.csv`` in this edition.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
from typing import Any

import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.distance import cdist
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
R1 = HERE.parent / 'final-review-r1'
R2 = HERE.parent / 'final-review-r2'
EPS = 1e-8
EDITION = 'P01-01-BUST-COMMON-RULES-R3'
SOURCE_REF = 'dafd59e0ae6ac4e33a49600fdb83ed5815727683'
PROPOSED_SCREEN = {
    'root_width_over_chest_halfwidth_min': 0.75,
    'root_height_over_chest_height_min': 0.60,
    'return_height_above_bottom_over_chest_height_max': 0.30,
    'start_depth_below_top_over_chest_height_max': 0.25,
    'status': 'PROPOSED_DESIGN_SCREEN_NOT_ADOPTED',
    'not_anatomical_standard': True,
    'appearance_review_still_required': True,
    'no_external_contour_models_are_not_screened': True,
}
_POSE_MODULE = None


def _pose_module():
    global _POSE_MODULE
    if _POSE_MODULE is None:
        # Reuse only the independently saved SAT/exact-overlap routines, not
        # their authoring or publication entry points.
        root = str(R1 / 'tools')
        if root not in sys.path:
            sys.path.insert(0, root)
        spec = importlib.util.spec_from_file_location(
            'r3_readonly_saved_pose_contacts', R1 / 'tools/build_postures.py')
        module = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        _POSE_MODULE = module
    return _POSE_MODULE


def rotation(element: dict) -> np.ndarray:
    return Rotation.from_euler(
        'xyz', element.get('rotation', [0, 0, 0]), degrees=True).as_matrix()


def raw_corners(element: dict) -> np.ndarray:
    return np.asarray(list(itertools.product(*zip(
        element['from'], element['to']))), dtype=float)


def world_vertices(element: dict) -> np.ndarray:
    origin = np.asarray(element.get('origin', [0, 0, 0]), dtype=float)
    if element.get('type', 'cube') == 'mesh':
        return np.asarray(list(element['vertices'].values())) @ rotation(element).T + origin
    return (raw_corners(element) - origin) @ rotation(element).T + origin


def _unique(points: list | np.ndarray) -> np.ndarray:
    result = []
    for point in points:
        point = np.asarray(point, dtype=float)
        if not any(np.linalg.norm(point - old) <= 1e-10 for old in result):
            result.append(point)
    return np.asarray(result, dtype=float).reshape((-1, 3))


def _edges():
    for i in range(8):
        for bit in (1, 2, 4):
            j = i ^ bit
            if i < j:
                yield i, j


def plane_section(vertices: np.ndarray, z: float) -> np.ndarray:
    """Exact cube-edge intersection with z=constant, ordered in its XY plane."""
    result = [p for p in vertices if abs(p[2] - z) <= EPS]
    for i, j in _edges():
        a, b = vertices[i], vertices[j]
        if (a[2] - z) * (b[2] - z) < 0:
            result.append(a + (b - a) * ((z - a[2]) / (b[2] - a[2])))
    polygon = _unique(result)
    if len(polygon) >= 3:
        center = polygon[:, :2].mean(axis=0)
        angles = np.arctan2(polygon[:, 1] - center[1], polygon[:, 0] - center[0])
        polygon = polygon[np.argsort(angles)]
    return polygon


def clipped_vertices(vertices: np.ndarray, z: float, keep_back: bool) -> np.ndarray:
    """Vertices of cube intersected with z>=front (or z<=front)."""
    if keep_back:
        result = [p for p in vertices if p[2] >= z - EPS]
    else:
        result = [p for p in vertices if p[2] <= z + EPS]
    result.extend(plane_section(vertices, z))
    return _unique(result)


def _section_metrics(polygon: np.ndarray, chest_lo: np.ndarray,
                     chest_hi: np.ndarray) -> dict:
    if len(polygon) < 3:
        return {'polygon_chest_centered_u': polygon.tolist(),
                'area_u2': 0.0, 'width_u': 0.0, 'height_u': 0.0,
                'start_y_u': None, 'return_y_u': None,
                'start_depth_below_top_u': None,
                'return_height_above_bottom_u': None,
                'width_over_chest_halfwidth': None,
                'height_over_chest_height': None,
                'start_depth_below_top_over_chest_height': None,
                'return_height_above_bottom_over_chest_height': None}
    xy = polygon[:, :2]
    area = abs(float(np.dot(xy[:, 0], np.roll(xy[:, 1], -1)) -
                     np.dot(xy[:, 1], np.roll(xy[:, 0], -1)))) * 0.5
    low, high = polygon.min(axis=0), polygon.max(axis=0)
    width, height = float(high[0] - low[0]), float(high[1] - low[1])
    ch = float(chest_hi[1] - chest_lo[1])
    halfwidth = float((chest_hi[0] - chest_lo[0]) * 0.5)
    below = float(chest_hi[1] - high[1])
    above = float(low[1] - chest_lo[1])
    return {'polygon_chest_centered_u': polygon.tolist(),
            'area_u2': area, 'width_u': width, 'height_u': height,
            'start_y_u': float(high[1]), 'return_y_u': float(low[1]),
            'start_depth_below_top_u': below,
            'return_height_above_bottom_u': above,
            'width_over_chest_halfwidth': width / halfwidth,
            'height_over_chest_height': height / ch,
            'start_depth_below_top_over_chest_height': below / ch,
            'return_height_above_bottom_over_chest_height': above / ch}


def _screen(metrics: dict, visible: bool) -> dict:
    if not visible:
        return {'status': 'N/A_NO_EXTERNAL_CONTOUR', 'pass': None,
                'checks': {}, 'failures': [],
                'reason': 'Hidden/absent contour retains its original age-shape contract.'}
    keys = {
        'broad_root_width': ('width_over_chest_halfwidth', 0.75, 'min'),
        'broad_root_height': ('height_over_chest_height', 0.60, 'min'),
        'return_not_high_on_chest': ('return_height_above_bottom_over_chest_height', 0.30, 'max'),
        'start_near_upper_chest': ('start_depth_below_top_over_chest_height', 0.25, 'max'),
    }
    checks = {}
    for name, (key, limit, mode) in keys.items():
        value = metrics.get(key)
        checks[name] = bool(value is not None and (
            value >= limit - EPS if mode == 'min' else value <= limit + EPS))
    return {'status': 'PROPOSED_SCREEN_PASS' if all(checks.values()) else 'PROPOSED_SCREEN_FAIL',
            'pass': all(checks.values()), 'checks': checks,
            'failures': [k for k, value in checks.items() if not value],
            'visual_adoption': False}


def _contacts(model: dict, elements: dict) -> dict:
    p1 = _pose_module()
    features = {name: p1.feature(element) for name, element in elements.items()}
    done, overlaps, outside = set(), [], []
    for name in ('breast_R', 'breast_L'):
        for other in elements:
            pair = tuple(sorted((name, other)))
            if other in (name, 'chest') or pair in done:
                continue
            done.add(pair)
            sat = p1.sat(features[name], features[other])
            if not sat['interior_overlap']:
                continue
            detail = p1.overlap_detail(elements[name], elements[other], elements['chest'])
            row = {'parts': list(pair), **sat, **detail}
            overlaps.append(row)
            if detail['positive_volume'] and not detail['inside_chest']:
                outside.append(row)
    return {'status': 'FAIL' if outside else 'PASS', 'pass': not outside,
            'method': 'Saved SAT plus exact convex intersection vertices; positive overlap wholly inside chest is allowed.',
            'tested_unique_breast_pairs': len(done),
            'positive_volume_intersections': overlaps,
            'external_intersections': outside,
            'dynamic_contact_tested': False}


def audit_model(model: dict, include_contacts: bool = True) -> dict:
    """Measure saved shape, numeric attachment, proposed breadth, and contacts.

    ``geometry_gate`` never includes the proposed breadth screen or appearance
    adoption. ``all_numeric_pass`` includes contacts only when requested; its
    explicit scope is carried in ``contact_gate.status``.
    """
    elements = {e['name']: e for e in model['elements']}
    present = [name for name in ('breast_R', 'breast_L') if name in elements]
    common = {'edition': EDITION, 'coordinate_frame': 'chest-centered local axes, rigid pose removed',
              'tolerance_u': EPS, 'formal_adoption': False,
              'appearance_gate': 'REVIEW_REQUIRED',
              'application_roundtrip_gate': 'NOT_EXECUTED',
              'proposed_screen_contract': PROPOSED_SCREEN}
    if not present:
        return {**common, 'contour_kind': 'NO_BREAST_PAIR', 'sides': {},
                'geometry_gate': {'status': 'N/A', 'pass': None, 'failures': []},
                'proposed_broad_root_gate': {'status': 'N/A', 'pass': None, 'failures': []},
                'contact_gate': {'status': 'N/A', 'pass': None},
                'all_numeric_pass': None}
    if len(present) != 2 or 'chest' not in elements:
        return {**common, 'contour_kind': 'INVALID_STRUCTURE', 'sides': {},
                'geometry_gate': {'status': 'FAIL', 'pass': False,
                                  'failures': ['requires_exactly_one_left_and_one_right_cube_and_chest']},
                'proposed_broad_root_gate': {'status': 'NOT_EVALUATED', 'pass': None},
                'contact_gate': {'status': 'NOT_EVALUATED', 'pass': None},
                'all_numeric_pass': False}
    chest = elements['chest']
    chest_size = np.asarray(chest['to'], float) - chest['from']
    chest_center_world = world_vertices(chest).mean(axis=0)
    rc = rotation(chest)
    lo, hi = -chest_size * .5, chest_size * .5
    common.update(chest_dimensions_u=chest_size.tolist(),
                  chest_center_world_u=chest_center_world.tolist(),
                  chest_bounds_local_u=[lo.tolist(), hi.tolist()])
    sides, vertices_by_side = {}, {}
    for side, sign in [('R', 1), ('L', -1)]:
        element = elements['breast_' + side]
        if element.get('type', 'cube') != 'cube':
            return {**common, 'contour_kind': 'INVALID_STRUCTURE', 'sides': {},
                    'geometry_gate': {'status': 'FAIL', 'pass': False, 'failures': ['breast_' + side + ':mesh_is_not_cube']},
                    'proposed_broad_root_gate': {'status': 'NOT_EVALUATED', 'pass': None},
                    'contact_gate': {'status': 'NOT_EVALUATED', 'pass': None},
                    'all_numeric_pass': False}
        raw = raw_corners(element)
        vertices = (world_vertices(element) - chest_center_world) @ rc
        vertices_by_side[side] = vertices
        dims = np.asarray(element['to'], float) - element['from']
        forward = float(lo[2] - vertices[:, 2].min())
        visible = forward > EPS
        section = plane_section(vertices, float(lo[2]))
        metrics = _section_metrics(section, lo, hi)
        backing = clipped_vertices(vertices, float(lo[2]), keep_back=True)
        front = clipped_vertices(vertices, float(lo[2]), keep_back=False)
        root = vertices[np.abs(raw[:, 2] - element['to'][2]) <= EPS]
        down = vertices[np.abs(raw[:, 1] - element['from'][1]) <= EPS]
        upper_edge = vertices[(np.abs(raw[:, 1] - element['to'][1]) <= EPS) &
                              (np.abs(raw[:, 2] - element['to'][2]) <= EPS)]
        lower_edge = vertices[(np.abs(raw[:, 1] - element['from'][1]) <= EPS) &
                              (np.abs(raw[:, 2] - element['from'][2]) <= EPS)]
        def contained(v):
            return bool(len(v) and np.all(v >= lo - EPS) and np.all(v <= hi + EPS))
        def margin(v):
            return float(min((v - lo).min(), (hi - v).min())) if len(v) else None
        backing_flank = max(0.0, float((np.abs(backing[:, 0]) - hi[0]).max())) if len(backing) else None
        backing_bottom = max(0.0, float((lo[1] - backing[:, 1]).max())) if len(backing) else None
        backing_top = max(0.0, float((backing[:, 1] - hi[1]).max())) if len(backing) else None
        backing_back = max(0.0, float((backing[:, 2] - hi[2]).max())) if len(backing) else None
        half_gap = float((sign * front[:, 0]).min()) if visible and len(front) else None
        normal = rc.T @ rotation(element) @ np.array([0., 0., -1.])
        checks = {
            'true_cube_positive_size': bool(np.ptp(dims) <= EPS and dims.min() > EPS),
            'no_inflate_stretch_rescale': bool(element.get('inflate', 0) == 0 and
                                              element.get('stretch', [1, 1, 1]) == [1, 1, 1] and
                                              not element.get('rescale', False)),
            'upper_design_edge_inside': contained(upper_edge),
            'lower_design_edge_inside': contained(lower_edge),
            'entire_root_face_inside': contained(root),
            'entire_down_face_inside': contained(down),
            'all_vertices_above_chest_bottom': bool(vertices[:, 1].min() > lo[1] + EPS),
            'all_vertices_below_chest_top': bool(vertices[:, 1].max() <= hi[1] + EPS),
            'no_rear_protrusion': bool(vertices[:, 2].max() <= hi[2] + EPS),
            'backing_region_exists': bool(len(backing)),
            'no_backing_flank_breakthrough': bool(backing_flank is not None and backing_flank <= EPS),
            'no_backing_bottom_breakthrough': bool(backing_bottom is not None and backing_bottom <= EPS),
            'no_backing_top_breakthrough': bool(backing_top is not None and backing_top <= EPS),
            'no_backing_back_breakthrough': bool(backing_back is not None and backing_back <= EPS),
            'positive_root_section_when_visible': bool(not visible or metrics['area_u2'] > EPS),
            'central_corridor_visible': bool(not visible or half_gap is not None and half_gap > EPS),
            'forward_face_points_forward': bool(normal[2] < -EPS),
        }
        sides[side] = {
            'edge_u': float(dims[0]), 'visible_prominence': visible,
            'projection_u': forward, 'bounds_chest_centered_u': [vertices.min(0).tolist(), vertices.max(0).tolist()],
            'vertices_chest_centered_u': vertices.tolist(),
            'root_section': metrics,
            'backing_clipped_vertices_chest_centered_u': backing.tolist(),
            'backing_overflow_u': {'flank': backing_flank, 'bottom': backing_bottom,
                                   'top': backing_top, 'back': backing_back},
            'all_vertices_bottom_clearance_u': float(vertices[:, 1].min() - lo[1]),
            'all_vertices_top_clearance_u': float(hi[1] - vertices[:, 1].max()),
            'all_vertices_rear_clearance_u': float(hi[2] - vertices[:, 2].max()),
            'exterior_half_gap_u': half_gap,
            'root_face_min_margin_u': margin(root), 'down_face_min_margin_u': margin(down),
            'upper_edge_min_margin_u': margin(upper_edge), 'lower_edge_min_margin_u': margin(lower_edge),
            'whole_cube_inside_chest': contained(vertices),
            'forward_face_normal_chest_local': normal.tolist(),
            'checks': checks, 'pass': all(checks.values()),
            'proposed_broad_root_screen': _screen(metrics, visible),
        }
    right_reflection = vertices_by_side['R'] * np.asarray([-1., 1., 1.])
    distances = cdist(right_reflection, vertices_by_side['L'])
    mirror_error = float(max(distances.min(axis=0).max(), distances.min(axis=1).max()))
    pair_checks = {'left_right_mirror_about_chest_center': mirror_error <= EPS,
                   'same_positive_edge': abs(sides['R']['edge_u'] - sides['L']['edge_u']) <= EPS}
    failures = [side + ':' + name for side, row in sides.items()
                for name, passed in row['checks'].items() if not passed]
    failures += [name for name, passed in pair_checks.items() if not passed]
    visible_sides = [side for side, row in sides.items() if row['visible_prominence']]
    screen_failures = [side + ':' + name for side, row in sides.items()
                       for name in row['proposed_broad_root_screen'].get('failures', [])]
    screen_pass = None if not visible_sides else not screen_failures
    contact = _contacts(model, elements) if include_contacts else {'status': 'NOT_EVALUATED', 'pass': None}
    all_numeric = not failures and contact.get('pass') is not False
    return {**common,
            'contour_kind': 'VISIBLE_BREAST_PAIR' if visible_sides else 'HIDDEN_BREAST_PAIR',
            'sides': sides, 'mirror_max_vertex_error_u': mirror_error,
            'pair_checks': pair_checks,
            'geometry_gate': {'status': 'PASS' if not failures else 'FAIL',
                              'pass': not failures, 'failures': failures},
            'proposed_broad_root_gate': {'status': 'N/A_NO_EXTERNAL_CONTOUR' if screen_pass is None else
                                        'PROPOSED_SCREEN_PASS' if screen_pass else 'PROPOSED_SCREEN_FAIL',
                                        'pass': screen_pass, 'failures': screen_failures,
                                        'visual_adoption': False},
            'contact_gate': contact,
            'all_numeric_pass': all_numeric,
            'all_numeric_scope': 'attachment plus current static contacts' if include_contacts else 'attachment only; contacts not evaluated'}


def _read_bytes(path: str) -> bytes:
    absolute = REPO / path
    if absolute.is_file():
        return absolute.read_bytes()
    return subprocess.check_output(['git', 'show', SOURCE_REF + ':' + path], cwd=REPO)


def audit_inherited(include_contacts: bool = True) -> dict:
    manifest_path = R2 / 'data/model-manifest.json'
    manifest = json.loads(manifest_path.read_text())
    rows, counts, unchanged = [], {}, True
    entries = manifest['models'] + manifest['rejected_models']
    for index, entry in enumerate(entries):
        payload = _read_bytes(entry['path'])
        observed = hashlib.sha256(payload).hexdigest()
        result = audit_model(json.loads(payload), include_contacts=include_contacts)
        match = observed == entry['sha256']
        unchanged &= match
        classification = entry['category'] + ':' + result['contour_kind']
        counts[classification] = counts.get(classification, 0) + 1
        rows.append({'source_id': entry['model_id'], 'source_path': entry['path'],
                     'source_sha256': entry['sha256'], 'observed_sha256': observed,
                     'source_hash_matches': match, 'category': entry['category'],
                     'source_roles': entry['roles'], 'source_explicit_inputs': entry.get('explicit_inputs', []),
                     'source_saved_appearance_gate': entry.get('appearance_gate'),
                     'source_record_retained': True, 'audit': result,
                     'decision': 'SOURCE_RETAINED_AUDITED_ONLY', 'formal_adoption': False})
        if (index + 1) % 50 == 0:
            print(f'Audited {index + 1}/{len(entries)} original files', flush=True)
    assert len(entries) == 351, len(entries)
    assert unchanged, 'R2 source hash mismatch'
    report = {
        'edition': EDITION, 'source_commit': SOURCE_REF,
        'source_manifest_path': str(manifest_path.relative_to(REPO)),
        'source_manifest_sha256': hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        'source_file_count': len(entries), 'all_source_hashes_match': unchanged,
        'models_mutated': False, 'source_categories_and_contours': counts,
        'proposed_screen_contract': PROPOSED_SCREEN,
        'appearance_gate': 'REVIEW_REQUIRED', 'application_roundtrip_gate': 'NOT_EXECUTED',
        'formal_adoption': False, 'diagnostics_remain_separate': True,
        'all_continuous_inputs_verified': False,
        'numerical_scope': 'Every stored R2 inventory file; not an unbounded Cartesian product of parameters.',
        'rows': rows,
    }
    for category in ['candidate_or_static', 'uv_diagnostic', 'rejected_diagnostic']:
        selected = [row for row in rows if row['category'] == category]
        report.setdefault('summary_by_category', {})[category] = {
            'count': len(selected),
            'geometry_pass': sum(row['audit']['geometry_gate']['pass'] is True for row in selected),
            'geometry_fail': sum(row['audit']['geometry_gate']['pass'] is False for row in selected),
            'geometry_NA': sum(row['audit']['geometry_gate']['pass'] is None for row in selected),
            'proposed_breadth_pass': sum(row['audit']['proposed_broad_root_gate']['pass'] is True for row in selected),
            'proposed_breadth_fail': sum(row['audit']['proposed_broad_root_gate']['pass'] is False for row in selected),
            'contacts_fail': sum(row['audit']['contact_gate']['pass'] is False for row in selected),
        }
    out = HERE / 'data/inherited-audit.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    csvrows = []
    for row in rows:
        result = row['audit']; sides = result['sides']; right = sides.get('R', {})
        section = right.get('root_section', {}); overflow = right.get('backing_overflow_u', {})
        csvrows.append({
            'source_id': row['source_id'], 'category': row['category'], 'path': row['source_path'],
            'sha256': row['observed_sha256'], 'source_hash_matches': row['source_hash_matches'],
            'contour_kind': result['contour_kind'],
            'geometry_gate': result['geometry_gate']['status'],
            'geometry_failures': '|'.join(result['geometry_gate']['failures']),
            'proposed_breadth_gate': result['proposed_broad_root_gate']['status'],
            'proposed_breadth_failures': '|'.join(result['proposed_broad_root_gate'].get('failures', [])),
            'contact_gate': result['contact_gate']['status'],
            'external_contact_pairs': '|'.join('/'.join(x['parts']) for x in result['contact_gate'].get('external_intersections', [])),
            'edge_u': right.get('edge_u'), 'projection_u': right.get('projection_u'),
            'root_area_u2': section.get('area_u2'), 'root_width_u': section.get('width_u'),
            'root_height_u': section.get('height_u'),
            'start_depth_below_top_u': section.get('start_depth_below_top_u'),
            'return_height_above_bottom_u': section.get('return_height_above_bottom_u'),
            'root_width_over_halfwidth': section.get('width_over_chest_halfwidth'),
            'root_height_over_chest_height': section.get('height_over_chest_height'),
            'backing_flank_overflow_u': overflow.get('flank'),
            'backing_bottom_overflow_u': overflow.get('bottom'),
            'backing_back_overflow_u': overflow.get('back'),
            'blockbench_roundtrip': 'NOT_EXECUTED', 'appearance_adopted': False,
            'decision': 'SOURCE_RETAINED_AUDITED_ONLY',
        })
    with (HERE / 'data/inherited-audit.csv').open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(csvrows[0]))
        writer.writeheader(); writer.writerows(csvrows)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--skip-contacts', action='store_true')
    args = parser.parse_args()
    report = audit_inherited(include_contacts=not args.skip_contacts)
    print(json.dumps({k: report[k] for k in ['source_file_count', 'all_source_hashes_match',
                                           'source_categories_and_contours', 'summary_by_category']},
                     ensure_ascii=False, indent=2))
