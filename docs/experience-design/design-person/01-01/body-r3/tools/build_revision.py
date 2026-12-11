#!/usr/bin/env python3
"""Selectively update saved BODY-R2 derivatives for BODY-R3.

Reads all72 for ledgers; only affected32 case files are edited and written.
Historical R1/R2 and frozen v16/v17 files are never write destinations.
"""
from __future__ import annotations
import copy,csv,json,os,sys
from pathlib import Path
from composition_rules import *

REPO=base.REPO

def relative(path):return os.path.relpath(Path(path).resolve(),EDITION)
def save(path,value):base.write_json(path,value)
def csv_write(path,rows):
    fields=list(dict.fromkeys(k for r in rows for k in r))
    r2.legacy.csv_write(path,rows,fields)

def notes(c):
    p=c['parameters'];m=p.get('muscle',0);f=p.get('flesh',0)
    if p.get('bust',0)<0:
        return {'state':c['label']+'。','changed':'小さめの左右胸箱だけ、外側の幅・露出面の高さ・角度・取り付けを見直した。',
                'held':'同じ組の体格・胸郭・姿勢、胸の中央の隙間。標準と大きめのバスト造形。',
                'look':'正面の横長感、真横と斜めの前面接合、実断面の背面余裕を見る。'}
    if m or f:
        return {'state':c['label']+'。','changed':'筋肉は胸の横幅と上腕の張り、脂肪は脇腹・腰・下腹・背中・太ももの厚み。',
                'held':'保存された身長・骨格入力・姿勢角度。女性のバストの見える形と寸法。',
                'look':'正面の肩から上腕と脇腹、真横の下腹・背面・太ももを見分ける。'}
    return {'state':c['label']+'。','changed':'今回の形状変更なし。BODY-R2で選ばれている原本をそのまま引き継ぐ。',
            'held':'保存済みの全ての箱寸法・座標・回転・UV。男性v16・女性v17の標準原本も維持。',
            'look':'ケース名の身長・骨格・年齢の差を、以前と同じ尺度で確認する。'}

def main():
    for d in ('models','data','proof','textures'):(EDITION/d).mkdir(parents=True,exist_ok=True)
    prior=r2.read(R2/'data/cases.json');prior_params={c['id']:c for c in r2.read(R2/'data/case-parameters.json')['cases']}
    prior_measure={c['case_id']:c for c in r2.read(R2/'data/measurements.json')['values']}
    preserved={str(p.relative_to(REPO)):base.sha(p) for root in (R1,R2) for p in sorted(root.rglob('*')) if p.is_file() and '__pycache__' not in str(p)}
    frozen={str(base.source_path(s,p).relative_to(REPO)):base.sha(base.source_path(s,p)) for s,p in base.SOURCE_HASHES}
    pool=[];updated=[];unchanged=[]
    for old in prior['cases']:
        c=copy.deepcopy(old);raw={};records={}
        for pose,path in old['models'].items():
            src=(R2/path).resolve();source=r2.read(src)
            model,record=apply_saved(source,c,pose)
            raw[pose]=model;records[pose]={**record,'source_path':relative(src),'source_sha256':base.sha(src)}
        affected=any(r['geometry_changes'] for r in records.values())
        c['models']={pose:'models/'+Path(path).name if affected else relative(R2/path) for pose,path in old['models'].items()}
        c['description']=notes(c)
        c['provenance']='selectively edited saved BODY-R2 case' if affected else 'unchanged saved BODY-R2 current reference'
        c['revision_source_commit']=BASE_COMMIT
        (updated if affected else unchanged).append(c['id'])
        pool.append((c,raw,records,affected))
    layout=extended_layout(model for _,raw,_,affected in pool if affected for model in raw.values())
    save(EDITION/'data/atlas-layout.json',layout)
    cases=[];params=[];measures=[];boxes=[];uv_rows=[];deltas=[];revisions=[];new_files=[]
    for c,raw,records,affected in pool:
        cid=c['id'];sex=c['sex'];age=c['age'];files={}
        for pose,model in raw.items():
            path=EDITION/c['models'][pose]
            if affected:
                model,uv,png=base.apply_atlas(model,layout)
                model['name']=f'LifeRP {VERSION} {cid} {pose}'
                model['model_identifier']=cid.lower().replace('-','_')+'_body_r3'
                model['textures'][0]['name']=model['textures'][0]['name'].replace('BODY-R1','BODY-R3')
                save(path,model);new_files.append(relative(path))
                if pose=='measurement':(EDITION/'textures'/f'{cid}-plain.png').write_bytes(png)
            else:
                model=r2.read(path);uv=[]
                for ob in model['elements']:
                    for face in base.FACES:
                        q=ob['faces'][face]['uv'];wh=[abs(q[2]-q[0]),abs(q[3]-q[1])]
                        uv.append({'element':ob['name'],'face':face,'uv':q,'size_u':list(base.face_size(ob,face)),
                                   'pixels':wh,'u_per_px':[x/y for x,y in zip(base.face_size(ob,face),wh)]})
            raw[pose]=model
            files[pose]={'path':c['models'][pose],'sha256':base.sha(path)}
            for ob in model['elements']:
                boxes.append({'case_id':cid,'pose':pose,'element':ob['name'],'uuid':ob['uuid'],
                              'from_u':ob['from'],'to_u':ob['to'],'origin_u':ob['origin'],
                              'rotation_degrees':ob['rotation'],'size_u':base.clean(base.size(ob))})
            if pose=='measurement':uv_rows.extend({'case_id':cid,**row} for row in uv)
        c['model_files']=files;cases.append(c)
        pp=copy.deepcopy(prior_params[cid]);pp.update(c)
        pp['body_r2_parameters_effective']=pp.pop('parameters_effective',{})
        pp['composition_revision']=records['measurement']
        # Explicit R3 effective dimensions are measured from the saved model;
        # do not relabel the old R1 formula output as the current dimensions.
        pp['parameters_effective']={'p':copy.deepcopy(c['parameters']),'source':'saved BODY-R3 model',
            'boxes':{ob['name']:base.clean(base.size(ob)) for ob in raw['measurement']['elements']}}
        params.append(pp)
        mr=r2.legacy.measurements(raw['measurement'],sex,age,cid) if affected else copy.deepcopy(prior_measure[cid])
        if affected and 'seat' in raw:
            seated=base.elems(raw['seat']);standing=base.elems(raw['T'])
            surface=min(float(base.corners(seated['leg_'+s+'_thigh'])[:,1].min()) for s in ('R','L'))
            top=max(float(base.corners(ob)[:,1].max()) for ob in seated.values())
            torso_lift=seated['pelvis']['from'][1]-standing['pelvis']['from'][1]+float(base.size(standing['leg_R_thigh'])[1])
            mr.update(seat_surface_y_u=surface,seated_head_y_u=top,sitting_height_u=top-surface,
                      seat_upper_lift_u=torso_lift,seat_measurement_source='saved case seat model; oriented thigh vertices')
        measures.append(mr)
        for pose,src_pose in [('measurement',c['measurement_source_pose']),('T','open')]:
            deltas.append({'case_id':cid,'pose':pose,'source_pose':src_pose,'source_sha256':base.sha(base.source_path(sex,src_pose)),
                           'changes':base.geometry_delta(base.source(sex,src_pose),raw[pose])})
        if affected:revisions.append({'case_id':cid,'source_commit':BASE_COMMIT,'pose_edits':records})
    save(EDITION/'data/cases.json',{'version':VERSION,'base_commit':BASE_COMMIT,'case_count':72,
          'retained_original_case_count':72,'updated_existing_cases':updated,'unchanged_existing_cases':unchanged,'new_cases':[],
          'cases':cases,'collision_allowances':copy.deepcopy(prior['collision_allowances']),'postures_separate_manifest':'postures.json'})
    save(EDITION/'data/case-parameters.json',{'version':VERSION,'cases':params})
    save(EDITION/'data/measurements.json',{'version':VERSION,'values':measures,'unit':'1m = 16u','posture_measurements':'postures.json'})
    save(EDITION/'data/geometry-deltas.json',{'version':VERSION,'cases':deltas})
    save(EDITION/'data/revision-edits.json',{'version':VERSION,'base_commit':BASE_COMMIT,'changes':revisions})
    csv_write(EDITION/'data/measurements.csv',measures);csv_write(EDITION/'data/box-dimensions.csv',boxes);csv_write(EDITION/'data/uv-faces.csv',uv_rows)
    diagnostics=[]
    # These four diagnostics show cases whose geometry changed; retain their
    # checker/line intent while applying the exact same R3 shape delta.
    lookup={c['id']:c for c in cases}
    for cid in ('M-tall-lean','F-short-strong'):
        for variant in ('checker','lines'):
            filename=f'{cid}__T_{variant}.bbmodel'
            source_path=R2/'models'/filename
            if not source_path.exists():source_path=R1/'models'/filename
            source=r2.read(source_path)
            model,record=apply_saved(source,lookup[cid],'T')
            model,_,png=base.apply_atlas(model,layout,variant)
            model['name']=f'LifeRP {VERSION} {cid} T {variant}'
            model['textures'][0]['name']=model['textures'][0]['name'].replace('BODY-R1','BODY-R3')
            dst=EDITION/'models'/filename;save(dst,model)
            (EDITION/'textures'/f'{cid}-{variant}.png').write_bytes(png)
            diagnostics.append({'case_id':cid,'variant':variant,'model_path':relative(dst),'sha256':base.sha(dst),
                                'source_path':relative(source_path),'source_sha256':base.sha(source_path),'revision':record})
    save(EDITION/'data/uv-diagnostics.json',{'version':VERSION,'models':diagnostics})
    save(EDITION/'proof/source-preservation.json',{'version':VERSION,'base_commit':BASE_COMMIT,
          'frozen_source_sha256':frozen,'inherited_files_sha256':preserved,'updated':updated,'unchanged':unchanged,
          'case_update_method':'read saved R2 current case references; local deltas only; no all72 builder invoked',
          'new_physical_body_model_files':new_files,'updated_uv_diagnostic_files':[r['model_path'] for r in diagnostics]})
    assert all(base.sha(REPO/k)==v for k,v in {**preserved,**frozen}.items()),'Preserved input changed'
    print(json.dumps({'version':VERSION,'cases':len(cases),'updated':len(updated),'unchanged':len(unchanged),
                      'body_models_written':len(new_files),'uv_diagnostic_models':len(diagnostics),'atlas':[layout['width'],layout['height']]},ensure_ascii=False))

if __name__=='__main__':main()
