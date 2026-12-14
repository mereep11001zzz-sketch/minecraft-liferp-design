from moves import *
from collections import Counter
for s in 'FM':
 for k in ('relax','fist','pinch','point','up'):
  j=json.load(open(s+'-'+k+'.json')); p=N(j['p'])
  d=Counter()
  for i in range(121):
   z=geom(s,k,p,i/120); clip,gap=f.verify(s,finger(s,k,i/120,p[4:] if k=='pinch' else None),[55,9,-8,0])
   # Use f.verify's actual digit pairs only; its thumb is the old rig.
   for n,l,x in clip:
    if not any(v.startswith('T') for v in (n,l)) and {n,l}!={'I0','I1'}:d['／'.join(sorted([n,l]))]+=1
   for n,l in gap:
    if not any(v.startswith('T') for v in (n,l)):d[n+'/'+l]+=1
  print(s,k,'thumb max SAT',round(j['cross'],5),'thumb fail',j['fails'],'other digit hits (duplicate directions)',dict(d),'tip centres gap',round(j['gap'],3))
