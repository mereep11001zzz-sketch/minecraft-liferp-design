"""Apply the requested v10 width changes to the exact reviewed v09 originals.

No element is replaced. All UUIDs, pivots, rotations, materials, face UVs,
outliner entries and long-axis lengths are retained. The only dependent edit
is the thigh outer X face, so the narrowed pelvis still covers both roots.
"""
from copy import deepcopy
import csv
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'v10'
REPO = next(p for p in ROOT.parents if (p / '.git').exists())
SOURCE_COMMIT = '02b3a24b02d5978a0372fe6106a66d7391708e2e'
PARAMETERS = {
    'B-M2': {'pelvis_width': 5.9, 'upper_section': [2.1, 2.1],
             'lower_section': [2.0, 1.9], 'finger_section': [.42, .6],
             'thumb_section': [.49, .6]},
    'B-F2': {'pelvis_width': 5.7, 'upper_section': [2.0, 2.0],
             'finger_section': [.38, .55], 'thumb_section': [.45, .55],
             'abdomen_width': 5.0, 'breast_size': 2.1},
}


def clean(value):
    value = round(float(value), 10)
    return 0.0 if abs(value) < 1e-10 else value


def size(e):
    return [clean(b-a) for a, b in zip(e['from'], e['to'])]


def set_dimension(e, axis, value):
    center = (e['from'][axis]+e['to'][axis]) / 2
    e['from'][axis] = clean(center-value/2)
    e['to'][axis] = clean(center+value/2)


def revise(source, code):
    m = deepcopy(source)
    es = {e['name']: e for e in m['elements']}
    p = PARAMETERS[code]
    set_dimension(es['pelvis'], 0, p['pelvis_width'])
    for side in ('R', 'L'):
        thigh = es[f'leg_{side}_thigh']
        # Keep each leg's inner face, joints, length and depth unchanged.
        thigh['to' if side == 'R' else 'from'][0] = p['pelvis_width']/2 * (1 if side == 'R' else -1)
        for axis, value in zip((0, 2), p['upper_section']):
            set_dimension(es[f'arm_{side}_upper'], axis, value)
        if 'lower_section' in p:
            for axis, value in zip((0, 2), p['lower_section']):
                set_dimension(es[f'arm_{side}_lower'], axis, value)
        for finger in ('index', 'middle', 'ring', 'little', 'thumb'):
            values = p['thumb_section' if finger == 'thumb' else 'finger_section']
            for axis, value in zip((1, 2), values):
                set_dimension(es[f'hand_{side}_{finger}'], axis, value)
    if code == 'B-F2':
        set_dimension(es['abdomen'], 0, p['abdomen_width'])
        for side in ('R', 'L'):
            e = es[f'breast_{side}']
            factor = p['breast_size']/2.4
            for key in ('from', 'to'):
                e[key] = [clean(o+(x-o)*factor) for x, o in zip(e[key], e['origin'])]
    return m


def main():
    (OUT/'models').mkdir(parents=True, exist_ok=True)
    records = []
    csv_rows = []
    for code in ('B-M2', 'B-F2'):
        for pose in ('open', 'relaxed_down'):
            source_path = ROOT/'v09/models'/f'LifeRP_{code}_{pose}_v09.bbmodel'
            data = source_path.read_bytes()
            source_relative = str(source_path.relative_to(REPO))
            remote_fixed = subprocess.check_output(['git', 'show', SOURCE_COMMIT+':'+source_relative], cwd=REPO)
            assert data == remote_fixed, f'Baseline differs from fixed source: {source_path}'
            original = json.loads(data)
            model = revise(original, code)
            model['name'] = f'LifeRP {code} v10 {pose} pre-adoption'
            model['model_identifier'] = f'liferp_{code.lower().replace("-", "_")}_v10_{pose}'
            target = OUT/'models'/f'LifeRP_{code}_{pose}_v10.bbmodel'
            target.write_text(json.dumps(model, ensure_ascii=False, indent=2)+'\n')
            differences = []
            for old, new in zip(original['elements'], model['elements']):
                if old == new:
                    continue
                change = {'name': new['name'], 'uuid': new['uuid'],
                          'before_size_u': size(old), 'after_size_u': size(new),
                          'before_from_u': old['from'], 'before_to_u': old['to'],
                          'after_from_u': new['from'], 'after_to_u': new['to'],
                          'origin_u': new['origin'], 'rotation_deg': new['rotation'],
                          'changed_fields': [k for k in old if old[k] != new[k]]}
                assert old['origin'] == new['origin'] and old['rotation'] == new['rotation']
                differences.append(change)
                csv_rows.append([code, pose, new['name'], *size(old), *size(new),
                                 *new['origin'], *new['rotation']])
            records.append({'code': code, 'pose': pose,
                            'source_model': str(source_path.relative_to(ROOT)),
                            'source_sha256': hashlib.sha256(data).hexdigest(),
                            'model': str(target.relative_to(ROOT)),
                            'sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                            'changed_elements': differences,
                            'unchanged_elements': [a['name'] for a,b in zip(original['elements'],model['elements']) if a == b],
                            'element_count': len(model['elements'])})
    report = {'edition': 'LifeRP 01-01 v10 pre-adoption', 'source_commit': SOURCE_COMMIT,
              'source_publication_commit': '69cbfc783bce04de87b99ef752cf2d2ff07784dc',
              'units': '16u = 1m; 1 Minecraft block = 1m', 'parameters': PARAMETERS,
              'long_axis_definitions': {'arm': 'Y in each unrotated cuboid', 'finger': 'X in each unrotated cuboid'},
              'fixed': 'All original element pivots, rotations, UUIDs, materials, UVs and outliner. Arm and leg lengths, knee heights and soles.',
              'dependent_changes': 'Only each thigh outer X face follows the narrowed pelvis. Inner face, Y/Z bounds and joint origin stay fixed.',
              'female_waist': 'Abdomen width 4.6 to 5.0u reduces chest/abdomen and pelvis/abdomen differences. Chest torso box unchanged.',
              'models': records, 'adoption': 'pending'}
    (OUT/'metrics.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    with (OUT/'changed-boxes.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['model', 'pose', 'element', 'before_X_u','before_Y_u','before_Z_u',
                         'after_X_u','after_Y_u','after_Z_u','pivot_X_u','pivot_Y_u','pivot_Z_u',
                         'rotation_X_deg','rotation_Y_deg','rotation_Z_deg'])
        writer.writerows(csv_rows)
    print(json.dumps({'models': len(records), 'changed_box_rows': len(csv_rows),
                      'source_commit': SOURCE_COMMIT, 'changes_per_model':
                      {r['code']+'/'+r['pose']:len(r['changed_elements']) for r in records}}))


if __name__ == '__main__':
    main()
