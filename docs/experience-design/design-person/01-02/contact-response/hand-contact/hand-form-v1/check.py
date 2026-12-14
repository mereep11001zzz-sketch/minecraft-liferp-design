import core as g
from PIL import Image,ImageDraw
import numpy as np, math, itertools, json
cols=[(65,131,184),(64,151,174),(50,158,139),(91,144,112)]
names=['index','middle','ring','little']
Z=lambda a:g.axisrot(a,2)
Y=lambda a:g.axisrot(a,1)
def depth(a,b):
 U=[a[1]-a[0],a[3]-a[0],a[4]-a[0]];V=[b[1]-b[0],b[3]-b[0],b[4]-b[0]]
 A=np.array(U)/np.linalg.norm(U,axis=1)[:,None];B=np.array(V)/np.linalg.norm(V,axis=1)[:,None]
 if np.any(a.max(0)<b.min(0)-1.e-8) or np.any(b.max(0)<a.min(0)-1.e-8):return -1
 axes=np.vstack([A,B,np.cross(A[:,None,:],B[None,:,:]).reshape(-1,3)])
 d=np.linalg.norm(axes,axis=1); axes=axes[d>1.e-8]/d[d>1.e-8,None]
 x=a@axes.T;y=b@axes.T
 return min(np.minimum(x.max(0),y.max(0))-np.maximum(x.min(0),y.min(0)))
def smooth(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
def hand(sex,ratio,stage,frac,thumbangles=None):
 e={a['name']:a for a in g.E[sex]}; p=e['hand_R_palm']; w=np.array(p['origin'])
 P=g.box(p['from'],p['to'])-w;P[[1,2,5,6],0]+=.25
 T=P[4,2]-P[0,2]; t=T/2; xs=P[1,0]
 arm=[(g.raw(e['arm_R_'+r])-w,(128,149,168),r) for r in ['upper','lower']]
 fingers=[]
 for j,name in enumerate(names):
  f=e['hand_R_'+name]
  fw=f['to'][1]-f['from'][1]-.04; yy=f['origin'][1]-w[1]
  r=np.array([xs,yy,P[4,2]-t])
  s=smooth((frac-(j*.026))/(1-j*.026))
  a,b,c=np.array([85+j,84-j*.9,53+j*1.4])*s
  if stage in ('fist','point'): a,b,c=np.array([87+j*.65,87-j*.65,75+j*.7])*s
  if stage=='half':a,b,c=np.array([44+j,48+j,22+j])*s
  if stage=='point' and j==0:a,b,c=np.array([2,3,0])*s
  total=0.
  for i,(L,W,D,A) in enumerate(zip(np.array([.42,.34,.24])*T*ratio,np.array([1,.95,.90])*fw,np.array([1,.88,.78])*t,[a,b,c])):
   total+=A; mat=Y(total); q=g.box([0,-W/2,0],[L,W/2,D])@mat.T+r
   fingers.append((q,cols[j],name+str(i)))
   r=r+mat@[L,0,0]
 u=e['hand_R_thumb']; qr=np.array(u['origin'])-w
 A=u['to'][0]-u['from'][0]; halfW=(u['to'][1]-u['from'][1])/2.; halfD=(u['to'][2]-u['from'][2])/2.
 if thumbangles is None:thumbangles=[55,0,0,0]
 yaw,pitch,turn,p2=thumbangles
 M=Z(yaw)@Y(pitch)
 q1=g.box([-.04,-halfW,-halfD],[A*.54,halfW,halfD])@M.T+qr
 hinge=qr+M@[A*.54,0,0]
 N=M@Z(turn)@Y(p2)
 q2=g.box([-.055,-halfW*.87,-halfD*.92],[A*.46,halfW*.87,halfD*.92])@N.T+hinge
 return arm+[(P,(181,199,219),'palm'),(q1,(212,150,62),'thumb0'),(q2,(228,172,83),'thumb1')]+fingers
def problem(z):
 H={k:a for a,c,k in z}; P=H['palm']; thumbs=[H['thumb0'],H['thumb1']]
 bad=[]
 if depth(thumbs[0],P)<-1e-6:bad+=['thumb root loose']
 if depth(thumbs[1],P)>1e-6:bad+=['thumb tip clips palm']
 for i,name in enumerate(names):
  a,b,c=[H[name+str(j)] for j in range(3)]
  if depth(a,P)<-1e-6 or depth(a,b)<-1e-6 or depth(b,c)<-1e-6:bad+=['loose '+name]
  if max(depth(b,P),depth(c,P),depth(a,c))>1e-6:bad+=['finger curl clips '+name]
  if any(depth(v,q)>1e-6 for v in [a,b,c] for q in thumbs):bad+=['thumb clips '+name]
 return bad

