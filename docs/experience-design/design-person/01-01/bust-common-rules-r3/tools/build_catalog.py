#!/usr/bin/env python3
"""Index saved originals and candidates without changing their bytes."""
from pathlib import Path
import csv
import hashlib
import json
from collections import Counter

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
EDITION = 'P01-01-BUST-COMMON-RULES-R3'
APPROVED_SMALL_SHA = '64afe9390ce329ff5173d2cb2d9ab3beea2625d9658816f80d23366de6b0d398'

def appearance(digest, failure=False):
    if digest == APPROVED_SMALL_SHA:
        return 'APPROVED_SMALL_VISUAL_REFERENCE'
    return 'NUMERIC_FAILURE_DIAGNOSTIC' if failure else 'REVIEW_REQUIRED'

def load(name):
    return json.loads((HERE / 'data' / name).read_text())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def dump(name, data):
    (HERE / 'data' / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

def main():
    deriv = load('derivative-cases.json')
    poses = load('pose-coverage.json')
    comp = load('comparison-cases.json')
    alt = poses['thin_large_position_alternative']
    alternatives = {x['source_path']: x for x in alt['body_exports']}
    rows = []
    for r in deriv['rows']:
        path = r.get('current_path') or r['source_path']
        decision = r['decision']
        note = '保存された個別原本に対する判定。未列挙の姿勢・入力の合格を意味しない。'
        altpath = ''
        if r['source_path'] in alternatives:
            decision = 'RETAINED_REFERENCE_WITH_POSE_LIMIT'
            note = '元入力は測定直立・T・座位で条件内。追加6姿勢の身構えで胸郭外接触。不成立を保持し、a=.22uの別入力候補を併記。'
            altpath = alternatives[r['source_path']]['path']
        rows.append(dict(id=r['source_id'], group='registered_source_case', path=path,
                         sha256=sha(REPO / path), source_path=r['source_path'],
                         source_sha256=r['source_sha256'], decision=decision,
                         initial_saved_pose_decision=r['decision'],
                         source_roles=r['source_roles'], alternative_path=altpath,
                         scope_note_ja=note, appearance_status=appearance(sha(REPO / path)),
                         application_roundtrip='NOT_EXECUTED', formal_adoption=False))
    known = {r['path'] for r in rows}
    for c in comp['cases']:
        if c.get('role') == 'preapproval-history':
            continue
        if c['path'] in known or '/bust-common-rules-r3/models/' not in c['path']:
            continue
        rows.append(dict(id=c['id'], group='continuous_rule_comparison', path=c['path'],
                         sha256=c['sha256'], source_path=c['source'], source_sha256=c['source_sha256'],
                         decision='COMPARISON_CANDIDATE_REVIEW',
                         scope_note_ja='承認小さめD134と保存節点を通る明示補間、または区間外の独立した出幅比較。保存原本を参照し、未列挙入力の成立を主張しない。',
                         appearance_status=appearance(c['sha256']), application_roundtrip='NOT_EXECUTED', formal_adoption=False))
        known.add(c['path'])
    for p in poses['poses']:
        if p['model_path'] in known:
            continue
        rows.append(dict(id=p['id'], group='targeted_static_pose', path=p['model_path'],
                         sha256=p['model_sha256'], source_path=p['source_pose_path'],
                         source_sha256=p['source_pose_sha256'], decision=p['status'],
                         family_id=p['family_id'], posture=p['posture_key'],
                         scope_note_ja='指定された保存静止姿勢での判定。動的接触・物理挙動は未確認。',
                         appearance_status=appearance(p['model_sha256'],not p['allowed']),
                         application_roundtrip='NOT_EXECUTED', formal_adoption=False))
        known.add(p['model_path'])
    for b in alt['body_exports']:
        assert b['path'] not in known
        rows.append(dict(id='thin-large-position-alternative__' + b['mode'], group='explicit_position_alternative',
                         path=b['path'], sha256=b['sha256'], source_path=b['source_path'],
                         source_sha256=b['source_sha256'], decision='EXPLICIT_POSITION_ALTERNATIVE_REVIEW',
                         scope_note_ja='薄胸largeのaだけを.22uへ変更した別入力。3出力と6姿勢すべて同じ入力。元入力を保持。',
                         appearance_status='REVIEW_REQUIRED', application_roundtrip='NOT_EXECUTED', formal_adoption=False))
        known.add(b['path'])
    assert len(rows) == len(known), 'Current model paths must be unique'
    for r in rows:
        assert sha(REPO / r['path']) == r['sha256']
        assert sha(REPO / r['source_path']) == r['source_sha256']
    originals = [dict(id=r['source_id'], path=r['source_path'], sha256=r['source_sha256'],
                      unchanged=sha(REPO / r['source_path']) == r['source_sha256']) for r in deriv['rows']]
    assert all(x['unchanged'] for x in originals)
    stored_paths=sorted(HERE.rglob('*.bbmodel'))
    current_paths=[p for p in stored_paths if str(p.relative_to(REPO)) in known]
    historical=[dict(path=str(p.relative_to(REPO)),sha256=sha(p),
                     status='PREAPPROVAL_HISTORY_ONLY',
                     scope_note_ja='承認基準の差し替え前に回収した検討履歴。現行入力・現行姿勢・承認済み原本に数えない。')
                for p in stored_paths if str(p.relative_to(REPO)) not in known]
    catalog = dict(edition=EDITION, inherited_source_ref=deriv['source_ref'],
                   date='2026-12-13 JST', current_review_entry_count=len(rows),
                   entries_by_group=dict(Counter(r['group'] for r in rows)),
                   registered_source_decisions=dict(Counter(r['decision'] for r in rows if r['group']=='registered_source_case')),
                   new_model_count=len(current_paths),
                   stored_model_count=len(stored_paths),historical_model_count=len(historical),historical_models=historical,
                   original_source_count=len(originals), all_original_source_hashes_match=True,
                   pose_scope=dict(families=poses['family_count'], static_combinations=poses['posture_count'],
                                   passed=poses['passed_count'], diagnostic_failures=poses['failure_count'],
                                   all_cartesian_combinations=False),
                   formal_adoption=False, application_roundtrip='NOT_EXECUTED',
                   appearance_adoption=False,
                   approved_small_visual_reference=dict(sha256=APPROVED_SMALL_SHA,
                       approval_scope='小さめの見た目の基準。全体正式採用・他入力の外観承認・実アプリ合格には広げない。',
                       reference_metadata='data/approved-small-reference.json',
                       matching_entries=[r['id'] for r in rows if r['sha256']==APPROVED_SMALL_SHA]),
                   originals=originals, entries=rows)
    dump('review-catalog.json', catalog)
    fields=['id','group','decision','initial_saved_pose_decision','path','sha256','source_path','source_sha256',
            'alternative_path','scope_note_ja','appearance_status','application_roundtrip','formal_adoption']
    with (HERE / 'data/review-register.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader();writer.writerows(rows)
    new_models=[]
    for path in current_paths:
        rel=str(path.relative_to(REPO)); entry=next(x for x in rows if x['path']==rel)
        new_models.append(dict(path=rel,sha256=sha(path),role=entry['decision'],
                               open_status='NOT_EXECUTED', save_as_status='NOT_EXECUTED',
                               reopen_status='NOT_EXECUTED', application_evidence=None,
                               numeric_audit_does_not_substitute_for_application=True))
    dump('application-status.json',dict(edition=EDITION,original_R2_required_checks=96,
        original_R2_completed_checks=0,new_saved_models=len(new_models),new_models_with_completed_roundtrip=0,
        excluded_preapproval_history_count=len(historical),
        application_scope='別枠。今回の設計・保存・画像PDF制作の完了と実アプリの合否を分ける。',
        application_roundtrip='NOT_EXECUTED',formal_adoption=False,models=new_models))
    print(json.dumps({k:v for k,v in catalog.items() if k not in ('entries','originals')},ensure_ascii=False,indent=2))

if __name__ == '__main__':
    main()
