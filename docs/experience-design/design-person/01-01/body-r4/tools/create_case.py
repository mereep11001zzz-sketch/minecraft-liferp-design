#!/usr/bin/env python3
"""Export one saved or newly specified BODY-R4 case, without batch generation.

Exact saved cases are copied byte-for-byte. New inputs are evaluated, then
actual oriented geometry and integer UVs are checked before export. A numeric
pass remains a design candidate requiring visual review, never formal adoption.
"""
from __future__ import annotations
import argparse,copy,json,re,shutil,tempfile
from pathlib import Path
import numpy as np
import additional_rules as rules
from verify_additional import audit_model,verify_protected
E=rules.EDITION

def write(p,j):rules.base.write_json(p,j)

def export_case(output,*,saved_case_id=None,sex=None,age=25.,parameters=None,identifier=None):
    dest=Path(output).expanduser()
    if dest.exists() or dest.is_symlink():raise ValueError('destination already exists; no overwrite')
    allcases=rules.read(E/'data/cases.json')['cases']+rules.read(E/'data/comparison-cases.json')['cases']
    known=None
    if saved_case_id is not None:
        if sex is not None or parameters is not None:raise ValueError('choose a saved case ID or explicit input, not both')
        rows=[c for c in allcases if c['id']==saved_case_id]
        if len(rows)!=1:raise ValueError('unknown saved case ID')
        known=rows[0];sex=known['sex'];age=known['age'];parameters=copy.deepcopy(known['parameters'])
    else:
        parameters={} if parameters is None else parameters
        rules.validate(sex,float(age),parameters)
        known=next((c for c in allcases if c['sex']==sex and c['age']==age and rules.normalize(c['parameters'])==rules.normalize(parameters)),None)
    rules.validate(sex,float(age),parameters)
    ident=identifier or (known['id'] if known else 'custom-'+sex)
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',ident):raise ValueError('invalid identifier')
    if not verify_protected()['pass']:raise ValueError('immutable input verification failed')
    with tempfile.TemporaryDirectory(prefix='liferp-r4-single-') as td:
        temp=Path(td);(temp/'models').mkdir();records={};model_files={};reviews=[];dimension_reference=None
        case={'id':ident,'sex':sex,'age':age,'parameters':parameters,'version':rules.VERSION,'source_case_id':known['id'] if known else None}
        if known:
            poses=list(known['models'])
        else:poses=['measurement','T','supine' if age<3 else 'seat']
        for pose in poses:
            path=temp/'models'/(ident+'__'+pose+'.bbmodel')
            if known:
                source=(E/known['models'][pose]).resolve();shutil.copyfile(source,path)
                model=rules.read(path);records[pose]={'source_path':str(source.relative_to(rules.REPO)),'source_sha256':rules.base.sha(source),'copied_byte_exactly':rules.base.sha(source)==rules.base.sha(path)}
            else:
                model,rec=rules.derive_one(sex,pose,float(age),**parameters)
                layout=rules.read(E/'data/atlas-layout.json')
                try:model,_,_=rules.base.apply_atlas(model,layout)
                except (KeyError,AssertionError) as ex:raise ValueError('requested face exceeds reviewed R4 UV capacity: '+str(ex)) from ex
                model['name']=f'LifeRP {rules.VERSION} {ident} {pose}';model['model_identifier']=ident.lower().replace('-','_')+'_body_r4';write(path,model);records[pose]=rec
            inspection_case=known if known else case
            review=audit_model(inspection_case,pose,path);review['path']='models/'+path.name;reviews.append(review)
            if not review['pass']:raise ValueError('geometry rejected: '+pose+': '+'; '.join(review['errors']))
            sizes={ob['name']:rules.base.size(ob) for ob in model['elements']}
            if dimension_reference is None:dimension_reference=sizes
            elif set(sizes)!=set(dimension_reference) or any(not np.allclose(sizes[n],dimension_reference[n],atol=1e-9,rtol=0) for n in sizes):
                raise ValueError('local box dimensions differ across measurement/T/seat')
            model_files[pose]={'path':'models/'+path.name,'sha256':rules.base.sha(path)}
        case.update(models={k:v['path'] for k,v in model_files.items()},model_files=model_files,
            status='REPRODUCED' if known else 'NUMERIC_PASS_VISUAL_REVIEW_REQUIRED',formal_adoption=False,
            body_rule_source='body-r4/tools/additional_rules.py',new_pose_combinations='Check the separately documented posture constraints before applying static poses.')
        write(temp/'case.json',case)
        write(temp/'audit.json',{'version':rules.VERSION,'status':case['status'],'formal_adoption':False,
             'numeric_reviews':reviews,'provenance':records,'source_files_unchanged':verify_protected()['pass'],
             'whole_collection_regenerated':False,'input_clamping':False,'models':model_files})
        dest.parent.mkdir(parents=True,exist_ok=True);dest.mkdir(exist_ok=False)
        for f in temp.iterdir():
            if f.is_dir():shutil.copytree(f,dest/f.name)
            else:shutil.copyfile(f,dest/f.name)
    return {'status':case['status'],'case_id':ident,'output':str(dest.resolve()),'models':model_files}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--case-id');ap.add_argument('--sex',choices=['M','F']);ap.add_argument('--age',type=float,default=25.);ap.add_argument('--parameters');ap.add_argument('--id',dest='identifier');ap.add_argument('--output',required=True,type=Path);a=ap.parse_args()
    try:
        p=json.loads(a.parameters) if a.parameters is not None else None
        result=export_case(a.output,saved_case_id=a.case_id,sex=a.sex,age=a.age,parameters=p,identifier=a.identifier)
    except (ValueError,TypeError) as ex:
        print(json.dumps({'status':'REJECTED','reason':str(ex),'exported':False},ensure_ascii=False));return 2
    print(json.dumps(result,ensure_ascii=False));return 0
if __name__=='__main__':raise SystemExit(main())
