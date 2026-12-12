#!/usr/bin/env python3
"""Read R1 plus explicit R2 additions; never regenerate geometry.

Candidates, UV displays and rejected examples remain different categories.
Application edit/reopen, appearance, PDF proof and publication are mandatory
separate gates. This script cannot mark those gates passed.
"""
from __future__ import annotations
import base64, copy, csv, gzip, hashlib, io, itertools, json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
R1=HERE.parent/'final-review-r1'
EPS=1e-8
sys.path.insert(0,str(R1/'tools'))
import measure_models as mm
import uv_audit as uv
import independent_body_audit as iba

def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p):return str(Path(p).resolve().relative_to(REPO))
def resolve(raw,base=HERE):
    p=Path(raw)
    if p.is_absolute():return p
    return REPO/p if str(p).startswith('docs/') else (base/p).resolve()
def write(name,j):
    p=HERE/'data'/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(j,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def csvwrite(name,rows):
    fields=list(dict.fromkeys(k for r in rows for k in r))
    text=io.StringIO(newline='')
    w=csv.DictWriter(text,fieldnames=fields);w.writeheader()
    for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(list,dict)) else v for k,v in r.items()})
    payload=text.getvalue().encode('utf-8-sig');target=HERE/'data'/name
    if not name.endswith('.gz'):
        target.write_bytes(payload);return None
    digest=hashlib.sha256(payload).hexdigest();plain=target.with_suffix('')
    old_digest=sha(plain) if plain.exists() else digest
    if plain.exists():assert old_digest==digest,('CSV serialization changed before compression',name)
    with target.open('wb') as f:
        with gzip.GzipFile(filename='',mode='wb',fileobj=f,compresslevel=9,mtime=0) as z:z.write(payload)
    expanded=gzip.decompress(target.read_bytes())
    assert expanded==payload
    return {'path':rel(target),'canonical_format':'gzip','gzip_mtime':0,'gzip_filename_header':'',
            'compressed_bytes':target.stat().st_size,'compressed_sha256':sha(target),
            'uncompressed_name':plain.name,'uncompressed_bytes':len(payload),'uncompressed_sha256':digest,
            'precompression_plaintext_sha256':old_digest,'decompressed_sha256':hashlib.sha256(expanded).hexdigest(),
            'decompressed_bytes_equal_original_CSV':expanded==payload and old_digest==digest,
            'CSV_values_changed':False,'plaintext_CSV_generated_on_disk':False}
def blobsha(p):
    b=Path(p).read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def all_inputs(c):
    return {'age_years':c.get('age',25),'parameters':c.get('parameters',{}),
            'body_parameters':c.get('body_parameters',{}),
            'bust_inputs':c.get('inputs',c.get('bust_inputs',c.get('parameters',{}).get('chest_cube',{}))),
            'explicit_bust_override_u':c.get('bust_edge_override_u'),
            'source_parameters':c.get('source_parameters',{})}

def main():
    catalog_paths=[R1/'data/cases.json',HERE/'data/bust-cases.json',HERE/'data/age-cases.json',HERE/'data/posture-cases.json',
                   HERE/'data/age-rejected-inputs.json',HERE/'data/bust-thin-initial-placement.json',HERE/'data/posture-r1-arm-comparison.json']
    catalog_hashes={rel(p):sha(p) for p in catalog_paths}
    bust=read(HERE/'data/bust-cases.json');age=read(HERE/'data/age-cases.json');pos=read(HERE/'data/posture-cases.json')
    base=read(R1/'data/cases.json')['cases'];new=bust['cases']+age['cases']
    errors=[];modelmap={};rejected={};cases=[];geometry_rows=[]
    def register(path,expected,role,category='candidate_or_static',inputs=None,source=None):
        p=resolve(path);key=rel(p)
        target=rejected if category=='rejected_diagnostic' else modelmap
        if key not in target:target[key]={'path':key,'sha256':sha(p) if p.exists() else None,'roles':[],
                         'category':category,'diagnostic':category=='uv_diagnostic','expected_hashes':[],
                         'explicit_inputs':[],'source_records':[],'formal_adoption':False,
                         'application_gate':'PENDING_REQUIRED','appearance_gate':'要判断' if category!='rejected_diagnostic' else '未成立・候補外'}
        r=target[key]
        if role not in r['roles']:r['roles'].append(role)
        if expected and expected not in r['expected_hashes']:r['expected_hashes'].append(expected)
        if inputs is not None and inputs not in r['explicit_inputs']:r['explicit_inputs'].append(inputs)
        if source and source not in r['source_records']:r['source_records'].append(source)
        if not p.exists():errors.append({'kind':'missing_model','path':key})
        elif expected and sha(p)!=expected:errors.append({'kind':'catalog_hash_mismatch','path':key,'expected':expected,'actual':sha(p)})
        return r
    for r in read(R1/'data/model-manifest.json')['models']:
        for role in r['roles']:register(r['path'],r['sha256'],role,'uv_diagnostic' if r['diagnostic'] else 'candidate_or_static',
                                      source={'catalog':rel(R1/'data/model-manifest.json'),'sha256':sha(R1/'data/model-manifest.json')})
    for c in base+new:
        origin=R1 if c in base else HERE
        cat='cases.json' if c in base else 'bust-cases.json' if c in bust['cases'] else 'age-cases.json'
        models={k:rel(resolve(raw,origin)) for k,raw in c['models'].items()}
        inputs=all_inputs(c);files={}
        for pose,path in models.items():
            expected=c.get('model_files',{}).get(pose,{}).get('sha256')
            if not expected:
                a=c.get('audit',{}).get(pose,{})
                expected=a.get('sha256') or next((r['sha256'] for r in read(R1/'data/model-manifest.json')['models'] if r['path']==path),None)
            r=register(path,expected,f"case:{c['id']}:{pose}",inputs=inputs,
                       source={'catalog':rel(origin/'data'/cat),'case_id':c['id'],'pose':pose})
            files[pose]={'path':path,'sha256':r['sha256']}
            if c in new:
                m=read(REPO/path);es=mm.elements(m);mm.validate_flat_model(m)
                dimension_ok=all(e.get('type','cube')=='cube' and np.all(mm.size(e)>0) for e in m['elements'])
                gr={'case_id':c['id'],'pose':pose,'path':path,'sha256':r['sha256'],'positive_cube_dimensions':bool(dimension_ok),
                    'geometry_numeric_pass':bool(dimension_ok),'formal_adoption':False}
                if 'breast_R' in es:
                    requested=inputs['bust_inputs'].get('edge_u')
                    # Independent explicit Euler matrices and convex containment,
                    # not the construction or authoring functions.
                    chest=iba.audit_chest(m,requested)
                    gr['independent_chest']=chest;gr['geometry_numeric_pass'] &= chest['pass']
                if c in bust['cases']:
                    source=c['sources'][pose];sp=resolve(source['path'])
                    same=iba.unchanged_audit(c,m,read(sp))
                    gr['non_bust_source_preservation']=same
                    gr['source_hash_match']=sha(sp)==source['sha256']
                    gr['geometry_numeric_pass'] &= same['pass'] and gr['source_hash_match']
                geometry_rows.append(gr)
                if not gr['geometry_numeric_pass']:errors.append({'kind':'new_body_geometry_failure','id':c['id'],'pose':pose,
                      'details':gr.get('independent_chest',{}).get('errors',[])+gr.get('non_bust_source_preservation',{}).get('errors',[])})
        norm={'id':c['id'],'sex':c['sex'],'age':c.get('age',25),'label':c.get('label_ja',c.get('label',c['id'])),
              'group':c.get('group',c.get('role')),'parameters':c.get('parameters',c.get('inputs',{})),
              'all_explicit_inputs':inputs,'models':models,'model_files':files,
              'source_catalog':rel(origin/'data'/cat),'source_catalog_sha256':sha(origin/'data'/cat),
              'inherited':c in base,'appearance_status':'要判断','application_gate':'PENDING_REQUIRED','formal_adoption':False}
        cases.append(norm)
    if len({c['id'] for c in cases})!=len(cases):errors.append({'kind':'duplicate_case_id'})
    pose_rows=[]
    for origin,j in [(R1,read(R1/'data/postures.json')),(HERE,pos)]:
        for p in j['poses']:
            if p.get('allowed',True) is False or p['audit']['status']!='PASS':
                register(p['model_path'],p['model_sha256'],'posture:'+p['id'],'rejected_diagnostic',p.get('parameters'))
                continue
            register(p['model_path'],p['model_sha256'],'posture:'+p['id'],inputs={'posture':p['parameters'],'chest_inputs':p.get('chest_inputs',{})},
                     source={'catalog':rel(origin/'data'/('postures.json' if origin==R1 else 'posture-cases.json')),'pose_id':p['id']})
            record={'id':p['id'],'model_path':p['model_path'],'sha256':p['model_sha256'],
                    'body_id':p.get('body_case',p.get('source_body_case')),'parameters':p['parameters'],
                    'chest_inputs':p.get('chest_inputs',{}),'source_body_model':p['source_body_model'],
                    'source_body_sha256':p['source_body_sha256'],'saved_numeric_status':p['audit']['status'],
                    'source_body_hash_matches':sha(REPO/p['source_body_model'])==p['source_body_sha256'],
                    'inherited':origin==R1,'application_gate':'PENDING_REQUIRED','appearance_status':'要判断',
                    'formal_adoption':False,'dynamic_contact_tested':False}
            pose_rows.append(record)
            if not record['source_body_hash_matches']:errors.append({'kind':'posture_source_body_hash_mismatch','id':p['id']})
    # Explicit failure catalogs are kept outside the candidate model array.
    for r in bust['reused_failure_cases']:
        register(r['path'],r['sha256'],'rejected:'+r['id'],'rejected_diagnostic',r['inputs'],
                 {'catalog':rel(HERE/'data/bust-cases.json'),'reason':r['audit']['failures']})
    for r in read(HERE/'data/age-rejected-inputs.json')['cases']:
        register(r['model_path'],r['sha256'],'rejected:'+r['id'],'rejected_diagnostic',
                 {'parameters':r['parameters'],'bust_inputs':r['bust_inputs']},
                 {'catalog':rel(HERE/'data/age-rejected-inputs.json'),'reason':r['audit']['failures']})
    initial=read(HERE/'data/bust-thin-initial-placement.json')
    register(initial['model'],initial['sha256'],'rejected:'+initial['id'],'rejected_diagnostic',initial['inputs'],
             {'catalog':rel(HERE/'data/bust-thin-initial-placement.json'),'reason':initial['status']})
    for r in pos.get('diagnostic_poses',[]):
        register(r['model_path'],r['model_sha256'],'rejected:'+r['id'],'rejected_diagnostic',r['inputs'],
                 {'catalog':rel(HERE/'data/posture-cases.json'),'reason':r['audit']['errors']})
    old=read(HERE/'data/posture-r1-arm-comparison.json')['before']
    register(old['path'],old['sha256'],'rejected:R1-standard-braced-before-extra2deg','rejected_diagnostic',
             source={'catalog':rel(HERE/'data/posture-r1-arm-comparison.json'),'reason':old['audit']['errors']})
    duplicate=set(modelmap)&set(rejected)
    if duplicate:errors.append({'kind':'same_path_in_candidate_and_rejected','paths':sorted(duplicate)})
    known=set(modelmap)|set(rejected)
    unregistered=[rel(p) for folder in ['models','diagnostics'] for p in (HERE/folder).rglob('*.bbmodel') if rel(p) not in known]
    if unregistered:errors.append({'kind':'unregistered_new_originals','paths':unregistered})
    values=[]
    for c in cases:
        v=mm.measure_case(c,HERE);v.update(all_explicit_inputs=c['all_explicit_inputs'],inherited=c['inherited'],
            source_catalog=c['source_catalog'],source_catalog_sha256=c['source_catalog_sha256'],
            application_gate='PENDING_REQUIRED',appearance_status='要判断',formal_adoption=False)
        values.append(v)
    uvmodels=[];uvfaces=[];parts=[];failedparts=[]
    for index,(path,entry) in enumerate(sorted({**modelmap,**rejected}.items()),1):
        p=REPO/path;m=read(p);mid=f'R2-M{index:04d}'
        entry.update(model_id=mid,bytes=p.stat().st_size,git_blob_sha1=blobsha(p),
                     all_declared_hashes_match=all(x==sha(p) for x in entry['expected_hashes']))
        a=uv.audit_model(p,allow_diagnostic=entry['diagnostic'])
        uvmodels.append({k:v for k,v in a.items() if k!='rows'} | {'model_id':mid,'category':entry['category'],'roles':entry['roles'],
                         'application_gate':'PENDING_REQUIRED','not_geometry_adoption':True})
        for row in a['rows']:
            uvfaces.append({'model_id':mid,'path':path,'sha256':entry['sha256'],'category':entry['category'],**row})
        for e in m['elements']:
            points=mm.points(e);row={'model_id':mid,'path':path,'sha256':entry['sha256'],'category':entry['category'],
                'roles':entry['roles'],'part':e['name'],'uuid':e['uuid'],'type':e.get('type','cube'),
                'local_dimensions_u':mm.size(e).tolist(),'from_u':e['from'],'to_u':e['to'],
                'origin_u':e.get('origin',[0,0,0]),'rotation_xyz_degrees':e.get('rotation',[0,0,0]),
                'world_min_xyz_u':points.min(0).tolist(),'world_max_xyz_u':points.max(0).tolist()}
            (failedparts if entry['category']=='rejected_diagnostic' else parts).append(row)
        if entry['category']!='rejected_diagnostic' and not a['pass']:
            errors.append({'kind':'candidate_uv_failure','path':path,'issues':a['issues']})
    changed_catalogs=[p for p,h in catalog_hashes.items() if sha(REPO/p)!=h]
    if changed_catalogs:errors.append({'kind':'catalog_changed_during_audit','paths':changed_catalogs})
    changed_models=[p for p,r in {**modelmap,**rejected}.items() if sha(REPO/p)!=r['sha256']]
    if changed_models:errors.append({'kind':'model_changed_during_audit','paths':changed_models})
    candidates=[r for _,r in sorted(modelmap.items())];failures=[r for _,r in sorted(rejected.items())]
    gates={'json_numeric':'PASS' if not errors else 'FAIL',
        'blockbench_application_roundtrip':'PENDING_REQUIRED',
        'appearance_decisions':'REVIEW_REQUIRED',
        'all_pdf_pages_visually_proofed':'PENDING_SEPARATE_RECORD',
        'fixed_commit_retrieval':'PENDING_SEPARATE_RECORD',
        'complete_final_review_gate':False,
        'reason_ja':'実アプリの開く→別名保存→再読込は未実施。JSON数値成功を代替証拠にしない。PDF・固定保存は別記録を確認する。'}
    summary={'edition':'P01-01-FINAL-REVIEW-R2','inherited_case_count':len(base),'new_case_count':len(new),'measurement_case_count':len(cases),
        'inherited_pose_count':38,'new_pose_count':sum(not x['inherited'] for x in pose_rows),'static_pose_count':len(pose_rows),
        'candidate_and_uv_model_count':len(candidates),'candidate_or_static_model_count':sum(x['category']=='candidate_or_static' for x in candidates),
        'uv_diagnostic_model_count':sum(x['category']=='uv_diagnostic' for x in candidates),
        'rejected_diagnostic_model_count':len(failures),'all_registered_files':len(candidates)+len(failures),
        'candidate_uv_faces':sum(r['face_count'] for r in uvmodels if r['category']!='rejected_diagnostic'),
        'rejected_uv_faces':sum(r['face_count'] for r in uvmodels if r['category']=='rejected_diagnostic'),
        'static_seat_measurements':sum(x['static_sitting_height_u'] is not None for x in values),
        'infant_seat_NA':sum(x['static_sitting_height_u'] is None for x in values),
        'body_and_uv_part_rows':len(parts),'rejected_part_rows':len(failedparts),
        'numeric_errors':errors,'numeric_pass':not errors,'gates':gates,
        'formal_adoption':False,'all_continuous_inputs_verified':False,'models_modified_by_auditor':False,
        'source_catalogs':[{'path':p,'sha256':h} for p,h in catalog_hashes.items()]}
    write('model-manifest.json',{'edition':summary['edition'],'model_count':len(candidates),
         'candidate_or_static_models':summary['candidate_or_static_model_count'],'uv_diagnostic_models':summary['uv_diagnostic_model_count'],
         'rejected_original_count':len(failures),'models':candidates,'rejected_models':failures,'gates':gates,
         'rejected_models_in_candidate_array':False,'formal_adoption':False})
    write('measurements-combined.json',{'edition':summary['edition'],'unit':'1 block = 1 m = 16u','values':values,'gates':gates})
    csvwrite('measurements-combined.csv',values)
    write('cases-combined.json',{'edition':summary['edition'],'cases':cases,'gates':gates})
    csvwrite('input-parameters-combined.csv',[{'id':x['id'],'sex':x['sex'],'age':x['age'],'group':x['group'],
        'all_explicit_inputs':x['all_explicit_inputs'],'source_catalog':x['source_catalog'],'models':x['model_files']} for x in cases])
    write('postures-combined.json',{'poses':pose_rows,'pose_count':len(pose_rows),'gates':gates})
    write('uv-audit-combined.json',{'summary':summary,'models':uvmodels,'geometry_failure_diagnostics_may_have_valid_UV':True})
    compression=[csvwrite('uv-faces-combined.csv.gz',uvfaces),csvwrite('part-dimensions-combined.csv.gz',parts)]
    write('csv-compression-audit.json',{'edition':summary['edition'],'records':compression,
          'all_decompressed_bytes_equal_original_CSV':all(r['decompressed_bytes_equal_original_CSV'] for r in compression),
          'canonical_files_are_gzip':True,'measurement_CSV_remains_plaintext':True,'models_modified':False})
    csvwrite('part-dimensions-rejected.csv',failedparts)
    write('new-geometry-audit.json',{'records':geometry_rows,'all_pass':all(x['geometry_numeric_pass'] for x in geometry_rows),
        'method':'Independent saved Euler/vertices/convex face containment/central sight rays from R1 independent auditor; not authoring functions',
        'posture_collision_scope':'posture-cases.json separately records saved-pose collision evidence; not re-certified by this table'})
    write('combined-audit.json',summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
