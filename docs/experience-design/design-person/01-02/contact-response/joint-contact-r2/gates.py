from motion import *
from copy import deepcopy
import multiprocessing as mp
from scipy.spatial import ConvexHull
# (joint, axis, lower request, upper request). The connected safe interval is measured, not assumed.
jobs=[('head','Y',-48,48),('head','X',-14,14),('head','Z',-10,10),('neck','X',-6,6),('neck','Z',-4,4),('chest','Y',-15,15),('chest','X',-16,10),('chest','Z',-8,8),('abdomen','X',-14,12),('abdomen','Y',-15,15),('abdomen','Z',-10,10),('arm_@_upper','X',-28,94),('arm_@_upper','Z',-22,48),('arm_@_lower','Y',0,114),('arm_@_lower','X',-80,80),('hand_@_palm','Y',-55,4),('hand_@_palm','Z',-14,14),('leg_@_thigh','X',-22,80),('leg_@_thigh','Y',-18,18),('leg_@_thigh','Z',-8,26),('leg_@_shin','X',0,114),('leg_@_foot','X',-42,42),('leg_@_foot','Z',-24,24)]
jobs+=[('hand_@_'+j+str(i),'Y',0,76 if not i else 85) for j in ('index','middle','ring','little') for i in range(2)]
jobs+=[('hand_@_thumb0','Y',0,105),('hand_@_thumb0','Z',0,58),('hand_@_thumb1','Y',-42,38)]
def run(m):
    r=Rig(m);rows=[]
    for j,axis,lo,hi in jobs:
        for g in ([1,-1] if '@' in j else [1]):
            n=j.replace('@','R' if g==1 else 'L')
            for end in [lo,hi]:
                if not end:continue
                a=neutral();u=np.linspace(0,end,abs(end)*2+1);v=np.r_[u,u[-2::-1]]
                if 'hand' in n and 'palm' not in n:
                    if 'thumb0' in n:
                        a[n]=Z(g*(53 if axis=='Y' else 53-v))@Y(g*(v if axis=='Y' else 12))
                    else:a[n]=Y(g*v)
                else:
                    R=dict(X=X,Y=Y,Z=Z)[axis](v*(-1 if 'shin' in n else 1 if axis=='X' else g))
                    a[n]=R@a.get(n,I)
                t=np.arange(len(v))/240
                q=r.fk(len(v),a);ev=Audit(t).inspect(q,r).events
                e=min(ev,key=lambda x:x['start']) if ev else None
                ix=max(0,round(e['start']*240)-1) if e else len(u)-1
                rows.append(dict(model=m,joint=n,axis=axis,request=end,connected=u[ix],reason=e['part'] if e else '',first=v[ix+1] if e else '',samples=len(v),restError=max(float(abs(b.c[0]-b.c[-1]).max())for b in q.values())))
    return rows
def regression():
    r=Rig('F-std');t=np.arange(601)/240;result={}
    for test,cat in [('gap','隙間'),('pierce','干渉'),('floor','床・台'),('object','物'),('slip','滑り'),('reverse','逆曲げ'),('early','解放順')]:
        a=Audit(t);q=r.fk(len(t),neutral())
        if test=='gap':q['head'].c=q['head'].c+vec(0,.003*pulse(t),0)
        if test=='pierce':q['hand_R_index1'].c=q['head'].c
        if test=='floor':q['floor']=Box(vec(0,-.48,0),vec(9,.5,9),I).batch(len(t))
        if test=='object':
            q,_,_=grip(r,'cup',1,t);q['object'].c+=vec(.003)
        if test=='slip':
            b=q['leg_R_foot'];b.c=b.c+vec(.03*ease(t))
            a.check(cat,'leg_R_foot',np.linalg.norm(b.c-b.c[0],axis=1),.002)
        if test=='reverse':
            ang=-3*pulse(t);a.check(cat,'leg_R_shin',-ang)
        if test=='early':
            q,_,_=grip(r,'cup',1,t);y=q['object'].c[:,1];y-=.1*ease(t,1.55,1.6)
            a.check(cat,'cup',np.where(t<=1.74,q['palm'].c[:,1]-y,0))
        a.inspect(q,None if test in ('object','early') else r)
        assert any(z['kind']==cat for z in a.events);result[test]=a.events
    q,a,d=grip(r,'cup',1,t,True);assert not d['lift'] and np.ptp(q['object'].c[:,1])==0 and not a.events
    result['cancel']='台上維持'
    # File round trip and replay of the remaining hand samples (deterministic bench).
    import tempfile
    q,a,d=grip(r,'cup',1,t)
    with tempfile.TemporaryDirectory() as p:
        f=Path(p)/'snap.json';dump(f,dict(model=r.model,case='cup',g=1,at=302,rate=240))
        s=json.loads(f.read_text());other,_,_=motion(Rig(s['model']),s['case'],s['g'],np.arange(601)/s['rate'])
        result['resume']=max(float(abs(q[n].c[s['at']:]-b.c[s['at']:]).max()) for n,b in other.items())
        assert result['resume']==0
    dump('negative.json',result)
if __name__=='__main__':
    regression()
    with mp.Pool(5) as pool:table('axes.csv',sum(pool.map(run,models),[]))
