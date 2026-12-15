"""Common OBB gate. Call inspect for an arbitrary sequence of Box.batch(N) tracks."""
from rig import *
EPS=1e-6
class Audit:
    def __init__(self,t):self.t=t;self.events=[];self.peaks={}
    def check(self,cat,part,values,tol=EPS):
        v=np.broadcast_to(values,self.t.shape);assert np.isfinite(v).all()
        pk=int(v.argmax());peak=max(0.,float(v[pk]))
        self.peaks[cat]=max(self.peaks.get(cat,0),peak)
        hit=np.flatnonzero(v>tol)
        if len(hit):
            self.events.append(dict(kind=cat,part=part,start=self.t[hit[0]],end=self.t[hit[-1]],peakTime=self.t[pk],peak=round(peak,9),samples=len(hit)))
    def inspect(self,q,r=None):
        # Only invariant bind overlaps at the armpit and the thorax join can be inherited.
        base=r.fk(1,neutral()) if r else {}
        rad={n:b.radius() for n,b in q.items()}
        for (n,a),(m,b) in itertools.combinations(q.items(),2):
            if n==b.parent or m==a.parent:
                self.check('隙間',n+'/'+m,-sat(a,b));continue
            if n not in base and m not in base and r:continue
            if np.all(((abs(a.c-b.c)-rad[n]-rad[m])>0).any(1)):continue
            d=sat(a,b)
            if (n.startswith('breast') or m.startswith('breast')) and n in base and m in base:
                z=max(0.,float(sat(base[n],base[m])[0]))
                if z:
                    self.peaks['既存接合最大']=max(self.peaks.get('既存接合最大',0),float(d.max()))
                    d=d-z
            cat='干渉'
            if any(x.startswith(('floor','step','desk','pad')) for x in (n,m)):cat='床・台'
            elif 'object' in (n,m):cat='物'
            self.check(cat,n+'/'+m,d)
            if cat=='床・台' and (n.endswith('foot') or m.endswith('foot')):self.check('足先含む足箱',n+'/'+m,d)
        return self

def physics(job):
    from fall import fall
    model,k,g=job;r=Rig(model);duration=7 if k in ('roll','catch') else 3;t=np.linspace(0,duration,duration*1440+1)
    q,d,xml=fall(r,k,g,duration)
    if model=='F-std' and g==1:Path('models/'+k+'.xml').write_text(xml)
    a=Audit(t).inspect(q,r)
    a.check('移行','速度・姿勢',d['jump']);a.check('角度',d['maxJoint'],d['limitError'])
    a.check('静止','骨盤終速',np.where(t==duration,d['endSpeed'],0),.1)
    if k=='catch':a.check('手支持','両掌・頭',int('head' in d['contacts'] or not all('hand_'+s+'_palm' in d['contacts'] for s in 'RL')))
    if k=='kneel':a.check('膝接地','下腿',int(not any(n.endswith('shin') for n in d['contacts'])))
    if k=='ledge':
        old,_,_=fall(r,k,g,3,guard=False)
        d['withoutGuard']=max(0.,max(float(sat(b,h).max()) for n,b in old.items() if n.endswith('foot') for m,h in old.items() if m.startswith(('step','floor'))))
    return dict(model=model,case=k,side=g,rate=1440,duration=duration,metrics=a.peaks,events=a.events,details=d)
if __name__=='__main__':
    import multiprocessing as mp
    jobs=[(m,k,g) for m in models for k in ('front','side','back','catch','kneel','ledge','roll') for g in ((1,-1) if k in ('roll','side') else (1,))]
    Path('models').mkdir(exist_ok=True)
    with mp.Pool(5) as pool:
        data=[]
        for z in pool.imap(physics,jobs):
            data.append(z);print(z['model'],z['case'],z['side'],len(z['events']),z['details']['endSpeed'],flush=True)
        dump('falls.json',data)
