import suite as q,numpy as np,itertools,json
from scipy.optimize import lsq_linear
N=np.array
out={}
for s,k in itertools.product('FM',['cup','pinch']):
 z,_,_=q.objectscene(s,k,.58)
 m=q.f.obj(z);o=m['cup' if k=='cup' else 'tile']
 contacts={}
 for n,a in m.items():
  if not (len(n)==2 and n[0] in 'IMRLT'):continue
  va=N([a[1]-a[0],a[3]-a[0],a[4]-a[0]]).T
  vb=N([o[1]-o[0],o[3]-o[0],o[4]-o[0]]).T
  A=N([*va.T,*-vb.T]).T; d=o[0]-a[0];r=lsq_linear(A,d,bounds=(0,1),tol=1e-11)
  near0=a[0]+va@r.x[:3];near1=o[0]+vb@r.x[3:];D=near1-near0;gap=np.linalg.norm(D)
  if gap<.015: contacts[n]=[float(gap),q.u(D).tolist()]
 angles=[]
 for n,a in contacts.items():
  for p,b in contacts.items():
   if n.startswith('T') and not p.startswith('T'):angles.append(float(N(a[1])@N(b[1])))
 out[s+'-'+k]={'contacts':contacts,'opposition_dots':angles}
 print(s,k,[(n,round(a[0],4)) for n,a in contacts.items()],angles)
json.dump(out,open('opposition.json','w'),indent=2)
