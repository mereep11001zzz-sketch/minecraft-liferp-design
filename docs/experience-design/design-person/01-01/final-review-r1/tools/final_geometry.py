"""Explicit v09 cube inputs; no clamp, fit, mesh, or undeclared correction.

Coordinates are u. A is the upper-inner south corner, measured in the chest's
unrotated saved coordinate frame. The chest's rigid pose is then applied.
"""
from pathlib import Path
import copy, hashlib, itertools, json, math
import numpy as np
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parents[1]
REPO=next(p for p in ROOT.parents if (p/'.git').exists())
STANDARD={'edge_u':2.8,'yaw_deg':8.,'pitch_deg':71.,
          'anchor_x_u':.2825615442989473,'top_clearance_u':.02,
          'front_inset_u':.03458244973642177}
EPS=1e-8
def load(p):return json.loads(Path(p).read_text())
def save(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def elems(m):return {e['name']:e for e in m['elements']}
def rot(e):return Rotation.from_euler('xyz',e.get('rotation',[0,0,0]),degrees=True).as_matrix()
def points(e):
 o=np.asarray(e['origin'],float);R=rot(e)
 if e.get('type')=='mesh':return np.asarray(list(e['vertices'].values()))@R.T+o
 return (np.asarray(list(itertools.product(*zip(e['from'],e['to']))))-o)@R.T+o
def geometry_fields(e):return {k:e.get(k) for k in ('type','from','to','origin','rotation','rescale','inflate','stretch')}
def chest_points(e,ch):return (points(e)-np.asarray(ch['origin']))@rot(ch)+ch['origin']
def local_vertices(S,sign):return np.asarray(list(itertools.product([0,sign*S],[-S,0],[-S,0])))

def apply_bust(model,edge_u=2.8,yaw_deg=8.,pitch_deg=71.,anchor_x_u=STANDARD['anchor_x_u'],
               top_clearance_u=.02,front_inset_u=STANDARD['front_inset_u']):
 inp={k:float(v) for k,v in locals().copy().items() if k!='model'}
 if not all(math.isfinite(v) for v in inp.values()):raise ValueError('Nonfinite explicit input')
 if edge_u<=0 or not 0<yaw_deg<30 or not 0<pitch_deg<90 or anchor_x_u<=0:
  raise ValueError('Positive cube size/anchor and yaw (0,30), pitch (0,90) required; no clamping')
 j=copy.deepcopy(model);e=elems(j);ch=e['chest'];Rc=rot(ch);oc=np.asarray(ch['origin'])
 A=np.asarray([anchor_x_u,ch['to'][1]-top_clearance_u,ch['from'][2]+front_inset_u])
 for side,sign in [('R',1),('L',-1)]:
  name='breast_'+side;ob=e[name];anchor=A*np.asarray([sign,1,1]);ow=(anchor-oc)@Rc.T+oc
  Rb=Rotation.from_euler('xyz',[-pitch_deg,-sign*yaw_deg,0],degrees=True).as_matrix()
  low=np.asarray([0,-edge_u,-edge_u] if sign==1 else [-edge_u,-edge_u,-edge_u])
  high=np.asarray([edge_u,0,0] if sign==1 else [0,0,0])
  ob.update(type='cube',origin=ow.tolist(),**{'from':(ow+low).tolist(),'to':(ow+high).tolist()},
            rotation=Rotation.from_matrix(Rc@Rb).as_euler('xyz',degrees=True).tolist(),
            inflate=0,stretch=[1,1,1],rescale=False,box_uv=False,autouv=0)
  # The new cube retains the original identifier and face mapping. UV packing
  # is a distinct, recorded stage and never changes geometry.
  ob.pop('vertices',None)
  if any('vertices' in f for f in ob['faces'].values()):
   ob['faces']={n:{'uv':[0,0,1,1],'texture':0} for n in ('north','east','south','west','up','down')}
 record={'inputs':inp,'right_anchor_in_chest_frame_u':A.tolist(),'implicit_correction':False,
         'geometry_changed_elements':['breast_R','breast_L'],'audit':audit_bust(j)}
 for name,ob in elems(model).items():
  if not name.startswith('breast_'):assert ob==elems(j)[name]
 return j,record

def clipped_front_points(v,front):
 """Intersection vertices of the oriented cube with z <= chest front."""
 result=[p for p in v if p[2]<=front+EPS]
 # product ordering changes exactly one binary bit along cube edges.
 for i in range(8):
  for bit in (1,2,4):
   k=i^bit
   if k<=i:continue
   a,b=v[i],v[k]
   if (a[2]-front)*(b[2]-front)<0:result.append(a+(b-a)*(front-a[2])/(b[2]-a[2]))
 return np.asarray(result)

def audit_bust(model):
 es=elems(model);ch=es['chest'];lo=np.asarray(ch['from']);hi=np.asarray(ch['to']);oc=np.asarray(ch['origin']);Rc=rot(ch)
 rows={}
 for side,sign in [('R',1),('L',-1)]:
  ob=es['breast_'+side]
  if ob.get('type','cube')!='cube':return {'pass':False,'failures':['mesh_is_not_a_cube']}
  dims=np.asarray(ob['to'])-ob['from'];v=chest_points(ob,ch)
  # Recover named faces from actual serialized box coordinates, independently
  # of the authoring input values.
  xy=list(itertools.product(*zip(ob['from'],ob['to'])))
  root=v[[i for i,p in enumerate(xy) if abs(p[2]-ob['to'][2])<EPS]]
  down=v[[i for i,p in enumerate(xy) if abs(p[1]-ob['from'][1])<EPS]]
  upedge=v[[i for i,p in enumerate(xy) if abs(p[1]-ob['to'][1])<EPS and abs(p[2]-ob['to'][2])<EPS]]
  downedge=v[[i for i,p in enumerate(xy) if abs(p[1]-ob['from'][1])<EPS and abs(p[2]-ob['from'][2])<EPS]]
  contained=lambda a:bool(np.all(a>=lo-EPS) and np.all(a<=hi+EPS))
  q=clipped_front_points(v,lo[2]);proj=float(lo[2]-v[:,2].min())
  exterior=q if proj>EPS else np.empty((0,3))
  extgap=float(np.min(sign*exterior[:,0])) if len(exterior) else None
  normal_local=(Rc.T@rot(ob))@np.array([0.,0.,-1.])
  checks={'is_true_cube':bool(np.ptp(dims)<EPS and dims.min()>0),
          'upper_design_edge_inside':contained(upedge),'lower_design_edge_inside':contained(downedge),
          'entire_root_inside':contained(root),'entire_down_face_inside':contained(down),
          'all_vertices_above_chest_bottom':bool(v[:,1].min()>lo[1]+EPS),
          'all_vertices_below_chest_top':bool(v[:,1].max()<=hi[1]+EPS),
          'no_rear_protrusion':bool(v[:,2].max()<=hi[2]+EPS),
          'central_corridor_visible':extgap is None or extgap>EPS,
          'forward_face_points_forward':bool(normal_local[2]<-EPS),
          'no_inflate_or_stretch':ob.get('inflate',0)==0 and ob.get('stretch',[1,1,1])==[1,1,1] and not ob.get('rescale',False)}
  rows[side]={'checks':checks,'pass':all(checks.values()),'edge_u':float(dims[0]),'projection_u':proj,
       'bottom_clearance_u':float(v[:,1].min()-lo[1]),'rear_clearance_u':float(hi[2]-v[:,2].max()),
       'root_min_margin_u':float(min((root-lo).min(),(hi-root).min())),
       'upper_edge_min_margin_u':float(min((upedge-lo).min(),(hi-upedge).min())),
       'lower_edge_min_margin_u':float(min((downedge-lo).min(),(hi-downedge).min())),
       'down_face_min_margin_u':float(min((down-lo).min(),(hi-down).min())),
       'exterior_half_gap_u':extgap,'forward_face_normal':normal_local.tolist(),
       'bounds_chest_frame_u':[v.min(0).tolist(),v.max(0).tolist()],
       'upper_edge_u':upedge.tolist(),'lower_edge_u':downedge.tolist(),'down_face_u':down.tolist(),
       'visible_prominence':bool(proj>EPS)}
 failures=[s+':'+k for s,r in rows.items() for k,ok in r['checks'].items() if not ok]
 return {'pass':not failures,'failures':failures,'sides':rows,'tolerance_u':EPS,
         'proof':'Root and down face corners inside the convex chest certify the complete faces and edges; exposed cube halves are separated by x=0. Pose collision checked separately.'}

def size_bounds(chest,*,pitch_deg=71,yaw_deg=8,anchor_x_u=STANDARD['anchor_x_u'],top_clearance_u=.02,front_inset_u=STANDARD['front_inset_u']):
 """Necessary named bounds, not an automatic fit. Full vertex audit required."""
 b,a=math.radians(pitch_deg),math.radians(yaw_deg)
 H=chest['to'][1]-chest['from'][1];D=chest['to'][2]-chest['from'][2];half=chest['to'][0]
 return {'height_edge_max_u':(H-top_clearance_u)/(math.sin(b)+math.cos(b)),
         'root_side_edge_max_u':(half-anchor_x_u)/math.cos(a),
         'rear_edge_max_u':(D-front_inset_u)/(math.sin(b)*math.cos(a)+math.sin(a)),
         'no_automatic_fit':True}
