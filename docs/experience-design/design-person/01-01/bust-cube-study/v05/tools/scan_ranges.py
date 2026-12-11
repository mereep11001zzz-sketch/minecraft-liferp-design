#!/usr/bin/env python3
"""Numerical input-domain slices, independently measured with saved-law geometry.

The authoring function supplies requested in-memory cubes; verify_saved rebuilds
their geometry independently. This script never saves additional bbmodels or
substitutes valid values for failed inputs. Finite scans are labelled as such.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import build_study as authoring
from verify_saved import evaluate_model

HERE = Path(__file__).resolve().parents[1]
COARSE_STEP_U = .02
BISECTION_TOLERANCE_U = 1e-7
CACHE = {}


def compact(result):
    return {'geometric_pass': result['geometric_pass'], 'failures': result['failures'],
            'measurements': result['measurements']}


def probe(body, inp):
    key = (body,) + tuple(round(inp[k], 12) for k in
                          ('projection_u', 'center_spacing_u', 'outward_deg', 'downward_deg'))
    if key not in CACHE:
        model, _ = authoring.trial(body, inp['projection_u'], inp['center_spacing_u'],
                                   inp['outward_deg'], inp['downward_deg'])
        CACHE[key] = compact(evaluate_model(model, inp))
    return CACHE[key]


def sliced_probe(body, variable, fixed, value):
    inp = {**fixed, variable: float(value)}
    return {'value': float(value), **probe(body, inp)}


def refine(body, variable, fixed, x0, x1, pass_at_x0):
    """Keep a failing/passing bracket without modifying the requested model."""
    while x1-x0 > BISECTION_TOLERANCE_U:
        mid = (x0+x1)/2
        status = sliced_probe(body, variable, fixed, mid)['geometric_pass']
        if status == pass_at_x0:
            x0 = mid
        else:
            x1 = mid
    return [float(x0), float(x1)]


def scan_slice(ident, body, variable, fixed, low, high):
    count = int(math.floor((high-low)/COARSE_STEP_U + 1e-10))
    values = [low+i*COARSE_STEP_U for i in range(count+1)]
    if values[-1] < high-1e-12:
        values.append(high)
    else:
        values[-1] = high
    records = [sliced_probe(body, variable, fixed, x) for x in values]
    intervals = []
    i = 0
    while i < len(records):
        if not records[i]['geometric_pass']:
            i += 1
            continue
        start = i
        while i+1 < len(records) and records[i+1]['geometric_pass']:
            i += 1
        end = i
        lower_bracket = None if start == 0 else refine(body, variable, fixed, values[start-1], values[start], False)
        upper_bracket = None if end == len(values)-1 else refine(body, variable, fixed, values[end], values[end+1], True)
        lower = low if lower_bracket is None else sum(lower_bracket)/2
        upper = high if upper_bracket is None else sum(upper_bracket)/2
        below = None if lower_bracket is None else sliced_probe(body, variable, fixed, lower_bracket[0]-1e-6)
        above = None if upper_bracket is None else sliced_probe(body, variable, fixed, upper_bracket[1]+1e-6)
        intervals.append({'lower_u': lower, 'upper_u': upper,
                          'lower_is_search_limit': lower_bracket is None,
                          'upper_is_search_limit': upper_bracket is None,
                          'lower_boundary_bracket_u': lower_bracket,
                          'upper_boundary_bracket_u': upper_bracket,
                          'below': below, 'above': above})
        i += 1
    failure_counts = {}
    for row in records:
        for failure in row['failures']:
            failure_counts[failure] = failure_counts.get(failure, 0)+1
    return {'id': ident, 'body': body, 'variable': variable, 'fixed_inputs': fixed,
            'search': {'minimum': low, 'maximum': high, 'coarse_step_u': COARSE_STEP_U,
                       'boundary_tolerance_u': BISECTION_TOLERANCE_U},
            'intervals': intervals, 'sample_count': len(records),
            'passing_sample_count': sum(r['geometric_pass'] for r in records),
            'failure_counts': failure_counts, 'coarse_samples': records}


def analytic_interpretations(body, outward, downward, spacing):
    source = json.loads(authoring.SOURCE_FILES[body].read_text())
    chest = next(e for e in source['elements'] if e['name'] == 'chest')
    depth = chest['to'][2]-chest['from'][2]
    width = chest['to'][0]-chest['from'][0]-authoring.NARROWING
    a, b = math.radians(outward), math.radians(downward)
    edge = authoring.S
    total_z_extent = edge*(abs(math.sin(a))+abs(math.cos(a)*math.sin(b))+abs(math.cos(a)*math.cos(b)))
    result = {'body': body, 'outward_deg': outward, 'downward_deg': downward,
              'center_spacing_u': spacing, 'chest_depth_u': depth, 'chest_width_u': width,
              'cube_total_z_extent_u': total_z_extent,
              'back_clearance_formula': 'chest_depth + projection - cube_total_z_extent',
              'no_back_breakout_requires_projection_at_least_u': total_z_extent-depth,
              'cube_total_y_extent_u': edge*(abs(math.cos(b))+abs(math.sin(b)))}
    if outward == 0 and 0 < downward < 90:
        upper = edge*math.sin(b)
        result.update({'pure_down_lower_root_requires_projection_at_most_u': upper,
                       'pure_down_no_back_vs_lower_interval_exists': total_z_extent-depth <= upper+1e-12,
                       'pure_down_condition_equivalent': 'cube_edge*cos(downward) <= chest_depth',
                       'scope': 'For this centered placement with the cube Y span inside chest Y bounds; other checks still apply.'})
    if downward == 0 and 0 < outward < 90:
        threshold = ((width-spacing)/2+edge/2*(math.cos(a)-math.sin(a)))*math.tan(a)
        result.update({'outward_anterior_outer_threshold_u': threshold,
                       'outward_anterior_outer_condition': 'Diagnostic only, not a validity gate: projection > threshold, provided the required outer edge lies on the north-face clipping segment',
                       'north_outer_vertex_becomes_exposed_at_projection_u': edge*math.sin(a)})
    return result


def main():
    manifest = json.loads((HERE/'data/cases.json').read_text())
    independent = json.loads((HERE/'data/independent-geometry.json').read_text())
    slices, analytic = [], []
    settings = [('outward', 8., 0., 3.2), ('downward', 0., 15., 3.2), ('mixed', 8., 15., 2.7)]
    for body in ('standard', 'lean', 'thin'):
        for label, outward, downward, spacing in settings:
            fixed = {'center_spacing_u': spacing, 'outward_deg': outward, 'downward_deg': downward}
            search_upper = 3.6 if label == 'outward' else 2.0
            slices.append(scan_slice(f'{body}-{label}-projection', body, 'projection_u', fixed, .01, search_upper))
            analytic.append(analytic_interpretations(body, outward, downward, spacing))
            print(f'Scanned {body} {label}', flush=True)
    for p in (.32, .64, .96):
        fixed = {'projection_u': p, 'outward_deg': 8., 'downward_deg': 15.}
        slices.append(scan_slice(f'standard-mixed-opening-p{p:.2f}', 'standard', 'center_spacing_u', fixed, 2.2, 3.5))
    # Reuse exactly the standard inputs that passed, with each saved anatomy.
    transfers = []
    passed = [r for r in independent['cases'] if r['body'] == 'standard' and r['geometric_pass']]
    for case in passed:
        for body in ('lean', 'thin'):
            transfers.append({'source_case_id': case['id'], 'body': body, 'input': case['input'],
                              'mode': 'numeric only; no derivative bbmodel saved', **probe(body, case['input'])})
    # Face directions are explicit inputs at all intermediate points. The
    # diagonal path varies both deliberately; it is not size-angle coupling.
    angle_probes = []
    for spacing in (2.7, 3.2):
        for label in ('outward_at_down15', 'downward_at_out8', 'deliberate_diagonal'):
            for t in (0., .25, .5, .75, 1.):
                outward = 8*t if label != 'downward_at_out8' else 8.
                downward = 15*t if label != 'outward_at_down15' else 15.
                inp = {'projection_u': .64, 'center_spacing_u': spacing,
                       'outward_deg': outward, 'downward_deg': downward}
                result = probe('standard', inp)
                angle_probes.append({'series': label, 't': t, 'body': 'standard', 'input': inp, **result})
    max_errors = {key: max(abs(r['measurements'][key]-r['input'][key]) for r in angle_probes)
                  for key in ('projection_u', 'center_spacing_u', 'outward_deg', 'downward_deg')}
    output = {'edition': manifest['edition'],
              'method': 'Requested in-memory authoring inputs; independent halfspace/ray measurement; 0.02u coarse slices and 1e-7u transition brackets',
              'source_register': manifest['source_register'],
              'independent_saved_audit_sha256': hashlib.sha256((HERE/'data/independent-geometry.json').read_bytes()).hexdigest(),
              'slices': slices, 'analytic_interpretations': analytic, 'transfers': transfers,
              'angle_continuity': {'probes': angle_probes, 'maximum_input_measurement_errors': max_errors},
              'unique_probe_count': len(CACHE),
              'limits': [
                  'A finite set of one-dimensional slices is not a certification of the entire four-dimensional parameter space.',
                  'Scan endpoints 0.01u, 2.0u and 3.6u are investigation extents, not standard values or hard model limits.',
                  'Intervals narrower than the 0.02u coarse step, disconnected islands between samples, and unscanned orientations are not excluded by this search.',
                  'Transition values are numerical brackets with a 1e-7u width and the independent geometry tolerance of 1e-8u. Strict positive margins are not rounded into acceptance.',
                  'Below/above records identify conditions that fail immediately outside each located interval; they are not alternate clamped outputs.',
                  'Lean/thin use the identical edge, projection, center spacing and face angles, with only each saved chest front/depth/width and fixed body anatomy as context.',
                  'Lean/thin transfers are numeric in-memory diagnostics; no derivative editable model, illustration or formal adoption is made after the standard visual failure.',
                  'North-face exposed area is distinguished from the face-center position. A negative center projection does not mean the entire face is buried.',
                  'Frontal outboard includes side strips outside the chest X footprint; anterior_outboard_u is a separate stricter diagnostic and is not a validity gate.',
              ]}
    (HERE/'data/ranges.json').write_text(json.dumps(output, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({'unique_probe_count': len(CACHE),
                      'intervals': {s['id']: [[i['lower_u'], i['upper_u']] for i in s['intervals']] for s in slices},
                      'transfers_passed': sum(r['geometric_pass'] for r in transfers),
                      'transfers_total': len(transfers), 'max_input_errors': max_errors}, ensure_ascii=False))


if __name__ == '__main__':
    main()
