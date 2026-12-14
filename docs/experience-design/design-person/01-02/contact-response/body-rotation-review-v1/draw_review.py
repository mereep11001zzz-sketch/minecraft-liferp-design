
import rotate as r,whole as w,core as g,form as f
from sampler import draw
import numpy as np,json,sys,math
from PIL import Image,ImageDraw
N=np.array
def camera(deg,h=.17):
 a=np.radians(deg);return [np.cos(a),np.sin(a),h]
def render(z,W,H,deg,close=None):
 if close is None:
  c=[0,0,15.65]; scale=min(H/38,W/34);h=.16
  deck=g.box([-3.3,-4.1,-.16],[3.26,4.1,-.035])
  z=[(deck,(179,196,200),'floor')]+z
 else:
  c,scale=close;h=.25
 return draw(W,H,z,N(c),camera(deg,h),scale,[0,0,1.])
def txt(d,p,t,k=19):g.txt(d,p,t,k)
def summaryline(a):
 pairs=a['pairs']
 if not pairs:return 'この範囲で干渉・離れなし'
 k,(v,at,_,_)=next(iter(pairs.items()));return ('食い込み' if k.startswith('hits') else '箱の離れ')+' '+f'{v:.2f}u'
def jp(n):
 names={'head':'頭','neck':'首','chest':'胸郭','abdomen':'胴','pelvis':'腰','breast_L':'胸左','breast_R':'胸右'}
 if n in names:return names[n]
 if n.startswith(('upper','lower','thigh','shin','foot')):
  return (('右' if n.endswith('R') else '左')+{'upper':'上腕','lower':'前腕','thigh':'太もも','shin':'すね','foot':'足'}[n[:-1]])
 if n.endswith('palm'):return ('右' if n[0]=='R' else '左')+'掌'
 return n
datasets={s:json.load(open('rotation-'+s+'.json')) for s in 'FM'}
def ratio():
 I=Image.new('RGB',(1102,1009),'#f8fafc');d=ImageDraw.Draw(I)
 txt(d,(20,10),'LifeRP｜採用素体を同じ縮尺で全周確認',30)
 txt(d,(22,52),'ここはカメラだけ回す。体は同じTポーズのまま。',19)
 for i,s in enumerate('FM'):
  y=89+458*i;z=r.standard(s);a=datasets[s]['ratios']; sex='女性' if s=='F' else '男性'
  txt(d,(22,y),sex+'素体',22)
  for j,(deg,name) in enumerate([(0,'正面'),(45,'斜め'),(90,'横'),(180,'後ろ')]):
   x=21+266*j;txt(d,(x+5,y+38),name,17)
   I.paste(render(z,259,286,deg),(x,y+65))
  txt(d,(22,y+360),f"全高 {a['height']:.2f}u／{a['heads']:.2f}頭身　胸郭・胴・腰の幅 {' / '.join(str(round(v,2)) for v in a['torso_width'])}u",18)
  q=a['arm'];p=a['leg']
  txt(d,(22,y+394),f'支点間：上腕 {q[0]:.2f}u・前腕 {q[1]:.2f}u　太もも {p[0]:.2f}u・すね {p[1]:.2f}u',18)
 I.quantize(colors=128).save('LifeRP-body-proportions.png',optimize=True)
def failboard(s):
 a=datasets[s]['tests'];ids=['neck','twist','bow','side','frontarm','sidearm','elbow','hip','hipside','turn','combo']
 I=Image.new('RGB',(1028,1113),'#f8fafc');d=ImageDraw.Draw(I);sex='女性' if s=='F' else '男性'
 txt(d,(16,8),sex+'素体｜体を実際に回す関節チェック',30)
 txt(d,(18,49),'回転途中も検査。橙は最初に見る部位。角度は今回の試作値。',18)
 for j,k in enumerate(ids):
  x=16+252*(j%4);y=86+330*(j//4);a0=a[k]
  pair=next(iter(a0['pairs'].items()),None)
  v=pair[1][1] if pair else (1. if k not in r.two else .88)
  z=r.motion(s,k,v)
  if pair:
   n,m=pair[0].split(':')[1].split('/')
   z=[(q,(225,147,76) if p in (n,m) else col,p) for q,col,p in z]
  angle=35 if k in ['twist','elbow','turn','side','sidearm','hipside'] else 75
  txt(d,(x+2,y),r.labels[k],16)
  I.paste(render(z,244,225,angle),(x,y+28))
  txt(d,(x+3,y+260),summaryline(a0),15)
  if pair:
   n,m=pair[0].split(':')[1].split('/');txt(d,(x+3,y+285),jp(n)+'／'+jp(m),15)
  else:txt(d,(x+3,y+285),f"{a0['samples']}点を検査",15)
 I.quantize(colors=128).save(f'LifeRP-body-rotations-{s}.png',optimize=True)
def loop(s):
 sex='女性' if s=='F' else '男性'; frames=[];ds=[]
 seq=[('camera',v) for v in np.linspace(0,345,24)]
 for k in r.labels:
  vs=[0,.2,.4,.6,.8,1,.8,.6,.4,.2,0]
  if k in r.two:vs+=[-.20,-.42,-.65,-.85,-1,-.62,-.32,0]
  if k=='turn':vs=[0,.07,.14,.22,.30,.38,.46,.54,.62,.70,.78,.87,.94,1]
  seq += [(k,v) for v in vs]
 for k,v in seq:
  I=Image.new('RGB',(730,397),'#f8fafc');d=ImageDraw.Draw(I)
  if k=='camera':
   title='カメラだけ360°｜比率を見る';z=r.standard(s);a=float(v);note='体は固定。腕・脚・胴の比率は同じ。'
   for j,b in enumerate([a,a+90]):I.paste(render(z,349,304,b),(13+355*j,54))
  else:
   title=r.labels[k];z=r.motion(s,k,v);a=r.check(s,k,v);a0=datasets[s]['tests'][k]
   c=a[0] or a[1];note=summaryline(a0)
   if c:
    n,m,gm=max(c,key=lambda p:p[2]);z=[(a0,(226,146,73) if n0 in [n,m] else co,n0) for a0,co,n0 in z]
    note=('このコマ：食い込み' if a[0] else 'このコマ：離れ')+' ｜ '+jp(n)+'／'+jp(m)
   for j,b in enumerate([18,81]):I.paste(render(z,349,304,b),(13+355*j,54))
  txt(d,(15,8),sex+'｜'+title,26);txt(d,(16,367),note,16)
  frames.append(I);ds.append(165 if k!='camera' and abs(v-.999)<.002 else 90)
 frames[0].save(f'LifeRP-body-rotations-{s}.gif',save_all=True,append_images=frames[1:],duration=ds,loop=0,optimize=True)
if __name__=='__main__':
 s=sys.argv[1]
 if s=='F':ratio()
 failboard(s);loop(s)

