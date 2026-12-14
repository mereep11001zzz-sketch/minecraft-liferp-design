import isolated as iso
from isolated import A, G, rot, dpt
import core as g, form as f, whole as w, suite as su
import numpy as np, math, json,itertools
from scipy.spatial import ConvexHull

def aff(d,ids,R,O,delta=0):
 return {n:(a-O)@R.T+O+delta if n in ids else a for n,a in d.items()}
grid=.04
X,Z=np.meshgrid(np.arange(-1.8,1.801,grid),np.arange(-1.8,1.801,grid));sample=np.column_stack([X.ravel(),Z.ravel()]);sample=sample[np.linalg.norm(sample,axis=1)<=1.8]
def inpoly(ev,xy):
 h=ConvexHull(ev).equations
 return (xy@h[:,:2].T+h[:,2]<=1e-8).all(axis=1)
def hinge_metric(a,b,P):
 a=a[:,[0,2]]-P[[0,2]];b=b[:,[0,2]]-P[[0,2]]
 inside=(inpoly(a,sample)|inpoly(b,sample))
 if not np.any(inside): return [0.,0.]
 outer=inpoly(sample[inside],sample)
 hit=outer&~inside
 return [float(np.sum(hit&(sample[:,0]*sg>0))*grid**2) for sg in (-1,1)]
def hinge(s,k,v,var):
 gp,j=(1,3) if k=='elbow' else (2,3)
 q,p,axis,mv,bonds,checks,base=G[gp,s,j]
 b,a=bonds[0]
 # Compare unchanged boxes on the centre hinge vs hinge moved along depth.
 # Positive shoulder opening is applied prior to any forearm flex.
 side=(0 if var in ('A','B','E') or k=='knee' else 25)*fudge(v) 
 shoulder=G[1,s,1][1]
 S=rot([-1,0,0],side)
 if k=='elbow':
  root=G[1,s,1][3]
  q=aff(q,root,S,shoulder);p=S@(p-shoulder)+shoulder;axis=S@axis
 motion=rot(axis,v)
 exterior=-1 if k=='elbow' else 1
 # Hinge shifts toward the exterior only, for visible cuboid contact. Exact offset is recorded.
 off=0. if var in ('A','C') else (.80 if k=='elbow' else .89 if var=='E' else .72 if var=='D' else 1.03)
 pivot=p+S@A([exterior*off,0,0])
 d=aff(q,mv,motion,pivot)
 hit=coll(gp,s,j,d)
 metric=hinge_metric(d[a],d[b],p)
 sep=max(0.,-dpt(d[a],d[b]))
 return d,pivot,hit,sep,metric
def fudge(v):
 t=np.clip(v/90.,0,1);return t*t*(3-2*t)
def coll(gp,s,j,d):
 q,p,ax,mv,bonds,checks,base=G[gp,s,j]
 hits=[]
 for a,b in checks:
  x,y=d[a],d[b]
  if np.any(x.max(0)<y.min(0)) or np.any(y.max(0)<x.min(0)):continue
  score=float(dpt(x,y))
  if score>base[a,b]+.028:hits.append((a,b,score))
 return sorted(hits,key=lambda h:-h[2])
def neck(s,k,v,var):
 # Same total head direction. Variant B shares bend between head/neck and neck/chest.
 j=1 if k=='pitch' else 2
 q,p,ax,mv,_,_,_=G[0,s,j]
 if var=='A':d=aff(q,mv,rot(ax,v),p)
 else:
  n=q['neck'].mean(0);n[2]=q['neck'][:,2].min()
  R=rot(ax,v*.52)
  d=aff(q,{'neck','head'},R,n)
  pp=R@(p-n)+n
  d=aff(d,{'head'},rot(ax,v*.48),pp)
 sep=max(0.,-dpt(d['head'],d['neck']),-dpt(d['neck'],d['chest']))
 return d,p,coll(0,s,j,d),sep,[0,0]
def hip(s,k,v,var):
 # Use same joint turn, but open stance first in B. Geometric comparison, not gait or weight.
 j=1 if k=='hipside' else 2
 gp=2;q,p,ax,mv,_,_,_=G[gp,s,j]
 d=aff(q,mv,rot(ax,v),p)
 if var=='B':
  pl=p.copy();pl[1]*=-1
  open_=11*fudge(abs(v)*7)
  d=aff(d,{n for n in d if n.startswith('leg_L_')},rot([1,0,0],open_),pl)
  S=G[1,s,1][1]
  d=aff(d,G[1,s,1][3],rot([-1,0,0],17*fudge(max(0.,v)*2) if k=='hipside' else 0.),S)
 sep=max(0.,-dpt(d['leg_R_thigh'],d['pelvis']),-dpt(d['leg_L_thigh'],d['pelvis']))
 return d,p,coll(gp,s,j,d),sep,[0,0]
def shoulder(s,k,v,var):
 q,p,a,m,b,_,_=G[1,s,0]
 z=np.clip((v-85.)/35.,0,1); turn=38*z*z*(3-2*z) if var=='B' else 0.
 R=rot([0,0,-1],turn)@rot(a,v)
 d=aff(q,m,R,p)
 return d,p,coll(1,s,0,d),max(0.,-dpt(d['arm_R_upper'],d['chest'])),[0.,0.]
spec=[
 ('elbow','肘｜支点だけ比較',135,'AB','肘の中心 / 外側の支点'),
 ('knee','膝｜支点だけ比較',140,'AB','膝の中心 / 外側の支点'),
 ('elbow','肘｜肩を少し開く',135,'AC','同じ中心支点で、肩を固定 / 外へ最大25°'),
 ('pitch','首｜前後に傾ける',42,'AB','首上だけ / 首の根元にも回転を分ける'),
 ('side','首｜横に傾ける',25,'AB','首上だけ / 首の根元にも回転を分ける'),
 ('hipside','股関節｜脚を横に寄せる',-23,'AB','反対脚を固定 / 反対脚を外へ開く'),
 ('hipside','股関節｜脚を横に開く',55,'AB','腕を固定 / 腕を少し離す'),
 ('hiproll','股関節｜脚を内・外に回す',38,'AB','足幅そのまま / 反対脚を外へ開く'),
 ('hiproll','股関節｜脚を逆に回す',-38,'AB','足幅そのまま / 反対脚を外へ開く'),
 ('knee','膝｜外側へのずらしを控える',140,'AE','膝の中心 / 外側へ0.89u（深曲げ用）'),
 ('knee','膝｜輪郭と干渉の折り合い',140,'AD','膝の中心 / 外側へ0.72u'),
 ('shoulder','肩｜頭を避けて腕を上げる',140,'AB','前へまっすぐ / 途中で外へ振る（最大38°）')]
D={k:(hinge if k in ('elbow','knee') else neck if k in ('pitch','side') else shoulder if k=='shoulder' else hip) for k,*_ in spec}
def inspect():
 out={}
 for idx,(k,title,lim,variants,_) in enumerate(spec):
  for s in 'FM':
   for v in variants:
    rec=[]
    for a in np.linspace(0,lim,int(abs(lim)*2)+1):
     _,p,h,e,n=D[k](s,k,a,v)
     rec.append([a,h,e,n])
    out[f'{idx}{s}{v}']=rec
    hit=next(((a,h[0]) for a,h,e,n in rec if h),None)
    ext=0 if k=='elbow' else 1
    print(idx,s,v,'hit',hit,'gap',round(max(x[2] for x in rec),3),'notch max',round(max(x[3][ext] for x in rec),3),'notch@max',round(rec[-1][3][ext],3),flush=True)
 json.dump(out,open('deep-results.json','w'),ensure_ascii=False)
if __name__=='__main__':inspect()
