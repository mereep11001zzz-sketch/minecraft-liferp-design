#!/usr/bin/env python3
"""Identical orthographic views of saved two-cube studies. Exact source solids."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse,copy,hashlib,importlib.util,json,os,shutil
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
RENDERER=HERE.parent/'v04/tools/render_analytic.py'
spec=importlib.util.spec_from_file_location('exact_cube_render',RENDERER)
exact=importlib.util.module_from_spec(spec);spec.loader.exec_module(exact)
NAMES=['neck','chest','abdomen','pelvis','breast_R','breast_L']
VIEWS={'front':[0,0,-1],'side':[1,0,0],'under':[.70,-.50,-1],
       'low_under':[.25,-1.7,-1],'back':[0,0,1]}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def work(task):
    case,v,res,ss=task;path=REPO/case['path'];before=sha(path)
    out=HERE/'renders'/f'{case["id"]}__{v}.png';out.parent.mkdir(parents=True,exist_ok=True)
    view={'name':v,'direction':VIEWS[v],'center':[0,18.7,-.55], 'span':10.8,
          'width':res,'height':res,'selected_names':NAMES}
    inputs={'model_sha256':before,'renderer_sha256':sha(RENDERER),'view':view,'supersample':ss}
    record_path=out.with_suffix('.json')
    if record_path.exists() and out.exists():
        rec=json.loads(record_path.read_text())
        if rec['inputs']==inputs and rec['render']['image_sha256']==sha(out):return rec
    if case['id']=='D-standard-v08':
        prior=HERE.parent/'v08'
        previous=json.loads((prior/'data/render-manifest.json').read_text())
        record=next(r for r in previous['records'] if r['id']=='D-standard-v06' and r['render']['name']==v)
        assert record['inputs']==inputs, 'Before image must use identical model/camera/material renderer.'
        source=prior/'renders'/record['render']['image']
        assert sha(source)==record['render']['image_sha256']
        shutil.copyfile(source,out)
        result=copy.deepcopy(record['render']);result['image']=out.name
        result['reused_from']=str(source.relative_to(REPO))
        result['reused_from_commit']='122a2436ec67d28d0c319654ed5c22a63f243fc9'
    else:
        result=exact.render(exact.cubes_for(json.loads(path.read_text()),NAMES),view,out,ss)
    assert sha(path)==before
    rec={'id':case['id'],'model_path':case['path'],'inputs':inputs,'render':result}
    record_path.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'id':case['id'],'view':v,'seconds':result['render_seconds']}),flush=True)
    return rec
def main():
    p=argparse.ArgumentParser();p.add_argument('--resolution',type=int,default=800);p.add_argument('--supersample',type=int,default=2)
    p.add_argument('--workers',type=int,default=3);p.add_argument('--ids',default='');a=p.parse_args()
    cases=json.loads((HERE/'data/cases.json').read_text())['cases']
    if a.ids:cases=[c for c in cases if c['id'] in a.ids.split(',')]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        records=list(pool.map(work,[(c,v,a.resolution,a.supersample) for c in cases for v in VIEWS]))
    path=HERE/'data/render-manifest.json'
    old=json.loads(path.read_text()).get('records',[]) if path.exists() else []
    bykey={(r['id'],r['render']['name']):r for r in old+records}
    path.write_text(json.dumps({'renderer':str(RENDERER.relative_to(REPO)),
        'renderer_sha256':sha(RENDERER),'display_parts':NAMES,'light_rig':exact.LIGHTS,
        'ambient':exact.AMBIENT,'material':exact.CLAY_LINEAR.tolist(),
        'no_geometry_edit_or_image_retouch':True,'records':list(bykey.values())},ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
