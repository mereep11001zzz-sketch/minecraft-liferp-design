from PIL import Image,ImageDraw
from sampler import draw
import compare as v
import gait as q
import whole as w
import numpy as np,json
N=np.array
I=Image.new('RGB',(988,677),'#f8fafc');d=ImageDraw.Draw(I)
w.g.txt(d,(17,8),'走り｜曲げが大きい場面の関節',26)
w.g.txt(d,(17,44),'男女別。左から膝・足首・肘。付け根が離れていないか横から見る。',17)
for r,s in enumerate("FM"):
 data=json.load(open(s+'-gait-audit.json'))['run']['new']; frames=data['frames']
 for j,(key,one,two,name) in enumerate([('knee','thigh','shin','膝'),('ankle','shin','foot','足首'),('elbow','upper','lower','肘')]):
  val,ind,side=max((abs(a[key+side]),i,side) for i,a in enumerate(frames) for side in "RL")
  z,ii,D,A,M=q.state(s,'run',ind/120,True)
  a0=one+side;a1=two+side;c=v.coord(D,a0,1)
  hh=[o for o in z if o[2] in (a0,a1)]
  if key=='elbow': hh.extend(o for o in z if o[2] in (side+'palm',side+'T0',side+'I0'))
  x=17+322*j;y=78+291*r
  w.g.txt(d,(x+3,y),(('女性' if s=='F' else '男性')+'｜'+name+'  '+str(round(val))+'°'),22)
  im=draw(310,227,hh,c,[.20,-1. if side=='R' else 1.,.17],28,[0,0,1])
  I.paste(im,(x,y+38))
  w.g.txt(d,(x+4,y+268),('直角からの差' if key=='ankle' else '箱の中心軸の曲がり')+'／修正案',15)
I.quantize(colors=96).save('LifeRP-gait-joints.png',optimize=True)
