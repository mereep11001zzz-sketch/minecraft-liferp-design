import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
 import draw
import numpy as np,itertools,math
def vec(p):return [draw.norm(d) if hasattr(draw,'norm') else d/np.linalg.norm(d) for d in (p[1]-p[0],p[3]-p[0],p[4]-p[0])]
def depth(a,b):
 A,B=vec(a),vec(b);m=1e9
 for n in A+B+[np.cross(x,y) for x in A for y in B]:
  z=np.linalg.norm(n)
  if z<1e-7:continue
  u=a@(n/z);v=b@(n/z)
  m=min(m,min(u.max(),v.max())-max(u.min(),v.min()))
 return m
for s,o in itertools.product('FM','BC'):
 maxp=0; maxt=0; minp=0; maxd=0
 for a in range(91):
  p={n:q for q,c,n in draw.model(s,o,[a]*4)[0] if n.startswith('hand_R_')}
  f=[p['hand_R_'+k] for k in ['index','middle','ring','little']]
  maxp=max(maxp,max(depth(q,p['hand_R_palm']) for q in f))
  minp=min(minp,min(depth(q,p['hand_R_palm']) for q in f))
  maxt=max(maxt,max(depth(q,p['hand_R_thumb']) for q in f))
  maxd=max(maxd,max(depth(q,w) for q,w in itertools.combinations(f,2)))
 print(s,o,'max palm interior overlap',maxp,'minimum palm overlap (negative = gap)',minp,'max thumb overlap',maxt,'max finger-finger overlap',maxd)
