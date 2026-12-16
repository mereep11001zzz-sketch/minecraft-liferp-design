from body import *
from check import frames
def verify():
    rows=[]
    for m in ['F-std','M-std']:
        for g in (1,-1):
            for shift in [-.02,0,.04]:
                r=Body(m);t=timeline(4.85);q,a,d,*_=cup(r,'release',g,t,shift)
                assert not inspect(r,q,a)
                i=round(240*d['loss']);y=q['object'].c[:,1]
                assert y[i-1]==y[i] and y[i+1]<y[i]
                rows.append(dict(model=m,side=g,shift=shift,loss=d['loss'],descent=t[i+1],impact=d['land']))
    table('trigger.csv',rows)
    a,b=frames('matched.mp4'),frames('matched-slow.mp4')
    assert a['sha256']==b['sha256']
    dump('matched-check.json',[a,b])
if __name__=='__main__':verify()
