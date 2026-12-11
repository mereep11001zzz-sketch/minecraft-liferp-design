#!/usr/bin/env python3
"""Independent read-only BODY-R3 audit of saved model files.

No R3 authoring module is imported. The inherited independent SAT/contact and
UV checker is reused, while R3 comparisons and articulated-pose invariants are
evaluated directly from saved cuboids. This verifies finite design examples,
not physics, clinical measures, continuous parameters, or animation.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

EDITION = Path(__file__).resolve().parents[1]
R2 = EDITION.parent / 'body-r2'
R1 = EDITION.parent / 'body-r1'
REPO = next(p for p in EDITION.parents if (p / '.git').exists())
BASE_COMMIT = 'bcd6fd3b6f571a9861508a8c9052da143069b232'
VERSION = 'P01-01-BODY-R3'
EPS = 1e-7
SEAM_TOLERANCE_U = .001  # 0.0625 mm; numerical tolerance on the 1u source grid.
spec = importlib.util.spec_from_file_location('r2_independent_review', R2 / 'tools/verify_review.py')
r2check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r2check)
geometry = r2check.geometry
load, digest = r2check.load, r2check.digest
body, size, vertices = r2check.body, r2check.size, r2check.vertices
same_geometry = r2check.same_geometry


def resolve(raw, preferred=EDITION):
    path = Path(raw)
    if path.is_absolute():
        return path
    for parent in (preferred, EDITION.parent, REPO, R2, R1):
        candidate = parent / path
        if candidate.exists():
            return candidate.resolve()
    raise FileNotFoundError(raw)


def archive_preservation():
    prefixes = [str(path.relative_to(REPO)) for path in (R1, R2)]
    output = subprocess.run(['git', 'ls-tree', '-r', BASE_COMMIT, '--', *prefixes],
                            cwd=REPO, capture_output=True, text=True, check=True).stdout
    checked, changed = 0, []
    for row in output.splitlines():
        meta, rel = row.split('\t', 1)
        expected = meta.split()[2]
        path = REPO / rel
        if not path.exists() or geometry.git_blob_sha(path) != expected:
            changed.append(rel)
        checked += 1
    return {'base_commit': BASE_COMMIT, 'checked_tracked_files': checked,
            'changed_files': changed, 'pass': not changed}


def update_scope(cases):
    prior = {row['id']: row for row in load(R2 / 'data/cases.json')['cases']}
    now = {row['id']: row for row in cases}
    errors, rows, changed, inherited = [], [], [], []
    if len(cases) != 72 or set(now) != set(prior):
        errors.append('The exact 72 saved case identities were not retained')
    for cid, case in now.items():
        if cid not in prior:
            continue
        old = prior[cid]
        ce, files = [], []
        for field in ('sex', 'age', 'parameters'):
            if case[field] != old[field]:
                ce.append('Original independent input changed: ' + field)
        if set(case['models']) != set(old['models']):
            ce.append('Saved measurement/T/seat-or-supine coverage changed')
        changed_geometry = False
        for pose, raw in case['models'].items():
            path, original_path = resolve(raw), resolve(old['models'][pose], R2)
            actual, original = load(path), load(original_path)
            current, previous = body(actual), body(original)
            altered = [name for name in current if not same_geometry(current[name], previous[name])]
            changed_geometry |= bool(altered)
            expected = case.get('model_files', {}).get(pose, {})
            if expected.get('sha256') != digest(path):
                ce.append('Model hash differs from current index: ' + pose)
            if set(current) != set(previous):
                ce.append('Element set changed: ' + pose)
            if any(current[name]['uuid'] != previous[name]['uuid'] for name in previous):
                ce.append('Element identity changed: ' + pose)
            # The revision changes surface envelopes, not the skeletal lengths.
            for name in previous:
                if not name.startswith('breast_') and abs(size(current[name])[1] - size(previous[name])[1]) > 1e-9:
                    ce.append('Non-bust local length changed: ' + pose + '/' + name)
            if pose in ('measurement', 'T'):
                for name in ('head', 'neck', 'leg_R_foot', 'leg_L_foot'):
                    if not same_geometry(current[name], previous[name]):
                        ce.append('Fixed head/neck/foot geometry changed: ' + pose + '/' + name)
            # Standard and large bust cubes are never scaled by composition.
            if case['sex'] == 'F' and case['parameters'].get('bust', 0) >= 0:
                for side in ('R', 'L'):
                    name = 'breast_' + side
                    if not np.allclose(size(current[name]), size(previous[name]), atol=1e-9, rtol=0):
                        ce.append('Standard/large breast local dimensions changed: ' + pose + '/' + name)
                    if not np.allclose(current[name]['rotation'], previous[name]['rotation'], atol=1e-9, rtol=0):
                        ce.append('Standard/large breast rotation changed: ' + pose + '/' + name)
            files.append({'pose': pose, 'path': str(path.relative_to(REPO)),
                          'sha256': digest(path), 'prior_sha256': digest(original_path),
                          'same_bytes': digest(path) == digest(original_path),
                          'changed_elements': altered})
        (changed if changed_geometry else inherited).append(cid)
        if not changed_geometry and any(not f['same_bytes'] for f in files):
            ce.append('Unaffected model was rewritten rather than referenced intact')
        rows.append({'id': cid, 'files': files, 'errors': ce, 'pass': not ce})
    return {'case_count': len(cases), 'changed_case_ids': changed,
            'unchanged_case_ids': inherited, 'changed_case_count': len(changed),
            'unchanged_case_count': len(inherited), 'cases': rows,
            'errors': errors, 'pass': not errors and all(r['pass'] for r in rows)}


def physical_uv_errors(model):
    errors=[]
    for part in model['elements']:
        x,y,z=size(part)
        for face,dimensions in [('north',(x,y)),('south',(x,y)),('east',(z,y)),
                                ('west',(z,y)),('up',(x,z)),('down',(x,z))]:
            expected=(8,8) if part['name']=='head' and face=='north' else tuple(
                max(1,int(math.floor(v+.5+1e-8))) for v in dimensions)
            uv=part['faces'][face]['uv']
            actual=(abs(uv[2]-uv[0]),abs(uv[3]-uv[1]))
            if actual!=expected:
                errors.append('UV pixel budget differs from actual physical face: '+part['name']+'/'+face)
    return errors


def projected_joint_face_gap(upper, lower):
    """Measure a visible air wedge between mating bottom/top box faces.

    SAT proves some overlap, not a covered seam. Project each actual mating
    face into XZ, clip their convex quadrilaterals, then evaluate vertical
    separation at every intersection vertex. Each face is an affine Y(X,Z)
    plane, so the maximum on this convex region occurs at a vertex. This is a
    local surface-closure check for these near-upright static joints, not COM.
    Overhanging portions outside the shared face footprint are not gaps.
    """
    def face(part, bottom):
        x0,y0,z0=part['from'];x1,y1,z1=part['to'];y=y0 if bottom else y1
        local=np.array([[x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z1]])
        r=geometry.basis(part);o=np.asarray(part['origin'],float)
        world=(local-o)@r.T+o;poly=world[:,[0,2]]
        area=sum(poly[i,0]*poly[(i+1)%4,1]-poly[(i+1)%4,0]*poly[i,1] for i in range(4))
        if area<0:poly=poly[::-1]
        normal=r[:,1];constant=float(normal@world[0])
        return poly,normal,constant
    def cross(a,b):return a[0]*b[1]-a[1]*b[0]
    a,an,ac=face(upper,True);b,bn,bc=face(lower,False)
    if min(abs(an[1]),abs(bn[1]))<1e-6:
        return {'applicable':False,'reason':'mating face nearly vertical to XZ projection'}
    poly=[p.copy() for p in a]
    for i in range(len(b)):
        clip0,clip1=b[i],b[(i+1)%len(b)];edge=clip1-clip0
        current=poly;poly=[]
        if not current:break
        start=current[-1];ds=cross(edge,start-clip0)
        for end in current:
            de=cross(edge,end-clip0)
            if (ds>=-1e-10)!=(de>=-1e-10):
                t=ds/(ds-de);poly.append(start+t*(end-start))
            if de>=-1e-10:poly.append(end)
            start,ds=end,de
    if not poly:
        return {'applicable':True,'shared_projected_face':False,
                'maximum_air_gap_u':None,'vertices':[]}
    poly=np.unique(np.asarray(poly).round(11),axis=0)
    gaps=[]
    for x,z in poly:
        uy=(ac-an[0]*x-an[2]*z)/an[1]
        ly=(bc-bn[0]*x-bn[2]*z)/bn[1]
        gaps.append({'xz_u':[float(x),float(z)],'upper_bottom_y_u':float(uy),
                     'lower_top_y_u':float(ly),'air_gap_u':float(uy-ly)})
    return {'applicable':True,'shared_projected_face':True,
            'maximum_air_gap_u':max(r['air_gap_u'] for r in gaps),'vertices':gaps}


def comparisons(cases):
    lookup = {c['id']: c for c in cases}
    rows = []
    for sex in ('M', 'F'):
        ids = [sex + '-mass-' + suffix for suffix in ('ll', 'hl', 'lh', 'hh')]
        parts = {suffix: body(load(resolve(lookup[sex + '-mass-' + suffix]['models']['measurement'])))
                 for suffix in ('ll', 'hl', 'lh', 'hh')}
        errors, metrics = [], []
        baseline = parts['ll']
        for suffix, current in parts.items():
            case = lookup[sex + '-mass-' + suffix]
            if any(value for key, value in case['parameters'].items() if key not in ('muscle', 'flesh')):
                errors.append('Matrix changes an input other than muscle/flesh')
            for name in baseline:
                if not name.startswith('breast_') and abs(size(current[name])[1] - size(baseline[name])[1]) > 1e-9:
                    errors.append('Matrix stature/local lengths differ: ' + name)
                if not np.allclose(current[name]['rotation'], baseline[name]['rotation'], atol=1e-9, rtol=0):
                    errors.append('Matrix posture differs: ' + name)
                if name in ('head', 'neck') or name.endswith('_foot'):
                    if not same_geometry(current[name], baseline[name]):
                        errors.append('Matrix head/neck/foot moved: ' + name)
                if name.startswith('hand_') and not np.allclose(size(current[name]), size(baseline[name]), atol=1e-9, rtol=0):
                    errors.append('Matrix hand dimensions differ: ' + name)
            if sex == 'F':
                for side in ('R', 'L'):
                    name = 'breast_' + side
                    # R2 rear-only support caps differ with torso depth; the
                    # visible front face is the bust-size comparison surface.
                    front = r2check.front_face(current[name]).copy()
                    ref = r2check.front_face(baseline[name]).copy()
                    front[:, 2] -= current['chest']['from'][2]
                    ref[:, 2] -= baseline['chest']['from'][2]
                    if geometry.same_vertices(front, ref) > 1e-9:
                        errors.append('Female matrix visible bust differs: ' + side)
                    if not np.allclose(size(current[name])[:2], size(baseline[name])[:2], atol=1e-9, rtol=0):
                        errors.append('Female matrix bust width/height differs: ' + side)
            metrics.append({'id': case['id'], 'muscle': case['parameters']['muscle'],
                            'flesh': case['parameters']['flesh'],
                            **{part + '_' + axis + '_u': float(size(current[part])[i])
                               for part, axis, i in [('chest','width',0),('chest','depth',2),
                                  ('abdomen','width',0),('abdomen','depth',2),
                                  ('pelvis','width',0),('pelvis','depth',2),
                                  ('arm_R_upper','width',0),('arm_R_upper','depth',2),
                                  ('leg_R_thigh','width',0),('leg_R_thigh','depth',2)]}})
        for lo, hi in (('ll', 'hl'), ('lh', 'hh')):
            for name in ('chest', 'arm_R_upper', 'arm_L_upper'):
                if size(parts[hi][name])[0] <= size(parts[lo][name])[0] + EPS:
                    errors.append('Muscle does not widen ' + name)
            for name in ('abdomen', 'pelvis'):
                if not same_geometry(parts[lo][name], parts[hi][name]):
                    errors.append('Muscle changes fat-only abdomen/pelvis: ' + name)
        for lo, hi in (('ll', 'lh'), ('hl', 'hh')):
            for name in ('abdomen', 'pelvis'):
                for axis in (0, 2):
                    if size(parts[hi][name])[axis] <= size(parts[lo][name])[axis] + EPS:
                        errors.append('Fat fails to increase width/depth: ' + name)
                if not parts[hi][name]['from'][2] < parts[lo][name]['from'][2] - EPS:
                    errors.append('Fat has no front envelope increase: ' + name)
                if not parts[hi][name]['to'][2] > parts[lo][name]['to'][2] + EPS:
                    errors.append('Fat has no rear envelope increase: ' + name)
            if size(parts[hi]['leg_R_thigh'])[2] <= size(parts[lo]['leg_R_thigh'])[2] + EPS:
                errors.append('Fat has no thigh depth increase')
        rows.append({'id': sex + '-muscle-fat-matrix', 'case_ids': ids,
                     'metrics': metrics, 'female_hidden_rear_support_note':
                     'Per-source R2 rear support caps are preserved; visible front shape is fixed.' if sex == 'F' else None,
                     'errors': sorted(set(errors)), 'pass': not errors})
    for name, ids in [
            ('standard-thorax', ['F-bust-small', 'F-standard', 'F-bust-large']),
            ('thin-thorax', ['F-thin-bust-small', 'F-thorax-low', 'F-thin-bust-large']),
            ('lean', ['F-lean-bust-small', 'F-lean', 'F-lean-bust-large'])]:
        bodies = [body(load(resolve(lookup[cid]['models']['measurement']))) for cid in ids]
        small, standard, large = bodies
        errors = []
        before_case = next(c for c in load(R2 / 'data/cases.json')['cases'] if c['id'] == ids[0])
        before = body(load(resolve(before_case['models']['measurement'], R2)))
        for side in ('R', 'L'):
            part = 'breast_' + side
            if not size(small[part])[0] < size(standard[part])[0] - EPS:
                errors.append('Small bust is not narrower than standard: ' + side)
            if not size(small[part])[0] < size(before[part])[0] - EPS:
                errors.append('Small bust width was not reduced from R2: ' + side)
            inner = 'from' if side == 'R' else 'to'
            if abs(small[part][inner][0] - before[part][inner][0]) > EPS:
                errors.append('Small bust central edge moved: ' + side)
        gap = small['breast_R']['from'][0] - small['breast_L']['to'][0]
        source_gap = before['breast_R']['from'][0] - before['breast_L']['to'][0]
        if abs(gap - source_gap) > EPS:
            errors.append('Small bust central gap widened')
        for current in (small, large):
            for part in standard:
                if not part.startswith('breast_') and not same_geometry(current[part], standard[part]):
                    errors.append('Bust comparison changes another body part: ' + part)
        projections = [float(current['chest']['from'][2] - vertices(current['breast_R'])[:,2].min()) for current in bodies]
        if not projections[0] < projections[1] < projections[2]:
            errors.append('Bust projection is not ordered small/standard/large')
        rows.append({'id': 'small-bust-' + name, 'case_ids': ids,
                     'small_width_u': float(size(small['breast_R'])[0]),
                     'standard_width_u': float(size(standard['breast_R'])[0]),
                     'central_gap_u': gap, 'R2_central_gap_u': source_gap,
                     'front_projection_small_standard_large_u': projections,
                     'errors': sorted(set(errors)), 'pass': not errors})
    return rows


def measurement_ledger(cases):
    indexed = {r['case_id']:r for r in load(EDITION/'data/measurements.json')['values']}
    rows = []
    for case in cases:
        cid=case['id'];parts=body(load(resolve(case['models']['measurement'])))
        allpoints=np.concatenate([vertices(p) for p in parts.values()])
        feet=np.concatenate([vertices(parts['leg_R_foot']),vertices(parts['leg_L_foot'])])
        fingers=np.concatenate([vertices(p) for name,p in parts.items()
                                if name.startswith('hand_R_') and not name.endswith('palm')])
        height=float(allpoints[:,1].max());head=size(parts['head'])[1]
        actual={
            'height_or_recumbent_length_u':height,'height_or_recumbent_length_m':height/16,
            'head_u':float(head),'head_count':float(height/head),
            'shoulder_anchor_y_u':parts['arm_R_upper']['origin'][1],
            'shoulder_anchor_span_u':parts['arm_R_upper']['origin'][0]-parts['arm_L_upper']['origin'][0],
            'eye_reference_y_u':parts['head']['to'][1]-3.5*head/8,
            'waist_top_y_u':parts['pelvis']['to'][1],
            'hip_anchor_y_u':parts['leg_R_thigh']['origin'][1],
            'design_inseam_u':parts['pelvis']['from'][1],
            'wrist_R_xyz_u':parts['hand_R_palm']['origin'],
            'palm_center_R_xyz_u':geometry.obb(parts['hand_R_palm'])[0].tolist(),
            'finger_lowest_y_u':float(fingers[:,1].min()),
            'body_outer_width_u':float(allpoints[:,0].max()-allpoints[:,0].min()),
            'body_outer_depth_u':float(allpoints[:,2].max()-allpoints[:,2].min()),
            'feet_outer_width_u':float(feet[:,0].max()-feet[:,0].min()),
            'foot_depth_u':float(size(parts['leg_R_foot'])[2]),
            'knee_y_u':parts['leg_R_shin']['to'][1],
        }
        for part,label in [('chest','chest'),('abdomen','abdomen'),('pelvis','pelvis'),('leg_R_thigh','thigh')]:
            actual[label+'_width_u']=float(size(parts[part])[0])
            actual[label+'_depth_u']=float(size(parts[part])[2])
        actual['thigh_length_u']=float(size(parts['leg_R_thigh'])[1])
        actual['shin_length_u']=float(size(parts['leg_R_shin'])[1])
        if 'seat' in case['models']:
            seated=body(load(resolve(case['models']['seat'])))
            surface=float(vertices(seated['leg_R_thigh'])[:,1].min())
            seated_head=float(vertices(seated['head'])[:,1].max())
            actual.update(seat_surface_y_u=surface,seated_head_y_u=seated_head,
                          sitting_height_u=seated_head-surface,
                          seat_upper_lift_u=seated_head-height+size(parts['leg_R_thigh'])[1])
        else:
            for k in ('seat_surface_y_u','seated_head_y_u','sitting_height_u','seat_upper_lift_u'):
                actual[k]=None
        errors=[];deltas={}
        if cid not in indexed:
            errors.append('Missing case measurement row')
        else:
            for key,value in actual.items():
                recorded=indexed[cid].get(key)
                if value is None or recorded is None:
                    if value is not recorded: errors.append(key+' missing/null differs from actual model')
                else:
                    error=float(np.max(np.abs(np.asarray(value)-np.asarray(recorded))))
                    if error>1e-7:
                        errors.append(key+' differs from actual saved model')
                        deltas[key]={'recorded':recorded,'actual':value,'max_error_u':error}
        rows.append({'case_id':cid,'checked_field_count':len(actual),
                     'mismatches':deltas,'errors':errors,'pass':not errors})
    return {'rows':rows,'pass':all(r['pass'] for r in rows)}


def presentation_model_bindings(cases):
    """Ensure updated shapes cannot silently remain old in a repeated figure."""
    lookup={c['id']:c for c in cases};rows=[]
    diagnostics=load(EDITION/'data/uv-diagnostics.json')['models']
    for item in diagnostics:
        path=resolve(item['model_path']);model=load(path);parts=body(model)
        source_path=resolve(lookup[item['case_id']]['models']['T'])
        source=body(load(source_path));errors=[]
        if item['sha256']!=digest(path):errors.append('Diagnostic indexed hash differs')
        if set(parts)!=set(source) or any(not same_geometry(parts[n],source[n]) for n in source):
            errors.append('UV diagnostic shape differs from current T body')
        errors.extend(r2check.uv_errors(model));errors.extend(physical_uv_errors(model))
        rows.append({'id':item['case_id']+'-'+item['variant'],'path':str(path.relative_to(REPO)),
                     'model_sha256':digest(path),'current_body_sha256':digest(source_path),
                     'errors':errors,'pass':not errors})
    bound=[];pose_manifest=load(EDITION/'data/postures.json')
    postures={p['id']:p for p in pose_manifest['poses']}
    for job in load(EDITION/'data/render-jobs.json')['jobs']:
        cid=job['id'];pose='measurement';expected=None
        if cid in postures:expected=resolve(postures[cid]['model_path'])
        else:
            suffixed=False
            for suffix,key in [('-play','measurement'),('-T','T'),('-seat','seat')]:
                if cid.endswith(suffix):cid=cid[:-len(suffix)];pose=key;suffixed=True;break
            for prefix in ('bustdetail-','detail-'):
                if cid.startswith(prefix):cid=cid[len(prefix):]
            if cid in lookup:
                if not suffixed and lookup[cid]['age']<3:pose='supine'
                expected=resolve(lookup[cid]['models'][pose])
        if expected is not None:
            actual=resolve(job['model_path'],REPO)
            good=actual==expected
            bound.append({'id':job['id'],'expected_path':str(expected.relative_to(REPO)),
                          'actual_path':str(actual.relative_to(REPO)),'pass':good})
    return {'UV_diagnostics':rows,'current_figure_jobs':bound,
            'pass':all(row['pass'] for row in rows+bound)}


def posture_reviews(cases, allowances, require_complete=True):
    manifest = load(EDITION / 'data/postures.json')
    rows, errors = [], []
    expected = {(sex, shape, pose) for sex in ('M', 'F') for shape in ('standard', 'lean', 'flesh-high')
                for pose in ('natural', 'upright', 'forward', 'imposing', 'weight_shift', 'braced')}
    # Pose aliases are metadata names, not an excuse to omit requested states.
    pose_alias = {'weight':'weight_shift', 'one_leg':'weight_shift', 'weight-shift':'weight_shift',
                  'chest_out':'imposing', 'intimidating':'imposing', 'brace':'braced'}
    actual_set = {(row['sex'], row['body_case'], pose_alias.get(row['posture_key'], row['posture_key']))
                  for row in manifest['poses']}
    if require_complete and actual_set != expected:
        errors.append('Six requested poses x two sexes x three body cases are incomplete: ' + str(sorted(expected-actual_set)))
    cases_by_id = {c['id']: c for c in cases}
    for item in manifest['poses']:
        path = resolve(item['model_path'])
        source_path = resolve(item['source_model'])
        actual_model, source_model = load(path), load(source_path)
        current, source = body(actual_model), body(source_model)
        err, contacts, joints, soles = [], [], [], {}
        case = cases_by_id[item['source_body_case']]
        if source_path != resolve(case['models']['measurement']):
            err.append('Pose uses a stale body edition')
        if item['model_sha256'] != digest(path) or item['source_sha256'] != digest(source_path):
            err.append('Posture manifest hash mismatch')
        if set(current) != set(source):
            err.append('Posture part set changed')
        maximum_size_error = max(float(np.abs(size(current[n])-size(source[n])).max()) for n in source)
        if maximum_size_error > 1e-9:
            err.append('Posture changes local body dimensions')
        if any(current[n]['uuid'] != source[n]['uuid'] or current[n]['faces'] != source[n]['faces'] for n in source):
            err.append('Posture changes element IDs or UVs')
        if actual_model['textures'] != source_model['textures'] or actual_model['resolution'] != source_model['resolution']:
            err.append('Posture changes embedded texture or resolution')
        rotation = Rotation.from_euler('xyz', current['head']['rotation'], degrees=True).as_matrix()
        forward, up = rotation @ [0.,0.,-1.], rotation @ [0.,1.,0.]
        if not np.allclose(forward, [0,0,-1], atol=1e-9, rtol=0) or not np.allclose(up, [0,1,0], atol=1e-9, rtol=0):
            err.append('Head does not face forward with horizontal gaze and level chin')
        if not np.allclose(item['landmarks']['eye_forward_vector'], forward, atol=1e-9, rtol=0):
            err.append('Annotation gaze vector differs from actual head orientation')
        if not item.get('support_label_ja'):
            err.append('Missing Japanese support-foot description')
        for side in ('R', 'L'):
            points = vertices(current['leg_' + side + '_foot'])
            bottom = points[np.abs(points[:,1]-points[:,1].min()) < EPS]
            ok = len(bottom) == 4 and bool(np.abs(bottom[:,1]).max() < EPS)
            soles[side] = {'bottom_corner_count': len(bottom), 'min_y_u':float(points[:,1].min()),
                           'max_sole_y_u':float(bottom[:,1].max()), 'flat_on_floor':ok}
            if not ok:
                err.append('Foot does not have four-corner floor contact: ' + side)
        required = geometry.required_joints(current)
        adjacent = {frozenset(p) for p in required}
        for first, second in required:
            overlap = geometry.sat_overlap(current[first], current[second])
            dim = geometry.contact_dimension(current[first], current[second]) if abs(overlap) <= EPS else 3 if overlap > EPS else -1
            connected = overlap >= -EPS and dim >= 2
            joints.append({'parts':[first,second], 'sat_overlap_u':overlap,
                           'contact_dimension':dim, 'connected':connected})
            if not connected:
                err.append('Posture gap or point/edge joint: ' + first + '/' + second)
        for first, second in itertools.combinations(current, 2):
            if frozenset((first,second)) in adjacent:
                continue
            if any(first.startswith('hand_'+side+'_') and second.startswith('hand_'+side+'_') for side in ('R','L')):
                continue
            overlap = geometry.sat_overlap(current[first], current[second])
            if overlap <= EPS:
                continue
            previous = geometry.sat_overlap(source[first], source[second])
            allowance = geometry.find_allowance(case, 'measurement', (first,second), overlap, allowances)
            explicit = item.get('collision_allowances', [])
            if allowance is None:
                allowance = geometry.find_allowance(case, 'static_posture', (first,second), overlap, explicit)
            contacts.append({'parts':[first,second], 'sat_overlap_u':overlap,
                             'source_sat_u':previous, 'change_u':overlap-previous,
                             'declared_limit_u':allowance['max_sat_overlap_u'] if allowance else None,
                             'reason':allowance['reason'] if allowance else None})
            if allowance is None:
                err.append('Undeclared posture nonadjacent overlap: '+first+'/'+second+f' {overlap:.6g}u')
        seam_rows=[]
        vertical_seams=[('head','neck'),('neck','chest'),('chest','abdomen'),('abdomen','pelvis')]
        for side in ('R','L'):
            vertical_seams += [('pelvis','leg_'+side+'_thigh'),
                               ('leg_'+side+'_thigh','leg_'+side+'_shin'),
                               ('leg_'+side+'_shin','leg_'+side+'_foot')]
        for upper,lower in vertical_seams:
            closure=projected_joint_face_gap(current[upper],current[lower])
            seam_rows.append({'parts':[upper,lower],**closure})
            if closure['applicable'] and closure.get('maximum_air_gap_u') is not None and closure['maximum_air_gap_u']>SEAM_TOLERANCE_U:
                err.append('Air wedge between mating faces: '+upper+'/'+lower+f" {closure['maximum_air_gap_u']:.6g}u")
        rows.append({'id':item['id'], 'path':str(path.relative_to(REPO)),
                     'sha256':digest(path), 'source_path':str(source_path.relative_to(REPO)),
                     'source_sha256':digest(source_path), 'maximum_local_size_error_u':maximum_size_error,
                     'head_forward_world':forward.tolist(), 'head_up_world':up.tolist(),
                     'support_label_ja':item.get('support_label_ja'), 'soles':soles,
                     'required_joints':joints, 'nonadjacent_contacts':contacts,
                     'mating_face_closure':seam_rows,
                     'mating_face_gap_tolerance_u':SEAM_TOLERANCE_U,
                     'scope_note':'Support-weight impression requires figure review; no physical center-of-mass claim.',
                     'errors':err, 'pass':not err})
    return {'count':len(rows), 'coverage_errors':errors, 'rows':rows,
            'pass':not errors and all(r['pass'] for r in rows)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--body-only', action='store_true')
    parser.add_argument('--output', type=Path, default=EDITION/'proof/revision-geometry-audit.json')
    args = parser.parse_args()
    manifest = load(EDITION/'data/cases.json')
    cases, allowances = manifest['cases'], manifest['collision_allowances']
    sources = r2check.frozen_inputs()
    preservation = archive_preservation()
    scope = update_scope(cases)
    rows, size_mismatches = [], []
    for case in cases:
        initial = None
        for pose, raw in case['models'].items():
            path = resolve(raw)
            model=load(path)
            row=r2check.model_review(case, pose, path, allowances)
            row['errors'].extend(physical_uv_errors(model))
            row['pass']=not row['errors']
            rows.append(row)
            current = body(model)
            if initial is None:
                initial = current
            elif any(not np.allclose(size(current[n]), size(initial[n]), atol=1e-9, rtol=0) for n in initial):
                size_mismatches.append(case['id']+'/'+pose)
    comparison_rows = comparisons(cases)
    measurement_rows = measurement_ledger(cases)
    bindings = presentation_model_bindings(cases)
    poses = None if args.body_only else posture_reviews(cases, allowances)
    failures = [row['case_id']+'/'+row['pose'] for row in rows if not row['pass']]
    failures += [row['id'] for row in comparison_rows if not row['pass']]
    if not all(row['pass'] for row in sources): failures.append('frozen-inputs')
    if not preservation['pass']: failures.append('R1-R2-archive-preservation')
    if not scope['pass']: failures.append('selective-update-scope')
    if size_mismatches: failures.append('case-pose-local-size-invariance')
    if not measurement_rows['pass']: failures.append('measurement-ledger')
    if not bindings['pass']: failures.append('presentation-current-model-bindings')
    if poses and not poses['pass']:
        failures += [row['id'] for row in poses['rows'] if not row['pass']]
        failures += poses['coverage_errors']
    report = {'version':VERSION, 'status':'FAIL' if failures else 'PASS',
              'scope':'Saved 72 body cases and requested static examples only. No continuous-domain, physical COM, motion, clinical, engine, or formal-adoption claim.',
              'method':'Saved bbmodels independently reread; no R3 authoring modules imported; scipy world rotations and inherited independent OBB/SAT/face-contact routines.',
              'base_commit':BASE_COMMIT, 'case_manifest_sha256':digest(EDITION/'data/cases.json'),
              'posture_manifest_sha256':digest(EDITION/'data/postures.json') if poses else None,
              'verifier_sha256':digest(__file__), 'case_count':len(cases), 'model_count':len(rows),
              'posture_count':poses['count'] if poses else 0, 'body_only_run':args.body_only,
              'immutable_inputs':sources, 'archive_preservation':preservation,
              'selective_updates':scope, 'case_pose_size_mismatches':size_mismatches,
              'model_reviews':rows, 'comparison_reviews':comparison_rows,
              'measurement_ledger':measurement_rows,
              'presentation_model_bindings':bindings,
              'posture_reviews':poses, 'failures':failures}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(json.dumps({key:report[key] for key in ('status','case_count','model_count','posture_count','failures')},ensure_ascii=False))
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
