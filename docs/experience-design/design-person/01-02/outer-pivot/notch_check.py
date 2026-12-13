"""01-02: compare existing pivot and outer-edge pivot using exact adopted cubes."""
from pathlib import Path
import numpy as np
import json,itertools,hashlib
from scipy.spatial.transform import Rotation
from scipy.spatial import ConvexHull
from PIL import Image,ImageDraw,ImageFont
import fitz
R=Path(__file__).resolve().parent
ART=('arm_R','arm_L','leg_R','leg_L')
AX={'arm_R':[0,1,0],'arm_L':[0,-1,0],'leg_R':[-1,0,0],'leg_L':[-1,0,0]}
def box(b):
 a=np.array(list(itertools.product(*zip(b['from'],b['to']))),float)
 p=np.asarray(b['origin']);r=Rotation.from_euler('xyz',b.get('rotation',[0,0,0]),degrees=True).as_matrix()
 return (a-p)@r.T+p,r
def sat(a,ra,b,rb):
 q=np.vstack((ra.T,rb.T,np.cross(ra.T[:,None,:],rb.T[None,:,:]).reshape(-1,3)))
 n=np.linalg.norm(q,axis=1);q=q[n>1e-10]/n[n>1e-10,None]
 x,y=a@q.T,b@q.T
 return float(np.min(np.minimum(x.max(0),y.max(0))-np.maximum(x.min(0),y.min(0))))
def turn(b,rb,p,v,t):
 m=Rotation.from_rotvec(v*np.deg2rad(t)).as_matrix()
 return (b-p)@m.T+p,m@rb
def clip_edge(a):
 out=[]
 for p,q in zip(a,np.roll(a,-1,axis=0)):
  if p[0]<=0:out.append(p)
  if p[0]*q[0]<0:out.append(p+(q-p)*(-p[0])/(q[0]-p[0]))
 return out
def polygon(a):
 return a[ConvexHull(a).vertices]
rows=[];tiles={}
for sex in ('M','F'):
 src=R/f'{sex}.bbmodel';m=json.loads(src.read_text());es={e['name']:e for e in m['elements']}
 for limb in ART:
  limbtype=limb.split('_')[0]
  ua,ub=('upper','lower') if limbtype=='arm' else ('thigh','shin')
  e0,e1=es[limb+'_'+ua],es[limb+'_'+ub]
  a,ra=box(e0);b,rb=box(e1);p=np.asarray(e1['origin']);axis=np.asarray(AX[limb],float)
  u=b.mean(0)-p;u/=np.linalg.norm(u);v=-np.cross(axis,u)
  assert abs(axis@u)<1e-8 and abs(np.linalg.norm(v)-1)<1e-8
  plane=np.stack([u,v],axis=1)
  ap=(a-p)@plane; bp=(b-p)@plane
  # Outer lip on the seam of each cuboid, with the seam at u=0.
  assert abs(ap[:,0].max())<1e-8 and abs(bp[:,0].min())<1e-8
  ha,hb=ap[:,1].max(),bp[:,1].max(); assert ha>=hb-1e-8
  source_lip=p+hb*v;body_lip=np.array([0,ha])
  neutral_delta=abs(ha-hb)
  rec=dict(source=src.name,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),sex=sex,joint=limb,
    original_pivot_u=p.tolist(),outer_pivot_u=source_lip.tolist(),center_to_outer_pivot_u=float(hb),source_thickness_step_u=float(neutral_delta),
    original_and_outer={},note='Only one hinge axis. No added block, shape change, or production rig. Exterior notch is the open wedge between outer lips, not full-body occlusion.')
  for name,pp in [('center',p),('outer',source_lip)]:
   samples=[]
   for t in np.arange(0,90.0001,.25):
    bv,bm=turn(b,rb,pp,axis,t); pmat=Rotation.from_rotvec(axis*np.deg2rad(t)).as_matrix()
    lip=(pp+pmat@(source_lip-pp)-p)@plane
    bproj=polygon((bv-p)@plane)
    prox=clip_edge(bproj)
    crossing=max(0.,float(max(x[1] for x in prox)-ha)) if len(prox) else 0.
    x=abs(float(lip[0])) # baseline wedge width at the moving lip
    y=abs(float(lip[1]-ha))
    sample=[float(t),round(sat(a,ra,bv,bm),10),round(x,10),round(y,10),round(crossing,10)]
    samples.append(sample)
    if sex=='F' and limb.endswith('_R') and t in (45,90):tiles[(limb,name,int(t))]=(polygon(ap),bproj,((pp-p)@plane),lip,body_lip)
   rest=turn(b,rb,pp,axis,0)[0];shift=pp+Rotation.from_rotvec(axis*np.pi/2).as_matrix()@(p-pp)-p
   rec['original_and_outer'][name]=dict(neutral_vertex_delta_u=float(abs(rest-b).max()),bend_endpoint_offset_90_u=float(np.linalg.norm(shift)), samples=samples)
  rows.append(rec)
out=dict(scope='8 joints, 0–90 degrees, 0.25 degree samples; two-box SAT plus external lip position and proximal outer-face crossing only.',
         columns=['angle_deg','signed_minimum_box_projection_overlap_u','outer_lip_horizontal_wedge_u','outer_lip_vertical_delta_u','child_crosses_proximal_outer_baseline_u'],joints=rows)
(R/'notch-audit.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
for r in rows:
 print(r['sex'],r['joint'],'outer pivot offset',r['center_to_outer_pivot_u'],'step',r['source_thickness_step_u'])
 for k,v in r['original_and_outer'].items():
  s=np.asarray(v['samples'])
  print(k,'separated',np.sum(s[:,1]<-1e-8),'wedge max',round(max(s[:,2]),6),'outer crossing',round(max(s[:,4]),6),'SAT@90',s[-1,1])
# Draw each outline from projected cuboid vertices (orthographic).
W,H=1600,1200;im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
font=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',s)
ink='#153044'; muted='#496575'; green='#006e66'; red='#ac4638'
def tx(x,y,msg,n=24,c=ink):d.text((x,y),msg,font=font(n),fill=c)
d.rectangle((0,0,W,12),fill=green)
tx(50,39,'LifeRP  /  01-02　関節の外側の空き',25,green)
tx(50,89,'支点を外側に寄せると、切り欠きはどう変わる？',44)
tx(50,163,'女性素体の右側。形と箱の数は同じ。上腕・太ももを横向きにそろえた回転面。',25,muted)
tx(207,238,'現在の支点',31,red)
tx(910,238,'外側の角を支点にした案',31,green)
def render(cx,cy,scale,g,show):
 a,b,p,lip,top=g
 def map_pt(x):return (cx+x[0]*scale,cy-x[1]*scale)
 for poly,fill,edge in [(a,'#a7b9ce','#466983'),(b,'#79c7b8','#357e75')]:
  ps=list(map(map_pt,poly));d.polygon(ps,fill=fill);d.line(ps+[ps[0]],fill=edge,width=3,joint='curve')
 if show:
  orig=np.array([0,0])
  h=list(map(map_pt,(orig,lip,top)))
  d.polygon(h,fill='#f7c49f');d.line(h+[h[0]],fill=red,width=2)
 px,py=map_pt(p);d.ellipse((px-6,py-6,px+6,py+6),fill='white',outline=ink,width=2)
 if not show:
  t=map_pt(top);d.line([(t[0],t[1]),(px,py)],fill=green,width=4)
for i,(limb,label) in enumerate([('arm_R','右肘'),('leg_R','右膝')]):
  y=302+i*330;tx(48,y+90,label,32)
  for j,(name,a) in enumerate([('center',45),('center',90),('outer',45),('outer',90)]):
   x=205+340*j+(19 if j>=2 else 0);d.rounded_rectangle((x,y,x+312,y+265),radius=13,fill='#eef4f6')
   tx(x+13,y+11,f'{a}°',25,red if name=='center' else green)
   render(x+167,y+111,28 if limb=='arm_R' else 20,tiles[(limb,name,a)],name=='center')
   tx(x+14,y+226,'外側に切り欠き' if name=='center' else '外側のつなぎ目は固定',20,red if name=='center' else green)
tx(51,945,'オレンジ＝白丸で示された切り欠き　／　白丸＝回転の支点',23,muted)
tx(51,1012,'試験結果：0〜90°では外側の切り欠きが開かない。元の幅の差による小さな段差は残る。',25,green)
tx(51,1069,'曲げた後の手足の位置は変わる。胴など他部位との干渉・深い曲げ・握りや接地は未検証。',23,muted)
img=R/'notch-comparison.png';im.save(img,optimize=True)
with fitz.open() as doc:
 pg=doc.new_page(width=842,height=632);pg.insert_image(pg.rect,filename=str(img));doc.save(R/'notch-review.pdf',deflate=True)
with fitz.open(R/'notch-review.pdf') as doc:
 assert len(doc)==1 and fitz.Pixmap(doc,doc[0].get_images()[0][0]).samples==fitz.Pixmap(str(img)).samples
