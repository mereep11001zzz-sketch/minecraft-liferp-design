#!/usr/bin/env python3
"""Bind the current geometry, settings, figures and recovered evidence by hash."""
from pathlib import Path
import hashlib
import json
import sys
from datetime import datetime,timezone

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(HERE/'tools'))
import common_audit as ca

def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

def main():
    data=HERE/'data';cat=read(data/'review-catalog.json');poses=read(data/'pose-coverage.json')
    approval=read(data/'approved-small-reference.json');pi=read(data/'approved-reference-independent-audit.json')
    settings=read(data/'current-inputs.json');sd={r['model']:r for r in settings['entries']}
    problems=[];checks=[]
    for r in cat['originals']:
        assert sha(REPO/r['path'])==r['sha256'],('source modified',r['path'])
    assert approval['reference_model_sha256']==sha(REPO/approval['reference_model'])
    assert approval['comparison_image_sha256']==sha(REPO/approval['comparison_image'])
    assert pi['pass'] and pi['pose_coverage_sha256']==sha(data/'pose-coverage.json')
    for r in cat['entries']:
        model=REPO/r['path'];h=sha(model)
        assert h==r['sha256']==sd[r['path']]['sha256'],r['path']
        a=ca.audit_model(read(model),include_contacts=False)
        expected_diagnostic=(r['decision']=='RETAIN_ORIGINAL_DIAGNOSTIC' or r['decision']=='STATIC_FAILURE_DIAGNOSTIC')
        geom=a['geometry_gate']['pass'];broad=a['proposed_broad_root_gate']['pass']
        if not expected_diagnostic and (geom is False or broad is False):
            problems.append(dict(path=r['path'],geometry=a['geometry_gate'],root=a['proposed_broad_root_gate']))
        side=a.get('sides',{}).get('R',{})
        checks.append(dict(path=r['path'],sha256=h,decision=r['decision'],expected_diagnostic=expected_diagnostic,
                           contour=a['contour_kind'],geometry=geom,broad_root=broad,
                           geometry_failures=a['geometry_gate'].get('failures',[]),
                           root_failures=a['proposed_broad_root_gate'].get('failures',[]),
                           projection_u=side.get('projection_u'),root_section=side.get('root_section'),
                           bottom_clearance_u=side.get('all_vertices_bottom_clearance_u'),
                           rear_clearance_u=side.get('all_vertices_rear_clearance_u'),backing_overflow_u=side.get('backing_overflow_u')))
    figures=[]
    for name in ['comparison-figures.json','rule-figures.json','measured-case-review.json','pose-coverage.json','delivery-figures.json']:
        pack=read(data/name)
        for r in pack.get('figures',[]):
            path=r.get('path') or r.get('image')
            if not path:continue
            p=REPO/path if path.startswith('docs/') else HERE/path
            if r.get('sha256'):assert r['sha256']==sha(p),(name,path,'image mismatch')
            for mp,mh in r.get('source_sha256',{}).items():assert sha(REPO/mp)==mh,(name,mp,'model mismatch')
            figures.append(dict(manifest='data/'+name,path=str(p.relative_to(REPO)),sha256=sha(p)))
    old=read(data/'independent-derivative-audit.json')
    assert old['derivative_metadata_sha256']==sha(data/'derivative-cases.json')
    summary=dict(edition=cat['edition'],revision='APPROVED_SMALL_REFERENCE_INTEGRATION',recorded_at_utc=datetime.now(timezone.utc).isoformat(),
        source_ref=cat['inherited_source_ref'],original_source_count=len(cat['originals']),all_original_source_hashes_preserved=True,
        current_review_entry_count=len(checks),current_new_model_count=cat['new_model_count'],stored_model_count=cat['stored_model_count'],
        preapproval_history_count=cat['historical_model_count'],approved_small_reference_sha256=approval['reference_model_sha256'],
        settings_rows=len(settings['entries']),settings_model_hashes_match=True,
        current_geometry_and_broad_root_checked_from_saved_files=True,unexplained_failures=problems,
        static_contact_evidence=dict(poses='data/pose-coverage.json',pose_sha256=sha(data/'pose-coverage.json'),
            approved_revision_independent_audit='data/approved-reference-independent-audit.json',
            pass_count=poses['passed_count'],retained_diagnostic_count=poses['failure_count'],
            unchanged150_derivative_evidence='data/independent-derivative-audit.json',
            unchanged_derivative_metadata_hash_matches=True,scope='Saved static cases; changed twelve contact rows recomputed, others reused only with matching hashes.'),
        finite_curve_evidence='data/family-sweep-independent.json',finite_curve_sha256=sha(data/'family-sweep-independent.json'),
        figures=figures,figure_manifest_hashes_match=True,models=checks,
        reused_preapproval_evidence_scope=dict(derivative_audit='Only unchanged150 model checks apply; its old main-comparison and figure sections are superseded.',
            final_independent_audit='Preapproval217-model checkpoint; not the current release totals.',
            current_authoritative_catalog='data/review-catalog.json'),
        formal_adoption=False,application_roundtrip='NOT_EXECUTED',next_phase_started=False,mod_implementation_started=False,
        pass_=not problems)
    summary['pass']=summary.pop('pass_')
    save(data/'current-verification.json',summary)
    if problems:raise AssertionError(problems)
    print(json.dumps({k:v for k,v in summary.items() if k not in ['models','figures','reused_preapproval_evidence_scope','static_contact_evidence']},ensure_ascii=False))

if __name__=='__main__':main()
