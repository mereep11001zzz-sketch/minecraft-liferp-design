#!/usr/bin/env python3
"""Export only three revised small cases and explicitly listed R4 comparisons.

The other 69 current cases and all 36 saved postures are references; none is
regenerated. This is design-artifact production, not game implementation.
"""
from __future__ import annotations
import copy,csv,json,os,sys
from pathlib import Path
import numpy as np
import additional_rules as r
from verify_additional import audit_model, model_metrics
E=r.EDITION
def save(p,j):r.base.write_json(p,j)
def rel(p):return os.path.relpath(Path(p).resolve(),E)
def csv_write(path,rows):
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def desc(state,changed,held,look):return dict(state=state,changed=changed,held=held,look=look)

def comparison_definitions(current):
    defs=[];groups=[]
    def add(cid,sex,label,p,description=None,source_ref=None):
        c={'id':cid,'sex':sex,'age':25,'label':label,'parameters':p,'role':'R4 finite comparison',
           'description':description or desc(label,'記載した独立入力だけ。','身長・他の入力・無地・表示尺度。','部位の輪郭と実際の接合。')}
        if source_ref:c['source_ref']=source_ref
        defs.append(c);return cid
    def group(gid,title,ids,views,kind='skeleton',prefix='',pose='measurement',**kw):
        row={'id':gid,'title':title,'case_ids':ids,'views':views,'kind':kind,'job_prefix':prefix,'pose':pose,
             'state':kw.pop('state',title+'を同じ尺度で比較。'),
             'changed':kw.pop('changed','表に示した入力のみ。'),
             'held':kw.pop('held','25歳、身長・筋肉量・体脂肪・姿勢・無地・カメラ。女性は同じバスト。'),
             'look':kw.pop('look','輪郭の違いと接合を確認する。'),**kw}
        groups.append(row)
    for sex,jp in [('M','男性'),('F','女性')]:
        ids=[sex+'-standard']
        for key,v,label in [('mid',.5,'前に出る'),('high',1.,'しっかり前に出る')]:
            ids.append(add(f'{sex}-belly-{key}',sex,label,{'belly':v},desc(jp+'・体脂肪を揃えた下腹。','下腹の前面と腰前面のつながり。','横幅・背面・胸郭・太もも・身長・筋肉量・体脂肪。','真横の前方突出と胸・腰につながる段差。')))
        group('belly-'+sex,jp+'｜体脂肪を揃えて下腹だけ前へ',ids,['side','oblique'],'belly',changed='下腹入力 0 / 0.5 / 1。胴前面最大1.40u、腰前面最大0.35u。',look='背面・横幅が重なることと、前面の段差。')
        group('belly-seat-'+sex,jp+'｜同じ下腹を座位で確認',ids,['side','oblique'],'seat',pose='seat',changed='下腹入力だけ。座位の脚・腕の角度は同じ。',look='胴と回転した太ももに新しいめり込みがないか。')
    for cid,title in [('F-bust-small','標準胸郭'),('F-thin-bust-small','薄い胸郭'),('F-lean-bust-small','細身')]:
        p=copy.deepcopy(current[cid]['parameters']);p.pop('bust_fit',None)
        old=add('saved-r3-'+cid,'F','保存R3の小さめ',p,source_ref=cid)
        group('fit-'+cid,title+'｜小さめの隙間と付け根',[old,cid],['front','side','oblique','section'],'fit','detail-',
          changed='接合入力 0 / 1。中央の隙間と付け根位置だけを比較。',held='同じ小さめ・同じ胸郭・同じ幅と高さ・傾き。標準と大きめは保存形状。',look='中央の余白、胸郭の前面へ沿う付け根。箱の追加はない。')
        angids=[]
        for key,v,label in [('shallow',-1.,'浅め'),('current',0.,'現行の傾き'),('strong',1.,'下向き強め')]:
            if v==0:angids.append(cid);continue
            angids.append(add(cid+'-tilt-'+key,'F',label,{**p,'bust_fit':1.,'bust_tilt':v}))
        # Keep presentation order shallow/current/strong.
        angids=[cid+'-tilt-shallow',cid,cid+'-tilt-strong']
        group('tilt-'+cid,title+'｜大きさを揃えて辺の傾きを比較',angids,['front','side','oblique','section'],'tilt','detail-',
          changed='角度入力 -1 / 0 / +1。小さめでは -12 / -20 / -28度。',held='同じ幅・高さ・前への出幅・中央の隙間・胸郭。付け根の後ろだけ収まりを調整。',look='正面の辺、側面の傾き、断面の根元と背面余裕。')
    axes=[('shoulder_span','肩幅','shoulder'),('rib_width','胸郭幅','ribw'),('rib_depth','胸郭の厚み','ribd'),('pelvis_width','骨盤幅','pelvis'),('torso_leg','胴と脚の配分','ratio')]
    for sex,jp in [('M','男性'),('F','女性')]:
        for axis,label,key in axes:
            ids=[]
            for v,tag,l in [(-1.,'low','控えめ' if axis!='torso_leg' else '胴長側'),(0.,'zero','現行'),(1.,'high',('厚め' if axis=='rib_depth' else '広め') if axis!='torso_leg' else '脚長側')]:
                ids.append(sex+'-standard' if v==0 else add(f'{sex}-ind-{key}-{tag}',sex,label+' '+l,{axis:v}))
            group('axis-'+sex+'-'+key,jp+'｜'+label+'だけを動かす',ids,['front','side'],'skeleton',
              changed=label+' -1 / 0 / +1。他の骨格入力と量感は固定。',look='肩の支点、胸郭の幅・厚み、骨盤と脚、全高を別々に読む。')
        wide=add(sex+'-frame-wide-shoulder',sex,'肩は広い・胸郭は細い',{'shoulder_span':1.,'rib_width':-1.})
        deep=add(sex+'-frame-deep-rib',sex,'肩は控えめ・胸郭は厚い',{'shoulder_span':-1.,'rib_depth':1.})
        group('frame-'+sex,jp+'｜同じ量感で骨格の個性を変える',[wide,sex+'-standard',deep],['front','side','oblique'],'skeleton',
              changed='肩幅と胸郭幅／奥行きの組み合わせ。',look='肩から胸への輪郭。女性はバストを同じにして土台の違いを見る。')
        group('frame-T-'+sex,jp+'｜T姿勢でも肩の接合を保つ',[wide,sex+'-standard',deep],['front','oblique'],'skeleton',pose='T',
              changed='同じ骨格比較をT姿勢で開く。',look='肩上側のつながりと、下側に残る脇の切り欠きを分けて見る。肩の支点を胸郭へ戻していないこと。',note='独立幅を使う派生にだけ肩の接続部を設ける。箱寸法は測定直立・T・座位で同じ。Tでは接続部の取り付けを上げ、上腕の支点は保つ。')
        ids=[sex+'-flesh-high']
        for key,v,label in [('mid',.5,'高脂肪＋下腹中間'),('high',1.,'高脂肪＋強い下腹')]:
            ids.append(add(sex+'-fat-belly-'+key,sex,label,{'flesh':1.,'belly':v}))
        group('combined-belly-'+sex,jp+'｜体脂肪が多くても下腹は別入力',ids,['side','oblique'],'belly',
              changed='体脂肪を+1で揃え、下腹だけ0 / 0.5 / 1。',held='高体脂肪の背面・横幅・太もも。身長・筋肉量・骨格・姿勢。',look='脂肪で全体が厚くなる変化と、下腹前面だけが出る変化。')
        mids=[]
        for k,v in [('quarter',.25),('half',.5),('threequarter',.75)]:
            mids.append(add(sex+'-skeleton-mid-'+k,sex,'骨格の中間 '+str(v),{'shoulder_span':v,'rib_width':-v,'rib_depth':.4*v,'pelvis_width':-.4*v,'torso_leg':.5*v}))
        group('midpoints-'+sex,jp+'｜プリセットの間も原本にできる',mids,['front','side'],'skeleton',
              changed='独立入力を0.25 / 0.5 / 0.75で補間した明示的な組み合わせ。',look='段階の飛び、関節の隙間、数値が連続して反映されていること。')
    # One combined thin/lean context stresses both mounting controls independently.
    ids=[]
    for key,t,label in [('shallow',-1.,'薄い細身＋浅め'),('current',0.,'薄い細身＋現行'),('strong',1.,'薄い細身＋下向き')]:
        ids.append(add('F-thinlean-fit-'+key,'F',label,{'rib_width':-.5,'rib_depth':-1.,'muscle':-.7,'flesh':-1.,'bust':-1.,'bust_fit':1.,'bust_tilt':t}))
    group('combined-thin-bust','薄い細身｜小さめと角度を組み合わせる',ids,['front','side','oblique','section'],'tilt','detail-',
          changed='同じ薄い胸郭・小さめで傾きだけを変えた。',held='低筋量・低脂肪・胸郭の幅と奥行き・前への出幅。',look='胸郭の薄さ、接合、背面余裕。角度で隙間を隠していないか。')
    ids=[]
    for tag,v in [('quarter',.25),('half',.5),('threequarter',.75)]:
        ids.append(add('F-bust-fit-mid-'+tag,'F','接合の中間 '+str(v),{'bust':-1.,'bust_fit':v,'bust_tilt':0.}))
    group('fit-midpoints','小さめ｜接合の中間値も確認',ids,['front','side','section'],'fit','detail-',
          changed='接合入力だけ0.25 / 0.5 / 0.75。角度0。',held='小さめの幅・高さ・胸郭・筋肉量・脂肪・傾き。',look='中央の隙間と付け根が連続して変化すること。')
    ids=[]
    for tag,v in [('shallow',-.5),('zero',0.),('strong',.5)]:
        ids.append(add('F-bust-size-mid-'+tag,'F','サイズ中間・傾き '+str(v),{'bust':-.5,'bust_fit':.5,'bust_tilt':v}))
    group('size-tilt-midpoints','サイズも中間｜傾き入力と混同しない',ids,['front','side','section'],'tilt','detail-',
          changed='サイズ-0.5、接合0.5を揃えて傾きだけ -0.5 / 0 / +0.5。',look='小さめの端だけで成立した規則になっていないこと。')
    return defs,groups

def main():
    for d in ('models','data','proof','textures'): (E/d).mkdir(parents=True,exist_ok=True)
    prior=r.read(r.R3/'data/cases.json');current=copy.deepcopy(prior['cases']);lookup={c['id']:c for c in current}
    updates=['F-bust-small','F-thin-bust-small','F-lean-bust-small']
    for c in current:
        c['models']={pose:rel(r.R3/path) for pose,path in c['models'].items()}
        if c['id'] in updates:
            c['parameters']['bust_fit']=1.
            c['description']=desc(c['label']+'・接合見直し案。','中央の隙間と胸郭へ沿う付け根。','BODY-R3小さめの幅・高さ・傾き。標準と大きめは保存形状。','中央の余白、前面・断面の接合、背面に出ないこと。')
    defs,groups=comparison_definitions(lookup)
    pool=[]
    for c in [lookup[cid] for cid in updates]+defs:
        if 'source_ref' in c:
            old=next(x for x in prior['cases'] if x['id']==c['source_ref'])
            c['models']={pose:rel(r.R3/path) for pose,path in old['models'].items()};continue
        models={};records={}
        for pose in ('measurement','T','seat'):
            models[pose],records[pose]=r.derive_one(c['sex'],pose,c['age'],**c['parameters'])
        pool.append((c,models,records))
    layout=r.read(E/'data/atlas-layout.json') if (E/'data/atlas-layout.json').exists() else r.extended_layout(model for _,models,_ in pool for model in models.values())
    save(E/'data/atlas-layout.json',layout)
    precap=r.read(E/'data/atlas-layout-pre-cap.json') if (E/'data/atlas-layout-pre-cap.json').exists() else layout
    records_all=[];written=[];reviews=[]
    for c,models,records in pool:
        c['models']={};c['provenance']='selective R3 derivative; explicit R4 controls'
        for pose,model in models.items():
            selected_layout=layout if any(o['name'].startswith('shoulder_') for o in model['elements']) else precap
            model,_,png=r.base.apply_atlas(model,selected_layout)
            model['name']=f'LifeRP {r.VERSION} {c["id"]} {pose}';model['model_identifier']=c['id'].lower().replace('-','_')+'_body_r4'
            model['textures'][0]['name']=model['textures'][0]['name'].replace('BODY-R1','BODY-R4')
            path=E/'models'/(c['id']+'__'+pose+'.bbmodel');save(path,model);c['models'][pose]=rel(path);written.append(rel(path))
            if pose=='measurement':(E/'textures'/(c['id']+'-plain.png')).write_bytes(png)
            audit=audit_model(c,pose,path);reviews.append(audit)
        records_all.append({'case_id':c['id'],'pose_edits':records})
    failures=[{'case':a.get('case_id',a.get('id')),'pose':a['pose'],'errors':a['errors']} for a in reviews if not a['pass']]
    save(E/'proof/authoring-audit.json',{'version':r.VERSION,'status':'FAIL' if failures else 'PASS','failures':failures,'reviews':reviews})
    if failures:raise AssertionError(json.dumps(failures,ensure_ascii=False))
    oldmeas={c['case_id']:c for c in r.read(r.R3/'data/measurements.json')['values']}
    oldparams={c['id']:c for c in r.read(r.R3/'data/case-parameters.json')['cases']}
    measures=[];params=[];boxes=[];deltas=[];uv=[]
    allcases=current+defs
    for c in allcases:
        c['model_files']={pose:{'path':path,'sha256':r.base.sha(E/path)} for pose,path in c['models'].items()}
        measurement=r.read(E/c['models']['measurement']);es=r.base.elems(measurement)
        unchanged=c['id'] in oldmeas and c['id'] not in updates
        mr=copy.deepcopy(oldmeas[c['id']]) if unchanged else r.r3.legacy.measurements(measurement,c['sex'],c['age'],c['id'])
        if not unchanged and 'seat' in c['models']:
            se=r.base.elems(r.read(E/c['models']['seat']));te=r.base.elems(r.read(E/c['models']['T']))
            seaty=min(float(r.base.corners(se['leg_'+s+'_thigh'])[:,1].min()) for s in ('R','L'));top=max(float(r.base.corners(o)[:,1].max()) for o in se.values())
            mr.update(seat_surface_y_u=seaty,seated_head_y_u=top,sitting_height_u=top-seaty,seat_measurement_source='actual R4 saved oriented seat model',
                seat_upper_lift_u=se['pelvis']['from'][1]-te['pelvis']['from'][1]+float(r.base.size(te['leg_R_thigh'])[1]))
        observed=model_metrics(measurement)
        for key in ('shoulder_pivot_span_u','rib_width_u','rib_depth_u','pelvis_width_u','abdomen_width_u','abdomen_front_z_u','abdomen_back_z_u'):
            mr[key]=observed[key]
        if 'breasts' in observed:
            b=observed['breasts']['R'];mr.update(bust_front_projection_u=b['front_projection_u'],bust_rear_clearance_u=b['rear_clearance_u'],bust_angle_x_degrees=b['rotation_degrees'][0],bust_gap_u=observed['breast_central_gap_u'])
        measures.append(mr)
        pp=copy.deepcopy(oldparams[c['id']]) if c['id'] in oldparams else {}
        pp.update(copy.deepcopy(c));pp['parameters_effective']={'p':c['parameters'],'source':'actual saved R4 reference','boxes':{n:r.base.clean(r.base.size(o)) for n,o in es.items()}};params.append(pp)
        for pose,path in c['models'].items():
            model=r.read(E/path)
            for ob in model['elements']:
                boxes.append({'case_id':c['id'],'pose':pose,'element':ob['name'],'uuid':ob['uuid'],'from_u':ob['from'],'to_u':ob['to'],'origin_u':ob['origin'],'rotation_degrees':ob['rotation'],'size_u':r.base.clean(r.base.size(ob))})
                if pose=='measurement':
                    for face in r.base.FACES:
                        q=ob['faces'][face]['uv'];uv.append({'case_id':c['id'],'element':ob['name'],'face':face,'uv':q,'size_u':list(r.base.face_size(ob,face))})
        for pose,srcpose in [('measurement',c.get('measurement_source_pose','relaxed_down')),('T','open')]:
            deltas.append({'case_id':c['id'],'pose':pose,'source_pose':srcpose,'changes':r.geometry_delta(r.base.source(c['sex'],srcpose),r.read(E/c['models'][pose]))})
    manifest={'version':r.VERSION,'base_commit':r.BASE_COMMIT,'case_count':72,'retained_original_case_count':72,
      'updated_existing_cases':updates,'unchanged_existing_cases':[c['id'] for c in current if c['id'] not in updates],
      'new_cases':[],'cases':current,'collision_allowances':prior['collision_allowances'],'comparison_cases_manifest':'comparison-cases.json'}
    save(E/'data/cases.json',manifest)
    save(E/'data/comparison-cases.json',{'version':r.VERSION,'case_count':len(defs),'cases':defs,'purpose':'finite review probes, separate from retained 72-body roster'})
    save(E/'data/comparison-plan.json',{'version':r.VERSION,'groups':groups})
    save(E/'data/case-parameters.json',{'version':r.VERSION,'cases':params})
    save(E/'data/measurements.json',{'version':r.VERSION,'unit':'1 block = 1 m = 16 u','values':measures})
    save(E/'data/geometry-deltas.json',{'version':r.VERSION,'cases':deltas})
    save(E/'data/revision-edits.json',{'version':r.VERSION,'source_commit':r.BASE_COMMIT,'changes':records_all})
    csv_write(E/'data/measurements.csv',measures);csv_write(E/'data/box-dimensions.csv',boxes);csv_write(E/'data/uv-faces.csv',uv)
    posts=copy.deepcopy(r.read(r.R3/'data/postures.json'));posts['version']=r.VERSION;posts['retained_all36']=True
    for row in posts['poses']:row['model_path']=rel(r.R3/row['model_path'])
    for job in posts['jobs']:
        # Jobs are repository relative and already point to preserved R3.
        pass
    save(E/'data/postures.json',posts)
    save(E/'data/review-plan.json',r.read(r.R3/'data/review-plan.json'))
    save(E/'proof/selective-write-manifest.json',{'version':r.VERSION,'updated_existing_cases':updates,'new_finite_comparisons':len(defs),'written_body_models':written,
        'saved72_regenerated':False,'saved36_postures_regenerated':False,'source_commit':r.BASE_COMMIT})
    print(json.dumps({'updated_current':len(updates),'unchanged_current':69,'comparison_cases':len(defs),'written_models':len(written),'groups':len(groups),'atlas':[layout['width'],layout['height']]}))

if __name__=='__main__':main()
