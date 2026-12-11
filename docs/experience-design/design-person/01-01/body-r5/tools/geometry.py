"""Read-only geometry helpers for exact saved cube/mesh drawing and measurements."""
from pathlib import Path
import hashlib, itertools, json
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation

def read(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,obj):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def elems(model):return {e['name']:e for e in model['elements']}
def points(e):
    o=np.asarray(e.get('origin',[0,0,0]),float)
    R=Rotation.from_euler('xyz',e.get('rotation',[0,0,0]),degrees=True).as_matrix()
    if e.get('type')=='mesh':return np.asarray(list(e['vertices'].values()),float)@R.T+o
    v=np.array(list(itertools.product(*zip(e['from'],e['to']))),float)
    return (v-o)@R.T+o
def face_indices(e):
    if e.get('type')=='mesh':
        idx={k:i for i,k in enumerate(e['vertices'])}
        return [[idx[k] for k in f['vertices']] for f in e['faces'].values()]
    return [[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
def section(e,x=1.):
    p=points(e);hits=[]
    for face in face_indices(e):
        for i,j in zip(face,face[1:]+face[:1]):
            a,b=p[i],p[j];da,db=a[0]-x,b[0]-x
            if abs(da)<1e-9:hits.append(a[1:])
            if da*db<0:hits.append((a+(b-a)*(-da/(db-da)))[1:])
    if not hits:return []
    q=np.unique(np.asarray(hits).round(11),axis=0)
    if len(q)<3:return []
    return q[ConvexHull(q).vertices].tolist()
def breast_metrics(model):
    e=elems(model);ch=e['chest'];out={}
    for side in ['R','L']:
        ob=e['breast_'+side];p=points(ob);front=float(p[:,2].min())
        ridge=p[np.abs(p[:,2]-front)<1e-8];rec={'projection_u':float(ch['from'][2]-front),
            'rear_clearance_u':float(ch['to'][2]-p[:,2].max()),'frontmost_vertices':ridge.tolist(),
            'world_bbox_u':[p.min(0).tolist(),p.max(0).tolist()], 'element_type':ob.get('type','cube')}
        if len(ridge)==2:
            a,b=sorted(ridge,key=lambda v:abs(v[0]));rec['outward_edge_angle_degrees']=float(np.degrees(np.arctan2(b[1]-a[1],abs(b[0]-a[0]))))
        rec['volume_convex_hull_u3']=float(ConvexHull(p).volume)
        rec['surface_area_u2']=float(sum(np.linalg.norm(np.cross(p[f[i]]-p[f[0]],p[f[i+1]]-p[f[0]]))/2 for f in face_indices(ob) for i in range(1,len(f)-1)))
        out[side]=rec
    return out
