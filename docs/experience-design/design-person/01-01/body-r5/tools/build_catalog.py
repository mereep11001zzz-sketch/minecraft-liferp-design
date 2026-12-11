#!/usr/bin/env python3
"""Read saved BODY-R5/R4 originals and publish indexes and measurements only.

No geometry, posture, texture, UV or model file is generated or modified here.
The numeric contract follows the earlier body editions, with native-mesh world
vertices used wherever cubes no longer represent the saved breast geometry.
"""
from __future__ import annotations
import copy, csv, hashlib, json, math, os
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from verify_revision import vertex_map, points, rot, elements, chest_frame

ROOT=Path(__file__).resolve().parents[1]
REPO=next(p for p in ROOT.parents if (p/'.git').exists())
R4=ROOT.parent/'body-r4'
VERSION='P01-01-BODY-R5'
BASE='495d2918afa94d94121449c887861a70cd4ad9da'
CANONICAL_SMALL={'F-bust-small','F-thin-bust-small','F-lean-bust-small'}

def load(p):return json.loads(Path(p).read_text())
def save(p,j):Path(p).write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p,start=ROOT):return os.path.relpath(Path(p).resolve(),start.resolve())
def size(e):return np.asarray(e['to'],float)-e['from']
def meta(path):
    path=Path(path).resolve();b=path.read_bytes();model=load(path)
    assert isinstance(model['elements'],list) and model['meta']['model_format']=='free'
    return {'path':rel(path),'repository_path':str(path.relative_to(REPO)),
            'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),
            'bytes':len(b),'element_count':len(model['elements']),
            'mesh_count':sum(e.get('type')=='mesh' for e in model['elements']),
            'cube_count':sum(e.get('type','cube')=='cube' for e in model['elements'])}

def measure(case):
    path=ROOT/case['models']['measurement'];j=load(path);es=elements(j)
    allv=np.vstack([points(e) for e in es.values()]);head=es['head'];hh=float(size(head)[1]);H=float(allv[:,1].max())
    footv=np.vstack([points(es['leg_R_foot']),points(es['leg_L_foot'])])
    fingers=np.vstack([points(e) for n,e in es.items() if n.startswith('hand_R_') and not n.endswith('palm')])
    abdomen=points(es['abdomen']);palm=points(es['hand_R_palm']).mean(0)
    row={'case_id':case['id'],'sex':case['sex'],'age_years':case['age'],
         'measure_kind':'axial length jig (supine primary)' if case['age']<3 else 'M10 upright',
         'measurement_model_path':case['models']['measurement'],'measurement_sha256':sha(path),
         'measurement_method':'actual serialized cube/mesh world vertices; Rz Ry Rx; no model regeneration',
         'height_or_recumbent_length_u':H,'height_or_recumbent_length_m':H/16,
         'head_u':hh,'head_count':H/hh,'floor_min_y_u':float(allv[:,1].min()),
         'shoulder_anchor_y_u':es['arm_R_upper']['origin'][1],
         'shoulder_anchor_span_u':es['arm_R_upper']['origin'][0]-es['arm_L_upper']['origin'][0],
         'shoulder_pivot_span_u':es['arm_R_upper']['origin'][0]-es['arm_L_upper']['origin'][0],
         'eye_reference_y_u':head['to'][1]-3.5*hh/8,
         'waist_top_y_u':es['pelvis']['to'][1],'hip_anchor_y_u':es['leg_R_thigh']['origin'][1],
         'design_inseam_u':es['pelvis']['from'][1],'wrist_R_xyz_u':es['hand_R_palm']['origin'],
         'palm_center_R_xyz_u':palm.tolist(),'finger_lowest_y_u':float(fingers[:,1].min()),
         'body_outer_width_u':float(np.ptp(allv[:,0])),'body_outer_depth_u':float(np.ptp(allv[:,2])),
         'feet_outer_width_u':float(np.ptp(footv[:,0])),'foot_depth_u':float(size(es['leg_R_foot'])[2]),
         'world_bounds_u':[allv.min(0).tolist(),allv.max(0).tolist()],
         'thigh_length_u':float(size(es['leg_R_thigh'])[1]),'shin_length_u':float(size(es['leg_R_shin'])[1]),
         'knee_y_u':es['leg_R_shin']['to'][1],
         'rib_width_u':float(size(es['chest'])[0]),'rib_depth_u':float(size(es['chest'])[2]),
         'abdomen_front_z_u':float(abdomen[:,2].min()),'abdomen_back_z_u':float(abdomen[:,2].max()),
         'upper_arm_box_length_u':float(size(es['arm_R_upper'])[1]),'forearm_box_length_u':float(size(es['arm_R_lower'])[1]),
         'shoulder_to_elbow_u':float(np.linalg.norm(np.asarray(es['arm_R_upper']['origin'])-es['arm_R_lower']['origin'])),
         'elbow_to_wrist_u':float(np.linalg.norm(np.asarray(es['arm_R_lower']['origin'])-es['hand_R_palm']['origin'])),
         'cube_count':sum(e.get('type','cube')=='cube' for e in es.values()),
         'mesh_count':sum(e.get('type')=='mesh' for e in es.values()),
         'input_values':case.get('parameters',{}),'fixed_inputs':case.get('fixed_inputs',case.get('fixed_body_inputs',{}))}
    for part,label in [('chest','chest'),('abdomen','abdomen'),('pelvis','pelvis'),('leg_R_thigh','thigh')]:
        row[label+'_width_u']=float(size(es[part])[0]);row[label+'_depth_u']=float(size(es[part])[2])
    if 'seat' in case['models']:
        seat=elements(load(ROOT/case['models']['seat']));t=elements(load(ROOT/case['models']['T']))
        surface=float(min(points(seat['leg_'+s+'_thigh'])[:,1].min() for s in ('R','L')))
        top=float(points(seat['head'])[:,1].max())
        row.update(seat_surface_y_u=surface,seated_head_y_u=top,sitting_height_u=top-surface,
            seat_upper_lift_u=float(seat['pelvis']['from'][1]-t['pelvis']['from'][1]+size(t['leg_R_thigh'])[1]),
            seat_model_path=case['models']['seat'],seat_model_sha256=sha(ROOT/case['models']['seat']),
            seat_applicability='static supported jig with T arms; no range-of-motion adoption',
            seat_measurement_source='actual saved seat original; bottom of both oriented thighs and top of head')
    else:
        row.update(seat_surface_y_u=None,seated_head_y_u=None,sitting_height_u=None,seat_upper_lift_u=None,
                   seat_applicability='not applicable: under3 uses a saved supine length jig')
        if 'supine' in case['models']:
            sj=load(ROOT/case['models']['supine']);sp=np.vstack([points(e) for e in sj['elements']])
            row.update(supine_model_path=case['models']['supine'],supine_model_sha256=sha(ROOT/case['models']['supine']),
                       supine_axial_length_u=float(np.ptp(sp[:,2])))
    if 'breast_R' in es:
        ch=es['chest'];right=np.asarray(list(chest_frame(es['breast_R'],ch).values()));left=np.asarray(list(chest_frame(es['breast_L'],ch).values()))
        row.update(bust_front_projection_u=float(ch['from'][2]-right[:,2].min()),
                   bust_rear_clearance_u=float(ch['to'][2]-right[:,2].max()),
                   bust_gap_u=float(right[:,0].min()-left[:,0].max()),bust_element_type=es['breast_R'].get('type','cube'))
        if es['breast_R'].get('type')=='mesh':
            vm=chest_frame(es['breast_R'],ch);root=np.asarray([p for k,p in vm.items() if k.startswith('root')]);edge=vm['ridge1']-vm['ridge0']
            row.update(bust_angle_x_degrees=None,bust_local_box_dimensions_u=None,
                bust_edge_degrees=math.degrees(math.atan2(edge[1],edge[0])),
                bust_root_width_u=float(np.ptp(root[:,0])),bust_root_height_u=float(np.ptp(root[:,1])),
                bust_root_top_clearance_u=float(ch['to'][1]-root[:,1].max()),
                bust_root_bottom_gap_u=float(root[:,1].min()-ch['from'][1]),
                bust_root_outer_gap_u=float(ch['to'][0]-root[:,0].max()),
                bust_mesh_volume_u3=float(ConvexHull(right).volume),
                bust_mesh_surface_area_u2=float(ConvexHull(right).area),
                bust_measurement_note='Mesh has no local box W/H/D; root dimensions, actual anterior ridge and surface are measured separately.')
        else:
            row.update(bust_angle_x_degrees=es['breast_R']['rotation'][0],
                       bust_local_box_dimensions_u=size(es['breast_R']).tolist(),bust_edge_degrees=None)
    return row

def links(case):
    return ' / '.join('['+pose+']('+rel(ROOT/path,ROOT/'models')+')' for pose,path in case['models'].items())
def inputs(case):
    p={**case.get('fixed_inputs',case.get('fixed_body_inputs',{})),**case.get('parameters',{})}
    return '`'+json.dumps(p,ensure_ascii=False,separators=(',',':'))+'`'

def main():
    current=load(ROOT/'data/cases.json')['cases'];bust=load(ROOT/'data/bust-cases.json')['cases'];skel=load(ROOT/'data/skeleton-cases.json')['cases']
    extra=copy.deepcopy([c for c in bust if c['id'] not in CANONICAL_SMALL]+skel)
    assert len(current)==72 and len(extra)==20 and len({c['id'] for c in current+extra})==92
    save(ROOT/'data/comparison-cases.json',{'version':VERSION,'base_commit':BASE,'case_count':20,
      'bust_comparison_count':14,'skeleton_representative_count':6,'purpose':'new R5 comparisons, separate from the retained 72-body roster',
      'historical_r4_comparisons':'../body-r4/data/comparison-cases.json','cases':extra})
    records=[measure(c) for c in current+extra]
    save(ROOT/'data/measurements.json',{'version':VERSION,'unit':'1 block = 1 m = 16 u','case_count':92,
      'current_case_count':72,'new_comparison_count':20,'values':records})
    fields=list(dict.fromkeys(k for r in records for k in r))
    with (ROOT/'data/measurements.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in records:w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v for k,v in r.items()})
    audit=load(ROOT/'proof/revision-geometry-audit.json');assert audit['status']=='PASS_WITH_DOCUMENTED_REJECTIONS' and not audit['unexpected_failures']
    pa={r['id']:r for r in audit['posture_originals']};posts=load(ROOT/'data/posture-rechecks.json')
    for p in posts['poses']:
        a=pa[p['id']];assert p['model_sha256']==a['sha256']
        p.update(status=a['status'],allowed=a['allowed'],classification=a['classification'],
                 independent_audit='proof/revision-geometry-audit.json',audit_errors=a['errors'])
    posts.update(accepted_count=sum(p['allowed'] for p in posts['poses']),rejected_count=sum(not p['allowed'] for p in posts['poses']),
                 status='PASS_WITH_DOCUMENTED_REJECTIONS',unexpected_failure_count=0)
    save(ROOT/'data/posture-rechecks.json',posts)
    groups={};files={}
    def reg(group,path,**context):
        m=meta(path);existing=files.get(m['repository_path'])
        if existing:assert existing['sha256']==m['sha256']
        files[m['repository_path']]=m
        groups.setdefault(group,[]).append({**context,**m})
    for group,cases,base in [('current_body_models',current,ROOT),('new_comparison_models',extra,ROOT),
                             ('preserved_r4_comparison_models',load(R4/'data/comparison-cases.json')['cases'],R4)]:
        for c in cases:
            for pose,path in c['models'].items():reg(group,base/path,case_id=c['id'],pose=pose)
    prior_small=[c for c in load(R4/'data/cases.json')['cases'] if c['id'] in CANONICAL_SMALL]
    for c in prior_small:
        for pose,path in c['models'].items():reg('preserved_r4_small_before_models',R4/path,case_id=c['id'],pose=pose)
    for group,manifest,base in [('preserved_r3_static_postures',R4/'data/postures.json',R4),
                               ('preserved_r4_static_postures',R4/'data/posture-rechecks.json',R4),
                               ('new_r5_static_postures',ROOT/'data/posture-rechecks.json',ROOT)]:
        for row in load(manifest)['poses']:
            reg(group,base/row['model_path'],id=row['id'],allowed=row.get('allowed',True),classification=row.get('classification','saved static reference'))
    standards=load(ROOT.parent/'body-r1/data/source-register.json')['files']
    for row in standards:
        assert sha(REPO/row['file'])==row['sha256'];reg('frozen_standard_originals',REPO/row['file'],sex=row['sex'],pose=row['pose'],original_commit=row['commit'])
    # Explicit body inputs and pose inputs are included even when not otherwise
    # displayed in this edition, so every selective derivative can be followed.
    for c in bust:
        for pose,path in c['source_models'].items():reg('r5_bust_source_models',ROOT/path,case_id=c['id'],pose=pose)
    save(ROOT/'data/source-register.json',{'version':VERSION,'base_commit':BASE,
      'path_base':'BODY-R5 directory; repository_path is relative to repository root',
      'unique_model_file_count':len(files),'group_reference_counts':{k:len(v) for k,v in groups.items()},
      'groups':groups,'files':sorted(files.values(),key=lambda x:x['repository_path']),
      'note':'Groups may reference the same immutable file. Current 72 bodies and new 20 comparisons are distinct from saved historical comparison and posture references.'})
    out=['# BODY-R5｜Blockbench編集原本索引','',
         '版：P01-01-BODY-R5。設計比較用。正式採用はレビュー待ち。','',
         '**現行72体格＋今回の新比較20件＝92ケース・276身体原本参照**。現行は小さめ3ケースだけ更新し、69ケースは保存原本を参照する。新比較は小さめの出幅・辺14件と男女の骨格代表6件。今回の身体原本の実書き出しは69点で、既存72体格の一括再生成は行っていない。','',
         '静止姿勢は身体ケース数へ混ぜない。R3の36原本とR4の36原本を保持し、影響する6姿勢を新しい別原本にした。新6件は4件許容、前かがみと身構えの2件は診断専用の不許容。','',
         '[設計](../design.md) ／ [小さめの構造](../bust-design.md) ／ [骨格代表](../skeleton-design.md) ／ [実測JSON](../data/measurements.json) ／ [CSV](../data/measurements.csv) ／ [全パスとSHA-256](../data/source-register.json) ／ [比較PDF](../review.pdf)','',
         '## 現行72体格','', '| ケース | 状態 | 入力 | 原本 |','|---|---|---|---|']
    for c in current:out.append('| '+c['id']+' | '+c['label']+' | '+inputs(c)+' | '+links(c)+' |')
    out += ['', '## 今回の新比較20件','',
            '女性骨格代表では、筋肉量・体脂肪・身長に加え、バストの局所寸法・回転・前方突出を固定する。タイプ名は代表例で、個別の骨格入力を制限しない。','',
            '| ケース | 状態 | 入力と固定値 | 原本 |','|---|---|---|---|']
    for c in extra:out.append('| '+c['id']+' | '+c['label']+' | '+inputs(c)+' | '+links(c)+' |')
    out += ['', '## 新しい小さめで再確認した6姿勢','',
            '元の姿勢と非胸部の要素は保存R4と一致する。胸部だけを同じ胸郭変換へ追従させた。独立検査の不許容を、許容原本として扱わない。','',
            '| 姿勢 | 判定 | 原本 | 確認した制限 |','|---|---|---|---|']
    for p in posts['poses']:
        state='許容（有限の静止見本）' if p['allowed'] else '**不許容・診断専用**'
        note='非胸部と姿勢定義を保持。' if p['allowed'] else '外側の付け根と同側上腕が交差。腕や付け根を修正して合格扱いにしない。'
        out.append('| '+p['label_ja']+' | '+state+' | [原本]('+rel(ROOT/p['model_path'],ROOT/'models')+') | '+note+' |')
    out += ['', '[姿勢台帳](../data/posture-rechecks.json) ／ [独立検査と交差の実寸](../proof/revision-geometry-audit.json)','',
            '## 保存した原本への参照','',
            '- [BODY-R4全原本索引](../../body-r4/models/README.md)：下腹、独立骨格入力、保存比較、36再確認姿勢を保持。',
            '- [BODY-R3全原本索引](../../body-r3/models/README.md)：保存36静止姿勢と従来の体格を保持。',
            '- [R4小さめの修正前原本](../../body-r4/data/cases.json)：6・8・10頁の修正前参照。',
            '- 各参照の実パス・SHA-256・Git blob・バイト数は[出典原本台帳](../data/source-register.json)で追跡できる。','',
            '## 変更しない標準4原本','', '| 標準 | 姿勢 | 編集原本 | SHA-256 |','|---|---|---|---|']
    for row in standards:
        label='男性 B-M2 v16' if row['sex']=='M' else '女性 B-F2 v17'
        out.append('| '+label+' | '+row['pose']+' | [原本]('+rel(REPO/row['file'],ROOT/'models')+') | `'+row['sha256']+'` |')
    out += ['', '小さめの2要素だけは、付け根と最前方の辺を独立して定義できる10頂点・11面のメッシュ。その他の身体は保存した箱構成を使う。モデルはBlockbenchのGeneric Model（free）形式で、外部テクスチャへの未解決参照はない。','',
            'この索引・寸法台帳の更新処理は[build_catalog.py](../tools/build_catalog.py)。保存モデルを読み直すだけで、形状・姿勢・UVを再生成しない。']
    (ROOT/'models/README.md').write_text('\n'.join(out)+'\n')
    # Confirm the catalog operation was strictly read-only for every model.
    assert all(sha(REPO/m['repository_path'])==m['sha256'] for m in files.values())
    result={'version':VERSION,'status':'PASS','current_cases':72,'new_comparison_cases':20,'measurement_rows':len(records),
        'current_and_new_body_references':276,'new_physical_body_files':69,'new_static_posture_files':6,
        'accepted_new_postures':4,'diagnostic_new_postures':2,'unique_registered_models':len(files),
        'all_model_hashes_unchanged_by_catalog_build':True,'group_reference_counts':{k:len(v) for k,v in groups.items()}}
    save(ROOT/'proof/catalog-audit.json',result);print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
