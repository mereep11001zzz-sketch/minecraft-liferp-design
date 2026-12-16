"""Offline articulated impact bench. Copy qpos/qvel into a fresh simulation at release."""
from controller import *
import mujoco as mj

def fmt(x):return ' '.join('%.13g'%v for v in x)
def quat(R):return fmt(np.roll(Rotation.from_matrix(R).as_quat(),1))
def fall(r,k,g,duration=2,rate=1440,guard=True):
    a=neutral()
    side=k in ('side','roll')
    for j,s in [(1,'R'),(-1,'L')]:
        a['arm_'+s+'_upper']=X(88 if k=='catch' else 4)@Z(-j*(77 if side else 81))
        a['arm_'+s+'_lower']=Y(j*(4 if k=='catch' else 8))
        if k=='catch':
            # Axial roll about the humeral centreline before the elbow hinge.
            a['arm_'+s+'_lower']=X(-90)@a['arm_'+s+'_lower']
            a['arm_'+s+'_lower']=a['arm_'+s+'_lower']@X(-70)
            a['hand_'+s+'_palm']=Y(-j*52)
        if k=='kneel':
            a['leg_'+s+'_thigh']=X(18)
            a['leg_'+s+'_shin']=X(-88)
            a['leg_'+s+'_foot']=X(24)
    q=r.fk(1,a);p=r.p
    terrain={}
    if k in ('roll','ledge'):
        # Three steps. Lower landings extend along the chosen side.
        for i in range(3):
            terrain['step'+str(i)]=Box(vec(g*(i*6+.5),-2-i*2,0) if side else vec(0,-2-i*2,i*7-.5),vec(3,2,18) if side else vec(18,2,3.5),I)
    floor=-6 if terrain else 0
    terrain['floor']=Box(vec(0,floor-1,0),vec(70,1,70),I)
    def geom(n,b):
        return f'<geom name="{n}" pos="{fmt(b.c)}" size="{fmt(b.h)}" quat="{quat(b.R)}"/>'
    limits={}
    def body(n,prev):
        R=a.get(n,I)
        text=f'<body name="{n}" pos="{fmt(p[n]-prev)}" quat="{quat(R)}">'
        if n=='pelvis':text+='<freejoint/>'
        else:
            j=1 if '_R_' in n else -1
            ax,lo,hi,c={
                'abdomen':([1,0,0],-14,10,1.6),'chest':([1,0,0],-16,10,1.8),
                'neck':([1,0,0],-6,6,.35),'head':([1,0,0],-13,12,.65),
                'upper':([1,0,0],-28,94,1.2),'lower':([0,j,0],0,112,.45),
                'palm':([0,j,0],-55,4,.09),'thigh':([1,0,0],-18,80,2.),
                'shin':([-1,0,0],0,112,1.),'foot':([1,0,0],-22,26,.3)
            }[n.split('_')[-1]]
            start={'upper':88 if k=='catch' else 4,'lower':4 if k=='catch' else 8,
                   'palm':-52 if k=='catch' else 0,'thigh':18 if k=='kneel' else 0,'shin':88 if k=='kneel' else 0,'foot':24 if k=='kneel' else 0}.get(n.split('_')[-1],0)
            if k=='catch' and n.endswith('upper'):lo=82
            if k=='catch' and n.endswith('lower'):hi=10
            if k=='catch' and n in ('abdomen','chest','neck','head'):lo=-3
            if k=='catch' and n.endswith('palm'):hi=-48
            if n=='chest' and r.model[0]=='F':lo=0
            limits[n]=[lo-start,hi-start]
            axis=R.T@ax if n.endswith('upper') else X(70)@ax if k=='catch' and n.endswith('lower') else ax
            text+=f'<joint name="{n}" axis="{fmt(axis)}" range="{lo-start} {hi-start}" damping="{c*(360 if k in ('catch','kneel') else 1)}" stiffness="{c*(6500 if k in ('catch','kneel') else 2)}" margin="0.001"/>'
        b=r.b[n];text+=geom(n,Box(b.c-p[n],b.h,b.R))
        for child,x in r.b.items():
            if x.parent!=n:continue
            if child.startswith('breast'):text+=geom(child,Box(x.c-p[n],x.h,x.R))
            elif n.endswith('palm'):
                for h in [child,child[:-1]+'1']:
                    # Fold static pads into the palm rigid body, preserving base transforms.
                    y=q[h].at(0);P=q[n].at(0);U=P.R.T
                    text+=geom(h,Box(U@(y.c-P.c)+b.c-p[n],y.h,U@y.R))
            else:text+=body(child,p[n])
        return text+'</body>'
    xml=f'''<mujoco><compiler angle="degree"/><option gravity="0 -157 0" timestep="{1/rate}" integrator="implicitfast" iterations="60"/>
    <default><geom type="box" density=".045" friction=".82 .01 .002" margin="{.004 if guard else 0}" solref=".002 1" solimp=".99 .999 .001"/><joint solreflimit=".002 1" solimplimit=".99 .999 .001"/></default>
    <worldbody>{''.join(geom(n,x) for n,x in terrain.items())}{body('pelvis',vec())}</worldbody></mujoco>'''
    m=mj.MjModel.from_xml_string(xml);d=mj.MjData(m)
    axis=vec(0,0,-g) if side else vec(1 if k in ('back','ledge') else -1,0,0)
    # Start on the tipping edge. Initial velocity includes angular momentum.
    rot0=Rotation.from_rotvec(axis*np.deg2rad(66 if k=='catch' else 19 if k!='kneel' else 15)).as_matrix()
    base=r.pel+r.lift
    vv=np.vstack([(x.at(0).vertices()-base)@rot0.T for x in q.values()])
    origin=vec(0,-vv[:,1].min()+.008,0)
    if k=='roll':origin[0]=g*(-.4)
    d.qpos[:3]=origin;d.qpos[3:7]=np.fromstring(quat(rot0),sep=' ')
    omega=axis*(1.55 if k=='roll' else 0.15 if k in ('catch','kneel') else 1.35)
    d.qvel[:3]=np.cross(omega,-vv[vv[:,1].argmin()]);d.qvel[3:6]=omega
    mj.mj_forward(m,d)

    pre,orient,seedError,speed=lead(m,d,k,axis,rot0,omega,rate)
    e=mj.MjData(m);e.qpos[:]=d.qpos;e.qvel[:]=d.qvel;mj.mj_forward(m,e)
    jump=max(np.max(abs(d.geom_xpos-e.geom_xpos)),np.max(abs(d.geom_xmat-e.geom_xmat)),np.max(abs(d.cvel-e.cvel)))
    d=e;N=round(rate*duration)+1
    pos=np.empty((N,m.ngeom,3));mat=np.empty((N,m.ngeom,3,3));angles=np.empty((N,len(limits)))
    vel=[];contacts={}
    lo,hi=np.deg2rad(V(list(limits.values()))).T
    maxcorr=0.;angcorr=0.;toe=0.
    for i in range(N):
        pos[i]=d.geom_xpos;mat[i]=d.geom_xmat.reshape(-1,3,3);angles[i]=np.rad2deg(d.qpos[7:])
        vel.append(np.linalg.norm(d.qvel[:3]))
        for c in d.contact:
            if c.efc_address>=0:
                names=tuple(m.geom(int(l)).name for l in c.geom)
                if any(n in terrain for n in names):
                    h=next(n for n in names if n not in terrain)
                    contacts.setdefault(h,round(i/rate,5))
        if i<N-1:
            mj.mj_step(m,d)
            if guard:
                x=d.qpos[7:]
                angcorr=max(angcorr,np.max(np.maximum(lo-x,x-hi)))

                np.clip(x,lo,hi,out=x)
            mj.mj_forward(m,d)
            if guard:
                # Project into all active terrain half spaces; never move an individual toe.
                for _ in range(5):
                    corr=None;worst=1e-8
                    for c in d.contact:
                        if c.dist>=-worst:continue
                        a0,b0=c.geom
                        if m.geom_bodyid[a0]==0 or m.geom_bodyid[b0]==0:
                            worst=-c.dist;corr=c.frame[:3]*worst*(1 if m.geom_bodyid[a0]==0 else -1)
                            if m.geom(int(max(a0,b0))).name.endswith('foot'):toe=max(toe,worst)
                    if corr is None:break
                    maxcorr=max(maxcorr,worst)
                    d.qpos[:3]+=corr
                    mj.mj_forward(m,d)
    assert np.isfinite(pos).all() and abs(d.time-duration)<.0001
    ll=V(list(limits.values()))
    ex=np.maximum(ll[:,0]-angles,angles-ll[:,1])
    i,j=np.unravel_index(ex.argmax(),ex.shape)
    info=dict(maxProjection=maxcorr,toeProjection=toe,angleProjection=np.rad2deg(angcorr),jump=float(jump),endSpeed=round(vel[-1],4),limitError=max(0.,round(ex[i,j],5)),maxJoint=list(limits)[j],limitTime=i/rate,contacts=contacts)
    info.update(seedError=seedError,incomingSpeed=speed)
    if k not in ('roll','ledge'):
        after,basis=stand(m,d,k,rate)
        info['returnVelocityDelta']=float(np.max(np.linalg.norm(((after[0]-pos[-1])-(pos[-1]-pos[-2]))*rate,axis=-1)))
        info['returnStep']=float(np.max(np.linalg.norm(after[0]-pos[-1],axis=-1)))
        pos=np.concatenate([pos,after]);mat=np.concatenate([mat,basis])
    pos=np.concatenate([pre,pos]);mat=np.concatenate([orient,mat])
    out={m.geom(l).name:Box(pos[:,l],m.geom_size[l].copy(),mat[:,l],r.b[m.geom(l).name].parent if m.geom(l).name in r.b else '') for l in range(m.ngeom)}
    return out,info,xml

def simulation(m,k,g):
    r=Body(m);span=7 if k in ('roll','catch') else 3
    q,d,xml=fall(r,k,g,span)
    if m=='F-std' and g==1:Path('models/'+k+'.xml').write_text(xml,encoding='utf8')
    return r,q,d,span
def score(job):
    m,k,g=job;r,q,d,span=simulation(m,k,g)
    t=np.arange(len(q['head'].c))/1440;au=Audit(t)
    inspect(r,q,au)
    au.check('切替','姿勢速度',d['jump'])
    au.check('角度',d['maxJoint'],d['limitError'])
    au.check('終速','骨盤',d['endSpeed'],.1)
    au.check('移行誤差','制御速度',d['seedError'],.001)
    if k=='catch':au.check('支持','掌',int('head' in d['contacts'] or not all('hand_'+s+'_palm' in d['contacts']for s in 'RL')))
    if k=='kneel':au.check('膝','下腿',int(not any(n.endswith('shin') for n in d['contacts'])))
    if k=='ledge':
        old,_,_=fall(r,k,g,span,guard=False)
        d['rawFoot']=max(float(sat(b,h).max()) for n,b in old.items() if n.endswith('foot') for m,h in old.items() if m.startswith(('step','floor')))
    if k not in ('roll','ledge'):
        idx=(span+1)*1440
        au.check('復帰位置','切替の1刻み',d['returnStep'],.001)
        d['returnPeak']=max(float(np.linalg.norm(np.diff(b.c[idx:],axis=0),axis=1).max()*1440)for b in q.values())
        d['endFeet']=[float(bottom(q['leg_'+s+'_foot'])[-1])for s in 'RL']
    return dict(model=m,k=k,side=g,frames=len(t),hz=1440,metrics=au.peaks,events=au.events,details=d)
impacts=['front','side','back','kneel','catch','ledge','roll']
if __name__=='__main__':
    import multiprocessing as mp
    jobs=[(m,k,g) for m in models for k in impacts for g in ([1,-1] if k in ('side','roll') else [1])]
    with mp.Pool(4) as pool:
        data=[]
        for z in pool.imap(score,jobs):
            data.append(z)
            print(z['model'],z['k'],z['side'],[(e['part'],round(e['peak'],5))for e in z['events']][:6],flush=True)
    dump('falling.json',data)
