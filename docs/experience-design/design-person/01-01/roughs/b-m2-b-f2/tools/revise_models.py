"""Apply the v02 review trial to the archived v01 .bbmodel files.

Only pelvis dimensions, abdomen length, elbow position and resulting upper-body
translation change. The v01 bytes and all six leg elements remain untouched.
No rig, animation, mesh bevel or texture painting is introduced.
"""
from pathlib import Path
import copy
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[1]

def clean(v):
    return [round(float(x), 9) for x in v]

def add(a,b):
    return [a[i]+b[i] for i in range(3)]

def sub(a,b):
    return [a[i]-b[i] for i in range(3)]

def length(v):
    return math.sqrt(sum(x*x for x in v))

def move(element, delta):
    for k in ('from','to','origin'):
        element[k]=clean(add(element[k],delta))

def dimensions(e):
    return clean(sub(e['to'],e['from']))

def metrics(d):
    e={v['name']:v for v in d['elements']}
    arms={}
    for side in ('R','L'):
        s=e[f'arm_{side}_upper']['origin']
        elbow=e[f'arm_{side}_lower']['origin']
        w=e[f'hand_{side}_palm']['origin']
        upper=length(sub(elbow,s)); lower=length(sub(w,elbow))
        arms[side]={'shoulder':s,'elbow':elbow,'wrist':w,
                    'upper':upper,'forearm':lower,'total':upper+lower,
                    'upper_fraction':upper/(upper+lower),
                    'upper_box_height':dimensions(e[f'arm_{side}_upper'])[1]}
    return {'cube_count':len(e),'height':e['head']['to'][1],
            'head':dimensions(e['head']),'chest':dimensions(e['chest']),
            'abdomen':dimensions(e['abdomen']),'pelvis':dimensions(e['pelvis']),
            'arms':arms,
            'fingers':{side:{name:dimensions(e[f'hand_{side}_{name}'])[1] for name in ['index','middle','ring','little','thumb']} for side in ['R','L']},
            'breasts':[{k:be[k] for k in ['name','from','to','origin','rotation']} for be in e.values() if be['name'].startswith('breast_')]}

def revise(code):
    src=ROOT/'v01/models'/f'LifeRP_{code}_plain_base.bbmodel'
    original=json.loads(src.read_text())
    new=copy.deepcopy(original)
    new['name']=f'LifeRP_{code}_plain_base_v02'
    new['model_identifier']=original['model_identifier']+'_v02'
    before={e['name']:e for e in original['elements']}
    after={e['name']:e for e in new['elements']}
    old_pelvis=dimensions(before['pelvis'])[0]
    new_pelvis=round(old_pelvis-.8,9)
    abdomen_extension=1.6
    dy=abdomen_extension+(new_pelvis-old_pelvis)
    assert abs(dy-.8)<1e-8

    pelvis=after['pelvis']
    bottom=pelvis['from'][1]
    pelvis['from']=[-new_pelvis/2,bottom,-new_pelvis/2]
    pelvis['to']=[new_pelvis/2,bottom+new_pelvis,new_pelvis/2]
    pelvis['origin']=[0,bottom+new_pelvis/2,0]
    abdomen=after['abdomen']
    abdomen['from'][1]=bottom+new_pelvis
    abdomen['to'][1]=before['abdomen']['to'][1]+dy
    abdomen['origin']=clean([(abdomen['from'][i]+abdomen['to'][i])/2 for i in range(3)])

    for name,e in after.items():
        if name in ('head','neck','chest') or name.startswith(('breast_','arm_','hand_')):
            move(e,[0,dy,0])

    for side in ('R','L'):
        old_upper=before[f'arm_{side}_upper']
        old_lower=before[f'arm_{side}_lower']
        old_palm=before[f'hand_{side}_palm']
        s=old_upper['origin']; elbow=old_lower['origin']; w=old_palm['origin']
        old_a=length(sub(elbow,s)); old_b=length(sub(w,elbow)); total=old_a+old_b
        a=total*.55; b=total*.45
        direction=[v/length(sub(w,s)) for v in sub(w,s)]
        ns=add(s,[0,dy,0])
        ne=add(ns,[v*a for v in direction])
        upper=after[f'arm_{side}_upper']; lower=after[f'arm_{side}_lower']
        # Keep the 0.3 unit shoulder cap above the pivot and both arm thicknesses.
        upper['from']=clean(add(ns,[old_upper['from'][0]-s[0],-a,old_upper['from'][2]-s[2]]))
        upper['to']=clean(add(ns,sub(old_upper['to'],s)))
        upper['origin']=clean(ns)
        lower['from']=clean(add(ne,[old_lower['from'][0]-elbow[0],-b,old_lower['from'][2]-elbow[2]]))
        lower['to']=clean(add(ne,[old_lower['to'][0]-elbow[0],0,old_lower['to'][2]-elbow[2]]))
        lower['origin']=clean(ne)

    for e in new['elements']:
        for k in ('from','to','origin','rotation'):
            e[k]=clean(e[k])
    # Explicit no-shortening guard: complete leg elements, not just their lengths.
    assert all(before[n]==after[n] for n in before if n.startswith('leg_'))
    assert original['textures']==new['textures']
    dst=ROOT/'v02/models'/f'LifeRP_{code}_plain_base_v02.bbmodel'
    dst.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n')
    reopened=json.loads(dst.read_text())
    return {'code':code,'before_path':src.relative_to(ROOT).as_posix(),
            'after_path':dst.relative_to(ROOT).as_posix(),
            'before_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
            'after_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),
            'before':metrics(original),'after':metrics(reopened),
            'abdomen_extension':1.6,'pelvis_edge_change':-.8,'upper_body_translation':[0,.8,0],
            'leg_elements_identical':True,'hand_shape_and_relative_pivots_preserved':True}

if __name__=='__main__':
    output={'edition':'B-base v02','status':'pre-adoption rough; review pending',
            'units_per_metre':16,'ratio_note':'55:45 is a user-requested comparison trial, not a video measurement',
            'arm_measurement':'distance shoulder pivot to elbow; elbow to wrist; hand excluded',
            'models':[revise('B-M2'),revise('B-F2')]}
    (ROOT/'v02/metrics.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
    for x in output['models']:
        print(x['code'],x['before']['height'],'->',x['after']['height'],x['after']['arms']['R'])
