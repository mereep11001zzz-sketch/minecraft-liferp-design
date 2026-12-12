"""Exact planar sections of saved boxes. Diagnostic transparency, no retouching."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.font_manager import FontProperties
from scipy.spatial import ConvexHull
import numpy as np
from final_geometry import *

FONT=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':FONT.get_name(),'font.size':13,'axes.unicode_minus':False})
# Use explicit font properties for all text, including tick labels.
C={c['id']:c for c in load(ROOT/'data/cases.json')['cases']}
IDS=['F-cube-small','F-standard','F-cube-large'];NAMES=['小さめ S2.20 / 80°','標準 S2.80 / 71°','大きめ S2.60 / 60°']

def section(ob,axis,value):
 v=points(ob);keep=[i for i in range(3) if i!=axis];hits=[]
 for i in range(8):
  if abs(v[i,axis]-value)<1e-9:hits.append(v[i,keep])
  for bit in (1,2,4):
   j=i^bit
   if j<=i:continue
   a,b=v[i],v[j];da,db=a[axis]-value,b[axis]-value
   if da*db<0:hits.append((a+(b-a)*(-da/(db-da)))[keep])
 if len(hits)<3:return None
 p=np.unique(np.asarray(hits).round(10),axis=0)
 if len(p)<3:return None
 return p[ConvexHull(p).vertices]

def style(ax,xlab,ylab):
 ax.set_xlabel(xlab,fontproperties=FONT);ax.set_ylabel(ylab,fontproperties=FONT)
 ax.grid(color='#dbe4e6',lw=.55,zorder=0);ax.set_aspect('equal')
 for t in ax.get_xticklabels()+ax.get_yticklabels():t.set_fontproperties(FONT)
 for s in ax.spines.values():s.set_color('#8fa5ad')

def main():
 out=ROOT/'figures';out.mkdir(exist_ok=True)
 fig,axes=plt.subplots(2,3,figsize=(18,11),dpi=180)
 for ci,(cid,label) in enumerate(zip(IDS,NAMES)):
  es=elems(load(ROOT/C[cid]['models']['measurement']));q=audit_bust({'elements':list(es.values())})['sides']['R']
  for ri,x in enumerate([1.5,2.75]):
   ax=axes[ri,ci]
   for name,facecolor,edge in [('chest','#dce4e6','#7f969f'),('abdomen','#edf1f2','#aab7bc'),('pelvis','#f2f4f4','#b6c1c5'),('breast_R','#9edbd0','#087a6d')]:
    poly=section(es[name],0,x)
    if poly is not None:ax.add_patch(Polygon(poly[:,[1,0]],facecolor=facecolor,edgecolor=edge,linewidth=1.5,alpha=.72,zorder=2))
   chest=es['chest'];ax.axhline(chest['from'][1],color='#a84639',lw=1.1,ls='--')
   for key,col in [('upper_edge_u','#724fb1'),('lower_edge_u','#c35337')]:
    edge=np.asarray(q[key]);a,b=edge
    if min(a[0],b[0])-1e-8<=x<=max(a[0],b[0])+1e-8:
     p=a+(b-a)*(x-a[0])/(b[0]-a[0]);ax.scatter(p[2],p[1],s=35,c=col,zorder=5)
   exists=section(es['breast_R'],0,x) is not None
   ax.set_xlim(-3.4,1.9);ax.set_ylim(16.7,22.35)
   ax.set_title(label+f'\nX={x:.2f}u',fontproperties=FONT,fontsize=16)
   if not exists:ax.text(-3.1,19.6,'胸の断面なし (N/A)',fontproperties=FONT,fontsize=13,color='#9b4439')
   ax.text(-3.1,17.05,f"全頂点の下余白 {q['bottom_clearance_u']:.6f}u",fontproperties=FONT,fontsize=12,color='#1c4650')
   style(ax,'前 ← Z [u] → 後','Y [u]')
 fig.suptitle('保存原本の実断面 / 紫：上側の指定辺、赤：下側の指定辺、破線：胸郭底',fontproperties=FONT,fontsize=20,y=.99)
 fig.tight_layout(rect=[0,0,1,.96]);fig.savefig(out/'bust-sections.png',facecolor='white');plt.close(fig)
 fig,axes=plt.subplots(1,3,figsize=(18,7.6),dpi=180)
 for ax,cid,label in zip(axes,IDS,NAMES):
  es=elems(load(ROOT/C[cid]['models']['measurement']));q=audit_bust({'elements':list(es.values())})['sides']['R']
  for name,fc,ec in [('chest','#dce4e6','#7f969f'),('breast_R','#9edbd0','#087a6d'),('breast_L','#bedbe7','#30677d')]:
   poly=section(es[name],1,20.)
   if poly is not None:ax.add_patch(Polygon(poly,facecolor=fc,edgecolor=ec,linewidth=1.8,alpha=.72,zorder=2))
  ax.plot([0,0],[-3.25,-1.6],color='#c17e2c',lw=2,ls='--',zorder=5);ax.scatter([0],[-1.6],c='#c17e2c',s=55,zorder=6)
  ax.text(-3.6,1.9,f"露出部の左右間隔 {2*q['exterior_half_gap_u']:.5f}u",fontproperties=FONT,fontsize=13,color='#1c4650')
  ax.set_title(label+'\nY=20.00u / 左右 ±8°',fontproperties=FONT,fontsize=17)
  ax.set_xlim(-3.9,3.9);ax.set_ylim(2.3,-3.4);style(ax,'X [u]','前 ← Z [u] → 後')
 fig.suptitle('水平断面 / 中央の破線は外部から胸郭前面へ到達する視線',fontproperties=FONT,fontsize=20,y=.98)
 fig.tight_layout(rect=[0,0,1,.94]);fig.savefig(out/'bust-horizontal.png',facecolor='white');plt.close(fig)
 save(ROOT/'data/bust-section-figures.json',{'figures':[{'path':'figures/'+n,'sha256':sha(out/n)} for n in ['bust-sections.png','bust-horizontal.png']],
      'source_models':[{'case_id':i,'path':C[i]['models']['measurement'],'sha256':sha(ROOT/C[i]['models']['measurement'])} for i in IDS],
      'method':'edge-plane intersections of actual serialized oriented cubes; no authoring geometry reconstruction','diagnostic_internal_surfaces_visible':True})
 print('Exact section figures complete')
if __name__=='__main__':main()
