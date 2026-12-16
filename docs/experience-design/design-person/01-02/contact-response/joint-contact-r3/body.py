from lab import *
def desk(r,k,g,t):
    au=Audit(t);a=neutral();u,l,h=names(g);load=k=='press'
    # The desk and hand use a common plane. Resolve axial rotation on either side of the elbow.
    leave=2.16 if load else 1.67
    # Use a shared approach and withdrawal clock. The clocks pause only on stationary endpoints.
    phase=np.where(t<1.11,t*.88/1.11,np.where(t<leave,.88+(t-1.11)*.01,leave+(t-leave)*1.44/1.78))
    aim=bump(phase,0,.88,leave+.20,leave+1.34)
    palm=bump(phase,.24,.88,leave+.21,leave+1.14)
    lean=bump(t,1.31,1.55,1.61,2.09)*int(load)
    shock=bump(t,1.55,1.76,1.81,2.45)
    z=bump(t,1.085,1.30,leave,leave+.29)
    w=np.deg2rad(46.);tw=np.deg2rad(170.)
    off=np.rad2deg(np.arctan2(np.sin(tw)*np.cos(w),np.sin(w)))
    angle=np.rad2deg(np.arcsin(-np.cos(tw)*np.cos(w)))
    elbow=13.
    alpha=angle*aim+16*bump(phase,.09,.59,.65,.88)+18*bump(phase,leave+.14,leave+.44,leave+.52,leave+1.32)
    alpha-=22*(bump(phase,0,.17,.272,.46)+bump(phase,leave+.87,leave+1.06,leave+1.24,leave+1.44))
    tilt=-9*lean
    a['abdomen']=X(tilt)
    a[u]=X(alpha-tilt)@Z(g*(-68+(off+elbow-22)*aim))
    fold=bump(phase,0,.32,.34,.72)+bump(phase,leave+.41,leave+.92,leave+1.02,leave+1.42)
    a[l]=X(-90*aim*(1-fold))@Y(g*(elbow*aim+83*fold))@X(-80*palm)
    a[h+'palm']=Y(-g*46*palm)
    hand(a,g,4*(1-palm),6*(1-palm),12-4*palm)
    a['head']=X(-9*shock+6*aim)
    a[names(-g)[0]]=X(9*shock)@Z(g*(68-9*shock))
    p=r.p[u]-r.p['abdomen'];delta=p-mv(X(tilt),p)+vec(0,-.32-.92*z,.56*(bump(phase,0,.18,.32,.60)+bump(phase,leave+.74,leave+1.04,leave+1.21,leave+1.44)))
    q=ground(r,a,t,au,delta)
    b=q[h+'palm'];i=np.searchsorted(t,1.45);low=bottom(b)
    q['desk']=Box(vec(b.c[i,0],low[i]-.20,b.c[i,2]-1.84),vec(3.2,.20,2.27),I).batch(len(t))
    share=.105*lean
    cop=(r.com(q)-share[:,None]*b.c)/(1-share[:,None])
    foot=q['leg_R_foot']
    au.check('足圧','支持矩形',np.maximum(abs(cop[:,2]-foot.c[:,2])-foot.h[2],abs(cop[:,0])-foot.c[:,0]-foot.h[0]))
    fixed=(t>=1.30)&(t<=leave)
    au.check('滑り','掌',np.where(fixed,np.linalg.norm(b.c-b.c[i],axis=1),0),.002)
    au.check('荷重中離脱','掌',np.where(fixed|(share>EPS),abs(sat(b,q['desk'])),0))
    return q,au,dict(touch=1.30,load=float(share.max()),free=2.09 if load else 1.30,lift=leave,comZ=[float(r.com(q)[:,2].min()),float(r.com(q)[:,2].max())]),a,delta
if __name__=='__main__':
    for m in ('F-std','M-std'):
        r=Body(m)
        for k in ('press','touch'):
            q,a,d,_,_=desk(r,k,1,timeline(3.6));print(m,k,d,inspect(r,q,a))


def feet(r,k,g,t):
    au=Audit(t);a=neutral();s=sides(g);support=sides(-g)
    step=k in ('step','edge','slope')
    ramp=4 if k=='slope' else 0
    dz=-.68 if ramp else 0.
    targets={}
    shock=bump(t,1.08,1.31,1.37,1.92)
    a['head']=X(-7*shock)
    if k=='land':
        # First contact at 0.56. Match pelvis velocity into compression before reversing.
        from scipy.interpolate import CubicHermiteSpline
        def herm(knots,pos,speed):return CubicHermiteSpline(knots,pos,speed)(t)
        y=herm([0,.56,.79,1.34,3.6],[.64,-.63,-1.26,-.44,-.44],[0,-4.4,0,0,0])
        air=np.maximum(0,1.27*(1-(t/.56)**2))
        targets={l:vec(0,air) for l in 'RL'}
        dx=g*herm([0,.56,.8,1.52,2.35,3.6],[0,.71,.97,-.91,0,0],[0,1.7,0,0,0,0])
        shock=bump(t,.59,.81,.89,1.42);z=0
        a['abdomen']=X(-7*shock)
        a['head']=X(5*bump(t,.65,.89,.93,1.59))
        d=dict(landing=.56,reversal=.8)
    else:
        supportShift=sm(t,0,.59);travel=sm(t,1.26,1.79)
        height=bump(t,.63,1.05,1.54,2.03)
        footstep=(.61 if k=='edge' else 0)*travel
        fx=(2.85 if k=='edge' else 1.13 if step else 0)*g*travel
        fz=(-1.30 if step and k!='edge' else 0)*travel
        targets[s]=vec(fx,1.03*height+footstep,fz)
        load=sm(t,2.07,3.04)
        dx=g*(-1.40*supportShift+(.12 if not step else .42)*shock)+(g*1.40+fx*.66)*load
        y=-.52-.18*supportShift-.25*bump(t,1.89,2.13,2.18,2.63)+.12*load
        z=dz+.62*fz*load
        a['abdomen']=Z(g*(2.6 if not step else 4.2)*shock)
        d=dict(liftoff=.63,touchdown=2.03,transfer=2.07,groundAngle=ramp)
    for j,l in [(g,s),(-g,support)]:
        a['arm_'+l+'_upper']=X(j*g*12*shock)@Z(-j*(68-12*shock))
        a['arm_'+l+'_lower']=Y(j*18*shock)
    delta=vec(dx,y,z);q=ground(r,a,t,au,delta,targets,ramp)
    if k=='edge':q['step']=Box(vec(g*6.08,.305,0),vec(3,.305,6),I).batch(len(t))
    b=q['leg_'+support+'_foot'];C=r.com(q)
    d['comX']=[float(x) for x in np.interp([.64,1.25,2.03,2.07,3.5],t,C[:,0])]
    if k!='land':
        diff=mv(inv(b.R),C-b.c-vec(0,(C[:,1]-b.c[:,1])/np.cos(np.deg2rad(ramp)),0))
        v=abs(diff)-b.h
        au.check('片足投影',support,np.where((t>=.63)&(t<=2.03),np.maximum(v[:,0],v[:,2]),0))
        top=q['step' if k=='edge' else 'floor']
        au.check('引継接地',s,np.where(t>=2.03,abs(sat(top,q['leg_'+s+'_foot'])),0))
    return q,au,d,a,delta

def life(r,k,g,t):
    au=Audit(t);a=neutral();amp=.73 if k=='quiet' else 1.
    w=lambda d:bump(t,.5+d,1.48+d,2.04+d,2.91+d)
    rise=amp*w(0)
    y=-.47-.56*rise+.045*np.sin(t*2*np.pi/3.6)**2
    delta=vec(-g*.51*rise,y,-.21*rise)
    a['abdomen']=X(-5*rise)@Z(g*1.8*rise)
    a['chest']=X(1.4+1.3*np.sin(2*np.pi*t/3.6)+3*w(.04))
    a['head']=X(-2.8*w(.09))@Y(g*10*w(.12))
    for j in [1,-1]:
        u,l,h=names(j)
        a[u]=X(22*amp*w(0))@Z(j*(-72+11*rise))
        a[l]=Y(j*54*amp*w(.045))
        a[h+'palm']=Y(-j*26*amp*w(.16))
        hand(a,j,4+41*amp*w(.23),6+31*amp*w(.23),12+5*w(.21))
    # Relative rotation follows measured thorax acceleration in a damped oscillator.
    track=ground(r,a,t,Audit(t),delta)['chest'].c[:,1];dt=t[1]-t[0]
    accel=np.gradient(np.gradient(track,dt),dt)
    angle=np.zeros(len(t));v=0.
    for i in range(1,len(t)):
        v+=dt*(-2*.59*15*v-225*angle[i-1]-11*accel[i])
        angle[i]=angle[i-1]+dt*v
    swing=1.12+angle
    if k=='fixed':swing*=0
    if r.model[0]=='F':
        for s in 'RL':a['breast_'+s]=X(swing)
        au.check('追従端','胸',np.maximum(-swing,swing-2.4))
    q=ground(r,a,t,au,delta)
    return q,au,dict(range=[float(swing.min()),float(swing.max())] if r.model[0]=='F' else [],release=[2.04,2.085,2.20,2.27],relative=swing[::12].round(5) if r.model[0]=='F' else []),a,delta

def reflex(r,k,g,t):
    au=Audit(t);a=neutral();u,l,h=names(g)
    approach=bump(t,.1,1.16,1.45,2.18)
    a[u]=X(26*approach)@Z(-g*68);a[l]=Y(g*22*approach)
    delta=vec(0,-.5,0)
    def tip(q):
        z=np.stack([q[h+n+'1'].vertices() for n in FINGERS],axis=1)
        return z.reshape(len(t),-1,3)
    before=tip(r.fk(len(t),a,delta))
    target=before.reshape(-1,3)[before[:,:,2].argmin()]+vec(0,0,-.65 if k=='miss' else 0)
    hits=np.flatnonzero(before[:,:,2].min(1)<=target[2]+1e-8)
    when=t[hits[0]] if len(hits) else 9.
    def after(delay):return bump(t,when+delay,when+.30+delay,when+.36+delay,when+.97+delay)
    a[h+'palm']=Y(-g*22*after(0))
    a[l]=Y(g*(22*approach-11*after(.05)))
    a[u]=X(26*approach-9*after(.10))@Z(-g*68)
    a['abdomen']=X(6*after(.15));a['head']=X(-4*after(.19))
    q=ground(r,a,t,au,delta)
    q['pad']=Box(target-vec(0,0,.22),vec(1.2,1.2,.22),I).batch(len(t))
    dist=float(tip(q)[:,:,2].min()-target[2])
    au.check('反応','接触条件',abs(dist-(.65 if k=='miss' else 0)))
    return q,au,dict(impact=None if when==9 else when,distance=dist),a,delta

groups={cup:['common','close','normal','keep','release','cancel'],desk:['touch','press'],feet:['balance','step','edge','slope','land'],life:['fixed','breath','quiet'],reflex:['hit','miss']}
actions={k:f for f,ks in groups.items() for k in ks}
def trial(m,k,g,hz=240):
    r=Body(m);f=actions[k];t=timeline(4.85 if f==cup else 4.0 if f==desk else 3.6,hz)
    return r,t,*f(r,k,g,t)
