from motion import *
import multiprocessing as mp
def job(x):
    m,k,g,fast=x;t=np.arange(601)/240;r=Rig(m)
    q,a,d=motion(r,k,g,t,fast)
    if k in sizes and not d['lift']:a.check('荷重','把持',1)
    # Persist the first sample, middle, last and samples bracketing transitions.
    cuts=[0,150,300,450,600]
    if k in sizes:cuts += [191,192,193,417,418,419,420,454,455]
    elif k in ('press','touch'):cuts += [161,162,163,479,480,481]
    elif k in steps:cuts += [179,180,181,419,420,421]
    elif k in ('miss','hit'):cuts += [209,210,211,222,223]
    if k in sizes:part='object'
    else:part=('hand_'+('R' if g>0 else 'L')+'_palm') if k not in steps+['leg','land','slope'] else 'leg_'+('R' if g>0 else 'L')+'_foot'
    d['track']=[(i,q[part].c[i].round(6)) for i in sorted(cuts)]
    d['part']=part
    return dict(model=m,case=k,side=g,fast=fast,rate=240,duration=2.5,metrics=a.peaks,events=a.events,details=d)
if __name__=='__main__':
    jobs=[(m,k,g,f) for m in models for k in list(labels)[:19] for g in [1,-1] for f in ([False,True] if k in ('arm','spine','leg','breath') else [False])]
    with mp.Pool(5) as pool:
        data=list(pool.imap(job,jobs))
    dump('trials.json',data)
    for z in data:
        if z['events']:print(z['model'],z['case'],z['side'],z['fast'],[(x['kind'],x['part'],round(x['peak'],4))for x in z['events']])
