
import whole as w
import numpy as np, math,json
from scipy.interpolate import PchipInterpolator
from check import depth
N=np.array
BASE=w.options
schedules={
 'walk':{-1:(N([-2,0,2,4,5.73]),N([-0.78,1.20,3.20,5.37,9])),1:(N([-1,1,3,5]),N([.20,2.20,4.20,9]))},
 'run':{-1:(N([-2,0,2,4.06,5.83]),N([-1.24,.78,2.78,5.33,9])),1:(N([-1,1,3,5.03]),N([-.22,1.78,4.27,9]))}}
D={
 'walk':PchipInterpolator([-3,-1,0,1,2,3,4,4.85,5.54,6.03,7],[-12.5,-4.18,0,4.15,8.30,12.45,16.43,18.87,19.74,19.96,19.96]),
 'run':PchipInterpolator([-3,-1,0,1,2,3,4.06,5.03,5.83,6.20,7],[-18.4,-6.2,0,6.18,12.33,18.33,23.46,25.83,26.47,26.59,26.59])}
def mix(a,b,t):return a+(b-a)*w.ease(t)
def clip(t):return max(0.,min(1.,t))
def rangefade(u,a,b):return 1-w.ease((u-a)/(b-a))
def contactx(s,g,td):
 speed=float(max(0,D[g].derivative()(td)));maxspeed=4.18 if g=='walk' else 6.2
 lead=.43*speed if g=='walk' else .41*speed
 return float(D[g](td)+lead- (.15 if g=='walk' else .21))
def toes(s,g,j,u):
 ts,ls=schedules[g][j]
 n=max(0,int(np.searchsorted(ts,u,side='right'))-1); t0,l=float(ts[n]),float(ls[n]);t1=float(ts[n+1]) if n<len(ts)-1 else 12.0
 p=(u-t0)/(l-t0); swingP=0.; rate=rangefade(t0,(3.72 if g=='walk' else 3.62),5.49)
 if n==len(ts)-1:rate*=.13
 leadAng=((-13 if g=='walk' else -7)*rate)
 endAng=((17 if g=='walk' else 20)*rate)
 c=contactx(s,g,t0);j0='R' if j==-1 else 'L'
 A=w.RIG[s]['leg_'+j0+'_foot']; footz=w.dims(s,'leg_'+j0+'_foot')[2]
 heel=A[:,0].min();tip=A[:,0].max()
 if u<=l:
  if p<.20: ang=mix(leadAng,0,p/.20)
  elif p>.70 and n<len(ts)-1:ang=mix(0,endAng,(p-.70)/.30)
  else:ang=0.
  soilz=0.
  E=heel if ang<0 else tip
  v=w.Y(ang)@N([E,0,-footz]);xp=c+E-v[0]
  planned=True
 else:
  rot1=(-13 if g=='walk' else -7)*rangefade(t1,(3.72 if g=='walk' else 3.62),5.49)
  if n+1==len(ts)-1:rot1*=.13
  a=clip((u-l)/(t1-l)); swingP=a; swing=w.ease(a)
  end0=c+tip-(w.Y(endAng)@N([tip,0,-footz]))[0]
  c1=contactx(s,g,t1);end1=c1+heel-(w.Y(rot1)@N([heel,0,-footz]))[0]
  xp=end0+(end1-end0)*swing
  lift=(1.42 if g=='walk' else 2.95)*rate + (.27 if g=='walk' else .39)
  soilz=lift*max(0.,math.sin(np.pi*a))**1.21
  if a<.31:ang=mix(endAng,-2,a/.31)
  elif a>.69:ang=mix(-2,rot1,(a-.69)/.31)
  else:ang=-2.
  planned=False
 return (N([xp,j*w.half[s]*(.94 if g=='walk' else .82),soilz]),0.,float(ang)),dict(phase='stance' if planned else 'swing',td=t0,l=l,contact_x=c,tilt=float(ang),swingP=swingP)
def sem(s,g,t):
 u=t*(6.06 if g=='walk' else 6.18); xd=float(D[g](u));spd=float(D[g].derivative()(u))
 H=w.L01[s]; ah=w.dims(s,'leg_R_foot')[2];a=w.half[s]
 v=rangefade(u,4.02 if g=='walk' else 3.55,5.94)
 foot={};meta={}
 for j in (-1,1):
  foot[j],meta[j]=toes(s,g,j,u)
 have=sum(meta[j]['phase']=='stance' for j in (-1,1))
 if g=='walk':
  bodyz=H-.12+(.12*np.cos(2*np.pi*(u-.47))-.10)*v
  tilt=1.0+1.55*v
  shift=.44*np.sin(np.pi*(u+.13))*v
 else:
  p=u%1.;bounce=.38*np.cos(2*np.pi*(p-.84))-.08
  bodyz=H-.12+v*(bounce-.52)
  tilt=1.7+6.1*v
  shift=.40*np.sin(np.pi*(u+.15))*v
  if have==0:
   lo=max(q['l'] for q in meta.values()); hi=min(float(w0[w0>u][0]) for w0,_ in schedules[g].values() if any(w0>u));p=clip((u-lo)/max(.01,hi-lo))
   bodyz+=.24*4*p*(1-p)*v
 root=N([xd,shift,bodyz])
 # Use the real ankle targets to avoid showing a stretched planted limb.
 for j in (-1,1):
  p,_,ang=foot[j];rel=w.RIG[s]['leg_'+('R' if j==-1 else 'L')+'_foot']-N([0,j*a,ah]); az=p[2]-(rel@w.Y(ang).T)[:,2].min()
  dh=N([p[0]-root[0],p[1]-root[1]-j*a]); r=max(.0,(H-ah-.035)**2-dh@dh)
  root[2]=min(root[2],az+math.sqrt(r))
 # With no planted contact, let the foot follow part of the shin movement
 # instead of leaving the ankle locked near horizontal throughout swinging.
 for j in (-1,1):
  data=meta[j]
  if data['phase']!='swing':continue
  taper=max(0,np.sin(np.pi*data['swingP']))**.72
  p,yaw,ang=foot[j];key='R' if j==-1 else 'L'; old=ang
  rig=w.RIG[s]['leg_'+key+'_foot']
  pr=rig-N([0,j*a,ah])
  Hip=root+N([0,j*a,0])
  limit=32 if g=='walk' else 38
  for it in range(3):
   R0=w.Y(ang);az=p[2]-(pr@R0.T)[:,2].min()
   K,A,_=w.ik(Hip,N([p[0],p[1],az]),w.dims(s,'leg_'+key+'_thigh')[2],w.dims(s,'leg_'+key+'_shin')[2],N([1.,0,0]))
   d=angle(A-K,R0@[1.,0,0])-90
   ang=min(old+(34 if g=='walk' else 48)*taper,ang+.69*max(0,d-limit)*taper)
  foot[j]=(p,yaw,ang);data['tilt']=ang
 arms={}
 for j in (-1,1):
  amp=j*np.cos(np.pi*(u+.035))*v
  shx,shy,shz = w.Y(tilt)@N([0,j*(3.40 if s=='F' else 3.80),(21.30 if s=='F' else 22.20)-H])+root
  l1=w.dims(s,'arm_R_upper')[1]-.27; l2=w.dims(s,'arm_R_lower')[1]
  if g=='walk':
   rr=root[0]+.20+1.76*amp;yy=j*(a+2.03);bend=15+19*max(0.,amp)+7*max(0.,-amp)
   gesture=.26+.12*abs(amp)
  else:
   rr=root[0]+.42+3.02*amp;yy=j*(a+2.20+.19*abs(amp)+(.42 if s=='M' else 0)*v);bend=17+v*(64+11*max(0.,amp))
   gesture=.32+.14*abs(amp)
  dx=rr-shx;dy=yy+j*1.02-shy; length2=l1*l1+l2*l2+2*l1*l2*np.cos(np.radians(bend))
  zz=shz-(max(.50,length2-dx*dx-dy*dy))**.5-.70
  arms[j]=(N([rr,yy,zz]),'relax',gesture)
 return (root,0.,tilt,.0,foot,arms,[]),meta
def opts(s,k,t):
 if k not in ('walk_v2','run_v2'):return BASE(s,k,t)
 return sem(s,k[:-3],t)[0]
w.options=opts

def vec(q,axis=0):
 return w.unit(q[1]-q[0])
def angle(a,b):return float(np.degrees(np.arccos(np.clip(w.unit(a)@w.unit(b),-1,1))))
def state(s,g,t,new):
 k=g+'_v2' if new else g
 pose,_,info=w.model(s,k,t)
 D=w.f.obj(pose);A={}
 for j,n in [(-1,'R'),(1,'L')]:
  A['knee'+n]=angle(vec(D['thigh'+n]),vec(D['shin'+n]))
  A['elbow'+n]=angle(vec(D['upper'+n]),vec(D['lower'+n]))
  A['ankle'+n]=angle(vec(D['shin'+n]),D['foot'+n][0]-D['foot'+n][4])-90
  A['z'+n]=float(D['foot'+n][:,2].min())
  A['headX']=D['head'][:,0].mean()
 M=opts(s,k,t)
 return pose,info,D,A,M

