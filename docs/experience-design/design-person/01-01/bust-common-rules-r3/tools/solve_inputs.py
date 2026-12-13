#!/usr/bin/env python3
"""Propose explicitly recorded D-cube inputs at an unchanged projection.

This is a candidate search, never an implicit fit or an authoring entry point.
It does not open, alter, or save any model.  The caller must retain a passing
source, record every changed input for a failing source, then independently
audit the saved candidate (including its actual posed contacts).

``solve([half_width, height, depth], projection, original_inputs, alpha)``
holds the supplied opening in degrees.  ``alpha=None`` searches an explicitly
different opening.  A failed search is NOT proof of infeasibility.  Only the
separate analytic root-width certificate makes a specific impossibility claim.
"""
from __future__ import annotations

import itertools
import math
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
UNIT_CORNERS = np.asarray(list(itertools.product([0, 1], [-1, 0], [-1, 0])), float)
EDGES = [(i, i ^ bit) for i in range(8) for bit in (1, 2, 4) if (i ^ bit) > i]
ROOT_IDS = np.isclose(UNIT_CORNERS[:, 2], 0)
DOWN_IDS = np.isclose(UNIT_CORNERS[:, 1], -1)

# Search buffers are explicit numerical margins, not a new appearance rule.
GEOMETRY_BUFFER_U = 0.00001
SCREEN_BUFFER_U = 0.00001
SIDE_BUFFER_U = 0.001


def _section(vertices: np.ndarray) -> np.ndarray:
    out = [point for point in vertices if abs(point[2]) < 1e-10]
    for i, j in EDGES:
        a, b = vertices[i], vertices[j]
        if a[2] * b[2] < 0:
            out.append(a + (b - a) * (-a[2]) / (b[2] - a[2]))
    return np.asarray(out, float).reshape((-1, 3))


def _clip(vertices: np.ndarray, *, front: bool) -> np.ndarray:
    out = [p for p in vertices if (p[2] <= 1e-10 if front else p[2] >= -1e-10)]
    out.extend(_section(vertices))
    return np.asarray(out, float).reshape((-1, 3))


def feasibility_root_width_bound(p: float, alpha: float, halfW: float) -> dict:
    """Exact necessary width bound, not a proof of complete feasibility.

    At the front plane the lateral width of a D-cube section is bounded by
    min(S/cos(alpha), P/(sin(alpha)*cos(alpha))).  Thus the second expression
    bounds every edge length and anchor position at fixed P and alpha.
    """
    p, alpha, halfW = float(p), float(alpha), float(halfW)
    if not all(math.isfinite(v) for v in (p, alpha, halfW)) or p <= 0 or halfW <= 0:
        raise ValueError('Finite positive projection and half-width required.')
    if not 0 < alpha < 30:
        raise ValueError('Opening must remain in the D-family interval (0, 30).')
    a = math.radians(alpha)
    upper = p / (math.sin(a) * math.cos(a))
    required = 0.75 * halfW
    ratio = 2 * p / required
    max_angle = math.degrees(0.5 * math.asin(ratio)) if ratio < 1 else 45.0
    impossible = upper < required - 1e-8
    return {
        'projection_u': p, 'opening_deg': alpha, 'chest_halfwidth_u': halfW,
        'required_root_width_u': required,
        'all_edge_lengths_root_width_upper_bound_u': upper,
        'necessary_opening_upper_bound_deg_within_0_30': min(30.0, max_angle),
        'fixed_opening_proven_infeasible_for_proposed_width': impossible,
        'scope': 'Necessary root-width condition only. A non-rejection is not full feasibility.',
        'proof': 'W_root <= min(S/cos(alpha), P/(sin(alpha)*cos(alpha))); translation cannot enlarge this plane section.',
        'proposed_threshold_not_anatomical_standard': True,
    }


def measure_input_vector(x: np.ndarray | list, dim: list, p: float,
                         alpha: float | None = None) -> tuple[np.ndarray, dict, dict]:
    """Independent analytic candidate constraints in chest top/front coordinates."""
    if alpha is not None:
        edge, pitch, anchor, q = map(float, x)
        opening = float(alpha)
    else:
        edge, pitch, anchor, q, opening = map(float, x)
    halfwidth, height, depth = map(float, dim)
    ar, pr = np.radians([opening, pitch])
    # Exact target projection, no resize/clamp applied after the search.
    d = edge * math.cos(ar) * math.cos(pr) - float(p)
    matrix = Rotation.from_euler('xyz', [-pitch, -opening, 0], degrees=True).as_matrix()
    vertices = (UNIT_CORNERS * edge) @ matrix.T + [anchor, -q, d]
    low, high = np.array([-halfwidth, -height, 0]), np.array([halfwidth, 0, depth])
    root, inside, outside = _section(vertices), _clip(vertices, front=False), _clip(vertices, front=True)
    constraints = [
        d - GEOMETRY_BUFFER_U, q - GEOMETRY_BUFFER_U,
        min(vertices[:, 1]) + height - GEOMETRY_BUFFER_U,
        -max(vertices[:, 1]) - GEOMETRY_BUFFER_U,
        depth - max(vertices[:, 2]) - GEOMETRY_BUFFER_U,
    ]
    faces = np.vstack([vertices[ROOT_IDS], vertices[DOWN_IDS]])
    constraints.extend([float(np.min(faces - low)) - GEOMETRY_BUFFER_U,
                        float(np.min(high - faces)) - GEOMETRY_BUFFER_U])
    side_clearance = halfwidth - max(abs(inside[:, 0])) if len(inside) else -100.0
    constraints.append(side_clearance - SIDE_BUFFER_U)
    constraints.append(min(outside[:, 0]) - 0.04 if len(outside) else -100.0)
    if len(root) >= 3:
        width, root_height = np.ptp(root[:, 0]), np.ptp(root[:, 1])
        returned, started = min(root[:, 1]) + height, -max(root[:, 1])
        constraints.extend([
            width - 0.75 * halfwidth - SCREEN_BUFFER_U,
            root_height - 0.60 * height - SCREEN_BUFFER_U,
            0.30 * height - returned - SCREEN_BUFFER_U,
            0.25 * height - started - SCREEN_BUFFER_U,
        ])
    else:
        width = root_height = 0.0
        returned, started = height, height
        constraints.extend([-100.0] * 4)
    inputs = dict(edge_u=edge, yaw_deg=opening, pitch_deg=pitch,
                  anchor_x_u=anchor, top_clearance_u=q, front_inset_u=d)
    metrics = {
        'root_width_over_chest_halfwidth': float(width / halfwidth),
        'root_height_over_chest_height': float(root_height / height),
        'return_height_above_bottom_over_chest_height': float(returned / height),
        'start_depth_below_top_over_chest_height': float(started / height),
        'projection_u': float(p), 'side_clearance_u': float(side_clearance),
        'minimum_search_constraint_u': float(min(constraints)),
    }
    return np.asarray(constraints, float), inputs, metrics


def solve(dim: list, p: float, orig: dict, alpha: float | None,
          prefer_broad: bool = True) -> dict[str, Any] | None:
    """Return an explicit alternative candidate or None; no model mutation.

    Try the original opening in a separate first call.  Call with alpha=None
    only to propose a visibly disclosed different opening.  The caller must
    retain the failed original inputs and the exact target projection.
    """
    dim = list(map(float, dim)); p = float(p)
    if len(dim) != 3 or not all(math.isfinite(v) and v > 0 for v in dim + [p]):
        raise ValueError('Positive finite half-width, height, depth, projection required.')
    halfwidth, height, depth = dim
    original_opening = float(orig['yaw_deg'])
    if alpha is not None:
        certificate = feasibility_root_width_bound(p, alpha, halfwidth)
        if certificate['fixed_opening_proven_infeasible_for_proposed_width']:
            return None
    original_pitch = float(orig['pitch_deg'])
    original_anchor = float(orig['anchor_x_u'])
    anchor_target = min(original_anchor, halfwidth * .09)
    minimum_edge = max(.5, .72 * halfwidth)
    maximum_edge = min(halfwidth * 1.3, height * 1.1, depth * 2)
    if maximum_edge <= minimum_edge:
        return None
    bounds = [(minimum_edge, maximum_edge), (25.0, 89.5),
              (.05, halfwidth * .3), (GEOMETRY_BUFFER_U, height * .8)]
    if alpha is None:
        bounds.append((.5, 15.0))

    def objective(x):
        _, inputs, metrics = measure_input_vector(x, dim, p, alpha)
        edge_cost = ((inputs['edge_u'] - float(orig['edge_u'])) / 2)**2
        pitch_cost = ((inputs['pitch_deg'] - original_pitch) / 15)**2
        anchor_cost = ((inputs['anchor_x_u'] - anchor_target) / .2)**2
        opening_cost = ((inputs['yaw_deg'] - original_opening) / 8)**2
        return_cost = ((metrics['return_height_above_bottom_over_chest_height'] - .175) / .25)**2
        if prefer_broad:
            # Goals, not additional gates: seek a broad root without declaring
            # a numerically optimal silhouette visually accepted.
            breadth_cost = 4 * (metrics['root_width_over_chest_halfwidth'] - .90)**2
            height_cost = 4 * (metrics['root_height_over_chest_height'] - .79)**2
            return .025 * edge_cost + .025 * pitch_cost + .25 * anchor_cost + .20 * opening_cost + return_cost + breadth_cost + height_cost
        return edge_cost + .015 * pitch_cost + .25 * anchor_cost + .08 * opening_cost + return_cost

    initial_edge = max(.75 * halfwidth * math.cos(math.radians(original_opening)) + .01,
                       float(orig['edge_u']))
    best = None
    starts = [(original_pitch, original_opening), (80.0, 8.0), (75.0, 4.0),
              (78.0, 1.0), (60.0, 8.0), (50.0, 8.0), (84.0, 2.0)]
    for pitch0, opening0 in starts:
        edge0 = min(maximum_edge, max(minimum_edge, initial_edge))
        q0 = max(.01, height * .825 - edge0 / math.sin(math.radians(pitch0)))
        x0 = [edge0, pitch0, anchor_target, q0] + ([] if alpha is not None else [opening0])
        result = minimize(objective, x0, method='SLSQP', bounds=bounds,
                          constraints=[{'type': 'ineq', 'fun': lambda x: measure_input_vector(x, dim, p, alpha)[0]}],
                          options={'maxiter': 240, 'ftol': 1e-10})
        constraints, inputs, metrics = measure_input_vector(result.x, dim, p, alpha)
        if min(constraints) >= -1e-8 and (best is None or float(result.fun) < best['cost']):
            best = {
                'inputs': inputs, 'metrics': metrics, 'cost': float(result.fun),
                'optimizer_reported_success': bool(result.success),
                'requested_projection_u': p, 'projection_preserved': True,
                'opening_mode': 'EXPLICIT_FIXED_OPENING' if alpha is not None else 'EXPLICIT_ALTERNATE_OPENING',
                'input_changes': {k: {'before': float(orig[k]), 'after': v}
                                  for k, v in inputs.items() if abs(v - float(orig[k])) > 1e-8},
                'search_is_not_automatic_runtime_adjustment': True,
                'appearance_gate': 'REVIEW_REQUIRED', 'formal_adoption': False,
                'contacts_not_tested_by_solver': True,
                'search_buffers_u': {'geometry': GEOMETRY_BUFFER_U,
                                     'screen': SCREEN_BUFFER_U, 'flank': SIDE_BUFFER_U},
            }
    return best
