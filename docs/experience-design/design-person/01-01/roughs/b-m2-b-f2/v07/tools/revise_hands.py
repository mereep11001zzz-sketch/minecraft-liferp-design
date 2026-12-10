"""Build v07 hand-only static comparison models from the immutable v06 files.

Run with Python 3, numpy and scipy. All rotations use Rz @ Ry @ Rx.
No mesh primitives, joints, groups or animations are added.
"""
from pathlib import Path
from copy import deepcopy
import hashlib
import json
import warnings
import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'v07'
SOURCE_COMMIT = '234c8776ef31e0df3b2d117d066f7d119993c57f'
FINGERS = ('index', 'middle', 'ring', 'little')
OPEN_FAN = (10, 3, -3, -10)
RELAX_FAN = (3, 1, -1, -3)
RELAX_CURL = (15, 20, 23, 26)
PARAMS = {
    'B-M2': dict(wrist_x=11.9, wrist_y=21.6, palm_length=2.1,
                 palm_width=2.10, palm_depth=1.0, finger_length=1.4,
                 thumb_proximal_offset=.35, thumb_embed=.15),
    'B-F2': dict(wrist_x=11.0, wrist_y=20.7, palm_length=2.0,
                 palm_width=1.95, palm_depth=.9, finger_length=1.3,
                 thumb_proximal_offset=.33, thumb_embed=.14),
}

def clean(v):
    return [0.0 if abs(float(x)) < 1e-10 else round(float(x), 10) for x in v]

def rotation(e):
    return Rotation.from_euler('xyz', e.get('rotation', [0, 0, 0]), degrees=True).as_matrix()

def configure_hand(model, code, relaxed=False):
    p = PARAMS[code]
    es = {e['name']: e for e in model['elements']}
    for side, s in [('R', 1), ('L', -1)]:
        wx, wy = p['wrist_x']*s, p['wrist_y']
        end = wx + s*p['palm_length']
        palm = es[f'hand_{side}_palm']
        palm.update({'from': clean([min(wx,end), wy-p['palm_width']/2, -p['palm_depth']/2]),
                     'to': clean([max(wx,end), wy+p['palm_width']/2, p['palm_depth']/2]),
                     'origin': clean([wx,wy,0]), 'rotation':[0.,0.,0.]})
        for i, finger in enumerate((*FINGERS, 'thumb')):
            e = es[f'hand_{side}_{finger}']
            old_dim = np.subtract(e['to'],e['from'])
            width, length, depth = map(float, old_dim)
            assert abs(length-p['finger_length']) < 1e-8
            if finger == 'thumb':
                root = np.array([wx+s*p['thumb_proximal_offset'],
                                 wy+p['palm_width']/2-p['thumb_embed'],0.])
                fan, curl = (20,18) if relaxed else (55,0)
            else:
                root = np.array([end-s*.14, wy+p['palm_width']*(.375-.25*i),0.])
                fan = RELAX_FAN[i] if relaxed else OPEN_FAN[i]
                curl = RELAX_CURL[i] if relaxed else 0
            a = root + np.array([min(0,s*length), -width/2, -depth/2])
            b = root + np.array([max(0,s*length), width/2, depth/2])
            e.update({'from':clean(a),'to':clean(b),'origin':clean(root),
                      'rotation':clean([0,s*curl,s*fan])})
    return model

def lower_arms(model, baseline):
    """Rigid pose only: 80deg shoulder lowering plus 90deg palm inward roll."""
    es0 = {e['name']: e for e in baseline['elements']}
    for side,s in [('R',1),('L',-1)]:
        pivot=np.array(es0[f'arm_{side}_upper']['origin'],float)
        rz=Rotation.from_euler('z',-80*s,degrees=True).as_matrix()
        rx=Rotation.from_euler('x',-90,degrees=True).as_matrix()
        q=rz@rx
        for e in model['elements']:
            if not (e['name'].startswith(f'arm_{side}_') or e['name'].startswith(f'hand_{side}_')):
                continue
            a,b,o=map(lambda k:np.array(e[k],float),('from','to','origin'))
            new_o=pivot+q@(o-pivot)
            center=new_o+(a+b)/2-o
            half=(b-a)/2
            with warnings.catch_warnings():
                warnings.simplefilter('ignore',UserWarning)
                angles=Rotation.from_matrix(q@rotation(e)).as_euler('xyz',degrees=True)
            e.update({'from':clean(center-half),'to':clean(center+half),
                      'origin':clean(new_o),'rotation':clean(angles)})
    return model

def main():
    (OUT/'models').mkdir(parents=True,exist_ok=True)
    records=[]
    for code in PARAMS:
        src=ROOT/'v06'/'models'/f'LifeRP_{code}_plain_base_v06.bbmodel'
        raw=src.read_bytes(); old=json.loads(raw)
        for pose in ('open','relaxed_local','relaxed_down','open_length_trial'):
            m=configure_hand(deepcopy(old),code,relaxed=pose in ('relaxed_local','relaxed_down'))
            if pose=='open_length_trial':
                for e in m['elements']:
                    finger=e['name'].rsplit('_',1)[-1]
                    if e['name'].startswith('hand_') and finger in ('middle','little'):
                        delta=({'middle':.10,'little':-.14} if code=='B-M2' else {'middle':.09,'little':-.13})[finger]
                        if '_R_' in e['name']:e['to'][0]=round(e['to'][0]+delta,10)
                        else:e['from'][0]=round(e['from'][0]-delta,10)
            if pose=='relaxed_down':m=lower_arms(m,old)
            m['name']=f'LifeRP {code} v07 {pose} pre-adoption'
            m['model_identifier']=f'liferp_{code.lower().replace("-","_")}_v07_{pose}'
            assert m.get('animations',[])==old.get('animations',[])==[]
            path=OUT/'models'/f'LifeRP_{code}_{pose}_v07.bbmodel'
            path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
            changed=[e['name'] for e,o in zip(m['elements'],old['elements']) if e!=o]
            records.append({'code':code,'variant':pose,'path':str(path.relative_to(ROOT)),
                            'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                            'source_path':str(src.relative_to(ROOT)),
                            'source_sha256':hashlib.sha256(raw).hexdigest(),
                            'elements':len(m['elements']),'changed_elements':changed})
    metrics={'edition':'v07 hand comparisons, pre-adoption','source_commit':SOURCE_COMMIT,
             'units':'16u=1m; 1 Minecraft block=1m',
             'parameters':PARAMS,'open_fan_degrees':dict(zip(FINGERS,OPEN_FAN)),
             'relaxed_fan_degrees':dict(zip(FINGERS,RELAX_FAN)),
             'relaxed_curl_degrees':dict(zip(FINGERS,RELAX_CURL)),
             'thumb_angles':{'open_fan':55,'open_curl':0,'relaxed_fan':20,'relaxed_curl':18},
             'four_finger_root_embedding_u':.14,
             'down_pose':'Q=Rz(-80*side) @ Rx(-90), pivot=v06 upper-arm origin; body-right side=+1',
             'length_variant':{'status':'Comparison only; equal-length stays primary. No length adoption.',
                               'reason':'After inspecting equal-length front and oblique renders, the four tips still form an almost aligned repeated edge despite a visible fan.',
                               'delta_u':{'B-M2':{'middle':.10,'little':-.14},'B-F2':{'middle':.09,'little':-.13}}},
             'models':records,'adoption':'pending','rig_or_animation':False}
    (OUT/'metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'models':len(records),'elements':{r['code']:r['elements'] for r in records},
                      'changes':{r['code']+'_'+r['variant']:len(r['changed_elements']) for r in records}}))

if __name__=='__main__':main()
