import core as g, form as f, check as old
import numpy as np, json,sys
from PIL import Image,ImageDraw
N=np.array
def draw(W,H,objects,c,cam,scale,vertical):
 im=np.full((H,W,3),(233,240,247),np.uint8); sky=np.full((H,W),-1e9)
 Nn=f.unit(N(cam,float)); u=f.unit(np.cross(vertical,Nn))
 if u[0]<0:u=-u
 v=np.cross(Nn,u)
 if np.dot(v,vertical)<0:v=-v
 for P,C,n in objects:
  G=P-c
  pts=np.column_stack((W/2+G@u*scale,H/2-G@v*scale,G@Nn))
  for i,j,k,l in g.fc:
   if np.dot(np.cross(P[j]-P[i],P[k]-P[i]),Nn)==0:continue
   norm=np.cross(P[j]-P[i],P[k]-P[i]);norm=f.unit(norm)
   shade=.77+.23*abs(norm@[.24,.48,.844])
   for ids in [(i,j,k),(i,k,l)]:
    a,b,d=pts[list(ids)]
    x0=max(0,int(min(a[0],b[0],d[0])));x1=min(W,int(max(a[0],b[0],d[0]))+1)
    y0=max(0,int(min(a[1],b[1],d[1])));y1=min(H,int(max(a[1],b[1],d[1]))+1)
    if x0>=x1 or y0>=y1:continue
    Y,X=np.ogrid[y0:y1,x0:x1];X=X+.5-a[0];Y=Y+.5-a[1]
    U,V=b-a,d-a;det=U[0]*V[1]-U[1]*V[0]
    if abs(det)<1e-9:continue
    al=(X*V[1]-Y*V[0])/det;be=(U[0]*Y-U[1]*X)/det
    h=a[2]+U[2]*al+V[2]*be;dep=sky[y0:y1,x0:x1]
    keep=(al>=-1e-7)&(be>=-1e-7)&(al+be<=1+1e-7)&(h>dep)
    rem=1-al-be
    edge=np.minimum(al,rem) if ids[1]==j else np.minimum(rem,be)
    edge2=be if ids[1]==j else al
    edge=np.minimum(edge,edge2)
    # No triangulation line: only outer box edges.
    edge=np.minimum(be,rem) if ids[1]==j else np.minimum(al,rem)
    dep[keep]=h[keep]
    col=im[y0:y1,x0:x1];col[keep]=N(C)*shade; col[keep & (edge<.021)]=N(C)*shade*.81
 return Image.fromarray(im)
def view(z,width,height,axis='top',full=False):
 cam={'top':(.11,.12,1),'side':(.13,.98,.12),'palm':(.22,.66,-1)}[axis]
 vertical=[0,1,0] if axis=='top' else [0,0,1]
 c=[-1.84,0,-.40] if full else [1.72,0,-.56]
 return draw(width,height,z if full else z[1:],N(c),cam,25 if full else 35,vertical)
poses=json.load(open('poses.json'))
jp={'open':'パー','half':'半握り','fist':'グー','pinch':'つまむ手'}
def get(s,k):
 o=poses[s][k];return N(o['a']),N(o['t'])
def shot(s,k):
 a,t=get(s,k); z=f.rig(s,a,t)
 if k=='pinch':
  d=f.obj(z);a=f.pad(d['I1']);b=f.pad(d['T1']);p=(a+b)/2
  q=g.box(p-.068,p+.068)
  if all(f.depth(q,o)<.002 for o,_,_ in z):z+=[(q,(233,130,106),'sample')]
 return z
for s in 'FM':
 I=Image.new('RGB',(970,1036),'#f8fafc');d=ImageDraw.Draw(I)
 g.txt(d,(21,10),('女性' if s=='F' else '男性')+'素体｜手の形を全体で比較',30)
 g.txt(d,(22,54),'手首は標準のまま。掌を長く、親指を太く、４本指は２箱に。',19)
 for j,label in enumerate(['前案：４本が平行・３節','新案：指先が扇状・２節']):
  x=21+468*j;g.txt(d,(x,91),label,22)
  z=old.hand(s,1.85,'fist',0) if j==0 else shot(s,'open')
  I.paste(view(z,458,142,'top',True),(x,124))
 for i,k in enumerate(jp):
  x=21+468*(i%2);y=280+365*(i//2)
  g.txt(d,(x,y),jp[k],22)
  z=shot(s,k)
  I.paste(view(z,458,114,'top',True),(x,y+36))
  I.paste(view(z,225,176,'side'),(x,y+160))
  I.paste(view(z,225,176,'palm'),(x+233,y+160))
  g.txt(d,(x+8,y+168),'横',16);g.txt(d,(x+241,y+168),'掌側',16)
 g.txt(d,(22,1008),'※右手の造形試作。小物の保持とMinecraft実機は未検証。',17)
 I.save('LifeRP-0102-hand-form-'+s+'.png')
def smooth(t):return t*t*(3-2*t)
def tween(s,k,x):
 a,t=get(s,'open');b,u=get(s,k)
 if k=='fist':
  m,n=get(s,'half')
  if x<.55:
   x=smooth(x/.55);return a+x*(m-a),t+x*(n-t)
  x=(x-.55)/.45
  return m+smooth(x)*(b-m),n+smooth(x)*(u-n)
 if 'mid' in poses[s][k]:
  mid=N(poses[s][k]['mid']);split=poses[s][k]['split']
  tt=t+smooth(x/split)*(mid-t) if x<split else mid+smooth((x-split)/(1-split))*(u-mid)
  return a+smooth(x)*(b-a),tt
 y=smooth(x)
 return a+y*(b-a),t+y*(u-t)
if __name__=='__main__':
 for s in 'FM':
  for k in ('fist','pinch'):
   bad=[]
   for i in range(101):
    a,t=tween(s,k,i/100)
    c,gap=f.verify(s,a,t)
    if c or gap:bad.append((i,c,gap))
   d=f.obj(shot(s,k)); p=f.pad(d['I1']);q=f.pad(d['T1'])
   print(s,k,'fail frames',len(bad),'sample',bad[::max(1,len(bad)//3)][:4],'tip gap',np.linalg.norm(p-q))
 for s in 'FM':
  frames=[];dur=[]
  for k in ('fist','pinch'):
   seq=[0,.09,.18,.27,.36,.45,.54,.63,.72,.81,.9,1,.9,.81,.72,.63,.54,.45,.36,.27,.18,.09,0]
   for j,x in enumerate(seq):
    a,t=tween(s,k,x);z=f.rig(s,a,t) if x<1 else shot(s,k)
    I=Image.new('RGB',(716,448),'#f8fafc');d=ImageDraw.Draw(I)
    g.txt(d,(16,8),('女性' if s=='F' else '男性')+'素体｜'+jp[k]+'の動き',26)
    I.paste(view(z,684,133,'top',True),(16,52))
    I.paste(view(z,336,220,'side'),(16,194));I.paste(view(z,336,220,'palm'),(364,194))
    g.txt(d,(24,200),'横',17);g.txt(d,(372,200),'掌側',17)
    g.txt(d,(17,421),'動作確認用の試作。小物を保持できるかは未検証。',16)
    frames.append(I);dur.append(640 if x==1 else 270 if j in (0,22) else 70)
  frames[0].save('LifeRP-0102-hand-motion-'+s+'.gif',save_all=True,append_images=frames[1:],duration=dur,loop=0,optimize=True,disposal=1)
