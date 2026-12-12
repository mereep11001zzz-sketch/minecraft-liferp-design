"""Selective copies of current bodies, replacing only female chest cubes.
No historical authoring/bust mesh function is called. Old files are read only.
"""
from pathlib import Path
import copy,json,os,math
import numpy as np
from final_geometry import *
from uv_audit import add_bust_texture, add_changed_face_texture
R5=ROOT.parent/'body-r5'
BASE=ROOT.parent

def pathrel(p):return os.path.relpath(Path(p).resolve(),ROOT)
def original_case(cid):
 for fn in ['cases.json','skeleton-cases.json','comparison-cases.json']:
  for c in load(R5/'data'/fn)['cases']:
   if c['id']==cid:return copy.deepcopy(c)
 raise KeyError(cid)
def source_paths(c):return {p:(R5/q).resolve() for p,q in c['models'].items()}
def one(cid,source_id,label,inputs=None,group='body',standard=False):
 c=original_case(source_id);paths=source_paths(c);sex=c['sex']
 if standard:
  v='v16' if sex=='M' else 'v17'
  for pose,old in [('measurement','relaxed_down'),('T','open')]:
   paths[pose]=BASE/f'roughs/b-m2-b-f2/{v}/models/LifeRP_B-{sex}2_{old}_plain_{v}.bbmodel'
 old_bust={'bust','bust_fit','bust_tilt','bust_projection_u','bust_edge_degrees'}
 params={**c.get('source_parameters',{}),**c.get('fixed_body_inputs',{}),**c.get('parameters',{})}
 body_inputs={k:v for k,v in params.items() if k not in old_bust}
 rec={'id':cid,'sex':sex,'age':c['age'],'label':label,'group':group,
      'body_parameters':body_inputs,'parameters':dict(body_inputs),
      'legacy_source_bust_inputs_not_used':{k:v for k,v in params.items() if k in old_bust},
      'source_case_id':source_id,'models':{},'sources':{},'checks':{},'model_files':{}}
 if inputs is not None:
  rec['bust_inputs']={**STANDARD,**inputs};rec['parameters']['chest_cube']=rec['bust_inputs']
 for pose,p in paths.items():
  m=load(p);rec['sources'][pose]={'path':pathrel(p),'sha256':sha(p)}
  if inputs is None:
   out=p;check={'unchanged_source_reference':True}
  else:
   n,check=apply_bust(m,**inputs)
   if not check['audit']['pass']:raise ValueError(cid+' '+pose+' '+str(check['audit']['failures']))
   n,uv=add_bust_texture(n);check['UV']=uv
   for name,ob in elems(m).items():
    if not name.startswith('breast_'):assert ob==elems(n)[name],(cid,pose,name)
   n['name']='LifeRP FINAL-REVIEW-R1 '+cid+' '+pose
   n['model_identifier']='liferp_final_'+cid.lower().replace('-','_')+'_'+pose.lower()
   out=ROOT/'models'/f'{cid}__{pose}.bbmodel';save(out,n)
   check['non_bust_elements_exactly_preserved']=True
  rec['models'][pose]=pathrel(out);rec['model_files'][pose]={'sha256':sha(out),'path':pathrel(out)}
  rec['checks'][pose]=check
 return rec

def main():
 cases=[]
 for sex in ('M','F'):
  for typ,label in [('standard','標準'),('lean','細身'),('flesh-high','高脂肪')]:
   inputs=None if sex=='M' else ({'edge_u':2.2} if typ=='lean' else {})
   cases.append(one(sex+'-'+typ,sex+'-'+typ,label,inputs,standard=typ=='standard'))
 # Independent mass comparisons use the same explicit female cube (S2.2)
 # throughout. The main standard S2.8 is a separate reference, not a hidden fit.
 for sex in ('M','F'):
  for typ,label in [('muscle-low','筋肉 -1'),('muscle-high','筋肉 +1'),('flesh-low','体脂肪 -1'),('mass-ll','筋肉 -1・脂肪 -1'),('mass-hh','筋肉 +1・脂肪 +1')]:
   cases.append(one(sex+'-'+typ,sex+'-'+typ,label,None if sex=='M' else {'edge_u':2.2},group='mass'))
 for typ,label in [('standard','量感比較の基準・胸S2.20'),('flesh-high','体脂肪 +1・胸S2.20固定')]:
  cases.append(one('F-control-'+typ,'F-'+typ,label,{'edge_u':2.2},group='mass'))
 for sex in ('M','F'):
  for typ,label in [('wave','ウェーブ代表'),('straight','ストレート代表'),('natural','ナチュラル代表')]:
   cases.append(one('R5-'+sex+'-'+typ,'R5-'+sex+'-'+typ,label,None if sex=='M' else {'edge_u':2.2},group='skeleton'))
 for cid,label,S,b in [('F-cube-small','小さめ',2.2,80),('F-cube-small-mid','小さめから標準の中間',2.5,75.5),('F-cube-large-mid','標準から大きめの中間',2.7,65.5),('F-cube-large','大きめ',2.6,60)]:
  cases.append(one(cid,'F-standard',label,{'edge_u':S,'pitch_deg':b},group='bust',standard=True))
 for source,label,largeS in [('F-lean','細身',2.5),('F-thorax-low','薄い胸郭',2.6)]:
  for suffix,S,b in [('small',1.8,80),('middle',2.2,71),('large',largeS,60)]:
   cases.append(one(source+'-cube-'+suffix,source,label+'・'+suffix,{'edge_u':S,'pitch_deg':b},group='bust-combination'))
 cases.append(one('F-thinlean','F-thinlean-edge-positive','薄い細身・胸一辺1.80u',{'edge_u':1.8},group='combined-limit'))
 for angle in [6.,10.]:
  cases.append(one('F-cube-opening-'+str(int(angle)),'F-standard','開き '+str(int(angle))+'°',{'edge_u':2.2,'yaw_deg':angle},group='bust-opening',standard=True))
 for sex in ('M','F'):
  for amount in (.5,1.):
   # Exactly the retained R4 independent belly deltas; no muscle/fat edits.
   c=copy.deepcopy(next(c for c in cases if c['id']==('M-standard' if sex=='M' else 'F-control-standard')))
   c.update(id=sex+'-belly-'+str(amount).replace('.','p'),label='下腹 '+str(amount),group='belly',checks={})
   c['parameters']['belly']=amount;c['body_parameters']['belly']=amount;c['model_files']={}
   for pose,rel in list(c['models'].items()):
    p=(ROOT/rel).resolve();m=load(p);c['sources'][pose]={'path':pathrel(p),'sha256':sha(p)}
    n=copy.deepcopy(m)
    for e in n['elements']:
     if e['name'] in ('abdomen','pelvis'):e['from'][2]-=amount*(1.4 if e['name']=='abdomen' else .35)
    n,uv=add_changed_face_texture(n)
    out=ROOT/'models'/f"{c['id']}__{pose}.bbmodel";n['name']='LifeRP FINAL-REVIEW-R1 '+c['id']+' '+pose
    save(out,n);c['models'][pose]=pathrel(out);c['model_files'][pose]={'path':pathrel(out),'sha256':sha(out)}
    expected={'abdomen':-1.4*amount,'pelvis':-.35*amount}
    changed={}
    for name,before in elems(m).items():
     after=elems(n)[name]
     if name in expected:
      assert abs(after['from'][2]-before['from'][2]-expected[name])<1e-8
      assert after['from'][:2]==before['from'][:2] and after['to']==before['to']
      changed[name]={'front_delta_u':expected[name],'width_height_back_preserved':True}
     else:assert before==after
    c['checks'][pose]={'belly_deltas':changed,'UV':uv,'mass_and_skeleton_unchanged':True,'audit':audit_bust(n) if sex=='F' else None}
   cases.append(c)
 save(ROOT/'data/body-cases.json',{'edition':'P01-01-FINAL-REVIEW-R1','cases':cases})
 # Finite read-back probes of the specified interpolation; none are exported
 # as additional bodies. Arbitrary independent inputs still need the audit.
 raw=load(BASE/'roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_relaxed_down_plain_v17.bbmodel')
 scans=[]
 for segment,(s0,p0,s1,p1) in [('small-standard',(2.2,80,2.8,71)),('standard-large',(2.8,71,2.6,60))]:
  vals=[]
  for t in np.linspace(0,1,201):
   _,r=apply_bust(raw,edge_u=s0+(s1-s0)*t,pitch_deg=p0+(p1-p0)*t)
   q=r['audit']['sides']['R'];vals.append({'t':float(t),'pass':r['audit']['pass'],'projection_u':q['projection_u'],'bottom_clearance_u':q['bottom_clearance_u'],'rear_clearance_u':q['rear_clearance_u']})
  scans.append({'segment':segment,'samples':vals,'all_pass':all(x['pass'] for x in vals),'projection_strictly_increases':all(a['projection_u']<b['projection_u'] for a,b in zip(vals,vals[1:]))})
 save(ROOT/'data/bust-interpolation-audit.json',{'segments':scans,'numeric_sample_count':402,'interpolation':'piecewise linear S and pitch; fixed anchor offsets and yaw','not_a_certificate_for_all_independent_inputs':True})
 diagnostics=[]
 for cid,source,inputs in [('lean-standard-size','F-lean',{}),('thin-standard-size','F-thorax-low',{}),('oversize-standard','F-standard',{'edge_u':3.1})]:
  p=source_paths(original_case(source))['measurement'];raw=load(p);j,r=apply_bust(raw,**inputs)
  assert not r['audit']['pass'];j,_=add_bust_texture(j);out=ROOT/'diagnostics'/(cid+'.bbmodel');save(out,j)
  diagnostics.append({'id':cid,'source':pathrel(p),'path':pathrel(out),'inputs':r['inputs'],'audit':r['audit'],'allowed':False,'reason':'入力を補正せず、必要な包含条件を外れる組合せとして拒否する'})
 save(ROOT/'data/bust-rejected-inputs.json',{'cases':diagnostics})
 print('Body cases',len(cases),'interpolation',all(x['all_pass'] for x in scans))
if __name__=='__main__':main()
