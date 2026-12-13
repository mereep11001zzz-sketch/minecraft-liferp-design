"""Vary only lower visible contour height of the adult large profile."""
from pathlib import Path
import itertools, math, sys, copy
import numpy as np
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation
from concurrent.futures import ProcessPoolExecutor
O=Path(__file__).resolve().parent;D=O.parent;REPO=D.parents[3];BASE=D/'adoption-final-candidates'
sys.path[:0]=[str(D/p) for p in ('bust-common-rules-r3/tools','final-review-r1/tools')]
import final_geometry as g, common_audit as ca, build_derivatives as bd, solve_inputs as sol, uv_audit as uv
import build_postures as pose
N=sol.UNIT_CORNERS
def horizontal(v,h):
    return ca.clipped_vertices(v[:,[0,2,1]],h,False)[:,[0,2,1]]
def solve(dim,P,old,target,limit):
    W,H,Z=dim; yaw=old['yaw_deg']; alpha=math.radians(yaw)
    def fn(x):
        s,theta,a,q=x
        d=s*math.cos(alpha)*math.cos(math.radians(theta))-P
        r=Rotation.from_euler('xyz',[-theta,-yaw,0],degrees=True).as_matrix()
        v=(N*s)@r.T+[a,-q,d]
        back=ca.clipped_vertices(v,0,True);front=ca.clipped_vertices(v,0,False)
        forbid=ca.clipped_vertices(v,limit,True)
        root=ca.plane_section(v,0)
        high=v.max(0);low=v.min(0)
        if len(root) and len(back) and len(front) and len(forbid):
            cons=[d-.001,q-.001,-high[1]-.001,Z-high[2]-.001,W-np.max(abs(back[:,0]))-.001,
                  np.min(forbid[:,1])+H-.002, np.min(front[:,0])-.045,
                  W+.14-high[0], np.ptp(root[:,0])-.75*W-.001,
                  np.ptp(root[:,1])-.60*H-.001,.30*H-(min(root[:,1])+H)-.001,.25*H+max(root[:,1])-.001]
        else:cons=[-10.0]*12
        height=-H-low[1]
        cons += [height-(target-.012),(target+.012)-height]
        return np.array(cons),dict(edge_u=s,yaw_deg=yaw,pitch_deg=theta,anchor_x_u=a,top_clearance_u=q,front_inset_u=d)
    def obj(x):
        s,theta,a,q=x
        return .2*((s-old['edge_u'])/.6)**2+.05*((theta-old['pitch_deg'])/12)**2+((a-old['anchor_x_u'])/.20)**2+.1*(q/.12)**2
    out=[]
    for s,t,a,q in [(old['edge_u'],old['pitch_deg'],old['anchor_x_u'],.01),(2.65,52,.25,.01),(2.9,56,.17,.01),(3.0,56,.12,.03),(2.8,50,.20,.09),(2.85,55,.22,.025),(3.05,27,.18,.015),(3.15,21,.10,.035),(2.95,24,.18,.2),(3.25,22,.19,.06),(2.45,18,.18,.64),(2.46,20,.18,.64)]:
        x=(s,t,a,q)
        r=minimize(obj,x,method='SLSQP',bounds=[(1.9,3.55),(28,72),(.04,.55),(.001,.80)],constraints=[{'type':'ineq','fun':lambda x:fn(x)[0]}],options={'maxiter':115,'ftol':1e-10})
        c,i=fn(r.x)
        if min(c)>=-1e-8:out.append((r.fun,i))
    return [i for _,i in sorted(out,key=lambda x:x[0])]
def inspect(m):
    x=ca.audit_model(m,include_contacts=True);e=g.elems(m);W,H,D=x['chest_dimensions_u'];r=ca.rotation(e['chest']);center=ca.world_vertices(e['chest']).mean(0); info=[]
    for k in ('R','L'):
        p=e['breast_'+k];v=(ca.world_vertices(p)-center)@r
        v[:,1]-=H/2;v[:,2]+=D/2
        ab=(ca.world_vertices(e['abdomen'])-center)@r; ab[:,2]+=D/2
        wall=float(min(ab[:,2])); lowest=float(-H-min(v[:,1]))
        below=horizontal(v,-H) if lowest>0 else np.empty((0,3))
        gap=float(wall-max(below[:,2])) if len(below) else None
        j=pose.sat(pose.feature(p),pose.feature(e['abdomen']))
        a=x['sides'][k]
        info.append(dict(projection_u=a['projection_u'],down_from_chest_bottom_u=lowest,below_part_in_front_of_abdomen_u=gap,
          backing_overflow_u=a['backing_overflow_u'],abdomen_separation_u=j['separation_u'],abdomen_interior_overlap=j['interior_overlap'],
          central_gap_half_u=a['exterior_half_gap_u'],edge_u=a['edge_u']))
    allowed_exceptions={'lower_design_edge_inside','entire_down_face_inside','all_vertices_above_chest_bottom','no_backing_bottom_breakthrough'}
    remaining=[n for n in x['geometry_gate']['failures'] if n.split(':')[-1] not in allowed_exceptions]
    valid=not remaining and x['proposed_broad_root_gate']['pass'] and x['contact_gate']['pass'] and all(
      not a['abdomen_interior_overlap'] and (a['below_part_in_front_of_abdomen_u'] is None or a['below_part_in_front_of_abdomen_u']>=.119) for a in info)
    return dict(pass_=bool(valid),sides=info,original_audit_failures=x['geometry_gate']['failures'],remaining_failures=remaining,broad_root=x['proposed_broad_root_gate']['pass'],arm_contact=x['contact_gate']['pass'])
def save(m,label,src,a):
    p=O/'models'/f'{label}.bbmodel';p.parent.mkdir(exist_ok=True)
    m=copy.deepcopy(m);m['name']='LifeRP 01-01 '+label;m['model_identifier']='liferp_0101_'+label.replace('-','_')
    g.save(p,m); u=uv.audit_model(p);assert u['pass'],u
    return dict(path=str(p.relative_to(O)),sha=g.sha(p),source=str(src.relative_to(REPO)),source_sha=g.sha(src),uv_pass=True,audit=a)
def batch(t):
    rec,case,nominal=t
    label=rec['id'].replace('-large','')+'-'+case
    source=BASE/rec['model']; m=g.load(source);a=ca.audit_model(m,False)
    dims=a['chest_dimensions_u'];dim=[dims[0]/2,*dims[1:]]
    P=a['sides']['R']['projection_u'];old=bd.extract_inputs(m)
    # B is a visible-front-only change. Try the longest of these explicit depths
    # first, but do not shrink projection, change yaw, or loosen a failed check.
    dependent=[BASE/p['model'] for p in rec['poses']]
    ch=g.elems(m)['chest']; ab=g.elems(m)['abdomen']; limit=max(-.045,min(.55,float(ab['from'][2]-ch['from'][2])-.12)) if nominal>0 else -.045
    targets=[nominal] if nominal<0 else [nominal,.40,.28,.18,.12,.08]
    for t0 in targets:
      for inp in solve(dim,P,old,t0,limit):
        candidate=bd.apply_inputs(m,inp);candidate,_=bd.apply_uv(m,candidate,False)
        audit=inspect(candidate)
        if not audit['pass_']:continue
        variants=[]
        for p in dependent:
            v=pose.replace_bust_in_pose(g.load(p),candidate); v_a=inspect(v)
            if not v_a['pass_']:break
            variants.append((p,v,v_a))
        if len(variants)!=len(dependent):continue
        out=dict(id=label,requested_lowest_relative_u=nominal,target_used_u=t0,settings=inp,
                 model=save(candidate,label,source,audit),poses=[
                     save(v,label+'-'+p.stem.removeprefix(rec['id']+'-'),p,a) for p,v,a in variants])
        print(label,t0,round(audit['sides'][0]['down_from_chest_bottom_u'],6),flush=True)
        return out
    print(label,'NO_RESULT',flush=True)
    return dict(id=label,status='NO_PASS_IN_SEARCH',requested_lowest_relative_u=nominal)
if __name__=='__main__':
    src=g.load(BASE/'large.json')
    inputs=[(rec,c,t) for rec in src for c,t in [('chest-bottom',-.03),('upper-torso',.55)]]
    with ProcessPoolExecutor(max_workers=6) as ex: out=list(ex.map(batch,inputs))
    g.save(O/'height-review.json',out)
