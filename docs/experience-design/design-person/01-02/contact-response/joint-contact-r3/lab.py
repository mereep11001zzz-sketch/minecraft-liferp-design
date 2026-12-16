"""J3, 01-02. Reference the immutable J2 modules. Time in seconds, distance in model units."""
from pathlib import Path
import sys
J2=Path(__file__).resolve().parent.parent/'joint-contact-r2'
sys.path.insert(0,str(J2))
from motion import *
from grip import wrench
from copy import deepcopy
BASE='2bf125d832f2f406bc93e1a622cd357da9c03ba6'
FINGERS=['index','middle','ring','little','thumb']
SPLIT=dict(zip(FINGERS,[.729,.74,.717,.704,.66]))
class Body(Rig):
    def __init__(self,model):
        super().__init__(model)
        for g,s in [(1,'R'),(-1,'L')]:
            for f,ratio in SPLIT.items():
                n='hand_'+s+'_'+f
                D=sum(2*self.b[n+i].h[0] for i in '01')
                first=D*ratio
                self.p[n+'1']=self.p[n+'0']+vec(g*first)
                for i,d in [('0',first),('1',D-first)]:
                    b=self.b[n+i];b.h[0]=d/2
                    b.c=self.p[n+i]+vec(g*d/2);self.mass[n+i]=float(8*np.prod(b.h))
def sm(t,l,b):
    x=np.clip((t-l)/(b-l),0,1)
    return x*x*x*(10+x*(-15+6*x))
def bump(t,l,b,c,d):return sm(t,l,b)-sm(t,c,d)
def sides(g):return 'R' if g==1 else 'L'
def names(g):
    s=sides(g)
    return 'arm_'+s+'_upper','arm_'+s+'_lower','hand_'+s+'_'
def timeline(D,hz=240):return np.arange(round(D*hz)+1)/hz
def bottom(b):return b.c[:,1]-b.radius()[:,1]
def dot(a,b):return np.sum(a*b,axis=-1)
def inv(R):return R.swapaxes(-1,-2)
def forearm(a,g,alpha,spread,elbow,roll,wrist):
    u,l,h=names(g);a[u]=X(alpha)@Z(g*(spread-90))
    a[l]=Y(g*elbow)@X(roll);a[h+'palm']=Y(g*wrist)
def ground(r,a,t,au,delta,targets=None,slope=0):
    targets=targets or {}
    legs(r,a,delta,targets,au)
    q=r.fk(len(t),a,delta)
    q['floor']=Box(vec(0,-.35,0),vec(50,.35,50),I).batch(len(t))
    for s in 'RL':
        n='leg_'+s+'_foot'
        b=q[n]
        au.check('足固定誤差',n,np.linalg.norm(b.c-r.b[n].c-r.lift-targets.get(s,vec(),),axis=1),.002)
    if slope:q={n:b.world(X(slope),0) for n,b in q.items()}
    return q
def attach(q,r,g,cen):
    h=names(g)[2];p=q[h+'palm']
    return p.c+mv(p.R,cen-vec(g*r.L/2)),p.R
def fingers(r,a,g,t,prepared,progress,uniform=False):
    h=names(g)[2];left=.58;w=1.43
    for i,n in enumerate(FINGERS):
        j=h+n;hh=r.b[j+'0'].h;A=2*hh[0]
        p=g*(r.p[j+'0'][0]-r.p[h+'palm'][0]);v=progress[i]
        if n=='thumb':
            goal=np.rad2deg(np.arccos((left-hh[2]-p)/A))
            yaw=53*(1-prepared**2.4)
            pitch=12+(goal+21-12)*prepared-21*v
            tip=15+(90-goal-15)*prepared
            a[j+'0']=Z(g*yaw)@Y(g*pitch);a[j+'1']=Y(g*tip)
        else:
            goal=np.rad2deg(np.arccos((left+w+hh[2]-p)/A))
            root=4*(1-prepared)+goal*v
            tip=6*(1-prepared)+(90-goal)*v**(1 if uniform else 1.2+.15*i)
            a[j+'0']=Y(g*root);a[j+'1']=Y(g*tip)
def cup(r,k,g,t,release_shift=0):
    au=Audit(t);a=neutral();N=len(t);u,l,h=names(g)
    uniform=k=='common';drop=k=='release';cancel=k=='cancel'
    startle=k in ('keep','release')
    approach=bump(t,.05,1.01,4.26,4.84)
    ready=bump(t,.44,1.06,4.15,4.77)
    reach=bump(t,.84,1.24,3.78,4.14)
    shock=bump(t,2.45,2.61,2.64,2.91)*int(startle)
    lift=bump(t,1.72,2.28,2.91 if not drop else 3.10,3.42)*int(not cancel)
    spread=22+9*approach-24*reach
    alpha=12*bump(t,.13,.48,.62,1.02)+3*shock+4*bump(t,1.75,2.26,2.38,2.9)*int(not cancel)
    forearm(a,g,alpha,spread,90*approach,(-90+spread)*approach,-29*bump(t,.31,.91,4.42,4.8)+5*shock)
    a['head']=X(8*bump(t,.2,.86,2.35,2.7)+(-11)*shock)@Y(-g*10*approach)
    a[names(-g)[0]]=X(6*approach-8*shock)@Z(g*(68-7*shock))
    progress=[]
    for i in range(5):
        a0,b0=[(1.26,1.57),(1.25,1.54),(1.29,1.62),(1.315,1.665),(1.22,1.59)][i] if not uniform else (1.25,1.64)
        rel=(2.94+release_shift if drop else 3.445)+.01*i
        progress.append((.75 if cancel else 1.)*bump(t,a0,b0,rel,rel+(.21 if drop else .25)))
    fingers(r,a,g,t,ready,progress,uniform)
    delta=vec(0,-.43-1.12*approach+1.12*lift,-.27*approach)
    q=ground(r,a,t,au,delta)
    cen=vec(g*1.295,0,-r.T/2-.75)
    center,R=attach(q,r,g,cen);i=int(np.searchsorted(t,1.69));half=vec(.715,1.12,.715)
    initial=Box(center[i],half,R[i]).batch(N)
    candidate=Box(np.where((t<1.7)[:,None],initial.c,center),half,np.where((t<1.7)[:,None,None],initial.R,R))
    gaps=V([sat(q[h+n+'1'],candidate) for n in FINGERS])
    faces=(abs(gaps)<EPS)
    full=faces.all(0)
    holding=np.flatnonzero(full)
    ok=len(holding)>0 and holding[0]<=i and not cancel
    cap=0.;areas={}
    if ok:
        # Evaluate local patches on the actual moving hand. Reflect X for left.
        P=q[h+'palm'];m=np.diag([g,1,1])@inv(R[i]);v=-mv(m,P.c[i])+vec(r.L/2)
        ids=[f+'1' for f in ['thumb']+FINGERS[:4]]
        local={n:q[h+n].at(i).world(m,v).batch(1) for n in ids}
        cap,areas=wrench(dict(local,object=Box(abs(cen*vec(1,1,0))+vec(0,0,cen[2]),half,I).batch(1)),ids,0)
        ok=cap>=1.68
    # Separate acquisition, support continuity and loss. Require both opposing sides.
    off=None;catch=None
    if ok:
        loss=np.flatnonzero((t>1.72)&~(faces[4] & (faces[:4].sum(0)>=2)))
        off=int(loss[0]) if len(loss) else N-1
        held=(np.arange(N)>=holding[0])&(np.arange(N)<off)
        C=initial.c.copy();B=initial.R.copy()
        C[held]=center[held];B[held]=R[held]
        if center[off-1,1]>initial.c[0,1]+EPS:
            v=(center[off-1]-center[off-2])/(t[1]-t[0])
            s=np.maximum(0,t-t[off]);ball=center[off-1]+s[:,None]*v+vec(0,-78.5*s*s,0)
            catch=np.flatnonzero((t>t[off])&(ball[:,1]<=initial.c[0,1]))[0]
            C[off:catch]=ball[off:catch];B[off:catch]=R[off-1]
        q['object']=Box(C,half,B)
        au.check('保持位置','掌基準',np.where(held,np.linalg.norm(mv(inv(R),C-q[h+'palm'].c)-(cen-vec(g*r.L/2)),axis=1),0))
        au.check('保持回転','掌基準',np.where(held,abs(inv(R)@B-I).max((1,2)),0))
        au.check('保持中落下','物',np.where(held,np.linalg.norm(C-center,axis=1),0))
    else:q['object']=initial
    q['pad']=Box(initial.c[0]-vec(0,1.22,0),vec(.50,.1,.50),initial.R[0]).batch(N)
    au.check('取得','対向支持',int(not ok and not cancel))
    d=dict(capacity=cap,area=areas,loss=None if off is None else t[off],land=None if catch is None else t[catch],first=[float(t[z.argmax()]) if z.any() else None for z in faces])
    return q,au,d,a,delta
def inspect(r,q,au):
    au.inspect(q,r)
    if 'object' in q:au.check('台貫通','object/pad',sat(q['object'],q['pad']))
    return [(x['part'],round(x['peak'],4),round(float(x['peakTime']),3)) for x in au.events]
if __name__=='__main__':
    for m in ('F-std','M-std'):
        r=Body(m)
        for k in ('keep','release'):
            q,a,d,_,_=cup(r,k,1,timeline(4.85));print(m,k,d,inspect(r,q,a))
