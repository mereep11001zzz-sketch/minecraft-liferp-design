"""Create additive 01-01 hand and adult large contour candidates."""
from pathlib import Path
import json,sys,copy,csv,math
import numpy as np
from scipy.spatial.transform import Rotation
from concurrent.futures import ProcessPoolExecutor
O=Path(__file__).resolve().parent;D=O.parent;REPO=D.parents[3]
sys.path[:0]=[str(D/p) for p in ('bust-common-rules-r3/tools','final-review-r1/tools')]
import final_geometry as g, common_audit as ca, build_derivatives as bd, uv_audit as uv, solve_inputs as solve
import build_postures as pose
R=D/'bust-common-rules-r3'; Q=D/'adoption-repair-01-01'
SHORT=lambda p:str(p.relative_to(REPO))
def xform(e,v):
    return (np.asarray(v)-e['origin'])@g.rot(e).T+e['origin']
def local(e,v):
    return (np.asarray(v)-e['origin'])@g.rot(e)+e['origin']
def paired(m,name): return g.elems(m)[name]
def surface(e,axis,side):
    mid=(np.asarray(e['from'])+e['to'])/2; mid[axis]=e['from' if side==0 else 'to'][axis]
    return xform(e,mid)
def move(e,d):
    for k in ('from','to','origin'):e[k]=(np.asarray(e[k])+d).tolist()
def hand(source):
    m=copy.deepcopy(source); E=g.elems(m); records=[]
    for side in ('R','L'):
        a=E[f'arm_{side}_lower']; p=E[f'hand_{side}_palm']
        before_non=copy.deepcopy(p)
        pa=np.asarray(p['to'])-p['from']; fa=np.asarray(a['to'])-a['from']
        # Palm and forearm length axes are x and y, respectively. Closest endpoints
        # choose the wrist face even for mirrored and rotated static models.
        candidates=[(np.linalg.norm(surface(a,1,i)-surface(p,0,j)),i,j) for i in (0,1) for j in (0,1)]
        err,i,j=min(candidates)
        wrist=surface(a,1,i); delta=wrist-surface(p,0,j)
        change=g.rot(a).T@g.rot(p)
        if abs(abs(change[1,0])-1)>1e-7 or np.max(np.abs(np.abs(change)-np.round(np.abs(change))))>1e-7:
            raise ValueError(('WRIST_AXES_DIFFER',side,change.tolist()))
        if err>.06:raise ValueError(('WRIST_OFFSET',side,err))
        dims=np.abs(change[:,1:]).T@fa
        finger_names=[n for n in E if n.startswith('hand_'+side+'_') and n!=p['name']]
        assert len(finger_names)==5
        if max(abs(pa[1:]-dims))>1e-8:
            for n in [p['name'],*finger_names]:move(E[n],delta)
            mid=(np.asarray(p['from'])+p['to'])/2
            for k,sign in [('from',-1),('to',1)]:
                p[k][1:]=(mid[1:]+sign*dims/2).tolist()
        joint=np.linalg.norm(wrist-surface(p,0,j))
        measures=[]
        for name in finger_names:
            f=E[name]
            contact=pose.sat(pose.feature(p),pose.feature(f))
            measures.append(dict(name=name,sat=contact,origin_inside=bool(np.all(local(p,f['origin'])>=np.asarray(p['from'])-1e-7) and np.all(local(p,f['origin'])<=np.asarray(p['to'])+1e-7))))
        records.append(dict(side=side,old=pa[1:].tolist(),target=dims.tolist(),endpoint_error=float(joint),fingers=measures))
        assert joint<1e-7,(side,joint)
        assert abs(p['to'][0]-p['from'][0]-pa[0])<1e-7
        assert all(f['sat']['contact_or_overlap'] for f in measures),(side,measures)
    n,_=uv.add_changed_face_texture(m)
    return n,records

def serialized(src,m,label):
    p=O/'models'/f'{label}.bbmodel';p.parent.mkdir(exist_ok=True)
    m['name']='LifeRP 01-01 '+label;m['model_identifier']='liferp_0101_'+label.replace('-','_')
    g.save(p,m)
    v=uv.audit_model(p); assert v['pass'],(label,v['issues'])
    return dict(model=str(p.relative_to(O)),sha=g.sha(p),source=SHORT(src),source_sha=g.sha(src),uv_faces=v['face_count'])
def core(m):
    a=ca.audit_model(m,include_contacts=True)
    return dict(gate=bd.all_gates(a),geometry=a['geometry_gate'],root=a['proposed_broad_root_gate'],contact=a['contact_gate'],projections=[a['sides'][k]['projection_u'] for k in ('R','L')],settings=bd.extract_inputs(m))
def selection():
    regs=g.load(R/'data/current-inputs.json')['entries']
    cases=[(v['id'],REPO/v['model']) for v in regs if v.get('inputs') is not None]
    for label in ['standard-junction','pose-thin-large-position-alternative-braced','R2-M0258','R2-M0310','R2-M0313']:
        print('model-index',[(k,str(p.name)) for k,p in cases if k==label])
    return cases
def select_large(param):
    key,body,P,allow,pose_rows=param
    s=g.load(body); a=ca.audit_model(s,include_contacts=True)
    dims=a['chest_dimensions_u'];dims=[dims[0]/2,*dims[1:]]
    old=bd.extract_inputs(s)
    report=[]
    for target in P:
        for op in (8.0,None):
            sol=solve.solve(dims,target,old,op,prefer_broad=True)
            if not sol:
                report.append([target,op,'not_found']);continue
            trial=bd.apply_inputs(s,sol['inputs']);trial,_=bd.apply_uv(s,trial,False)
            ch=core(trial)
            if not ch['gate']:
                report.append([target,op,'standing_fail']);continue
            raw=[(ps,pose.replace_bust_in_pose(g.load(ps),trial)) for ps in pose_rows]
            if not all(core(x)['gate'] for _,x in raw):
                report.append([target,op,'pose_fail']);continue
            return key,body,trial,raw,report
    return key,body,None,[],report
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['hand','large']); args=parser.parse_args()
    regs=selection()
    if args.mode=='hand':
        srcpaths=[D/'roughs/b-m2-b-f2/v17/models'/f'LifeRP_B-F2_{x}_plain_v17.bbmodel' for x in ('open','relaxed_down')]
        srcpaths += [Q/v['model']['file'] for f in ('age.json','pose.json') for v in g.load(Q/f)]
        srcpaths += [p for k,p in regs if k in ('standard-junction','pose-thin-large-position-alternative-braced','R2-M0258')]
        rows=[]
        for s in dict.fromkeys(srcpaths):
            try:
                src=g.load(s); out,h=hand(src)
                rows.append(dict(**serialized(s,out,'hand-'+s.stem),hands=h))
            except Exception as e:
                rows.append(dict(source=SHORT(s),error=repr(e)))
                print('hand-fail',s.name,repr(e))
        g.save(O/'hand.json',rows)
    else:
        std=next(p for k,p in regs if k=='standard-junction')
        def paths(kind):
            return [p for k,p in regs if k.startswith('pose-'+kind+'-') and p.is_file() and 'diagnostics' not in p.parts]
        lean=paths('F-lean-cube-large')
        thin=paths('F-thorax-low-cube-large')
        thin += [p for k,p in regs if k=='pose-thin-large-position-alternative-braced']
        # Actual saved six posture shapes; the existing +2 deg braced candidate is a separate fixed source.
        a=[p for k,p in regs if k.startswith('pose-standard-junction-') and p.is_file() and 'diagnostics' not in p.parts]
        if not a:
            a=[p for k,p in regs if k.startswith('pose-registered-standard-junction-') and p.is_file() and 'diagnostics' not in p.parts]
        if not a:
            a=sorted((D/'final-review-r1/models/postures').glob('posture-F-standard-*.bbmodel')); a=[next(p for k,p in regs if k=='R2-M0258') if x.stem.endswith('-braced') else x for x in a]
        print('POSE SOURCES',len(a),len(lean),len(thin),flush=True)
        specs=[('adult-standard-large',std,[1.58,1.47,1.37],True,a),
               ('adult-lean-large',lean[0],[1.58,1.47,1.37],True,lean),
               ('adult-thorax-low-large',thin[0],[1.58,1.47,1.37],True,thin)]
        result=[]
        with ProcessPoolExecutor(max_workers=3) as pool:
            for k,src,model,variants,attempts in pool.map(select_large,specs):
                print(k,'found' if model else 'failed',attempts,flush=True)
                record=dict(id=k,attempts=attempts)
                if model is not None:
                    m,h=hand(model);record.update(**serialized(src,m,k),hands=h,geometry=core(m),poses=[])
                    for ps,x in variants:
                        p,h=hand(x)
                        record['poses'].append(dict(**serialized(ps,p,k+'-'+ps.stem),hands=h,geometry=core(p)))
                result.append(record)
        g.save(O/'large.json',result)
