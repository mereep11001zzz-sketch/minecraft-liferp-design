
import core as g, form as f, moves as m
from check import depth
import numpy as np, json, math, itertools
from scipy.spatial import ConvexHull
N=np.array
X=f.X;Y=f.Y;Z=f.Z
W=N([[0,0,-1],[-1,0,0],[0,1,0]])
keys={'idle':'呼吸・重心移動','walk':'歩く → 止まる','run':'走る → 減速','turn':'踏み替えて向きを変える','balance':'片足で踏ん張る','crouch':'しゃがむ → 立つ','sit':'椅子に座る → 立つ','stair':'段差を上る','jump':'跳ぶ → 着地','press':'前に手を伸ばして押す','pick':'床の物に手を伸ばす','reflex':'手が当たって引く','lift':'両手を上げる → 下ろす'}
L01={'F':13.7,'M':14.3}
RIG={}
for s in 'FM':
 RIG[s]={a['name']:(g.raw(a)@W.T) for a in g.E[s]}
def unit(x):
 n=np.linalg.norm(x);return x/max(n,1e-12)
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def wave(t,a,b,c,d):return ease((t-a)/(b-a))*(1-ease((t-c)/(d-c)))
def traj(t,knots):
 for (a,p),(b,q) in zip(knots,knots[1:]):
  if t<=b:return N(p)+(N(q)-N(p))*ease((t-a)/(b-a))
 return N(knots[-1][1])
def shape(s,k,u):
 p=N(json.load(open(s+'-'+k+'.json'))['p'])
 return m.geom(s,k,p,u)[2:]
Hand={(s,k,u):shape(s,k,u/100) for s in 'FM' for k in ['relax','fist','point','pinch','up'] for u in range(101)}
def dims(s,part):
 return np.ptp(RIG[s][part],axis=0)
def ik(A,B,l1,l2,pole):
 d=B-A;r0=np.linalg.norm(d);u=unit(d) if r0>1e-6 else N([0,0,-1.])
 r=min(l1+l2-.0001,max(abs(l1-l2)+.0001,r0))
 q=pole-u*(pole@u)
 if np.linalg.norm(q)<1e-4:q=N([0,1.,0])-u*u[1]
 j=unit(q);a=(l1*l1-l2*l2+r*r)/(2*r)
 return A+u*a+j*math.sqrt(max(0,l1*l1-a*a)), A+u*r, abs(r-r0)
def segment(A,B,sizes,side):
 w,h,ov=sizes;Xv=unit(B-A);Yv=unit(side-Xv*(Xv@side))
 if np.linalg.norm(Yv)<.001:Yv=unit(np.cross([0,0,1],Xv))
 Zv=np.cross(Xv,Yv);M=N([Xv,Yv,Zv]).T
 q=g.box([-ov,-w/2,-h/2],[np.linalg.norm(B-A)+ov,w/2,h/2])@M.T+A
 return q
half={'F':1.65,'M':1.7}
def options(s,k,t):
 H=L01[s]; a=half[s]; v=0.;root=N([0.,0.,H-.26]);yaw=0.;tilt=0.;tw=0.;foot={1:(N([0.,a,0.]),0.,0.),-1:(N([0.,-a,0.]),0.,0.)}
 arm={1:(N([.25,a+2.12,H-.7]),'relax',.52),-1:(N([.25,-a-2.12,H-.7]),'relax',.52)}
 rect=[];support='feet'
 if k=='idle':
  root[1]=.39*np.sin(2*np.pi*t);root[2]+=.11*np.sin(4*np.pi*t);tilt=.9*np.sin(2*np.pi*t);tw=.12*np.sin(4*np.pi*t)
 if k in ('walk','run'):
  fast=k=='run'
  T=(t+.12*np.sin(np.pi*t) if fast else t)*4; st=min(3,int(T));p=T-st; j=1 if st%2==0 else -1;slen=3.25 if fast else 2.30
  old=max(0,st-1)*slen; goal=(st+1)*slen; stick=st*slen
  root[0]=(st+.52*p)*slen + .48*p*slen-.33*slen
  root[1]=(-j)*(.76 if fast else .58)*np.sin(np.pi*p)
  d=(.74 if fast else .32)
  root[2]-=d-.18*np.sin(np.pi*p)
  s0=ease((p-.05)/(.79 if fast else .88))
  loft=np.sin(np.pi*s0)*(2.25 if fast else 1.03)
  foot[-j]=(N([stick,-j*a,0]),0.,0.)
  foot[j]=(N([old+(goal-old)*s0,j*a,loft]),0.,11*np.sin(np.pi*s0)*(1-2*s0))
  if fast:
   flight=.46*max(0,np.sin(np.pi*(p-.67)/.23)) if .67<p<.90 and st<3 else 0.
   if flight:
    root[2]+=flight;foot[-j][0][2]=flight
   if st==3:
    b=ease((p-.64)/.36);root[2]-=.45*b
  tilt=12 if fast else 6
  for j2 in [-1,1]:
   sgn=j*j2;d=sgn*np.sin(np.pi*p)
   arm[j2]=(N([root[0]+(2.95 if fast else 2.20)*d,j2*(a+2.1),H-1.1+(2.38 if fast else .68)*abs(d)]),'fist' if fast else 'relax',.42)
 if k=='turn':
  a1=ease(t/.47);a2=ease((t-.53)/.47);yaw=90*(a1+a2)/2; root[2]-=.30*np.sin(np.pi*t); root[1]=.45*np.sin(2*np.pi*t)
  for j,p in [(1,a1),(-1,a2)]:
   R=Z(p*90);foot[j]=(R@N([0.,j*a,0.])+N([0.,0.,.91*np.sin(np.pi*p)]),p*90,0)
   foot[j][0][0]+=-j*1.32*p
   foot[j][0][1]+=.52*j*np.sin(np.pi*p)
   arm[j]=(Z(yaw)@arm[j][0],'relax',.52)
 if k=='balance':
  v=wave(t,.02,.25,.79,.98);fv=wave(t,.23,.42,.61,.79);root[1]=-1.80*v;root[2]-=.40*v;tilt=4*v
  foot[1]=(N([.65*fv,a+.56*fv,2.35*fv]),0.,-9*fv)
  for j in [-1,1]:arm[j]=(N([.4,j*(a+2.12+2.8*v),H-.7+2.0*v]),'relax',.30)
 if k in ('crouch','sit','pick'):
  v=wave(t,.03,.39,.65,1.); lowered={'crouch':4.10,'sit':5.85,'pick':8.5}[k]
  root+=N([(-1.04 if k=='sit' else -.52)*v,0.,-lowered*v]);tilt={'crouch':19.,'sit':13.,'pick':47.}[k]*v
  stride=1.27 if k=='sit' else .51
  for j in [-1,1]:
   foot[j]=(N([stride,j*a,0]),0.,0.)
   arm[j]=(N([.25+(2.2 if k!='pick' else 3.3)*v,j*(a+2.15-.24*v),H-.7-(3.2 if k=='sit' else 2.8)*v]),'relax',.44)
  if k=='sit':
   z=H-.26-lowered
   rect.append((g.box([-4.75,-2.95,z-.45],[-1.76,2.95,z]),(138,172,159),'seat'))
   for j in [-1,1]:
    rect.append((g.box([-4.26,j*2.36-.25,0],[-3.70,j*2.36+.25,z-.45]),(142,164,164),'stool'))
  if k=='pick':
   arm[-1]=(N([.35+5.18*v,-a-3.13+.53*v,H-.25-(H-3.67)*v]),'pinch',v*.71)
   arm[1]=(N([.25+1.22*v,a+2.20+1.11*v,H-.7-2.65*v]),'relax',.45)
   rect.append((g.box([6.4,-.36,0],[7.08,.36,.64]),(223,158,96),'target'))
 if k=='stair':
  p=ease(t/.54);q=ease((t-.48)/.52)
  root[0]=.35+8.2*ease(t);root[2]+=2.38*ease((t-.17)/.73)-.45
  foot[-1]=(N([1.+7.15*ease((p-.16)/.84),-a,2.42*p+4.21*np.sin(np.pi*p)]),0.,0.)
  foot[1]=(N([-.65+8.9*ease((q-.14)/.86),a,2.42*q+4.43*np.sin(np.pi*q)]),0.,0.)
  root[0]=.50*(foot[1][0][0]+foot[-1][0][0])+.22
  root[2]-=.57*np.sin(np.pi*t)
  ah=dims(s,'leg_R_foot')[2]
  for fa,_,_ in foot.values():
   ds=abs(fa[0]-root[0]);maxz=fa[2]+ah+math.sqrt(max(1,(H-ah-.09)**2-ds*ds));root[2]=min(root[2],maxz)
  tilt=9
  for j in [-1,1]:arm[j]=(N([root[0]+.8,j*(a+2.15),root[2]]),'relax',.45)
  rect.append((g.box([4.65,-4.5,0],[13.,4.5,2.42]),(146,177,167),'step'))
 if k=='jump':
  b=wave(t,.03,.15,.20,.32);land=wave(t,.61,.75,.78,.97)
  q=(t-.32)/.29;air=(4*q*(1-q)*2.4) if 0<q<1 else 0.
  root[0]=2.7*min(1,max(0,(t-.32)/.29));root[2]+=air-2.48*b-2.45*land
  tilt=12*b+15*land
  for j in [-1,1]:
   foot[j]=(N([root[0],j*a,air]),0.,0.)
   w=wave(t,.17,.39,.52,.83)
   arm[j]=(N([root[0]+3*w,j*(a+2.1),H-.7+air+5*w-1.2*land]),'relax',.38)
 if k in ('press','reflex'):
  if k=='press':
   reach=wave(t,.05,.45,.65,.98);push=.27*wave(t,.44,.53,.61,.69)
  else:
   reach=traj(t,[(0,0),(.45,1),(.60,.35),(1,0)]);push=0
  root[0]=.46*reach;root[2]-=.16*reach;tilt=(7 if k=='press' else 10)*reach
  hand=N([1.2+6.12*reach+push,-a-2.15+.86*reach,H-.4+4.80*reach])
  arm[-1]=(hand,'point' if k=='press' else 'relax',reach if k=='press' else .32*reach)
  if k=='reflex':rect.append((g.box([10.4,-4.2,10.6],[11.1,-.9,19.65]),(174,177,190),'wall'))
  else:
   rect.append((g.box([11.49,-4.3,16.1],[12.22,-1.7,20.3]),(138,158,178),'switch'))
   rect.append((g.box([11.22+push,-3.40,17.82],[11.53+push,-2.47,18.59]),(228,132,91),'button'))
 if k=='lift':
  v=wave(t,.02,.45,.62,.98);root[2]-=.50*v;tilt=4*v
  for j in [-1,1]:arm[j]=(N([.32+4.65*np.sin(np.pi*v/2),j*(a+2.16+.55*np.sin(np.pi*v)),H-.7+13.5*v]),'relax',.43)
 return root,yaw,tilt,tw,foot,arm,rect
def model(s,k,t):
 H=L01[s];rig=RIG[s];root,yaw,tilt,breath,feet,arms,world=options(s,k,t)
 R=Z(yaw);B=R@Y(tilt); out=[];info={'clamp':{},'targets':{},'mass':[]}
 def add(q,c,n,w):
  out.append((q,c,n));info['mass'].append((w,q.mean(0)))
 for n,q in rig.items():
  if n.startswith(('hand','leg','arm')):continue
  A=R if n=='pelvis' else B
  v=(q-[0,0,H])@A.T+root
  if n in ['chest','breast_R','breast_L']:v[:,0]+=breath
  if n=='head':
   # Hold the gaze near the horizon by sharing the torso lean with the neck.
   z=v.mean(0);v=(v-z)@(R@Y(tilt*.30)@B.T).T+z
  add(v,(135,161,188) if n!='head' else (180,197,214),n,{'head':8,'neck':2,'pelvis':13,'chest':21,'abdomen':13}.get(n,1))
 for j in [-1,1]:
  side='R' if j==-1 else 'L';orig=[j*half[s],0] # local lateral preserved from T pose
  lf='leg_'+side+'_'
  q=rig[lf+'foot'];ah=dims(s,lf+'foot')[2]
  bodyhit=root+R@[0,j*half[s],0]
  footPos,fy,fp=feet[j]
  RF=Z(fy)@Y(fp); center=N([0,j*half[s],ah])
  footg=(q-center)@RF.T; lift=footPos[2]-footg[:,2].min(); ankle=N([footPos[0],footPos[1],lift])
  d1=dims(s,lf+'thigh');d2=dims(s,lf+'shin')
  knee,ank,cl=ik(bodyhit,ankle,d1[2],d2[2],R@[1.,0,.0])
  ls=R@[0,1.,0.]
  add(segment(bodyhit,knee,(d1[1],d1[0],.09),ls),(119,149,178),'thigh'+side,10)
  add(segment(knee,ank,(d2[1],d2[0],.11),ls),(109,139,169),'shin'+side,5)
  add(footg+ank,(95,125,157),'foot'+side,2)
  info['clamp']['leg'+side]=cl;info['targets'][side]=footPos.tolist()
  up='arm_'+side+'_upper';lo='arm_'+side+'_lower'
  d1=dims(s,up);d2=dims(s,lo);S=(N([0,j*(3.40 if s=='F' else 3.80),21.30 if s=='F' else 22.20])-[0,0,H])@B.T+root
  T,hk,gr=arms[j];T=T.copy()
  if k not in ('press','reflex','pick') or j==1:
   extra={'walk':1.67,'run':2.34,'turn':1.74,'jump':1.48,'crouch':1.47,'sit':1.26,'lift':1.36}.get(k,1.02)
   T+=R@[0.,j*extra,.70]
  if k in ('press','reflex') and j==-1:
   q=wave(t,.05,.45,.65,.98) if k=='press' else traj(t,[(0,0),(.45,1),(.60,.35),(1,0)])
   T[1]-=.95*(1-q*q)

  
  if k in ('idle','crouch','sit','balance','lift','pick','press','reflex'):
   T=T.copy();T[0]+=root[0]*.12
  pole=R@N([-.95,j*.66,-.17]) if k in ('press','reflex','lift','pick') else R@N([-.77,j*.46,.1])
  E,A,cl=ik(S,T,d1[1]-.27,d2[1],pole)
  info['clamp']['arm'+side]=cl
  ax=unit(A-E)
  thumbRef=R@N([.63,0,.84])
  yhand=unit(thumbRef-ax*(ax@thumbRef))
  if np.linalg.norm(yhand)<.001:yhand=unit(np.cross([0,1,0],ax))
  zh=np.cross(ax,yhand)
  if j==1:zh=-zh
  M=N([ax,yhand,zh]).T
  add(segment(S,E,(d1[2],d1[0],.10),yhand),(128,151,175),'upper'+side,3)
  add(segment(E,A,(d2[2],d2[0],.10),yhand),(124,148,173),'lower'+side,2)
  for q,c,n in Hand[s,hk,int(round(gr*100))]:
   add(q@M.T+A,c,side+n,.38 if n=='palm' else .055)
 return out,world,info

def cap(p):return p[[1,2,5,6]].mean(0)
C={}
for sx in 'FM':
 for k in ['press','reflex','pick']:
  a,_,_=model(sx,k,.53 if k=='press' else .45 if k=='reflex' else .55);d=f.obj(a)
  if k=='press':
   C[sx,k]=N([d['RI1'][:,0].max()-.27,cap(d['RI1'])[1],cap(d['RI1'])[2]])
  elif k=='reflex':
   C[sx,k]=N([max(p[:,0].max() for n,p in d.items() if n.startswith('R')),d['Rpalm'][:,1].mean(),d['Rpalm'][:,2].mean()])
  else:
   v=(cap(d['RI1'])+cap(d['RT1']))/2
   C[sx,k]=v
def scene(s,k,t):
 out,p,inf=model(s,k,t)
 if k=='press':
  c=C[s,k]; b=.27*wave(t,.44,.53,.61,.69)
  # Move the plunger in its slot; the face is aligned against the index at full press.
  p=[(g.box([.27,-1.18,-1.15],[.93,1.18,1.15])+c,(138,158,178),'switch'),
     (g.box([b,-.44,-.39],[b+.20,.44,.39])+c,(228,132,91),'button')]
 if k=='reflex':
  c=C[s,k];p=[(g.box([0,-1.72,-1.7],[.77,1.22,1.70])+c,(174,177,190),'wall')]
 if k=='pick':
  c=C[s,k];p=[(g.box([c[0]-.33,c[1]-.33,0],[c[0]+.33,c[1]+.33,.64]),(223,158,96),'target')]
 return out,p,inf
