import moves as m, form as f, core as g
from check import depth
from scipy.optimize import differential_evolution
from scipy.spatial.transform import Rotation as Rot,Slerp
import numpy as np,json,itertools,sys,math
N=np.array
def par(s,k):return N(json.load(open(s+'-'+k+'.json'))['p'])
def local(s,k,x):
 p=par(s,k)
 if k!='pinch':return m.geom(s,k,p,x)
 a=m.finger(s,k,x,p[4:]); start=m.get(s,'open')
 # In a precision pinch, the unused fingers stay softly bent and off the object support.
 free=N([[2.,30.,32.],[-3.,36.,38.],[-7.,41.,44.]])
 a[1:]=start[1:]+m.ss(x)*(free-start[1:])
 parts=f.rig(s,a,m.START)[:-2]
 thumb=m.big(s,m.blended(k,p[:4],x),k,x)
 return parts+[(v,c,n) for v,c,n in zip(thumb,[(222,155,63)]*2,['T0','T1'])]
def fixture(c,dim,yaw=0,axis='y'):
 return g.box(-N(dim)/2,N(dim)/2)@(f.Y(yaw) if axis=='y' else f.Z(yaw)).T+N(c)
def world(z,R,P):
 return [(q@R.T+P,c,n) for q,c,n in z]
def u(v):return v/np.linalg.norm(v)
def clamp(t):return min(1,max(0,t))
def sj(t):
 t=clamp(t);return t*t*(3-2*t)
names=list('IMRL')
def contact(z,o):
 return [(n,depth(q,o)) for q,_,n in z]
def capsule_candidates(s,k):
 c0=N([1.53,0,-1.35]) if k=='cup' else N([2.02,.36,-1.95])
 return c0
def search(s,k):
 modes= ['fist','relax'][:1] if k=='cup' else ['pinch']
 zcache={(mode,ii):local(s,mode,ii/12) for mode in modes for ii in range(5,13)}
 dims=[(a,2.24,b) for a,b in [(1.15,1.15),(1.43,1.43),(1.72,1.72)]] if k=='cup' else [(.34,.38,.28),(.54,.54,.34),(.72,.58,.37)]
 def evaluate(c,z,dim,angle):
  o=fixture(c,dim,angle)
  hits=contact(z,o)
  hit=dict(hits)
  th=['T0','T1'] if k=='cup' else ['T1']
  fi=[n+str(i) for n in names for i in [0,1]] if k=='cup' else ['I1']
  dx=max(max(hit[i] for i in th),-1)
  dy=max(max(hit[i] for i in fi),-1)
  ci=min(max((d for _,d in hits),default=0),1.)
  # Test clearance and near opposing acquisition surfaces. The arm and palm may not pass through the solid.
  return (max(ci+.001,0)**2*220+max(-dx,0)**2+max(-dy,0)**2),hits,o
 out=[]
 for dim in dims:
  best=None
  mode=modes[0]
  for i in [7,9,11,12]:
   z=zcache[mode,i]
   if k=='pinch':
    d=f.obj(z);c0=(f.pad(d['T1'])+f.pad(d['I1']))/2
    b=(c0-.65,c0+.65)
   else:
    b=(N([.78,-.72,-2.75]),N([3.25,.72,-.68]))
   boxlist=list(zip(*b))+[(-32,32)]
   def fn(p):return evaluate(p[:3],z,dim,p[3])[0]
   opt=differential_evolution(fn,boxlist,maxiter=26,popsize=5,seed=(190+i),tol=.008,polish=True)
   p=opt.x;sc,h,o=evaluate(p[:3],z,dim,p[3]); rec=(sc,i,p,h)
   if best is None or rec[0]<best[0]:best=rec
  sc,i,p,h=best
  out.append(dict(dim=dim,phase=i/12,center=p[:3].tolist(),yaw=float(p[3]),score=float(sc),contact={n:float(v) for n,v in h}))
 return out
def setup(row,k):
 R=f.X(90);O=fixture(row['center'],row['dim'],row['yaw'])@R.T
 c=O.mean(0);b=O[:,2].min()
 # A thin tile has a supporting stand with a narrower top than the tile itself.
 if k=='cup':plate=g.box([c[0]-2.1,c[1]-2.1,b-.44],[c[0]+2.25,c[1]+2.1,b])
 else:plate=g.box([c[0]-.115,c[1]-.115,b-.64],[c[0]+.115,c[1]+.115,b])
 return R,O,plate
def objectscene(s,k,t):
 # Time phases: fix the contact target first, then move the hand. Lift is gated, not teleported.
 if k in ['cup','pinch']:
  rows=json.load(open(s+'-'+k+'-objects.json'))
  mode="fist" if k=="cup" else "pinch"
  cfg=json.load(open('paths.json'))[s][k] if __import__('os').path.exists('paths.json') else {}
  row=rows[cfg['row']] if cfg else min(rows,key=lambda j:j['score'])
  R,O,plate=setup(row,k)
  if cfg and cfg.get('valid'):
   A=N(cfg['approach']);B=N(cfg['leave'])
   if t<.28: P=A; a=row['phase']*(.28+.72*sj(t/.28))
   elif t<.52:P=A*(1-sj((t-.28)/.24));a=row['phase']
   elif t<.65:P=np.zeros(3);a=row['phase']
   elif t<.86:P=B*sj((t-.65)/.21);a=row['phase']
   else:P=B;a=row['phase']*(1-.68*sj((t-.86)/.14))
  else:
   a=row['phase']*(sj(t/.54) if t<.54 else (1-sj((t-.67)/.33) if t>.67 else 1))
   enter=1-sj(t/.52); out=sj((t-.62)/.38)
   P=N([-.5*enter-.19*out,-1.88*enter-2.05*out,.23*enter+.44*out])
  hand=world(local(s,mode,a),R,P)
  return hand+[(plate,(155,175,196),'deck'),(O,(215,163,107),'cup' if k=='cup' else 'tile')], 'approach' if t<.52 else 'check' if t<.65 else 'release',row
 if k=='roll':
  # Wrist roll is separate from thumb flex; no object is attached.
  a=sj(t/.36)*(1-sj((t-.67)/.33));R=f.X(48*math.sin(t*math.pi));P=N([-.16*math.sin(t*math.pi),0,.22*a])
  return world(local(s,'relax',a),R,P),'turn',None
 if k=='palm':
  # Put a solid board below the palm, not below the back of the hand.
  _,_,T,W=f.data(s)
  P0=N([0,0,0]);board=g.box([-.28,-1.39,-T*.5-.38],[4.3,1.39,-T*.5])
  v=1-sj(t/.39) if t<.39 else (sj((t-.66)/.34) if t>.66 else 0)
  roll=0 if .38<=t<=.66 else (8*(1-sj(t/.38)) if t<.38 else -10*sj((t-.66)/.34))
  R=f.X(roll); R=f.Y((-9 if t<.38 else 10)*v)@R
  lx=local(s,'relax',.42*v)
  # Open the thumb just far enough to clear the table before the palm lands.
  ht=N([55,8,5,0])+N([0,-15,0,0])*(1-v)
  tb=m.big(s,ht,'palm',t)
  lx=lx[:-2]+[(a,c,n) for a,c,n in zip(tb,[(222,155,63)]*2,['T0','T1'])]
  h=world(lx,R,N([-.48*v,.45*sj((t-.66)/.34),1.60*v]))
  return h+[(board,(158,177,190),'deck')], 'approach' if t<.39 else 'support' if t<.66 else 'release',None
 if k=='press':
  # Button travels along its plunger; the index's front plane is the driver.
  a=sj(t/.30)*(1-sj((t-.76)/.24));tpose=local(s,'point',a)
  i=f.obj(tpose)['I1']; px=i[:,0].max(); cap=f.pad(i)
  p0=f.obj(local(s,'point',1))['I1'];x0=p0[:,0].max();yz=f.pad(p0)
  # Contact phase is .34-.72; the button recovers before the hand leaves.
  travel=.25*(sj((t-.34)/.18)*(1-sj((t-.57)/.15)))
  v=(1-sj(t/.34)) if t<.34 else (.48*sj((t-.72)/.28) if t>.72 else 0.)
  P=N([x0+travel-px-v,0,.48*sj((t-.72)/.28)])
  q=fixture([x0+travel+.10,yz[1],yz[2]],[.20,.55,.83],axis='z')
  deck=fixture([x0+.66,yz[1],yz[2]],[.55,1.90,1.9],axis='z')
  rail=fixture([x0+travel+.39,yz[1],yz[2]],[.49,.26,.22],axis='z')
  return world(tpose,np.eye(3),P)+[(deck,(123,147,165),'deck'),(rail,(123,147,165),'rail'),(q,(212,109,84),'button')], 'approach' if t<.34 else 'press' if t<.72 else 'release',None
if __name__=='__main__':
 s,k=sys.argv[1:];r=search(s,k);json.dump(r,open(s+'-'+k+'-objects.json','w'),indent=2)
 for j in r:print(s,k,j)
