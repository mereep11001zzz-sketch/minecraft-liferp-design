"""Edit reviewed v11 originals once to produce the pre-adoption v12 comparison.

The body is cuboids throughout. Hands, head, chest, shins and feet are copied
without change. All measurements are model units (16u = 1m).
"""
from copy import deepcopy
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'v12'
REPO = next(p for p in ROOT.parents if (p / '.git').exists())
SOURCE_COMMIT = 'a975d880d90d763bf01179d1d96b00afae0843ad'
PARAMETERS = {
    'B-M2': {'torso_shortening_u': 1.0, 'abdomen_width_u': 5.9,
             'abdomen_depth_u': 2.8, 'upper_axis_fraction': 0.5},
    'B-F2': {'torso_shortening_u': 1.0, 'abdomen_width_u': 5.7,
             'abdomen_depth_u': 2.6, 'upper_axis_fraction': 0.5,
             'breast_edge_fraction_of_chest_width': 0.5,
             'breast_center_gap_u': 0.2,
             'breast_pivot_Y_u': 20.318801985, 'breast_pivot_Z_u': 0.4,
             'breast_rotation_X_deg': -35.0},
}

def clean(v):
    v = round(float(v), 10)
    return 0.0 if abs(v) < 1e-10 else v

def size(e):
    return [clean(b-a) for a,b in zip(e['from'], e['to'])]

def dimension(e, axis, value):
    center = (e['from'][axis] + e['to'][axis]) / 2
    e['from'][axis] = clean(center - value/2)
    e['to'][axis] = clean(center + value/2)

def length(a, b):
    return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))

def revise(source, code):
    model = deepcopy(source)
    es = {e['name']:e for e in model['elements']}
    p = PARAMETERS[code]
    delta = p['torso_shortening_u']
    abdomen, pelvis = es['abdomen'], es['pelvis']
    abdomen['from'][1] = clean(abdomen['from'][1] + delta)
    # Keep the inherited pivot offset relative to the abdomen's box center.
    abdomen['origin'][1] = clean(abdomen['origin'][1] + delta/2)
    dimension(abdomen, 0, p['abdomen_width_u'])
    dimension(abdomen, 2, p['abdomen_depth_u'])
    for field in ('from', 'to', 'origin'):
        pelvis[field][1] = clean(pelvis[field][1] + delta)
    for side in ('R','L'):
        thigh = es[f'leg_{side}_thigh']
        thigh['to'][1] = clean(thigh['to'][1] + delta)
        thigh['origin'][1] = clean(thigh['origin'][1] + delta)
        upper, lower = es[f'arm_{side}_upper'], es[f'arm_{side}_lower']
        wrist = es[f'hand_{side}_palm']['origin']
        shoulder, elbow = upper['origin'], lower['origin']
        upper_len, lower_len = length(shoulder,elbow), length(elbow,wrist)
        new_upper = (upper_len+lower_len) * p['upper_axis_fraction']
        new_lower = upper_len+lower_len-new_upper
        shift = [(elbow[i]-shoulder[i])/upper_len*(new_upper-upper_len) for i in range(3)]
        # Static-pose orientations are preserved; move only the elbow along
        # its existing arm axis. The shoulder cap and the wrist do not move.
        upper['from'][1] = clean(upper['origin'][1]-new_upper)
        for field in ('from','to','origin'):
            lower[field] = [clean(lower[field][i]+shift[i]) for i in range(3)]
        lower['from'][1] = clean(lower['to'][1]-new_lower)
    if code == 'B-F2':
        edge = size(es['chest'])[0] * p['breast_edge_fraction_of_chest_width']
        for side,sign in (('R',1),('L',-1)):
            breast = es[f'breast_{side}']
            x,y,z = sign*(edge+p['breast_center_gap_u'])/2,p['breast_pivot_Y_u'],p['breast_pivot_Z_u']
            breast['from'] = [clean(x-edge/2),clean(y-edge/2),clean(z-edge)]
            breast['to'] = [clean(x+edge/2),clean(y+edge/2),clean(z)]
            breast['origin'] = [clean(x),clean(y),clean(z)]
            breast['rotation'] = [p['breast_rotation_X_deg'],0.0,0.0]
    return model

def measurements(model):
    es = {e['name']:e for e in model['elements']}
    upper,lower,palm = (es[n] for n in ('arm_R_upper','arm_R_lower','hand_R_palm'))
    axes = [length(upper['origin'],lower['origin']),length(lower['origin'],palm['origin'])]
    boxes = [size(upper)[1],size(lower)[1]]
    return {
        'chest_size_u': size(es['chest']), 'abdomen_size_u':size(es['abdomen']),
        'abdomen_Y_u':[es['abdomen']['from'][1],es['abdomen']['to'][1]],
        'pelvis_size_u':size(es['pelvis']), 'pelvis_Y_u':[es['pelvis']['from'][1],es['pelvis']['to'][1]],
        'thigh_size_u':size(es['leg_R_thigh']), 'knee_Y_u':es['leg_R_shin']['to'][1],
        'shin_size_u':size(es['leg_R_shin']), 'sole_Y_u':es['leg_R_foot']['from'][1],
        'height_u':es['head']['to'][1]-es['leg_R_foot']['from'][1],
        'arm_joint_axis_lengths_u':[clean(x) for x in axes],
        'arm_joint_axis_ratio_percent':[clean(x/sum(axes)*100) for x in axes],
        'arm_cuboid_lengths_u':boxes,
        'arm_cuboid_ratio_percent':[clean(x/sum(boxes)*100) for x in boxes],
        'arm_cross_sections_u':[[size(e)[0],size(e)[2]] for e in (upper,lower)],
        'breast_size_u':size(es['breast_R']) if 'breast_R' in es else None,
        'breast_pivot_u':es['breast_R']['origin'] if 'breast_R' in es else None,
        'breast_rotation_deg':es['breast_R']['rotation'] if 'breast_R' in es else None,
        'hand_palm_length_u':size(palm)[0],
        'hand_index_length_u':size(es['hand_R_index'])[0],
    }

def main():
    (OUT/'models').mkdir(parents=True,exist_ok=True)
    records,changes = [],[]
    for code in ('B-M2','B-F2'):
        for pose in ('open','relaxed_down'):
            source_path=ROOT/'v11/models'/f'LifeRP_{code}_{pose}_v11.bbmodel'
            raw=source_path.read_bytes()
            relative=str(source_path.relative_to(REPO))
            assert raw==subprocess.check_output(['git','show',SOURCE_COMMIT+':'+relative],cwd=REPO)
            original=json.loads(raw)
            model=revise(original,code)
            model['name']=f'LifeRP {code} v12 {pose} pre-adoption'
            model['model_identifier']=f'liferp_{code.lower().replace("-","_")}_v12_{pose}'
            target=OUT/'models'/f'LifeRP_{code}_{pose}_v12.bbmodel'
            target.write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n')
            differences=[]
            for old,new in zip(original['elements'],model['elements']):
                if old==new: continue
                differences.append({'name':new['name'],'uuid':new['uuid'],
                    'before_size_u':size(old),'after_size_u':size(new),
                    'before_from_u':old['from'],'before_to_u':old['to'],
                    'after_from_u':new['from'],'after_to_u':new['to'],
                    'before_origin_u':old['origin'],'after_origin_u':new['origin'],
                    'before_rotation_deg':old['rotation'],'after_rotation_deg':new['rotation'],
                    'changed_fields':[k for k in old if old[k]!=new[k]]})
                changes.append([code,pose,new['name'],*size(old),*size(new),
                    *old['from'],*new['from'],*old['to'],*new['to'],
                    *old['origin'],*new['origin'],*new['rotation']])
            records.append({'code':code,'pose':pose,'source_model':str(source_path.relative_to(ROOT)),
                'source_sha256':hashlib.sha256(raw).hexdigest(),'model':str(target.relative_to(ROOT)),
                'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'element_count':len(model['elements']),
                'before':measurements(original),'after':measurements(model),'changed_elements':differences,
                'unchanged_elements':[a['name'] for a,b in zip(original['elements'],model['elements']) if a==b]})
    report={'edition':'LifeRP 01-01 v12 pre-adoption integrated final-review revision',
        'source_commit':SOURCE_COMMIT,'source_publication_commit':'1dde281166e7c8d19a17de320b2a771f898b412f',
        'origin':'v08 B -> v09 -> v10 -> v11 -> v12','units':'16u = 1m; 1 Minecraft block = 1m',
        'parameters':PARAMETERS,'models':records,
        'inherited_without_reapplication':['v11 narrowed pelvis X/Z','shoulder locations','thinner upper-arm cross sections',
            'sex-specific forearm cross sections','palm and finger lengths','thickened finger sections','all hand pivots and poses'],
        'arm_ratio_definition':'The standard is shoulder-to-elbow : elbow-to-wrist = 50:50. Upper box includes the inherited 0.3u shoulder cap, so actual cuboid lengths and their ratios are separately reported.',
        'adoption':'pending'}
    (OUT/'metrics.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    with (OUT/'changed-boxes.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['model','pose','element',*[f'{a}_{d}_u' for a in ('before_size','after_size','before_from','after_from','before_to','after_to','before_pivot','after_pivot') for d in 'XYZ'],
                         'rotation_X_deg','rotation_Y_deg','rotation_Z_deg'])
        writer.writerows(changes)
    print(json.dumps({'models':len(records),'changed_box_rows':len(changes),
        'changes_per_model':{r['code']+'/'+r['pose']:len(r['changed_elements']) for r in records},
        'summary':{r['code']:r['after'] for r in records if r['pose']=='open'}},ensure_ascii=False))

if __name__=='__main__':main()
