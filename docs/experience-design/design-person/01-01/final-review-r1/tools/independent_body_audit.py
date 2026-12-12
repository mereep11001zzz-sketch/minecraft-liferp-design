#!/usr/bin/env python3
"""Read-back audit independent of the body/bust authoring functions.

No final_geometry, build_body, body_rules or UV-authoring import is used.
Euler reconstruction is written here as explicit Rz @ Ry @ Rx matrices.
Only the finite body-cases catalog is certified. No arbitrary-input or
dynamic-contact guarantee is inferred.
"""
from __future__ import annotations
import hashlib,itertools,json,math
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parents[1]
P01=HERE.parent
EPS=1e-8
BITS=list(itertools.product((0,1),repeat=3))
EDGES=[(i,j) for i,a in enumerate(BITS) for j,b in enumerate(BITS) if i<j and sum(x!=y for x,y in zip(a,b))==1]

def load(path):return json.loads(Path(path).read_text())
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def element_map(model):return {e['name']:e for e in model['elements']}
def rotation(element):
    ax,ay,az=[float(v)*math.pi/180 for v in element.get('rotation',[0,0,0])]
    cx,sx=math.cos(ax),math.sin(ax);cy,sy=math.cos(ay),math.sin(ay);cz,sz=math.cos(az),math.sin(az)
    X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
    Z=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Z@Y@X
def vertices(element):
    lo=np.asarray(element['from'],float);hi=np.asarray(element['to'],float);origin=np.asarray(element.get('origin',[0,0,0]),float)
    points=np.array([[lo[k] if bit[k]==0 else hi[k] for k in range(3)] for bit in BITS])
    return np.array([origin+rotation(element)@(point-origin) for point in points])
def to_chest(points,chest):
    origin=np.asarray(chest.get('origin',[0,0,0]),float)
    return np.array([origin+rotation(chest).T@(point-origin) for point in points])
def margin(points,chest):
    lo=np.asarray(chest['from']);hi=np.asarray(chest['to'])
    return float(min((points-lo).min(),(hi-points).min()))
def set_distance(a,b):
    d=np.linalg.norm(np.asarray(a)[:,None,:]-np.asarray(b)[None,:,:],axis=2)
    return float(max(d.min(axis=1).max(),d.min(axis=0).max()))
def clipped_in_front(points,z):
    selected=[p for p in points if p[2]<=z+EPS]
    for i,j in EDGES:
        p,q=points[i],points[j]
        if (p[2]-z)*(q[2]-z)<0:
            u=(z-p[2])/(q[2]-p[2]);selected.append(p+u*(q-p))
    return np.asarray(selected)

def ray_entry(element,origin,direction):
    O=np.asarray(element.get('origin',[0,0,0]),float);R=rotation(element)
    o=O+R.T@(origin-O);v=R.T@direction
    lo=np.asarray(element['from'],float);hi=np.asarray(element['to'],float)
    near=-float('inf');far=float('inf')
    for axis in range(3):
        if abs(v[axis])<1e-12:
            if o[axis]<lo[axis]-EPS or o[axis]>hi[axis]+EPS:return None
        else:
            t0=(lo[axis]-o[axis])/v[axis];t1=(hi[axis]-o[axis])/v[axis]
            near=max(near,min(t0,t1));far=min(far,max(t0,t1))
    if far<near-EPS or far<0:return None
    return max(0.,near)

def audit_chest(model,requested_edge=None):
    es=element_map(model);ch=es['chest'];lo=np.asarray(ch['from']);hi=np.asarray(ch['to']);rows={};errors=[]
    if model.get('groups'):errors.append('group_transforms_not_supported_by_this_audit')
    for side in ['R','L']:
        e=es['breast_'+side];d=np.asarray(e['to'],float)-e['from'];p=to_chest(vertices(e),ch)
        root=p[[i for i,b in enumerate(BITS) if b[2]==1]]
        down=p[[i for i,b in enumerate(BITS) if b[1]==0]]
        upper_edge=p[[i for i,b in enumerate(BITS) if b[1]==1 and b[2]==1]]
        lower_edge=p[[i for i,b in enumerate(BITS) if b[1]==0 and b[2]==0]]
        q=clipped_in_front(p,float(lo[2]));visible=bool(p[:,2].min()<lo[2]-EPS)
        checks={'type_cube':e.get('type','cube')=='cube','three_equal_positive_edges':bool(d.min()>0 and np.max(np.abs(d-d[0]))<EPS),
          'six_saved_faces':set(e['faces'])=={'north','south','east','west','up','down'},
          'no_shape_modifiers':e.get('inflate',0)==0 and e.get('stretch',[1,1,1])==[1,1,1] and not e.get('rescale',False),
          'upper_named_edge_contained':margin(upper_edge,ch)>=-EPS,
          'lower_named_edge_contained':margin(lower_edge,ch)>=-EPS,
          'entire_south_root_face_contained':margin(root,ch)>=-EPS,
          'entire_down_face_contained':margin(down,ch)>=-EPS,
          'all_vertices_above_chest_bottom':bool(p[:,1].min()-lo[1]>EPS),
          'all_vertices_below_chest_top':bool(hi[1]-p[:,1].max()>=-EPS),
          'no_rear_protrusion':bool(hi[2]-p[:,2].max()>=-EPS)}
        if requested_edge is not None:checks['requested_edge_matches_saved']=abs(float(d[0])-requested_edge)<EPS
        normal=rotation(ch).T@rotation(e)@np.array([0.,0.,-1.]);checks['front_face_points_forward']=bool(normal[2]<-EPS)
        rows[side]={'edge_lengths_u':d.tolist(),'pass':all(checks.values()),'checks':checks,
          'upper_edge_margin_u':margin(upper_edge,ch),'lower_edge_margin_u':margin(lower_edge,ch),
          'south_root_margin_u':margin(root,ch),'down_face_margin_u':margin(down,ch),
          'bottom_clearance_u':float(p[:,1].min()-lo[1]),'rear_clearance_u':float(hi[2]-p[:,2].max()),
          'projection_u':float(lo[2]-p[:,2].min()),'visible':visible,'front_normal_in_chest_frame':normal.tolist(),
          'vertices_in_chest_frame_u':p.tolist(),'exterior_vertices_in_chest_frame_u':q.tolist()}
        errors.extend(side+':'+name for name,ok in checks.items() if not ok)
    rp=np.asarray(rows['R']['vertices_in_chest_frame_u']);lp=np.asarray(rows['L']['vertices_in_chest_frame_u'])
    mirrored=rp.copy();mirrored[:,0]*=-1;mirror_error=set_distance(mirrored,lp)
    if mirror_error>EPS:errors.append('left_right_mirror_failure')
    qr=np.asarray(rows['R']['exterior_vertices_in_chest_frame_u']);ql=np.asarray(rows['L']['exterior_vertices_in_chest_frame_u'])
    visible=rows['R']['visible'] or rows['L']['visible'];gap=None;rays=[]
    if visible:
        xmin=float(qr[:,0].min());xmax=float(ql[:,0].max());gap=xmin-xmax
        if not xmin>EPS or not xmax<-EPS or not gap>EPS:errors.append('exposed_chest_cubes_close_central_corridor')
        y0=max(lo[1],qr[:,1].min(),ql[:,1].min());y1=min(hi[1],qr[:,1].max(),ql[:,1].max())
    else:
        y0,y1=lo[1],hi[1];xmin=min(.25,(hi[0]-lo[0])/8);xmax=-xmin
    # Nine finite rays through the actual central gap. The first real surface
    # of the complete saved model must be the chest, not either cube.
    for x in (xmax/2,0.,xmin/2):
        for t in (.25,.5,.75):
            y=float(y0+(y1-y0)*t);origin_local=np.array([x,y,lo[2]-100.]);oc=np.asarray(ch.get('origin',[0,0,0]),float)
            origin=oc+rotation(ch)@(origin_local-oc);direction=rotation(ch)@np.array([0.,0.,1.])
            hits=[(entry,e['name']) for e in model['elements'] if (entry:=ray_entry(e,origin,direction)) is not None]
            first=min(hits) if hits else None;ok=first is not None and first[1]=='chest'
            rays.append({'ray_x_chest_u':float(x),'ray_y_chest_u':y,'first_surface':first[1] if first else None,
                         'entry_distance_u':float(first[0]) if first else None,'pass':ok})
    if not all(x['pass'] for x in rays):errors.append('central_gap_rays_do_not_reach_chest_first')
    return {'pass':not errors,'errors':errors,'sides':rows,'mirror_max_vertex_error_u':mirror_error,
       'minimum_exposed_central_gap_u':gap,'central_chest_visibility_rays':rays,
       'convex_containment_note':'A complete planar face is contained when its four corners are inside the convex chest box.',
       'ray_scope':'Nine finite rays verify the selected central corridor; not a gameplay occlusion or animation certificate.'}

def unchanged_audit(case,model,source):
    a=element_map(source);b=element_map(model);errors=[];rows=[]
    if set(a)!=set(b):errors.append('element_name_set_changed')
    belly=case.get('group')=='belly';amount=float(case.get('parameters',{}).get('belly',0))
    for name in sorted(set(a)&set(b)):
        old,new=a[name],b[name]
        if name.startswith('breast_'):
            # Belly modifies abdomen and pelvis only, including no breast edit.
            if belly and old!=new:errors.append(name+':belly_changed_breast')
            continue
        if belly and name in ('abdomen','pelvis'):
            expected=-amount*(1.4 if name=='abdomen' else .35)
            observed=float(new['from'][2]-old['from'][2])
            checks={'explicit_front_delta':abs(observed-expected)<EPS,
              'from_x_y_unchanged':new['from'][:2]==old['from'][:2],
              'to_unchanged':new['to']==old['to'],
              'other_properties_unchanged':{k:v for k,v in new.items() if k not in ('from','faces')}=={k:v for k,v in old.items() if k not in ('from','faces')},
              'north_south_faces_unchanged':all(new['faces'][f]==old['faces'][f] for f in ['north','south']),
              'other_face_properties_unchanged':all({k:v for k,v in new['faces'][f].items() if k not in ('uv','texture')}=={k:v for k,v in old['faces'][f].items() if k not in ('uv','texture')} for f in ['east','west','up','down'])}
            rows.append({'element':name,'expected_front_delta_u':expected,'observed_front_delta_u':observed,'checks':checks,'pass':all(checks.values())})
            errors.extend(name+':'+k for k,v in checks.items() if not v)
        elif old!=new:errors.append(name+':nonbreast_element_changed')
    return {'pass':not errors,'errors':errors,'belly_deltas':rows,'scope':'Full element JSON equality, except the declared abdomen/pelvis front delta and corresponding side/depth UV updates for belly cases.'}

def frozen_standard_audit(cases):
    rows=[];byid={c['id']:c for c in cases}
    v09=P01/'bust-cube-study/v09/models/D-standard-lower-edge-fix.bbmodel';vj=load(v09);ve=element_map(vj)
    for sex,version in [('M','v16'),('F','v17')]:
        case=byid[sex+'-standard']
        for pose,saved_pose in [('measurement','relaxed_down'),('T','open')]:
            p=P01/f'roughs/b-m2-b-f2/{version}/models/LifeRP_B-{sex}2_{saved_pose}_plain_{version}.bbmodel'
            m=load(HERE/case['models'][pose]);frozen=load(p);a=element_map(frozen);b=element_map(m)
            unchanged=[n for n in a if sex=='M' or not n.startswith('breast_')]
            ok=set(a)==set(b) and all(a[n]==b[n] for n in unchanged)
            row={'case_id':case['id'],'pose':pose,'frozen_path':str(p.relative_to(P01.parent.parent.parent.parent)),
                 'frozen_sha256':digest(p),'all_required_original_elements_exactly_equal':ok,'pass':ok}
            if sex=='F':
                distances={s:set_distance(vertices(b['breast_'+s]),vertices(ve['breast_'+s])) for s in ['R','L']}
                field_errors={s:max(float(np.max(np.abs(np.asarray(b['breast_'+s][k])-ve['breast_'+s][k]))) for k in ['from','to','origin','rotation']) for s in ['R','L']}
                row.update(v09_model_path=str(v09.relative_to(HERE.parent)),v09_sha256=digest(v09),
                           v09_world_vertex_max_error_u=distances,v09_geometry_field_max_abs_error=field_errors)
                row['pass']=row['pass'] and all(x<EPS for x in distances.values()) and all(x<EPS for x in field_errors.values())
            rows.append(row)
    return {'pass':all(r['pass'] for r in rows),'rows':rows}

def main():
    catalog=HERE/'data/body-cases.json';j=load(catalog);cases=j['cases'];before={};records=[];failures=[]
    for case in cases:
        for pose,modelpath in case['models'].items():
            p=(HERE/modelpath).resolve();sr=case['sources'][pose];sp=(HERE/sr['path']).resolve()
            for q in [p,sp]:before[str(q)]=digest(q)
            model=load(p);source=load(sp)
            file_ok=digest(p)==case['model_files'][pose]['sha256'] and digest(sp)==sr['sha256']
            u=unchanged_audit(case,model,source);record={'case_id':case['id'],'sex':case['sex'],'pose':pose,
              'model_path':modelpath,'model_sha256':digest(p),'source_path':sr['path'],'source_sha256':digest(sp),
              'manifest_hashes_match':file_ok,'non_bust_preservation':u,'pass':file_ok and u['pass']}
            if case['sex']=='F':
                requested=case.get('bust_inputs',{}).get('edge_u')
                c=audit_chest(model,requested);record['chest']=c;record['pass']=record['pass'] and c['pass']
            if not record['pass']:failures.append({'case_id':case['id'],'pose':pose,'errors':u['errors']+record.get('chest',{}).get('errors',[])+([] if file_ok else ['manifest_hash_mismatch'])})
            records.append(record)
    frozen=frozen_standard_audit(cases)
    if not frozen['pass']:failures.append({'standard_identity_failed':True})
    unchanged=all(digest(p)==h for p,h in before.items())
    if not unchanged:failures.append({'source_file_changed_while_auditing':True})
    result={'edition':'P01-01-FINAL-REVIEW-R1','catalog_sha256':digest(catalog),'auditor_sha256':digest(__file__),
      'case_count':len(cases),'model_references_checked':len(records),'female_models_checked':sum(r['sex']=='F' for r in records),
      'all_pass':not failures,'failures':failures,'frozen_standard_identity':frozen,
      'all_source_and_output_files_unchanged':unchanged,'tolerance_u':EPS,
      'independence':'Does not import or call final_geometry.py, build_body.py, body_rules.py, or UV authoring. Euler matrices, 12 cube edges, containment, mirror matching and ray/box intersections are independently implemented.',
      'scope':'Only the finite saved body-cases catalog and explicit frozen standards. No entire continuous parameter-domain, motion, physical center-of-mass, or application-opening claim.',
      'records':records}
    out=HERE/'data/independent-body-audit.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'case_count':len(cases),'model_references':len(records),'all_pass':not failures,'failures':failures},ensure_ascii=False))
    return 0 if not failures else 1

if __name__=='__main__':raise SystemExit(main())
