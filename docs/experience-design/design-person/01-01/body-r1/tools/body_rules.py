#!/usr/bin/env python3
"""LifeRP 01-01 BODY-R1. Deterministic edits of the four frozen source files.

This is design-authoring tooling, not MOD code. No old adult candidate is read.
Coordinates are u, +Y up, -Z front. Original UUIDs and cube roles are retained.
"""
from __future__ import annotations
import base64, copy, hashlib, io, itertools, json, math
from pathlib import Path
import numpy as np
from PIL import Image

EDITION=Path(__file__).resolve().parents[1]
REPO=next(p for p in EDITION.parents if (p/'.git').exists())
SOURCE_ROOT=EDITION.parent/'roughs/b-m2-b-f2'
SOURCE_COMMIT='1475ccd6198ae43c02f816faca284fc6b1ed46e9'
VERSION='P01-01-BODY-R1'
SOURCE_HASHES={
 ('M','open'):'b172de19f8b5bddb18372699ad401a4dd117cb24bebc3909d6e0bf41820e567f',
 ('M','relaxed_down'):'e0b81a2fdb7497e9c93565ce30325cec3cf903ed9c056491f8dac3c9bc99c764',
 ('F','open'):'832dd18e650aaa377f89820830e60b76dcdae88a7ab7fb676019bf64dc5a055e',
 ('F','relaxed_down'):'3fee1e5c5dd6c6b06cd0a9f8261d0447d33fda75e35fea5926a557b38295d633'}
AXES=('height','shoulder','thorax','hip','leg_ratio','muscle','flesh')
FACES=('north','east','south','west','up','down')

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write_json(path,obj):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def source_path(sex,pose):
 v='v16' if sex=='M' else 'v17'
 return SOURCE_ROOT/v/'models'/f'LifeRP_B-{sex}2_{pose}_plain_{v}.bbmodel'
def source(sex,pose):
 p=source_path(sex,pose)
 assert sha(p)==SOURCE_HASHES[sex,pose],f'Frozen input changed: {p}'
 return json.loads(p.read_text())
def elems(j): return {e['name']:e for e in j['elements']}
def size(e):return np.array(e['to'],float)-np.array(e['from'],float)
def rot(e):
 x,y,z=np.radians(e.get('rotation',[0,0,0]));sx,cx=math.sin(x),math.cos(x);sy,cy=math.sin(y),math.cos(y);sz,cz=math.sin(z),math.cos(z)
 return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def corners(e):
 a=np.array(e['from']);b=np.array(e['to']);o=np.array(e['origin'])
 pts=np.array(list(itertools.product(*zip(a,b))))
 return (pts-o)@rot(e).T+o
def clean(v):return [round(float(x),12) for x in v]
def relocate(e,o,scales=(1,1,1)):
 old=np.array(e['origin']);o=np.array(o);scales=np.array(scales)
 for k in ('from','to'):e[k]=clean(o+(np.array(e[k])-old)*scales)
 e['origin']=clean(o)
def set_box(e,x0,x1,y0,y1,z0,z1):
 old=np.array(e['origin']);a=np.array(e['from']);b=np.array(e['to'])
 # Preserve the original fractional pivot within the box, including off-centre pivots.
 f=(old-a)/(b-a);n=np.array([x0,y0,z0]);d=np.array([x1,y1,z1])-n
 e['from']=clean(n);e['to']=clean(n+d);e['origin']=clean(n+d*f)
def asym(v,negative,positive):return v*(positive if v>=0 else negative)

# Numeric design anchors. They are intentionally NOT anthropometric observations.
# age,H,head,neck,chest,abdomen,pelvis,foot,frame,limb,hand,footXZ,breast_exposure
AGE_ROWS={
 'M':[
 [0,8.0,3.0,.25,1.20,1.00,.60,.35,.38,.38,.30,.35,0],
 [0.5,10.8,3.8,.30,1.65,1.25,.75,.45,.47,.47,.40,.45,0],
 [3,15.2,4.8,.45,2.10,1.80,.95,.65,.57,.58,.56,.61,0],
 [6,19.2,5.1,.55,2.60,2.30,1.10,.85,.65,.66,.67,.73,0],
 [10,22.4,5.5,.65,3.00,2.60,1.25,.95,.76,.77,.79,.85,0],
 [16,28.4,5.9,.80,3.70,3.10,1.50,1.15,.96,.96,.97,.98,0],
 [25,29.6,6.0,.80,3.80,3.20,1.50,1.20,1,1,1,1,0],
 [70,29.6,6.0,.80,3.80,3.20,1.50,1.20,1,1,1,1,0],
 [100,29.6,6.0,.80,3.80,3.20,1.50,1.20,1,1,1,1,0]],
 'F':[
 [0,7.84,3.0,.25,1.15,.95,.60,.34,.40,.39,.31,.36,0],
 [0.5,10.6,3.8,.30,1.60,1.20,.75,.45,.49,.48,.41,.46,0],
 [3,15.0,4.7,.45,2.05,1.80,.95,.65,.59,.59,.57,.62,0],
 [6,19.0,5.0,.55,2.50,2.30,1.10,.80,.67,.67,.68,.74,0],
 [10,22.4,5.4,.65,2.90,2.60,1.25,.95,.78,.78,.80,.86,0],
 [16,27.6,5.7,.80,3.50,3.00,1.50,1.05,.97,.97,.98,.99,.82],
 [25,28.4,5.8,.80,3.60,3.00,1.50,1.10,1,1,1,1,1],
 [70,28.4,5.8,.80,3.60,3.00,1.50,1.10,1,1,1,1,1],
 [100,28.4,5.8,.80,3.60,3.00,1.50,1.10,1,1,1,1,1]]}
AGE_KEYS=('age','H','head','neck','chest','abdomen','pelvis','foot','frame','limb','hand','footXZ','breast')

def age_values(sex,age):
 if not 0<=age<=100:raise ValueError('age outside design domain [0,100]')
 rows=AGE_ROWS[sex]
 for a,b in zip(rows,rows[1:]):
  if a[0]<=age<=b[0]:
   t=(age-a[0])/(b[0]-a[0]);return dict(zip(AGE_KEYS,[x+(y-x)*t for x,y in zip(a,b)]))
 raise ValueError(age)

def height_span(age):
 # Low/high excursions from the design anchor, u. Linear interpolation.
 rows=[(0,.6,.6),(.5,.8,.8),(3,1.2,1.2),(6,1.6,1.6),(10,2,2),(16,2.8,2.4),(25,3.2,2.4),(100,3.2,2.4)]
 for a,b in zip(rows,rows[1:]):
  if a[0]<=age<=b[0]:
   t=(age-a[0])/(b[0]-a[0]);return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))

def physical_parameters(sex,age,values):
 if set(values)-set(AXES):raise ValueError('unknown independent axis')
 p={k:float(values.get(k,0)) for k in AXES}
 if any(not math.isfinite(v) or abs(v)>1 for v in p.values()):raise ValueError('axis outside [-1,1]; no silent clamping')
 a=age_values(sex,age);lo,hi=height_span(age);dh=p['height']*(hi if p['height']>=0 else lo)
 original=source(sex,'open');b=elems(original);adultH=29.6 if sex=='M' else 28.4
 # Lengths/widths are separate. Height changes no head, hand, foot or X/Z dimension.
 arm_factor=(a['H']-a['head'])/(adultH-size(b['head'])[1])
 leg_delta=.8*arm_factor*p['leg_ratio']
 chestH=a['chest']+.20*dh-.40*leg_delta
 abdomenH=a['abdomen']+.20*dh-.60*leg_delta
 H=a['H']+dh
 leg_total=H-a['head']-a['neck']-chestH-abdomenH-a['pelvis']-a['foot']
 original_leg=size(b['leg_R_thigh'])[1]+size(b['leg_R_shin'])[1]
 thighH=leg_total*size(b['leg_R_thigh'])[1]/original_leg
 shinH=leg_total-thighH
 upperL=(b['arm_R_upper']['origin'][1]-b['arm_R_upper']['from'][1])*arm_factor+.225*dh
 lowerL=size(b['arm_R_lower'])[1]*arm_factor+.225*dh
 # Age changes the allowed physical excursion, but normalized independent inputs remain separate.
 muscle_envelope=float(np.interp(age,[0,3,6,10,16,25,100],[.15,.15,.25,.45,.8,1,1]))
 g=a['limb'];m=p['muscle']*muscle_envelope;f=p['flesh'];skeletal= a['frame']
 result=dict(a=a,p=p,H=H,dh=dh,arm_factor=arm_factor,muscle_envelope=muscle_envelope,chestH=chestH,abdomenH=abdomenH,
  thighH=thighH,shinH=shinH,upperL=upperL,lowerL=lowerL,
  chestW=size(b['chest'])[0]*skeletal+.8*skeletal*p['shoulder'],
  chestD=size(b['chest'])[2]*skeletal+.5*skeletal*p['thorax']+g*(.4*m+.3*f),
  abdomenW=size(b['abdomen'])[0]*skeletal+g*.7*f,
  abdomenD=size(b['abdomen'])[2]*skeletal+g*.75*f,
  pelvisW=size(b['pelvis'])[0]*skeletal*(1+.12*p['hip'])+g*.35*f,
  pelvisD=size(b['pelvis'])[2]*skeletal+g*.4*f,
  hip_scale=skeletal*(1+.12*p['hip']),
  upperW=size(b['arm_R_upper'])[0]*g+g*(asym(m,.25,.45)+asym(f,.1,.18)),
  upperD=size(b['arm_R_upper'])[2]*g+g*(asym(m,.25,.45)+asym(f,.15,.25)),
  lowerW=size(b['arm_R_lower'])[0]*g+g*(.25*m+.1*f),
  lowerD=size(b['arm_R_lower'])[2]*g+g*(asym(m,.20,.25)+asym(f,.1,.15)),
  thighWExtra=g*(asym(m,.28,.40)+asym(f,.30,.50)),
  thighDExtra=g*(asym(m,.25,.45)+asym(f,.25,.55)),
  shinWExtra=g*(.20*m+.15*f),shinDExtra=g*(.25*m+.15*f))
 return result

def derive(sex,pose,age=25,**axes):
 """Read the actual pose file and change only documented dimensions/anchors."""
 if pose=='relaxed_down' and age<3:raise ValueError('M10 starts at age3; younger axial/supine measurement uses the actual open source')
 src=source(sex,pose);j=copy.deepcopy(src);b=elems(src);e=elems(j)
 v=physical_parameters(sex,age,axes);a=v['a'];p=v['p']
 if age==25 and not any(p.values()):return j,v
 # Body stack is rebuilt by transforming the original boxes; same names/UUIDs/faces.
 foot=a['foot'];knee=foot+v['shinH'];hip=knee+v['thighH'];waist=hip+a['pelvis'];chest_bottom=waist+v['abdomenH'];neck_bottom=chest_bottom+v['chestH'];head_bottom=neck_bottom+a['neck']
 set_box(e['head'],-a['head']/2,a['head']/2,head_bottom,v['H'],-a['head']/2,a['head']/2)
 neckw=size(b['neck'])[0]*a['frame'];neckd=size(b['neck'])[2]*a['frame']
 set_box(e['neck'],-neckw/2,neckw/2,neck_bottom,head_bottom,-neckd/2,neckd/2)
 for name,w,d,y0,y1 in [('chest',v['chestW'],v['chestD'],chest_bottom,neck_bottom),('abdomen',v['abdomenW'],v['abdomenD'],waist,chest_bottom),('pelvis',v['pelvisW'],v['pelvisD'],hip,waist)]:set_box(e[name],-w/2,w/2,y0,y1,-d/2,d/2)
 for side,sign in [('R',1),('L',-1)]:
  th=e[f'leg_{side}_thigh'];old=b[th['name']]
  inner=.2*v['hip_scale'];outer=abs(old['to' if sign>0 else 'from'][0])*v['hip_scale']+v['thighWExtra']
  td=size(old)[2]*a['limb']+v['thighDExtra']
  set_box(th,inner if sign>0 else -outer,outer if sign>0 else -inner,knee,hip,-td/2,td/2)
  hipx=b[f'leg_{side}_thigh']['origin'][0]*v['hip_scale']
  th['origin']=clean([hipx,hip,0])
  for part,y0,y1,sx,sz in [('shin',foot,knee,a['limb'],a['limb']),('foot',0,foot,a['footXZ'],a['footXZ'])]:
   name=f'leg_{side}_{part}';old=b[name];new=e[name]
   dx=size(old)[0]*sx+(v['shinWExtra'] if part=='shin' else 0)
   dz=size(old)[2]*sz+(v['shinDExtra'] if part=='shin' else 0)
   ox=old['origin'][0];cx=hipx+((old['from'][0]+old['to'][0])/2-ox)*sx
   cz=((old['from'][2]+old['to'][2])/2)*sz
   set_box(new,cx-dx/2,cx+dx/2,y0,y1,cz-dz/2,cz+dz/2);new['origin']=clean([hipx,y1,0])
  # Keep source pose rotations. Attachment offsets scale with the arm length,
  # not frame width, which prevents child T-shoulder gaps.
  upper=b[f'arm_{side}_upper'];lower=b[f'arm_{side}_lower'];palm=b[f'hand_{side}_palm']
  oldL=np.linalg.norm(np.array(lower['origin'])-upper['origin'])
  direction=(np.array(lower['origin'])-upper['origin'])/oldL
  attachment_offset=abs(upper['origin'][0])-size(b['chest'])[0]/2
  shoulder=np.array([sign*(v['chestW']/2+attachment_offset*(v['upperL']/oldL)),neck_bottom-(b['chest']['to'][1]-upper['origin'][1])*(a['chest']/size(b['chest'])[1]),0])
  elbow=shoulder+direction*v['upperL'];wrist=elbow+direction*v['lowerL']
  relocate(e[upper['name']],shoulder,[v['upperW']/size(upper)[0],v['upperL']/oldL,v['upperD']/size(upper)[2]])
  relocate(e[lower['name']],elbow,[v['lowerW']/size(lower)[0],v['lowerL']/size(lower)[1],v['lowerD']/size(lower)[2]])
  for name,old in b.items():
   if name.startswith(f'hand_{side}_'):
    neworigin=wrist+(np.array(old['origin'])-palm['origin'])*a['hand']
    relocate(e[name],neworigin,[a['hand']]*3)
 if sex=='F':
  # Child chest adjuncts remain positive cubes inside the chest, with the same
  # UUIDs. No external adult chest prominence is applied to infants/children.
  for side,sign in [('R',1),('L',-1)]:
   name=f'breast_{side}';old=b[name];new=e[name];t=a['breast']
   chest_scale=v['chestW']/size(b['chest'])[0]
   if t==0:
    w=v['chestW']/2-.10*a['frame'];h=min(v['chestH']*.8,1.8*a['frame']);d=.08*a['frame']
    center=np.array([sign*v['chestW']/4,chest_bottom+v['chestH']*.55,-v['chestD']/2+d])
    new['from']=clean(center-[w/2,h/2,d/2]);new['to']=clean(center+[w/2,h/2,d/2]);new['origin']=clean(center);new['rotation']=[0,0,0]
   else:
    # Continuous emergence from contained child slot; no topology switch.
    adult_new=copy.deepcopy(old)
    oy=chest_bottom+(old['origin'][1]-b['chest']['from'][1])*(v['chestH']/size(b['chest'])[1])
    oz=old['origin'][2]-(v['chestD']-size(b['chest'])[2])/2
    relocate(adult_new,[old['origin'][0]*chest_scale,oy,oz],[chest_scale,v['chestH']/size(b['chest'])[1],a['frame']])
    w0=v['chestW']/2-.10*a['frame'];h0=min(v['chestH']*.8,1.8*a['frame']);d0=.08*a['frame']
    c0=np.array([sign*v['chestW']/4,chest_bottom+v['chestH']*.55,-v['chestD']/2+d0]);s0=np.array([w0,h0,d0])
    c1=(np.array(adult_new['from'])+adult_new['to'])/2;s1=size(adult_new)
    c=c0*(1-t)+c1*t;s=s0*(1-t)+s1*t
    new['from']=clean(c-s/2);new['to']=clean(c+s/2)
    new['origin']=clean(c0*(1-t)+np.array(adult_new['origin'])*t);new['rotation']=[-35*t,0,0]
 j['name']=f'LifeRP {sex} BODY-R1 {pose} age {age}';j['model_identifier']=f'liferp_{sex.lower()}_body_r1'
 return j,v

def seat_fixture(standing):
 """Static dimension jig only: horizontal thighs, vertical lower legs."""
 j=copy.deepcopy(standing);e=elems(j);shift=size(e['leg_R_thigh'])[1]
 for side in ('R','L'):
  th=e[f'leg_{side}_thigh'];hip=np.array(th['origin']);L=size(th)[1]
  th['rotation']=[90,0,0]
  for part in ('shin','foot'):
   ob=e[f'leg_{side}_{part}'];delta=np.array([0,L,-L])
   for k in ('from','to','origin'):ob[k]=clean(np.array(ob[k])+delta)
 for ob in j['elements']:
  for k in ('from','to','origin'):ob[k]=clean(np.array(ob[k])-[0,shift,0])
 # Static seating fit: keep lower limbs and foot support fixed. A deep thigh
 # needs the torso/pelvis lifted to avoid an abdomen-thigh intersection.
 lift=max(0.,size(e['leg_R_thigh'])[2]/2-size(e['pelvis'])[1])
 for ob in j['elements']:
  if not ob['name'].startswith('leg_'):
   for k in ('from','to','origin'):ob[k]=clean(np.array(ob[k])+[0,lift,0])
 j['name']+=' seated measurement fixture';return j

def supine_fixture(standing):
 """Rigidly rotate saved geometry, then place back/head support on Y=0."""
 from scipy.spatial.transform import Rotation
 j=copy.deepcopy(standing);R=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
 for ob in j['elements']:
  o=np.array(ob['origin']);new_o=R@o
  for k in ('from','to'):ob[k]=clean(np.array(ob[k])-o+new_o)
  ob['origin']=clean(new_o)
  ob['rotation']=clean(Rotation.from_matrix(R@rot(ob)).as_euler('xyz',degrees=True))
 low=min(corners(e)[:,1].min() for e in j['elements'])
 for ob in j['elements']:
  for k in ('from','to','origin'):ob[k]=clean(np.array(ob[k])-[0,low,0])
 j['name']+=' recumbent measurement fixture';return j

def pixel_budget(x):return max(1,int(math.floor(x+.5+1e-8)))
def face_size(e,face):
 x,y,z=size(e);return {'north':(x,y),'south':(x,y),'east':(z,y),'west':(z,y),'up':(x,z),'down':(x,z)}[face]

def atlas_layout(models):
 maxima={};templates={}
 for j in models:
  for e in j['elements']:
   for face in FACES:
    k=e['name']+'.'+face;templates[k]=e['faces'][face]['uv']
    wh=(8,8) if k=='head.north' else tuple(pixel_budget(v) for v in face_size(e,face))
    if k not in maxima:maxima[k]=wh
    else:maxima[k]=tuple(max(a,b) for a,b in zip(maxima[k],wh))
 head={k:{'xy':[min(templates[k][0],templates[k][2]),min(templates[k][1],templates[k][3])],'max_px':list(maxima[k])} for k in maxima if k.startswith('head.')}
 choices=[]
 for W in (48,64,80,96,112,128):
  slots=copy.deepcopy(head);x=1;y=18;rh=0
  for k in sorted(maxima):
   if k.startswith('head.'):continue
   w,h=maxima[k]
   if x+w+1>W:x=1;y+=rh+2;rh=0
   slots[k]={'xy':[x,y],'max_px':[w,h]};x+=w+2;rh=max(rh,h)
  H=int(math.ceil((y+rh+1)/16))*16
  choices.append((W*H,abs(math.log(W/H)),W,H,slots))
 _,_,W,H,slots=min(choices,key=lambda r:(r[0],r[1]))
 return {'version':'BODY-R1-UV1','width':W,'height':H,'padding_px':1,'spacing_px':2,'slots':slots,
 'algorithm':'head slots retained; body faces sorted; shelf packing, one clear border pixel; minimum area among widths 48/64/80/96/112/128, height multiple16',
 'candidates':[{'width':r[2],'height':r[3],'area':r[0]} for r in choices]}

def apply_atlas(j,layout,variant='plain'):
 j=copy.deepcopy(j);W,H=layout['width'],layout['height'];im=Image.new('RGBA',(W,H),(0,0,0,0));rows=[]
 for e in j['elements']:
  for face in FACES:
   k=e['name']+'.'+face;old=e['faces'][face]['uv'];u,v=layout['slots'][k]['xy'];wh=(8,8) if k=='head.north' else tuple(pixel_budget(z) for z in face_size(e,face));w,h=wh
   assert w<=layout['slots'][k]['max_px'][0] and h<=layout['slots'][k]['max_px'][1],k
   new=[u if old[0]<old[2] else u+w,v if old[1]<old[3] else v+h,u+w if old[0]<old[2] else u,v+h if old[1]<old[3] else v]
   e['faces'][face]['uv']=new;e['faces'][face]['texture']=0
   for py in range(v,v+h):
    for px in range(u,u+w):
     value=160 if variant=='plain' else (224 if (px+py)%2 else 80) if variant=='checker' else (80 if px==u or py==v else 216)
     im.putpixel((px,py),(value,value,value,255))
   phys=face_size(e,face);rows.append({'element':e['name'],'face':face,'old_uv':old,'uv':new,'size_u':list(phys),'pixels':[w,h],'u_per_px':[phys[0]/w,phys[1]/h]})
 buffer=io.BytesIO();im.save(buffer,format='PNG',optimize=True)
 tex=copy.deepcopy(j['textures'][0]);tex.update(name=f'BODY-R1-{variant}-{W}x{H}.png',width=W,height=H,uv_width=W,uv_height=H,source='data:image/png;base64,'+base64.b64encode(buffer.getvalue()).decode(),layers_enabled=False)
 j['textures']=[tex];j['resolution']={'width':W,'height':H}
 return j,rows,buffer.getvalue()

def geometry_delta(src,new):
 out=[];a=elems(src)
 for e in new['elements']:
  before=a[e['name']];changes={}
  for k in ('from','to','origin','rotation'):
   d=np.array(e[k])-before[k]
   if np.max(np.abs(d))>1e-8:changes[k]=clean(d)
  if changes:out.append({'element':e['name'],'size_before_u':clean(size(before)),'size_after_u':clean(size(e)),'size_delta_u':clean(size(e)-size(before)),'coordinate_delta':changes})
 return out

def cases():
 out=[]
 defs=[('standard','成人標準',{}),('lean','細身',{'muscle':-.7,'flesh':-1}),('muscle-high','筋肉の張り',{'muscle':1}),('flesh-high','肉付き',{'flesh':1}),
 ('height-low','低身長',{'height':-1}),('height-high','高身長',{'height':1}),
 ('shoulder-low','肩・胸郭幅 下限',{'shoulder':-1}),('shoulder-high','肩・胸郭幅 上限',{'shoulder':1}),
 ('thorax-low','胸郭奥行き 下限',{'thorax':-1}),('thorax-high','胸郭奥行き 上限',{'thorax':1}),
 ('hip-low','腰骨格幅 下限',{'hip':-1}),('hip-high','腰骨格幅 上限',{'hip':1}),
 ('leg-low','胴長側',{'leg_ratio':-1}),('leg-high','脚長側',{'leg_ratio':1}),
 ('muscle-low','筋肉量 下限',{'muscle':-1}),('flesh-low','肉付き 下限',{'flesh':-1}),
 ('tall-lean','高身長＋細身',{'height':1,'muscle':-.7,'flesh':-1}),
 ('short-strong','低身長＋がっしり',{'height':-1,'shoulder':1,'hip':1,'muscle':1,'flesh':.25}),
 ('mixed-edge','骨格＋量感の境界',{'thorax':-1,'hip':-.4,'muscle':.75,'flesh':.6})]
 for sex in ('M','F'):
  for key,label,params in defs:out.append({'id':sex+'-'+key,'sex':sex,'age':25,'label':label,'parameters':params,'role':'adult'})
  for age,label in [(.5,'乳児'),(3,'歩行幼児'),(6,'学童入口'),(10,'小学生'),(13,'中学生・補間'),(16,'高校生'),(70,'高齢者')]:
   params={'muscle':-.35,'flesh':.15} if age==70 else {}
   out.append({'id':sex+'-age-'+str(age).replace('.','p'),'sex':sex,'age':age,'label':label,'parameters':params,'role':'age'})
  for key,h,label in [('low',-1,'10歳・低身長端'),('high',1,'10歳・高身長端')]:
   out.append({'id':sex+'-age-10-'+key,'sex':sex,'age':10,'label':label,'parameters':{'height':h},'role':'age-height'})
 return out

