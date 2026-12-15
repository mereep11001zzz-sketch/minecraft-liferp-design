"""LifeRP J2. Dimensions in model units. Local rotations in degrees, columns are basis axes."""
from pathlib import Path
import hashlib, json, itertools, csv
import numpy as np
from scipy.spatial.transform import Rotation
from dataclasses import dataclass
from functools import lru_cache

BASE='593211520a33f32e1b134966523cf7dcb409b449'
A=Path(__file__).resolve().parents[3]/'01-01'
SRC=dict(F=A/'adoption-final-candidates/models/hand-LifeRP_B-F2_open_plain_v17.bbmodel',
         M=A/'roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_open_plain_v16.bbmodel')
types={'std':(1,1,1),'lean':(.84,1,1),'thick':(1.18,1,1),'long':(1,1.08,1.06),'short':(1,.92,.94)}
models=[s+'-'+v for s in 'FM' for v in types]
V=np.asarray
I=np.eye(3)
def dump(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=1,default=lambda x:x.tolist())+'\n',encoding='utf8')
def table(p,rows):
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def vec(x=0,y=0,z=0):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def mv(R,v):return (R@V(v)[...,None])[...,0]
def rot(i,d):
    a=np.deg2rad(d);c=np.cos(a);s=np.sin(a)
    m=np.broadcast_to(I,a.shape+(3,3)).copy()
    h,k=(i+1)%3,(i+2)%3
    m[...,h,h]=m[...,k,k]=c;m[...,h,k]=-s;m[...,k,h]=s
    return m
def X(a):return rot(0,a)
def Y(a):return rot(1,a)
def Z(a):return rot(2,a)
def ease(u,a=0,b=1):
    t=np.clip((u-a)/(b-a),0,1);return t*t*(3-2*t)
def pulse(t,a=.04,b=.43,c=.55,d=.96):return ease(t,a,b)-ease(t,c,d)
signs=V(list(itertools.product([-1,1],repeat=3)))
@dataclass
class Box:
    c: np.ndarray
    h: np.ndarray
    R: np.ndarray
    parent: str=''
    def vertices(self):
        return (signs*self.h)@self.R.swapaxes(-1,-2)+self.c[...,None,:]
    def world(self,M,p):
        return Box(mv(M,self.c)+p,self.h,M@self.R,self.parent)
    def radius(self):return mv(abs(self.R),self.h)
    def batch(self,n):
        return Box(np.broadcast_to(self.c,(n,3)),self.h,np.broadcast_to(self.R,(n,3,3)),self.parent)
    def at(self,i):return Box(self.c[i],self.h,self.R[i],self.parent)

def sat(a,b):
    # Minimum signed overlap over faces and normalized edge cross products.
    r=a.R.swapaxes(-2,-1)@b.R;t=mv(a.R.swapaxes(-2,-1),b.c-a.c)
    d=np.minimum((a.h+mv(abs(r),b.h)-abs(t)).min(-1),
                 (b.h+mv(abs(r).swapaxes(-2,-1),a.h)-abs(mv(r.swapaxes(-2,-1),t))).min(-1))
    j=[1,2,0];k=[2,0,1]
    e=abs(t[...,k,None]*r[...,j,:]-t[...,j,None]*r[...,k,:])
    q=a.h[j,None]*abs(r[...,k,:])+a.h[k,None]*abs(r[...,j,:])+b.h[j]*abs(r[...,k])+b.h[k]*abs(r[...,j])-e
    n=np.hypot(r[...,j,:],r[...,k,:])
    return np.minimum(d,np.divide(q,n,out=np.full_like(q,np.inf),where=n>1e-9).min((-2,-1)))

@lru_cache(None)
def raw(s):return json.loads(SRC[s].read_text(encoding='utf-8-sig'))
class Rig:
    def __init__(self,model,knee=.44):
        self.model=model;s=model[0];depth,arm,leg=types[model.split('-')[1]]
        self.p={};self.b={};self.k=knee
        e={a['name']:a for a in raw(s)['elements']}
        def orig(n):return V(e[n]['origin'],float)
        self.H=H=orig('leg_R_thigh')[1];self.pel=vec(0,H,0)
        shift=(leg-1)*(H-orig('leg_R_foot')[1]);self.lift=vec(0,shift,0)
        def put(n,parent,p,c,h,R=I):
            self.p[n]=p;self.b[n]=Box(c,h,R,parent)
        def base(n,parent,p):
            a=e[n];l=V(a['from']);u=V(a['to']);h=(u-l)/2
            R=Rotation.from_euler('xyz',a['rotation'],degrees=True).as_matrix()
            c=orig(n)+R@((l+u)/2-orig(n))
            if n in ['chest','pelvis','abdomen'] or n.startswith('breast'):
                h[2]*=depth;c[2]*=depth
            put(n,parent,p,c,h,R)
        for n,pa in zip(['pelvis','abdomen','chest','neck','head'],['','pelvis','abdomen','chest','neck']):
            base(n,pa,vec(0,e[n]['from'][1],0))
        for side,g in [('R',1),('L',-1)]:
            if s=='F':base('breast_'+side,'chest',orig('breast_'+side))
            upper,lower,palm,thigh,shin,foot=[a+'_'+side+'_'+b for a,b in [('arm','upper'),('arm','lower'),('hand','palm'),('leg','thigh'),('leg','shin'),('leg','foot')]]
            P=orig(upper);E=P+(orig(lower)-P)*arm;W=P+(orig(palm)-P)*arm
            self.arm=abs(E[0]-P[0])
            for n,pa,p in [(upper,'chest',P),(lower,upper,E)]:
                base(n,pa,p);b=self.b[n];b.c=P+(b.c-P)*arm;b.h[1]*=arm
                if n==upper:
                    # Scale the distal span only. Leave the proximal cap at its source extent.
                    cap=(arm-1)*.15;b.h[1]-=cap;b.c[0]+=g*cap
            self.p[upper]=vec(g*(3.1 if s=='F' else 3.55),20.3 if s=='F' else 21.24,0.)
            base(palm,lower,W);b=self.b[palm];b.c+=W-orig(palm)
            self.L,self.W,self.T=b.h*2
            for f in ('index','middle','ring','little','thumb'):
                n='hand_'+side+'_'+f;r=orig(n)+W-orig(palm);h=(V(e[n]['to'])-e[n]['from'])/2
                # Two rigid contact pads; rest length and cross section from source.
                r[2]=.30 if f!='thumb' else -.22
                length=2*h[0];first=length*(.66 if f=='thumb' else .74)
                for i in (0,1):
                    d=length-first if i else first
                    p=r+vec(g*first*i)
                    put(n+str(i),n+'0' if i else palm,p,p+vec(g*d/2),vec(d/2,h[1],h[2]))
            self.a=(H-orig(shin)[1])*leg;self.blen=(orig(shin)[1]-orig(foot)[1])*leg
            for n,pa in [(thigh,'pelvis'),(shin,thigh),(foot,shin)]:
                p=orig(n);p[1]=H+(p[1]-H)*leg
                if n==shin:p[2]=-knee
                base(n,pa,p);b=self.b[n]
                if n==foot:b.c-=self.lift
                else:
                    b.c[1]=H+(b.c[1]-H)*leg;b.h[1]*=leg;b.h[2]*=depth
        self.mass={n:float(8*np.prod(b.h))*(.44 if n=='head' else .6 if n.startswith('breast') else 1.) for n,b in self.b.items()}
    def fk(self,N,angles,delta=0):
        out={};tr={'':(I,self.lift+delta)}
        for n,b in self.b.items():
            M,v=tr[b.parent];p=self.p[n];U=M@angles.get(n,I)
            w=v+mv(M,p)-mv(U,p)
            tr[n]=(U,w);out[n]=b.world(U,w).batch(N)
        return out
    def com(self,q):
        return sum(self.mass[n]*q[n].c for n in self.b)/sum(self.mass.values())

def hand(a,g,flex=4,tip=6,thumb=12):
    h='hand_'+('R' if g==1 else 'L')+'_'
    for f in ('index','middle','ring','little'):
        a[h+f+'0']=Y(g*flex);a[h+f+'1']=Y(g*tip)
    a[h+'thumb0']=Z(g*53)@Y(g*thumb);a[h+'thumb1']=Y(g*15)

def neutral():
    a={}
    for g,s in [(1,'R'),(-1,'L')]:
        a['arm_'+s+'_upper']=Z(-g*68);hand(a,g)
    return a
if __name__=='__main__':
    dump('pivots.json',{m:Rig(m).p for m in models})
    print({k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in SRC.items()})
