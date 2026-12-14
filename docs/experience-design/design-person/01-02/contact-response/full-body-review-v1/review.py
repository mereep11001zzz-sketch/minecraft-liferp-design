
import whole as o
from sampler import draw
from PIL import Image,ImageDraw
from scipy.spatial import ConvexHull
import numpy as np,json,sys,math
N=np.array
def areas(s,k,frames=61):
 bad=[];hits={};joins={};reach={};rootpos=[];support=[];ground=[];contact={};floor=(0,None);air_observed=False;unstable=0; checked=0
 grouped=lambda n:n[0] in 'RL' and len(n)==3
 body=['head','neck','pelvis','chest','abdomen','breast_R','breast_L']
 permitted={frozenset(e) for e in [('head','neck'),('neck','chest'),('chest','abdomen'),('abdomen','pelvis'),('breast_R','chest'),('breast_L','chest'),('breast_R','abdomen'),('breast_L','abdomen')]}
 for j in "RL":
  for a,b in [('pelvis','thigh'+j),('thigh'+j,'shin'+j),('shin'+j,'foot'+j),('upper'+j,'lower'+j),('upper'+j,'chest'),('upper'+j,'breast_'+j),('upper'+j,'abdomen'),('lower'+j,j+'palm')]:
   permitted.add(frozenset((a,b)))
 for i in range(frames):
  t=i/(frames-1);zz,props,inf=o.scene(s,k,t);D=o.f.obj(zz)
  for n,v in inf['clamp'].items():
   reach[n]=max(reach.get(n,0.),float(v))
  for n,z in D.items():
   x=float(z[:,2].min())
   if x<floor[0]:floor=(x,n)
  for l,(a,_,n) in enumerate(zz):
   for b,_,m in zz[l+1:]:
    if (grouped(n) and grouped(m) and n[0]==m[0]) or frozenset((n,m)) in permitted:continue
    if grouped(n) and m=='lower'+n[0] or grouped(m) and n=='lower'+m[0]:continue
    if n.endswith('palm') and m[0]==n[0] and m.endswith('0') or m.endswith('palm') and n[0]==m[0] and n.endswith('0'):continue
    if n in body and m in body:continue
    w=o.depth(a,b)
    if w>.025:
     idx=n+'/'+m
     if w>hits.get(idx,[0])[0]:hits[idx]=[float(w),i]
   for b,_,m in props:
    w=o.depth(a,b);idx=n+'/'+m
    if abs(w)<=.025:contact[idx]=contact.get(idx,0)+1
    if w>.025:
     if w>hits.get(idx,[0])[0]:hits[idx]=[float(w),i]
  for j in "RL":
   for a,b in [('thigh'+j,'shin'+j),('shin'+j,'foot'+j),('upper'+j,'lower'+j),('lower'+j,j+'palm')]:
    q=o.depth(D[a],D[b]);ix=a+'/'+b
    if q<joins.get(ix,[0])[0]:joins[ix]=[float(q),i]
  pads=[]
  for j in "RL":
   p=D['foot'+j];z=p[:,2].min()
   if z<.035: pads.extend(p[p[:,2]<z+.06,:2].tolist())
   if k=='stair' and abs(z-2.42)<.05 and p[:,0].min()>4.61:pads.extend(p[p[:,2]<z+.06,:2].tolist())
  seat=[p for p,c,n in props if n=='seat']
  if seat and abs(D['pelvis'][:,2].min()-seat[0][:,2].max())<.04:
   s0=seat[0]; q=D['pelvis']
   l=np.maximum(s0[:,:2].min(0),q[:,:2].min(0));r=np.minimum(s0[:,:2].max(0),q[:,:2].max(0))
   if min(r-l)>0:pads.extend([[l[0],l[1]],[l[0],r[1]],[r[0],l[1]],[r[0],r[1]]])
  air_observed |= not pads
  if k in ('idle','balance','crouch','sit','press','pick','reflex','lift') and len(pads)>=3:
   try:
    eq=ConvexHull(pads).equations
    X=sum(g*xx for g,xx in inf['mass'])/sum(g for g,xx in inf['mass'])
    unstable+=int(np.max(eq[:,:2]@X[:2]+eq[:,2])>.10);checked+=1
   except Exception:pass
  support.append(len(pads))
 return dict(floor_min=floor,reach={n:round(r,3) for n,r in reach.items()},clipping=dict(sorted(hits.items(),key=lambda x:-x[1][0])[:14]),seams=dict(sorted(joins.items(),key=lambda x:x[1][0])[:8]),contact=contact,air_observed=bool(air_observed),quasi_static_outside=unstable,quasi_static_checked=checked,zero_support=support.count(0))
def deck(k,x):
 base=(138,165,183);z=[]
 for i in range(-5,17):
  z.append((o.g.box([i,-6,-.24],[i+1,6,-.045]),tuple(v+(10 if i%2==0 else 1) for v in base),'ground'))
 return z
def panel(s,k,t,view,w,h):
 b,p,info=o.scene(s,k,t)
 x=o.options(s,k,t)[0][0]
 scene=deck(k,x)+p+b
 cam=[.31,-1,.32] if view==0 else [.93,-.31,.25]
 return draw(w,h,scene,N([x+.6,0,14.65]),cam,min(w/32,h/35),[0,0,1])
def title(d,p,a,k=19):o.g.txt(d,p,a,k)
def flag(a,k):
 issues=[]
 if a['clipping']:issues.append('干渉')
 if a['floor_min'][0]<-.03:issues.append('床貫通')
 if a['zero_support']>0 and k not in ('run','jump'):issues.append('接地')
 if any(x[0]<-.045 for x in a['seams'].values()):issues.append('接合')
 if max(a['reach'].values())>.25:issues.append('リーチ')
 if a['quasi_static_outside']>0:issues.append('支持')
 if k=='press' and not any('button' in q for q in a['contact']):issues.append('ボタン未接触')
 if k=='reflex' and not any('wall' in q for q in a['contact']):issues.append('壁に未接触')
 if k=='pick':issues.append('保持なし')
 return '・'.join(issues) if issues else 'この範囲で目立つ干渉なし'
def board(s,result):
 I=Image.new('RGB',(918,1400),'#f7fafc');d=ImageDraw.Draw(I);lbl='女性' if s=='F' else '男性'
 title(d,(16,7),lbl+'素体｜全身の確認動作 13種',30)
 title(d,(17,49),'スタディ用リグ。姿勢・接地・接触を分けて判定。',18)
 for i,k in enumerate(o.keys):
  x=13+300*(i%3);y=86+259*(i//3);view=1 if k in ('turn','balance','lift') else 0
  title(d,(x+2,y),f'{i+1:02}  '+o.keys[k],17)
  I.paste(panel(s,k,.45 if k=='jump' else .56,view,290,204),(x,y+28))
  title(d,(x+4,y+234),flag(result[k],k),15)
 I.quantize(colors=96).save('LifeRP-full-body-'+s+'.png',optimize=True)
def loops(s,res,g):
 groups=[list(o.keys)[:7],list(o.keys)[7:]]; use=groups[g]
 frames=[];ds=[];lbl='女性' if s=='F' else '男性'
 for k in use:
  seq=np.linspace(0,1,13)
  for j,t in enumerate(seq):
   I=Image.new('RGB',(708,405),'#f7fafc');d=ImageDraw.Draw(I)
   title(d,(13,7),lbl+'素体｜'+o.keys[k],26)
   for i in (0,1):I.paste(panel(s,k,t,i,339,310),(13+345*i,49))
   title(d,(20,53),'横寄り',15);title(d,(364,53),'正面寄り',15)
   title(d,(14,376),'判定：'+flag(res[k],k),17)
   frames.append(I);ds.append(355 if j in (0,len(seq)-1) else 88)
 frames[0].save(f'LifeRP-full-body-{s}-{g+1}.gif',save_all=True,append_images=frames[1:],duration=ds,loop=0,optimize=True)
if __name__=='__main__':
 s=sys.argv[1]
 res={}
 for k in o.keys:
  res[k]=areas(s,k)
  r=res[k]
  print(s,k,flag(r,k),list(r['clipping'].items())[:2],r['quasi_static_outside'],r['zero_support'],max(r['reach'].values()),flush=True)
 json.dump(res,open(s+'-whole-audit.json','w'),indent=2,ensure_ascii=False)
 board(s,res)
 for j in (0,1):loops(s,res,j)

