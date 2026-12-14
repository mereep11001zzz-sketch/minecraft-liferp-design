import rotate as rr, core as g, whole as w, form as f, moves as m
from sampler import draw
import math, json, itertools, numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image,ImageDraw,ImageFont
A=np.array
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fonts={s:ImageFont.truetype(font,s) for s in (13,15,17,19,22,28,32)}
def tx(d,x,y,s,z=17,co='#23405a'):d.text((x,y),s,font=fonts[z],fill=co)
def rot(axis,a):return Rotation.from_rotvec(w.unit(A(axis))*math.radians(a)).as_matrix()
up=[0,0,1]; side=[0,-1,0];front=[1,0,0]
def entries(s):
 q=w.RIG[s]; e={a['name']:A(a['origin'])@w.W.T for a in g.E[s]}
 names={'upper':'arm_R_upper','lower':'arm_R_lower','palm':'hand_R_palm','thigh':'leg_R_thigh','shin':'leg_R_shin','foot':'leg_R_foot'}
 p={a:e[b] for a,b in names.items()}
 def plane(n,z):
  a=q[n].mean(0);a[2]=z;return a
 p.update(head=plane('neck',q['neck'][:,2].max()),chest=plane('abdomen',q['abdomen'][:,2].max()),abdomen=plane('pelvis',q['pelvis'][:,2].max()))
 q={k:v.copy() for k,v in q.items()}
 for j,sg in [('R',-1),('L',1)]:
  pivot=e['arm_'+j+'_upper'];R=f.X(-sg*68)
  for n,v in q.items():
   if n.startswith(('arm_'+j+'_','hand_'+j+'_')):q[n]=(v-pivot)@R.T+pivot
  if j=='R':
   for k in ('lower','palm'):p[k]=(p[k]-pivot)@R.T+pivot
 return q,p
B={s:entries(s) for s in 'FM'}
GROUPS=[
('首・胸郭・胴',[
 ('head','首｜左右に向く','yaw',-55,55),('head','首｜うなずく・見上げる','pitch',-30,42),('head','首｜横に傾ける','side',-23,23),
 ('chest','胸郭｜左右にひねる','yaw',-30,30),('chest','胸郭｜前屈・反らす','pitch',-20,36),('chest','胸郭｜横に倒す','side',-22,22),
 ('abdomen','胴と腰｜左右にひねる','yaw',-30,30),('abdomen','胴と腰｜前屈・反らす','pitch',-20,42),('abdomen','胴と腰｜横に倒す','side',-22,22)]),
('肩・肘・前腕・手首',[
 ('upper','肩｜前後に上げる','raise',-42,140),('upper','肩｜外へ上げる・内に寄せる','abduct',-24,125),('upper','肩｜上腕を内外へ回す','roll',-58,58),
 ('lower','肘｜曲げる','flex',0,135),('lower','前腕｜手のひらを返す','roll',-75,75),
 ('palm','手首｜手のひら側・甲側へ','wrist',-58,65),('palm','手首｜親指側・小指側へ','deviate',-23,32)]),
('股関節・膝・足首',[
 ('thigh','股関節｜脚を前後に上げる','raise',-25,100),('thigh','股関節｜脚を横に開く・閉じる','abduct',-23,55),('thigh','股関節｜脚を内外へ回す','roll',-38,38),
 ('shin','膝｜曲げる','knee',0,140),('foot','足首｜つま先を上下する','pitch',-28,48),('foot','足首まわり｜足裏を内外に傾ける','side',-15,28)]),
('手指・親指',[
 (f'{j}{seg}',f'{label}｜'+('付け根を曲げる' if seg=='0' else '先側を曲げる'),'finger',0,(77 if seg=='0' else 85))
 for j,label in zip('IMRL',['人差し指','中指','薬指','小指']) for seg in '01']+
 [('T0','親指｜付け根で開く・寄せる','spread',-25,28),('T0','親指｜付け根で掌側に回す','oppose',0,60),('T1','親指｜先側を曲げる','thumb',0,68)])]
tor={'head','neck','chest','abdomen','pelvis','breast_R','breast_L'}
ar=lambda j,n:n.startswith(('arm_'+j+'_','hand_'+j+'_'))
lg=lambda j,n:n.startswith('leg_'+j+'_')
def get(s,key,kind):
 q,p=B[s]; P=p[key]
 if key=='head': moving={'head'}; jn=[('head','neck')]
 if key in ('chest','abdomen'):
  moving={n for n in q if ar('R',n) or ar('L',n) or n in (tor-({'pelvis','abdomen'} if key=='chest' else {'pelvis'}))}
  jn=[(key,'abdomen' if key=='chest' else 'pelvis')]
 if key=='upper':moving={n for n in q if ar('R',n)};jn=[('arm_R_upper','chest')]
 if key=='lower':moving={n for n in q if n=='arm_R_lower' or n.startswith('hand_R_')};jn=[('arm_R_lower','arm_R_upper')]
 if key=='palm':moving={n for n in q if n.startswith('hand_R_')};jn=[('hand_R_palm','arm_R_lower')]
 if key=='thigh':moving={n for n in q if lg('R',n)};jn=[('leg_R_thigh','pelvis')]
 if key=='shin':moving={'leg_R_shin','leg_R_foot'};jn=[('leg_R_shin','leg_R_thigh')]
 if key=='foot':moving={'leg_R_foot'};jn=[('leg_R_foot','leg_R_shin')]
 arx=w.unit(p['palm']-p['lower']);lat=A(side)-(A(side)@arx)*arx;ant=np.cross(arx,lat)
 ax={'yaw':up,'pitch':side,'side':front,'raise':[0,-1,0],'abduct':[-1,0,0],'knee':[0,1,0],
     'flex':lat,'wrist':lat,'deviate':ant,
     'roll':{'upper':p['lower']-p['upper'],'lower':arx,'thigh':p['shin']-p['thigh']}.get(key,up)}[kind]
 # Dorsal and palm directions are obtained from the original open hand: flex toward the palm (+X).
 if kind=='wrist' and np.dot(np.cross(ax,arx),front)<0:ax=-ax
 return q,P,ax,moving,jn
def hand(s,key,kind):
 params=A(json.load(open(f'{s}-relax.json'))['p'])
 q=f.obj(m.geom(s,'relax',params,0))
 q.pop('upper');q.pop('lower')
 _,_,T,W=f.data(s);L=1.78 if s=='F' else 1.90
 if key[0]=='T':
  R=f.Z(55)@f.Y(8)@f.X(5)
  r=A([L*.325,W*.348,-T*.18])
  P=A([L*.105,W*.16,-T*.12]) if key=='T0' else r+R@[T*.69,0,0]
  ax={'spread':[0,0,1],'oppose':f.Z(55)@[0,1,0],'thumb':R@[0,1,0]}[kind]
  jt=[('T0','palm')] if key=='T0' else [('T1','T0')]
 else:
  i='IMRL'.index(key[0]);ang=m.finger(s,'relax',0)[i]
  J=f.Z(ang[0]);P=A([L-.065,(1.5-i)*W*.222,0])
  if key[1]=='1':P+=J@f.Y(ang[1])@[T*[1.70,1.74,1.66,1.56][i]*.47,0,0]
  ax=J@[0,1,0];jt=[(key,'palm' if key[1]=='0' else key[0]+'0')]
 moving={key,key[0]+'1'} if key[1]=='0' else {key}
 return q,P,ax,moving,jt
def dpt(a,b):
 U=A([a[1]-a[0],a[3]-a[0],a[4]-a[0]]);V=A([b[1]-b[0],b[3]-b[0],b[4]-b[0]])
 U/=np.linalg.norm(U,axis=1)[:,None];V/=np.linalg.norm(V,axis=1)[:,None]
 ax=np.vstack([U,V,np.cross(U[:,None,:],V[None,:,:]).reshape(-1,3)])
 h=np.linalg.norm(ax,axis=1);ax=ax[h>1e-9]/h[h>1e-9,None]
 z=a@ax.T;x=b@ax.T;return np.min(np.minimum(z.max(0),x.max(0))-np.maximum(z.min(0),x.min(0)))
def ident(gp,s,c):
 k,l,h,lo,hi=c
 q,p,v,mov,bonds=(hand if gp==3 else get)(s,k,h)
 names=list(q)
 allowed={frozenset(pair) for pair in bonds}
 if gp<3:
  for j in 'RL':
   allowed|={frozenset(pair) for pair in [('arm_'+j+'_upper','chest'),('breast_'+j,'chest'),('breast_'+j,'abdomen'),('breast_'+j,'arm_'+j+'_upper'),('neck','chest'),('chest','abdomen'),('abdomen','pelvis'),('leg_'+j+'_thigh','pelvis'),('arm_'+j+'_upper','arm_'+j+'_lower'),('arm_'+j+'_lower','hand_'+j+'_palm')]}
   for x in ['index','middle','ring','little','thumb']: allowed.add(frozenset((f'hand_{j}_{x}','arm_'+j+'_lower')))
  if k=='upper':allowed.discard(frozenset(('breast_R','arm_R_upper'))) 
 checks=[(a,b) for a in mov for b in names if b not in mov and frozenset((a,b)) not in allowed]
 base={pair:max(0.,dpt(q[pair[0]],q[pair[1]])) for pair in checks}
 return q,p,v,mov,bonds,checks,base
G={(gp,s,j):ident(gp,s,c) for gp,(_,cs) in enumerate(GROUPS) for j,c in enumerate(cs) for s in 'FM'}
def eval_(gp,s,j,deg):
 q,p,v,mv,bonds,checks,base=G[gp,s,j]
 R=rot(v,deg)
 d={n:((a-p)@R.T+p if n in mv else a) for n,a in q.items()}
 gap=[(a,b,float(-val)) for a,b in bonds if (val:=dpt(d[a],d[b]))<-.018]
 hits=[]
 for a,b in checks:
  x,y=d[a],d[b]
  if np.any(x.max(0)<y.min(0)) or np.any(y.max(0)<x.min(0)):continue
  v=float(dpt(x,y))
  if v>base[a,b]+.028:hits.append((a,b,v))
 return d,gap,sorted(hits,key=lambda x:-x[2])
def audit():
 out={}
 for (gp,s,j),ctx in G.items():
  _,label,_,lo,hi=GROUPS[gp][1][j]
  data=[]
  for deg in sorted(set(list(range(lo,hi+1))+[0])):
   d,gap,hit=eval_(gp,s,j,deg)
   data.append([deg,gap,hit])
  out[f'{gp}-{s}-{j}']={'name':label,'sweep':data}
 json.dump(out,open('joint-results.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__':audit()
