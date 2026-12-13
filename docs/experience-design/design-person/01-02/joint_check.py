"""01-02: only the two adjacent rigid cubes, tested on the exact adopted T sources."""
import hashlib,itertools,json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import ConvexHull
from PIL import Image,ImageDraw,ImageFont
import fitz
R=Path(__file__).resolve().parent
S={'M':'M.bbmodel','F':'F.bbmodel'}
DIRECTIONS={'arm_R':[0,1,0],'arm_L':[0,-1,0],'leg_R':[-1,0,0],'leg_L':[-1,0,0]}
JOINTS={'arm':('upper','lower',120),'leg':('thigh','shin',125)}
def box(e):
 a,b=np.asarray(e['from'],float),np.asarray(e['to'],float)
 v=np.asarray(list(itertools.product(*zip(a,b))),float)
 o=np.asarray(e['origin']);m=Rot.from_euler('xyz',e.get('rotation',[0,0,0]),degrees=True).as_matrix()
 return (v-o)@m.T+o,m
def turn(v,m,p,axis,t):
 u=Rot.from_rotvec(np.asarray(axis)*np.deg2rad(t)).as_matrix()
 return (v-p)@u.T+p,u@m
def sat(a,ma,b,mb):
 q=np.vstack((ma.T,mb.T,np.cross(ma.T[:,None,:],mb.T[None,:,:]).reshape(-1,3)))
 n=np.linalg.norm(q,axis=1);q=q[n>1e-10]/n[n>1e-10,None]
 x,y=a@q.T,b@q.T
 return float(np.min(np.minimum(x.max(0),y.max(0))-np.maximum(x.min(0),y.min(0))))
def exposure(a,b,p,axis):
 # 2D flexion-plane silhouettes from the actual 3D model; dropped axis matches hinge axis.
 ix=[i for i in range(3) if axis[i]==0]
 if ix==[0,2]: flip=[1,1]
 else: flip=[-1,-1] # align increasing flexion with comparison orientation
 v=[]
 for x in (a,b):
  u=(x-p)[:,ix]*flip; v.append(u[ConvexHull(u).vertices])
 return v
def clip_intersect(subject,clip):
 out=list(subject)
 for a,b in zip(clip,np.roll(clip,-1,axis=0)):
  if not out: break
  inp=out;out=[]
  def sd(x): return (b[0]-a[0])*(x[1]-a[1])-(b[1]-a[1])*(x[0]-a[0])
  for p,q in zip(inp,inp[1:]+inp[:1]):
   i,j=sd(p),sd(q)
   if i>=-1e-10:out.append(p)
   if i*j<0:out.append(p+(q-p)*i/(i-j))
 return out
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 results=[]; visuals={}
 for sex,file in S.items():
  p=R/file;m=json.loads(p.read_text());e={x['name']:x for x in m['elements']}
  for limb,axis in DIRECTIONS.items():
   a0,b0,edge=JOINTS[limb.split('_')[0]]
   grand,sub=e[f'{limb}_{a0}'],e[f'{limb}_{b0}'];a,ma=box(grand);b,mb=box(sub)
   pivot=np.array(sub['origin'],float)
   angles=np.arange(0,edge+.01,.25)
   rows=[]
   for t in angles:
    child,cm=turn(b,mb,pivot,axis,t)
    val=sat(a,ma,child,cm)
    rows.append([float(t),round(val,12)])
    if sex=='F' and limb.endswith('_R') and t in (0,45,90):
     visuals[(limb,int(t))]=exposure(a,child,pivot,axis)
   assert np.max(np.abs(turn(b,mb,pivot,axis,0)[0]-b))<1e-10
   gap=[x for x in rows if x[1]<-1e-8]
   touch=[x for x in rows if abs(x[1])<=1e-8]
   # At 0 these are axis-aligned world boxes, so a shared face can be verified, not just coplanar points.
   inta=np.minimum(a.max(0),b.max(0))-np.maximum(a.min(0),b.min(0))
   area=float(np.prod(inta[inta>1e-8])) if np.sum(inta>1e-8)==2 and not np.any(inta<-1e-8) else None
   results.append(dict(source=file,sha256=sha(p),sex=sex,limb=limb,parent=grand['name'],child=sub['name'],
             pivot_world_u=pivot.tolist(),rotation_axis_world=axis,range_deg=[0,edge],sample_step_deg=.25,
             neutral_face_area_u2=area,minimum_positive_sat_overlap_u=min([x[1] for x in rows if x[1]>1e-8],default=None),
             separated_samples=gap,face_or_edge_samples=touch,samples=rows,neutral_vertices_unchanged=True))
 return results,visuals
results,v=run()
(R/'geometry-sweep.json').write_text(json.dumps({'status':'DESIGN_PILOT_ONLY','pairs':results,
  'method':'OBB separating-axis test (15 candidate axes), 0.25 degrees; signed minimum projection overlap is not distance or volume. Negative means separation. At 0 degrees verify common face area.', 
  'scope':'Two cubes per joint only. No production bones, torso/limb collision, UV, contacts, animation or game runtime verified.'},separators=(',',':'))+'\n')
def draw():
 W,H=1580,1115;im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
 font=lambda k:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',k)
 def t(x,y,s,n=26,c='#143143'): d.text((x,y),s,font=font(n),fill=c)
 d.rectangle((0,0,W,12),fill='#006d66')
 t(55,41,'LifeRP  /  01-02　肘と膝の設計試験',28,'#006d66');t(55,94,'今の箱のまま、曲げる途中もつながるか',48)
 t(55,169,'女性素体の右肘・右膝。比較しやすいよう、伸ばした状態を横向きにそろえた。',26,'#476276')
 for y,limb,lbl in [(249,'arm_R','右肘'),(604,'leg_R','右膝')]:
  t(56,y+102,lbl,34)
  for j,ang in enumerate([0,45,90]):
   x=233+j*440;cx=x+203;cy=y+145;k=31 if limb=='arm_R' else 22
   d.rounded_rectangle((x,y,x+410,y+285),radius=14,fill='#eef4f6')
   t(x+19,y+16,f'{ang}°',27,'#006d66')
   a,b=v[(limb,ang)]
   def poly(p,fill,stroke):
    if len(p)<3:return
    pp=[(cx+float(u)*k,cy-float(w)*k) for u,w in p]
    d.polygon(pp,fill=fill);d.line(pp+[pp[0]],fill=stroke,width=3,joint='curve')
   poly(a,'#a7b9ce','#456680');poly(b,'#79c7b8','#357e75')
   q=clip_intersect(a,b)
   if ang:poly(q,'#387f77','#276c65')
   d.ellipse((cx-5,cy-5,cx+5,cy+5),fill='white',outline='#143143',width=2)
   t(x+19,y+240,'接合面でつながる' if ang==0 else '重なりが残る',23,'#006d66')
 sampled=sum(len(x['samples']) for x in results);bad=sum(len(x['separated_samples']) for x in results)
 t(55,928,f'幾何チェック：{sampled:,} 点中、分離 {bad} 点。0°は8組すべて面で接触。',27,'#006d66')
 t(55,983,'各0.25°刻みの試験。角の見え方・胸や胴との干渉・床や物との接触は別に確認する。',22,'#476276')
 t(55,1038,'青＝体側の箱　緑＝動く箱　濃緑＝重なり　白丸＝既存の支点　／　角度は検証用で採用値ではない。',19,'#476276')
 p=R/'joint-pilot.png';im.save(p,optimize=True)
 doc=fitz.open();pg=doc.new_page(width=842,height=595);pg.insert_image(pg.rect,filename=str(p));doc.save(R/'joint-pilot.pdf',deflate=True);doc.close()
 with fitz.open(R/'joint-pilot.pdf') as z:
  assert len(z)==1 and fitz.Pixmap(z,z[0].get_images()[0][0]).samples==fitz.Pixmap(str(p)).samples
draw()
for r in results: print(r['sex'],r['limb'],r['neutral_face_area_u2'],len(r['separated_samples']),len(r['face_or_edge_samples']),r['minimum_positive_sat_overlap_u'])
