#!/usr/bin/env python3
"""First-gate pilot: one muscle-high edit per sex, both actual source poses."""
from body_rules import *

allowed={'chest','arm_R_upper','arm_L_upper','arm_R_lower','arm_L_lower',
 'leg_R_thigh','leg_L_thigh','leg_R_shin','leg_L_shin'}
records=[];jobs=[]
for sex in ('M','F'):
 for pose in ('open','relaxed_down'):
  src=source(sex,pose);new,v=derive(sex,pose,muscle=1)
  delta=geometry_delta(src,new);names={d['element'] for d in delta}
  expected=allowed|({'breast_R','breast_L'} if sex=='F' else set())
  assert names==expected,(sex,pose,names,expected)
  # Before any new atlas is applied, every untouched element is exactly equal
  # up to numerical serialization tolerance; all UUIDs, face UVs and PNGs remain.
  for before,after in zip(src['elements'],new['elements']):
   assert before['uuid']==after['uuid'] and before['faces']==after['faces']
   if before['name'] not in expected:
    assert all(np.allclose(before[k],after[k],rtol=0,atol=1e-8) for k in ('from','to','origin','rotation'))
  assert src['textures']==new['textures']
  dst=EDITION/'proof/pilot'/f'{sex}-muscle-high-{pose}.bbmodel';write_json(dst,new)
  records.append({'sex':sex,'pose':pose,'source_path':str(source_path(sex,pose).relative_to(REPO)),
   'source_commit':SOURCE_COMMIT,'source_sha256':sha(source_path(sex,pose)),
   'derived_path':str(dst.relative_to(EDITION)),'derived_sha256':sha(dst),
   'allowed_changed_boxes':sorted(expected),'observed_changed_boxes':sorted(names),
   'geometry_deltas':delta,'unchanged_other_geometry':True,'all_original_UV_and_PNG_unchanged':True,
   'numeric_gate':'PASS'})
  if pose=='relaxed_down':
   for suffix,path in [('source',source_path(sex,pose)),('pilot',dst)]:
    jobs.append({'id':sex+'-'+suffix,'model_path':str(path.relative_to(REPO)),'views':['front','side']})
write_json(EDITION/'proof/pilot-numeric.json',{'version':VERSION,'records':records,'visual_gate_record':'pilot-visual-review.md; numeric script does not assert a visual verdict'})
write_json(EDITION/'proof/pilot-jobs.json',{'jobs':jobs})
print('Pilot numeric gate PASS; 4 original-derived pairs, unchanged source hashes, all non-target geometry/UV/PNG held.')
