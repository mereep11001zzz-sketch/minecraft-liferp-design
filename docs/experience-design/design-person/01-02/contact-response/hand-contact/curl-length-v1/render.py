import check as c,core as g
from PIL import Image,ImageDraw,ImageChops
import numpy as np, math, json,sys
N=np.array
fit=json.load(open('fit.json'))
init=N([55,0,0,0],float)
camera=[(.22,.66,1.00),(.15,.72,-1.03)]
def smooth(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
def prep(s,r,m,thumbScale):
 j=fit[s][str(r)][m]
 def f(t):
  a=init+(N(j['thumb'])-init)*thumbScale*smooth((t-.73)/.27)
  return c.hand(s,r,m,j['max']*smooth(t/.73),a)
 return f
def verify(s,r,m):
 for k in [1,.8,.6,.4,.2,0.]:
  fn=prep(s,r,m,k)
  if all(not c.problem(fn(i/100)) for i in range(101)):
   print(s,r,m,'thumb scale',k,'valid',flush=True);return fn,k
 print(s,r,m,'unresolved');return prep(s,r,m,0),-1
def blacktip(H,k):return next(q for q,o,n in H if n==k)
def panel(s,r,m,t,view,fs,w=330,h=124):
 pts=fs[s,r,m](t)
 return g.frame(w,h,[o for o in pts if o[2]!='upper'],N([.78,.0,-.84]),N(camera[view]),24.5,[0,0,1])
def caption(d,p,txt,k=17):g.txt(d,p,txt,k)
names={'half':'半握り','fist':'グーに寄せた試作','point':'指差し'}
ratios=[2,1.85]
fs={}
for s,r,m in [('F',r,m) for r in ratios for m in names]+[('M',r,m) for r in ratios for m in names]:
 fs[s,r,m],_=verify(s,r,m)
for s in 'FM':
 I=Image.new('RGB',(714,801),'#f8fafc');d=ImageDraw.Draw(I)
 label='女性' if s=='F' else '男性'
 caption(d,(14,8),'LifeRP 01-02｜'+label+'素体の指の長さ',26)
 caption(d,(15,44),'掌B・厚み・根元は固定。右手の箱形状で比較。',16)
 for j,r in enumerate(ratios):
  x=14+350*j
  caption(d,(x,75),'2.00T 現行試作' if r==2 else '1.85T 少し短め',19)
  p=fs[s,r,'fist'](0)
  I.paste(g.frame(330,120,p,[-2.3,0,-.14],[.23,.94,.63],18,[0,0,1]),(x,106))
 for i,(m,t,v,tag) in enumerate([('fist',0,0,'開く'),('half',1,0,'半握り'),('fist',1,1,'グー：掌側から'),('point',1,0,'指差し')]):
  y=233+i*135
  caption(d,(16,y),tag,17)
  for j,r in enumerate(ratios):
   x=14+350*j
   I.paste(panel(s,r,m,t,v,fs,h=106),(x,y+24))
 caption(d,(15,778),'グーの完成形ではない。親指の密着と甲の継ぎ目を次に確認。',15)
 I.save('LifeRP-0102-curl-'+s+'.png')
def animated(s,m,t):
 I=Image.new('RGB',(704,382),'#f8fafc');d=ImageDraw.Draw(I)
 caption(d,(14,6),('女性素体' if s=='F' else '男性素体')+'｜'+names[m],26)
 caption(d,(16,40),'左：2.00T　　右：1.85T　　掌と手首は固定',17)
 for j,r in enumerate(ratios):
  x=14+350*j
  for v in range(2):
   yy=72+v*141
   I.paste(panel(s,r,m,t,v,fs,h=132),(x,yy))
   caption(d,(x+5,yy+4),'甲側' if v==0 else '掌側',15)
 return I
for s in 'FM':
 frames=[];dur=[]
 for m in names:
  seq=[0,.14,.29,.43,.58,.71,.82,.91,1,.92,.82,.71,.58,.43,.28,.14,0]
  for j,t in enumerate(seq):
   frames.append(animated(s,m,t));dur.append(570 if j==8 else 300 if j in (0,16) else 77)
 frames[0].save('LifeRP-0102-curl-motion-'+s+'.gif',save_all=True,append_images=frames[1:],duration=dur,loop=0,optimize=True,disposal=1)
