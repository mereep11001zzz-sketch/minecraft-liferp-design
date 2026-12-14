
import whole as w, core as g, form as f
import numpy as np, json, math, sys, itertools
from check import depth
from scipy.spatial.transform import Rotation
N=np.array
base={s:w.model(s,'idle',.0)[0] for s in 'FM'}
part={s:f.obj(base[s]) for s in 'FM'}
labels={'neck':'首を左右に回す','twist':'足を固定して胸をひねる','bow':'前屈・反らす','side':'左右へ倒す','frontarm':'肩から腕を前に上げる','sidearm':'肩から腕を横に上げる','elbow':'肘を曲げて前腕を返す','hip':'股関節から脚を上げる','hipside':'脚を横に開く','turn':'踏み替えて全身を回す','combo':'胸をひねりながら手を伸ばす'}
angles={'neck':55,'twist':30,'bow':35,'side':22,'frontarm':146,'sidearm':126,'elbow':108,'hip':58,'hipside':28,'turn':90,'combo':38}
two={'neck','twist','bow','side'}
arms={'frontarm','sidearm','elbow','combo'}
torso={'abdomen','chest','neck','head','breast_R','breast_L'}
hands=lambda n,j:n.startswith(j) and (n.endswith('palm') or len(n)==3)
arm=lambda n,j:n in ('upper'+j,'lower'+j) or hands(n,j)
leg=lambda n,j:n in ('thigh'+j,'shin'+j,'foot'+j)
def end(a,k):return a[[1,2,5,6] if k else [0,3,4,7]].mean(0)
def joint(a,b):return (end(a,1)+end(b,0))*.5
def aff(z,key,R,c,new=None):
 if new is None:new=c
 return [((q-c)@R.T+new if key(n) else q,k,n) for q,k,n in z]
def chain(s,z,yaw=0,bend=0,side=0,neck=0):
 d=f.obj(z);kp=d['pelvis'].mean(0).copy();kp[2]=d['pelvis'][:,2].max()
 A=f.Z(yaw*.42)@f.Y(bend*.51)@f.X(side*.55)
 zb=aff(z,lambda n:n=='abdomen',A,kp)
 c=d['abdomen'].mean(0).copy();c[2]=d['abdomen'][:,2].max()
 C=(c-kp)@A.T+kp
 B=f.Z(yaw)@f.Y(bend)@f.X(side)
 wb=aff(z,lambda n:(n in torso and n!='abdomen') or arm(n,'R') or arm(n,'L'),B,c,C)
 wa=[((f.obj(zb)[n] if n=='abdomen' else v),col,n) for v,col,n in wb]
 # Head turns at the actual neck connection, with a small independent countertilt.
 dh=d['neck'].mean(0).copy();dh[2]=d['neck'][:,2].max()
 hh=(dh-c)@B.T+C;local=B@f.Z(neck)@f.Y(-bend*.20)@B.T
 return aff(wa,lambda n:n=='head',local,hh)
def motion(s,k,v):
 z=base[s];d=part[s];H=w.L01[s]
 if k=='turn':return w.model(s,'turn',float(v))[0]
 if k=='neck':
  c=d['neck'].mean(0).copy();c[2]=d['neck'][:,2].max()
  return aff(z,lambda n:n=='head',f.Z(55*v),c)
 if k=='twist':return chain(s,z,yaw=30*v,neck=-6*v)
 if k=='bow':return chain(s,z,bend=(35 if v>=0 else 19)*v)
 if k=='side':return chain(s,z,side=22*v)
 if k=='combo':
  z=chain(s,z,yaw=29*v,bend=12*v,side=-5*v,neck=8*v);d=f.obj(z)
  c=end(d['upperR'],0)
  return aff(z,lambda n:arm(n,'R'),f.Y(-65*v)@f.Z(38*v),c)
 if k in ('frontarm','sidearm'):
  c=end(d['upperR'],0)
  B=f.Y(-146*v)@f.Z(-5*v) if k=='frontarm' else f.X(-126*v)
  return aff(z,lambda n:arm(n,'R'),B,c)
 if k=='elbow':
  C=end(d['upperR'],0)
  z=aff(z,lambda n:arm(n,'R'),f.Y(-26*v),C)
  d=f.obj(z);c=joint(d['upperR'],d['lowerR'])
  # Pre-existing neutral bend is retained; add flexion up to the target total.
  ea=w.unit(end(d['upperR'],1)-end(d['upperR'],0));eb=w.unit(end(d['lowerR'],1)-end(d['lowerR'],0))
  e0=float(np.degrees(np.arccos(np.clip(ea@eb,-1,1))))
  pole=w.unit(np.cross(ea,eb))
  if np.linalg.norm(pole)<.1:pole=N([0.,-1,0])
  R=Rotation.from_rotvec(pole*np.radians((108-e0)*v)).as_matrix()
  z=aff(z,lambda n:n=='lowerR' or hands(n,'R'),R,c)
  d=f.obj(z);c=end(d['lowerR'],0);direction=w.unit(end(d['lowerR'],1)-c)
  R=Rotation.from_rotvec(direction*np.radians(48*v)).as_matrix()
  return aff(z,lambda n:n=='lowerR' or hands(n,'R'),R,c)
 if k in ('hip','hipside'):
  # Pelvis and planted left foot remain fixed. Only the right chain moves.
  C=end(d['thighR'],0)
  Q=f.Y(-58*v)@f.Z(-8*v) if k=='hip' else f.X(-28*v)@f.Z(-10*v)
  z=aff(z,lambda n:leg(n,'R'),Q,C)
  if k=='hip':
   d=f.obj(z);knee=joint(d['thighR'],d['shinR'])
   z=aff(z,lambda n:n in ('shinR','footR'),f.Y(62*v),knee)
  return z
 return z

def standard(s):
 out=[]
 for n,q in w.RIG[s].items():
  if n.startswith('hand'):col=(218,167,104)
  elif n.startswith('leg'):col=(110,141,174)
  elif n.startswith('arm'):col=(129,157,181)
  else:col=(165,184,206)
  out.append((q,col,n))
 return out
def measure(s):
 e={a['name']:a for a in g.E[s]};q=w.RIG[s]
 pos=lambda n:N(e[n]['origin'],float)
 lk=lambda a,b:float(np.linalg.norm(pos(a)-pos(b)))
 h=float(q['head'][:,2].max())
 head=float(np.ptp(q['head'][:,2]))
 return {'height':h,'head':head,'heads':h/head,
 'arm':[lk('arm_R_upper','arm_R_lower'),lk('arm_R_lower','hand_R_palm')],
 'leg':[lk('leg_R_thigh','leg_R_shin'),lk('leg_R_shin','leg_R_foot')],
 'torso_width':[float(np.ptp(q[n][:,1])) for n in ['chest','abdomen','pelvis']],
 'torso_depth':[float(np.ptp(q[n][:,0])) for n in ['chest','abdomen','pelvis']]}
def connected(s):
 return [('head','neck'),('neck','chest'),('chest','abdomen'),('abdomen','pelvis')]+[(a+b,c+b) for b in 'RL' for a,c in [('thigh','shin'),('shin','foot'),('upper','lower')]]+[(j+'palm','lower'+j) for j in 'RL']
def typical_block(n):
 return not (hands(n,'L') or hands(n,'R')) or n.endswith('palm')
def check(s,k,v):
 out=motion(s,k,v); d=f.obj(out); A=[]; D=[]
 for a,b in connected(s):
  val=depth(d[a],d[b])
  if val<-.018:D.append((a,b,float(-val)))
 permits={frozenset((a,b)) for a,b in connected(s)}
 for j in 'RL':
  for n,m in [('pelvis','thigh'+j),('upper'+j,'chest'),('upper'+j,'neck'),('upper'+j,'breast_'+j),('breast_'+j,'chest'),('breast_'+j,'abdomen')]:
   permits.add(frozenset((n,m)))
 for ix,(a,c,n) in enumerate(out):
  for b,k0,m in out[ix+1:]:
   if frozenset((n,m)) in permits:continue
   if hands(n,n[0]) and hands(m,m[0]) and n[0]==m[0]:continue
   if hands(n,n[0]) and m=='lower'+n[0] or hands(m,m[0]) and n=='lower'+m[0]:continue
   # Test non-adjacent body or limb boxes and hand-body interference.
   pro=depth(a,b)
   if pro>.028:A.append((n,m,float(pro)))
 a0=d['footR'][:,2].min();a1=d['footL'][:,2].min()
 return A,D,[float(a0),float(a1)]
def rangefn(k):
 if k in two:return np.linspace(-1,1,121)
 return np.linspace(0,1,81)
def audit(s,k):
 out={}
 for v in rangefn(k):
  hits,gaps,feet=check(s,k,float(v))
  out[float(v)]={'hits':hits,'gaps':gaps,'feet':feet}
 lines={}
 for v,a in out.items():
  for mode in ['hits','gaps']:
   for n,m,k0 in a[mode]:
    key=mode+':'+n+'/'+m
    if key not in lines:lines[key]=[0.,None,None,0]
    D=lines[key];D[3]+=1
    if k0>D[0]:D[0]=k0;D[1]=round(v,4)
    if D[2] is None or abs(v)<abs(D[2]):D[2]=round(v,4)
 short=dict(sorted(lines.items(),key=lambda kv:-kv[1][0])[:20])
 return {'fail':sum(bool(x['hits'] or x['gaps']) for x in out.values()),'samples':len(out),'pairs':short,
 'min_foot':min(min(v['feet']) for v in out.values()),'fixed_contact_range':[min(x['feet'][1] for x in out.values()),max(x['feet'][1] for x in out.values())]}
if __name__=='__main__':
 s=sys.argv[1];results={}
 for k in labels:
  a=audit(s,k);results[k]=a;print(s,k,a['fail'],list(a['pairs'].items())[:4],a['min_foot'],flush=True)
 json.dump({'ratios':measure(s),'tests':results},open('rotation-'+s+'.json','w'),indent=2,ensure_ascii=False)

