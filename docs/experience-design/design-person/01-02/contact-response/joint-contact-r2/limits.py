from audit import *
def elbow(r,g,angles,roll=-25,offset=0):
    s='R' if g==1 else 'L';u='arm_'+s+'_upper';l='arm_'+s+'_lower';p='hand_'+s+'_palm'
    a=neutral();a[l]=X(roll)@Y(g*angles);N=len(angles)
    q=r.fk(N,a);S=r.p[u]+r.lift
    # Fix palm centre in world space. Search only about the target ray.
    target=q[p].c;axis=target-S;axis=axis/np.linalg.norm(axis,axis=1)[:,None]
    M=Rotation.from_rotvec(axis*np.deg2rad(g*offset)[:,None]).as_matrix()
    a[u]=M@a[u];q=r.fk(N,a)
    return q,np.linalg.norm(q[p].c-target,axis=1)
def test(r,g):
    v=np.arange(0,128.25,.25);steps=np.arange(-24,24.1,1)
    a=np.repeat(v,len(steps));x=np.tile(steps,len(v));q,err=elbow(r,g,a,-25*ease(a,0,90),x)
    s='R' if g==1 else 'L';start=r.fk(1,neutral())
    fail=np.zeros(len(a),bool)
    for n,b in q.items():
        if not n.startswith(('arm_'+s,'hand_'+s)):continue
        for m in ['head','neck','chest','abdomen','pelvis']+(['breast_R','breast_L'] if r.model[0]=='F' else []):
            if np.all(((abs(b.c-q[m].c)-b.radius()-q[m].radius())>0).any(1)):continue
            val=sat(b,q[m])
            if m==b.parent:fail|=val<-EPS
            else:fail|=val>max(0,sat(start[n],start[m])[0])+EPS
    stop=0;first=None;sol=[]
    for i,mask in enumerate(fail.reshape(len(v),-1)):
        if mask[len(steps)//2] and first is None:first=v[i]
        valid=steps[~mask]
        if not len(valid):break
        sel=valid[abs(valid).argmin()]
        sol.append(sel);stop=v[i]
    return dict(model=r.model,side=g,first=first,last=stop,maxOffset=float(max(map(abs,sol))),drift=float(err.max()),path=[(v[i],z) for i,z in enumerate(sol) if i==0 or z!=sol[i-1]])
def knee(m,g,k):
    r=Rig(m,k);a=neutral();u=np.arange(0,140.25,.25);s='R' if g==1 else 'L';l='leg_'+s+'_'
    a[l+'shin']=X(-u);q=r.fk(len(u),a)
    d=sat(q[l+'thigh'],q[l+'foot']);gap=-sat(q[l+'thigh'],q[l+'shin'])
    return dict(model=m,side=g,pivot=k,first=float(u[d>EPS][0]) if np.any(d>EPS) else None,gap=max(0,float(gap.max())),clearance=-float(d.max()))
if __name__=='__main__':
    dump('hinges.json',dict(elbow=[test(Rig(m),g) for m in models for g in [1,-1]],knee=[knee(m,g,k) for m in models for g in [1,-1] for k in (0,.44,.72)]))
