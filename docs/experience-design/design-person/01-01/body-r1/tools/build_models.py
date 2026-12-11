#!/usr/bin/env python3
"""Build the selected representative and boundary examples, ledgers, and jobs."""
from body_rules import *
import csv

def csv_write(path,rows,fields=None):
 if not rows:return
 with Path(path).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader()
  for row in rows:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list,tuple)) else v for k,v in row.items()})

def world_center(e):
 local=(np.array(e['from'])+e['to'])/2;return np.array(e['origin'])+rot(e)@(local-np.array(e['origin']))

def measurements(j,sex,age,identifier):
 e=elems(j);allv=np.concatenate([corners(x) for x in j['elements']]);s=seat_fixture(j);se=elems(s)
 seatY=min(corners(se['leg_R_thigh'])[:,1]);seatTop=max(corners(x)[:,1].max() for x in s['elements'])
 head=e['head'];H=float(allv[:,1].max());hh=size(head)[1]
 eyeY=head['to'][1]-3.5*hh/8
 feet=np.concatenate([corners(e['leg_R_foot']),corners(e['leg_L_foot'])])
 wrist=e['hand_R_palm']['origin'];palm=world_center(e['hand_R_palm'])
 fingertips=np.concatenate([corners(x) for n,x in e.items() if n.startswith('hand_R_') and not n.endswith('palm')])
 row={'case_id':identifier,'sex':sex,'age_years':age,'measure_kind':'axial length jig (supine primary)' if age<3 else 'M10 upright',
  'height_or_recumbent_length_u':H,'height_or_recumbent_length_m':H/16,
  'head_u':hh,'head_count':H/hh,'shoulder_anchor_y_u':e['arm_R_upper']['origin'][1],
  'shoulder_anchor_span_u':e['arm_R_upper']['origin'][0]-e['arm_L_upper']['origin'][0],
  'eye_reference_y_u':eyeY,'waist_top_y_u':e['pelvis']['to'][1],
  'hip_anchor_y_u':e['leg_R_thigh']['origin'][1],
  'design_inseam_u':e['pelvis']['from'][1],
  'seat_surface_y_u':None if age<3 else float(seatY),
  'seated_head_y_u':None if age<3 else float(seatTop),
  'sitting_height_u':None if age<3 else float(seatTop-seatY),
  'seat_upper_lift_u':None if age<3 else float(max(0.,size(e['leg_R_thigh'])[2]/2-size(e['pelvis'])[1])),
  'seat_applicability':'not applicable: under3 length jig uses open arms' if age<3 else 'static supported jig with T arms; no range-of-motion adoption',
  'wrist_R_xyz_u':clean(wrist),'palm_center_R_xyz_u':clean(palm),
  'finger_lowest_y_u':float(fingertips[:,1].min()),
  'body_outer_width_u':float(allv[:,0].max()-allv[:,0].min()),
  'body_outer_depth_u':float(allv[:,2].max()-allv[:,2].min()),
  'feet_outer_width_u':float(feet[:,0].max()-feet[:,0].min()),
  'foot_depth_u':float(size(e['leg_R_foot'])[2]),
  'chest_width_u':float(size(e['chest'])[0]),'chest_depth_u':float(size(e['chest'])[2]),
  'abdomen_width_u':float(size(e['abdomen'])[0]),'abdomen_depth_u':float(size(e['abdomen'])[2]),
  'pelvis_width_u':float(size(e['pelvis'])[0]),'pelvis_depth_u':float(size(e['pelvis'])[2]),
  'thigh_width_u':float(size(e['leg_R_thigh'])[0]),'thigh_depth_u':float(size(e['leg_R_thigh'])[2]),
  'thigh_length_u':float(size(e['leg_R_thigh'])[1]),'shin_length_u':float(size(e['leg_R_shin'])[1]),
  'knee_y_u':e['leg_R_shin']['to'][1]}
 return row

def admissibility(j,v):
 e=elems(j);p=v['p'];g=v['a']['limb'];errors=[]
 if max(0,p['muscle'])+max(0,p['flesh'])>1.35+1e-9:errors.append('positive muscle + positive flesh > 1.35')
 if min(min(size(o)) for o in j['elements'])<=.02:errors.append('nonpositive/tiny cube dimension')
 if size(e['arm_R_upper'])[0]-size(e['arm_R_lower'])[0]<.04*g:errors.append('forearm wider than upper arm margin')
 if size(e['leg_R_thigh'])[0]-size(e['leg_R_shin'])[0]<.08*g:errors.append('shin exceeds thigh width margin')
 if size(e['leg_R_thigh'])[2]-size(e['leg_R_shin'])[2]<.05*g:errors.append('shin exceeds thigh depth margin')
 for part in ('thigh','shin','foot'):
  if e[f'leg_R_{part}']['from'][0]-e[f'leg_L_{part}']['to'][0]<.12*g:errors.append(part+' left/right clearance')
 over=max(abs(e['leg_R_thigh']['to'][0]),abs(e['leg_L_thigh']['from'][0]))-size(e['pelvis'])[0]/2
 if over>.90*g:errors.append('thigh outer overhang beyond pelvis > 0.90*age limb scale')
 return errors

def main():
 visual=EDITION/'proof/pilot-visual-review.md'
 assert visual.exists() and 'PASS' in visual.read_text(),'first visual pilot gate required'
 case_rows=cases();pool=[]
 # Reservations cover a conservative rectangular parameter envelope, including
 # rejected corners. This gives an atlas capacity bound, not a shape approval.
 def capacity_models():
  for sex in ('M','F'):
   for age in (0,.5,3,6,10,13,16,25,70,100):
    for ends in itertools.product((-1,1),repeat=len(AXES)):
     j,v=derive(sex,'open',age,**dict(zip(AXES,ends)));yield j
 layout=atlas_layout(capacity_models());write_json(EDITION/'data/atlas-layout.json',layout)
 rows=[];box_rows=[];uv_rows=[];deltas=[];jobs=[];audit_cases=[]
 for case in case_rows:
  sex=case['sex'];age=case['age'];cid=case['id'];params=case['parameters'];raw={}
  measurement_pose='open' if age<3 else 'relaxed_down'
  for pose,key in [(measurement_pose,'measurement'),('open','T')]:
   raw[key],v=derive(sex,pose,age,**params)
  errors=admissibility(raw['measurement'],v)
  if errors:raise ValueError((cid,errors))
  case['measurement_source_pose']=measurement_pose
  case['seat_source_pose']='open';case['pose_sources']={'seat':'open','supine':'open'}
  case['models']={};case['source_commit']=SOURCE_COMMIT;case['parameters_effective']=v
  row=measurements(raw['measurement'],sex,age,cid);rows.append(row)
  if age>=3:raw['seat']=seat_fixture(raw['T'])
  else:raw['supine']=supine_fixture(raw['T'])
  for key,model in raw.items():
   new,uv,png=apply_atlas(model,layout)
   name=f'{cid}__{key}.bbmodel';dst=EDITION/'models'/name;write_json(dst,new)
   case['models'][key]='models/'+name
   if key=='measurement':
    (EDITION/'textures'/f'{cid}-plain.png').write_bytes(png)
    for ur in uv:uv_rows.append({'case_id':cid,**ur})
   for e in new['elements']:
    box_rows.append({'case_id':cid,'pose':key,'element':e['name'],'uuid':e['uuid'],'from_u':e['from'],'to_u':e['to'],'origin_u':e['origin'],'rotation_degrees':e['rotation'],'size_u':clean(size(e))})
  for key,pose in [('measurement',measurement_pose),('T','open')]:
   deltas.append({'case_id':cid,'pose':key,'source_pose':pose,'source_sha256':sha(source_path(sex,pose)),'changes':geometry_delta(source(sex,pose),raw[key])})
  viewkey='supine' if age<3 else 'measurement'
  job={'id':cid,'model_path':str((EDITION/case['models'][viewkey]).relative_to(REPO)),'pose':viewkey,'views':['front','side','back','oblique']}
  if age<3:
   job['views']=[{'name':'front','direction':[0,1,0],'center':[0,2,6],'span':36,'width':600,'height':900},
     {'name':'side','direction':[1,.12,0],'center':[0,2,6],'span':36,'width':600,'height':900},
     {'name':'back','direction':[0,-1,0],'center':[0,2,6],'span':36,'width':600,'height':900},
     {'name':'oblique','direction':[.7,.8,-.3],'center':[0,2,6],'span':36,'width':600,'height':900}]
  jobs.append(job)
  if cid in ('M-standard','F-standard','M-tall-lean','F-short-strong','M-age-10','F-age-10'):
   jobs.append({'id':cid+'-T','model_path':str((EDITION/case['models']['T']).relative_to(REPO)),'pose':'open','views':['front','oblique']})
  if age>=3 and (cid.endswith('standard') or case['role']=='age' or cid.endswith('short-strong')):
   jobs.append({'id':cid+'-seat','model_path':str((EDITION/case['models']['seat']).relative_to(REPO)),'pose':'seat',
     'seat_helper':{'y':row['seat_surface_y_u'],'half_width':4.8,'z_min':-(row['thigh_length_u']-.6),'z_max':1.8},
     'views':[{'name':'side','center':[0,12,-4],'span':30,'width':1080,'height':900},
              {'name':'oblique','center':[0,12,-4],'span':30,'width':1080,'height':900}]})
  if cid.endswith(('standard','lean','muscle-high','flesh-high','tall-lean','short-strong')) or cid in ('M-age-10','F-age-10','M-age-16','F-age-16','M-age-70','F-age-70'):
   jobs.append({'id':cid+'-play','model_path':str((EDITION/case['models']['measurement']).relative_to(REPO)),'views':['play2','play4','play8']})
  if cid in ('M-standard','F-standard','M-tall-lean','F-short-strong','F-age-0p5'):
   for variant in ('checker','lines'):
    new,uv,png=apply_atlas(raw['T'],layout,variant)
    name=f'{cid}__T_{variant}.bbmodel';write_json(EDITION/'models'/name,new)
    (EDITION/'textures'/f'{cid}-{variant}.png').write_bytes(png)
    jobs.append({'id':cid+'-'+variant,'model_path':str((EDITION/'models'/name).relative_to(REPO)),'pose':'open','views':['front','oblique']})
  audit_cases.append({k:case[k] for k in ('id','sex','age','label','parameters','models','measurement_source_pose','seat_source_pose','pose_sources')})
 for sex in ('M','F'):
  for side,sign in [('R',1),('L',-1)]:
   selected=[f'hand_{side}_{part}' for part in ('palm','index','middle','ring','little','thumb')]
   jobs.append({'id':f'{sex}-hand-{side}','model_path':str((EDITION/'models'/f'{sex}-standard__T.bbmodel').relative_to(REPO)),
    'views':[{'name':name,'direction':direction,'selected_names':selected,'center':[sign*13.5,21.75,0],'span':5.8,'width':800,'height':700} for name,direction in [('front',[0,0,-1]),('oblique',[sign*.45,.25,-1])]]})
 write_json(EDITION/'data/cases.json',{'version':VERSION,'case_count':len(case_rows),'cases':audit_cases,
  'collision_allowances':[
   {'sex':'F','pairs':[['breast_R','abdomen'],['breast_L','abdomen']],'max_sat_overlap_u':.95,'reason':'Inherited and reviewed tilted chest-to-abdomen mounting intersection, max normalized SAT projection; not duplicate UV faces.'},
   {'sex':'F','pairs':[['breast_R','arm_R_upper'],['breast_L','arm_L_upper']],'max_sat_overlap_u':1.25,'reason':'Inherited chest-to-shoulder mounting intersection; bounded additions individually reviewed, source overlap and delta retained.'}]})
 write_json(EDITION/'data/case-parameters.json',{'version':VERSION,'cases':case_rows})
 write_json(EDITION/'data/measurements.json',{'version':VERSION,'values':rows,'unit':'1m = 16u','infant_null_policy':'Sitting measurements are not applicable for infant; recumbent length is primary, not unverified.'})
 csv_write(EDITION/'data/measurements.csv',rows)
 csv_write(EDITION/'data/box-dimensions.csv',box_rows)
 csv_write(EDITION/'data/uv-faces.csv',uv_rows)
 write_json(EDITION/'data/geometry-deltas.json',{'version':VERSION,'cases':deltas})
 write_json(EDITION/'data/render-jobs.json',{'jobs':jobs})
 write_json(EDITION/'data/age-anchors.json',{'version':VERSION,'value_type':'LifeRP design choices, not empirical data','columns':AGE_KEYS,'anchors':AGE_ROWS,'interpolation':'piecewise linear in continuous age; 13 is evaluated between 10 and 16; morphology constant70-100; no time-speed or mortality rule'})
 print(json.dumps({'cases':len(case_rows),'models':len(list((EDITION/'models').glob('*.bbmodel'))),'render_jobs':len(jobs),'atlas':[layout['width'],layout['height']],'measurement_rows':len(rows),'box_rows':len(box_rows),'UV_faces':len(uv_rows)}))

if __name__=='__main__':main()
