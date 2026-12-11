#!/usr/bin/env python3
"""Finite supplemental posture probes for the revised shoulder connector.

This does not create catalog cases or rewrite the main 36 posture rechecks.
The preceding short connector is reconstructed on an identical current body
to isolate whether the observed non-shoulder collisions are a cap regression.
"""
from __future__ import annotations
import copy
import hashlib
import json
from pathlib import Path
import numpy as np
import additional_rules as author
import posture_rechecks as posture
import verify_additional as check


def geometry_signature(model,include_bridges=False):
    values={n:{k:e[k] for k in check.GEOM} for n,e in check.body(model).items()
            if include_bridges or n not in check.BRIDGES}
    return hashlib.sha256(json.dumps(values,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def main():
    input_parameters={'muscle':1.,'flesh':1.,'shoulder_span':1.,'rib_width':-1.}
    case={'id':'M-supplemental-fat-muscle-frame','sex':'M','age':25,'parameters':input_parameters}
    rule_path=Path(author.__file__);rule_sha=check.digest(rule_path)
    updated,details=author.derive_one('M','measurement',25,**input_parameters)
    previous=copy.deepcopy(updated);parts=check.body(previous)
    for side in ('R','L'):
        cap=parts['shoulder_'+side+'_bridge'];chest=parts['chest']
        cap['from'][1]=chest['to'][1]-.70;cap['to'][1]=chest['to'][1]-.10
        cap['from'][2]=.35
        cap['origin']=author.base.clean((np.asarray(cap['from'])+cap['to'])/2)
    # Both fixtures share an atlas sized for their actual cuboids. Geometry,
    # not texture metadata, is used for the no-regression comparison.
    layout=author.extended_layout([previous,updated])
    previous,_,_=author.base.apply_atlas(previous,layout)
    updated,_,_=author.base.apply_atlas(updated,layout)
    assert geometry_signature(previous)==geometry_signature(updated)
    models={};posed={};rows=[]
    for fixture,source in [('preceding_short_connector_fixture',previous),('revised_cap',updated)]:
        models[fixture]={'geometry_sha256':geometry_signature(source,True),
            'noncap_geometry_sha256':geometry_signature(source),
            'cap_geometry':{n:{k:e[k] for k in check.GEOM} for n,e in check.body(source).items() if n in check.BRIDGES},
            'audit':check.audit_model(case,'measurement',Path('/supplemental-in-memory-'+fixture),model=source)}
        for key in posture.POSE_KEYS:
            model,row=posture.build_one(source,case,key);posed[fixture,key]=model
            rows.append({'fixture':fixture,'pose':key,'allowed':row['audit']['pass'],
                         'geometry_sha256':geometry_signature(model,True),
                         'noncap_geometry_sha256':geometry_signature(model),
                         'audit':row['audit']})
    by={(r['fixture'],r['pose']):r for r in rows};comparisons=[]
    for key in posture.POSE_KEYS:
        old=by['preceding_short_connector_fixture',key];new=by['revised_cap',key]
        same_geometry=old['noncap_geometry_sha256']==new['noncap_geometry_sha256']
        same_contacts=old['audit']['new_or_deeper_nonjoint_contacts']==new['audit']['new_or_deeper_nonjoint_contacts']
        assert same_geometry and same_contacts and old['audit']['errors']==new['audit']['errors']
        comparisons.append({'pose':key,'unchanged_noncap_geometry':same_geometry,
                            'unchanged_actual_contact_records':same_contacts,
                            'same_errors':True,'no_cap_regression':True})
    rejected=[r for r in rows if r['fixture']=='revised_cap' and not r['allowed']]
    assert {r['pose'] for r in rejected}=={'forward','weight_shift'}
    assert rule_sha==check.digest(rule_path),'authoring rules changed during the probe'
    result={'version':'P01-01-BODY-R4','scope':'Supplemental finite probes outside the catalog and outside the main 36 rechecks.',
        'status':'DOCUMENTED_REJECTED_SUPPLEMENTAL_INPUTS_WITH_NO_CAP_REGRESSION',
        'input':{'sex':'M','age':25,'parameters':input_parameters},
        'rule_path':str(rule_path.relative_to(check.REPO)),'rule_sha256':rule_sha,
        'preceding_fixture_note':'The preceding 0.60u-high posterior connector is reconstructed on the identical revised body. This is an isolation fixture, not an archived catalog source.',
        'models':models,'pose_rows':rows,'no_regression_comparisons':comparisons,
        'rejected_revised_cap_poses':[{k:r[k] for k in ('pose','allowed')}|{'errors':r['audit']['errors'],
            'contacts':r['audit']['new_or_deeper_nonjoint_contacts']} for r in rejected],
        'main_recheck_count_unchanged':36,'main_expected_rejections_unchanged':3,
        'interpretation_ja':'追加の有限試験では、高筋肉・高脂肪・広い肩と細い胸郭の男性の前かがみと片足支持が不許容。腹と太ももの同じ交差は旧寸法の肩接続部でも生じる。肩修正による悪化ではなく、この入力と保存姿勢の組合せに残る制約。全入力空間を許容する根拠にはしない。'}
    check.write(check.EDITION/'proof/shoulder-cap-pilot-audit.json',result)
    print(json.dumps({'status':result['status'],'rejected':result['rejected_revised_cap_poses'],
                      'all_no_regression':all(r['no_cap_regression'] for r in comparisons)},ensure_ascii=False))


if __name__=='__main__':main()
