import check as c
import numpy as np,itertools,json
fit={}
for s,r in itertools.product('FM',[2,1.85]):
 for stage in ('half','fist','point'):
  A=np.array([55.,0.,0.,0.])
  h=1.0
  for f in np.linspace(0,1,51):
   if c.problem(c.hand(s,r,stage,f,A)):
    h=min(h,f-.02);break
  h=max(0,h)
  B=c.hand(s,r,stage,h)
  D={k:q for q,o,k in B}; P=D['palm']; ix=D['index0']
  best=None
  for a in itertools.product(range(32,56,3),range(0,24,4),range(-30,1,5),range(0,51,10)):
   z=c.hand(s,r,stage,h,a);d={k:p for p,o,k in z}
   if c.depth(d['thumb1'],P)>1e-7 or c.depth(d['thumb0'],P)<-1e-7:continue
   if max(c.depth(d[t],D[f]) for t in ['thumb0','thumb1'] for f in ['index0','index1','index2'])>1e-7:continue
   tip=d['thumb1'][[1,2,5,6]].mean(0)
   aim=np.array([P[1,0]+.19,ix[:,1].max()+.20,-.35])
   val=np.linalg.norm(tip-aim)
   if best is None or val<best[0]:best=(val,a)
  a=list(best[1]) if best else A.tolist()
  fit.setdefault(s,{}).setdefault(str(r),{})[stage]={'thumb':a,'max':h}
  print(s,r,stage,h,a,'end',c.problem(c.hand(s,r,stage,h,a)),flush=True)
json.dump(fit,open('fit.json','w'))
