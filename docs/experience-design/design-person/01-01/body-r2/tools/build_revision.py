#!/usr/bin/env python3
"""Save affected R1 derivatives and the explicitly requested new comparisons.

Does not invoke R1's all-case builder. Unchanged cases retain their original
file paths and hashes; updated files are edited from the saved R1 JSON.
"""
from __future__ import annotations
import copy,csv,hashlib,itertools,json,sys
from pathlib import Path
from review_rules import *

REPO=base.REPO
RAW_RENDER_ROOT=REPO.parent/'review-renders'

def csv_write(path,rows):
    fields=list(dict.fromkeys(k for row in rows for k in row))
    legacy.csv_write(path,rows,fields)

def new_cases():
    out=[]
    for sex in ('M','F'):
        for key,m,f,lab in [('ll',-1,-1,'筋肉が少なく、体脂肪が少ない'),('hl',1,-1,'筋肉が多く、体脂肪が少ない'),
                           ('lh',-1,1,'筋肉が少なく、体脂肪が多い'),('hh',1,1,'筋肉が多く、体脂肪が多い')]:
            out.append({'id':f'{sex}-mass-{key}','sex':sex,'age':25,'label':lab,
                        'parameters':{'muscle':m,'flesh':f},'role':'muscle-fat-matrix'})
        out.append({'id':sex+'-lean-narrow','sex':sex,'age':25,'label':'低筋量・低体脂肪で腰骨格が狭い',
                    'parameters':{'muscle':-1,'flesh':-1,'hip':-1},'role':'knee-boundary'})
    for group,params,lab in [('bust',{},'標準胸郭'),('thin-bust',{'thorax':-1},'薄い胸郭'),
                             ('lean-bust',{'muscle':-.7,'flesh':-1},'細身・薄い胸郭')]:
        for key,b,label in [('small',-1,'小さめ'),('large',1,'大きめ')]:
            out.append({'id':f'F-{group}-{key}','sex':'F','age':25,'label':lab+'・バスト'+label,
                        'parameters':{**params,'bust':b},'role':'bust-only'})
    return out

def state_notes(c):
    p=c['parameters'];sex='男性' if c['sex']=='M' else '女性'
    m,f=p.get('muscle',0),p.get('flesh',0)
    state=c['label']+'の'+sex+'素体。'
    if c.get('role')=='muscle-fat-matrix':
        state=('筋肉が多く' if m>0 else '筋肉が少なく')+('、体脂肪が多い。' if f>0 else '、体脂肪が少ない。')
        return {'state':state,'changed':'筋肉量と体脂肪の見た目だけを組み合わせた。',
                'held':'身長・骨格・姿勢・無地は4体で同じ。女性のバスト入力と前側の面も固定。',
                'look':'肩・上腕・太ももの張りと、下腹・脇腹・腰まわりの厚みを比べる。'}
    if 'bust' in p:
        return {'state':state,'changed':'胸の高さと前への突出だけをバスト入力で変えた。',
                'held':'同じ組では胸郭・身長・筋肉量・体脂肪・姿勢を固定。',
                'look':'正面の胸の高さと、真横で胸郭前面から出る量を見る。背中への突出はない。'}
    if c.get('role')=='knee-boundary':
        return {'state':state,'changed':'細い太ももの幅と中心を、すねの輪郭を包む最小量だけ補正。',
                'held':'膝の高さ・すね・足・足裏・身長は修正前と同じ。',
                'look':'膝の内側と外側ですねが張り出さず、左右の脚が接触しないことを見る。'}
    return {'state':state,'changed':'保存済みの入力条件を保持し、胸の後端または膝の接合だけを必要時に補正。',
            'held':'このケースの身長・骨格入力・年齢・測定姿勢はBODY-R1と同じ。',
            'look':'ケース名で示した寸法差と、胸・膝・足裏のつながりを見る。'}

def main():
    for d in ('models','data','proof','textures','figures'):(EDITION/d).mkdir(exist_ok=True)
    baseline=read(R1/'data/cases.json');old_params={c['id']:c for c in read(R1/'data/case-parameters.json')['cases']}
    original_hashes={str(p.relative_to(R1)):base.sha(p) for p in sorted(R1.rglob('*')) if p.is_file() and '__pycache__' not in str(p)}
    old_measure={r['case_id']:r for r in read(R1/'data/measurements.json')['values']}
    raw_cases=[];edit_records=[];updates=[];unchanged=[]
    # No regeneration of the 56 stored cases: edit the saved 3 pose files.
    for old in baseline['cases']:
        c=copy.deepcopy(old);cid=c['id'];raw={};changes={}
        for pose,rel in old['models'].items():
            source_model=read(R1/rel)
            revised,edits=review_corrections(source_model,c['sex'],c['age'])
            raw[pose]=revised;changes[pose]=edits
        affected=any(changes.values())
        c['role']=old_params[cid]['role'];c['provenance']='edited saved BODY-R1 case' if affected else 'unchanged saved BODY-R1 case'
        c['models']={pose:('models/'+Path(path).name if affected else '../body-r1/'+path) for pose,path in old['models'].items()}
        (updates if affected else unchanged).append(cid)
        c['description']=state_notes(c);raw_cases.append((c,raw,affected,False))
        if affected:edit_records.append({'case_id':cid,'source_commit':BASE_COMMIT,'source_models':old['models'],'pose_edits':changes})
    for c in new_cases():
        cid=c['id'];raw={};v=None
        for pose,key in [('relaxed_down','measurement'),('open','T')]:
            raw[key],v=derive(c['sex'],pose,c['age'],**c['parameters'])
        raw['seat']=base.seat_fixture(raw['T'])
        errors=dimensional_reasons(raw['measurement'],c['sex'],c['age'])
        if errors:raise ValueError((cid,errors))
        c.update(measurement_source_pose='relaxed_down',seat_source_pose='open',pose_sources={'seat':'open','supine':'open'},
                 models={p:f'models/{cid}__{p}.bbmodel' for p in raw},source_commit=base.SOURCE_COMMIT,
                 provenance='new requested comparison; frozen v16/v17 plus BODY-R2 rules',description=state_notes(c))
        raw_cases.append((c,raw,True,True));edit_records.append({'case_id':cid,'new_case':True,'pose_edits':{'T':v['review_corrections']}})
    layout=updated_layout(raw[p] for _,raw,affected,_ in raw_cases if affected for p in raw)
    write(EDITION/'data/atlas-layout.json',layout)
    cases=[];params=[];measures=[];deltas=[];boxes=[];uv_rows=[];physical_files=[]
    for c,raw,affected,is_new in raw_cases:
        cid=c['id'];sex=c['sex'];age=c['age'];files={}
        for pose,model in raw.items():
            path=EDITION/c['models'][pose]
            if affected:
                model,uv,png=base.apply_atlas(model,layout)
                model['name']=f'LifeRP {VERSION} {cid} {pose}'
                model['model_identifier']=cid.lower().replace('-','_')+'_body_r2'
                write(path,model);physical_files.append(str(path.relative_to(EDITION)))
                if pose=='measurement':(EDITION/'textures'/f'{cid}-plain.png').write_bytes(png)
            else:
                model=read(path);uv=[]
                for e in model['elements']:
                    for face in base.FACES:
                        v=e['faces'][face]['uv'];wh=[abs(v[2]-v[0]),abs(v[3]-v[1])]
                        uv.append({'element':e['name'],'face':face,'uv':v,'size_u':list(base.face_size(e,face)),
                                   'pixels':wh,'u_per_px':[x/y for x,y in zip(base.face_size(e,face),wh)]})
            files[pose]={'path':c['models'][pose],'sha256':base.sha(path)}
            for e in model['elements']:
                boxes.append({'case_id':cid,'pose':pose,'element':e['name'],'uuid':e['uuid'],
                              'from_u':e['from'],'to_u':e['to'],'origin_u':e['origin'],
                              'rotation_degrees':e['rotation'],'size_u':base.clean(base.size(e))})
            if pose=='measurement':uv_rows.extend({'case_id':cid,**u} for u in uv)
        c['model_files']=files;cases.append(c)
        pp=copy.deepcopy(old_params.get(cid,{}));pp.update(c)
        pp['parameters_effective']=base.physical_parameters(sex,age,{k:v for k,v in c['parameters'].items() if k!='bust'})
        pp['parameters_effective']['p']['bust']=c['parameters'].get('bust',0)
        params.append(pp)
        mr=legacy.measurements(raw['measurement'],sex,age,cid) if affected else copy.deepcopy(old_measure[cid])
        measures.append(mr)
        for pose,src_pose in [('measurement',c['measurement_source_pose']),('T','open')]:
            deltas.append({'case_id':cid,'pose':pose,'source_pose':src_pose,'source_sha256':base.sha(base.source_path(sex,src_pose)),
                           'changes':base.geometry_delta(base.source(sex,src_pose),raw[pose])})
    allowances=copy.deepcopy(baseline['collision_allowances'])
    for sex in ('M','F'):
        allowances.extend([
            {'sex':sex,'case_ids':[sex+'-mass-hh'],'poses':['measurement'],'pairs':[['abdomen','arm_R_upper'],['abdomen','arm_L_upper']],
             'max_sat_overlap_u':.25,'reason':'Review-specific resting soft-tissue contact in common M10 pose; visual review required. Not a global body allowance.'},
            {'sex':sex,'case_ids':[sex+'-mass-hh'],'poses':['measurement'],'pairs':[['arm_R_lower','leg_R_thigh'],['arm_L_lower','leg_L_thigh']],
             'max_sat_overlap_u':.15,'reason':'Review-specific shallow forearm/thigh resting contact in common M10 pose; visual review required. Not animation clearance.'}])
    write(EDITION/'data/cases.json',{'version':VERSION,'base_commit':BASE_COMMIT,'case_count':len(cases),'retained_original_case_count':56,
          'updated_existing_cases':updates,'unchanged_existing_cases':unchanged,'new_cases':[c['id'] for c in new_cases()],
          'cases':cases,'collision_allowances':allowances,'postures_separate_manifest':'postures.json'})
    write(EDITION/'data/case-parameters.json',{'version':VERSION,'cases':params})
    write(EDITION/'data/measurements.json',{'version':VERSION,'values':measures,'unit':'1m = 16u','posture_measurements':'postures.json'})
    write(EDITION/'data/geometry-deltas.json',{'version':VERSION,'cases':deltas})
    write(EDITION/'data/revision-edits.json',{'version':VERSION,'base_commit':BASE_COMMIT,'changes':edit_records})
    csv_write(EDITION/'data/measurements.csv',measures);csv_write(EDITION/'data/box-dimensions.csv',boxes);csv_write(EDITION/'data/uv-faces.csv',uv_rows)
    write(EDITION/'proof/source-preservation.json',{'version':VERSION,'base_commit':BASE_COMMIT,'r1_sha256':original_hashes,
        'fixed_source_sha256':{str(base.source_path(s,p).relative_to(REPO)):base.sha(base.source_path(s,p)) for s,p in base.SOURCE_HASHES},
        'case_update_method':'read and minimally edit saved R1 JSON; no baseline builder invoked','updated':updates,'unchanged':unchanged,
        'new_physical_model_files':physical_files})

    # Keep previous source jobs; change only paths whose actual model changed.
    lookup={c['id']:c for c in cases};jobs=copy.deepcopy(read(R1/'data/render-jobs.json')['jobs'])
    for job in jobs:
        oldpath=Path(job['model_path']);name=oldpath.name
        if (EDITION/'models'/name).exists():job['model_path']=str((EDITION/'models'/name).relative_to(REPO))
        # Existing UV diagnostic derivatives need the same knee repair, but keep
        # their exact diagnostic textures and UV face coordinates.
        elif name.endswith(('_checker.bbmodel','_lines.bbmodel')):
            src=REPO/oldpath;cid=name.split('__')[0]
            if cid in updates:
                model=read(src);c=lookup[cid];revised,ed=review_corrections(model,c['sex'],c['age'])
                if ed:
                    write(EDITION/'models'/name,revised)
                    job['model_path']=str((EDITION/'models'/name).relative_to(REPO))
    for c in cases:
        if c['id'] not in {x['id'] for x in new_cases()}:continue
        path=str((EDITION/c['models']['measurement']).relative_to(REPO));cid=c['id']
        jobs.append({'id':cid,'model_path':path,'pose':'measurement','views':['front','side','back','oblique']})
        if c['role']=='muscle-fat-matrix':
            jobs.append({'id':cid+'-play','model_path':path,'views':['play4',{
                'name':'play4side','projection':'perspective','width':960,'height':540,'direction':[1,0,0],
                'center':[0,16,0],'distance_m':4,'camera_y_u':25.6,'horizontal_fov_degrees':70,'ground':True}]})
    # Before diagrams are explicitly old / diagnostic, never a current case.
    breast_ids=['F-lean','F-thorax-low','F-muscle-low','F-tall-lean']
    for cid in breast_ids:
        for prefix,path in [('before-',R1/'models'/f'{cid}__measurement.bbmodel'),('detail-',EDITION/lookup[cid]['models']['measurement'])]:
            e=base.elems(read(path));cy=(e['chest']['from'][1]+e['chest']['to'][1])/2-.3
            jobs.append({'id':prefix+cid,'model_path':str(path.relative_to(REPO)),
                'views':[{'name':v,'direction':d,'center':[0,cy,-.3],'span':8,'width':720,'height':720,
                'selected_names':['chest','abdomen','neck','breast_R','breast_L']} for v,d in [('side',[1,0,0]),('back',[0,0,1])]]})
    for sex in ('M','F'):
        cid=sex+'-lean-narrow';c=lookup[cid]
        old,_=base.derive(sex,'relaxed_down',25,**c['parameters']);before=EDITION/'models'/f'diagnostic-before-{cid}.bbmodel'
        old,_,_=base.apply_atlas(old,read(R1/'data/atlas-layout.json'));write(before,old)
        for prefix,path in [('before-',before),('detail-',EDITION/c['models']['measurement'])]:
            e=base.elems(read(path));cy=e['leg_R_shin']['to'][1]
            jobs.append({'id':prefix+cid,'model_path':str(path.relative_to(REPO)),
                 'views':[{'name':v,'direction':direction,'center':[0,cy,0],'span':5.4,'width':900,'height':700,
                           'selected_names':['leg_R_thigh','leg_R_shin','leg_L_thigh','leg_L_shin']}
                          for v,direction in [('front',[0,0,-1]),('side',[1,0,0])]],
                 'detail_crop':'intentional knee close-up, full thigh and shin extend outside frame'})
    diagnostic_rows=[]
    for sex in ('M','F'):
        params_bad={'height':-1,'shoulder':-1,'thorax':-1,'hip':-1,'muscle':1,'flesh':1}
        cid=f'diagnostic-{sex}-short-narrow-hh';raw_bad,_=derive(sex,'relaxed_down',25,**params_bad)
        saved_bad,_,_=base.apply_atlas(raw_bad,layout);path=EDITION/'models'/(cid+'.bbmodel')
        saved_bad['name']='BODY-R2 不許容例 / '+cid;write(path,saved_bad)
        jobs.append({'id':cid,'model_path':str(path.relative_to(REPO)),
                     'views':['front','side','oblique'],'role':'rejected diagnostic; excluded from current cases'})
        diagnostic_rows.append({'id':cid,'sex':sex,'age':25,'parameters':params_bad,
           'model_path':str(path.relative_to(EDITION)),'sha256':base.sha(path),'status':'REJECTED_GEOMETRY',
           'reason':'腹と上腕の接触上限超過、腹と前腕等の未許容交差。比較用で現行72ケースへ含めない。'})
    write(EDITION/'data/rejected-diagnostics.json',{'version':VERSION,'cases':diagnostic_rows,'source_audit':'../proof/review-boundary-audit.json'})
    if (EDITION/'data/postures.json').exists():jobs.extend(read(EDITION/'data/postures.json')['jobs'])
    write(EDITION/'data/render-jobs.json',{'version':VERSION,'jobs':jobs})
    write(EDITION/'data/review-plan.json',{'version':VERSION,
        'breast_pairs':[{'case_id':c,'before':'before-'+c,'after':'detail-'+c} for c in breast_ids],
        'bust_groups':[{'title':'標準胸郭でバストだけを比較','ids':['F-bust-small','F-standard','F-bust-large'],'held':'標準胸郭・177.5cm・筋肉0・体脂肪0・測定直立'},
                       {'title':'薄い胸郭でバストだけを比較','ids':['F-thin-bust-small','F-thorax-low','F-thin-bust-large'],'held':'胸郭奥行き-1・177.5cm・筋肉0・体脂肪0・測定直立'},
                       {'title':'細身でバストだけを比較','ids':['F-lean-bust-small','F-lean','F-lean-bust-large'],'held':'標準骨格・177.5cm・筋肉-0.7・体脂肪-1・測定直立'}],
        'matrix':{s:[s+'-mass-'+k for k in ['ll','hl','lh','hh']] for s in ['M','F']},
        'knees':{s:{'before':'before-'+s+'-lean-narrow','after':'detail-'+s+'-lean-narrow','case_id':s+'-lean-narrow'} for s in ['M','F']},
        'rejected':diagnostic_rows,'posture_manifest':'postures.json','current_case_count':len(cases)})
    print(json.dumps({'current_cases':len(cases),'updated_existing':updates,'unchanged_existing_count':len(unchanged),
                      'new_case_count':len(new_cases()),'new_body_models':len(physical_files),'render_jobs':len(jobs),
                      'atlas':[layout['width'],layout['height']]},ensure_ascii=False))

if __name__=='__main__':main()
