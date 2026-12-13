#!/usr/bin/env python3
"""Explicit candidate revisions for failing registered originals only.

Passing sources, no-bust forms, and hidden age forms are retained by reference.
Projection is preserved for every source-derived candidate. A changed opening
is an explicitly labelled alternative to the original failed input, not a fit.
"""
from pathlib import Path
import copy, csv, json, math, sys, warnings, hashlib
import numpy as np
from scipy.spatial.transform import Rotation
HERE=Path(__file__).resolve().parents[1];BASE=HERE.parent
REPO=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(BASE/'final-review-r1/tools'))
import final_geometry as g
import uv_audit as uv
import common_audit as ca
import solve_inputs as solve
from build_comparison import EDITION,rel

def extract_inputs(model):
    es=g.elems(model);ch=es['chest'];br=es['breast_R']
    center=(np.asarray(ch['from'])+ch['to'])/2
    local_origin=(np.asarray(br['origin'])-ch['origin'])@g.rot(ch)+ch['origin']
    eu=Rotation.from_matrix(g.rot(ch).T@g.rot(br)).as_euler('xyz',degrees=True)
    return dict(edge_u=float(br['to'][0]-br['from'][0]),yaw_deg=float(-eu[1]),pitch_deg=float(-eu[0]),
       anchor_x_u=float(local_origin[0]-center[0]),top_clearance_u=float(ch['to'][1]-local_origin[1]),
       front_inset_u=float(local_origin[2]-ch['from'][2]))

def apply_inputs(source,params):
    """Chest-center-aware counterpart of the inherited D transform."""
    m=copy.deepcopy(source);es=g.elems(m);ch=es['chest'];rc=g.rot(ch);oc=np.asarray(ch['origin'])
    cx=(ch['from'][0]+ch['to'][0])/2;S=params['edge_u']
    for side,sign in [('R',1),('L',-1)]:
        anchor=np.asarray([cx+sign*params['anchor_x_u'],ch['to'][1]-params['top_clearance_u'],ch['from'][2]+params['front_inset_u']])
        ow=(anchor-oc)@rc.T+oc
        rb=Rotation.from_euler('xyz',[-params['pitch_deg'],-sign*params['yaw_deg'],0],degrees=True).as_matrix()
        lo=np.asarray([0,-S,-S] if sign==1 else [-S,-S,-S]);hi=np.asarray([S,0,0] if sign==1 else [0,0,0])
        es['breast_'+side].update(type='cube',origin=ow.tolist(),**{'from':(ow+lo).tolist(),'to':(ow+hi).tolist()},
            rotation=Rotation.from_matrix(rc@rb).as_euler('xyz',degrees=True).tolist(),inflate=0,stretch=[1,1,1],rescale=False,box_uv=False,autouv=0)
    assert all(g.elems(m)[n]==e for n,e in g.elems(source).items() if not n.startswith('breast_'))
    return m

def apply_uv(source,model,diagnostic):
    # A position-only correction retains every texture/UV byte.
    a=extract_inputs(source);b=extract_inputs(model)
    if abs(a['edge_u']-b['edge_u'])<1e-8:return model,dict(changed=False,reason='Cube edge unchanged; original face UV and embedded images retained.')
    m,record=uv.add_bust_texture(model)
    if diagnostic:
        name=source.get('name','').lower()
        variant='checker' if 'checker' in name else 'line'
        # Repaint only the newly assigned two-cube atlas with the source's
        # diagnostic pattern. Body images/faces remain exactly unchanged.
        painted=uv.diagnostic_model(m,variant);tid=record['new_texture_index']
        m['textures'][tid]=painted['textures'][tid]
        record['diagnostic_variant']=variant
    return m,record

def all_gates(a):
    return a['geometry_gate']['pass'] is True and a['proposed_broad_root_gate']['pass'] is True and a['contact_gate']['pass'] is True

def main():
    inherited=g.load(HERE/'data/inherited-audit.json');rows=[];cache={};solutions=[];counter=0
    checkpoint=REPO/'tmp/r3-input-solutions-checkpoint.json'
    if checkpoint.exists():
        for signature,entry in g.load(checkpoint).items():
            if entry['solver_sha256']==g.sha(Path(solve.__file__)):cache[signature]=entry
        solutions=list(cache.values())
    for item in inherited['rows']:
        a=item['audit'];record={k:copy.deepcopy(item[k]) for k in ('source_id','source_path','source_sha256','category','source_roles','source_explicit_inputs')}
        record.update(edition=EDITION,source_retained_unchanged=True,formal_adoption=False,application_roundtrip='未実施',
                      before_geometry_gate=a['geometry_gate'],before_broad_root_gate=a['proposed_broad_root_gate'],before_contact_gate=a['contact_gate'])
        if item['category']=='rejected_diagnostic':
            record['decision']='RETAIN_ORIGINAL_DIAGNOSTIC';rows.append(record);continue
        if a['contour_kind'] in ['NO_BREAST_PAIR','HIDDEN_BREAST_PAIR']:
            record['decision']='RETAIN_NO_EXTERNAL_CONTOUR';rows.append(record);continue
        if all_gates(a):
            record['decision']='RETAIN_PASSING_SHAPE';record['current_path']=record['source_path'];rows.append(record);continue
        source=g.load(REPO/item['source_path']);orig=extract_inputs(source)
        dim=a['chest_dimensions_u'];dim=[dim[0]/2,dim[1],dim[2]];P=a['sides']['R']['projection_u']
        signature=json.dumps([*[round(float(v),7) for v in dim],round(P,7),{k:round(v,7) for k,v in orig.items()},a['proposed_broad_root_gate']['pass']],sort_keys=True)
        if signature not in cache:
            cert=solve.feasibility_root_width_bound(P,orig['yaw_deg'],dim[0])
            if a['proposed_broad_root_gate']['pass'] is True:
                params=copy.deepcopy(orig)
                maximum=max(s['backing_overflow_u']['flank'] for s in a['sides'].values())
                params['anchor_x_u']=min(.25,orig['anchor_x_u']-maximum-.01)
                solution=dict(inputs=params,opening_mode='POSITION_ONLY_FLANK_CORRECTION',projection_preserved=True,
                              requested_projection_u=P,input_changes={'anchor_x_u':{'before':orig['anchor_x_u'],'after':params['anchor_x_u']}})
                fixed_status='POSITION_ONLY';alternate=False
            else:
                solution=solve.solve(dim,P,orig,orig['yaw_deg'])
                fixed_status='FOUND' if solution else ('PROVEN_WIDTH_INFEASIBLE' if cert['fixed_opening_proven_infeasible_for_proposed_width'] else 'NO_SOLUTION_IN_RECORDED_SEARCH')
                alternate=False
                if solution is None:
                    solution=solve.solve(dim,P,orig,None);alternate=solution is not None
            entry=dict(signature_id=f'INPUT-{len(cache)+1:03d}',source_example=item['source_path'],original_inputs=orig,chest_dimensions_halfwidth_height_depth_u=dim,
                       target_projection_u=P,fixed_opening_status=fixed_status,root_width_certificate=cert,solution=solution,
                       explicit_opening_alternative=alternate,solver_sha256=g.sha(Path(solve.__file__)),runtime_fitting=False)
            cache[signature]=entry;solutions.append(entry)
            g.save(checkpoint,cache)
            print(entry['signature_id'],item['source_roles'][0],fixed_status,'ALTERNATE' if alternate else '',flush=True)
        entry=cache[signature];record.update(input_signature_id=entry['signature_id'],original_inputs=orig,target_projection_u=P,
            original_opening_status=entry['fixed_opening_status'],root_width_certificate=entry['root_width_certificate'])
        if entry['solution'] is None:
            record['decision']='UNRESOLVED_INPUT_IN_SEARCH_RANGE';rows.append(record);continue
        params=entry['solution']['inputs'];model=apply_inputs(source,params);model,uvchange=apply_uv(source,model,item['category']=='uv_diagnostic')
        after=ca.audit_model(model,include_contacts=True)
        projection_error=abs(after['sides']['R']['projection_u']-P)
        assert projection_error<1e-8,(item['source_id'],projection_error)
        counter+=1;cid=f'R3-D{counter:03d}';name=Path(item['source_path']).name
        ok=all_gates(after);folder='models/derived' if ok else 'diagnostics/derived'
        dest=HERE/folder/f'{cid}--{name}'
        model['name']='LifeRP '+EDITION+' '+cid+' from '+item['source_id']
        model['model_identifier']='liferp_'+cid.lower().replace('-','_')
        g.save(dest,model);u=uv.audit_model(dest,allow_diagnostic=item['category']=='uv_diagnostic')
        assert u['pass'],(str(dest),u['issues'])
        assert g.sha(REPO/item['source_path'])==item['source_sha256']
        assert all(g.elems(model)[n]==e for n,e in g.elems(source).items() if not n.startswith('breast_'))
        record.update(id=cid,current_path=rel(dest),sha256=g.sha(dest),inputs=params,
            changed_inputs={k:dict(before=orig[k],after=v) for k,v in params.items() if abs(v-orig[k])>1e-8},
            explicit_opening_alternative=entry['explicit_opening_alternative'],projection_error_u=projection_error,
            non_bust_elements_exactly_preserved=True,UV=dict(pass_=u['pass'],faces=u['face_count'],texture_sizes=u['texture_sizes_px'],changes=uvchange),audit=after,
            decision=('EXPLICIT_OPENING_ALTERNATIVE_REVIEW' if entry['explicit_opening_alternative'] else 'REVISED_CANDIDATE_REVIEW') if ok else 'CANDIDATE_STATIC_FAILURE_DIAGNOSTIC',
            appearance_status='原本からの比較図で要判断',changed_elements=['breast_R','breast_L'])
        rows.append(record)
    counts={}
    for row in rows:counts[row['decision']]=counts.get(row['decision'],0)+1
    result=dict(edition=EDITION,source_ref=inherited['source_commit'],source_count=len(rows),new_derivative_count=counter,
                input_signature_count=len(solutions),summary=counts,rows=rows,source_models_overwritten=False,
                all_source_hashes_match=all(hashlib.sha256(ca._read_bytes(r['source_path'])).hexdigest()==r['source_sha256'] for r in rows),
                appearance_adoption=False,application_roundtrip='未実施',all_parameter_combinations_accepted=False)
    g.save(HERE/'data/derivative-cases.json',result)
    g.save(HERE/'data/input-solutions.json',dict(edition=EDITION,solutions=solutions,solver_bounds_description='See solve_inputs.py; failed finite search alone is not proof of nonexistence.',formal_adoption=False))
    tab=[]
    for r in rows:
        aft=r.get('audit',{});sr=aft.get('sides',{}).get('R',{});root=sr.get('root_section',{})
        tab.append(dict(source_id=r['source_id'],source_path=r['source_path'],source_sha256=r['source_sha256'],roles='|'.join(r['source_roles']),decision=r['decision'],
            derivative_id=r.get('id',''),current_path=r.get('current_path',''),current_sha256=r.get('sha256',''),
            before_geometry=r['before_geometry_gate']['status'],before_breadth=r['before_broad_root_gate']['status'],
            after_geometry=aft.get('geometry_gate',{}).get('status',''),after_breadth=aft.get('proposed_broad_root_gate',{}).get('status',''),
            after_contacts=aft.get('contact_gate',{}).get('status',''),original_opening_status=r.get('original_opening_status',''),
            changed_inputs=json.dumps(r.get('changed_inputs',{}),ensure_ascii=False),
            projection_u=sr.get('projection_u',''),root_width_u=root.get('width_u',''),root_height_u=root.get('height_u',''),
            application='未実施',formal_adoption=False))
    with (HERE/'data/decision-register.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(tab[0]));w.writeheader();w.writerows(tab)
    print(json.dumps({'new_derivatives':counter,'unique_input_solutions':len(solutions),'decisions':counts},ensure_ascii=False),flush=True)

if __name__=='__main__':
    warnings.filterwarnings('ignore',message='Values in x were outside bounds')
    main()
