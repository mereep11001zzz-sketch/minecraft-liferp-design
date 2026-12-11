#!/usr/bin/env python3
"""Create one independently checked BODY-R1 design case from frozen originals.

Example (repository root):
  python3 docs/experience-design/design-person/01-01/body-r1/tools/create_case.py \
    --sex M --age 13 --params '{"height":0.25,"muscle":0.2}' --output /tmp/my-body

All work and verification occur in a temporary directory.  Existing output
paths are always rejected.  This is a model-authoring helper, not MOD code.
"""
from __future__ import annotations
import argparse
import contextlib
import hashlib
import io
import json
import math
from pathlib import Path
import shutil
import sys
import tempfile

import body_rules as rules
import build_models as builder
import verify_geometry as geometry
import verify_uv as uv_audit

EDITION=Path(__file__).resolve().parents[1]

class Rejected(ValueError):
    def __init__(self,stage,reasons):
        self.stage=stage
        self.reasons=reasons if isinstance(reasons,list) else [str(reasons)]
        super().__init__('; '.join(str(reason) for reason in self.reasons))

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def create_case(sex,age,parameters,output):
    output=Path(output).expanduser().absolute()
    if output.exists() or output.is_symlink():
        raise Rejected('output','output path already exists; no files were overwritten')
    if sex not in ('M','F') or not math.isfinite(age) or not 0<=age<=100:
        raise Rejected('input','sex must be M/F and age a finite number in [0,100]')
    if not isinstance(parameters,dict):
        raise Rejected('input','--params must be a JSON object')
    if set(parameters)-set(rules.AXES):
        raise Rejected('input','unknown independent axis: '+', '.join(sorted(set(parameters)-set(rules.AXES))))
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or abs(v)>1 for v in parameters.values()):
        raise Rejected('input','each axis must be a finite JSON number in [-1,1]; no silent clamping')
    # Normalize only representation; omitted axes are documented zeros.
    effective={name:float(parameters.get(name,0)) for name in rules.AXES}
    signature=hashlib.sha256(json.dumps({'sex':sex,'age':age,'axes':effective},sort_keys=True).encode()).hexdigest()[:12]
    case_id=f'custom-{sex}-{signature}'
    layout=json.loads((EDITION/'data/atlas-layout.json').read_text())
    allowances=json.loads((EDITION/'data/cases.json').read_text())['collision_allowances']
    measurement_pose='open' if age<3 else 'relaxed_down'
    with tempfile.TemporaryDirectory(prefix='liferp-body-r1-') as temporary:
        stage=Path(temporary)
        raw={}
        for pose,key in ((measurement_pose,'measurement'),('open','T')):
            raw[key],values=rules.derive(sex,pose,age,**effective)
            errors=builder.admissibility(raw[key],values)
            if errors:raise Rejected('dimensional_constraints',errors)
            if values['p']!=effective:raise Rejected('input','generator changed the requested axes')
        if age>=3:raw['seat']=rules.seat_fixture(raw['T'])
        else:raw['supine']=rules.supine_fixture(raw['T'])
        case={'id':case_id,'sex':sex,'age':age,'parameters':parameters,
              'measurement_source_pose':measurement_pose,'seat_source_pose':'open',
              'pose_sources':{'seat':'open','supine':'open'},'models':{}}
        uv_rows=[]
        for pose,model in raw.items():
            try:saved,face_rows,_=rules.apply_atlas(model,layout)
            except (AssertionError,KeyError) as exc:raise Rejected('uv_capacity','fixed atlas capacity exceeded or unknown face: '+str(exc)) from exc
            path=Path('models')/(case_id+'__'+pose+'.bbmodel')
            save(stage/path,saved);case['models'][pose]=str(path)
            uv_rows.extend({'pose':pose,**row} for row in face_rows)
        manifest={'version':rules.VERSION,'case_count':1,'cases':[case],'collision_allowances':allowances}
        manifest_path=stage/'cases.json';save(manifest_path,manifest)
        audit=geometry.audit(manifest,manifest_path)
        if audit['status']!='PASS':
            errors=[]
            for record in audit['models']+audit['fixtures']+audit['pose_dimension_pairs']:
                if record['status']!='PASS':
                    errors.append({'pose':record.get('pose'),'status':record['status'],
                                   'failures':record.get('failures',record.get('size_difference_parts',[])),
                                   'review_required':record.get('review_required',[])})
            if not all(s['unchanged'] and s['unchanged_after_audit'] for s in audit['sources']):
                errors.append('immutable source hash mismatch')
            raise Rejected('independent_geometry',errors)
        # The manifest retains relative paths, so the exported case can be
        # independently rechecked in its new location. Strip temporary prefixes
        # in audit display fields; the checked manifest itself is unchanged.
        for record in audit['models']:
            record['path']=str(Path(record['path']).relative_to(stage))
        save(stage/'proof/geometry-audit.json',audit)
        old_root=uv_audit.ROOT
        try:
            uv_audit.ROOT=stage
            with contextlib.redirect_stdout(io.StringIO()):
                uv_audit.main()
        except SystemExit as exc:
            if exc.code:raise Rejected('independent_uv','saved model UV/embedded PNG verification failed') from exc
        finally:uv_audit.ROOT=old_root
        uv_report=json.loads((stage/'proof/uv-audit.json').read_text())
        if uv_report['status']!='PASS':raise Rejected('independent_uv',uv_report['errors'])
        measured=builder.measurements(raw['measurement'],sex,age,case_id)
        save(stage/'measurements.json',{'version':rules.VERSION,'unit':'1m = 16u','values':[measured]})
        save(stage/'uv-faces.json',{'version':rules.VERSION,'faces':uv_rows})
        changes=[]
        for key,pose in (('measurement',measurement_pose),('T','open')):
            changes.append({'pose':key,'source_pose':pose,'changes':rules.geometry_delta(rules.source(sex,pose),raw[key])})
        save(stage/'geometry-deltas.json',{'version':rules.VERSION,'cases':changes})
        file_hashes={str(p.relative_to(stage)):geometry.sha256(p) for p in sorted(stage.rglob('*')) if p.is_file()}
        source_record={'version':rules.VERSION,'case_id':case_id,'technical_status':'PASS','user_adoption':'not decided',
                       'requested':{'sex':sex,'age':age,'parameters':parameters},'effective_axes':effective,
                       'effective_rule_values':values,'source_commit':rules.SOURCE_COMMIT,'sources':audit['sources'],
                       'rule_files':{str((EDITION/'tools'/name).relative_to(rules.REPO)):geometry.sha256(EDITION/'tools'/name)
                                     for name in ('body_rules.py','build_models.py','verify_geometry.py','verify_uv.py','create_case.py')},
                       'atlas_layout_sha256':geometry.sha256(EDITION/'data/atlas-layout.json'),
                       'files_sha256':file_hashes,
                       'scope':'This single static case and its three saved poses passed dimensional, independent geometry and UV checks. No animation, engine, continuous-domain or user-adoption approval.'}
        save(stage/'creation-record.json',source_record)
        # copytree defaults to dirs_exist_ok=False: a concurrent or pre-existing
        # output cannot be overwritten. Nothing is exported before both gates.
        output.parent.mkdir(parents=True,exist_ok=True)
        try:shutil.copytree(stage,output)
        except FileExistsError as exc:raise Rejected('output','output path appeared before export; nothing was overwritten') from exc
    return {'status':'PASS','case_id':case_id,'output':str(output),'model_count':len(case['models']),
            'manifest':'cases.json','record':'creation-record.json','source_commit':rules.SOURCE_COMMIT,
            'technical_status_is_not_user_adoption':True}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sex',required=True,choices=('M','F'))
    parser.add_argument('--age',required=True,type=float)
    parser.add_argument('--params',default='{}',help='JSON object of independent axes; omitted axes are zero')
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    try:
        try:parameters=json.loads(args.params)
        except json.JSONDecodeError as exc:raise Rejected('input','invalid JSON for --params: '+str(exc)) from exc
        result=create_case(args.sex,args.age,parameters,args.output)
    except Rejected as exc:
        print(json.dumps({'status':'REJECTED','stage':exc.stage,'reasons':exc.reasons},ensure_ascii=False),file=sys.stderr)
        return 2
    except (OSError,ValueError,AssertionError) as exc:
        print(json.dumps({'status':'ERROR','reason':str(exc)},ensure_ascii=False),file=sys.stderr)
        return 1
    print(json.dumps(result,ensure_ascii=False))
    return 0
if __name__=='__main__':raise SystemExit(main())
