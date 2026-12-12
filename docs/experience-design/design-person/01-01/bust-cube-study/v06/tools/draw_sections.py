#!/usr/bin/env python3
"""Planar sections of the saved, unmodified cuboid edges (not inferred shapes)."""
from pathlib import Path
import importlib.util, itertools, json, hashlib, math
import numpy as np
from scipy.spatial import ConvexHull
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
spec=importlib.util.spec_from_file_location('saved_geometry',HERE/'tools/verify_saved.py')
geom=importlib.util.module_from_spec(spec);spec.loader.exec_module(geom)
REG='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
COLORS={'chest':('#d6e8ed','#377d94'),'abdomen':('#e1e5e8','#81939b'),
 'breast_R':('#e8c99b','#a86a26'),'breast_L':('#f0dab8','#a86a26')}
RECORDS=[]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def font(n,b=False):return ImageFont.truetype(BOLD if b else REG,n)
def text(d,pos,s,n=22,color='#243640',bold=False):d.text(pos,str(s),font=font(n,bold),fill=color)

def section(e,axis,coordinate):
 lo,hi=np.array(e['from']),np.array(e['to']);o=np.array(e['origin']);r=geom.rotate(e.get('rotation',[0,0,0]))
 vv=(np.array(list(itertools.product(*zip(lo,hi))))-o)@r.T+o
 points=[]
 for i,a in enumerate(vv):
  if abs(a[axis]-coordinate)<1e-8:points.append(np.delete(a,axis))
  for j in range(i+1,8):
   if i^j not in [1,2,4]:continue
   b=vv[j];aa=a[axis]-coordinate;bb=b[axis]-coordinate
   if aa*bb<0:points.append(np.delete(a+(b-a)*(-aa)/(bb-aa),axis))
 if len(points)<3:return []
 pp=np.unique(np.round(points,11),axis=0)
 if len(pp)<3 or np.linalg.matrix_rank(pp-pp.mean(0))<2:return []
 return pp[ConvexHull(pp).vertices].tolist()

def panel(case,axis,coordinate,suffix,callout=None):
 m=json.loads((REPO/case['path']).read_text());es={e['name']:e for e in m['elements']}
 W,H=900,760;im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im)
 if axis==1:
  # Complete source X/Z bounds: +/-3.2, [-3.467,1.6].
  scale=100.;left=70;top=80
  xy=lambda x,z:(W/2+x*scale,top+(z+3.8)*scale)
  xlabel='水平断面 Y='+f'{coordinate:.3f}'+'u';note='上が前 (-Z)／1目盛 = 1u'
  for x in range(-4,5):
   a,b=xy(x,-3.8),xy(x,1.9);d.line([a,b],fill='#e6ecee',width=1);text(d,(a[0]-9,43),x,20,'#627780')
  for z in range(-3,2):
   a,b=xy(-3.8,z),xy(3.8,z);d.line([a,b],fill='#e6ecee',width=1);text(d,(5,a[1]-13),z,20,'#627780')
 else:
  scale=87.;xy=lambda y,z:(130+(2.0-z)*scale,88+(22.0-y)*scale)
  xlabel='側面断面 X='+f'{coordinate:.3f}'+'u';note='右が前 (-Z)／1目盛 = 1u'
  for y in range(16,23):
   a,b=xy(y,2),xy(y,-4);d.line([a,b],fill='#e6ecee',width=1);text(d,(85,a[1]-12),y,20,'#627780')
  for z in range(-3,3):
   a,b=xy(15.6,z),xy(22.0,z);d.line([a,b],fill='#e6ecee',width=1);text(d,(b[0]-9,48),z,20,'#627780')
 text(d,(28,7),xlabel,26,'#08717c',True)
 polygons={}
 for name in ['abdomen','chest','breast_L','breast_R']:
  poly=section(es[name],axis,coordinate);polygons[name]=poly
  if poly:
   pts=[xy(*q) for q in poly]
   assert all(0<=x<W and 45<=y<H-66 for x,y in pts),(case['id'],axis,name,pts)
   d.polygon(pts,fill=COLORS[name][0]);d.line(pts+[pts[0]],fill=COLORS[name][1],width=3)
 # Overlay support outlines so embedded geometry remains legible.
 for name in ['abdomen','chest']:
  if polygons[name]:
   pts=[xy(*q) for q in polygons[name]];d.line(pts+[pts[0]],fill=COLORS[name][1],width=4)
 if axis==1:
  # Show actual cube forward-axis directions at their saved centers.
  for name in ['breast_R','breast_L']:
   g=geom.geometry(es[name]);c=g['center'];n=g['r']@np.array([0.,0.,-1.]);v=n[[0,2]];v/=np.linalg.norm(v)
   p=np.array(xy(c[0],c[2]));q=np.array(xy(c[0]+.8*v[0],c[2]+.8*v[1]))
   d.line([tuple(p),tuple(q)],fill='#6a481d',width=5)
   vec=(q-p)/np.linalg.norm(q-p);cross=np.array([-vec[1],vec[0]])
   d.polygon([tuple(q),tuple(q-16*vec+7*cross),tuple(q-16*vec-7*cross)],fill='#6a481d')
 if callout:
  y=callout['y'];z1,z2=callout['z'];a,b=xy(y,z1),xy(y,z2)
  d.line([a,b],fill='#bb3f35',width=8)
  for q in [a,b]:d.ellipse([q[0]-7,q[1]-7,q[0]+7,q[1]+7],outline='#bb3f35',width=3)
  text(d,(60,H-125),callout['text'],22,'#a7342d',True)
 text(d,(28,H-66),note,22,'#4c636e')
 text(d,(28,H-34),'青：胸郭  灰：胴  黄：左右の立方体（埋没部も表示）',22,'#4c636e')
 out=HERE/'figures/sections'/f'{case["id"]}__{suffix}.png';out.parent.mkdir(parents=True,exist_ok=True);im.save(out,optimize=True)
 RECORDS.append({'id':case['id'],'axis':'XYZ'[axis],'coordinate_u':coordinate,'path':str(out.relative_to(HERE)),
  'polygons_u':polygons,'source_sha256':sha(REPO/case['path']),'image_sha256':sha(out),'callout':callout})
 return out

def main():
 cases=json.loads((HERE/'data/cases.json').read_text())['cases']
 reports={r['id']:r for r in json.loads((HERE/'data/independent-geometry.json').read_text())['cases']}
 for c in cases:
  panel(c,1,20.,'horizontal')
  panel(c,0,reports[c['id']]['sides']['breast_R']['world_center_u'][0],'side-section')
 # The maximum-gap section is separate from the center section.
 for ident in ['D-large','U-large']:
  c=next(c for c in cases if c['id']==ident);r=reports[ident]
  gap=r['sides']['breast_R']['anterior_root'];worst=max(gap['evaluations'],key=lambda x:x['air_gap_u'])
  x,y=worst['projection_coordinates_u'];z2=gap['support_face_u'];z1=worst['ray_interval_u'][1]
  panel(c,0,float(x),'gap-section',{'y':float(y),'z':[z1,z2],
   'text':f'赤線：胸郭前面までの空き {worst["air_gap_u"]:.6f}u'})
 (HERE/'data/section-records.json').write_text(json.dumps(RECORDS,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'section_figures':len(RECORDS)}))

if __name__=='__main__':main()
