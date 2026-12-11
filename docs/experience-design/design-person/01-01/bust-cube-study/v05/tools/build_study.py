#!/usr/bin/env python3
"""One un-clamped placement law; immutable source bodies, review models only."""
from pathlib import Path
import copy, hashlib, json, math
import numpy as np

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
ROOT=HERE.parents[1]
EDITION='P01-01-BUST-DEFORMATION-v05'
BASE_COMMIT='f037350fad0d687cdefddcbc3e91003799f75673'
S=2.8
NARROWING=.4
SOURCE_FILES={
 'standard': ROOT/'bust-cube-study/v03/models/F-attachment-candidate__measurement.bbmodel',
 'lean': ROOT/'body-r5/models/F-lean-bust-small__measurement.bbmodel',
 'thin': ROOT/'body-r5/models/F-thin-bust-small__measurement.bbmodel',
}

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

def rotation(a,b,side=1):
    """a=outward azimuth, b=downward elevation, degrees; no implicit coupling."""
    x,y=math.radians(-b),math.radians(-side*a)
    rx=np.array([[1.,0.,0.],[0.,math.cos(x),-math.sin(x)],[0.,math.sin(x),math.cos(x)]])
    ry=np.array([[math.cos(y),0.,math.sin(y)],[0.,1.,0.],[-math.sin(y),0.,math.cos(y)]])
    return ry@rx

def centered_z_interval(c,r):
    # World line (cx,cy,z). The local coordinate is R.T @ (0,0,z-cz).
    limits=[S/(2*abs(t)) for t in r[2,:] if abs(t)>1e-14]
    half=min(limits)
    return c[2]-half,c[2]+half

def trial(body,projection,spacing,outward,downward,ident='probe'):
    """Return a full original body with only chest width and two cubes changed.

    No nearest-valid solve, clipping or automatic orientation changes. Even an
    invalid input has its requested p/D/a/b saved and is flagged separately.
    """
    src=SOURCE_FILES[body];m=copy.deepcopy(json.loads(src.read_text()))
    canonical={e['name']:e for e in json.loads(SOURCE_FILES['standard'].read_text())['elements']}
    chest=next(e for e in m['elements'] if e['name']=='chest')
    chest['from'][0]+=NARROWING/2
    chest['to'][0]-=NARROWING/2
    zf,zb=chest['from'][2],chest['to'][2]
    yc=(chest['from'][1]+chest['to'][1])/2
    inputs={'projection_u':float(projection),'center_spacing_u':float(spacing),
            'outward_deg':float(outward),'downward_deg':float(downward)}
    sides={}
    for e in m['elements']:
        if e['name'] not in ('breast_R','breast_L'):continue
        side=1 if e['name']=='breast_R' else -1
        r=rotation(outward,downward,side)
        hz=S/2*sum(abs(r[2,:]))
        c=np.array([side*spacing/2,yc,zf-projection+hz])
        cube_low,cube_high=centered_z_interval(c,r)
        low,high=max(zf,cube_low),min(zb,cube_high)
        # Algebraic midpoint still exists for an invalid empty interval. It is
        # kept for diagnosis; never substitute an alternate placement or cube.
        p=np.array([c[0],yc,(low+high)/2])
        local_center=p+r.T@(c-p)
        e['type']='cube'
        e['from']=(local_center-S/2).tolist()
        e['to']=(local_center+S/2).tolist()
        e['origin']=p.tolist()
        e['rotation']=[-float(downward),-side*float(outward),0.]
        # R5 Lean/thin source breasts were meshes. The new rule always uses
        # the same canonical SIX cube faces; it never reuses a mesh face set.
        e['faces']=copy.deepcopy(canonical[e['name']]['faces'])
        for k in ('vertices','uv_offset','box_uv','inflate','stretch'):
            if k in e and k in ('vertices','uv_offset'):del e[k]
        e['inflate']=0
        root_ok=bool(high>low and chest['from'][0]<c[0]<chest['to'][0])
        sides[e['name']]={'world_center_u':c.tolist(),'root_u':p.tolist(),
             'root_centerline_overlap_u':[low,high],'root_valid':root_ok,
             'normal':(r@np.array([0.,0.,-1.])).tolist()}
    m['name']=f'LifeRP {EDITION} {ident} / comparison only'
    m['model_identifier']='liferp_bust_deformation_v05_'+ident
    return m,{'input':inputs,'sides':sides,'cube_edge_u':S,
              'chest_width_narrowing_u':NARROWING,'source':str(src.relative_to(REPO)),
              'source_sha256':sha(src),'chest_bounds_u':[chest['from'],chest['to']]}

def save_case(body,p,d,a,b,ident,series,purpose='standard-comparison'):
    m,meta=trial(body,p,d,a,b,ident)
    path=HERE/'models'/f'{ident}.bbmodel';write(path,m)
    return {'id':ident,'body':body,'series':series,'purpose':purpose,
            'path':str(path.relative_to(REPO)),'sha256':sha(path),**meta}

def main():
    cases=[]
    sizes=[.32,.48,.64,.96,1.28]
    for series,a,b,d in [('outward',8.,0.,3.2),('downward',0.,15.,3.2)]:
        for i,p in enumerate(sizes,1):
            cases.append(save_case('standard',p,d,a,b,f'{series}-{i:02d}',series))
    for pi,p in enumerate([.32,.64,.96],1):
        series=f'mixed-{pi}'
        for di,d in enumerate([2.4,2.6,2.7,2.8,3.2],1):
            cases.append(save_case('standard',p,d,8.,15.,f'{series}-{di:02d}',series))
    # Continuous orientation input verification: these are numerical probes,
    # not further editable body variants. The same law receives every value.
    probes=[]
    for p in sizes:
        for a,b in [(8.,0.),(0.,15.),(8.,15.)]:
            _,r=trial('standard',p,3.2,a,b)
            probes.append(r['input'])
    obj={'edition':EDITION,'base_commit':BASE_COMMIT,
         'coordinate_system':'+Y up, -Z front; 1 block = 1 m = 16 u',
         'status':'comparison only; no formal adoption',
         'cube_edge_u':S,'chest_width_narrowing_u':NARROWING,
         'size_points_are_not_defaults_or_limits':sizes,
         'cases':cases,'input_independence_probes':probes,
         'source_register':{k:{'path':str(v.relative_to(REPO)),'sha256':sha(v)} for k,v in SOURCE_FILES.items()}}
    write(HERE/'data/cases.json',obj)
    print(json.dumps({'cases':len(cases),'path':str(HERE/'data/cases.json')}))

if __name__=='__main__':main()
