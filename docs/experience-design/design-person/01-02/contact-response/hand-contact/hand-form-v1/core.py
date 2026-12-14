import json, numpy as np, math
from PIL import Image, ImageDraw, ImageFont
E=json.load(open('source.json'))
fc=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(a,b):
 x,y,z=a; X,Y,Z=b
 return np.array([[x,y,q] for q in []]+[[x,y,z],[X,y,z],[X,Y,z],[x,Y,z],[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]],float)
def axisrot(a,k):
 h=a*math.pi/180; c,s=math.cos(h),math.sin(h)
 return np.roll(np.roll(np.array([[1,0,0],[0,c,-s],[0,s,c]]),k,0),k,1)
def raw(e):
 v=box(e['from'],e['to']);o=np.array(e['origin'])
 for k,a in enumerate(e.get('rotation') or []):
  if a:v=(v-o)@axisrot(a,k).T+o
 return v
def model(sex,opt,angles):
 es=E[sex]; e={e['name']:e for e in es}; p=e['hand_R_palm']; w=np.array(p['origin'])
 T=p['to'][2]-p['from'][2];t=T/2;L=p['to'][0]-w[0]+{'A':0,'B':.25,'C':.50}[opt]
 colors=[(63,130,178),(62,146,175),(45,154,137),(90,145,110)]
 vbody=[(raw(a)-w,(126,146,165) if 'arm_R' in a['name'] else (158,175,192),a['name']) for a in es if not (opt!='A' and a['name'].startswith(('hand_R_','hand_L_')))]
 if opt=='A':
  vbody=[(q,(72,144,178) if n.startswith('hand_R_') else c,n) for q,c,n in vbody]
  return vbody,L,T
 q=box(p['from'],p['to'])-w;q[[1,2,5,6],0]=L
 hands=[(q,(172,199,222),'hand_R_palm'),(raw(e['hand_R_thumb'])-w,(227,162,68),'hand_R_thumb')]
 for j,d in enumerate(['index','middle','ring','little']):
  el=e['hand_R_'+d];width=el['to'][1]-el['from'][1]-.04
  y=el['origin'][1]-w[1]; root=np.array([L,y,p['to'][2]-t]); q=box([0,-width/2,0],[2*T,width/2,t]); q=q@axisrot(angles[j],1).T+root
  hands.append((q,colors[j],'hand_R_'+d))
 left=[]
 for a,c,n in hands:
  q=a+w;q[:,0]*=-1
  left.append((q-w,c,n.replace('_R_','_L_')))
 return vbody+hands+left,L,T
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fonts={k:ImageFont.truetype(font,k) for k in [15,16,17,18,19,22,26,30]}
def txt(d,p,s,k=17,col='#273b54'):d.text(p,s,font=fonts[k],fill=col)
def frame(W,H,objects,c,cam,scale,vertical):
 im=Image.new('RGB',(W,H),'#eaf0f5');d=ImageDraw.Draw(im)
 N=np.array(cam,float);N/=np.linalg.norm(N); u=np.cross(vertical,N);u/=np.linalg.norm(u)
 if vertical[2] and u[0]<0:u=-u
 v=np.cross(N,u)
 if np.dot(v,vertical)<0:v=-v
 polys=[]
 for P,C,n in objects:
  X=P-c; uv=np.column_stack((W/2+X@u*scale,H/2-X@v*scale));z=X@N
  for f in fc:
   A,B,Q=P[list(f[:3])]; m=np.cross(B-A,Q-A);norm=np.linalg.norm(m)
   if norm<1e-8:continue
   s=.78+.19*abs(np.dot(m/norm,[.301,.602,.740]));co=tuple(round(k*s) for k in C)
   polys.append((float(np.mean(z[list(f)])),[tuple(x) for x in uv[list(f)]],co))
 for _,p,col in sorted(polys,key=lambda x:x[0]): d.polygon(p,fill=col,outline='#38536b')
 return im


