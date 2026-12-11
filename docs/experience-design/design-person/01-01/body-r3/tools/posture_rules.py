#!/usr/bin/env python3
"""BODY-R3 static posture authoring. Saved cuboids remain rigid and unchanged in size.

36 named static examples; no physical COM solver, skeleton limits or motion claims.
World coordinates: +Y up, -Z forward, Y=0 floor. Head always world identity.
The two-link leg construction only places rigid saved boxes for static diagrams.
"""
from __future__ import annotations
import argparse, copy, hashlib, itertools, json, math, sys, warnings
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares

EDITION=Path(__file__).resolve().parents[1]
R1=EDITION.parent/'body-r1'
R2=EDITION.parent/'body-r2'
REPO=next(p for p in EDITION.parents if (p/'.git').exists())
sys.path.insert(0,str(R1/'tools'))
from verify_geometry import sat_overlap, contact_dimension, required_joints, vertices
from verify_revision import projected_joint_face_gap
VERSION='P01-01-BODY-R3'

# Translation values are u, angular values degrees. Applied to every body case.
POSES={
 'natural':dict(label='自然立ち',pelvis=(0,-.10,.10),pelvis_roll=0,abdomen_pitch=-1.0,chest_pitch=-1.0,torso_roll=0,stance=.10,step=(0,0),toe=0,arm_spread=0,arm_forward=0,elbow=3,shoulder_drop=.06,shoulder_back=0,support='両足で支える'),
 'upright':dict(label='背筋を伸ばす',pelvis=(0,0,0),pelvis_roll=0,abdomen_pitch=0,chest_pitch=0,torso_roll=0,stance=0,step=(0,0),toe=0,arm_spread=0,arm_forward=0,elbow=0,shoulder_drop=0,shoulder_back=0,support='両足で均等に支える'),
 'forward':dict(label='少し前かがみ',pelvis=(0,-.14,.52),pelvis_roll=0,abdomen_pitch=-11,chest_pitch=-11,torso_roll=0,stance=.15,step=(0,0),toe=0,arm_spread=0,arm_forward=8,elbow=5,shoulder_drop=.04,shoulder_back=0,support='両足で支える'),
 'imposing':dict(label='胸を張って威圧感のある立ち方',pelvis=(0,-.10,.08),pelvis_roll=0,abdomen_pitch=-10,chest_pitch=0,torso_roll=0,stance=1.10,step=(0,0),toe=6,arm_spread=8,arm_forward=-3,elbow=0,shoulder_drop=0,shoulder_back=.14,support='幅を広げた両足で支える'),
 'weight_shift':dict(label='片足に重さを預ける',pelvis=(1.05,-.10,0),pelvis_roll=1.5,abdomen_pitch=0,chest_pitch=0,torso_roll=-3,stance=.12,step=(0,-.20),toe=0,arm_spread=0,arm_forward=0,elbow=4,shoulder_drop=0,shoulder_back=0,support='右足を主にして支え、左膝を緩める'),
 'braced':dict(label='身構える',pelvis=(0,-.30,.35),pelvis_roll=0,abdomen_pitch=0,chest_pitch=0,torso_roll=0,stance=.65,step=(-.45,1.35),toe=3,arm_spread=5,arm_forward=12,elbow=22,shoulder_drop=.02,shoulder_back=0,support='左足を引き、前後の両足で支える'),
}
EXPLANATIONS={
 'natural':('肩と膝を少し緩め、足の上で立つ。','骨盤を少し下げ、膝・肩・肘に小さな緩みをつけた。','膝の緩み、肩の高さ、両足の接地と水平の目線を見る。'),
 'upright':('頭と胸を骨盤の上にそろえて立つ。胸は前へ突き出さない。','頭・胸・骨盤を縦にそろえ、膝を伸ばした。','真横で頭・胸・骨盤が重なること、胸を張る姿勢との違いを見る。'),
 'forward':('上体を少し前へ倒し、骨盤を後ろへ寄せて両足で支える。','上体・骨盤・膝を連動させ、首と頭は上体から独立して配置した。','真横の前傾と骨盤の後退、床を見ない水平の目線を見る。'),
 'imposing':('同じ体格で胸を張り、肩と足幅を開いて両足で支える。','胴から胸を前へ送り、肩を開いて足幅を広げた。顎は上げない。','胸の前後位置と開いた肩・足幅、「背筋を伸ばす」との違いを見る。'),
 'weight_shift':('骨盤を右足側へ寄せ、左膝と肩の左右差をつける。','右側へ骨盤を移し、左右の膝の緩みと肩の傾きを変えた。','正面の骨盤の寄り、主に支える右足、緩めた左膝を見る。'),
 'braced':('左足を少し引き、膝を曲げて腰を落として構える。','前後の足位置と膝・骨盤・腕の置き方を連動させた。','低い腰と前後の足、胸を張って大きく見せる姿勢との違いを見る。'),
}

def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def clean(v):return np.asarray(v,dtype=float).round(12).tolist()
def els(j):return {e['name']:e for e in j['elements']}
def rot(e):return Rotation.from_euler('xyz',e.get('rotation',[0,0,0]),degrees=True).as_matrix()
def size(e):return np.asarray(e['to'])-e['from']
def center(e):
 o=np.asarray(e['origin']);return o+rot(e)@((np.asarray(e['from'])+e['to'])/2-o)
def rotation(x=0,y=0,z=0):return Rotation.from_euler('xyz',[x,y,z],degrees=True).as_matrix()
def transform_part(part,R,pivot,newpivot):
 oldo=np.asarray(part['origin'],float);newo=np.asarray(newpivot)+R@(oldo-np.asarray(pivot))
 for k in ('from','to'):part[k]=clean(np.asarray(part[k])-oldo+newo)
 part['origin']=clean(newo)
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',UserWarning)
  part['rotation']=clean(Rotation.from_matrix(R@rot(part)).as_euler('xyz',degrees=True))
def transformed_point(p,R,pivot,newpivot):return np.asarray(newpivot)+R@(np.asarray(p)-np.asarray(pivot))
def align_down(direction):
 d=np.asarray(direction,float);d/=np.linalg.norm(d)
 return Rotation.align_vectors([d],[[0,-1,0]])[0].as_matrix()
def leg_ik(hip,ankle,L1,L2):
 v=np.asarray(ankle)-np.asarray(hip);D=np.linalg.norm(v)
 if D>L1+L2+1e-7:raise ValueError(('leg reach',D,L1+L2,hip,ankle))
 a=(L1*L1-L2*L2+D*D)/(2*D);h=math.sqrt(max(0.,L1*L1-a*a));d=v/D
 bend=np.array([0.,0.,-1.]);bend-=d*np.dot(bend,d);bend/=np.linalg.norm(bend)
 return np.asarray(hip)+a*d+h*bend

def joined_legs(s,cfg,key):
 """Keep soles fixed and close static knee/ankle wedges by rigid insertion.

 The saved cube edge lengths are untouched. Knee and ankle rotation centers
 are placed inside their adjoining boxes. This is a static mounting solution,
 not a physiological bone-length or range-of-motion model.
 """
 pc=center(s['pelvis']);targetpc=pc+np.array(cfg['pelvis']);targetroll=cfg['pelvis_roll']
 legs=[]
 for side,sign,i in [('R',1,0),('L',-1,1)]:
  th,sh,ft=[s[f'leg_{side}_{part}'] for part in ('thigh','shin','foot')]
  hip=transformed_point(th['origin'],rotation(z=targetroll),pc,targetpc)
  ankle=np.array(ft['origin'])+[sign*cfg['stance'],0,cfg['step'][i]]
  L1=float(th['origin'][1]-sh['origin'][1]);L2=float(sh['origin'][1]-ft['origin'][1])
  knee=leg_ik(hip,ankle,L1,L2)
  theta=math.acos(np.clip(np.dot((knee-hip)/L1,(ankle-knee)/L2),-1,1))
  topoffset=np.array([[x-sh['origin'][0],0,z-sh['origin'][2]] for x,z in itertools.product((sh['from'][0],sh['to'][0]),(sh['from'][2],sh['to'][2]))])
  legs.append(dict(side=side,sign=sign,th=th,sh=sh,ft=ft,ankle=ankle,L1=L1,L2=L2,theta=theta,topoffset=topoffset))
 def geometry(values):
  drop,roll,kr,kl,ar,al=values;rp=rotation(z=roll);newpc=targetpc+[0,drop,0];out=[]
  for k,leg in enumerate(legs):
   hip=transformed_point(leg['th']['origin'],rp,pc,newpc)
   ki=(kr,kl)[k];ai=(ar,al)[k];ankle=leg['ankle']+[0,-ai,0]
   L1=leg['L1']-ki;L2=leg['L2'];v=ankle-hip;D=np.linalg.norm(v);d=v/D
   Dc=min(D,L1+L2-1e-9);a=(L1*L1-L2*L2+Dc*Dc)/(2*Dc);h=math.sqrt(max(0,L1*L1-a*a))
   bend=np.array([0.,0.,-1.]);bend-=d*np.dot(bend,d);bend/=np.linalg.norm(bend)
   knee=hip+a*d+h*bend;rt=align_down(knee-hip);rs=align_down(ankle-knee)
   n=rt@np.array([0.,1.,0.]);offs=leg['topoffset']@rs.T
   needk=max(0,.02-float(np.min(offs@n)));needa=max(0,.02+float(offs[:,1].max()))
   theta=math.acos(np.clip(np.dot((knee-hip)/np.linalg.norm(knee-hip),(ankle-knee)/np.linalg.norm(ankle-knee)),-1,1))
   out.append(dict(**leg,hip=hip,knee=knee,actual_ankle=ankle,Rth=rt,Rsh=rs,knee_inset=ki,ankle_inset=ai,needk=needk,needa=needa,actualtheta=theta,reach_error=max(0,D-L1-L2)))
  return rp,newpc,out
 if key=='upright':
  rp,newpc,out=geometry([0,targetroll,0,0,0,0])
  for leg in out:
   leg.update(hip=np.array(leg['th']['origin']),knee=np.array(leg['sh']['origin']),actual_ankle=np.array(leg['ft']['origin']),Rth=np.eye(3),Rsh=np.eye(3),actualtheta=0)
  return rp,newpc,out,{'extra_pelvis_drop_u':0,'actual_pelvis_roll_degrees':targetroll,'solver_residual_u':0}
 first=geometry([0,targetroll,0,0,0,0])[2]
 ks=[l['needk'] for l in first];aas=[l['needa'] for l in first]
 span=abs(legs[0]['th']['origin'][0]-legs[1]['th']['origin'][0])
 rollguess=targetroll+math.degrees((ks[1]+aas[1]-ks[0]-aas[0])/span)
 guess=[-max(k+a for k,a in zip(ks,aas)),rollguess,*ks,*aas]
 lower=[-3,-18,0,0,0,0];upper=[0,18,2,2,1,1]
 guess=np.maximum(np.array(lower)+1e-8,np.minimum(np.array(upper)-1e-8,guess))
 def residual(values):
  _,_,out=geometry(values);res=[]
  for l in out:res.extend([l['knee_inset']-l['needk'],l['ankle_inset']-l['needa'],(l['actualtheta']-l['theta'])*4,l['reach_error']*10])
  return res
 sol=least_squares(residual,guess,bounds=(lower,upper),xtol=1e-12,ftol=1e-12,gtol=1e-12,max_nfev=200)
 rp,newpc,out=geometry(sol.x)
 err=float(np.max(np.abs(residual(sol.x))))
 if err>1e-6:raise AssertionError(('static joint placement did not converge',key,sol.x,err))
 return rp,newpc,out,{'extra_pelvis_drop_u':float(sol.x[0]),'actual_pelvis_roll_degrees':float(sol.x[1]),'solver_residual_u':err}

def build_posture(source_model,sex,key,body_case):
 s=els(source_model);j=copy.deepcopy(source_model);e=els(j);cfg=POSES[key]
 # The posture input never changes an element's local edge lengths.
 pc=center(s['pelvis']);Rp,newpc,legs,leg_mount=joined_legs(s,cfg,key)
 transform_part(e['pelvis'],Rp,pc,newpc)
 legrows={}
 for leg in legs:
  side,sign=leg['side'],leg['sign'];th,sh,ft=leg['th'],leg['sh'],leg['ft']
  hip,knee,ankle=leg['hip'],leg['knee'],leg['actual_ankle']
  transform_part(e[th['name']],leg['Rth'],th['origin'],hip)
  transform_part(e[sh['name']],leg['Rsh'],sh['origin'],knee)
  transform_part(e[ft['name']],rotation(y=-sign*cfg['toe']),ft['origin'],leg['ankle'])
  legrows[side]={'hip_u':clean(hip),'knee_u':clean(knee),'ankle_u':clean(ankle),
   'knee_bend_degrees':round(math.degrees(leg['actualtheta']),8),
   'knee_attachment_inset_u':float(leg['knee_inset']),'ankle_attachment_inset_u':float(leg['ankle_inset'])}
 # Independent rigid torso segments; small shared-joint overlap prevents slit gaps.
 bent=key!='upright';inset=.04 if bent else 0
 abpivot=np.array([0,s['abdomen']['from'][1],0.]);abtop=np.array([0,s['abdomen']['to'][1],0.])
 abnew=transformed_point([0,s['pelvis']['to'][1],0],Rp,pc,newpc)
 Ra=rotation(x=cfg['abdomen_pitch'],z=cfg['torso_roll'])
 parent_normal=Rp@np.array([0.,1.,0.])
 bottom_offsets=np.array([[x,0,z] for x,z in itertools.product((s['abdomen']['from'][0],s['abdomen']['to'][0]),(s['abdomen']['from'][2],s['abdomen']['to'][2]))])
 waist_inset=max(.04,.02+float(np.max((bottom_offsets@Ra.T)@parent_normal))) if bent else 0
 abnew-=parent_normal*waist_inset
 transform_part(e['abdomen'],Ra,abpivot,abnew)
 chpivot=np.array([0,s['chest']['from'][1],0.]);chnew=transformed_point(abtop,Ra,abpivot,abnew)+[0,-(.04 if key=='imposing' else 0),0]
 Rc=rotation(x=cfg['chest_pitch'],z=cfg['torso_roll'])
 if key=='imposing':chnew+=np.array([0,0,-.40])
 for name in ['chest']+[n for n in s if n.startswith('breast_')]:transform_part(e[name],Rc,chpivot,chnew)
 neckbase=transformed_point([0,s['chest']['to'][1],0],Rc,chpivot,chnew)+[0,-(.06 if bent else 0),0]
 neckold=np.array([0,s['neck']['from'][1],0.])
 for name in ('neck','head'):transform_part(e[name],np.eye(3),neckold,neckbase)
 for side,sign in [('R',1),('L',-1)]:
  shoulder=np.array(s[f'arm_{side}_upper']['origin']);newshoulder=transformed_point(shoulder,Rc,chpivot,chnew)
  newshoulder+=np.array([sign*(.03 if bent else 0),-cfg['shoulder_drop'],cfg['shoulder_back']])
  extra=rotation(x=cfg['arm_forward'],z=sign*cfg['arm_spread'])
  armnames=[n for n in s if n.startswith(f'arm_{side}_') or n.startswith(f'hand_{side}_')]
  for name in armnames:transform_part(e[name],extra@Rc,shoulder,newshoulder)
  elbow=np.array(e[f'arm_{side}_lower']['origin'])
  for name in [n for n in armnames if n!=f'arm_{side}_upper']:
   transform_part(e[name],rotation(x=cfg['elbow']),elbow,elbow)
 # Close actual mating-face gaps, not just some SAT overlap. These translations
 # preserve every saved cuboid and are recorded as static mounting insertions.
 seam_mounts=[]
 def down_group(names,amount,why):
  if amount<=1e-8:return
  for name in names:
   transform_part(e[name],np.eye(3),[0,0,0],[0,-amount,0])
  seam_mounts.append({'joint':why,'downward_insertion_u':float(amount),'parts':list(names)})
 def gap(upper,lower):
  value=projected_joint_face_gap(e[upper],e[lower])['maximum_air_gap_u']
  return max(0.,value or 0.)
 if bent:
  uppernames=[name for name in e if not name.startswith('leg_')]
  hipgap=max(gap('pelvis','leg_R_thigh'),gap('pelvis','leg_L_thigh'))
  if hipgap>1e-6:down_group(uppernames,hipgap+.01,'pelvis / thigh faces')
  waistgap=gap('abdomen','pelvis')
  if waistgap>1e-6:down_group([n for n in uppernames if n!='pelvis'],waistgap+.01,'abdomen / pelvis faces')
  chestnames=[n for n in uppernames if n not in ('abdomen','pelvis')]
  chestgap=gap('chest','abdomen')
  if chestgap>1e-6:down_group(chestnames,chestgap+.01,'chest / abdomen faces')
  neckgap=gap('neck','chest')
  if neckgap>1e-6:down_group(['neck','head'],neckgap+.01,'neck / chest faces')
  for side in ('R','L'):
   upper=e[f'arm_{side}_upper'];lower=e[f'arm_{side}_lower'];normal=rot(upper)[:,1]
   o=np.asarray(upper['origin']);bottom=o+rot(upper)@(np.array([(upper['from'][0]+upper['to'][0])/2,upper['from'][1],(upper['from'][2]+upper['to'][2])/2])-o)
   lo=np.asarray(lower['origin']);rlo=rot(lower)
   pts=np.array([[x,lower['to'][1],z] for x,z in itertools.product((lower['from'][0],lower['to'][0]),(lower['from'][2],lower['to'][2]))])
   pts=(pts-lo)@rlo.T+lo;extra=max(0.,.01-float(np.min((pts-bottom)@normal)))
   if extra>1e-8:
    for name in [n for n in e if n==f'arm_{side}_lower' or n.startswith(f'hand_{side}_')]:transform_part(e[name],np.eye(3),[0,0,0],normal*extra)
    seam_mounts.append({'joint':side+' elbow faces','axial_insertion_u':extra})
 pid=f'posture-{sex}-{body_case}-{key}'
 j['name']=f'LifeRP {VERSION} {pid} / {cfg["label"]}'
 j['model_identifier']=pid.replace('-','_').lower()+'_body_r3'
 head=e['head'];eye=center(head)+np.array([0,size(head)[1]*.13,-size(head)[2]/2-.01])
 soles={}
 for side in ('R','L'):
  vv=vertices(e[f'leg_{side}_foot']);sole=vv[np.isclose(vv[:,1],vv[:,1].min(),atol=1e-8)]
  soles[side]={'corners_u':clean(sole),'min_y_u':float(sole[:,1].min()),'max_y_u':float(sole[:,1].max()),'flat_on_floor':bool(np.max(np.abs(sole[:,1]))<1e-8),'support_label_ja':('主に支える右足' if side=='R' else '軽く添える左足') if key=='weight_shift' else ('後ろで支える左足' if side=='L' and key=='braced' else '接地して支える足')}
 jointrows=[]
 for a,b in required_joints(e):
  ov=sat_overlap(e[a],e[b]);cd=contact_dimension(e[a],e[b])
  jointrows.append({'parts':[a,b],'sat_overlap_u':ov,'contact_dimension':cd,'connected':ov>=-1e-7 and cd>=2})
 dmax=max(float(np.abs(size(e[n])-size(s[n])).max()) for n in s)
 identity=all(e[n]['uuid']==s[n]['uuid'] and e[n]['faces']==s[n]['faces'] for n in s)
 texture=j['textures']==source_model['textures'] and j['resolution']==source_model['resolution']
 required={frozenset(x) for x in required_joints(e)}
 collisions=[]
 for a,b in itertools.combinations(e,2):
  ov=sat_overlap(e[a],e[b]);old=sat_overlap(s[a],s[b])
  if ov>1e-6 and (old<=1e-6 or ov>old+1e-4) and frozenset([a,b]) not in required:
   collisions.append({'parts':[a,b],'source_sat_u':old,'posture_sat_u':ov})
 fwd=rot(head)@np.array([0.,0.,-1.]);world=np.concatenate([vertices(x) for x in e.values()])
 status='PASS' if dmax<1e-9 and identity and texture and np.allclose(fwd,[0,0,-1],atol=1e-10) and all(v['flat_on_floor'] for v in soles.values()) and all(v['connected'] for v in jointrows) and not collisions else 'FAIL'
 audit={'status':status,'max_local_dimension_error_u':dmax,'UUID_and_UV_unchanged':identity,'embedded_texture_unchanged':texture,'head_forward_world':clean(fwd),'head_rotation_world_degrees':head['rotation'],'sole_contacts':soles,'required_joints':jointrows,'new_or_deeper_nonjoint_contacts':collisions,'no_new_or_deeper_nonjoint_contacts':not collisions,'static_joint_mounts':{**leg_mount,'additional_mating_face_insertions':seam_mounts,'waist_attachment_inset_u':waist_inset,'R_knee_inset_u':legrows['R']['knee_attachment_inset_u'],'L_knee_inset_u':legrows['L']['knee_attachment_inset_u'],'R_ankle_inset_u':legrows['R']['ankle_attachment_inset_u'],'L_ankle_inset_u':legrows['L']['ankle_attachment_inset_u']},'static_scope':'Local dimensions, horizontal gaze and geometric contact checks; not physical COM or motion validation.','world_bbox_u':[clean(world.min(0)),clean(world.max(0))]}
 state,changed,look=EXPLANATIONS[key]
 row={'id':pid,'sex':sex,'body_case':body_case,'posture_key':key,'label_ja':cfg['label'],'parameters':cfg,'source_body_case':sex+'-'+body_case,'explanation_ja':{'状態':state,'変えたもの':changed,'揃えたもの':'同じ体格・身長・骨格・筋肉量・体脂肪・バスト・箱寸法・無地。姿勢だけを変える。','見るところ':look},'support_label_ja':cfg['support'],'landmarks':{'head_center_u':clean(center(head)),'chest_center_u':clean(center(e['chest'])),'shoulder_midpoint_u':clean((np.array(e['arm_R_upper']['origin'])+e['arm_L_upper']['origin'])/2),'R_shoulder_u':e['arm_R_upper']['origin'],'L_shoulder_u':e['arm_L_upper']['origin'],'pelvis_center_u':clean(center(e['pelvis'])),'eye_origin_u':clean(eye),'eye_forward_vector':[0,0,-1],**{side+'_'+k:v for side,data in legrows.items() for k,v in data.items()}},'audit':audit}
 return j,row

def current_sources(standards_only=False):
 mf=EDITION/'data/cases.json'
 source=read(mf) if mf.exists() else read(R2/'data/cases.json');root=EDITION if mf.exists() else R2
 c={x['id']:x for x in source['cases']}
 return [(sex,body,(root/c[sex+'-'+body]['models']['measurement']).resolve()) for sex in ('M','F') for body in (('standard',) if standards_only else ('standard','lean','flesh-high'))]

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--standards-only',action='store_true');args=ap.parse_args()
 rows=[];jobs=[]
 for sex,body,sourcepath in current_sources(args.standards_only):
  originalsha=sha(sourcepath);source=read(sourcepath)
  for key in POSES:
   model,row=build_posture(source,sex,key,body);path=EDITION/'models'/(row['id']+'.bbmodel');write(path,model)
   row.update(source_model=str(sourcepath.relative_to(EDITION.parent)),source_sha256=originalsha,model_path=str(path.relative_to(EDITION)),model_sha256=sha(path))
   rows.append(row);jobs.append({'id':row['id'],'model_path':str(path.relative_to(REPO)),'pose':'static_posture','views':['front','side']})
  assert sha(sourcepath)==originalsha
 write(EDITION/'data/postures.json',{'version':VERSION,'type':'static_posture_comparison','pose_model_count':len(rows),'body_case_count_added':0,'unit':'1 block = 1 m = 16 u','coordinates':'+Y up; -Z front; Y=0 floor','scope':'Six static postures on both sexes and three saved body cases; visual support only, no physical COM or movement validation.','comparison_controls':'All local box dimensions, UUIDs, face UVs and textures unchanged; upright measurement and T files remain separate.','poses':rows,'jobs':jobs})
 write(EDITION/'proof/posture-audit.json',{'version':VERSION,'status':'PASS' if all(x['audit']['status']=='PASS' for x in rows) else 'FAIL','pose_model_count':len(rows),'models':[{'id':r['id'],'source_model':r['source_model'],'source_sha256':r['source_sha256'],'model_path':r['model_path'],'model_sha256':r['model_sha256'],**r['audit']} for r in rows]})
 print(json.dumps({'count':len(rows),'failed':[r['id'] for r in rows if r['audit']['status']!='PASS'],'contacts':{r['id']:r['audit']['new_or_deeper_nonjoint_contacts'] for r in rows if r['audit']['new_or_deeper_nonjoint_contacts']}},ensure_ascii=False))

if __name__=='__main__':main()
