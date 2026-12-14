from PIL import Image,ImageDraw
import numpy as np,json,sys
import adaptive as f
import core as g
from sampler import draw
N=np.array
s=sys.argv[1]
fit={k:json.load(open(s+k+'.json')) for k in ('fist','pinch')}
opt={k:(N(x['times']),N(x['angles'])) for k,x in fit.items()}
def parts(k,x,new):
 if new:
  a,t,arc=f.render_angles(s,k,*opt[k],x)
 else:
  a,t=f.axes(s,k,x);arc=0
 return f.hand(s,a,t,arc),arc
def getview(z,w,h,mode):
 if mode=='arm':
  return draw(w,h,z,N([-1.72,0,-.4]),[.18,.60,1],23,[0,1,0])
 return draw(w,h,z[1:],N([1.83,.11,-.50]),[.09,.67,-1],37,[0,1,0])
def mark(im,arc,k):
 d=ImageDraw.Draw(im)
 cam=f.f.unit(N([.09,.67,-1]));vert=N([0,1,0]);u=f.f.unit(np.cross(vert,cam))
 if u[0]<0:u=-u
 v=np.cross(cam,u)
 if v@vert<0:v=-v
 xy=lambda p:(im.width/2+(p-N([1.83,.11,-.50]))@u*37,im.height/2-(p-N([1.83,.11,-.50]))@v*37)
 p,r=f.root(s,arc);pr=f.root(s,0)[1]
 poly=[xy(f.root(s,x)[1]) for x in np.linspace(0,f.arc_at(k,1),15)]
 d.line(poly,fill='#fff9d2',width=3)
 x,y=xy(r);d.ellipse((x-5,y-5,x+5,y+5),fill='#fff1ad',outline='#6c490d',width=2)
def title(d,pos,s,k=19):g.txt(d,pos,s,k)
def card(k,x):
 im=Image.new('RGB',(776,455),'#f8fafc');d=ImageDraw.Draw(im)
 name='女性' if s=='F' else '男性'
 title(d,(14,8),f'{name}素体｜'+('グー' if k=='fist' else 'つまみ'),26)
 title(d,(15,44),'左：固定根元　右：掌に沿って動く根元',18)
 for j in (0,1):
  xx=13+j*380
  z,arc=parts(k,x,j)
  im.paste(getview(z,370,112,'arm'),(xx,80))
  crop=getview(z,370,208,'palm');mark(crop,arc,k)
  im.paste(crop,(xx,198))
  title(d,(xx+7,207),'掌側',15)
 title(d,(16,416),'黄の点＝親指の付け根。線＝新案の付け根が通る軌道。',16)
 return im
board=Image.new('RGB',(776,867),'#f8fafc');d=ImageDraw.Draw(board)
title(d,(14,9),('女性' if s=='F' else '男性')+'素体｜親指の付け根を比較',26)
title(d,(15,46),'左：固定根元　右：可動根元　黄の点：付け根',18)
for i,(k,x,label) in enumerate([('fist',0,'パー（開始位置は同じ）'),('fist',.72,'グーの途中'),('fist',1,'グー'),('pinch',1,'つまみ')]):
 y=79+i*190;title(d,(15,y),label,19)
 for j in (0,1):
  z,r=parts(k,x,j);im=getview(z,369,154,'palm');mark(im,r,k)
  board.paste(im,(13+380*j,y+29))
title(d,(14,842),'※形と動きの比較。保持力・実機は未検証。',16)
board.quantize(colors=96).save('LifeRP-thumb-compare-'+s+'.png',optimize=True)
frames=[];dur=[]
for k in ('fist','pinch'):
 steps=np.r_[np.linspace(0,1,17),np.linspace(1,0,17)[1:]]
 for i,x in enumerate(steps):
  frames.append(card(k,x));dur.append(530 if i==16 else 220 if i in (0,32) else 71)
frames[0].save('LifeRP-thumb-motion-'+s+'.gif',save_all=True,append_images=frames[1:],duration=dur,loop=0,optimize=True)
for k in fit:
 a,t,arc=f.render_angles(s,k,*opt[k],1)
 rz=f.root(s,arc)[1]-f.root(s,0)[1]
 z=f.f.obj(f.hand(s,a,t,arc))
 b,q=z['T1'],z['I1']
 print(s,k,'root delta xyz',rz,'distance',np.linalg.norm(rz),'end tips gap',np.linalg.norm(f.f.pad(b)-f.f.pad(q)),'fail',fit[k]['fails'])
