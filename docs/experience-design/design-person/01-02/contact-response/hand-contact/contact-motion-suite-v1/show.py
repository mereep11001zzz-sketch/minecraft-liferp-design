import suite as q, form as f, core as g
from sampler import draw
from PIL import Image,ImageDraw
import numpy as np,json,sys
N=np.array
K={'palm':'掌を置く','press':'ボタンを押す','roll':'手首を返す','cup':'カップを握る試験','pinch':'小物をつまむ試験'}
ST={'approach':'近づく','support':'掌が台に触れる','press':'指先で押す','turn':'手首を返す・戻す','check':'接触を確認。持ち上げない','release':'離す'}
REST={s:f.obj(q.local(s,"point",0)) for s in "FM"}
def arm(z,s):
 d=f.obj(z);p=d['palm'];w=p[[0,3,4,7]].mean(0)
 b=REST[s]['upper'];l=REST[s]['lower'];U=np.ptp(b[:,0]);L=np.ptp(l[:,0]);S=N([-U-L+.84,0,-.08])
 D=w-S;r=np.linalg.norm(D)
 if not 0.01<r<U+L:return z
 u=D/r;e=(U*U-L*L+r*r)/(2*r);j=N([0.,0,-1]);j=q.u(j-u*(u@j));E=S+u*e+j*(U*U-e*e)**.5
 res=[]
 for name,A,B,b in [('upper',S,E,b),('lower',E,w,l)]:
  X=q.u(B-A);r=N([0,1.,0]) if name=='upper' else q.u(p[3]-p[0]);r-=X*(X@r)
  Y=q.u(r);Z=np.cross(X,Y);R=np.stack([X,Y,Z],axis=1)
  v=np.ptp(b[:,1])/2;d=np.ptp(b[:,2])/2
  res.append((g.box([-.04,-v,-d],[np.linalg.norm(B-A)+.04,v,d])@R.T+A,(127,147,166),name))
 return res+z[2:]
def view(z,k,w,h,j):
 c=[-1.40,-.24,-.55] if j==0 else ([3.08,.05,-.42] if k=='press' else [1.97,-.28,-.70])
 cam=([.10,-.91,.68] if j==0 else [.18,.95,.63]) if k in ('pinch','cup') else [.15,.83,.74]
 return draw(w,h,z if j==0 else z[1:],N(c),cam,19 if j==0 else 30,[0,0,1])
def audit(s,k):
 acc=[];touch=[]
 for j in range(121):
  z,phase,_=q.objectscene(s,k,j/120)
  ids=['deck','button','rail','tile','cup']
  for b,_,m in z:
   if m not in ids:continue
   for a,_,n in z:
    if n in ids+['upper','lower']:continue
    d=q.depth(a,b)
    if d>.004:acc.append((j,n,m,round(float(d),4)))
    if abs(d)<=.008 and phase in ['support','press','check']:touch.append(n+'/'+m)
 return {'clips':len(acc),'worst':sorted(acc,key=lambda x:-x[3])[:4],'touch':sorted(set(touch))}
def label(k,checks):
 if k=='roll':return '物なし。回転の参考'
 if checks[k]['clips']:return '食い込みあり。合格にしない'
 if k in ('cup','pinch'):return '保持・持ち上げは未確認'
 return '接触から離れるまで確認'
def page(s):
 check={k:audit(s,k) for k in K}
 json.dump(check,open(s+'-audit.json','w'),ensure_ascii=False,indent=2);print(s,json.dumps(check),flush=True)
 gn='女性' if s=='F' else '男性'; im=Image.new('RGB',(862,1087),'#f8fafc');d=ImageDraw.Draw(im)
 g.txt(d,(15,8),gn+'素体｜手を物に近づけて離す',26)
 g.txt(d,(15,44),'同じ手で５場面を比較。上は肩から手まで、下は接触部。',17)
 for i,k in enumerate(K):
  x=14+420*(i%2);y=76+326*(i//2);g.txt(d,(x,y),K[k],22)
  z,ph,_=q.objectscene(s,k,.5 if k=='press' else .57);z=arm(z,s)
  im.paste(view(z,k,414,104,0),(x,y+32));im.paste(view(z,k,414,156,1),(x,y+143))
  g.txt(d,(x+5,y+304),label(k,check),15)
 g.txt(d,(15,1064),'※箱同士の幾何確認。荷重・摩擦・Minecraft実機は未確認。',16)
 im.quantize(colors=96).save('LifeRP-contact-tests-'+s+'.png',optimize=True)
 frames=[];times=[]
 for k in K:
  seq=[0,.09,.18,.27,.36,.45,.51,.57,.63,.69,.75,.84,.92,1]
  for j,t in enumerate(seq):
   im=Image.new('RGB',(632,390),'#f8fafc');d=ImageDraw.Draw(im)
   z,p,_=q.objectscene(s,k,t);z=arm(z,s)
   g.txt(d,(14,8),gn+'素体｜'+K[k],26);g.txt(d,(16,41),ST[p],16)
   im.paste(view(z,k,600,108,0),(16,65));im.paste(view(z,k,600,179,1),(16,183))
   g.txt(d,(16,366),label(k,check),16)
   frames.append(im);times.append(360 if j in (0,len(seq)-1) else 156 if j in (6,7) else 90)
 frames[0].save('LifeRP-contact-tests-'+s+'.gif',save_all=True,append_images=frames[1:],duration=times,loop=0,optimize=True)
page(sys.argv[1])

