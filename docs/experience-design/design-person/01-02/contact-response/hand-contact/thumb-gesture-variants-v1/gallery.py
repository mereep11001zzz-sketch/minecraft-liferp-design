import moves as m,form as f,core as g
from sampler import draw
import numpy as np,json,sys
from PIL import Image,ImageDraw
N=np.array; s=sys.argv[1]
labels={'relax':'力を抜く','fist':'グー','pinch':'つまみの形','point':'指差し','up':'親指を立てる'}
data={k:json.load(open(s+'-'+k+'.json')) for k in labels}
def camera(z,w,h,v):
 cam=[.17,.52,1] if v==0 else [.09,.61,-1]
 c=[-1.76,0,-.37] if v==0 else [1.80,.29,-.83]
 return draw(w,h,z if v==0 else z[1:],N(c),cam,20 if v==0 else 36,[0,1,0])
def txt(d,p,t,k=19):g.txt(d,p,t,k)
def drawrow(im,k,x,x0,y0,w=410):
 z=m.geom(s,k,N(data[k]['p']),x)
 im.paste(camera(z,w,105,0),(x0,y0))
 im.paste(camera(z,w,207,1),(x0,y0+111))
def board():
 im=Image.new('RGB',(862,1100),'#f8fafc');d=ImageDraw.Draw(im)
 txt(d,(15,8),('女性' if s=='F' else '男性')+'素体｜大きくした親指で５つの動き',26)
 txt(d,(15,46),'掌・手首は同じ。橙色が親指。上段：全腕、下段：掌側。',17)
 keys=['open','relax','fist','pinch','point','up']
 for i,k in enumerate(keys):
  x=15+420*(i%2);y=77+331*(i//2)
  name=('パー（開始姿勢）' if k=='open' else labels[k])
  txt(d,(x,y),name,22)
  z=m.geom(s,'relax',N(data['relax']['p']),0) if k=='open' else m.geom(s,k,N(data[k]['p']),1)
  im.paste(camera(z,410,95,0),(x,y+30))
  im.paste(camera(z,410,179,1),(x,y+129))
 txt(d,(15,1075),'※つまみは姿勢の試作。小物の保持・Minecraft実機は未検証。',16)
 im.quantize(colors=96).save('LifeRP-hand-gestures-'+s+'.png',optimize=True)
def anim():
 frames=[];dur=[]
 for k in labels:
  seq=[0,.09,.19,.29,.39,.49,.59,.69,.79,.89,1,.89,.79,.69,.59,.49,.39,.29,.19,.09,0]
  for j,x in enumerate(seq):
   im=Image.new('RGB',(608,424),'#f8fafc');d=ImageDraw.Draw(im)
   txt(d,(15,9),('女性' if s=='F' else '男性')+'素体｜'+labels[k],26)
   drawrow(im,k,x,15,52,w=578)
   txt(d,(23,62),'肩〜手',15);txt(d,(23,174),'掌側',15)
   txt(d,(15,388),'同じ形の手で、開く → 動作 → 元に戻す',17)
   frames.append(im);dur.append(590 if j==10 else 220 if j in (0,20) else 72)
 frames[0].save('LifeRP-hand-gestures-'+s+'.gif',save_all=True,append_images=frames[1:],duration=dur,loop=0,optimize=True)
board();anim()
