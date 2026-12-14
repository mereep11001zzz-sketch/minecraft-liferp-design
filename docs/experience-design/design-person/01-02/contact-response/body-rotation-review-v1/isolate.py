import rotate as r,form as f,whole as w
import numpy as np,json,sys
base=r.motion
def candidate(s,k,v):
 z=base(s,k,v);d=f.obj(z)
 if k=='side':
  for j,m in [('R',-1),('L',1)]:
   c=r.end(d['upper'+j],0);z=r.aff(z,lambda n:r.arm(n,j),f.X(m*15*abs(v)),c)
 if k=='hipside':
  c=r.end(d['upperR'],0);z=r.aff(z,lambda n:r.arm(n,'R'),f.X(-20*v),c)
  d=f.obj(z);a=r.joint(d['thighR'],d['shinR']);z=r.aff(z,lambda n:n in ('shinR','footR'),f.Y(14*v),a)
 if k in ('frontarm','sidearm') and s=='F':
  st=r.base[s];q=f.obj(st);c=r.end(q['upperR'],0)
  if k=='frontarm':
   # Same elevation, but rotate the plane of elevation out from the neck/head.
   R=f.Z(-20)@f.Y(-146*v)@f.Z(20)
  else:R=f.X(-121*v)
  z=r.aff(st,lambda n:r.arm(n,'R'),R,c)
 if k=='elbow':
  c=r.end(d['upperR'],0);z=r.aff(z,lambda n:r.arm(n,'R'),f.X(-15*v),c)
 if k=='combo':
  c=r.end(d['upperL'],0);z=r.aff(z,lambda n:r.arm(n,'L'),f.X(10*v),c)
 return z
if __name__=='__main__':
 s=sys.argv[1];r.motion=candidate
 out={}
 for k in ['side','hipside','frontarm','sidearm','elbow','combo']:
  a=r.audit(s,k);out[k]=a;print(s,k,a['fail'],list(a['pairs'].items())[:3],a['min_foot'])
 json.dump(out,open('adjusted-'+s+'.json','w'),indent=2,ensure_ascii=False)
