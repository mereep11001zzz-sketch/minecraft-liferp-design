from motion import *
from replay import replay
import multiprocessing as mp
def wrist(job):
    m,k,g=job;r=Rig(m);t=np.arange(601)/240;q,au,d=grip(r,k,g,t)
    q['palm'].parent='lower';origin=q['palm'].c-vec(g*r.L/2)
    rest=Box(vec(-g*r.arm/2),vec(r.arm/2,r.W/2,r.T/2),I)
    sweep=[]
    for angle in range(0,41):
        q['lower']=rest.world(Y(g*angle),origin).batch(len(t))
        e=Audit(t).inspect(q).events
        sweep.append(max([x['peak']for x in e]+[0]))
    i=np.where(q['object'].c[:,1]<q['object'].c[410,1]-EPS)[0];drop=int(i[i>410][0])
    loss=np.flatnonzero((t>1.42)&(sat(q['object'],q['thumb1'])<-EPS))[0]
    assert drop>=loss and sweep[40]==0 and sweep[0]>0
    return dict(model=m,case=k,side=g,neutralMax=sweep[0],firstSafe=sweep.index(0),wrist=-40,remaining=sweep[40],supportOff=t[loss],firstDrop=t[drop])
def controlled(m):
    lines=[]
    for row in csv.DictReader(open('axes.csv',encoding='utf-8-sig')):
        if row['model']!=m or not row['reason']:continue
        axis=row['joint']+'.'+row['axis']
        # Sweep starts at the same zero as gates.py; default offset for thumb0.Y is overridden.
        trace=lambda v:[{'s':i*.5,axis:a} for i,a in enumerate([0,v,0])]
        reject=replay(m,trace(float(row['request'])))
        verify=replay(m,trace(float(row['connected'])))
        lines.append(dict(model=m,axis=axis,requested=row['request'],blocked=bool(reject['events']),accepted=row['connected'],repeat='要修正' if verify['events'] else '合格',cause=row['reason'],recheck=','.join(x['part']for x in verify['events'])))
    return lines
if __name__=='__main__':
    with mp.Pool(5) as p:
        table('wrist.csv',p.map(wrist,[(m,k,g)for m in models for k in sizes for g in [1,-1]]))
        table('blocked.csv',sum(p.map(controlled,models),[]))
