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
