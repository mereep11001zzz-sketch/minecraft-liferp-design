#!/usr/bin/env python3
"""Index current saved inputs and recorded feasibility limits; no model writes."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import math
import sys

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(HERE/'tools'))
from build_derivatives import extract_inputs
import common_audit as ca

def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def csvsave(p,rows,fields):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)

def main():
    data=HERE/'data'
    cat=load(data/'review-catalog.json');deriv=load(data/'derivative-cases.json');poses=load(data/'pose-coverage.json');comp=load(data/'comparison-cases.json')
    authored={r['current_path']:(r['inputs'],'data/derivative-cases.json#'+r['id']) for r in deriv['rows'] if r.get('inputs')}
    for c in comp['cases']:
        if c.get('inputs'):authored.setdefault(c['path'],(c['inputs'],'data/comparison-cases.json#'+c['id']))
    for p in poses['poses']:authored.setdefault(p['model_path'],(p['chest_inputs'],'data/pose-coverage.json#'+p['id']))
    rows=[];flat=[]
    for r in cat['entries']:
        p=REPO/r['path'];m=load(p);es={e['name']:e for e in m['elements']};ch=es['chest']
        measured=extract_inputs(m) if 'breast_R' in es else None
        params,source=authored.get(r['path'],(measured,'saved model; reconstructed in chest-local coordinates'))
        row=dict(id=r['id'],model=r['path'],sha256=sha(p),decision=r['decision'],appearance_status=r['appearance_status'],
                 inputs=params,inputs_source=source,serialized_measurement=measured,
                 chest_dimensions_u=[float(b-a) for a,b in zip(ch['from'],ch['to'])],
                 breast_pair_exists='breast_R' in es,formal_adoption=False)
        rows.append(row)
        flat.append(dict(id=r['id'],model=r['path'],sha256=row['sha256'],decision=r['decision'],appearance_status=r['appearance_status'],
                         inputs_source=source,**(params or {}),chest_width_u=row['chest_dimensions_u'][0],
                         chest_height_u=row['chest_dimensions_u'][1],chest_depth_u=row['chest_dimensions_u'][2]))
    save(data/'current-inputs.json',dict(edition=cat['edition'],unit='1 block = 1 m = 16 u',row_count=len(rows),
         note_ja='inputsは回収した制作設定値を優先し、対応がない原本のみ保存座標から再計測。丸め値を原本生成に使わない。非外部輪郭・不成立原本も判定とともに保持。',entries=rows))
    csvsave(data/'current-inputs.csv',flat,['id','model','sha256','decision','appearance_status','inputs_source','edge_u','yaw_deg','pitch_deg','anchor_x_u','top_clearance_u','front_inset_u','chest_width_u','chest_height_u','chest_depth_u'])
    sol=load(data/'input-solutions.json');limits=[];limitcsv=[]
    statusja={'FOUND':'固定開きで候補あり','POSITION_ONLY':'左右位置のみ修正','PROVEN_WIDTH_INFEASIBLE':'幅の必要条件から不成立','NO_SOLUTION_IN_RECORDED_SEARCH':'記録した探索範囲で候補未発見'}
    for r in sol['solutions']:
        halfw,height,depth=r['chest_dimensions_halfwidth_height_depth_u'];s=r['solution'];status=r['fixed_opening_status']
        assert r['solver_sha256']==sha(HERE/'tools/solve_inputs.py'), 'Search bounds require the exact saved solver'
        params=s['inputs'] if s else None
        members=[q for q in deriv['rows'] if q.get('input_signature_id')==r['signature_id']]
        row=dict(signature_id=r['signature_id'],source_example=r['source_example'],original_inputs=r['original_inputs'],
                 chest_dimensions_halfwidth_height_depth_u=r['chest_dimensions_halfwidth_height_depth_u'],target_projection_u=r['target_projection_u'],
                 original_opening_result=status,result_ja=statusja[status],root_width_certificate=r['root_width_certificate'],
                 bounds_origin='reconstructed_from_matching_saved_solver',solver_sha256=r['solver_sha256'],
                 fixed_opening_search_executed=status in ['FOUND','NO_SOLUTION_IN_RECORDED_SEARCH'],
                 method=('direct_anchor_correction' if status=='POSITION_ONLY' else 'analytic_width_rejection_before_search' if status=='PROVEN_WIDTH_INFEASIBLE' else 'finite_SLSQP_search'),
                 position_only_formula='a=min(0.25, original_a - maximum_backing_flank_overflow - 0.01)' if status=='POSITION_ONLY' else None,
                 search_method=dict(name='SLSQP',maxiter=240,ftol=1e-10,
                    pitch_opening_starts=[[r['original_inputs']['pitch_deg'],r['original_inputs']['yaw_deg']],[80.,8.],[75.,4.],[78.,1.],[60.,8.],[50.,8.],[84.,2.]]),
                 constraint_tolerance_u=1e-8,search_buffers_u=dict(geometry=.00001,screen=.00001,flank=.001),
                 original_opening_search_bounds=dict(edge_u=[max(.5,.72*halfw),min(halfw*1.3,height*1.1,depth*2)],pitch_deg=[25.,89.5],
                     anchor_x_u=[.05,halfw*.3],top_clearance_u=[.00001,height*.8],yaw_deg=[r['original_inputs']['yaw_deg']]*2,
                     front_inset_u='S*cos(alpha)*cos(phi)-requested_projection'),
                 alternate_opening_search_bounds_deg=[.5,15.],alternate_opening_search_executed=r['explicit_opening_alternative'],solution_inputs=params,
                 explicit_opening_alternative=r['explicit_opening_alternative'],
                 affected_model_count=len(members),affected_ids=[q.get('id',q['source_id']) for q in members],
                 changed_inputs=s.get('input_changes',{}) if s else {},
                 domain_scope_ja='記録した入力と胸郭の成立例・必要条件・有限探索範囲。未列挙の組合せや動作全体の保証ではない。')
        limits.append(row)
        limitcsv.append(dict(signature_id=r['signature_id'],original_opening_result=status,result_ja=statusja[status],
                target_projection_u=r['target_projection_u'],original_edge_u=r['original_inputs']['edge_u'],
                original_opening_deg=r['original_inputs']['yaw_deg'],explicit_opening_alternative=r['explicit_opening_alternative'],
                solution_edge_u=params['edge_u'] if params else None,solution_opening_deg=params['yaw_deg'] if params else None,
                required_root_width_u=r['root_width_certificate']['required_root_width_u'],
                root_width_upper_bound_u=r['root_width_certificate']['all_edge_lengths_root_width_upper_bound_u'],
                necessary_opening_upper_bound_deg=r['root_width_certificate']['necessary_opening_upper_bound_deg_within_0_30'],
                affected_model_count=len(members),source_example=r['source_example']))
    save(data/'feasibility-register.json',dict(edition=cat['edition'],solver='tools/solve_inputs.py',solver_sha256=sha(HERE/'tools/solve_inputs.py'),
         results=dict(Counter(r['original_opening_result'] for r in limits)),entries=limits,
         non_rejection_is_not_sufficient_for_feasibility=True,no_hidden_projection_shrink=True,
         standard_body_continuous_scope='data/family-sweep-independent.json',static_pose_scope='data/pose-coverage.json'))
    csvsave(data/'feasibility-register.csv',limitcsv,list(limitcsv[0]))
    def link(path):
        from os.path import relpath
        return relpath(REPO/path,HERE/'models')
    lines=['# R3｜編集原本・設定値の入口','',
        '**承認済みの小さめ原本はD134の1体。全体の正式採用と実アプリ再読込は別枠。**','',
        f"現行レビュー {cat['current_review_entry_count']} 原本、R3現行追加 {cat['new_model_count']} 原本、承認前の履歴 {cat['historical_model_count']} 原本を区別する。旧351原本は上書きしていない。",'',
        '[原本ZIP](../editable-models.zip) / [全設定値JSON](../data/current-inputs.json) / [設定値CSV](../data/current-inputs.csv) / [現行判定表](../data/review-register.csv) / [成立範囲と原因](../data/feasibility-register.json)','',
        '## 主要比較','', '| 役割 | 編集原本 | 状態 |','|---|---|---|']
    for c in comp['cases']:
        lines.append(f"| {c['label']} | [{Path(c['path']).name}]({link(c['path'])}) | {'小さめ外観基準承認' if c['sha256']==cat['approved_small_visual_reference']['sha256'] else c.get('role','比較原本')} |")
    lines +=['','## 現行原本全件','', '| ID | 判定 | 原本 |','|---|---|---|']
    for r in cat['entries']:lines.append(f"| {r['id']} | {r['appearance_status']} / {r['decision']} | [{Path(r['path']).name}]({link(r['path'])}) |")
    lines +=['','## 承認前の履歴','', '以下は現行入力・現行姿勢に数えない。原本のバイトを保持し、現行との混同を防ぐ。','', '| 原本 | SHA-256 |','|---|---|']
    for r in cat['historical_models']:lines.append(f"| [{Path(r['path']).name}]({link(r['path'])}) | {r['sha256']} |")
    (HERE/'models/README.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'settings_rows':len(rows),'feasibility_signatures':len(limits),'models_index_ready':True},ensure_ascii=False))

if __name__=='__main__':main()
