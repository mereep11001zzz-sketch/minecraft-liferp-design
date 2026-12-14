
import gait as q, whole as w, review as r
from sampler import draw
from PIL import Image,ImageDraw
import numpy as np, json,sys
from check import depth
N=np.array
s=(sys.argv[1] if len(sys.argv)>1 else "F");label='女性' if s=='F' else '男性'
def coord(D,n,edge):
 a=D[n]
 return a[[1,2,5,6] if edge else [0,3,4,7]].mean(0)
def metrics(s,g,new):
 vals=[];heelerr=[];overstates=[]
 for t in np.linspace(0,1,121):
  z,I,d,a,m=q.state(s,g,float(t),new)
  a['lean']=float(m[2]);a['clamp']=float(max(I['clamp'].values()))
  a['x']=float(m[0][0]);a['hipsZ']=float(m[0][2])
  a['feet']=sum(a['z'+j]<=.025 for j in 'RL')
  a['jointDepths']={}
  a['poseGap']=0
  for j in 'RL':
   for u,v in [('thigh'+j,'shin'+j),('shin'+j,'foot'+j),('upper'+j,'lower'+j),('lower'+j,j+'palm')]:
    v0=depth(d[u],d[v]);a['jointDepths'][u+'/'+v]=float(v0)
    a['poseGap']=max(a['poseGap'],int(v0<-.02))
   if new:
    jj=-1 if j=='R' else 1
    cfg, ph=q.sem(s,g,t);p=ph[jj]
    if p['phase']=='stance':
     y=q.contactx(s,g,p['td']);ref=w.RIG[s]['leg_'+j+'_foot']
     vx=d['foot'+j];minz=vx[:,2].min()
     lows=vx[vx[:,2]<=minz+.00001,0]
     center=w.dims(s,'leg_'+j+'_foot')
     if p['tilt']<-.001:err=abs(lows.min()-(y+ref[:,0].min()))
     elif p['tilt']>.001:err=abs(lows.max()-(y+ref[:,0].max()))
     else:err=abs(lows.min()-(y+ref[:,0].min()))
     heelerr.append(float(err))
  vals.append(a)
 def sample(prefix,sub=vals):
  xs=[a[prefix+j] for a in sub for j in 'RL'];return [float(min(xs)),float(max(xs))]
 stable=vals[:86]
 stance=[a['knee'+j] for a in stable for j in 'RL' if a['z'+j]<.025]
 mid=[]
 for ti,a in enumerate(vals):
  if new:
   _,p=q.sem(s,g,ti/120)
   tempo=(6.06 if g=='walk' else 6.18)*ti/120
   for j,jj in [('R',-1),('L',1)]:
    if tempo<4 and p[jj]['phase']=='stance' and .38<(tempo-p[jj]['td'])/(p[jj]['l']-p[jj]['td'])<.62:mid.append(a['knee'+j])
 return dict(knee=sample('knee'),stance_knee=[float(min(stance)),float(max(stance))],stance_mid_knee=[float(min(mid)),float(max(mid))] if mid else [],elbow=sample('elbow'),ankle=sample('ankle'),lean=sample('lean') if False else [min(x['lean'] for x in vals),max(x['lean'] for x in vals)],contact_counts=[sum(x['feet']==j for x in vals) for j in range(3)],ground_min=min(a['z'+j] for a in vals for j in 'RL'),max_reach=max(a['clamp'] for a in vals),separation_frames=sum(a['poseGap'] for a in vals),pivot_slide=float(max(heelerr,default=0)) if new else None, frames=vals)
def txt(d,p,t,k=19,col='#243852'):w.g.txt(d,p,t,k,col)
def get(s,k,t,new,proj):
 z,ii,D,a,m=q.state(s,k,t,new);px=m[0][0]
 G=[]
 for j in range(-7,14):
  x=math_floor(px)+j
  G.append((w.g.box([x,-5.0,-.25],[x+1,5,-.05]),(155+int(x%2)*13,179+int(x%2)*9,189+int(x%2)*7),'floor'))
 return z,G,D,a,m
def math_floor(n):return np.floor(n)
def renderpanel(s,k,t,new,view,W,H):
 z,G,D,a,M=get(s,k,t,new,view);C=N([M[0][0]+.1,0,14.50]);cam=N([0,-1,.10] if view==0 else [.90,-.31,.20]);vertical=N([0,0,1.])
 scale=min(W/32,H/34)
 img=draw(W,H,G+z,C,cam,scale,vertical);d=ImageDraw.Draw(img)
 v=w.unit(cam);u=w.unit(np.cross(vertical,v));
 if u[0]<0:u=-u
 h=np.cross(v,u)
 if h@vertical<0:h=-h
 for j in ('L','R'):
  if j=='L' and view==0:continue
  for n,f,cl in [('thigh'+j,1,'#ffe079'),('shin'+j,1,'#85ead3'),('upper'+j,1,'#f7a9ac')]:
   c=coord(D,n,f)-C;x=W/2+c@u*scale;y=H/2-c@h*scale
   d.ellipse((x-3.6,y-3.6,x+3.6,y+3.6),fill=cl,outline='#304a65',width=1)
 return img,a
def phase(deg):return '両足支持' if deg==2 else '片足支持' if deg==1 else '浮遊'
def statline(d,at,a):
 x,y=at; cs=['#b28c13','#168679','#ae5c67']
 labs=[('膝',a['kneeR']),('足首',a['ankleR']),('肘',a['elbowR'])]
 for j,(l,v) in enumerate(labs):
  txt(d,(x+j*101,y),f'{l} {v:+.0f}°' if l=='足首' else f'{l} {v:.0f}°',16,cs[j])
def fixed():
 I=Image.new('RGB',(1000,982),'#f8fafc');d=ImageDraw.Draw(I)
 txt(d,(21,9),label+'素体｜歩きと走りの作り直し',30)
 txt(d,(23,52),'同じ素体・同じ縮尺。黄＝膝、水色＝足首、ピンク＝肘。',18)
 for i,g in enumerate(['walk','run']):
  y=87+442*i;txt(d,(22,y),'歩き：支持足の上を通る' if g=='walk' else '走り：支持と浮遊を分ける',22)
  t=.090 if g=='walk' else .148
  for j,new in enumerate([False,True]):
   x=22+479*j;txt(d,(x,y+34),'前案' if j==0 else '修正案',19)
   a=renderpanel(s,g,t,new,0,237,294);b=renderpanel(s,g,t,new,1,233,294)
   I.paste(a[0],(x,y+68));I.paste(b[0],(x+239,y+68));statline(d,(x+9,y+371),a[1])
   n=sum(a[1]['z'+l]<.025 for l in 'RL');txt(d,(x+9,y+401),phase(n)+' ｜ 上体 '+str(round(q.opts(s,g+'_v2' if new else g,t)[2],1))+'°',17)
 I.quantize(colors=96).save(f'LifeRP-gait-{s}.png',optimize=True)
def anim():
 frames=[];times=[]
 for g in ('walk','run'):
  seq=np.linspace(0,1,49)
  for j,t in enumerate(seq):
   I=Image.new('RGB',(788,433),'#f8fafc');d=ImageDraw.Draw(I)
   txt(d,(14,9),label+'素体｜'+('歩き→停止' if g=='walk' else '走り→減速→停止'),26)
   for i,new in enumerate([False,True]):
    x=12+388*i;txt(d,(x+7,44),'左：前案' if i==0 else '右：修正案',18)
    a=renderpanel(s,g,t,new,0,380,280)
    I.paste(a[0],(x,74));statline(d,(x+9,360),a[1])
    feet=sum(a[1]['z'+k]<.025 for k in 'RL');txt(d,(x+9,389),phase(feet),17)
   frames.append(I);times.append(400 if j in (0,48) else 85 if g=='walk' else 61)
 frames[0].save(f'LifeRP-gait-{s}.gif',save_all=True,append_images=frames[1:],duration=times,loop=0,optimize=True)
if __name__=='__main__':
 report={}
 for g in ['walk','run']:
  report[g]={}
  for new in [False,True]:
   v=metrics(s,g,new)
   audit=r.areas(s,g+'_v2' if new else g,frames=61)
   v['clipping']=audit['clipping'];v['joint_gaps']=audit['seams'];v['axis_clamp']=audit['reach']
   tag='new' if new else 'old';report[g][tag]=v
   print(s,g,tag, {a:val for a,val in v.items() if a!='frames'},flush=True)
 json.dump(report,open(f'{s}-gait-audit.json','w'),indent=2,ensure_ascii=False)
 fixed();anim()

