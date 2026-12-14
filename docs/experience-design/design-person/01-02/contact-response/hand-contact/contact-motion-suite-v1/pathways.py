import suite as q,numpy as np,json,itertools
N=np.array
res={}
for s in 'FM':
 res[s]={}
 for k in ['cup','pinch']:
  mode='fist' if k=='cup' else 'pinch'
  rows=json.load(open(s+'-'+k+'-objects.json'))
  res[s][k]={'row':0,'valid':False}
  good=False
  for j in ([1,0,2] if (s,k)==('M','pinch') else range(len(rows))):
   row=rows[j]
   R,o,p=q.setup(row,k);end=q.world(q.local(s,mode,row['phase']),R,N([0,0,0]))
   parts=[(a,c,n) for a,c,n in end if n not in ['upper','lower']]
   shapes=[q.world(q.local(s,mode,row['phase']*i),R,N([0,0,0]))[2:] for i in N([.28,.46,.64,.82,1.])]
   def coll(z,dp):return any(q.depth(a+dp,b)>.0035 for a,_,n in z for b in [o,p])
   if coll(parts,N([0,0,0])):continue
   ds=[]
   for px,py,pz in itertools.product([-1,0,1],repeat=3):
    if (px,py,pz)==(0,0,0):continue
    d=q.u(N([px,py,pz],float))
    if pz<0:continue
    if coll(parts,d*.06):continue
    for r in [1.8,2.3,3.0]:
     if all(not coll(z,d*r) for z in shapes) and all(not coll(parts,x*d*r) for x in np.linspace(0,1,41)):
      ds.append(d*r);break
   if ds:
    ds.sort(key=lambda d:(abs(d[0])+.25*abs(d[2]),np.linalg.norm(d)))
    A=ds[0];B=max(ds,key=lambda b:(np.linalg.norm(q.u(b)-q.u(A))))
    res[s][k]={'row':j,'valid':True,'approach':A.tolist(),'leave':B.tolist()};good=True;break
  print(s,k,res[s][k],flush=True)
json.dump(res,open('paths.json','w'),indent=2)
