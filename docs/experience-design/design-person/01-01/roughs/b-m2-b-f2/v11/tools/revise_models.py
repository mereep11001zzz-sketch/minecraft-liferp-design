"""Create v11 by editing the exact reviewed v10 cuboids.

Only pelvis X/Z dimensions and female breast world-Z placement change.
All earlier shoulder, limb, hand and breast-size revisions are inherited once.
"""
from copy import deepcopy
import csv
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'v11'
REPO = next(p for p in ROOT.parents if (p / '.git').exists())
SOURCE_COMMIT = '61f2b4157f65b115e97ca88641de1cfca6c350f1'
PARAMETERS = {
    'B-M2': {'pelvis_width_u': 5.5, 'pelvis_depth_u': 2.4},
    'B-F2': {'pelvis_width_u': 5.3, 'pelvis_depth_u': 2.2,
             'breast_translation_world_Z_u': 0.8},
}

def clean(value):
    value = round(float(value), 10)
    return 0.0 if abs(value) < 1e-10 else value

def size(e):
    return [clean(b-a) for a,b in zip(e['from'],e['to'])]

def set_dimension(e, axis, value):
    center = (e['from'][axis]+e['to'][axis])/2
    e['from'][axis] = clean(center-value/2)
    e['to'][axis] = clean(center+value/2)

def revise(source, code):
    model = deepcopy(source)
    es = {e['name']: e for e in model['elements']}
    p = PARAMETERS[code]
    set_dimension(es['pelvis'],0,p['pelvis_width_u'])
    set_dimension(es['pelvis'],2,p['pelvis_depth_u'])
    if code == 'B-F2':
        for side in ('R','L'):
            breast = es[f'breast_{side}']
            # Move cube and its pivot together: exact rigid world-Z translation.
            for key in ('from','to','origin'):
                breast[key][2] = clean(breast[key][2] + p['breast_translation_world_Z_u'])
    return model

def main():
    (OUT/'models').mkdir(parents=True,exist_ok=True)
    records, changes = [], []
    for code in ('B-M2','B-F2'):
        for pose in ('open','relaxed_down'):
            source_path = ROOT/'v10/models'/f'LifeRP_{code}_{pose}_v10.bbmodel'
            raw = source_path.read_bytes()
            relative = str(source_path.relative_to(REPO))
            assert raw == subprocess.check_output(['git','show',SOURCE_COMMIT+':'+relative],cwd=REPO)
            original = json.loads(raw)
            model = revise(original,code)
            model['name'] = f'LifeRP {code} v11 {pose} pre-adoption'
            model['model_identifier'] = f'liferp_{code.lower().replace("-","_")}_v11_{pose}'
            target = OUT/'models'/f'LifeRP_{code}_{pose}_v11.bbmodel'
            target.write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n')
            differences = []
            for old,new in zip(original['elements'],model['elements']):
                if old == new: continue
                differences.append({'name':new['name'],'uuid':new['uuid'],
                    'before_size_u':size(old),'after_size_u':size(new),
                    'before_from_u':old['from'],'before_to_u':old['to'],
                    'after_from_u':new['from'],'after_to_u':new['to'],
                    'before_origin_u':old['origin'],'after_origin_u':new['origin'],
                    'rotation_deg':new['rotation'],
                    'changed_fields':[k for k in old if old[k] != new[k]]})
                changes.append([code,pose,new['name'],*size(old),*size(new),
                                *old['origin'],*new['origin'],*new['rotation']])
            records.append({'code':code,'pose':pose,'source_model':str(source_path.relative_to(ROOT)),
                'source_sha256':hashlib.sha256(raw).hexdigest(), 'model':str(target.relative_to(ROOT)),
                'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
                'element_count':len(model['elements']), 'changed_elements':differences,
                'unchanged_elements':[a['name'] for a,b in zip(original['elements'],model['elements']) if a==b]})
    report = {'edition':'LifeRP 01-01 v11 pre-adoption integrated revision',
        'source_commit':SOURCE_COMMIT,'source_publication_commit':'5ef55fee2f1766735a35f7d668ff71ba01552270',
        'origin':'v08 B -> v09 -> v10 -> v11','units':'16u = 1m; 1 Minecraft block = 1m',
        'parameters':PARAMETERS,'models':records,
        'inherited_without_reapplication':['shoulder location','longer forearms','arm joint-axis 48:52',
            'leg 48:52 excluding foot','thinner upper arms','thicker male forearms','thicker finger sections',
            'female 2.1u breast cubes at X=-35deg','female 5.0u abdomen width'],
        'fixed':'All thighs, shins, feet, head, neck, chest, abdomen, arms, palms and fingers are identical to v10. Pelvis center/Y/origin stay fixed.',
        'female_breast_change':'Rigid world-Z +0.8u of each cube and its pivot. Cube dimensions, rotation and all relative-to-pivot vertices stay fixed.',
        'adoption':'pending'}
    (OUT/'metrics.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    with (OUT/'changed-boxes.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['model','pose','element','before_X_u','before_Y_u','before_Z_u',
            'after_X_u','after_Y_u','after_Z_u','before_pivot_X_u','before_pivot_Y_u','before_pivot_Z_u',
            'after_pivot_X_u','after_pivot_Y_u','after_pivot_Z_u','rotation_X_deg','rotation_Y_deg','rotation_Z_deg'])
        writer.writerows(changes)
    print(json.dumps({'models':len(records),'changed_box_rows':len(changes),
        'source_commit':SOURCE_COMMIT,'changes_per_model':{r['code']+'/'+r['pose']:len(r['changed_elements']) for r in records}}))

if __name__ == '__main__': main()
