#!/usr/bin/env python3
"""Place two rigid cubes from one named source corner, without fitting inputs.

All non-bust source elements remain byte-for-byte equal as JSON values.
The standard file itself is copied byte-for-byte from v06 D-standard.
Any compensation is explicit in plan.json; this program does not clamp values.
"""
from pathlib import Path
import argparse, copy, hashlib, itertools, json, math
import numpy as np

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
SOURCE = HERE.parent / 'v06/models/D-standard.bbmodel'
EXPECTED_SOURCE = 'e7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
def rotation(a, b, sign):
    a, b = math.radians(-sign*a), math.radians(-b)
    return np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]) @ np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]])
def source_anchor(original):
    e = next(e for e in original['elements'] if e['name'] == 'breast_R')
    p = np.array(e['origin']); q = np.array([e['from'][0], e['to'][1], e['to'][2]])
    return p + rotation(8,65,1) @ (q-p)
def make(original, item, anchor):
    model = copy.deepcopy(original)
    S, a, b = [float(item[k]) for k in ('edge_u','yaw_deg','pitch_deg')]
    A = anchor + np.array(item['anchor_delta_u'])
    side_records = {}
    for e in model['elements']:
        if e['name'] not in ['breast_R','breast_L']: continue
        sign = 1 if e['name']=='breast_R' else -1
        p = A * [sign,1,1]
        lo = p + ([0,-S,-S] if sign==1 else [-S,-S,-S])
        hi = p + ([S,0,0] if sign==1 else [0,0,0])
        e['from'], e['to'], e['origin'] = lo.tolist(),hi.tolist(),p.tolist()
        e['rotation'] = [-b,-sign*a,0.]
        e['rescale'], e['inflate'], e['stretch'], e['type'] = False,0,[1,1,1],'cube'
        r = rotation(a,b,sign)
        vv = np.array([p+r@(np.array(v)-p) for v in itertools.product(*zip(lo,hi))])
        side_records[e['name']] = {'anchor_u':p.tolist(),'outer_end_u':(p+r@np.array([sign*S,0,0])).tolist(),
            'world_center_u':vv.mean(0).tolist(),'north_normal':(-r[:,2]).tolist(),
            'anchor_saved_as_origin':True}
    if item.get('byte_identical_source'):
        # Equivalent anchor representation is verified, but the original bytes win.
        for e, o in zip(model['elements'],original['elements']):
            if e['name'] not in ['breast_R','breast_L']: continue
            p=np.array(o['origin']); rr=rotation(a,b,1 if e['name']=='breast_R' else -1)
            vv=np.array([p+rr@(np.array(v)-p) for v in itertools.product(*zip(o['from'],o['to']))])
            pp=np.array(e['origin'])
            ww=np.array([pp+rr@(np.array(v)-pp) for v in itertools.product(*zip(e['from'],e['to']))])
            assert np.allclose(vv,ww,atol=1e-10,rtol=0)
        model=copy.deepcopy(original)
        for v in side_records.values():v['anchor_saved_as_origin']=False
    else:
        model['name']='LifeRP v08 '+item['id']+' / comparison only'
        model['model_identifier']='liferp_bust_anchor_v08_'+item['id'].replace('-','_')
    assert len(model['elements'])==len(original['elements'])==29
    for e,o in zip(model['elements'],original['elements']):
        if e['name'] not in ['breast_R','breast_L']: assert e==o
    return model,side_records
def main():
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['initial','complete'],default='initial');args=p.parse_args()
    assert sha(SOURCE)==EXPECTED_SOURCE
    original=json.loads(SOURCE.read_text());anchor=source_anchor(original)
    plan=json.loads((HERE/'data/plan.json').read_text())
    if args.stage=='complete':
        gate=json.loads((HERE/'data/initial-stage-review.json').read_text())
        assert gate['proceed_to_remaining_examples'] is True
    records=[]
    for item in plan['cases']:
        if args.stage=='initial' and item['stage']!='initial':continue
        model,sides=make(original,item,anchor)
        folder='rejected' if item.get('diagnostic_failure') else 'models'
        path=HERE/folder/(item['id']+'.bbmodel')
        if item.get('byte_identical_source'):
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(SOURCE.read_bytes())
        else: dump(path,model)
        records.append({**item,'path':str(path.relative_to(REPO)),'sha256':sha(path),'sides':sides})
    dump(HERE/'data/cases.json',{'edition':'P01-01-BUST-ANCHOR-v08','stage':args.stage,
       'source_commit':'02c1a698b8fe58d67ee79fdfc08a5811d5a0f416',
       'continuation_commit':'c6eb61d0e71bc047fe9f49db1ccd5a4564ae36d7',
       'source_path':str(SOURCE.relative_to(REPO)),'source_sha256':sha(SOURCE),
       'coordinate_system':'+Y up, -Z front; 1 block = 1 m = 16 u',
       'anchor_definition':'inboard end of local up-south edge; right from.x/to.y/to.z, left to.x/to.y/to.z',
       'source_right_anchor_u':anchor.tolist(),'no_implicit_correction':True,
       'scope':'comparison design only; no formal adoption, no MOD implementation, no 01-02',
       'cases':records})
    print(json.dumps({'stage':args.stage,'models':len(records),'source_anchor':anchor.tolist()}))
if __name__=='__main__':main()
