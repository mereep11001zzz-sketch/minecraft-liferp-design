#!/usr/bin/env python3
"""Refresh only explicitly affected R4 derivatives after visual correction.

No R3/current unchanged body or posture generator is invoked. The inventories
are remeasured from saved files, and changed model hashes replace only their
own records. Used for the reviewed shoulder-cap correction.
"""
import argparse,copy,json,math
from pathlib import Path
import additional_rules as r
from build_additional import csv_write
from verify_additional import audit_model,model_metrics

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--case-ids',nargs='*');a=ap.parse_args()
    E=r.EDITION;cm=r.read(E/'data/cases.json');xm=r.read(E/'data/comparison-cases.json')
    cases=cm['cases']+xm['cases'];lookup={c['id']:c for c in cases}
    ids=a.case_ids or [c['id'] for c in cases if c['parameters'].get('shoulder_span',0) or c['parameters'].get('rib_width',0)]
    layout=r.read(E/'data/atlas-layout.json');edited=[];newrecords={};auditrows=[]
    originals={};demand={}
    for cid in ids:
        c=lookup[cid]
        for pose in ('measurement','T','seat'):
            raw,rec=r.derive_one(c['sex'],pose,c['age'],**c['parameters']);originals[cid,pose]=(raw,rec)
            for ob in raw['elements']:
                for face in r.base.FACES:
                    key=ob['name']+'.'+face;wh=(8,8) if key=='head.north' else tuple(r.base.pixel_budget(x) for x in r.base.face_size(ob,face))
                    cap=layout['slots'][key]['max_px']
                    if any(x>y for x,y in zip(wh,cap)):demand[key]=[max(wh[i],cap[i],demand.get(key,[0,0])[i]) for i in range(2)]
    if demand:
        prior=E/'data/atlas-layout-pre-cap.json'
        if not prior.exists():r.base.write_json(prior,layout)
        x=1;y=layout['height']+1;rh=0;moved=[]
        for key,wh in sorted(demand.items()):
            w,h=wh
            if x+w+1>layout['width']:x=1;y+=rh+2;rh=0
            old=copy.deepcopy(layout['slots'][key]);layout['slots'][key]={'xy':[x,y],'max_px':[w,h]};moved.append({'face':key,'before':old,'after':layout['slots'][key]});x+=w+2;rh=max(rh,h)
        layout['height']=int(math.ceil((y+rh+1)/16))*16;layout['shoulder_cap_supplemental_slots']=moved;layout['version']='BODY-R4-UV4-CAP'
        r.base.write_json(E/'data/atlas-layout.json',layout)
    for cid in ids:
        c=lookup[cid];newrecords[cid]={'case_id':cid,'pose_edits':{}}
        for pose in ('measurement','T','seat'):
            path=(E/c['models'][pose]).resolve()
            if not path.is_relative_to(E/'models'):raise ValueError('refuse write outside new R4 models: '+str(path))
            before=r.base.sha(path);raw,record=originals[cid,pose]
            model,_,png=r.base.apply_atlas(raw,layout)
            model['name']=f'LifeRP {r.VERSION} {cid} {pose}';model['model_identifier']=cid.lower().replace('-','_')+'_body_r4'
            model['textures'][0]['name']=model['textures'][0]['name'].replace('BODY-R1','BODY-R4')
            audit=audit_model(c,pose,path,model=model)
            if not audit['pass']:raise ValueError(cid+'/'+pose+': '+'; '.join(audit['errors']))
            r.base.write_json(path,model);after=r.base.sha(path)
            c['model_files'][pose]['sha256']=after
            newrecords[cid]['pose_edits'][pose]=record
            if before!=after:edited.append({'case_id':cid,'pose':pose,'path':c['models'][pose],'before_sha256':before,'after_sha256':after})
            auditrows.append(audit_model(c,pose,path))
            if pose=='measurement':(E/'textures'/(cid+'-plain.png')).write_bytes(png)
    r.base.write_json(E/'data/cases.json',cm);r.base.write_json(E/'data/comparison-cases.json',xm)
    revisions=r.read(E/'data/revision-edits.json')
    revisions['changes']=[newrecords.get(x['case_id'],x) for x in revisions['changes']]
    r.base.write_json(E/'data/revision-edits.json',revisions)
    params=r.read(E/'data/case-parameters.json')
    for pp in params['cases']:
        if pp['id'] in ids:
            c=lookup[pp['id']];pp.update(copy.deepcopy(c));es=r.base.elems(r.read(E/c['models']['measurement']))
            pp['parameters_effective']={'p':c['parameters'],'source':'actual saved R4 reference','boxes':{n:r.base.clean(r.base.size(o)) for n,o in es.items()}}
    r.base.write_json(E/'data/case-parameters.json',params)
    # Fresh ledgers from actual files, not repeated authoring of other cases.
    boxes=[];uv=[]
    for c in cases:
        for pose,path in c['models'].items():
            for ob in r.read(E/path)['elements']:
                boxes.append({'case_id':c['id'],'pose':pose,'element':ob['name'],'uuid':ob['uuid'],'from_u':ob['from'],'to_u':ob['to'],'origin_u':ob['origin'],'rotation_degrees':ob['rotation'],'size_u':r.base.clean(r.base.size(ob))})
                if pose=='measurement':
                    for face in r.base.FACES:uv.append({'case_id':c['id'],'element':ob['name'],'face':face,'uv':ob['faces'][face]['uv'],'size_u':list(r.base.face_size(ob,face))})
    csv_write(E/'data/box-dimensions.csv',boxes);csv_write(E/'data/uv-faces.csv',uv)
    deltas=r.read(E/'data/geometry-deltas.json')
    for row in deltas['cases']:
        if row['case_id'] in ids:
            c=lookup[row['case_id']];row['changes']=r.geometry_delta(r.base.source(c['sex'],row['source_pose']),r.read(E/c['models'][row['pose']]))
    r.base.write_json(E/'data/geometry-deltas.json',deltas)
    measures=r.read(E/'data/measurements.json')
    for row in measures['values']:
        if row['case_id'] in ids:
            c=lookup[row['case_id']];m=model_metrics(r.read(E/c['models']['measurement']))
            for key in ('shoulder_pivot_span_u','rib_width_u','rib_depth_u','pelvis_width_u','abdomen_width_u','abdomen_front_z_u','abdomen_back_z_u'):row[key]=m[key]
            if 'breasts' in m:
                b=m['breasts']['R'];row.update(bust_front_projection_u=b['front_projection_u'],bust_rear_clearance_u=b['rear_clearance_u'],bust_angle_x_degrees=b['rotation_degrees'][0],bust_gap_u=m['breast_central_gap_u'])
    r.base.write_json(E/'data/measurements.json',measures);csv_write(E/'data/measurements.csv',measures['values'])
    oldaudit=r.read(E/'proof/authoring-audit.json');newmap={(q['case_id'],q['pose']):q for q in auditrows}
    oldaudit['reviews']=[newmap.get((q['case_id'],q['pose']),q) for q in oldaudit['reviews']]
    oldaudit['failures']=[q for q in oldaudit['reviews'] if not q['pass']];oldaudit['status']='FAIL' if oldaudit['failures'] else 'PASS'
    r.base.write_json(E/'proof/authoring-audit.json',oldaudit)
    r.base.write_json(E/'proof/shoulder-selective-refresh.json',{'version':r.VERSION,'reason':'Visible T shoulder gap and down-pose cap protrusion fixed after actual model render review','case_ids':ids,'changed_files':edited,'other_body_models_regenerated':False,'count':len(edited),'status':'PASS'})
    print(json.dumps({'case_count':len(ids),'changed_model_files':len(edited),'other_models_regenerated':False}))

if __name__=='__main__':main()
