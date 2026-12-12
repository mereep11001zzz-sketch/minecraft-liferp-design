#!/usr/bin/env python3
"""Exact opaque cuboid rendering from saved BBModel geometry; no image edits."""
import argparse, hashlib, importlib.util, json, os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
SOURCE=HERE.parent/'v04/tools/render_analytic.py'
spec=importlib.util.spec_from_file_location('exact_cubes',SOURCE)
renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)
SELECTED=['neck','chest','abdomen','pelvis','breast_R','breast_L']
VIEWS=[('front',[0,0,-1]),('side',[1,0,0]),('under',[.70,-.50,-1]),('back',[0,0,1])]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def task(arg):
 case,resolution,ss,view_names=arg
 p=REPO/case['path'];m=json.loads(p.read_text());before=sha(p)
 selected=case.get('selected_names',SELECTED)
 cubes=renderer.cubes_for(m,selected)
 out=HERE/'renders';out.mkdir(parents=True,exist_ok=True)
 record={'id':case['id'],'path':case['path'],'sha256':before,'views':{}}
 for name,direction in VIEWS:
  if name not in view_names:continue
  view={'name':name,'direction':direction,'center':[0.,18.2,-.4], 'span':10.8,
    'width':resolution,'height':resolution,'selected_names':selected}
  path=out/f'{case["id"]}__{name}.png'
  cache=path.with_suffix('.json')
  inputs={'model':before,'script':sha(SOURCE),'view':view,'ss':ss}
  if cache.exists() and path.exists():
   saved=json.loads(cache.read_text())
   if saved.get('inputs')==inputs and saved.get('render',{}).get('image_sha256')==sha(path):
    record['views'][name]=saved['render'];continue
  result=renderer.render(cubes,view,path,ss)
  record['views'][name]=result
  cache.write_text(json.dumps({'inputs':inputs,'render':result},ensure_ascii=False,indent=2)+'\n')
 assert sha(p)==before
 (out/f'{case["id"]}__record.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
 return record

def main():
 p=argparse.ArgumentParser();p.add_argument('--resolution',type=int,default=720);p.add_argument('--supersample',type=int,default=2)
 p.add_argument('--workers',type=int,default=3);p.add_argument('--ids',default='');p.add_argument('--views',default='front,side,under')
 p.add_argument('--diagnostic',action='store_true')
 a=p.parse_args();cases=json.loads((HERE/'data/cases.json').read_text())['cases']
 if a.ids:cases=[c for c in cases if c['id'] in a.ids.split(',')]
 if a.diagnostic:
  diagnostics=[]
  for c in cases:
   for state,hidden in [('bust-hidden',['breast_R','breast_L']),('chest-hidden',['chest'])]:
    diagnostics.append({**c,'id':c['id']+'__'+state,'selected_names':[n for n in SELECTED if n not in hidden]})
  cases=diagnostics
 tasks=[(c,a.resolution,a.supersample,a.views.split(',')) for c in cases]
 with ProcessPoolExecutor(max_workers=a.workers) as pool:
  records=[]
  for r in pool.map(task,tasks):
   records.append(r);print(json.dumps({'id':r['id'],'views':list(r['views'])}),flush=True)
 data={'source_renderer':str(SOURCE.relative_to(REPO)),'source_renderer_sha256':sha(SOURCE),
  'unchanged_source_cuboids':True,'material':renderer.CLAY_LINEAR.tolist(),'ambient':renderer.AMBIENT,
  'lights':renderer.LIGHTS,'models':records,'settings':{'resolution':a.resolution,'supersample':a.supersample}}
 (HERE/'data'/('diagnostic-render-manifest.json' if a.diagnostic else 'render-manifest.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':main()
