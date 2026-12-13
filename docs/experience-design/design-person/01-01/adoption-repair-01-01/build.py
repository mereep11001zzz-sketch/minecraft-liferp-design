"""Build versioned review candidates, never change the source models."""
import copy, json, sys, hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
OUT=Path(__file__).resolve().parent
D=OUT.parent
REPO=D.parents[3]
sys.path[:0]=[str(D/p) for p in ('bust-common-rules-r3/tools','final-review-r1/tools')]
import final_geometry as g
import common_audit as ca
import solve_inputs as solver
import build_derivatives as bd
import build_postures as poses
import uv_audit as uv
import build_age as age
from concurrent.futures import ProcessPoolExecutor

def gates(m):
    z=ca.audit_model(m,include_contacts=True)
    return dict(geometry=z['geometry_gate'],root=z['proposed_broad_root_gate'],
                contact=z['contact_gate'],projection=z['sides']['R']['projection_u'],
                overflow={s:v['backing_overflow_u'] for s,v in z['sides'].items()})
def passed(a):
    return all(a[k]['pass'] is True for k in ('geometry','root','contact'))
def write(name,m,folder='models'):
    p=OUT/folder/(name+'.bbmodel')
    p.parent.mkdir(exist_ok=True)
    m=copy.deepcopy(m)
    m['name']='LifeRP 01-01 repair '+name
    m['model_identifier']='liferp_0101_repair_'+name.replace('-','_')
    g.save(p,m)
    q=uv.audit_model(p)
    if not q['pass']: raise ValueError((name,q['issues']))
    return dict(file=str(p.relative_to(OUT)),sha=g.sha(p),uv_pass=True)
def fixed_edge(dim,P,orig,alpha):
    S=orig['edge_u']; W,H,_=dim
    def metrics(x):
        return solver.measure_input_vector([S,*x], dim, P, alpha)
    def obj(x):
        c,i,m=metrics(x)
        return ((i['pitch_deg']-orig['pitch_deg'])/15)**2+((i['anchor_x_u']-orig['anchor_x_u'])/.25)**2+((i['yaw_deg']-orig['yaw_deg'])/8)**2+((m['return_height_above_bottom_over_chest_height']-.175)*2)**2
    bounds=[(25,89.5),(.05,W*.3),(solver.GEOMETRY_BUFFER_U,.8*H)]+([] if alpha is not None else [(.5,15)])
    for pitch,yaw in ((71,8),(78,4),(83,2),(60,8),(53,6)):
        x=[pitch,min(orig['anchor_x_u'],W*.09),.1]+([] if alpha is not None else [yaw])
        r=minimize(obj,x,method='SLSQP',bounds=bounds,constraints=[{'type':'ineq','fun':lambda x:metrics(x)[0]}],options={'maxiter':115,'ftol':1e-9})
        c,i,_=metrics(r.x)
        if min(c)>-1e-8:return i

def search(src,orig,P):
    ch=g.elems(src)['chest']; dims=np.asarray(ch['to'])-ch['from'];dim=[dims[0]/2,*dims[1:]]
    yaw=orig['yaw_deg']
    attempts=[]
    for label, f in [('same_edge_same_opening',lambda:fixed_edge(dim,P,orig,yaw)),
                    ('changed_edge_same_opening',lambda:(solver.solve(dim,P,orig,yaw) or {}).get('inputs')),
                    ('same_edge_changed_opening',lambda:fixed_edge(dim,P,orig,None)),
                    ('changed_edge_changed_opening',lambda:(solver.solve(dim,P,orig,None) or {}).get('inputs'))]:
        i=f()
        if not i:
            attempts.append([label,'not_found']);continue
        m=bd.apply_inputs(src,i);a=gates(m)
        if passed(a) and abs(a['projection']-P)<1e-7:
            return (m,i,a,label,attempts)
        attempts.append([label,a])
    return (None,None,None,None,attempts)

def run_age(row):
    yr=row['age']
    # Reproduce neutral T age-boundary probe; do not use 70 as a stand-in for 100.
    src,_=age.base.derive('F','open',yr,height=-1)
    for s in ('R','L'):
        e=g.elems(src);th,shin=e[f'leg_{s}_thigh'],e[f'leg_{s}_shin']
        margin=.04*age.base.age_values('F',yr)['limb']
        # Knee rule is verified separately below against the fixed source.
        w=max(age.base.size(th)[0],age.base.size(shin)[0]+2*margin)
        c=(th['from'][0]+th['to'][0])/2
        c=max(shin['to'][0]+margin-w/2,min(shin['from'][0]-margin+w/2,c))
        th['from'][0]=round(float(c-w/2),12);th['to'][0]=round(float(c+w/2),12)
    old=row['default_bust_inputs']; before,_=g.apply_bust(src,**old)
    assert abs(max(g.points(e)[:,1].max() for n,e in g.elems(src).items() if not n.startswith('breast_'))-row['actual_H_u'])<1e-8
    # The exact diagnosis uses the default R2 vector, not the 2.20u age examples.
    b=gates(before);P=b['projection']
    assert not b['geometry']['pass'] and (abs(P-(.581083 if yr==16 else .868137))<1e-6),b
    before,_=uv.add_changed_face_texture(before)
    before,_=uv.add_bust_texture(before)
    rec=dict(age=yr,input=old,before=b,diagnostic=write(f'age-{yr}-low-default',before,'diagnostics'))
    candidate,i,after,kind,attempts=search(before,old,P)
    rec.update(kind=kind,attempts=attempts)
    if candidate is not None:
        candidate,_=bd.apply_uv(before,candidate,False)
        rec.update(settings=i,after=after,model=write(f'age-{yr}-low-candidate',candidate))
    print('AGE',yr,kind,flush=True)
    return rec

def run_poses():
    rows=json.loads((D/'adoption-review-01-01/data/pose-gaps.json').read_text())
    out=[]
    for row in rows:
        if row['status']!='MATH_ONLY_NO_FILE':continue
        body,pose=[REPO/row[key] for key in ('body','source_pose')]
        for p,h in [(body,row['body_sha']),(pose,row['pose_sha'])]:assert g.sha(p)==h,p
        source=g.load(pose);m=poses.replace_bust_in_pose(source,g.load(body))
        assert all({k:v for k,v in x.items() if k!='faces'}=={k:v for k,v in g.elems(m)[n].items() if k!='faces'}
                   for n,x in g.elems(source).items() if not n.startswith('breast_'))
        proof=gates(m)
        assert passed(proof) and not proof['contact']['external_intersections'],proof
        out.append(dict(input=row['input'],posture=row['pose'],source_pose=row['source_pose'],source_body=row['body'],
                        result=proof,model=write(row['input']+'-'+row['pose'],m)))
    return out

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('step',choices=['age','pose']);args=p.parse_args()
    if args.step=='age':
        rows=g.load(D/'final-review-r2/data/age-boundary-audit.json')['anchors']
        with ProcessPoolExecutor(max_workers=4) as w: data=list(w.map(run_age,[r for r in rows if r['default_bust_pass'] is False]))
    else:data=run_poses()
    g.save(OUT/(args.step+'.json'),data)
