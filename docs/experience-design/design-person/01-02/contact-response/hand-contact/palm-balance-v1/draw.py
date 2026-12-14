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
for sex in ['F','M']:
 name='女性' if sex=='F' else '男性'
 I=Image.new('RGB',(960,632),'#f8fafc');d=ImageDraw.Draw(I)
 txt(d,(17,10),'LifeRP 01-02｜手と腕のバランス',30)
 txt(d,(19,53),name+'標準素体から比較。青い手だけ試作。肩・前腕・手首は同じ。',19)
 for j,(opt,label) in enumerate([('A','01-01 標準'),('B','試作B｜掌を +0.25u'),('C','試作C｜掌を +0.50u')]):
  P,L,T=model(sex,opt,[0]*4);w=np.array(next(e['origin'] for e in E[sex] if e['name']=='hand_R_palm'))
  x=14+j*316;txt(d,(x+4,92),label,22)
  txt(d,(x+4,122),f'掌の長さ {L:.2f}u'+('' if opt=='A' else f' ／ 指 {2*T:.2f}u'),16)
  xyz=np.array([0.,14.0,0.])-w
  I.paste(frame(300,247,P,xyz,[.175,.075,-1],7.1,[0,1,0]),(x,154))
  txt(d,(x+4,414),'肩から指先まで｜同じ縮尺',16)
  q=[(q,c,n) for q,c,n in P if n.startswith(('arm_R_','hand_R_'))]
  I.paste(frame(300,133,q,np.array([-2.2,0.,0.]),[.24,-1,.92],16.3,[0,0,1]),(x,442))
 txt(d,(20,590),'試作の基準：掌先端の面の甲↔掌の厚みを T とし、指の長さ＝2T、厚み＝T/2。',17)
 I.save('LifeRP-0102-palm-balance-'+sex+'.png')
# True x/z section, no projection, representative female B.
I=Image.new('RGB',(960,468),'#f8fafc');d=ImageDraw.Draw(I)
txt(d,(17,10),'曲げる支点と、甲側の見え方',30)
txt(d,(19,53),'女性Bの側面断面。甲側の縁にそろえて取り付け、支点はその指の掌側の角。',18)
_,L,T=model('F','B',[0]*4); t=T/2; sc=55
for j,ang in enumerate([0,45,90]):
 x=17+j*315
 d.rectangle((x,112,x+300,388),fill='#eaf0f5')
 axis=(x+89,184);h=ang*math.pi/180
 def pt(a,b):return (axis[0]+a*sc,axis[1]-b*sc)
 def pp(a,b):return pt(a*math.cos(h)+b*math.sin(h),-a*math.sin(h)+b*math.cos(h))
 d.rectangle((pt(-L,t),pt(0,-(T-t))),fill='#b4c9dc',outline='#39546c',width=2)
 pts=[pp(a,b) for a,b in [(0,0),(2*T,0),(2*T,t),(0,t)]]
 d.polygon(pts,fill='#5b9fbc',outline='#39546c',width=2)
 d.ellipse((axis[0]-4,axis[1]-4,axis[0]+4,axis[1]+4),fill='#d15b43')
 txt(d,(x+9,117),f'{ang}°',18)
 if ang==0:
  yy=pt(-L,t)[1]; yb=pt(-L,-(T-t))[1]; xl=pt(-L,t)[0]+8; d.line((xl,yy+3,xl,yb-3),fill='#41617b',width=2); txt(d,(xl+7,(yy+yb)/2-12),'T',16)
  y=pt(0,t)[1]-11; u=pt(2*T,t)[0];d.line((axis[0],y,u,y),fill='#41617b',width=2)
  for a in (axis[0],u):d.line((a,y-4,a,y+4),fill='#41617b',width=2)
  txt(d,(axis[0]+52,y-23),'長さ 2T',15)
  xx=u+5;top=pt(0,t)[1]
  d.line((xx,top,xx,axis[1]),fill='#41617b',width=2)
  for yy in [top,axis[1]]:d.line((xx-3,yy,xx+3,yy),fill='#41617b',width=2)
  txt(d,(xx-49,axis[1]+5),'厚み T/2',15)
 elif ang==45:
  a=pt(0,t);b=pp(0,t)
  d.line((a,b),fill='#cf624e',width=3);txt(d,(x+13,332),'支点は接続・甲には開き',16)
 else:
  a=pt(0,0);b=pt(0,-(T-t));d.line((a,b),fill='#218974',width=4)
  txt(d,(x+9,395),'緑：面が沿うのは一部だけ',16)
txt(d,(19,434),'この図は根元1か所の確認。甲側の開きは残る。握る・つまむ・指同士の接触は別判定。',18)
I.save('LifeRP-0102-palm-bend-section.png')
for sex in 'FM':
 for opt in 'ABC':
  p,l,T=model(sex,opt,[0]*4);print(sex,opt,'palm',l,'T',T,'finger',2*T if opt!='A' else None)
