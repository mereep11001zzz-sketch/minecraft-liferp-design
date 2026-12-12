#!/usr/bin/env python3
"""26 targeted static poses for 6 new chest comparisons and 1 reused comparison.

Three structural/volume boundary representatives receive all six poses. Four
smaller cubes on the unchanged standard body receive forward/braced only;
the other four poses of these combinations are explicitly unverified.
"""
from pathlib import Path
import copy, importlib.util, json, sys
import numpy as np

HERE=Path(__file__).resolve().parents[1]
R1=HERE.parent/'final-review-r1'
REPO=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(R1/'tools'))
import final_geometry as g
import build_postures as p1
import uv_audit as uv

def load_old_posture_rules():
    p=HERE.parent/'body-r3/tools/posture_rules.py'
    sys.path.insert(0,str(p.parent))
    sp=importlib.util.spec_from_file_location('r2_saved_posture_rules',p)
    mod=importlib.util.module_from_spec(sp);sys.modules[sp.name]=mod;sp.loader.exec_module(mod)
    return mod

def rel(p): return str(Path(p).resolve().relative_to(REPO))
def save(p,v): g.save(p,v)

def build():
    manifest=g.load(HERE/'data/bust-cases.json');cases=copy.deepcopy(manifest['cases'])
    reused=next(c for c in manifest['reused_cases'] if c['id']=='F-cube-small')
    cases.insert(1,{'id':'bust-s220-face80','reused_case_id':'F-cube-small',
                   'source_body':'standard','inputs':reused['inputs'],'models':reused['models']})
    saved={p['posture_key']:p for p in g.load(R1/'data/postures.json')['poses']
           if p['sex']=='F' and p['source_body_case']=='F-standard'}
    rule=load_old_posture_rules();rows=[];sources={}
    allkeys=['natural','upright','forward','imposing','weight_shift','braced']
    full={'bust-low-s280-explicit-face87','bust-thin-s280-explicit-opening0p5','bust-s290-volume-comparison'}
    coverage=[]
    for c in cases:
        bodypath=REPO/c['models']['measurement'];body=g.load(bodypath)
        keys=allkeys if c['id'] in full else ['forward','braced']
        coverage.append({'body_case':c.get('reused_case_id',c['id']),'tested_postures':keys,
          'not_verified_postures':[k for k in allkeys if k not in keys],
          'selection_reason_ja':'胸郭が変わる端、または立方体一辺を増した端は6姿勢。標準胸郭の小さい箱4例は腕と胸が接近する前かがみ・身構えを追加し、残る姿勢の合格へ一般化しない。'})
        for key in keys:
            source_record=saved[key];sourcepath=REPO/source_record['model_path']
            sources[rel(sourcepath)]=g.sha(sourcepath);old=g.load(sourcepath)
            authored=None
            if c['source_body']=='standard':
                # Exactly retain the current R1 arm placement, including the
                # separately approved-for-review +2 degree braced candidate.
                model=p1.replace_bust_in_pose(old,body)
                audit=p1.audit_pose(model,old,body,source_record)
                mode='Replace two chest cubes in immutable R1 standard pose; preserve nonchest geometry.'
            else:
                # No saved low/thin posture exists. Apply the saved static
                # joint-mounting rule to this already-authored body only.
                model,authored=rule.build_posture(body,'F',key,c['id'])
                audit=p1.audit_pose(model,model,body,authored)
                nonbreast_contacts=[r for r in authored['audit']['new_or_deeper_nonjoint_contacts']
                                   if not any(n.startswith('breast_') for n in r['parts'])]
                joint_failures=[r for r in authored['audit']['required_joints'] if not r['connected']]
                audit['new_pose_authoring']={
                    'source_body_sha256':g.sha(bodypath),'rules_source':rel(HERE.parent/'body-r3/tools/posture_rules.py'),
                    'rules_sha256':g.sha(HERE.parent/'body-r3/tools/posture_rules.py'),
                    'all_local_box_dimensions_preserved':authored['audit']['max_local_dimension_error_u']<1e-8,
                    'static_joint_mounts':authored['audit']['static_joint_mounts'],
                    'required_joint_failures':joint_failures,
                    'nonbreast_new_or_deeper_contacts':nonbreast_contacts,
                    'source_audit_unfiltered':authored['audit']['status'],
                    'source_audit_chest_pairs_rechecked_by_exact_intersection':True}
                for err,fail in [('required joint disconnected',joint_failures),('new nonbreast contact',nonbreast_contacts)]:
                    if fail:audit['errors'].append(err)
                audit['status']='FAIL' if audit['errors'] else 'PASS'
                mode='New same-body static example using saved R3 joint-mounting rules; no local dimension edits.'
            cid='posture-'+c['id']+'-'+key
            model['name']='LifeRP FINAL-REVIEW-R2 '+cid
            model['model_identifier']=cid.replace('-','_')
            folder='models' if audit['status']=='PASS' else 'diagnostics'
            target=HERE/folder/(cid+'.bbmodel')
            save(target,model);u=uv.audit_model(target)
            assert u['pass'],(cid,u['issues'])
            r={'id':cid,'sex':'F','body_case':c.get('reused_case_id',c['id']),'posture_key':key,
               'label_ja':source_record['label_ja'],'parameters':source_record['parameters'],
               'source_body_model':rel(bodypath),'source_body_sha256':g.sha(bodypath),
               'source_reference_pose':rel(sourcepath),'source_reference_sha256':g.sha(sourcepath),
               'model_path':rel(target),'model_sha256':g.sha(target),'mode':mode,
               'chest_inputs':c['inputs'],'audit':audit,'UV_pass':True,
               'status':'数値成立・外観要判断' if audit['status']=='PASS' else '未成立・診断のみ',
               'formal_adoption':False,'allowed':audit['status']=='PASS',
               'inherited_standard_braced_arm_extra_deg':2 if key=='braced' and c['source_body']=='standard' else 0,
               'support_label_ja':source_record['support_label_ja']}
            if authored:r['authored_static_record']=authored
            rows.append(r)
            print(cid,audit['status'],','.join(audit['errors']))
    assert len(rows)==26
    for path,h in sources.items(): assert g.sha(REPO/path)==h
    initial=g.load(HERE/'data/bust-thin-initial-placement.json')
    initial_body=g.load(REPO/initial['model']);diagnostics=[];trials=[]
    for key in ['forward','braced']:
        before,authored=rule.build_posture(initial_body,'F',key,'thin-initial-placement')
        before_audit=p1.audit_pose(before,before,initial_body,authored)
        assert before_audit['status']=='FAIL'
        cid='posture-bust-thin-initial-placement-'+key
        # Retain the first failed original at its original diagnostic path.
        target=HERE/'diagnostics'/('posture-bust-thin-s280-explicit-opening0p5-'+key+'.bbmodel')
        before['name']='LifeRP FINAL-REVIEW-R2 '+cid
        before['model_identifier']=cid.replace('-','_');save(target,before)
        diagnostic={'id':cid,'model_path':rel(target),'model_sha256':g.sha(target),
          'source_body_model':initial['model'],'source_body_sha256':initial['sha256'],
          'inputs':initial['inputs'],'posture_key':key,'audit':before_audit,
          'status':'未成立・初回位置の診断','allowed':False,
          'after_id':'posture-bust-thin-s280-explicit-opening0p5-'+key,
          'changed_input_only':{'anchor_x_u':[g.STANDARD['anchor_x_u'],.05]}}
        diagnostics.append(diagnostic)
        for ax in [g.STANDARD['anchor_x_u'],.15,.10,.05]:
            args={**initial['inputs'],'anchor_x_u':ax}
            trial_body,_=g.apply_bust(initial_body,**args);trial_body,_=uv.add_bust_texture(trial_body)
            trial=p1.replace_bust_in_pose(before,trial_body)
            audit=p1.audit_pose(trial,before,trial_body,authored)
            trials.append({'posture_key':key,'anchor_x_u':ax,'status':audit['status'],
              'external_intersections':[{k:v for k,v in p.items() if k!='vertices_u'} for p in audit['external_bust_intersections']],
              'nonbreast_geometry_preserved':audit['nonbreast_elements_unchanged']==len(before['elements'])-2})
    save(HERE/'data/posture-cases.json',{'edition':'P01-01-FINAL-REVIEW-R2',
        'poses':rows,'pose_count':len(rows),'pass_count':sum(r['allowed'] for r in rows),
        'failure_count':sum(not r['allowed'] for r in rows),'coverage':coverage,
        'diagnostic_poses':diagnostics,'diagnostic_pose_count':len(diagnostics),
        'reused_R1_required_poses':38,'old_poses_regenerated':False,
        'whole_continuous_input_domain_verified':False,'dynamic_contact_tested':False,
        'physical_center_of_mass_tested':False})
    save(HERE/'data/posture-thin-placement-trials.json',{
        'fixed_inputs_except_anchor_x':initial['inputs'],'trials':trials,
        'declared_candidate_anchor_x_u':.05,'automatic_fitting':False,
        'selection_reason_ja':'0.28256/0.15/0.10uは前かがみ又は身構えの交差が残る。0.05uは両姿勢で交差を解消し、中央の隙間は約0.10035u。狭い中央と開き0.5°の外観は要判断。'})
    # The R1 +2 degree before/after is retained exactly. Its before file is a
    # failure diagnostic, not silently a current candidate.
    failure=g.load(R1/'data/posture-first-failure.json')
    save(HERE/'data/posture-r1-arm-comparison.json',{
        'after':saved['braced'],
        'before':failure,
        'declared_change':g.load(R1/'data/posture-adjustments.json'),
        'policy':'R1 originals retained unchanged; +2 degree candidate is not generalized to every body.'})

if __name__=='__main__': build()
