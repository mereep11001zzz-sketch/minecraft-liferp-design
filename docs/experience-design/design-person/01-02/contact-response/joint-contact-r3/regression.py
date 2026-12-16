"""Cross-rate and event regressions. Verify the release gate with a delayed support-loss event."""
from body import *
import tempfile
def study():
    data=[]
    for m,g in [('F-std',1),('M-std',-1)]:
        for k in ['land','press','step','keep','release','hit','miss','breath']:
            for hz in (240,480):
                r,t,q,au,d,*_=trial(m,k,g,hz)
                assert not inspect(r,q,au)
                for n in ('pelvis','head','hand_'+sides(g)+'_palm'):
                    b=q[n];v=np.diff(b.c,axis=0)*hz
                    ang=Rotation.from_matrix(inv(b.R[:-1])@b.R[1:]).magnitude()*180/np.pi
                    dv=np.linalg.norm(np.diff(v,axis=0),axis=1)
                    data.append(dict(model=m,k=k,part=n,hz=hz,maxSpeed=np.linalg.norm(v,axis=1).max(),maxDeltaV=dv.max(),at=(dv.argmax()+1)/hz,degPerSample=ang.max()))
        r=Rig(m);t=timeline(2.5);a=motion(r,'land',g,t)[0]
        j=trial(m,'land',g)[2]
        for key,q,at in [('J2',a,.60),('J3',j,.56)]:
            b=q['pelvis'];v=np.diff(b.c[:,1])*240;i=round(240*at)
            print(m,key,round(float(v[i-1]),5),round(float(v[i]),5))
    table('continuity.csv',data)
def negative():
    r=Body('F-std');t=timeline(4.85)
    q,au,d,_,_=cup(r,'keep',1,t)
    h=q['hand_R_palm'];o=q['object']
    held=(t>1.72)&(t<3.42);u=sm(t,2.48,2.54)
    record={}
    for k in ['position','rotation','thumb','early']:
        a=Audit(t);b=deepcopy(q)
        if k=='position':b['object'].c+=vec(.014*u)
        if k=='rotation':b['object'].R=b['object'].R@Y(4*u)
        if k=='thumb':b['hand_R_thumb0'].c=b['hand_R_thumb0'].c+vec(3*u)
        if k=='early':b['object'].c-=vec(0,.15*u)
        x=b['object'];local=mv(inv(h.R),x.c-h.c)
        a.check('相対位置','object',np.where(held,np.linalg.norm(local-local[480],axis=1),0),.002)
        a.check('相対回転','object',np.where(held,abs(inv(h.R)@x.R-I).max((1,2)),0))
        a.inspect(b,r);assert a.events;record[k]=a.events
    with tempfile.TemporaryDirectory() as root:
        p=Path(root)/'saved.json';dump(p,dict(model=r.model,k='keep',frame=611,side=1))
        x=json.loads(p.read_text());j=x['frame'];track=trial(x['model'],x['k'],x['side'])[2]
        record['resume']=max(float(abs(getattr(b,key)[j:]-getattr(track[n],key)[j:]).max()) for n,b in q.items() for key in ['c','R'])
        assert record['resume']==0
    dump('negative.json',record)
if __name__=='__main__':study();negative()
