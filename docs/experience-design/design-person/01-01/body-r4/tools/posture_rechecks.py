#!/usr/bin/env python3
"""Reuse the six saved R3 posture definitions for selected changed R4 bodies.

This script never rewrites R3's saved 36 poses. It only exports the explicitly
requested case IDs. New shoulder bridges follow the chest as rigid cuboids;
all local dimensions, UVs and the forward head direction remain invariant.
"""
from __future__ import annotations
import argparse
import copy
import importlib.util
import itertools
import json
import os
from pathlib import Path
import sys
import numpy as np
from scipy.spatial.transform import Rotation

import verify_additional as check

EDITION, R3, REPO = check.EDITION, check.R3, check.REPO
sys.path.insert(0,str(R3/'tools'))
spec=importlib.util.spec_from_file_location('r4_inherited_posture_authoring',R3/'tools/posture_rules.py')
pose_rules=importlib.util.module_from_spec(spec);spec.loader.exec_module(pose_rules)
POSE_KEYS=('natural','upright','forward','imposing','weight_shift','braced')
EPS=1e-7
EXPECTED_REJECTIONS={
 ('F-fat-belly-high','imposing'):{
   'pairs':[['abdomen','breast_R'],['abdomen','breast_L']],
   'reason_ja':'体脂肪と下腹の強い張り出し・標準バストで胸を張ると、胴と胸の取り付け交差が保存基準より深くなる。',
   'correction_ja':'この体格では他の5姿勢を使う。入力を保ったまま胸を張る配置は保留。バストを小さめへ変える場合は別入力として再確認する。'},
 ('F-frame-deep-rib','forward'):{
   'pairs':[['breast_R','arm_R_lower'],['breast_L','arm_L_lower']],
   'reason_ja':'控えめな肩幅・厚い胸郭・標準バストで前かがみになると、前へ振った前腕が胸へ入る。',
   'correction_ja':'同じ体格では自然立ち・背筋を伸ばす・胸を張る・片足支持を使える。前かがみ時の腕配置は次の関節設計で再検討する。'},
 ('F-frame-deep-rib','braced'):{
   'pairs':[['breast_R','arm_R_lower'],['breast_L','arm_L_lower']],
   'reason_ja':'控えめな肩幅・厚い胸郭・標準バストで身構えると、曲げた前腕が胸へ入る。',
   'correction_ja':'同じ体格では他の確認済み4姿勢を使う。身構え時の腕配置を勝手に置き換えない。'},
}


def audit_posture(model,source_model,case,row):
    """Independently inspect saved rigid cuboids after posture placement."""
    p,s=check.body(model),check.body(source_model);errors=[];soles={};contacts=[];jointrows=[]
    if set(p)!=set(s):errors.append('posture changes topology')
    maxsize=max(float(np.abs(check.size(p[n])-check.size(s[n])).max()) for n in s)
    if maxsize>1e-9:errors.append('posture changes local body dimensions')
    if any(p[n]['uuid']!=s[n]['uuid'] or p[n]['faces']!=s[n]['faces'] for n in s):errors.append('posture changes identities or UVs')
    if model['textures']!=source_model['textures'] or model['resolution']!=source_model['resolution']:errors.append('posture changes texture')
    head=Rotation.from_euler('xyz',p['head']['rotation'],degrees=True).as_matrix()
    forward=head@np.array([0.,0.,-1.]);up=head@np.array([0.,1.,0.])
    if not np.allclose(forward,[0,0,-1],atol=1e-9,rtol=0) or not np.allclose(up,[0,1,0],atol=1e-9,rtol=0):errors.append('head gaze is not level and forward')
    for side in ('R','L'):
        points=check.vertices(p['leg_'+side+'_foot']);bottom=points[np.abs(points[:,1]-points[:,1].min())<EPS]
        flat=len(bottom)==4 and bool(np.abs(bottom[:,1]).max()<EPS)
        soles[side]={'corners_u':bottom.tolist(),'min_y_u':float(points[:,1].min()),'max_y_u':float(bottom[:,1].max()),'flat_on_floor':flat}
        if not flat:errors.append('sole not fully on floor '+side)
    structural=check.structural_pairs(p)
    for a,b in check.joints(p):
        ov=check.geometry.sat_overlap(p[a],p[b]);dim=check.geometry.contact_dimension(p[a],p[b]) if abs(ov)<=EPS else 3 if ov>EPS else -1
        ok=ov>=-EPS and dim>=2
        jointrows.append({'parts':[a,b],'sat_overlap_u':ov,'contact_dimension':dim,'connected':ok})
        if not ok:errors.append('posture gap or point/edge joint '+a+'/'+b)
    allowances=check.load(R3/'data/cases.json')['collision_allowances']
    for a,b in itertools.combinations(p,2):
        if frozenset((a,b)) in structural:continue
        if any(a.startswith('hand_'+side+'_') and b.startswith('hand_'+side+'_') for side in ('R','L')):continue
        ov=check.geometry.sat_overlap(p[a],p[b])
        if ov<=EPS:continue
        previous=check.geometry.sat_overlap(s[a],s[b]);allowance=check.geometry.find_allowance(case,'measurement',(a,b),ov,allowances)
        newly_deeper=previous<=EPS or ov>previous+1e-4
        contacts.append({'parts':[a,b],'source_sat_u':previous,'posture_sat_u':ov,'change_u':ov-previous,
                         'new_or_deeper':newly_deeper,'declared_limit_u':allowance['max_sat_overlap_u'] if allowance else None})
        if allowance is None:errors.append(f'undeclared posture overlap {a}/{b} {ov:.6g}u')
        if newly_deeper:errors.append(f'new/deeper posture overlap {a}/{b} {ov-previous:.6g}u')
    seamrows=[]
    seams=[('head','neck'),('neck','chest'),('chest','abdomen'),('abdomen','pelvis')]
    for side in ('R','L'):
        seams.extend([('pelvis','leg_'+side+'_thigh'),('leg_'+side+'_thigh','leg_'+side+'_shin'),('leg_'+side+'_shin','leg_'+side+'_foot')])
    for upper,lower in seams:
        r=check.r3check.projected_joint_face_gap(p[upper],p[lower]);seamrows.append({'parts':[upper,lower],**r})
        if r['applicable'] and r.get('maximum_air_gap_u') is not None and r['maximum_air_gap_u']>.001:errors.append('visible mating-face gap '+upper+'/'+lower)
    # Breast containment is evaluated in the chest's current local frame;
    # world Z would give false failures when the chest is tilted.
    bust=[]
    if case['sex']=='F':
        chest=p['chest'];R=Rotation.from_euler('xyz',chest['rotation'],degrees=True).as_matrix();o=np.asarray(chest['origin'])
        required=min(.1*check.r2check.age_scale('F',case['age'],'frame'),.1*check.size(chest)[2])
        for side in ('R','L'):
            local=(check.vertices(p['breast_'+side])-o)@R+o
            margin=float(chest['to'][2]-local[:,2].max());bust.append({'side':side,'chest_local_rear_margin_u':margin,'required_u':required})
            if margin<required-EPS:errors.append('posture breast rear containment '+side)
    errors.extend(check.r2check.uv_errors(model))
    world=np.concatenate([check.vertices(e) for e in p.values()])
    return {'status':'PASS' if not errors else 'FAIL','pass':not errors,'errors':errors,
            'maximum_local_size_error_u':maxsize,'max_local_dimension_error_u':maxsize,
            'head_forward_world':forward.tolist(),'head_up_world':up.tolist(),
            'sole_contacts':soles,'required_joints':jointrows,'new_or_deeper_nonjoint_contacts':[r for r in contacts if r['new_or_deeper']],
            'nonadjacent_contacts':contacts,'mating_face_closure':seamrows,'breast_back':bust,
            'shoulder_bridge_bounds':[check.shoulder_bridge_bounds(p,side) for side in ('R','L') if 'shoulder_'+side+'_bridge' in p],
            'world_bbox_u':[world.min(0).tolist(),world.max(0).tolist()],
            'static_scope':'Finite static cuboid geometry and appearance references; no physical COM, motion or joint-range validation.'}


def build_one(source_model,case,key):
    source=copy.deepcopy(source_model)
    model,row=pose_rules.build_posture(source,case['sex'],key,case['id'][2:])
    e,s=check.body(model),check.body(source)
    # The old R3 routine knows the chest/bust/limb boxes. Its global downward
    # insertion also visits bridge names, but does not rotate them. Replace
    # each bridge with its exact chest-relative rigid transform afterwards.
    chestR=Rotation.from_euler('xyz',e['chest']['rotation'],degrees=True).as_matrix()
    sourceR=Rotation.from_euler('xyz',s['chest']['rotation'],degrees=True).as_matrix()
    transform=chestR@sourceR.T
    for name in sorted(check.BRIDGES & set(s)):
        replacement=copy.deepcopy(s[name])
        pose_rules.transform_part(replacement,transform,s['chest']['origin'],e['chest']['origin'])
        e[name].update(replacement)
    row['r3_authoring_geometry_status_before_bridge_attachment']=row['audit']['status']
    row['audit']=audit_posture(model,source,case,row)
    pid='posture-'+case['id']+'-'+key
    model['name']='LifeRP P01-01-BODY-R4 '+pid+' / '+pose_rules.POSES[key]['label']
    model['model_identifier']=pid.lower().replace('-','_')+'_body_r4'
    row.update(id=pid,body_case=case['id'][2:],source_body_case=case['id'],
               input_body_parameters=case['parameters'],formal_adoption=False,
               inherited_pose_definition='body-r3/tools/posture_rules.py::POSES['+key+']',
               shoulder_bridge_motion='Rigid chest-relative transform; original local dimensions and UV kept.')
    row['explanation_ja']['揃えたもの']='同じ変更後の体格と入力・箱寸法・無地。BODY-R3の6姿勢定義を保持。'
    return model,row


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--case-ids',nargs='+',required=True);ap.add_argument('--keys',nargs='+',default=list(POSE_KEYS))
    ap.add_argument('--merge-existing',action='store_true',help='Replace only requested new R4 pose IDs and preserve every other saved R4 pose file and manifest record.')
    args=ap.parse_args()
    if any(k not in POSE_KEYS for k in args.keys):raise ValueError('unknown posture')
    cases=check.load(EDITION/'data/cases.json')['cases'];extra=check.load(EDITION/'data/comparison-cases.json')
    cases += extra['cases'] if isinstance(extra,dict) else extra;lookup={c['id']:c for c in cases}
    before=check.verify_protected();assert before['pass'],'protected source changed'
    previous=check.load(EDITION/'data/posture-rechecks.json') if args.merge_existing else None
    requested={'posture-'+cid+'-'+key for cid in args.case_ids for key in args.keys}
    preserved=[]
    if previous:
        for row in previous['poses']:
            if row['id'] not in requested:
                path=(EDITION/row['model_path']).resolve()
                actual=check.digest(path)
                if actual!=row['model_sha256']:raise ValueError('existing pose SHA mismatch before selective refresh: '+row['id'])
                preserved.append({'id':row['id'],'path':row['model_path'],'sha256':actual})
    rows=[];jobs=[];unexpected=[];documented=[]
    for cid in args.case_ids:
        case=lookup[cid];source_path=check.resolve(case['models']['measurement']);source=check.load(source_path)
        for key in args.keys:
            model,row=build_one(source,case,key)
            policy=EXPECTED_REJECTIONS.get((cid,key))
            allowed=row['audit']['pass']
            covered=False
            if not allowed and policy:
                pairtexts=['/'.join(pair) for pair in policy['pairs']]
                covered=all(any(pair in error for pair in pairtexts) and error.startswith(('undeclared posture overlap','new/deeper posture overlap')) for error in row['audit']['errors'])
            classification='ACCEPTED_STATIC_SAMPLE' if allowed else 'DOCUMENTED_REJECTED_COMBINATION' if covered else 'UNEXPECTED_FAILURE'
            row.update(allowed=allowed,classification=classification,case_id=cid,original_label_ja=row['label_ja'])
            if not allowed:
                row['label_ja']+='（不許容）'
                row['rejection']=policy if covered else {'reason_ja':'想定外の不成立。要調査。'}
                (documented if covered else unexpected).append({'id':row['id'],'case_id':cid,'posture_key':key,'errors':row['audit']['errors'],**row['rejection']})
            path=EDITION/('models' if allowed else 'diagnostics')/(row['id']+'.bbmodel')
            check.write(path,model)
            row.update(source_model=os.path.relpath(source_path,EDITION),source_sha256=check.digest(source_path),
                       model_path=os.path.relpath(path,EDITION),model_sha256=check.digest(path))
            rows.append(row);jobs.append({'id':row['id'],'model_path':str(path.relative_to(REPO)),
                                         'pose':'static_posture','views':['front','side']})
    refreshed_count=len(rows)
    if previous:
        replacements={r['id']:r for r in rows};job_replacements={r['id']:r for r in jobs}
        previous_ids={r['id'] for r in previous['poses']};previous_job_ids={r['id'] for r in previous['jobs']}
        rows=[replacements.get(r['id'],r) for r in previous['poses']]+[r for r in rows if r['id'] not in previous_ids]
        jobs=[job_replacements.get(r['id'],r) for r in previous['jobs']]+[r for r in jobs if r['id'] not in previous_job_ids]
        for row in preserved:
            if check.digest((EDITION/row['path']).resolve())!=row['sha256']:
                raise ValueError('unrequested R4 pose file changed during selective refresh: '+row['id'])
        # Aggregate the complete retained manifest, not only the refreshed subset.
        unexpected=[];documented=[]
        for row in rows:
            if row['allowed']:continue
            item={'id':row['id'],'case_id':row['case_id'],'posture_key':row['posture_key'],
                  'errors':row['audit']['errors'],**row['rejection']}
            (documented if row['classification']=='DOCUMENTED_REJECTED_COMBINATION' else unexpected).append(item)
    after=check.verify_protected();assert after['pass'],'protected source changed'
    all_case_ids=list(dict.fromkeys((previous['case_ids'] if previous else [])+args.case_ids))
    all_pose_keys=list(dict.fromkeys((previous['pose_keys'] if previous else [])+args.keys))
    result={'version':'P01-01-BODY-R4','scope':'Selected changed-body rechecks; R3 saved 36 postures remain untouched.',
            'case_ids':all_case_ids,'pose_keys':all_pose_keys,'pose_model_count':len(rows),
            'reference_pose_definitions':copy.deepcopy(pose_rules.POSES),'poses':rows,'jobs':jobs,
            'accepted_pose_count':sum(r['allowed'] for r in rows),'rejected_combination_count':len(documented),
            'expected_rejections':documented,'unexpected_failures':unexpected,
            'status':'FAIL' if unexpected else 'PASS_WITH_DOCUMENTED_REJECTIONS' if documented else 'PASS'}
    check.write(EDITION/'data/posture-rechecks.json',result)
    check.write(EDITION/'proof/posture-recheck-audit.json',{'version':'P01-01-BODY-R4','status':result['status'],
        'count':len(rows),'protected_inputs':after,'accepted_pose_count':result['accepted_pose_count'],
        'expected_rejections':documented,'unexpected_failures':unexpected,
        'rows':[{'id':r['id'],'case_id':r['case_id'],'allowed':r['allowed'],'classification':r['classification'],**r['audit']} for r in rows]})
    if previous:
        check.write(EDITION/'proof/posture-selective-refresh.json',{'version':'P01-01-BODY-R4',
            'requested_case_ids':args.case_ids,'requested_pose_keys':args.keys,'refreshed_model_count':refreshed_count,
            'preserved_model_count':len(preserved),'preserved_models':preserved,
            'all_preserved_files_hash_exact':True,'saved_R3_postures_changed':False})
    policy={'version':'P01-01-BODY-R4','purpose':'Explicit finite rejected posture combinations; no input clamping or collision threshold expansion.',
            'cases':[{'case_id':cid,'posture_key':key,**value} for (cid,key),value in EXPECTED_REJECTIONS.items()],
            'female_belly_standard_bust_imposing_limit':{'flesh':1,'bust':0,'tested_safe_belly':.01,'tested_deeper_contact_belly':.02,
             'tested_exceeds_inherited_095_bound_belly':.04,'full_belly_contact_sat_u':.9854254922408212,
             'source_contact_sat_u':.9289706363361789,'note_ja':'0.01は見た目に十分な張り出しではないため、0.5や0.75を安全な代案とは扱わない。'},
            'mounting_experiment':{'forward_shift_u':[-.03,-.06,-.1,-.15,-.2,-.3],
             'result':'None restored the original contact while closing the chest/abdomen seam; no mounting correction adopted.'}}
    check.write(EDITION/'data/posture-recheck-policy.json',policy)
    print(json.dumps({'status':result['status'],'count':len(rows),'accepted':result['accepted_pose_count'],
                     'refreshed_count':refreshed_count,'preserved_count':len(preserved),
                     'documented_rejections':documented,'unexpected_failures':unexpected},ensure_ascii=False))
    return 0 if not unexpected else 2

if __name__=='__main__':raise SystemExit(main())
