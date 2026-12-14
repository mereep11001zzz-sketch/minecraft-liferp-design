import form as f
from check import depth
import core as g
import numpy as np,json
from scipy.optimize import differential_evolution
N=np.array
P=json.load(open('poses.json'))
START=N([55,8,5,0],float)
def ss(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def get(s,k):return N(P[s][k]['a'])
def finger(s,k,x,extra=None):
 open=get(s,'open'); dest=get(s,'fist' if k in ['point','up'] else 'half' if k=='relax' else k).copy()
 if k=='point':dest[0]=[7,4,0]
 if k=='pinch' and extra is not None:dest[0]=extra
 if k=='relax':dest=get(s,'half').copy()*N([.83,.38,.38])
 a=open+ss(x)*(dest-open)
 if k in ('fist','point','up'):
  for j in range(4):
   if k=='point' and j==0:continue
   half=get(s,'half')[j]
   a[j]=(open[j]+ss(x/.51)*(half-open[j])) if x<.51 else half+ss((x-.51)/.49)*(dest[j]-half)
 return a
def big(s,h,k,x):
 _,_,T,W=f.data(s);L=1.78 if s=='F' else 1.90
 yaw,pit,roll,b=h
 # Rotating proximal base about the fixed support moves its origin along the palm.
 q=N([L*.325,W*.348,-T*.18]);pivot=N([L*.105,W*.16,-T*.12])
 r=pivot+f.Z((55-yaw)*.09)@f.X(-(pit-START[1])*.28)@(q-pivot)
 M=f.Z(yaw)@f.Y(pit)@f.X(roll);K=M@f.Y(b)
 A,B=T*.69,T*.61
 W1,D1=W*.37,T*.466
 v=g.box([-.14,-W1/2,-D1/2],[A,W1/2,D1/2])@M.T+r
 w=g.box([-.067,-W1*.415,-D1*.43],[B,W1*.415,D1*.43])@K.T+r+M@[A,0,0]
 return v,w
def blended(k,p,x):
 times={'fist':[(.36,.88),(.35,.93),(.30,.89),(.59,1)],'pinch':[(.04,.87),(.01,.87),(.08,.94),(.38,1)],'point':[(.35,.93),(.30,.89),(.32,.93),(.60,1)],'up':[(.06,.85),(.08,.84),(.14,.90),(.53,1)],'relax':[(.1,.9),(.06,.88),(.08,.9),(.5,1)]}[k]
 return START+(p-START)*N([ss((x-l)/(r-l)) for l,r in times])
def body(s,k,x,extra=None):return f.rig(s,finger(s,k,x,extra),START)[:-2]
def geom(s,k,p,x):
 return body(s,k,x,p[4:] if k=='pinch' else None)+[(q,c,n) for q,c,n in zip(big(s,blended(k,p[:4],x),k,x),[(222,155,63),(222,155,63)],['T0','T1'])]
def check(s,k,p,x,bd=None):
 if bd is None:bd=f.obj(body(s,k,x,p[4:] if k=='pinch' else None))
 a,b=big(s,blended(k,p[:4],x),k,x)
 cl=[depth(b,bd['palm'])]
 for n in ('I0','I1','M0','M1','R0','R1','L0','L1'):
  q=bd[n];cl.extend((depth(a,q),depth(b,q)))
 if k=='pinch':
  for n in ['M0','M1','palm']:
   cl.append(depth(bd['I1'],bd[n]))
   if n!='palm':cl.append(depth(bd['I0'],bd[n]))
 return max(cl),min(depth(a,b),depth(a,bd['palm'])),a,b
PREF={'fist':[33,43,-25,19],'pinch':[0,67,-30,25],'point':[51,40,-15,14],'up':[85,-7,0,2],'relax':[43,14,-10,13]}
def solve(s,k):
 prior=N(PREF[k]); bds={}
 tt=[.32,.49,.64,.77,.87,1.]
 for x in tt:bds[x]=f.obj(body(s,k,x))
 def loss(p):
  score=.12*np.sum(((p[:4]-prior)/[36,40,45,36])**2)
  for x in tt:
   parts=bds[x] if k!='pinch' else f.obj(body(s,k,x,p[4:]))
   d,q,a,b=check(s,k,p,x,parts);score+=1050*(max(d+.015,0)**2+max(-q+.008,0)**2)
   if x==1 and k in ('fist','pinch'):
    tip=f.pad(b)
    if k=='pinch':
     target=f.pad(parts['I1'])-.21*f.unit(b[1]-b[0])
     score+=3*np.linalg.norm(tip-target)**2+.3*(1+np.dot(f.unit(b[1]-b[0]),f.unit(parts['I1'][1]-parts['I1'][0])))**2
    else:
     ib=parts['I0'];target=ib[[1,2,5,6]].mean(0)+N([-.09,.16,.03])
     score+=.75*np.linalg.norm(tip-target)**2
  return score
 bounds={'fist':[(-36,70),(14,88),(-70,35),(0,72)],'pinch':[(-38,63),(12,96),(-75,62),(0,75),(-1,24),(29,88),(24,105)],'point':[(30,76),(12,65),(-43,22),(0,44)],'up':[(74,91),(-12,10),(-20,17),(0,14)],'relax':[(25,58),(8,30),(-29,26),(2,26)]}[k]
 p=differential_evolution(loss,bounds,maxiter=53 if k in ('fist','pinch') else 23,popsize=6,seed=24,tol=.008,polish=True).x
 ck=np.array([check(s,k,p,i/120)[:2] for i in range(121)])
 z=f.obj(geom(s,k,p,1))
 gap=np.linalg.norm(f.pad(z['T1'])-f.pad(z['I1']))
 return dict(p=p.tolist(),cross=float(ck[:,0].max()),attach=float(ck[:,1].min()),gap=float(gap),fails=np.where((ck[:,0]>.002)|(ck[:,1]<-.0001))[0].tolist())
if __name__=='__main__':
 import sys
 s,k=sys.argv[1:];out=solve(s,k)
 print(s,k,out,flush=True)
 json.dump(out,open(s+'-'+k+'.json','w'),indent=2)
