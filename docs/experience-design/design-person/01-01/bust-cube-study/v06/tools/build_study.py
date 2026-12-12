#!/usr/bin/env python3
"""v06 three-input cube study. Never modifies a source body or input angle."""
from pathlib import Path
import argparse, copy, hashlib, json, math
import numpy as np

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p/'.git').exists())
ROOT = HERE.parents[1]
EDITION = 'P01-01-BUST-SIZE-SHAPE-v06'
BASE = '2464ec789f7f8e29516c972f2070544ecb0b00c7'
SOURCES = {
 'standard': ROOT/'bust-cube-study/v03/models/F-attachment-candidate__measurement.bbmodel',
 'thin': ROOT/'body-r5/models/F-thin-bust-small__measurement.bbmodel',
 'lean': ROOT/'body-r5/models/F-lean-bust-small__measurement.bbmodel',
}
OUTBOARD = .10
ROOT_DEPTH_RATIO = .35
BACK_MARGIN = .12
TOP_MARGIN = .02

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p, data):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def rotation(a,b,s=1):
 x,y=map(math.radians,[-b,-s*a])
 return np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]) @ np.array([[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]])

def trial(body,edge,opening,downward,ident='probe'):
 src=SOURCES[body]; original=json.loads(src.read_text());m=copy.deepcopy(original)
 canonical={e['name']:e for e in json.loads(SOURCES['standard'].read_text())['elements']}
 chest=next(e for e in m['elements'] if e['name']=='chest')
 lo,hi=np.array(chest['from']),np.array(chest['to']); mid=(lo+hi)/2
 sides={}
 for e in m['elements']:
  if e['name'] not in ('breast_R','breast_L'):continue
  s=1 if e['name']=='breast_R' else -1; r=rotation(opening,downward,s)
  half=np.abs(r).sum(axis=1)*edge/2
  nominal_z=lo[2]+ROOT_DEPTH_RATIO*edge
  back_limited_z=hi[2]-half[2]-BACK_MARGIN
  c=np.array([mid[0]+s*((hi[0]-lo[0])/2+OUTBOARD-half[0]),hi[1]-TOP_MARGIN-half[1],min(nominal_z,back_limited_z)])
  line_half=edge/(2*np.max(np.abs(r[2,:])))
  overlap=[max(lo[2],c[2]-line_half),min(hi[2],c[2]+line_half)]
  p=np.array([c[0],c[1],sum(overlap)/2])
  q=p+r.T@(c-p)
  e['type']='cube';e['from']=(q-edge/2).tolist();e['to']=(q+edge/2).tolist()
  e['origin']=p.tolist();e['rotation']=[-float(downward),-s*float(opening),0.]
  e['rescale']=False;e['inflate']=0;e['stretch']=[1,1,1]
  e['faces']=copy.deepcopy(canonical[e['name']]['faces'])
  for k in ['vertices','uv_offset']:
   e.pop(k,None)
  sides[e['name']]={'world_center_u':c.tolist(),'half_extent_u':half.tolist(),'origin_u':p.tolist(),
    'unrotated_center_u':q.tolist(),'centerline_overlap_z_u':overlap,
    'nominal_center_z_u':float(nominal_z),'back_limited_center_z_u':float(back_limited_z),
    'forward_correction_u':float(nominal_z-c[2]),'normal':(r@np.array([0.,0.,-1.])).tolist()}
 changed=[e['name'] for e,o in zip(m['elements'],original['elements']) if e!=o]
 assert changed==['breast_R','breast_L'],changed
 m['name']=f'LifeRP v06 {ident} / review only'
 m['model_identifier']='liferp_bust_size_shape_v06_'+ident.replace('-','_')
 return m,{'input':{'edge_u':float(edge),'opening_deg':float(opening),'downward_deg':float(downward)},
  'source':str(src.relative_to(REPO)),'source_sha256':sha(src),'body':body,'sides':sides,
  'chest_bounds_u':[lo.tolist(),hi.tolist()],'body_except_two_bust_cubes_preserved':True}

def save_case(body,edge,a,b,ident,series):
 m,meta=trial(body,edge,a,b,ident)
 p=HERE/'models'/f'{ident}.bbmodel';dump(p,m)
 return {'id':ident,'series':series,'path':str(p.relative_to(REPO)),'sha256':sha(p),**meta}

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--stage',choices=['pair','matrix','transfer'],default='pair');args=parser.parse_args()
 plan=[('standard',2.8,8.,65.,'D-standard','orientation'),('standard',2.8,8.,-65.,'U-standard','orientation')]
 if args.stage in ['matrix','transfer']:
  plan += [( 'standard',edge,8.,b,f'{prefix}-{size}','size') for prefix,b in [('D',65.),('U',-65.)] for size,edge in [('small',2.4),('large',3.2)]]
  plan += [('standard',2.8,a,65.,f'D-opening-{a:02d}','opening') for a in [4,12]]
 if args.stage=='transfer':
  plan += [(body,3.2,8.,b,f'{body}-{prefix}-large','back-transfer') for body in ['thin','lean'] for prefix,b in [('D',65.),('U',-65.)]]
 cases=[save_case(*row) for row in plan]
 obj={'edition':EDITION,'base_commit':BASE,'stage':args.stage,
  'coordinate_system':'+Y up, -Z front; 1 block = 1 m = 16 u',
  'status':'review only, no formal adoption','constants':{'outboard_u':OUTBOARD,'root_depth_ratio':ROOT_DEPTH_RATIO,'back_margin_u':BACK_MARGIN,'top_margin_u':TOP_MARGIN},
  'cases':cases,'source_register':{k:{'path':str(p.relative_to(REPO)),'sha256':sha(p)} for k,p in SOURCES.items()}}
 dump(HERE/'data/cases.json',obj)
 print(json.dumps({'stage':args.stage,'case_count':len(cases)},ensure_ascii=False))

if __name__=='__main__':main()
