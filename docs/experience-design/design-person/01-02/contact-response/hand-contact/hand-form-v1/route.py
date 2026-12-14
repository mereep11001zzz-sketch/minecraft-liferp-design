import numpy as np, json
import form as f
N=np.array
P=json.load(open('poses-pre.json'))
rng=np.random.default_rng(6)
def ok(s,ang,t):
 return not any(f.verify(s,ang,t))
def ease(t):return t*t*(3-2*t)
def scenario(s,x,mid=None,split=.55):
 o=P[s]['open'];p=P[s]['pinch']
 a,b=N(o['a']),N(p['a']); l,r=N(o['t']),N(p['t'])
 a=a+ease(x)*(b-a)
 if mid is None:return a,l+ease(x)*(r-l)
 if x<split:return a,l+ease(x/split)*(mid-l)
 return a,mid+ease((x-split)/(1-split))*(r-mid)
for s in 'FM':
 row=P[s]['pinch']
 if not ok(s,row['a'],row['t']):
  best=None
  for y in (-2,-1,0,1,2,3,4):
   for d in (0,-2,2,-4,4,-7,7,-10,10):
    for z in (0,-2,2,-4,4):
     a=N(row['a'],float);t=N(row['t'],float);a[0,0]=y;t[3]+=d;t[2]+=z
     if not ok(s,a,t):continue
     v=f.obj(f.rig(s,a,t));gap=np.linalg.norm(f.pad(v['I1'])-f.pad(v['T1']))
     score=abs(gap-.20)+.002*(abs(d)+abs(z)+abs(y))
     if best is None or score<best[0]:best=(score,a.tolist(),t.tolist())
  assert best
  row['a'],row['t']=best[1:]
 assert ok(s,row['a'],row['t'])
 r=N(row['t']); hit=False
 preset=[ [50,52,-28,-40],[57,61,-15,-31],[48,40,-25,-15],[56,53,0,-46],[54,63,-25,-55],[42,70,-25,-35],[40,46,-25,-52],[32,72,-22,-56],[46,70,-30,-52],[53,40,-30,-30],[40,58,-30,-35] ]
 candidates=iter([N(x) for x in preset]+[rng.uniform([23,30,-55,-68],[63,89,5,-20]) for _ in range(500)])
 for mid in candidates:
  for split in [.50,.60,.40]:
   if not all(ok(s,*scenario(s,t,mid,split)) for t in [.5,.65,.4,.8,.3,.15,.95]):continue
   if not all(ok(s,*scenario(s,i/100,mid,split)) for i in range(101)):continue
   row['mid']=mid.tolist();row['split']=split;print(s,'route',mid,split,flush=True);hit=True;break
  if hit:break
 if not hit: print(s,'No clean route',flush=True)
json.dump(P,open('poses.json','w'),indent=2)
