import numpy as np,json
from scipy.optimize import differential_evolution, minimize
import form as f
from check import depth
N=np.array
P=json.load(open('poses.json'))
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def get(s,k):
 j=P[s][k];return N(j['a'],float),N(j['t'],float)
def axes(s,k,x):
 a,t=get(s,'open');b,u=get(s,k)
 if k=='fist':
  m,n=get(s,'half')
  if x<.55:return a+smooth(x/.55)*(m-a),t+smooth(x/.55)*(n-t)
  return m+smooth((x-.55)/.45)*(b-m),n+smooth((x-.55)/.45)*(u-n)
 z=P[s][k];mid=N(z['mid']);split=z['split']
 return a+smooth(x)*(b-a),(t+smooth(x/split)*(mid-t) if x<split else mid+smooth((x-split)/(1-split))*(u-mid))
def root(s,arc):
 _,_,T,W=f.data(s);L=1.78 if s=='F' else 1.90
 A=N([L*.085,W*.17,-T*.152]); R=N([L*.31,W*.362,-T*.20])
 return A,A+f.Z(arc*.24)@f.X(-arc)@(R-A)
def hand(s,a,t,arc=0):
 old=f.rig(s,a,t)
 A,R=root(s,arc)
 shift=R-root(s,0)[1]
 return [(q+shift if n in ('T0','T1') else q,c,n) for q,c,n in old]
def arc_at(k,x):
 # Grip closes the four fingers first; opposition leads during a pinch.
 return (32*smooth((x-.47)/.53)) if k=='fist' else (34*smooth((x-.06)/.72))
def critical(z):
 d=f.obj(z);a=d['T0'];b=d['T1'];p=d['palm']
 overlaps=[depth(b,p)]
 for n in ['I','M','R','L']:
  for i in [0,1]:
   v=d[n+str(i)]
   overlaps.extend([depth(a,v),depth(b,v)])
 return max(overlaps),depth(a,p),depth(a,b)
def ok(s,a,t,arc=0):
 hit,at,tip=critical(hand(s,a,t,arc))
 return hit<=.002 and min(at,tip)>=-.0001
def render_angles(s,k,times,vals,x):
 # Zero-slope joins only at motion endpoints; intermediate poses do not halt.
 a,_=axes(s,k,x)
 t=N([np.interp(x,times,vals[:,i]) for i in range(4)])
 return a,t,arc_at(k,x)
def fit(s,k):
 times=np.linspace(0,1,21); angles=[]; bounds=[(-48,78),(0,110),(-120,20),(-83,87)]
 for idx,x in enumerate(times):
  a,t=axes(s,k,x);arc=arc_at(k,x); prev=angles[-1] if angles else t
  # Before thumb opposition, let fingers close while the thumb stays open.
  desired=t
  if k=='fist' and x<.48:
   t0=get(s,'open')[1]; half=get(s,'half')[1]
   desired=t0+smooth((x-.27)/.28)*(half-t0)
  def loss(h):
   zz=hand(s,a,h,arc);cl,rt,tp=critical(zz);d=f.obj(zz)
   loss=(np.linalg.norm((h-desired)/N([35,44,56,55]))**2)*.13+(np.linalg.norm((h-prev)/N([16,21,27,26]))**2)*.40
   loss+=25000*(max(cl+.016,0)**2+max(-rt,0)**2+max(-tp,0)**2)
   if x>.75:
    if k=='pinch':
     dest=f.pad(d['I1']);tip=f.pad(d['T1']);direction=f.unit(d['T1'][1]-d['T1'][0])
     loss+=.30*smooth((x-.75)/.25)*(np.linalg.norm(dest-tip-.24*direction)**2)
    else:
     area=d['I0']; wide=d['M0']
     dest=(area[[1,2,5,6]].mean(0)+wide[[1,2,5,6]].mean(0))*.5
     loss+=.30*smooth((x-.75)/.25)*np.linalg.norm(f.pad(d['T1'])-dest)**2
   return loss
  if idx==0:pick=t
  else:
   lim=[9,10,11,12]; local=[(max(lo,p-d),min(hi,p+d)) for p,d,(lo,hi) in zip(prev,lim,bounds)]
   seed=np.clip(.58*desired+.42*prev,*N(local).T)
   sol=minimize(loss,seed,bounds=local,method='Powell',options={'maxiter':40,'xtol':.12,'ftol':.002})
   pick=sol.x
   if not ok(s,a,pick,arc):
    rg=local
    sol=differential_evolution(loss,rg,seed=idx,maxiter=38,popsize=6,tol=.01,polish=True)
    pick=min([pick,sol.x,prev],key=lambda g:(not ok(s,a,g,arc),loss(g)))
  angles.append(pick)
 vals=N(angles)
 return times,vals
if __name__=='__main__':
 import sys
 s,k=sys.argv[1:]
 t,v=fit(s,k);d=[]
 for i in range(201):
  x=i/200;a,h,g=render_angles(s,k,t,v,x)
  if not ok(s,a,h,g):d.append(i)
 print(s,k,'failed',d,flush=True)
 json.dump({'times':t.tolist(),'angles':v.tolist(),'fails':d},open(s+k+'.json','w'))
