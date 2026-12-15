from grip import *
from scipy.spatial.transform import Rotation as Rot

labels=dict(arm='肩・肘・手首',spine='首・胸郭・腰',leg='股・膝・足首',breath='呼吸・緊張・脱力',touch='掌で触れる',press='掌に荷重',pinch='小物をつまむ',cup='角型カップ',wide='太い角柱',balance='片足支持',forward='前へ踏み直す',backstep='後ろへ踏み直す',lateral='横へ踏み直す',slope='斜面に接地',step='段差を越える',land='着地・切り返し',brace='踏みとどまる',hit='接触・反射',miss='空振り',catch='掌で受ける',kneel='膝をつく',front='前方・脱力',side='横転',back='後方・脱力',ledge='段差・後方',roll='段差・横回転')
steps=['balance','forward','backstep','lateral','step']
def legs(r,a,delta,targets,au):
    for s,g in [('R',1),('L',-1)]:
        v=targets.get(s,vec(0.,0.,0.))-delta+vec(0,-r.a-r.blen,0)
        x,y,z=np.moveaxis(v,-1,0);dist=np.linalg.norm(v,axis=-1)
        A,B=np.hypot(r.a,r.k),np.hypot(r.blen,r.k)
        def bend(a,b):return np.arccos(np.clip((dist**2+a*a-b*b)/(2*a*dist),-1,1))
        phi=np.arctan2(-z,np.hypot(x,y))
        alpha=np.rad2deg(phi+bend(A,B)-np.arctan2(r.k,r.a))
        beta=np.rad2deg(phi-bend(B,A)+np.arctan2(r.k,r.blen))
        roll=np.rad2deg(np.arctan2(x,-y))
        U=Z(roll)@X(alpha);D=Z(roll)@X(beta)
        a['leg_'+s+'_thigh']=U;a['leg_'+s+'_shin']=X(beta-alpha);a['leg_'+s+'_foot']=D.swapaxes(-1,-2)
        au.check('到達',s,dist-(r.a+r.blen))
        au.check('逆曲げ',s,beta-alpha)
        au.check('角度',s,np.maximum.reduce([alpha-80,-alpha-22,alpha-beta-115,abs(roll)-24,abs(beta)-42]))

def motion(r,k,g,t,fast=False):
    if k in sizes:return grip(r,k,g,t)
    a=neutral();u=t/t[-1];N=len(u);au=Audit(t)
    def wave(d=0):return pulse(u,.20+d,.31+d,.58+d,.71+d) if fast else pulse(u,.03+d,.41+d,.53+d,.91+d)
    w=wave();s='R' if g==1 else 'L';root=0;extra={};details={};targets={};desk=k in ('touch','press')
    if k=='arm':
        a['arm_'+s+'_upper']=X(44*w)@Z(-g*(68-10*w))
        a['arm_'+s+'_lower']=Y(g*(114 if fast else 72)*w)@X(30*wave(.06))
        a['hand_'+s+'_palm']=Y(-g*22*wave(.08));hand(a,g,28*w,32*w)
    elif k=='spine':
        a['abdomen']=X(-14*w)@Y(g*14*wave(.07))
        a['chest']=X(9*w)@Y(g*3*w);a['neck']=X(-5*w)
        a['head']=Y(g*29*w)@X(-7*w)@Z(g*5*wave(.06))
    elif k=='leg':
        a['leg_'+s+'_thigh']=Z(g*12*w)@X(54*w)@Y(-g*14*wave(.06))
        a['leg_'+s+'_shin']=X(-(114 if fast else 72)*w)
        a['leg_'+s+'_foot']=X(18*wave(.08))
    elif k=='breath':
        amp=.76 if fast else 1.
        a['abdomen']=Z(2.8*g*w)@X(-3*w)
        a['chest']=X(3.2*wave(.04))*1.
        for j,l in [(1,'R'),(-1,'L')]:
            a['arm_'+l+'_upper']=X(15*amp*w)@Z(-j*(74-12*amp*w))
            a['arm_'+l+'_lower']=Y(j*42*amp*wave(.02))
            a['hand_'+l+'_palm']=Y(-j*18*wave(.06));hand(a,j,46*wave(.08),33*wave(.08))
    else:
        dx=dy=dz=0.
        if k in steps:
            shift=pulse(u,0,.29,.72,1)
            dx=-(1.30 if k=='step' else 1.56)*g*shift;dy=-.68-.23*shift
            f=ease(u,.42,.58);lift=pulse(u,.30,.415,.585,.70)
            move=2.25 if k=='lateral' else 2.85 if k=='step' else 0
            z={'forward':-2.4,'backstep':2.4}.get(k,0)
            targets[s]=vec(move*g*f,.76*lift+(.6*f if k=='step' else 0),z*f)
            if k=='step':extra['step']=Box(vec(g*6.08,.3,0),vec(3,.3,6),I).batch(N)
            a['arm_'+s+'_upper']=Z(-g*(68-22*lift))
        if k=='slope':dy=-.56;dz=-1.25
        if k=='land':
            air=1.4*np.maximum(0,1-(u/.24)**2)
            targets={l:vec(0,air,0) for l in 'RL'}
            dy=-.48+air-1.32*pulse(u,.24,.36,.39,.67);dx=g*(.7*wave()-.85*pulse(u,.44,.66,.7,.97))
        if k=='brace':dx=1.35*g*w;dy=-.3-1.02*wave(.03);a['abdomen']=Z(g*5*wave(.05))
        if k in ('hit','miss'):
            reach=pulse(u,0,.35,.37,.64)
            reaction=1 if k=='hit' else 0
            a['arm_'+s+'_upper']=X(32*reach)@Z(-g*68)
            a['arm_'+s+'_lower']=Y(g*24*reach)
            a['hand_'+s+'_palm']=Y(-g*15*pulse(u,.37,.46,.5,.7)*reaction)
            a['abdomen']=X(6*pulse(u,.49,.6,.66,.92)*reaction)
            pre=r.fk(N,a);tip=min((b.c[:,2]-b.radius()[:,2]).min() for n,b in pre.items() if '_'+s+'_' in n)
            plane=tip-(.65 if not reaction else 0)
            tips=np.concatenate([b.vertices() for n,b in pre.items() if n.startswith('hand_'+s)],axis=1).reshape(-1,3)
            x,y,_=tips[tips[:,2].argmin()]
            extra['pad']=Box(vec(x,y,plane-.3),vec(1.2,1.2,.3),I).batch(N)
            details['trigger']=float(plane)
        if desk:
            lean=pulse(u,.32,.52,.57,.75) if k=='press' else u*0
            approach=pulse(u,.04,.27,.8,.98)
            # Hold the shoulder fixed in space as the pelvis translates forward.
            bend=-9*lean
            a['abdomen']=X(bend)
            arm='arm_'+s+'_upper';p=r.p[arm]-r.p['abdomen']
            offset=p-mv(X(bend),p)
            theta=32-12*lean
            cap=r.p['arm_'+s+'_lower']-r.p[arm]
            offset+=mv((X(32)-X(theta))@Z(-g*90),cap)
            dy=-.82+offset[:,1]+.62*(1-approach);dz=offset[:,2]
            a[arm]=X(theta-bend)@Z(-g*90)
            a['arm_'+s+'_lower']=Y(g*(55-theta))@X(-180)
            a['hand_'+s+'_palm']=Y(-g*35)
            hand(a,g,0,0)
        root=vec(dx,dy,dz);legs(r,a,root,targets,au)
    q=r.fk(N,a,root)
    if desk:
        b=q['hand_'+s+'_palm'];low=b.c[:,1]-b.radius()[:,1];i=N//2
        extra['desk']=Box(vec(b.c[i,0]+g*2.35,low[i]-.26,b.c[i,2]-1.45),vec(3.2,.26,1.93),I).batch(N)
        hold=(u>=.27)&(u<=.8)
        au.check('滑り','掌',np.where(hold,np.linalg.norm(b.c-b.c[i],axis=1),0),.002)
        au.check('机接続','掌',np.where(hold,abs(low-low[i]),0))
    if k not in ('arm','spine','leg'):
        for h,l in [(1,'R'),(-1,'L')]:
            n='leg_'+l+'_foot';v=q[n].c-r.b[n].c-r.lift-targets.get(l,vec())
            au.check('滑り',n,np.linalg.norm(v,axis=1),.002)
        extra['floor']=Box(vec(0,-.5,0),vec(26,.5,26),I).batch(N)
    q.update(extra)
    if k=='slope':q={n:b.world(X(6),0) for n,b in q.items()}
    com=r.com(q);details['comRange']=[com.min(0),com.max(0)]
    if k in steps:
        active=(u>=.30)&(u<=.70);foot=q['leg_'+('L' if g==1 else 'R')+'_foot']
        diff=abs(com-foot.c)-foot.h
        au.check('重心','片足',np.where(active,np.maximum(diff[:,0],diff[:,2]),0))
    if desk:
        factor=(.12*lean)
        cop=(com-factor[:,None]*b.c)/(1-factor[:,None])
        foot=q['leg_R_foot']
        au.check('重心','足圧中心',np.maximum(abs(cop[:,2]-foot.c[:,2])-foot.h[2],abs(cop[:,0])-foot.c[:,0]-foot.h[0]))
        details.update(maxShare=float(factor.max()),minCoP=float(cop[:,2].min()))
    if k in ('hit','miss'):
        contact=max(float(sat(b,extra['pad']).max()) for n,b in q.items() if n.startswith('hand_'))
        details['contact']=contact;au.check('反応','接触条件',float((contact>=-EPS)!=bool(reaction)))
    return q,au.inspect(q,r),details

if __name__=='__main__':
    for m in ['F-std','M-std']:
        for k in list(labels)[:19]:
            q,a,d=motion(Rig(m),k,1,np.arange(601)/240,True)
            print(m,k,[(x['part'],round(x['peak'],4)) for x in a.events][:8])
