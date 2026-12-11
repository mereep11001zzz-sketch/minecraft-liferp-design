#!/usr/bin/env python3
"""Finite, source-preserving probes for small-bust fitting and tilt."""
from pathlib import Path
import copy,itertools,json,sys
EDITION=Path(__file__).resolve().parents[1]
P=EDITION.parent
sys.path.insert(0,str(P/'body-r3/tools'));import composition_rules as r
sys.path.insert(0,str(P/'body-r4/tools'));import bust_rules as q
OUT=EDITION/'proof'
OUT.mkdir(parents=True,exist_ok=True)
contexts=[('standard',{}),('thin',{'thorax':-1}),('lean',{'muscle':-.7,'flesh':-1}),('thin-lean-limit',{'thorax':-1,'muscle':-1,'flesh':-1}),('longleg-thin-lean',{'leg_ratio':1,'thorax':-1,'muscle':-.7,'flesh':-1})]
rows=[];fail=[]
for name,axes in contexts:
 for b in [-1,-.75,-.5,-.25,-.01]:
  src,_=r.derive_one('F',bust=b,**axes);frozen=copy.deepcopy(src)
  angle_metrics={}
  for fit,tilt in itertools.product([0,.5,1],[-1,-.5,0,.5,1]):
   params=dict(axes,bust=b,bust_fit=fit,bust_tilt=tilt)
   try:
    result,rec=q.apply_bust(src,'F',25,params)
    assert src==frozen,'input mutation'
    if not fit and not tilt:assert result==src,'zero identity'
    e={x['name']:x for x in result['elements']}
    metrics=[q.attachment_metrics(e['breast_'+s],e['chest']) for s in ('R','L')]
    for side,m in zip(('R','L'),metrics):
     old={x['name']:x for x in src['elements']}['breast_'+side]
     assert abs(m['local_dimensions_u'][0]-q._size(old)[0])<1e-9
     assert abs(m['local_dimensions_u'][1]-q._size(old)[1])<1e-9
     assert m['rear_clearance_u']>=.1-1e-8
     assert m['chest_front_contact_height_u']>.08
     assert m['embedded_volume_u3']>0
     key=fit,side
     pv=(m['front_projection_u'],m['lowest_front_clearance_above_rib_bottom_u'])
     if key in angle_metrics:assert max(abs(a-b) for a,b in zip(pv,angle_metrics[key]))<1e-8,'angle changed controlled projection/floor'
     angle_metrics[key]=pv
    rows.append({'context':name,'parameters':params,'status':'PASS','central_gap_u':e['breast_R']['from'][0]-e['breast_L']['to'][0],'metrics':metrics})
   except Exception as ex:fail.append({'context':name,'parameters':params,'error':repr(ex)})
refusals=[]
for sex,b,fit,tilt,age in [('M',-1,1,0,25),('F',0,1,0,25),('F',1,0,1,25),('F',-1,1.1,0,25),('F',-1,0,1.1,25),('F',-1,1,0,16)]:
 src,_=r.derive_one('F',bust=-1)
 try:q.apply_bust(src,sex,age,{'bust':b,'bust_fit':fit,'bust_tilt':tilt});refusals.append({'input':[sex,b,fit,tilt,age],'rejected':False})
 except ValueError as ex:refusals.append({'input':[sex,b,fit,tilt,age],'rejected':True,'reason':str(ex)})
result={'version':q.VERSION,'scope':'Finite in-memory small-bust math probes; not a continuous-domain proof or visual approval','status':'PASS' if not fail and all(x['rejected'] for x in refusals) else 'FAIL','probe_count':len(rows),'failed':fail,'refusal_cases':refusals,'probes':rows}
(OUT/'bust-rule-probes.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('status','probe_count','failed','refusal_cases')},ensure_ascii=False))
