"""Run a new CSV rotation track through the same geometry gate, without writing to the game."""
from audit import *
import argparse
def replay(model,keys,ground=False):
    r=Rig(model);a=neutral()
    fields=list(keys[0]);time=V([float(x['s']) for x in keys])
    if time[0]!=0 or not (np.diff(time)>0).all():raise ValueError('Start at 0 and increase time')
    t=np.unique(np.r_[time,np.arange(0,time[-1],1/240)])
    limits={}
    for row in csv.DictReader(open('axes.csv',encoding='utf-8-sig')):
        if row['model']==model:
            k=row['joint']+'.'+row['axis']
            limits.setdefault(k,[0,0])[int(float(row['request'])>0)]=float(row['connected'])
    checks=Audit(t);vecs={}
    for key in fields:
        if key=='s':continue
        lo,hi=limits[key];v=np.interp(t,time,[float(row[key])for row in keys])
        checks.check('角度',key,np.maximum(lo-v,v-hi))
        n,axis=key.split('.');g=-1 if '_L_' in n else 1
        if n.startswith('hand_') and not n.endswith('palm'):
            if 'thumb0' in n:vecs[key]=v;continue
            a[n]=Y(g*v)
        elif 'upper' in n:
            vecs[key]=v
        else:
            if 'shin' in n:checks.check('逆曲げ',key,-v)
            vecs[key]=v*(-1 if 'shin' in n else 1 if axis=='X' else g)
    for n in r.b:
        if not any(k.startswith(n+'.') for k in vecs):continue
        g=-1 if '_L_' in n else 1
        x,y,z=[vecs.get(n+'.'+i,0)for i in 'XYZ']
        if 'upper' in n:a[n]=X(x)@Z(g*(z-68))
        elif 'thumb0' in n:a[n]=Z(g*(53-z))@Y(g*vecs.get(n+'.Y',12))
        elif 'lower' in n:a[n]=Y(y)@X(x)
        else:a[n]=Z(z)@X(x)@Y(y)
    q=r.fk(len(t),a)
    if ground:
        q['floor']=Box(vec(0,-.5,0),vec(28,.5,28),I).batch(len(t))
        for s in 'RL':
            n='leg_'+s+'_foot';p=q[n].vertices()[:,[0,1,4,5]]
            checks.check('滑り',n,np.linalg.norm(p-p[:1],axis=-1).max(1),.002)
    checks.inspect(q,r)
    return dict(model=model,commit=BASE,points=len(t),events=checks.events,metrics=checks.peaks)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('model',choices=models);p.add_argument('csv');p.add_argument('--fixed-feet',action='store_true')
    args=p.parse_args()
    result=replay(args.model,list(csv.DictReader(open(args.csv,encoding='utf-8-sig'))),args.fixed_feet)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if result['events']:raise SystemExit(1)
