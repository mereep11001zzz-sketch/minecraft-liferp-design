from isolated import *
import sys,subprocess
out=json.load(open('joint-results.json'))
blue=(65,163,199);gray=(155,176,198);thumb=(220,168,93);coral=(231,114,61)
def camera(gp, k, kind, other=False):
 if gp==3:return ((.14,-.93,.52) if other else (.12,.62,-1.),[0,1,0])
 a={'yaw':(.98,-.40,.86),'pitch':(.13,-1,.12),'side':(.98,-.12,.18),'raise':(.26,-1,.18),'abduct':(.92,-.29,.12),'roll':(.74,-.62,.55),
   'flex':(.26,-1,.18),'wrist':(.26,-1,.34),'deviate':(.9,-.20,.45),'knee':(.16,-1,.13)}[kind]
 return ((.93,-.48,.40) if other and abs(a[1])>.55 else (.18,-1,.46) if other else a,up)
def short(result,lo,hi):
 def br(r):
  rs=[]
  for a,gs,hs in r:
   if gs or hs:rs.append((a,'隙間' if gs and not hs else '干渉' if hs and not gs else '隙間・干渉'))
  return rs[0] if rs else None
 neg=br(reversed([x for x in result if x[0]<0]));pos=br(x for x in result if x[0]>0)
 vals=[f'{a:+d}° {b}' for x in (neg,pos) if x for a,b in [x]]
 if not vals:return '今回の範囲では検出なし'
 return ' ／ '.join(vals)
def view(gp,s,j,angle,W,H,other=False,close=False):
 name,_,kind,_,_=GROUPS[gp][1][j]
 d,gap,hit=eval_(gp,s,j,angle)
 raw,p,ax,mov,*_=G[gp,s,j]
 mark={n for a,b,_ in gap+hit for n in (a,b)}
 boxes=[(a,coral if n in mark else (thumb if (n.startswith('T') or n.endswith('_thumb')) else blue) if n in mov else thumb if gp==3 and n.startswith('T') else gray,n) for n,a in d.items()]
 cam,vertical=camera(gp,name,kind,other)
 if gp==3:c=A([2,0,-.40]);scale=min(W/8.1,H/5.6)
 elif close:
  c=p;scale=min(W/14,H/12);boxes=[x for x in boxes if np.linalg.norm(x[0].mean(0)-c)<8]
 else:c=A([1,0,14.65]);scale=min(W/31,H/34)
 im=draw(W,H,boxes,c,cam,scale,vertical)
 n=w.unit(A(cam,float));u=w.unit(np.cross(vertical,n));u=-u if u[0]<0 else u;v=np.cross(n,u)
 if np.dot(v,vertical)<0:v=-v
 a=p-c;x=W/2+a@u*scale;y=H/2-a@v*scale
 dd=ImageDraw.Draw(im);r=4 if gp!=3 else 3;dd.ellipse((x-r,y-r,x+r,y+r),fill='#f9e187',outline='#3a4e60',width=1)
 return im
def pages(gp):
 title,cs=GROUPS[gp]
 for start in range(0,len(cs),3):
  rows=cs[start:start+3];W=1260;H=135+len(rows)*350+78
  im=Image.new('RGB',(W,H),'#f8fafc');d=ImageDraw.Draw(im)
  d.rectangle((0,0,W,103),fill='#18334c')
  tx(d,20,13,'LifeRP 01-02   関節単体の比較',32,'#ffffff')
  tx(d,22,62,f'{title}    {start+1}–{start+len(rows)}／{len(cs)}    |    水色＝動く部分    黄点＝支点    オレンジ＝検出箇所',19,'#cbe5f7')
  for ix,(name,label,kind,lo,hi) in enumerate(rows):
   j=start+ix;y=115+ix*350
   tx(d,20,y,label,22)
   for sex,base in [('F',20),('M',644)]:
    tx(d,base,y+32,'女性 B-F2' if sex=='F' else '男性 B-M2',17)
    for n,a in enumerate([lo,0,hi] if lo else [0,int(round(hi/2)),hi]):
     x=base+n*198
     im.paste(view(gp,sex,j,a,192,222),(x,y+57))
     tx(d,x+7,y+281,f'{a:+d}°' if a else '0° 基準姿勢',17)
    tx(d,base,y+309,short(out[f'{gp}-{sex}-{j}']['sweep'],lo,hi),17)
   d.line((20,y+344,1240,y+344),fill='#c5d5e0')
  tx(d,20,H-64,'角度は試験値。表示中の3コマだけでなく1°刻みで確認。基準より増えた食い込みと接合の隙間を検出。',17)
  tx(d,20,H-37,'足は空中での関節検証。床・体重・歩き方は評価対象外。各動作で支点より親側のパーツは固定。',17)
  im.save(f'01-02-joints-{gp+1}-{start//3+1}.png',optimize=True)
def video(gp):
 title,cs=GROUPS[gp]; W,H=960,540;fps=16
 ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(fps),'-i','-','-c:v','libx264','-crf','24','-pix_fmt','yuv420p','-movflags','+faststart',f'01-02-joints-{gp+1}.mp4'],stdin=subprocess.PIPE)
 for j,(_,label,kind,lo,hi) in enumerate(cs):
  seq=[]
  for a,b,num in [(0,lo,8),(lo,0,8),(0,hi,12),(hi,0,10)]:
   if a==b:continue
   seq.extend(round(a+(b-a)*(.5-.5*np.cos(np.pi*t))) for t in np.linspace(0,1,num))
  if not lo:seq=seq[:12]+[hi]*5+seq[12:]
  for angle in seq:
   im=Image.new('RGB',(W,H),'#f8fafc');d=ImageDraw.Draw(im)
   d.rectangle((0,0,W,83),fill='#18334c')
   tx(d,16,7,f'{j+1:02d}/{len(cs):02d}    {label}',28,'#ffffff')
   tx(d,17,48,f'回転 {angle:+d}°   ｜   水色：動く部分   黄点：支点   オレンジ：隙間・食い込み',19,'#d5ecfa')
   for s,x in [('F',16),('M',487)]:
    tx(d,x,90,('女性 B-F2' if s=='F' else '男性 B-M2')+'      全体  ／  別角度',19)
    im.paste(view(gp,s,j,angle,225,357),(x,123))
    im.paste(view(gp,s,j,angle,225,357,True,False if gp==3 else True),(x+228,123))
    _,gs,hs=eval_(gp,s,j,angle)
    status=('隙間' if gs else '')+('・' if gs and hs else '')+('食い込み' if hs else '') or 'このフレームでは検出なし'
    tx(d,x,490,status,19,'#ad4d28' if gs or hs else '#23405a')
   ff.stdin.write(im.tobytes())
 ff.stdin.close();assert ff.wait()==0
if __name__=='__main__':
 gp=int(sys.argv[1]);pages(gp)
 if len(sys.argv)<3:video(gp)
