#!/usr/bin/env python3
"""Render saved v07/v06 originals with one identical exact-cuboid light rig."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse,hashlib,importlib.util,json,math,os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
RENDERER=HERE.parent/'v04/tools/render_analytic.py'
s=importlib.util.spec_from_file_location('exact',RENDERER);exact=importlib.util.module_from_spec(s);s.loader.exec_module(exact)
NAMES=['neck','chest','abdomen','pelvis','breast_R','breast_L']
MODELS={'D-before':HERE/'references/D-standard-v06.bbmodel','D-after':HERE/'models/D-standard.bbmodel',
        'U-reference':HERE/'references/U-standard-v06.bbmodel'}
VIEWS={'front':[0.,0.,-1.],'side':[1.,0.,0.],
       'oblique_under':[.25,-1.7,-1.],
       'tip_under':[0.,-math.sin(math.radians(65)),-math.cos(math.radians(65))],
       'back':[0.,0.,1.]}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def work(job):
    ident,viewname,res,ss=job;p=MODELS[ident];oldhash=sha(p);m=json.loads(p.read_text())
    out=HERE/'renders'/f'{ident}__{viewname}.png';out.parent.mkdir(exist_ok=True)
    view={'name':viewname,'direction':VIEWS[viewname],'center':[0.,18.7,-.55],
          'span':10.8,'width':res,'height':res,'selected_names':NAMES}
    inputs={'model_sha256':oldhash,'renderer_sha256':sha(RENDERER),'view':view,'supersample':ss}
    cache=out.with_suffix('.json')
    if cache.exists() and out.exists():
        rec=json.loads(cache.read_text())
        if rec['inputs']==inputs and rec['render']['image_sha256']==sha(out):return rec
    result=exact.render(exact.cubes_for(m,NAMES),view,out,ss)
    assert sha(p)==oldhash
    rec={'id':ident,'model':str(p.relative_to(REPO)),'inputs':inputs,'render':result}
    cache.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'id':ident,'view':viewname,'seconds':result['render_seconds']}),flush=True)
    return rec
def main():
    p=argparse.ArgumentParser();p.add_argument('--resolution',type=int,default=800)
    p.add_argument('--supersample',type=int,default=2);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    jobs=[(i,v,a.resolution,a.supersample) for i in MODELS for v in VIEWS]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:records=list(pool.map(work,jobs))
    obj={'renderer':str(RENDERER.relative_to(REPO)),'renderer_sha256':sha(RENDERER),
         'unchanged_six_face_source_solids':True,'display_parts':NAMES,'light_rig':exact.LIGHTS,
         'ambient':exact.AMBIENT,'uniform_material':exact.CLAY_LINEAR.tolist(),
         'no_mesh_edit_no_outline_no_image_retouch':True,'records':records}
    (HERE/'data/render-manifest.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
