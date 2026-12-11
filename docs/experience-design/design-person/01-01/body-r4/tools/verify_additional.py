#!/usr/bin/env python3
"""Read-only independent audit of saved BODY-R4 finite comparison models.

No R4 authoring code is imported. Actual oriented cuboids, UUIDs, UV faces,
comparison controls and fixed-input hashes are checked from saved files.
The audit applies to listed finite samples, not the full continuous domain.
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
import sys

import numpy as np
from scipy.spatial.transform import Rotation

EDITION = Path(__file__).resolve().parents[1]
R3 = EDITION.parent / 'body-r3'
R2 = EDITION.parent / 'body-r2'
R1 = EDITION.parent / 'body-r1'
REPO = next(p for p in EDITION.parents if (p / '.git').exists())
VERSION = 'P01-01-BODY-R4'
BASE_COMMIT = '3243e748b5841a7398bc098b8dfbe4aeea86a3f8'
EPS = 1e-7
GEOM = ('from', 'to', 'origin', 'rotation')
BRIDGES = {'shoulder_R_bridge', 'shoulder_L_bridge'}
spec = importlib.util.spec_from_file_location('r4_independent_r3', R3 / 'tools/verify_revision.py')
r3check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r3check)
geometry, r2check = r3check.geometry, r3check.r2check
load, digest = r2check.load, r2check.digest
body, size, vertices = r2check.body, r2check.size, r2check.vertices


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def resolve(raw, preferred=EDITION):
    path = Path(raw)
    if path.is_absolute():
        return path
    for root in (preferred, EDITION.parent, REPO, R3, R2, R1):
        p = root / path
        if p.is_file():
            return p.resolve()
    raise FileNotFoundError(raw)


def snapshot_protected(remote_snapshot=None):
    """Freeze verified R3 plus all currently referenced body/pose inputs."""
    remote = {}
    if remote_snapshot is not None:
        remote = {r['path']: r['sha'] for r in load(remote_snapshot)['tree']['tree'] if r['type']=='blob'}
    paths = {p for p in R3.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
    cases = load(R3/'data/cases.json')['cases']
    poses = load(R3/'data/postures.json')['poses']
    for c in cases:
        paths.update(resolve(p, R3) for p in c['models'].values())
    paths.update(resolve(p['model_path'], R3) for p in poses)
    frozen = []
    for (sex, pose), (expected, expected_blob) in geometry.SOURCE_HASHES.items():
        p = geometry.source_path(sex,pose)
        paths.add(p)
        frozen.append({'sex':sex,'pose':pose,'path':str(p.relative_to(REPO)),
                       'sha256':digest(p),'expected_sha256':expected,
                       'pass':digest(p)==expected and geometry.git_blob_sha(p)==expected_blob})
    rows=[]
    for p in sorted(paths):
        rel=str(p.relative_to(REPO));actual_blob=geometry.git_blob_sha(p)
        rows.append({'path':rel,'sha256':digest(p),'git_blob_sha':actual_blob,
                     'remote_blob_sha':remote.get(rel),'remote_match':not remote or remote.get(rel)==actual_blob})
    result={'version':VERSION,'source_commit':BASE_COMMIT,'files':rows,'frozen_standard4':frozen,
            'body_case_count':len(cases),'body_model_reference_count':sum(len(c['models']) for c in cases),
            'posture_model_count':len(poses),'all_match_remote':all(r['remote_match'] for r in rows),
            'pass':all(r['remote_match'] for r in rows) and all(r['pass'] for r in frozen)}
    write(EDITION/'proof/protected-inputs.json',result)
    return result


def verify_protected():
    expected=load(EDITION/'proof/protected-inputs.json');changes=[]
    for r in expected['files']:
        p=REPO/r['path']
        if not p.is_file() or digest(p)!=r['sha256']:
            changes.append(r['path'])
    return {'file_count':len(expected['files']),'source_commit':BASE_COMMIT,
            'changed_files':changes,'frozen_standard4':r2check.frozen_inputs(),
            'saved_body_cases':expected['body_case_count'],'saved_body_model_references':expected['body_model_reference_count'],
            'saved_posture_models':expected['posture_model_count'],
            'pass':not changes and all(r['pass'] for r in r2check.frozen_inputs())}


def joints(parts):
    pairs=geometry.required_joints(parts)
    for side in ('R','L'):
        bridge='shoulder_'+side+'_bridge';upper='arm_'+side+'_upper'
        if bridge in parts:
            pairs.remove(('chest',upper))
            pairs.extend([('chest',bridge),(bridge,upper)])
    return pairs


def structural_pairs(parts):
    pairs={frozenset(p) for p in joints(parts)}
    for side in ('R','L'):
        if 'shoulder_'+side+'_bridge' in parts:
            # A bridge augments rather than forbids residual direct contact.
            pairs.add(frozenset(('chest','arm_'+side+'_upper')))
    return pairs


def shoulder_bridge_bounds(parts,side):
    """Report actual rear shoulder-girdle placement; creates no exemption.

    The final cap uses one local size with different vertical fixture mounts
    in arms-down and T/seat. Do not mistake a fixture offset for a size change,
    nor enforce the superseded 0.60u pin's vertical envelope. Joint continuity
    and every nonstructural overlap are independently checked by the caller.
    In particular, these measurements never permit breast/bridge overlap.
    """
    name='shoulder_'+side+'_bridge';ch=parts['chest']
    if name not in parts:return {'side':side,'present':False}
    bridge=parts[name];rotation=Rotation.from_euler('xyz',ch['rotation'],degrees=True).as_matrix();origin=np.asarray(ch['origin'])
    local=(vertices(bridge)-origin)@rotation+origin
    front=float(local[:,2].min()-ch['from'][2]);top=float(ch['to'][1]-local[:,1].max());band=float(ch['to'][1]-local[:,1].min())
    joins=[geometry.sat_overlap(ch,bridge),geometry.sat_overlap(bridge,parts['arm_'+side+'_upper'])]
    return {'side':side,'present':True,'measurement_only':True,'bridge_chest_local_bounds_u':[local.min(0).tolist(),local.max(0).tolist()],
            'minimum_distance_behind_rib_front_u':front,'distance_below_rib_top_u':top,'upper_band_depth_u':band,
            'chest_and_upper_joint_sat_u':joins,
            'breast_bridge_sat_u':geometry.sat_overlap(parts['breast_'+side],bridge) if 'breast_'+side in parts else None,
            'reason':'Explicit shoulder-girdle connection. Local size, actual joint contact and visible upper outline are separate checks; this diagnostic grants no collision exception.'}


def model_metrics(model):
    p=body(model);ch=p['chest'];ab=p['abdomen'];out={}
    allpts=np.concatenate([vertices(e) for e in p.values()])
    out.update(stature_u=float(allpts[:,1].max()-allpts[:,1].min()),
               shoulder_pivot_span_u=float(p['arm_R_upper']['origin'][0]-p['arm_L_upper']['origin'][0]),
               rib_width_u=float(size(ch)[0]),rib_depth_u=float(size(ch)[2]),
               pelvis_width_u=float(size(p['pelvis'])[0]),abdomen_width_u=float(size(ab)[0]),
               abdomen_front_z_u=float(vertices(ab)[:,2].min()),abdomen_back_z_u=float(vertices(ab)[:,2].max()))
    if 'breast_R' in p:
        right,left=vertices(p['breast_R']),vertices(p['breast_L'])
        out['breast_central_gap_u']=float(right[:,0].min()-left[:,0].max())
        out['breasts']={}
        chest_rotation=Rotation.from_euler('xyz',ch['rotation'],degrees=True).as_matrix()
        chest_origin=np.asarray(ch['origin'],float)
        for side,vs in [('R',right),('L',left)]:
            ob=p['breast_'+side]
            chest_local=(vs-chest_origin)@chest_rotation+chest_origin
            out['breasts'][side]={'local_size_u':size(ob).tolist(),'rotation_degrees':ob['rotation'],
                'front_projection_u':float(ch['from'][2]-chest_local[:,2].min()),
                'rear_clearance_u':float(ch['to'][2]-chest_local[:,2].max()),
                'chest_attachment_sat_u':geometry.sat_overlap(ch,ob),
                'world_bounds_u':[vs.min(0).tolist(),vs.max(0).tolist()]}
    return out


def audit_model(case,pose,path,allowances=None,model=None):
    """Audit a saved body model. Passing samples still require visual review."""
    path=Path(path);model=load(path) if model is None else model;p=body(model);errors=[]
    if allowances is None:allowances=load(R3/'data/cases.json')['collision_allowances']
    original=body(load(geometry.source_path(case['sex'],'open')))
    extras=set(p)-set(original)
    if set(original)-set(p) or extras not in (set(),BRIDGES):
        errors.append('unexpected body topology: '+str(sorted(extras)))
    if any(p[n]['uuid']!=original[n]['uuid'] for n in original if n in p):
        errors.append('frozen element identity changed')
    if len({e['uuid'] for e in p.values()})!=len(p):errors.append('duplicate UUID')
    if any(e.get('type','cube')!='cube' for e in p.values()):errors.append('noncuboid element')
    minimum=min(float(size(e).min()) for e in p.values())
    if minimum<=.02:errors.append('nonpositive/tiny local cuboid edge')
    if any(not np.isfinite(np.asarray(e[k],float)).all() for e in p.values() for k in GEOM):
        errors.append('nonfinite geometry')
    allpts=np.concatenate([vertices(e) for e in p.values()]);floor=float(allpts[:,1].min())
    if abs(floor)>EPS:errors.append('floor is not Y=0')
    if pose=='measurement':
        anchor=geometry.interpolate(geometry.ANCHORS[case['sex']],case['age'])
        lo,hi=geometry.interpolate(geometry.HEIGHT_SPANS,case['age']);h=case['parameters'].get('height',0)
        expected=float(anchor[0]+h*(hi if h>=0 else lo))
        if abs(float(allpts[:,1].max())-expected)>EPS:errors.append('measurement stature mismatch')
    jr=[]
    for a,b in joints(p):
        ov=geometry.sat_overlap(p[a],p[b]);dim=geometry.contact_dimension(p[a],p[b]) if abs(ov)<=EPS else 3 if ov>EPS else -1
        connected=ov>=-EPS and dim>=2
        jr.append({'parts':[a,b],'sat_overlap_u':ov,'contact_dimension':dim,'connected':connected})
        if not connected:errors.append('gap or point/edge-only joint '+a+'/'+b)
    structural=structural_pairs(p);contacts=[]
    for a,b in itertools.combinations(p,2):
        if frozenset((a,b)) in structural:continue
        if any(a.startswith('hand_'+s+'_') and b.startswith('hand_'+s+'_') for s in ('R','L')):continue
        ov=geometry.sat_overlap(p[a],p[b])
        if ov<=EPS:continue
        allowance=geometry.find_allowance(case,pose,(a,b),ov,allowances)
        contacts.append({'parts':[a,b],'sat_overlap_u':ov,'declared':allowance is not None,
                         'max_sat_overlap_u':allowance['max_sat_overlap_u'] if allowance else None,
                         'reason':allowance['reason'] if allowance else None})
        if allowance is None:errors.append(f'undeclared overlap {a}/{b} {ov:.8g}u')
    knees=[]
    if pose in ('measurement','T'):
        margin=.04*r2check.age_scale(case['sex'],case['age'],'limb')
        for side in ('R','L'):
            th,sh=p['leg_'+side+'_thigh'],p['leg_'+side+'_shin']
            mn=min(sh['from'][0]-th['from'][0],th['to'][0]-sh['to'][0]);knees.append({'side':side,'minimum_x_margin_u':mn,'required_u':margin})
            if mn<margin-EPS:errors.append('knee silhouette margin '+side)
    metrics=model_metrics(model)
    if case['sex']=='F':
        minimum_margin=min(.1*r2check.age_scale('F',case['age'],'frame'),.1*size(p['chest'])[2])
        for side,r in metrics['breasts'].items():
            r['required_rear_margin_u']=float(minimum_margin)
            if r['rear_clearance_u']<minimum_margin-EPS:errors.append('breast penetrates rear envelope '+side)
        if metrics['breast_central_gap_u']<=EPS:errors.append('left and right breast boxes touch or overlap')
    if pose=='seat':
        seated=[]
        for side in ('R','L'):
            ov=geometry.sat_overlap(p['abdomen'],p['leg_'+side+'_thigh']);seated.append({'side':side,'abdomen_thigh_sat_u':ov})
            if ov>EPS:errors.append('seated abdomen penetrates thigh '+side)
        metrics['seat_clearance']=seated
    errors.extend(r2check.uv_errors(model))
    errors.extend(r3check.physical_uv_errors(model))
    if case['age']==25 and not any(case.get('parameters',{}).values()) and pose in ('measurement','T'):
        frozen=body(load(geometry.source_path(case['sex'],'open' if pose=='T' else 'relaxed_down')))
        if set(p)!=set(frozen) or any(not r2check.same_geometry(p[n],frozen[n]) for n in frozen):
            errors.append('zero input changes immutable standard geometry')
    return {'case_id':case['id'],'pose':pose,'path':str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path),
            'sha256':digest(path) if path.is_file() else None,'element_count':len(p),'extra_parts':sorted(extras),
            'minimum_local_edge_u':minimum,'floor_min_y_u':floor,'joints':jr,'nonadjacent_contacts':contacts,
            'knee_outline':knees,'metrics':metrics,
            'shoulder_bridge_bounds':[shoulder_bridge_bounds(p,s) for s in ('R','L') if 'shoulder_'+s+'_bridge' in p],
            'errors':errors,'pass':not errors}


def case_reviews(cases):
    rows=[]
    for case in cases:
        results=[];sizes=None;errors=[]
        for pose,raw in case['models'].items():
            p=resolve(raw);j=load(p);r=audit_model(case,pose,p,model=j);results.append(r)
            expected=case.get('model_files',{}).get(pose,{})
            if expected.get('sha256') is not None and expected['sha256']!=digest(p):errors.append('index SHA mismatch '+pose)
            current={n:size(e) for n,e in body(j).items()}
            if sizes is not None:
                if set(current)!=set(sizes) or any(not np.allclose(current[n],sizes[n],atol=1e-9,rtol=0) for n in sizes):
                    errors.append('local box dimensions differ across poses: '+pose)
            sizes=current
        rows.append({'id':case['id'],'models':results,'errors':errors,'pass':not errors and all(r['pass'] for r in results)})
    return rows


def parameter_pair_reviews(cases):
    """Use matching saved samples to verify single-control isolation."""
    rows=[];models={c['id']:body(load(resolve(c['models']['measurement']))) for c in cases if 'measurement' in c['models']}
    for first,second in itertools.combinations(cases,2):
        if first['sex']!=second['sex'] or first['age']!=second['age']:continue
        p,q=first['parameters'],second['parameters'];changed={k for k in set(p)|set(q) if abs(p.get(k,0)-q.get(k,0))>1e-9}
        if len(changed)!=1 or first['id'] not in models or second['id'] not in models:continue
        axis=next(iter(changed));a,b=models[first['id']],models[second['id']];errors=[]
        if axis=='belly':
            for name in set(a)&set(b):
                for k in ('from','to'):
                    if abs(a[name][k][0]-b[name][k][0])>1e-9:errors.append('belly changes width '+name)
                if abs(a[name]['to'][2]-b[name]['to'][2])>1e-9:errors.append('belly changes back '+name)
            df=b['abdomen']['from'][2]-a['abdomen']['from'][2]
            if df*(q.get('belly',0)-p.get('belly',0))>=-1e-9:errors.append('belly front not monotone')
        elif axis in ('bust_fit','bust_tilt'):
            for name in set(a)&set(b):
                if not name.startswith('breast_') and not r2check.same_geometry(a[name],b[name]):errors.append(axis+' changes '+name)
            if axis=='bust_tilt':
                for side in ('R','L'):
                    if not np.allclose(size(a['breast_'+side])[:2],size(b['breast_'+side])[:2],atol=1e-9,rtol=0):
                        errors.append('angle changes breast width/height '+side)
                    pa=a['chest']['from'][2]-vertices(a['breast_'+side])[:,2].min();pb=b['chest']['from'][2]-vertices(b['breast_'+side])[:,2].min()
                    if abs(pa-pb)>.03:errors.append('angle projection difference >0.03u '+side)
        elif axis=='shoulder_span':
            if not r2check.same_geometry(a['chest'],b['chest']):errors.append('shoulder-span changes rib geometry')
        elif axis=='rib_width':
            for side in ('R','L'):
                if not np.allclose(a['arm_'+side+'_upper']['origin'],b['arm_'+side+'_upper']['origin'],atol=1e-9,rtol=0):errors.append('rib width changes shoulder pivot '+side)
        elif axis in ('rib_depth','pelvis_width','torso_leg'):
            if axis=='rib_depth' and abs(size(a['chest'])[0]-size(b['chest'])[0])>1e-9:errors.append('rib-depth changes width')
        else:continue
        rows.append({'cases':[first['id'],second['id']],'single_changed_axis':axis,'values':[p.get(axis,0),q.get(axis,0)],'errors':errors,'pass':not errors})
    return rows


def current_scope(cases):
    prior={c['id']:c for c in load(R3/'data/cases.json')['cases']};now={c['id']:c for c in cases};errors=[];changed=[];untouched=[]
    if set(prior)!=set(now):errors.append('current72 identity set changed')
    for cid in set(prior)&set(now):
        old,new=prior[cid],now[cid]
        same=all(digest(resolve(old['models'][p],R3))==digest(resolve(new['models'][p])) for p in old['models'])
        (untouched if same else changed).append(cid)
    expected=load(EDITION/'data/cases.json').get('updated_existing_cases',[])
    if set(changed)!=set(expected):errors.append('actual changed current cases differ from declared selective update scope')
    return {'current_case_count':len(cases),'changed_existing_case_ids':sorted(changed),'declared_changed_existing_case_ids':expected,
            'unchanged_existing_case_ids':sorted(untouched),'errors':errors,'pass':not errors}


def measurement_ledger(cases):
    """Check tables against actual cuboids, including R4-specific fields."""
    oldroot,oldresolver=r3check.EDITION,r3check.resolve
    try:
        r3check.EDITION=EDITION;r3check.resolve=resolve
        inherited=r3check.measurement_ledger(cases)
    finally:
        r3check.EDITION=oldroot;r3check.resolve=oldresolver
    indexed={r['case_id']:r for r in load(EDITION/'data/measurements.json')['values']}
    extras=[]
    for c in cases:
        j=load(resolve(c['models']['measurement']));m=model_metrics(j);p=body(j)
        actual={key:m[key] for key in ('shoulder_pivot_span_u','rib_width_u','rib_depth_u','abdomen_front_z_u','abdomen_back_z_u')}
        if c['sex']=='F':
            b=m['breasts']['R'];actual.update(bust_front_projection_u=b['front_projection_u'],
                bust_rear_clearance_u=b['rear_clearance_u'],bust_angle_x_degrees=p['breast_R']['rotation'][0],
                bust_gap_u=m['breast_central_gap_u'])
        errors=[]
        for key,value in actual.items():
            saved=indexed[c['id']].get(key)
            if saved is None or abs(saved-value)>1e-7:errors.append({'field':key,'recorded':saved,'actual':value})
        extras.append({'case_id':c['id'],'checked_fields':len(actual),'mismatches':errors,'pass':not errors})
    csvrows=list(csv.DictReader((EDITION/'data/box-dimensions.csv').open(newline='')))
    boxindex={(r['case_id'],r['pose'],r['element']):r for r in csvrows};boxerrors=[];count=0
    for c in cases:
        for pose,raw in c['models'].items():
            for part in load(resolve(raw))['elements']:
                key=(c['id'],pose,part['name']);r=boxindex.get(key);count+=1
                if r is None:boxerrors.append({'key':key,'error':'missing box row'});continue
                if r['uuid']!=part['uuid']:boxerrors.append({'key':key,'error':'UUID mismatch'})
                for field,source in [('from_u','from'),('to_u','to'),('origin_u','origin'),('rotation_degrees','rotation'),('size_u',None)]:
                    actual=size(part) if source is None else np.asarray(part[source],float);saved=np.asarray(json.loads(r[field]),float)
                    if not np.allclose(actual,saved,atol=1e-9,rtol=0):boxerrors.append({'key':key,'error':field+' mismatch'})
    if count!=len(csvrows) or len(boxindex)!=len(csvrows):boxerrors.append({'error':'box row count or uniqueness mismatch','expected':count,'actual':len(csvrows)})
    measurements_csv=list(csv.DictReader((EDITION/'data/measurements.csv').open(newline='')));csverrors=[]
    for r in measurements_csv:
        for field,expected in indexed[r['case_id']].items():
            saved=r.get(field)
            if expected is None:
                equal=saved in ('',None)
            elif isinstance(expected,(int,float,list)):
                try:equal=bool(np.allclose(np.asarray(json.loads(saved),float),np.asarray(expected,float),atol=1e-9,rtol=0))
                except (TypeError,ValueError):equal=False
            else:equal=saved==expected
            if not equal:csverrors.append({'case_id':r['case_id'],'field':field})
    if len(measurements_csv)!=len(indexed):csverrors.append({'error':'measurement CSV row count mismatch'})
    result={'inherited_dimensions':inherited,'new_control_measurements':extras,
            'box_csv':{'row_count':len(csvrows),'errors':boxerrors,'pass':not boxerrors},
            'measurement_csv':{'row_count':len(measurements_csv),'errors':csverrors,'pass':not csverrors}}
    result['pass']=inherited['pass'] and all(r['pass'] for r in extras) and not boxerrors and not csverrors
    return result


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--snapshot',action='store_true');ap.add_argument('--remote-snapshot',type=Path)
    ap.add_argument('--output',type=Path,default=EDITION/'proof/revision-geometry-audit.json');args=ap.parse_args()
    if args.snapshot:
        result=snapshot_protected(args.remote_snapshot);print(json.dumps({'protected_files':len(result['files']),'pass':result['pass']}));return 0 if result['pass'] else 2
    current=load(EDITION/'data/cases.json')['cases'];supp=[]
    if (EDITION/'data/comparison-cases.json').is_file():
        extra=load(EDITION/'data/comparison-cases.json');supp=extra['cases'] if isinstance(extra,dict) else extra
    allcases=list({c['id']:c for c in current+supp}.values())
    preserved=verify_protected();scope=current_scope(current);rows=case_reviews(allcases);pairs=parameter_pair_reviews(allcases);ledger=measurement_ledger(allcases)
    result={'version':VERSION,'source_commit':BASE_COMMIT,'scope':'Independent saved-file finite sample audit; visual review and adoption are separate. No continuous-domain, physics or clinical claim.',
            'protected_inputs':preserved,'update_scope':scope,'case_count':len(allcases),'current_case_count':len(current),'comparison_case_count':len(supp),
            'model_count':sum(len(c['models']) for c in allcases),'cases':rows,'single_axis_comparisons':pairs,'measurement_ledger':ledger,
            'status':'PASS' if preserved['pass'] and scope['pass'] and ledger['pass'] and all(r['pass'] for r in rows+pairs) else 'FAIL'}
    write(args.output,result)
    print(json.dumps({'status':result['status'],'cases':len(rows),'failed_cases':[r['id'] for r in rows if not r['pass']],
                      'failed_pairs':[(r['cases'],r['errors']) for r in pairs if not r['pass']]},ensure_ascii=False))
    return 0 if result['status']=='PASS' else 2

if __name__=='__main__':raise SystemExit(main())
