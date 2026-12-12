#!/usr/bin/env python3
"""Read-only audit of R1 originals and their evidence, with R2 outputs only.

Rechecks all 270 serialized originals, all registered hash references and the
92 measurement records. It does not claim Blockbench application roundtrips.
"""
from __future__ import annotations
import base64, copy, csv, hashlib, importlib.util, itertools, json, math, os
from pathlib import Path
import subprocess, sys
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p/'.git').exists())
R1 = HERE.parent/'final-review-r1'
P01 = HERE.parent
BASE_COMMIT = '8e5c1b186dcb0016f8de5a17e5c9f615a20c761d'
EPS = 1e-8
sys.path.insert(0, str(R1/'tools'))
import uv_audit as uv
import measure_models as mm
import independent_body_audit as iba

def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p): return str(Path(p).resolve().relative_to(REPO))
def save(name, data):
    p=HERE/'data'/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def csvsave(name, rows):
    p=HERE/'data'/name
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
        for r in rows:
            w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v for k,v in r.items()})
def resolve(p): return REPO/p if str(p).startswith('docs/') else (R1/p).resolve()
def git_blob(p):
    b=Path(p).read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()

def numeric_diff(a,b,path='$'):
    if isinstance(a,dict):
        out=[]
        for k,v in a.items():
            if k not in b:out.append(path+'.'+k+':missing')
            else:out+=numeric_diff(v,b[k],path+'.'+k)
        return out
    if isinstance(a,list):
        if not isinstance(b,list) or len(a)!=len(b):return [path+':length']
        return [x for i,(aa,bb) in enumerate(zip(a,b)) for x in numeric_diff(aa,bb,path+f'[{i}]')]
    if isinstance(a,(int,float)) and not isinstance(a,bool):
        return [] if isinstance(b,(int,float)) and abs(a-b)<=EPS else [path+f':{a}!={b}']
    return [] if a==b else [path+':value']

def sat_margin(a,b):
    """Maximum separating-axis gap for two OBBs; negative means overlap."""
    va,vb=mm.points(a),mm.points(b);ra,rb=mm.rot(a),mm.rot(b)
    axes=list(ra.T)+list(rb.T)+[np.cross(x,y) for x in ra.T for y in rb.T]
    gaps=[]
    for axis in axes:
        norm=float(np.linalg.norm(axis))
        if norm<EPS:continue
        axis=axis/norm;aa=va@axis;bb=vb@axis
        gaps.append(float(max(bb.min()-aa.max(),aa.min()-bb.max())))
    return max(gaps)

def face_points(e,axis,value):
    opts=[list(v) for v in zip(e['from'],e['to'])];opts[axis]=[value]
    return np.asarray([mm.point(e,p) for p in itertools.product(*opts)])
def hausdorff(a,b):
    d=np.linalg.norm(a[:,None,:]-b[None,:,:],axis=-1)
    return float(max(d.min(0).max(),d.min(1).max()))

def standard_geometry(cases):
    byid={c['id']:c for c in cases};rows=[]
    frozen=iba.frozen_standard_audit(cases)
    for sex in ('M','F'):
        for pose in ('measurement','T'):
            p=resolve(byid[sex+'-standard']['models'][pose]);j=read(p);es=mm.elements(j)
            dims={n:mm.size(es[n]).tolist() for n in ('head','neck','chest','abdomen','pelvis','arm_R_upper','arm_R_lower','hand_R_palm')}
            checks={'all_elements_are_cubes':all(e.get('type','cube')=='cube' for e in j['elements']),
                    'chest_abdomen_pelvis_are_separate':all(n in es for n in ('chest','abdomen','pelvis')),
                    'abdomen_width_less_than_pelvis':dims['abdomen'][0]<dims['pelvis'][0],
                    'abdomen_depth_less_than_pelvis':dims['abdomen'][2]<dims['pelvis'][2],
                    'pelvis_height_is_1p5u':abs(dims['pelvis'][1]-1.5)<EPS}
            hands=[]
            for side in ('R','L'):
                palm=es[f'hand_{side}_palm'];arm=es[f'arm_{side}_lower']
                pf=face_points(palm,0,palm['from'][0] if side=='R' else palm['to'][0])
                af=face_points(arm,1,arm['from'][1]);error=hausdorff(pf,af)
                contact=[]
                for finger in ('index','middle','ring','little','thumb'):
                    e=es[f'hand_{side}_{finger}'];gap=sat_margin(palm,e)
                    contact.append({'finger':finger,'maximum_separating_axis_gap_u':gap,'intersects_palm':gap<=EPS,
                                    'origin_u':e['origin'],'dimensions_u':mm.size(e).tolist()})
                hands.append({'side':side,'five_fingers':len(contact)==5,'palm_contact':contact,
                              'all_fingers_join_palm':all(r['intersects_palm'] for r in contact),
                              'wrist_face_hausdorff_error_u':error,
                              'wrist_face_identity_required':sex=='M','wrist_face_identity_pass':error<EPS if sex=='M' else None,
                              'scope':'女性掌は v17 の幅・厚みを保持。男性だけ前腕の手首面との完全一致を要求。指の視認性は同条件画像でも判断する。'})
            checks['ten_fingers_join_palms']=all(r['all_fingers_join_palm'] for r in hands)
            if sex=='M':checks['male_wrist_faces_match']=all(r['wrist_face_identity_pass'] for r in hands)
            upper=mm.size(es['arm_R_upper']);lower=mm.size(es['arm_R_lower'])
            ratios={'width_forearm_over_upper':float(lower[0]/upper[0]),'depth_forearm_over_upper':float(lower[2]/upper[2]),
                    'box_length_upper_u':float(upper[1]),'box_length_forearm_u':float(lower[1]),
                    'shoulder_to_elbow_u':float(np.linalg.norm(np.asarray(es['arm_R_upper']['origin'])-es['arm_R_lower']['origin'])),
                    'elbow_to_wrist_u':float(np.linalg.norm(np.asarray(es['arm_R_lower']['origin'])-es['hand_R_palm']['origin']))}
            if sex=='F':
                checks['female_v17_width_ratio']=abs(ratios['width_forearm_over_upper']-2/2.1)<EPS
                checks['female_v17_depth_ratio']=abs(ratios['depth_forearm_over_upper']-1.9/2.1)<EPS
            rows.append({'case_id':sex+'-standard','pose':pose,'path':rel(p),'sha256':sha(p),
                         'dimensions_u':dims,'hand_checks':hands,'arm_ratios':ratios,'checks':checks,'numeric_pass':all(checks.values()),
                         'application_roundtrip':'separate R2 application evidence required'})
    return {'source_commit':BASE_COMMIT,'formal_adoption':False,'frozen_original_audit':frozen,'models':rows,
            'numeric_pass':frozen['pass'] and all(r['numeric_pass'] for r in rows)}

def run():
    cases=read(R1/'data/cases.json')['cases'];poses=read(R1/'data/postures.json')['poses']
    manifest=read(R1/'data/model-manifest.json');pages=read(R1/'data/page-map.json')['pages']
    rendered={};render_errors=[]
    for p in sorted((R1/'renders').glob('*.json')):
        r=read(p);model_path=r.get('model_path')
        if not model_path:continue
        img=p.with_suffix('.png');expected=r.get('image_sha256');actual=sha(img) if img.exists() else None
        model_sha=r.get('inputs',{}).get('model_sha256')
        ok=img.exists() and actual==expected and resolve(model_path).exists() and sha(resolve(model_path))==model_sha
        if not ok:render_errors.append({'record':rel(p),'image':rel(img),'expected':expected,'actual':actual,'model_sha256':model_sha})
        rendered.setdefault(rel(resolve(model_path)),[]).append({'image':rel(img),'sha256':actual,'view':r.get('inputs',{}).get('view',{}),
                'model_sha256':model_sha,'source_match':ok,'clipped_vertices':r.get('clipped_vertex_count'),
                'R1_pages':[x['page'] for x in pages if str(img.relative_to(R1)) in x.get('evidence',[])]})
    models=[];errors=[]
    for record in manifest['models']:
        p=REPO/record['path']
        if not p.exists():errors.append({'path':record['path'],'error':'missing'});continue
        a=uv.audit_model(p,allow_diagnostic=record['diagnostic']);model=read(p)
        hash_ok=sha(p)==record['sha256'];blob_ok=git_blob(p)==record['git_blob_sha1']
        valid_refs=[];uuids=[e['uuid'] for e in model['elements']]
        def visit(items):
            for e in items:
                if isinstance(e,str):valid_refs.append(e in uuids)
                elif isinstance(e,dict):visit(e.get('children',[]))
        visit(model.get('outliner',[]))
        images=[]
        for i,t in enumerate(model.get('textures',[])):
            im=uv.source_image(t);images.append({'index':i,'name':t.get('name'),'size_px':list(im.size),
                'embedded':t.get('source','').startswith('data:image/'),'source_png_sha256':hashlib.sha256(base64.b64decode(t['source'].split(',',1)[1])).hexdigest()})
        ok=hash_ok and blob_ok and a['pass'] and all(valid_refs) and len(uuids)==len(set(uuids))
        row={k:record[k] for k in ('path','sha256','roles','diagnostic')}
        row.update(hash_matches=hash_ok,git_blob_matches=blob_ok,element_count=len(model['elements']),
            element_uuids_unique=len(uuids)==len(set(uuids)),outliner_references_valid=all(valid_refs),
            textures=images,face_count=a['face_count'],uv_pass=a['pass'],uv_issues=a['issues'],
            face_front_8x8=a['face_front_8x8'],minimum_face_gap_px=a['minimum_face_gap_px'],
            pixel_density_u_per_px_range=[min(min(x['u_per_px']) for x in a['rows']),max(max(x['u_per_px']) for x in a['rows'])],
            model_render_evidence=rendered.get(record['path'],[]),numeric_pass=ok,
            application_roundtrip='not inferred from JSON; consult R2 app audit')
        models.append(row)
        if not ok:errors.append({'path':record['path'],'error':'hash, reference or UV failure','details':a['issues']})
    refs=[]
    for r in read(R1/'data/reference-hash-audit.json')['grouped_records']:
        p=REPO/r['model_path'];actual=sha(p) if p.exists() else None
        rr={'document':r['file'],'model':r['model_path'],'expected_sha256':r['expected_sha256'],'actual_sha256':actual,
            'reference_count':r['reference_count'],'match':actual==r['expected_sha256']}
        refs.append(rr)
        if not rr['match']:errors.append({'path':rr['model'],'error':'stale registered hash reference'})
    measures=[];saved={r['case_id']:r for r in read(R1/'data/measurements.json')['values']}
    for c in cases:
        new=mm.measure_case(c,R1);diff=numeric_diff(saved[c['id']],new)
        measures.append({'case_id':c['id'],'model':new['measurement_model'],'sha256':new['measurement_sha256'],
            'measurement_matches_R1':not diff,'differences':diff,'values':new})
        if diff:errors.append({'case_id':c['id'],'error':'measurement mismatch','details':diff})
    # Completion evidence is indexed by actual files and actual inputs. Count does
    # not imply that a combination absent from this registry has been inspected.
    coverage=[]
    for c in cases:
        mr=[{'pose':pose,'path':rel(resolve(raw)),'sha256':sha(resolve(raw)),
             'images':rendered.get(rel(resolve(raw)),[])} for pose,raw in c['models'].items()]
        images=list(dict.fromkeys(img['image'] for x in mr for img in x['images']))
        coverage.append({'id':c['id'],'kind':'body_or_age','criteria':[2 if c['id'].startswith('AGE-') else 3,5,6]+([1] if c['id'] in ('M-standard','F-standard') else []),
            'sex':c['sex'],'age_years':c.get('age'),'input_values':c.get('parameters',{}),'body_parameters':c.get('body_parameters',{}),
            'explicit_bust_override_u':c.get('bust_edge_override_u'),'originals':mr,
            'R1_pages':[x['page'] for x in pages if c['id'] in x.get('cases',[])],'actual_images':images,
            'numeric_evidence':'inherited-model-audit.json and inherited-measurement-audit.json',
            'adoption':'要判断','case_in_manifest_does_not_cover_other_combinations':True,
            'illustration_status':'実原本からの保存図あり' if images else '個別レンダーなし。台帳数のみで外観確認済みと扱わない'})
    for p in poses:
        path=p['model_path']
        coverage.append({'id':p['id'],'kind':'posture','criteria':[4,6],'input_values':p['parameters'],
            'source_body_case':p['source_body_case'],'originals':[{'path':path,'sha256':sha(REPO/path)}],
            'actual_images':[x['image'] for x in rendered.get(path,[])],
            'saved_numeric_status':p['audit']['status'],'adoption':'要判断','application_roundtrip':'separate R2 app audit',
            'scope':'保存静止姿勢。支持足床・視線・胸腕交差の数値判定を動作へ広げない'})
    image_records=[]
    for old in read(R1/'data/fixed-save-verification.json')['figures']:
        p=REPO/old['path'];digest=sha(p) if p.exists() else None;decoded=False;pixels=None
        if p.exists():
            with Image.open(p) as im:
                im.load();pixels=list(im.size);decoded=True
        image_records.append({'path':old['path'],'sha256':digest,'expected_sha256':old['sha256'],
                              'pixels':pixels,'decoded':decoded,'matches_saved_R1':decoded and digest==old['sha256'] and pixels==old['pixels']})
    standards=standard_geometry(cases)
    summary={'edition':'P01-01-FINAL-REVIEW-R2','inherited_commit':BASE_COMMIT,'body_cases':41,'age_cases':51,'static_poses':len(poses),
        'models_expected':manifest['model_count'],'models_checked':len(models),'uv_diagnostics':sum(r['diagnostic'] for r in models),
        'faces_checked':sum(r['face_count'] for r in models),'registered_hash_references':sum(r['reference_count'] for r in refs),
        'registered_unique_models_including_historical_sources':len(set(r['model'] for r in refs)),
        'render_records_checked':sum(len(x) for x in rendered.values()),'render_errors':render_errors,
        'recorded_figures_read_back':len(image_records),'all_recorded_figures_match':all(r['matches_saved_R1'] for r in image_records),
        'measurements_read_back':len(measures),'static_seat_values':sum(r['values']['static_sitting_height_u'] is not None for r in measures),
        'infant_supine_NA_seat':sum(r['values']['static_sitting_height_u'] is None for r in measures),
        'standard_numeric_pass':standards['numeric_pass'],'errors':errors,'numeric_pass':not errors and not render_errors and standards['numeric_pass'] and all(r['matches_saved_R1'] for r in image_records),
        'models_modified':False,'application_roundtrip_inferred_from_JSON':False,'formal_adoption':False,
        'unrepresented_combinations_are_not_passed':True}
    save('inherited-model-audit.json',{'summary':summary,'models':models})
    save('inherited-reference-audit.json',{'summary':{k:summary[k] for k in ('registered_hash_references','registered_unique_models_including_historical_sources')},'references':refs})
    save('inherited-figure-audit.json',{'count':len(image_records),'all_match':all(r['matches_saved_R1'] for r in image_records),'images':image_records})
    save('inherited-measurement-audit.json',{'rows':measures,'method':'Re-run saved measurement reader on actual immutable R1 originals; compare all recorded fields with tolerance 1e-8u.'})
    save('standard-geometry-audit.json',standards)
    save('coverage-inherited.json',{'summary':summary,'rows':coverage,
         'remaining_required_evidence':['同サイズで開きのみ／面向きのみ変更する原本と比較図','同開きで一辺が変わる原本と輪郭比較','標準入力を縮めない胸郭基準角の可配置範囲と不成立原本','年齢×身長×体格の代表端と補間境界の追加原本','新規・変更・標準・主要境界を実アプリで開き別名保存し再読込する証拠','R2図・日本語PDF・採否表・Phase 01・ルート索引の一致']})
    csvsave('coverage-inherited.csv',[{'id':r['id'],'kind':r['kind'],'criteria':r['criteria'],'input_values':r['input_values'],
        'originals':r['originals'],'actual_images':r['actual_images'],'adoption':r['adoption']} for r in coverage])
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__':run()
