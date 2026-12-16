from body import *
import multiprocessing as mp
def test(job):
    m,k,g=job
    r,t,q,a,d,angles,delta=trial(m,k,g)
    inspect(r,q,a)
    vmax=0;edge=0;peak=0
    for n in r.b:
        v=np.diff(q[n].c,axis=0)*240
        vmax=max(vmax,float(np.linalg.norm(v,axis=1).max()))
        edge=max(edge,float(abs(v[[0,-1]]).max()))
        peak=max(peak,float(np.linalg.norm(np.diff(v,axis=0),axis=1).max()))
    if k in ('common','close','normal','keep','release','cancel'):
        h=names(g)[2];b=q[h+'palm']
        d['rootAngles']=[float(Rotation.from_matrix(angles[h+n+'0'][420]).magnitude()*180/np.pi) for n in FINGERS]
        if k=='release':
            a.check('支持喪失','落下開始',int(d['land'] is None))
            if d['land']:
                j=int(round(240*d['loss']));v=q['object'].c[:,1]
                a.check('支持中落下','物',int(not(v[j]==v[j-1] and v[j+1]<v[j])))
        if k=='cancel':a.check('取消','台',np.ptp(q['object'].c[:,1]))
        if k=='keep':a.check('保持','台',int(d['land'] is not None))
        d['rotationAtShock']=np.rad2deg(Rotation.from_matrix(b.R[588].T@b.R[627]).magnitude())
    return dict(model=m,side=g,k=k,hz=240,frames=len(t),speed=vmax,dv=peak,boundary=edge,details=d,metrics=a.peaks,events=a.events)
if __name__=='__main__':
    jobs=[(m,k,g) for m in models for g in (1,-1) for k in actions]
    with mp.Pool(5) as p:
        data=[]
        for z in p.imap(test,jobs):
            data.append(z)
            if z['events']:print(z['model'],z['k'],z['side'],[(e['part'],round(e['peak'],4))for e in z['events']][:4],flush=True)
    dump('body.json',data)
