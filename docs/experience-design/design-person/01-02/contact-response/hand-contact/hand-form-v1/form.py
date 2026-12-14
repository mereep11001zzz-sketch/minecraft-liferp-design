import math,itertools,json
import numpy as np
import core as g
from check import depth
from scipy.optimize import differential_evolution, brentq
from PIL import Image, ImageDraw
X=lambda a:g.axisrot(a,0)
Y=lambda a:g.axisrot(a,1)
Z=lambda a:g.axisrot(a,2)
N=np.array
names=['I','M','R','L']
def data(s):
 e={v['name']:v for v in g.E[s]};p=e['hand_R_palm']; w=N(p['origin'])
 T=p['to'][2]-p['from'][2]; W=p['to'][1]-p['from'][1]
 return e,w,T,W
def rig(s,angs,th,preset='new'):
 e,w,T,W=data(s); L=(1.78 if s=='F' else 1.90); P=g.box([0,-W/2,-T/2],[L,W/2,T/2]); qo=[]
 arm=[(g.raw(e['arm_R_'+r])-w,(127,147,166),r) for r in ['upper','lower']]
 t=T*.5
 for j,(n,(yaw,a,b)) in enumerate(zip(names,angs)):
  lengths=[1.70,1.74,1.66,1.56]; total=T*lengths[j]; A=total*.47;B=total-A
  width=W*(.174 if j<3 else .161); r=N([L-.065,(1.5-j)*W*.222,0])
  M=Z(yaw)@Y(a); K=Z(yaw)@Y(a+b)
  q=g.box([-.015,-width/2,0],[A,width/2,t])@M.T+r
  v=g.box([-.015,-width*.47,0],[B,width*.47,t*.87])@K.T+r+M@[A,0,0]
  qo.extend([(q,(98,153,183),n+'0'),(v,(98,153,183),n+'1')])
 # One beefier thumb, anchored to the palm side; only distal axis rotates relative to root.
 R=N([L*.31,W*.362,-T*.20]); A=T*.58; B=T*.52
 yaw,pit,dy,dp=th;M=Z(yaw)@Y(pit);K=Z(yaw+dy)@Y(pit+dp)
 qw=W*.319;qd=T*.402; Q=R+M@[A,0,0]
 u=g.box([-.11,-qw/2,-qd/2],[A,qw/2,qd/2])@M.T+R
 v=g.box([-.07,-qw*.42,-qd*.47],[B,qw*.42,qd*.47])@K.T+Q
 return arm+[(P,(166,190,210),'palm')]+qo+[(u,(220,156,66),'T0'),(v,(220,156,66),'T1')]
def obj(z):return {n:p for p,_,n in z}
def pose(kind,f=1):
 angles=[]
 for j in range(4):
  y=[12,4,-4,-11][j]
  target={'open':(y,0,0),'half':(y*.25,40+2*j,46+j*2),'fist':(0,95,108),'pinch':([0,2,-3,-6][j],67+j*4,55+j*8)}[kind]
  angles.append(N([y,0,0])+f*(N(target)-[y,0,0]))
 return N(angles)
def pad(v):return v[[1,2,5,6]].mean(0)
def unit(v):return v/np.linalg.norm(v)
def thumb_search(s,kind,angs):
 def fn(p):
  aa=angs.copy()
  if kind=="pinch":aa[0]=p[4:]
  d=obj(rig(s,aa,p[:4])); a=d['T0'];b=d['T1'];q=d['palm'];i=d['I1']; tm=pad(b)
  pairs=[(b,q)]+[(z,d[k]) for z in (a,b) for k in d if k[0] in names]
  cost=sum(max(depth(A,B)-.001,0)**2 for A,B in pairs)*6500
  cost+=max(-depth(a,q),0)**2*5000
  if kind=='pinch':
   im=pad(i); weight=.06
   # Match distal faces, while preferring opposing fore-aft normals.
   delta=im-tm; target=.18*unit(b[1]-b[0]); cost+=8*np.linalg.norm(delta-target)**2+.5*(1+np.dot(unit(b[1]-b[0]),unit(i[1]-i[0])))**2
  else:
   # Wrap toward the index/middle. Surface distance alone is not a retained grip.
   g0=d['I0'];g1=d['M0']
   goal=(g0[[1,2,5,6]].mean(0)+g1[[1,2,5,6]].mean(0))*.5+N([-.0,.10,-.02])
   cost+=np.linalg.norm(tm-goal)**2
  return cost
 bounds=[(-30,72),(3,108),(-130,10),(-65,85)]
 if kind=='pinch':bounds += [(-5,19),(38,95),(30,107)]
 r=differential_evolution(fn,bounds,maxiter=(210 if kind=='pinch' else 100),popsize=8,tol=.001,seed=11,polish=True)
 if kind=='pinch':angs[0]=r.x[4:]
 return r.x[:4].tolist(),r.fun
def verify(s,a,t):
 d=obj(rig(s,a,t)); groups=[k for k in d if k not in ('upper','lower','palm')]
 clips=[]; gaps=[]
 for n in groups:
  target='palm' if n.endswith('0') else n[0]+'0'
  if depth(d[n],d[target]) < -.0001:gaps.append((n,target))
  for m in ['palm']+groups:
   if m==n or m==target or n[0]==m[0] or (m=='palm' and n.endswith('0')):continue
   q=depth(d[n],d[m])
   if q>.002:clips.append((n,m,round(float(q),3)))
 return clips,gaps
def fist(s):
 a=pose('fist')
 # Index through little; independently place their pads at the palm.
 for j,n in enumerate(names):
  def diff(b):
   v=a.copy();v[j,2]=b;d=obj(rig(s,v,[55,8,0,0]))
   return d[n+'1'][:,2].max()-d['palm'][:,2].min()+.011
  a[j,2]=brentq(diff,90,124)
 return a
OPEN=N([56,9,-8,0])
if __name__=='__main__':
 out={}
 for s in 'FM':
  out[s]={}
  for mode in ['open','half','fist','pinch']:
   a=fist(s) if mode=='fist' else pose(mode)
   if mode in ('fist','pinch'):t,cost=thumb_search(s,mode,a)
   else:t=OPEN if mode=='open' else N([43,22,-13,10]);cost=0
   d=obj(rig(s,a,t))
   print(s,mode,t,cost,verify(s,a,t),[(n,round(float(d[n+'1'][:,2].max()-d['palm'][:,2].min()),3)) for n in names],flush=True)
   out[s][mode]={'a':a.tolist(),'t':N(t,float).tolist(),'cost':cost}
 json.dump(out,open('poses.json','w'),indent=2)
