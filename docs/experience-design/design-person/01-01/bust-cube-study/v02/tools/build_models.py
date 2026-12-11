#!/usr/bin/env python3
"""Exact, reversible cube/pivot study. Never writes a saved source edition.

Phase 1 creates ONLY the preserved-shape pivot specimen. Further diagnostic
specimens are explicitly enumerated in data/case-plan.json after that checkpoint.
Rz @ Ry @ Rx, units u; +Y up, -Z front. No group transforms are ignored.
"""
from __future__ import annotations
import argparse, copy, hashlib, itertools, json, math
from pathlib import Path
import numpy as np

STUDY=Path(__file__).resolve().parents[1]
P01=STUDY.parent.parent
REPO=next(p for p in STUDY.parents if (p/'.git').exists())
V01=P01/'bust-cube-study/v01/models/F-small-cube__measurement.bbmodel'
EDITION='P01-01-BUST-PIVOT-v02'

def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def rot(angles):
    x,y,z=map(math.radians,angles)
    rx=np.array([[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]])
    ry=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]])
    rz=np.array([[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]])
    return rz@ry@rx
def vertices(e):
    a,b=np.array(e['from']),np.array(e['to']); o=np.array(e['origin'])
    v=np.array(list(itertools.product(*zip(a,b))))
    return (v-o)@rot(e.get('rotation',[0,0,0])).T+o
def shift(e,delta,pivot=True):
    for key in ['from','to']+(['origin'] if pivot else []):
        e[key]=(np.array(e[key])+delta).tolist()
def elements(m): return {e['name']:e for e in m['elements']}
def repivot(e,p):
    o=np.array(e['origin']);p=np.array(p);r=rot(e['rotation'])
    correction=p-o+r.T@(o-p)
    before=vertices(e)
    for k in ['from','to']: e[k]=(np.array(e[k])+correction).tolist()
    e['origin']=p.tolist()
    return {'local_coordinate_correction_u':correction.tolist(),
            'max_world_vertex_displacement_u':float(np.abs(before-vertices(e)).max())}
def inside(point,e):
    point=np.array(point);o=np.array(e['origin'])
    local=(point-o)@rot(e.get('rotation',[0,0,0]))+o
    return bool(np.all(local>=np.array(e['from'])-1e-8) and np.all(local<=np.array(e['to'])+1e-8))
def metrics(e,chest):
    v=vertices(e);lo=v.min(axis=0);hi=v.max(axis=0)
    # A pitched local-X ridge stays horizontal after world-Y yaw. With yaw,
    # only one end is the global minimum Z: distinguish edge from point.
    a,b=np.array(e['from']),np.array(e['to']);o=np.array(e['origin']);r=rot(e['rotation'])
    front_edges=[]
    for y,z in itertools.product([a[1],b[1]],[a[2],b[2]]):
        q=np.array([[a[0],y,z],[b[0],y,z]])
        w=(q-o)@r.T+o;front_edges.append(w)
    edge=min(front_edges,key=lambda w:w[:,2].mean())
    cmn=np.array(chest['from']);cmx=np.array(chest['to'])
    p=np.array(e['origin'])
    margins={'left_u':float(lo[0]-cmn[0]),'right_u':float(cmx[0]-hi[0]),
             'bottom_u':float(lo[1]-cmn[1]),'top_u':float(cmx[1]-hi[1]),
             'back_u':float(cmx[2]-hi[2])}
    # This deliberately strict gate requires every hidden corner inside the
    # lateral/vertical/back chest slab. It forbids a dangling rim/side escape.
    checks={'equal_cube_sides':bool(np.max((b-a))-np.min(b-a)<1e-8),
            'horizontal_front_edge':bool(abs(edge[1,1]-edge[0,1])<1e-8),
            'pivot_inside_chest':inside(p,chest), 'pivot_inside_cube':inside(p,e),
            'all_nonfront_bounds_in_chest':bool(min(margins.values())>=-1e-8),
            'positive_front_projection':bool(cmn[2]-lo[2]>0),
            'cube_intersects_chest':bool(lo[2]<cmn[2]<hi[2])}
    return {'from_u':e['from'],'to_u':e['to'],'pivot_u':e['origin'],
            'rotation_degrees':e['rotation'],'size_u':(b-a).tolist(),
            'world_vertices_u':v.tolist(),'world_min_u':lo.tolist(),'world_max_u':hi.tolist(),
            'projection_u':float(cmn[2]-lo[2]),
            'front_edge_endpoints_u':edge.tolist(),'front_edge_height_difference_u':float(edge[1,1]-edge[0,1]),
            'front_edge_z_difference_u':float(edge[1,2]-edge[0,2]),
            'front_edge_height_u':float(edge[:,1].mean()),'chest_clearances':margins,
            'checks':checks,'geometry_pass':all(checks.values())}
def create_case(case):
    v01=read(V01); body=case.get('body','standard')
    source=P01/('body-r5/models/'+{'standard':'F-bust-small','lean':'F-lean-bust-small','thin':'F-thin-bust-small','thinlean':'F-thinlean-edge-zero'}[body]+'__measurement.bbmodel')
    model=copy.deepcopy(read(source));src=read(source);src_e=elements(src);seed=elements(v01)
    chest=src_e['chest'];base_chest=elements(v01)['chest']
    placement_z=chest['from'][2]-base_chest['from'][2]
    records={};repivots={}
    for side,sig in [('R',1),('L',-1)]:
        name='breast_'+side; e=copy.deepcopy(seed[name])
        e['uuid']=src_e[name]['uuid']
        repivots[name]=repivot(e,[sig*1.4,case.get('pivot_y',20.20),case.get('pivot_z',-1.35)])
        pars={**case,**case.get('sides',{}).get(side,{})}
        angle=pars.get('pitch',-15.0);yaw=-sig*pars.get('yaw',0.)
        dx=sig*pars.get('spacing_delta',0.)
        shift(e,np.array([dx,0,placement_z]))
        e['rotation']=[angle,yaw,0.]
        raw=metrics(e,chest)
        target=pars.get('projection',.64)
        # Translate BOTH the pivot and the already rotated cube along world Z.
        # No Y translation is performed. Source attachment stays in the cube.
        dz=raw['projection_u']-target if pars.get('equal_projection',True) else 0.
        shift(e,np.array([0,0,dz]))
        record=metrics(e,chest)
        record.update({'uncompensated_projection_u':raw['projection_u'],
                       'world_z_compensation_u':dz,'world_y_translation_u':0.,
                       'world_x_translation_u':dx,'thorax_registration_z_u':placement_z})
        for i,old in enumerate(model['elements']):
            if old['name']==name:model['elements'][i]=e
        records[name]=record
    changed=[a['name'] for a,b in zip(src['elements'],model['elements']) if a!=b]
    assert changed==['breast_R','breast_L'],changed
    assert model['textures']==src['textures'] and model['outliner']==src['outliner']
    assert not model.get('groups') and len(model['elements'])==29
    model['name']='LifeRP '+EDITION+' '+case['id']+' measurement'
    model['model_identifier']='liferp_bust_pivot_v02_'+case['id']
    output=STUDY/'models'/('F-'+case['id']+'__measurement.bbmodel')
    save(output,model)
    return {**case,'source_path':str(source.relative_to(REPO)),'source_sha256':sha(source),
            'model_path':str(output.relative_to(REPO)),'model_sha256':sha(output),
            'repivot':repivots,'breasts':records,'changed_elements':changed,
            'non_breast_elements_unchanged':True,'all_29_elements_are_cubes':True,
            'geometry_pass':all(r['geometry_pass'] for r in records.values())}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--phase',choices=['pivot','diagnostics'],default='pivot');ap.add_argument('--ids',nargs='*');args=ap.parse_args()
    if args.phase=='pivot':
        cases=[{'id':'pivot-preserved','label_ja':'基準・支点だけ移設','body':'standard','pitch':-15.,'projection':.64,'role':'保存済みv01と同じ輪郭。見た目判定の合格案ではない。'}]
        out='pivot-checkpoint.json'
    else: cases=read(STUDY/'data/case-plan.json')['cases'];out='case-metrics.json'
    selected=[c for c in cases if not args.ids or c['id'] in args.ids]
    results=[create_case(c) for c in selected]
    if args.ids and (STUDY/'data'/out).exists():
        previous=read(STUDY/'data'/out)['cases'];newids={r['id'] for r in results}
        results=[r for r in previous if r['id'] not in newids]+results
    save(STUDY/'data'/out,{'edition':EDITION,'stage':args.phase,'world_transform':'Rz @ Ry @ Rx; +Y up, -Z front; 16u=1m',
                        'source_commit':'744a28c4ea47c4e8d810d9d87fa2bb280452db1f','seed_sha256':sha(V01),'cases':results})
    print(json.dumps({'stage':args.phase,'models':len(results),'geometry_pass':[r['id'] for r in results if r['geometry_pass']]},ensure_ascii=False))
if __name__=='__main__':main()
