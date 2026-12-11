#!/usr/bin/env python3
"""Finite property checks for independent-shoulder cap dimensions and contacts."""
from pathlib import Path
import sys,json,copy,hashlib
import numpy as np
P=Path(__file__).resolve().parents[1]
REPO=next(p for p in P.parents if (p/'.git').exists())
sys.path.insert(0,str(P/'tools'));import additional_rules as a;import verify_additional as v
cases=[c for c in a.read(P/'data/comparison-cases.json')['cases'] if c['parameters'].get('shoulder_span',0) or c['parameters'].get('rib_width',0)]
models=[]
for c in cases:
 for pose in ('measurement','T','seat'):
  model,record=a.derive_one(c['sex'],pose,c['age'],**c['parameters']);models.append((c,pose,model,record))
layout=a.extended_layout([m for _,_,m,_ in models]);rows=[];sizes={}
for c,pose,model,record in models:
 correct,_,_=a.base.apply_atlas(model,layout)
 r=v.audit_model(c,pose,Path('/tmp/body-r4-memory-probe.bbmodel'),model=correct)
 es=a.base.elems(correct);br={n:a.base.clean(a.base.size(es[n])) for n in ('shoulder_R_bridge','shoulder_L_bridge')}
 if c['id'] in sizes and any(not np.allclose(sizes[c['id']][n],br[n],rtol=0,atol=1e-9) for n in br):r['errors'].append('cap dimension mismatch across poses');r['pass']=False
 sizes[c['id']]=br
 rows.append({'id':c['id'],'pose':pose,'status':'PASS' if r['pass'] else 'FAIL','errors':r['errors'],'bridges':record['skeleton']['bridges'],'breast_contacts':record['skeleton']['breast_cap_contact_checks']})
zeros=[]
for sex in ('M','F'):
 for pose in ('measurement','T','seat'):
  src,_=a.get_r3_source(sex,pose,25,{})
  j,_=a.derive_one(sex,pose,25,shoulder_span=0,rib_width=0)
  zeros.append({'sex':sex,'pose':pose,'identity':src==j})
eps=[]
for sex in ('M','F'):
 for val in [1e-8,.25,.5,.75,1]:
  j,r=a.derive_one(sex,'measurement',25,shoulder_span=val,rib_width=-val)
  eps.append({'sex':sex,'value':val,'cap_height_u':r['skeleton']['bridges'][0]['common_cap_height_u'],'T_cap_raise_u':r['skeleton']['bridges'][0]['T_cap_raise_u']})
angles={}
for c,pose,j,r in models:
 if c['id'].startswith('F-thinlean-fit'):
  angles.setdefault(pose,[]).append({e['name']:{k:e[k] for k in ('from','to','origin','rotation')} for e in j['elements'] if e['name'].startswith('shoulder_')})
angle_identity=all(all(vv==vals[0] for vv in vals) for vals in angles.values())
out={'scope':'Finite in-memory authoring audit of 21 affected width-comparison cases, not a visual or continuous-domain approval','status':'PASS' if all(r['status']=='PASS' for r in rows) and all(z['identity'] for z in zeros) and angle_identity else 'FAIL','case_count':len(cases),'model_count':len(rows),'models':rows,'zero_input_identity':zeros,'cap_continuity_samples':eps,'thinlean_angle_cap_geometry_identity':angle_identity,'prospective_atlas_size':[layout['width'],layout['height']]}
(P/'proof/shoulder-cap-probes.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':out['status'],'case_count':len(cases),'model_count':len(rows),'failures':[(r['id'],r['pose'],r['errors']) for r in rows if r['status']=='FAIL'],'angle_cap_identity':angle_identity,'prospective_atlas_size':out['prospective_atlas_size']},ensure_ascii=False))
