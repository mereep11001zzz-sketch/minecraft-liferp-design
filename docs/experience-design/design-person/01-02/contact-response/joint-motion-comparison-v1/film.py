from deep import *
from sampler import draw
from PIL import Image,ImageDraw,ImageFont
from scipy.optimize import lsq_linear
import sys,subprocess
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
ff={s:ImageFont.truetype(F,s) for s in [15,17,18,20,23,26,28,34]}
def txt(d,xy,t,size=20,color='#243c55'):d.text(xy,t,font=ff[size],fill=color)
base='#f5f8fb'; navy='#193750';blue=(63,156,197);steel=(155,176,198); orange=(235,108,56)
def pin(im,p,c,cam,vertical,sc,color,r):
 o=w.unit(A(cam,float));u=w.unit(np.cross(vertical,o));u=-u if u[0]<0 else u;v=np.cross(o,u);v=-v if v@vertical<0 else v
 x=im.width/2+(p-c)@u*sc; y=im.height/2-(p-c)@v*sc
 ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),fill=color,outline='#354961')
def pic(idx,s,var,deg,W,H,lens=False):
 k,title,lim,vs,cap=spec[idx];q,p,hit,sep,n=D[k](s,k,deg,var)
 cam=(.07,-1,.10) if k in ('elbow','knee','pitch') else (.31,-.93,.24) if k=='shoulder' else (.95,-.16,.13)
 if lens:cam=(.05,-1,.075) if k in ('elbow','knee','pitch') else (.31,-.93,.24) if k=='shoulder' else (.97,-.19,.19)
 elif idx==2:cam=(.48,-.87,.28)
 gp,j={'elbow':(1,3),'knee':(2,3),'pitch':(0,1),'side':(0,2),'hipside':(2,1),'hiproll':(2,2),'shoulder':(1,0)}[k]
 mv=G[gp,s,j][3]; mark={x for a,b,_ in hit for x in (a,b)}
 z=[(a,orange if n in mark else blue if n in mv else steel,n) for n,a in q.items()]
 if lens:
  keep=8.0 if k in ('knee','elbow') else 5.2
  c=p; scale=min(W/(14 if k in ('knee','elbow') else 9),H/(13 if k in ('knee','elbow') else 10))
  z=[(a,col,n) for a,col,n in z if np.linalg.norm(a.mean(0)-c)<keep]
 else:c=A([.35,0,14.6]);scale=min(W/29,H/35)
 im=draw(W,H,z,c,cam,scale,[0,0,1]);pin(im,p,c,cam,[0,0,1],scale,'#ffe483',3)
 return im,('干渉' if hit else '隙間' if sep>.018 else '新規干渉なし')
def handpose(s,k,v,var):
 z,phase,row=su.objectscene(s,k,v)
 if var=='A':
  q0=f.obj(su.objectscene(s,k,0)[0]); p0=q0['palm'].mean(0)
  p=f.obj(z)['palm'].mean(0)
  z=[(q0[n]+p-p0,c,n) if n in ('T0','T1') else (q,c,n) for q,c,n in z]
 return z,phase
def nearest(a,b):
 aa=A([a[1]-a[0],a[3]-a[0],a[4]-a[0]]).T
 bb=A([b[1]-b[0],b[3]-b[0],b[4]-b[0]]).T
 C=np.column_stack((aa,-bb));u=lsq_linear(C,b[0]-a[0],bounds=(0,1),tol=1e-9).x
 h=a[0]+aa@u[:3];o=b[0]+bb@u[3:];return np.linalg.norm(h-o),h,o
def handpanel(s,k,v,var,W,H):
 z,phase=handpose(s,k,v,var);dd=f.obj(z); obj=dd['tile' if k=='pinch' else 'cup']
 palms=dd['palm'];ct=palms.mean(0)
 # Fixed camera centred on the object for both paths. Full hand plus the forearm remains visible.
 c=obj.mean(0)+A([-1.45,-.10,.37]);cam=(.20,-.92,.67);scale=min(W/12.7,H/10.8)
 zz=[(a,orange if n not in ('deck','tile','cup','upper','lower') and su.depth(a,obj)>.006 else color,n) for a,color,n in z if n!='upper']
 im=draw(W,H,zz,c,cam,scale,[0,0,1])
 if phase=='check':
  for n in ['T1','I1'] if k=='pinch' else ['T0','T1','I0','I1','M0','M1','R0','R1','L0','L1']:
   d,h,o=nearest(dd[n],obj)
   if d<.02:pin(im,o,c,cam,[0,0,1],scale,'#fff2a9',3)
 return im
def handbook():
 out={}
 for s,k,var in itertools.product('FM',['pinch','cup'],'AB'):
  z,_=handpose(s,k,.58,var);q=f.obj(z);o=q['tile' if k=='pinch' else 'cup']
  allD=[(n,*nearest(a,o)) for n,a in q.items() if len(n)==2 and n[0] in 'IMRLT']
  def closest(ch):return min((x for x in allD if (x[0][0]=='T')==ch),key=lambda x:x[1])
  ts,fs=closest(True),closest(False)
  opening=[(n,round(float(dist),5)) for n,dist,*_ in allD if dist<=.015]
  lim=[max([0.]+[float(su.depth(a,f.obj(jj)['tile' if k=='pinch' else 'cup'])) for a,_,n in jj if n not in ('deck','tile','cup','upper','lower')]) for jj,_ in [handpose(s,k,v,var) for v in np.linspace(0,1,121)]]
  # Directions from separated near-contact points aren't force vectors.
  out[s+k+var]=dict(thumb_dist=float(ts[1]),finger_dist=float(fs[1]),near=opening,object_overlap=max(lim))
 json.dump(out,open('contact-check.json','w'),ensure_ascii=False,indent=2)
 print(out)
def header(im,main,sub):
 d=ImageDraw.Draw(im);d.rectangle((0,0,im.width,94),fill=navy)
 txt(d,(14,9),main,28,'white');txt(d,(16,51),sub,20,'#d5ebfb')
 return d
def board(which):
 tabs=[[0,1,2,9],[3,4,5,6,7,8],[0,1],[10,11]][which]
 if which==2:return
 for a0 in range(0,len(tabs),2):
  rows=tabs[a0:a0+2];W=1180;H=115+len(rows)*416
  im=Image.new('RGB',(W,H),base);d=header(im,'LifeRP 01-02｜同じ素体で A/B 比較','比率は固定   /   黄＝支点   /   オレンジ＝干渉   /   角度は試験値')
  for ix,i in enumerate(rows):
   k,title,lim,vs,cap=spec[i];y=106+ix*416
   txt(d,(16,y),title,26);txt(d,(16,y+44),f'最大試験角 {lim:+d}°    {cap}',20)
   for j,(s,var) in enumerate(itertools.product('FM',vs)):
    x=13+j*292
    txt(d,(x,y+80),f'{"女性" if s=="F" else "男性"}   {"A 基準" if var=="A" else "B 試案"}',20)
    p,h=pic(i,s,var,lim,139,270);im.paste(p,(x,y+112))
    p,h=pic(i,s,var,lim,142,270,True);im.paste(p,(x+141,y+112))
    txt(d,(x,y+382),h,18,'#ad4d28' if h!='新規干渉なし' else '#23405a')
  im.save(f'compare-{which+1}-{a0//2+1}.png',optimize=True)
def make(which):
 W,H=960,600;fps=18
 pr=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(fps),'-i','-','-c:v','libx264','-crf','25','-pix_fmt','yuv420p','-movflags','+faststart',f'LifeRP-01-02-compare-{which+1}.mp4'],stdin=subprocess.PIPE)
 tabs=[[0,1,9,2],[3,4,5,6,7,8],['pinch','cup'],[10,11]][which]
 for idx in tabs:
  hand=(which==2)
  if not hand:
   k,title,lim,vs,cap=spec[idx]
   paths=np.r_[np.linspace(0,1,24),np.ones(9),np.linspace(1,0,22)]
  else:
   title=('小物をつまむ' if idx=='pinch' else '角型カップを握る試験');cap='A：親指を開いた位置で固定   /   B：掌側に回して接触を試す';paths=np.linspace(0,1,90);vs='AB'
  for t in paths:
   a=round(lim*(.5-.5*np.cos(np.pi*t)),1) if not hand else 0
   phase=('接近' if t<.52 else '接触確認' if t<.65 else '離脱')
   im=Image.new('RGB',(W,H),base)
   d=header(im,f'{title}   {a:+g}°' if not hand else f'{title}   ／   {phase}',cap)
   for h,(sex,bottom) in enumerate(zip('FM',[100,345])):
    txt(d,(12,bottom),f'{"女性 B-F2" if sex=="F" else "男性 B-M2"}  ｜ A 基準',18)
    txt(d,(490,bottom),'B 比較案',18)
    for col,vv in enumerate(vs):
     x=12+col*478;y=bottom+28
     if not hand:
      p,stat=pic(idx,sex,vv,a,219,185);im.paste(p,(x,y))
      p,stat=pic(idx,sex,vv,a,219,185,True);im.paste(p,(x+223,y))
      txt(d,(x+4,y+187),stat,17,'#b64f29' if stat!='新規干渉なし' else '#244561')
     else:im.paste(handpanel(sex,idx,t,vv,451,189),(x,y))
   if hand:txt(d,(13,574),'黄点：0.02u以内    ／    物は置いたまま。持ち上げ・荷重の合格判定なし。',17)
   pr.stdin.write(im.tobytes())
 pr.stdin.close();assert pr.wait()==0
if __name__=='__main__':
 k=int(sys.argv[1])
 if k==2: handbook()
 else:board(k)
 make(k)
