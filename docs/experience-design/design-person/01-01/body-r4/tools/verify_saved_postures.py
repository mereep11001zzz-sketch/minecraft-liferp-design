#!/usr/bin/env python3
"""Reopen the selected saved R4 .bbmodel files and verify their audit ledger."""
import json
import posture_rechecks as posture
import verify_additional as check


def main():
    root=check.EDITION
    manifest=check.load(root/'data/posture-rechecks.json')
    cases=check.load(root/'data/cases.json')['cases']+check.load(root/'data/comparison-cases.json')['cases']
    lookup={r['id']:r for r in cases};rows=[];errors=[]
    for row in manifest['poses']:
        path=(root/row['model_path']).resolve();source_path=(root/row['source_model']).resolve()
        model=check.load(path);source=check.load(source_path);case=lookup[row['case_id']]
        actual=posture.audit_posture(model,source,case,row)
        failures=[]
        if check.digest(path)!=row['model_sha256']:failures.append('saved posture SHA mismatch')
        if check.digest(source_path)!=row['source_sha256']:failures.append('source body SHA mismatch')
        if source_path!=check.resolve(case['models']['measurement']):failures.append('source model is not current measurement reference')
        if actual['pass']!=row['allowed']:failures.append('allowed flag disagrees with reopened geometry')
        if actual['errors']!=row['audit']['errors']:failures.append('reopened errors disagree with saved audit')
        if not row['allowed'] and row['classification']!='DOCUMENTED_REJECTED_COMBINATION':failures.append('unclassified saved rejection')
        if not row['allowed'] and (row['case_id'],row['posture_key']) not in posture.EXPECTED_REJECTIONS:failures.append('unlisted rejected input')
        if row['allowed'] and row['classification']!='ACCEPTED_STATIC_SAMPLE':failures.append('accepted sample classification mismatch')
        errors.extend({'id':row['id'],'error':e} for e in failures)
        rows.append({'id':row['id'],'case_id':row['case_id'],'model_path':row['model_path'],
            'model_sha256':check.digest(path),'source_sha256':check.digest(source_path),
            'allowed':actual['pass'],'raw_geometry_status':actual['status'],
            'documented_rejected':not row['allowed'],'audit':actual,'ledger_errors':failures})
    expected_ids={r['id'] for r in manifest['expected_rejections']}
    actual_ids={r['id'] for r in rows if not r['allowed']}
    if expected_ids!=actual_ids:errors.append({'error':'explicit rejected-ID ledger mismatch'})
    protected=check.verify_protected()
    if not protected['pass']:errors.append({'error':'protected inputs changed'})
    result={'version':'P01-01-BODY-R4','scope':'Actual saved-file reopen, source-hash and independent rigid-geometry recheck.',
        'count':len(rows),'accepted_pose_count':sum(r['allowed'] for r in rows),
        'rejected_combination_count':len(actual_ids),'expected_rejections':sorted(actual_ids),
        'unexpected_failures':errors,'protected_inputs':protected,'rows':rows,
        'status':'FAIL' if errors else 'PASS_WITH_DOCUMENTED_REJECTIONS' if actual_ids else 'PASS'}
    check.write(root/'proof/posture-saved-file-audit.json',result)
    print(json.dumps({k:result[k] for k in ('status','count','accepted_pose_count','rejected_combination_count','unexpected_failures')},ensure_ascii=False))
    return 2 if errors else 0


if __name__=='__main__':raise SystemExit(main())
