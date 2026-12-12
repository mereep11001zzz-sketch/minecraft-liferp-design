#!/usr/bin/env python3
"""Measure serialized LifeRP originals. Never regenerate or modify a model.

CLI: --manifest data/body-cases.json --manifest data/age-cases.json
Manifests use a cases list with id/sex/age/models. Paths may be repository
relative, edition relative, or absolute. All output dimensions are design
measurements, not anatomical survey measurements or dynamic contact tests.
"""
from __future__ import annotations
import argparse, csv, hashlib, itertools, json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
EPS = 1e-8

def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def resolve(raw,base=HERE):
    if isinstance(raw,dict): raw=raw.get('repository_path',raw.get('path'))
    p=Path(raw)
    if p.is_absolute(): return p
    if str(p).startswith('docs/'): return REPO/p
    if (base/p).exists(): return (base/p).resolve()
    return (HERE/p).resolve()
def rot(e): return Rotation.from_euler('xyz',e.get('rotation',[0,0,0]),degrees=True).as_matrix()
def points(e):
    o=np.asarray(e.get('origin',[0,0,0]),float);r=rot(e)
    if e.get('type')=='mesh':return np.asarray(list(e['vertices'].values()),float)@r.T+o
    v=np.asarray(list(itertools.product(*zip(e['from'],e['to']))),float)
    return (v-o)@r.T+o
def point(e,local):
    o=np.asarray(e.get('origin',[0,0,0]),float)
    return o+rot(e)@(np.asarray(local,float)-o)
def elements(m):return {e['name']:e for e in m['elements']}
def size(e):return np.asarray(e['to'],float)-e['from']
def validate_flat_model(m):
    groups=m.get('groups',[])
    errors=[]
    for g in groups:
        if np.max(abs(np.asarray(g.get('rotation',[0,0,0]),float)))>EPS:
            errors.append('nonzero group rotation '+g.get('name',''))
    # Saved free-format sources use a flat outliner. Refuse silent omission
    # of a transformed hierarchy if one is introduced in future.
    def visit(items):
        for g in items:
            if isinstance(g,dict):
                if np.max(abs(np.asarray(g.get('rotation',[0,0,0]),float)))>EPS:
                    errors.append('nonzero outliner rotation '+g.get('name',''))
                visit(g.get('children',[]))
    visit(m.get('outliner',[]))
    if errors:raise ValueError('; '.join(errors))

def measure_case(case,base=HERE):
    models=case['models'];mp=resolve(models['measurement'],base)
    m=read(mp);validate_flat_model(m);es=elements(m)
    allv=np.vstack([points(e) for e in es.values()]);lo=allv.min(0);hi=allv.max(0)
    head=es['head'];hs=size(head);palm=es['hand_R_palm']
    eye_local=np.array([(head['from'][0]+head['to'][0])/2,
                         head['to'][1]-3.5*hs[1]/8,head['from'][2]])
    eye=point(head,eye_local)
    right_hand=[e for n,e in es.items() if n.startswith('hand_R_')]
    left_hand=[e for n,e in es.items() if n.startswith('hand_L_')]
    feet=np.vstack([points(es['leg_'+s+'_foot']) for s in ['R','L']])
    age=case.get('age',case.get('age_years',25))
    if age is None: age=25
    row={'id':case['id'],'case_id':case['id'],'sex':case.get('sex'), 'age_years':age,
        'measurement_model':str(mp.relative_to(REPO)),'measurement_sha256':sha(mp),
        'unit':'u; 16 u = 1 m',
        'measurement_kind':'supine length jig (standing display is an axial measuring arrangement)' if age<3 else 'measurement upright',
        'height_or_length_u':float(hi[1]-lo[1]),'height_or_length_m':float((hi[1]-lo[1])/16),
        'world_bounds_u':[lo.tolist(),hi.tolist()], 'floor_min_y_u':float(lo[1]),
        'shoulder_height_R_u':float(es['arm_R_upper']['origin'][1]),
        'shoulder_height_L_u':float(es['arm_L_upper']['origin'][1]),
        'shoulder_pivot_span_u':float(es['arm_R_upper']['origin'][0]-es['arm_L_upper']['origin'][0]),
        'eye_reference_xyz_u':eye.tolist(),'eye_reference_height_u':float(eye[1]),
        'eye_reference_method':'empty face 8x8; row 3.5/8 below top, transformed with head; not painted eyes',
        'waist_height_u':float(points(es['pelvis'])[:,1].max()),
        'hip_pivot_height_u':float(es['leg_R_thigh']['origin'][1]),
        'design_inseam_u':float(es['pelvis']['from'][1]),
        'design_inseam_method':'pelvis local bottom in measurement upright; model reference, not anatomical crotch measurement',
        'head_height_u':float(hs[1]),'head_count':float((hi[1]-lo[1])/hs[1]),
        'hand_R_wrist_xyz_u':np.asarray(es['hand_R_palm']['origin'],float).tolist(),
        'hand_L_wrist_xyz_u':np.asarray(es['hand_L_palm']['origin'],float).tolist(),
        'hand_R_palm_center_xyz_u':points(es['hand_R_palm']).mean(0).tolist(),
        'hand_L_palm_center_xyz_u':points(es['hand_L_palm']).mean(0).tolist(),
        'hand_R_lowest_y_u':float(np.vstack([points(e) for e in right_hand])[:,1].min()),
        'hand_L_lowest_y_u':float(np.vstack([points(e) for e in left_hand])[:,1].min()),
        'hand_contact_scope':'wrist, palm center, and palm anterior surface are static reference points; no grip/contact solution',
        'feet_outer_width_u':float(np.ptp(feet[:,0])),
        'body_outer_width_u':float(hi[0]-lo[0]),'body_outer_depth_u':float(hi[2]-lo[2]),
        'input_values':case.get('parameters',case.get('inputs',{})),
        'formal_adoption':False,'physical_com_tested':False,'dynamic_contacts_tested':False}
    for side in ['R','L']:
        e=es['hand_'+side+'_palm'];c=(np.asarray(e['from'])+e['to'])/2
        c[2]=e['from'][2]
        row['hand_'+side+'_palm_front_reference_xyz_u']=point(e,c).tolist()
    for name,label in [('chest','chest'),('abdomen','abdomen'),('pelvis','pelvis'),
                      ('leg_R_thigh','thigh'),('leg_R_shin','shin'),('leg_R_foot','foot'),
                      ('arm_R_upper','upper_arm'),('arm_R_lower','forearm')]:
        row[label+'_local_dimensions_u']=size(es[name]).tolist()
    row['shoulder_to_elbow_u']=float(np.linalg.norm(np.asarray(es['arm_R_upper']['origin'])-es['arm_R_lower']['origin']))
    row['elbow_to_wrist_u']=float(np.linalg.norm(np.asarray(es['arm_R_lower']['origin'])-es['hand_R_palm']['origin']))
    row['abdomen_front_z_u']=float(points(es['abdomen'])[:,2].min())
    row['abdomen_back_z_u']=float(points(es['abdomen'])[:,2].max())
    if 'seat' in models:
        sp=resolve(models['seat'],base);sm=read(sp);validate_flat_model(sm);se=elements(sm)
        surface=float(min(points(se['leg_'+s+'_thigh'])[:,1].min() for s in ['R','L']))
        top=float(points(se['head'])[:,1].max())
        row.update(seat_model=str(sp.relative_to(REPO)),seat_sha256=sha(sp),
            static_seat_reference_y_u=surface,seated_head_top_y_u=top,static_sitting_height_u=top-surface,
            static_sitting_height_m=(top-surface)/16,
            static_seat_method='lowest world vertex of either rotated thigh; head top minus that plane',
            static_seat_scope='saved static seat jig; not actual chair contact, pelvis pressure, or seated balance')
    else:
        row.update(static_seat_reference_y_u=None,seated_head_top_y_u=None,static_sitting_height_u=None,
            static_sitting_height_m=None,static_seat_method=None,
            static_seat_scope='N/A: infants use supine length; no independent seated support assumed' if age<3 else 'missing mandatory seat reference')
    if 'supine' in models:
        sp=resolve(models['supine'],base);sm=read(sp);sv=np.vstack([points(e) for e in sm['elements']])
        row.update(supine_model=str(sp.relative_to(REPO)),supine_sha256=sha(sp),supine_axial_length_u=float(np.ptp(sv[:,2])))
    if 'breast_R' in es:
        ch=es['chest'];o=np.asarray(ch.get('origin',[0,0,0]),float);rc=rot(ch)
        pp=(points(es['breast_R'])-o)@rc+o
        row.update(bust_local_dimensions_u=size(es['breast_R']).tolist() if es['breast_R'].get('type')!='mesh' else None,
            bust_forward_projection_u=float(ch['from'][2]-pp[:,2].min()),
            bust_rear_clearance_u=float(ch['to'][2]-pp[:,2].max()),
            bust_bottom_clearance_u=float(pp[:,1].min()-ch['from'][1]))
    return row

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--manifest',action='append',required=True)
    ap.add_argument('--output',default='data/measurements');args=ap.parse_args()
    rows=[];seen=set();case_inputs=[]
    for raw in args.manifest:
        p=resolve(raw);j=read(p);cases=j if isinstance(j,list) else j.get('cases',j.get('bodies',[]))
        for c in cases:
            if 'measurement' not in c.get('models',{}):continue
            if c['id'] in seen:continue
            seen.add(c['id']);rows.append(measure_case(c,p.parent.parent));case_inputs.append((c,p.parent.parent))
    prefix=resolve(args.output)
    write(str(prefix)+'.json',{'version':'P01-01-FINAL-REVIEW-R1','unit':'1 block = 1 m = 16 u',
        'coordinates':'+Y up; -Z front; Y=0 floor; X=0 center',
        'measurement_rows':len(rows),'method':'read-back of serialized cube/mesh vertices; no authoring-rule imports',
        'values':rows})
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with Path(str(prefix)+'.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for row in rows:w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v for k,v in row.items()})
    # Complete editable box dimensions and transforms, separate from the compact
    # downstream handoff table. Include T/seat when available without conflating
    # those poses with a standing height measurement.
    parts=[];registered=set()
    for c,base in case_inputs:
        for pose,raw in c['models'].items():
            mp=resolve(raw,base)
            key=(c['id'],pose,str(mp))
            if key in registered:continue
            registered.add(key)
            mm=read(mp);validate_flat_model(mm)
            for e in mm['elements']:
                v=points(e)
                parts.append({'case_id':c['id'],'pose':pose,'part':e['name'],'uuid':e['uuid'],
                    'model':str(mp.relative_to(REPO)),'model_sha256':sha(mp),'type':e.get('type','cube'),
                    'local_dimensions_u':size(e).tolist() if e.get('type','cube')=='cube' else None,
                    'from_u':e.get('from'),'to_u':e.get('to'),'origin_u':e.get('origin',[0,0,0]),
                    'rotation_xyz_degrees':e.get('rotation',[0,0,0]),
                    'world_min_xyz_u':v.min(0).tolist(),'world_max_xyz_u':v.max(0).tolist()})
    if parts:
        with (HERE/'data/part-dimensions.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(parts[0]));w.writeheader()
            for row in parts:w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v for k,v in row.items()})
    # Re-measure the saved R5 seats using the identical lower-thigh definition.
    # This checks the actual source originals, not only copied historic numbers.
    r5=HERE.parent/'body-r5';seat_checks=[]
    if (r5/'data/cases.json').exists():
        old={c['id']:c for c in read(r5/'data/cases.json')['cases']}
        if (r5/'data/comparison-cases.json').exists():
            old.update({c['id']:c for c in read(r5/'data/comparison-cases.json')['cases']})
        for row in rows:
            c=old.get(row['id'])
            if not c or 'seat' not in c['models'] or row['static_sitting_height_u'] is None:continue
            sp=resolve(c['models']['seat'],r5);se=elements(read(sp))
            bottom=float(min(points(se['leg_'+s+'_thigh'])[:,1].min() for s in ['R','L']))
            top=float(points(se['head'])[:,1].max())
            now=elements(read(REPO/row['seat_model']))
            same=all(np.allclose(points(now[n]),points(se[n]),atol=EPS,rtol=0) for n in ['head','leg_R_thigh','leg_L_thigh'])
            delta=row['static_sitting_height_u']-(top-bottom)
            seat_checks.append({'case_id':row['id'],'saved_r5_seat':str(sp.relative_to(REPO)),
                'saved_r5_sha256':sha(sp),'r5_thigh_bottom_y_u':bottom,'r5_head_top_y_u':top,
                'r5_static_sitting_height_u':top-bottom,'current_static_sitting_height_u':row['static_sitting_height_u'],
                'delta_u':delta,'same_head_and_thigh_world_geometry':same,
                'status':'PASS_SAME_DEFINITION_AND_GEOMETRY' if same and abs(delta)<=EPS else 'REMEASURED_CHANGED_GEOMETRY',
                'not_actual_chair_contact':True})
    write(HERE/'data/seat-reference-audit.json',{'version':'P01-01-FINAL-REVIEW-R1',
        'method':'Read saved R5 seat originals and current originals; minimum world Y of both thighs to head top',
        'checks':seat_checks,'actual_chair_contact_tested':False})
    print(json.dumps({'rows':len(rows),'part_rows':len(parts),'r5_seat_checks':len(seat_checks),'output':str(prefix)}))

if __name__=='__main__':main()
