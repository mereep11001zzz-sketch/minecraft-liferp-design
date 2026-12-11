#!/usr/bin/env python3
"""Verify zero restoration, actual single-case export, and explicit refusals."""
import json,tempfile
from pathlib import Path
import additional_rules as r
from create_case import export_case

def main():
    zeros=[]
    for sex,p in [('M',{}),('F',{}),('F',{'bust':-1}),('F',{'bust':-1,'thorax':-1}),('F',{'bust':-1,'muscle':-.7,'flesh':-1})]:
        for pose in ('measurement','T','seat'):
            old,_=r.get_r3_source(sex,pose,25,p)
            new,_=r.derive_one(sex,pose,25,**p,belly=0,bust_fit=0,bust_tilt=0,shoulder_span=0,rib_width=0)
            ok=all(a[k]==b[k] for a,b in zip(old['elements'],new['elements']) for k in ('name','uuid','from','to','origin','rotation'))
            zeros.append({'sex':sex,'parameters':p,'pose':pose,'pass':ok})
    invalid=[]
    requests=[('M',25,{'belly':-1}),('F',25,{'belly':1.01}),('M',25,{'rib_width':-1.01}),('F',25,{'rib_depth':1,'thorax':1}),('M',25,{'shoulder':1,'shoulder_span':1}),('F',25,{'bust_fit':1}),('F',16,{'belly':.5}),('M',25,{'belly':True}),('F',25,{'mystery':.1})]
    for sex,age,p in requests:
        try:r.validate(sex,age,p);reason=None
        except ValueError as ex:reason=str(ex)
        invalid.append({'sex':sex,'age':age,'parameters':p,'rejected':reason is not None,'reason':reason})
    with tempfile.TemporaryDirectory(prefix='liferp-r4-export-probe-') as td:
        root=Path(td)
        saved=export_case(root/'saved',saved_case_id='F-bust-small')
        custom=export_case(root/'custom',sex='F',parameters={'belly':.37,'rib_width':-.23,'shoulder_span':.4,'bust':-.6,'bust_fit':.45,'bust_tilt':.3},identifier='F-arbitrary-midpoint')
        audit=r.read(root/'custom/audit.json')
        try:export_case(root/'saved',saved_case_id='F-bust-small');overwrite=False
        except ValueError:overwrite=True
        saved['output']='temporary isolated saved-case export, read back before cleanup'
        custom['output']='temporary isolated arbitrary-input export, read back before cleanup'
    result={'version':r.VERSION,'status':'PASS' if all(x['pass'] for x in zeros) and all(x['rejected'] for x in invalid) and overwrite else 'FAIL',
       'zero_geometry_checks':zeros,'invalid_requests':invalid,'exact_saved_export':saved,'arbitrary_midpoint_export':custom,
       'arbitrary_midpoint_audit':audit,'existing_destination_rejected':overwrite,
       'scope':'Finite actual BBModel exports; does not certify all continuous inputs or all postures.'}
    r.base.write_json(r.EDITION/'proof/control-reproduction-audit.json',result)
    print(json.dumps({'status':result['status'],'zero_checks':len(zeros),'invalid_input_checks':len(invalid),'exports':2}))
if __name__=='__main__':main()
