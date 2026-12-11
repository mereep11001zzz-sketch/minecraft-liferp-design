#!/usr/bin/env python3
"""Independent read-back audit of the saved BODY-R5 cube/mesh originals.

This verifier does not import any authoring or rendering module.  It recomputes
the world geometry, closed surface, convexity, contact plane and SAT separation
from serialized Blockbench coordinates, and checks the fixed Git source bytes.
"""
from __future__ import annotations
import argparse, collections, hashlib, itertools, json, math, subprocess
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull, HalfspaceIntersection
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
REPO = next(p for p in ROOT.parents if (p/'.git').exists())
BASE_COMMIT = '495d2918afa94d94121449c887861a70cd4ad9da'
EPS = 2e-7
BREASTS = ('breast_R','breast_L')
ROOT_TOP_MARGIN_U = .20
EXPECTED_POSTURE_REJECTIONS = {
    'forward': {frozenset(('breast_R','arm_R_upper')),frozenset(('breast_L','arm_L_upper'))},
    'braced': {frozenset(('breast_R','arm_R_upper')),frozenset(('breast_L','arm_L_upper'))},
}

def read(p): return json.loads(Path(p).read_text())
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,j): Path(p).write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
def elements(j): return {e['name']:e for e in j['elements']}
def rot(e):
    a,b,c=np.radians(e.get('rotation',[0,0,0]))
    rx=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
    ry=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]])
    rz=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])
    return rz@ry@rx

def vertex_map(e):
    o=np.asarray(e.get('origin',[0,0,0]),float);R=rot(e)
    if e.get('type','cube')=='mesh':
        return {k:o+R@np.asarray(v,float) for k,v in e['vertices'].items()}
    ps=itertools.product(*zip(e['from'],e['to']))
    return {str(i):o+R@(np.asarray(p,float)-o) for i,p in enumerate(ps)}

def points(e): return np.asarray(list(vertex_map(e).values()))
def chest_frame(e,ch):
    o=np.asarray(ch['origin'],float);R=rot(ch)
    return {k:(v-o)@R+o for k,v in vertex_map(e).items()}

def canonical_mesh(e,ch):
    shift=np.array([(ch['from'][0]+ch['to'][0])/2,ch['from'][1],ch['from'][2]],float)
    return {k:(v-shift).tolist() for k,v in chest_frame(e,ch).items()}

def surface_audit(e,resolution):
    errors=[];vm=vertex_map(e);ps=np.asarray(list(vm.values()));hull=ConvexHull(ps)
    incidence=collections.Counter();directed=collections.Counter();vol=0.;area=0.;maxplane=0.;maxoutside=0.
    adjacency=collections.defaultdict(set);face_keys=set(e['faces']);used=set();uv_records=[]
    for fn,f in e['faces'].items():
        ids=f['vertices'];poly=np.asarray([vm[k] for k in ids]);used.update(ids)
        if len(ids)<3 or len(set(ids))!=len(ids):errors.append(fn+': invalid face vertices');continue
        n=np.cross(poly[1]-poly[0],poly[2]-poly[0]);ln=np.linalg.norm(n)
        if ln<1e-10:errors.append(fn+': degenerate face');continue
        normal=n/ln;plane=max(abs((poly-poly[0])@normal));maxplane=max(maxplane,float(plane))
        if plane>EPS:errors.append(fn+': nonplanar face')
        outside=float(max((ps-poly[0])@normal));maxoutside=max(maxoutside,outside)
        if outside>EPS:errors.append(fn+': outward plane excludes actual vertex; nonconvex/inward face')
        for i in range(1,len(poly)-1):
            area+=float(np.linalg.norm(np.cross(poly[i]-poly[0],poly[i+1]-poly[0]))/2)
            vol+=float(poly[0]@np.cross(poly[i],poly[i+1])/6)
        for a,b in zip(ids,ids[1:]+ids[:1]):
            incidence[tuple(sorted((a,b)))]+=1;directed[(a,b)]+=1
        if set(f['uv'])!=set(ids):errors.append(fn+': UV vertex mapping mismatch')
        uv=np.asarray([f['uv'][k] for k in ids],float)
        if np.max(abs(uv-np.round(uv)))>EPS:errors.append(fn+': fractional UV')
        if np.min(uv)<-EPS or np.max(uv[:,0])>resolution['width']+EPS or np.max(uv[:,1])>resolution['height']+EPS:
            errors.append(fn+': UV outside texture')
        uvarea=abs(float(np.sum(uv[:,0]*np.roll(uv[:,1],-1)-uv[:,1]*np.roll(uv[:,0],-1)))/2)
        if uvarea<EPS:errors.append(fn+': degenerate UV')
        uv_records.append({'face':fn,'area_pixels2':uvarea})
    for edge,n in incidence.items():
        if n!=2:errors.append('nonmanifold edge '+str(edge))
        a,b=edge
        if directed[(a,b)]!=1 or directed[(b,a)]!=1:errors.append('edge winding '+str(edge))
    if used!=set(vm):errors.append('unreferenced vertex')
    euler=len(vm)-len(incidence)+len(e['faces'])
    if euler!=2:errors.append('Euler characteristic is not 2')
    # Each connected closed consistently wound surface has an unambiguous sign.
    if vol<=EPS:errors.append('nonpositive oriented volume')
    if abs(vol-hull.volume)>max(EPS,hull.volume*1e-8):errors.append('actual mesh volume differs from convex hull')
    return {'errors':errors,'vertices':len(vm),'faces':len(e['faces']),'edges':len(incidence),
            'euler_characteristic':euler,'oriented_volume_u3':vol,'convex_hull_volume_u3':float(hull.volume),
            'surface_area_u2':area,'maximum_face_planarity_error_u':maxplane,
            'maximum_vertex_outside_oriented_face_u':maxoutside,'uv_faces':uv_records}

def unique_axes(axes):
    a=np.asarray(axes,float).reshape(-1,3);ln=np.linalg.norm(a,axis=1);a=a[ln>1e-9]/ln[ln>1e-9,None]
    for row in a:
        i=np.argmax(np.abs(row))
        if row[i]<0:row*=-1
    return np.unique(np.round(a,10),axis=0)

def convex_features(e):
    ps=points(e);h=ConvexHull(ps);edges=set()
    for tri in h.simplices:
        edges.update(tuple(sorted((int(a),int(b)))) for a,b in zip(tri,np.roll(tri,-1)))
    ed=unique_axes([ps[b]-ps[a] for a,b in edges])
    return ps,unique_axes(h.equations[:,:3]),ed

def sat(a,b):
    pa,na,ea=a;pb,nb,eb=b
    cross=np.cross(ea[:,None,:],eb[None,:,:]).reshape(-1,3)
    axes=unique_axes(np.vstack((na,nb,cross)))
    aa=pa@axes.T;bb=pb@axes.T
    amin,amax=aa.min(0),aa.max(0);bmin,bmax=bb.min(0),bb.max(0)
    gaps=np.maximum(bmin-amax,amin-bmax)
    sep=float(gaps.max())
    penetration=float(np.minimum(amax-bmin,bmax-amin).min())
    return {'separation_u':max(sep,0.),'minimum_separating_translation_u':max(penetration,0.),
            'interior_overlap':bool(sep < -EPS),'contact_or_overlap':bool(sep<=EPS),'tested_axes':len(axes)}

def overlap_evidence(a,b,chest):
    """Reconstruct the intersection from all actual convex supporting planes."""
    eq=np.vstack((ConvexHull(points(a)).equations,ConvexHull(points(b)).equations))
    solve=linprog([0,0,0,-1],A_ub=np.column_stack((eq[:,:3],np.ones(len(eq)))),
                  b_ub=-eq[:,3],bounds=[(None,None)]*3+[(0,None)],method='highs')
    if not solve.success or solve.x[3]<=1e-10:return {'intersection_reconstruction':'no positive interior found'}
    ps=HalfspaceIntersection(eq,solve.x[:3]).intersections
    h=ConvexHull(ps);ch=ConvexHull(points(chest))
    outside=ps@ch.equations[:,:3].T+ch.equations[:,3]
    return {'intersection_volume_u3':float(h.volume),'intersection_vertices_u':ps.tolist(),
            'maximum_intersection_vertex_outside_chest_u':max(0.,float(outside.max())),
            'entire_intersection_hidden_inside_chest':bool(outside.max()<=EPS)}

def breast_geometry_audit(model,parameters):
    es=elements(model);ch=es['chest'];lo=np.asarray(ch['from']);hi=np.asarray(ch['to']);cx=(lo[0]+hi[0])/2
    rows=[];errors=[];canons={};features={n:convex_features(e) for n,e in es.items()}
    for name in BREASTS:
        e=es[name];sr=surface_audit(e,model['resolution']);errors += [name+': '+x for x in sr['errors']]
        local=chest_frame(e,ch);ps=np.asarray(list(local.values()));rootkeys=['root00','root10','root11','root01']
        roots=np.asarray([local[k] for k in rootkeys]);rear=np.asarray([local[k.replace('root','rear')] for k in rootkeys])
        sign=1 if name=='breast_R' else -1
        x0,x1=(cx+.04,hi[0]) if sign==1 else (lo[0],cx-.04)
        root_top=hi[1]-ROOT_TOP_MARGIN_U
        expected=np.array([[x0,lo[1],lo[2]],[x1,lo[1],lo[2]],[x1,root_top,lo[2]],[x0,root_top,lo[2]]])
        root_error=float(np.abs(roots-expected).max())
        if root_error>EPS:errors.append(name+': root rectangle does not cover exact chest-side and bottom')
        embed=float((rear[:,2]-lo[2]).mean());rear_clear=float(hi[2]-ps[:,2].max())
        if np.max(np.abs(rear[:,2]-lo[2]-.08))>EPS:errors.append(name+': embedding differs from .08u')
        if rear_clear<.10-EPS:errors.append(name+': insufficient back clearance')
        if np.min(rear[:,0]-lo[0])<=EPS or np.min(hi[0]-rear[:,0])<=EPS or np.min(rear[:,1]-lo[1])<=EPS or np.min(hi[1]-rear[:,1])<=EPS:
            errors.append(name+': rear ring touches/protrudes chest outer planes')
        frontz=ps[:,2].min();front=[k for k,v in local.items() if abs(v[2]-frontz)<EPS]
        if set(front)!={'ridge0','ridge1'}:errors.append(name+': frontmost geometry is not only a two-vertex edge')
        edge_count=sum('ridge0' in f['vertices'] and 'ridge1' in f['vertices'] for f in e['faces'].values())
        if edge_count!=2:errors.append(name+': frontmost endpoints do not form a shared edge')
        ridge=local['ridge1']-local['ridge0'];angle=math.degrees(math.atan2(ridge[1],ridge[0]))*sign
        proj=float(lo[2]-frontz)
        if abs(proj-parameters['bust_projection_u'])>EPS:errors.append(name+': requested front protrusion differs')
        if abs(angle-parameters['bust_edge_degrees'])>EPS:errors.append(name+': requested frontal ridge angle differs')
        if abs(ridge[2])>EPS:errors.append(name+': ridge is not at constant anterior coordinate')
        ridge_mean_y=float((local['ridge0'][1]+local['ridge1'][1])/2)
        if abs(ridge_mean_y-(lo[1]+.65*(root_top-lo[1])))>EPS:
            errors.append(name+': ridge mean differs from .65 of the fixed root height')
        if ps[:,1].min()<lo[1]-EPS or ps[:,1].max()>hi[1]+EPS:errors.append(name+': mesh leaves root vertical span')
        canons[name]=canonical_mesh(e,ch)
        rows.append({'name':name,'root_maximum_error_u':root_error,'root_side_gap_u':0. if root_error<EPS else root_error,
                     'root_bottom_gap_u':float(roots[:,1].min()-lo[1]),'root_top_margin_u':float(hi[1]-roots[:,1].max()),
                     'root_rectangle_u':expected.tolist(),'ridge_mean_height_fraction':(ridge_mean_y-lo[1])/(root_top-lo[1]),
                     'embedding_u':embed,'rear_clearance_u':rear_clear,'frontmost_keys':front,
                     'front_projection_u':proj,'outward_edge_angle_degrees':angle,'surface':sr})
    # Check every new breast against actual convex parts, not their AABBs.
    overlaps=[];contacts=[]
    checked=set()
    for name in BREASTS:
        for other in es:
            pair=tuple(sorted((name,other)))
            if other in (name,'chest') or pair in checked:continue
            checked.add(pair);r=sat(features[name],features[other])
            if r['contact_or_overlap']:
                rec={'parts':list(pair),**r};contacts.append(rec)
                if r['interior_overlap']:
                    rec['exact_intersection']=overlap_evidence(es[name],es[other],ch)
                    overlaps.append(rec);errors.append('new mesh intersects '+name+'/'+other)
    return {'errors':errors,'breasts':rows,'contacts':contacts,'interior_overlaps':overlaps,'canonical':canons}

def unchanged_audit(model,source):
    e,s=elements(model),elements(source);errors=[]
    if set(e)!=set(s):errors.append('element set changed')
    for name in set(e)&set(s):
        if name not in BREASTS and e[name]!=s[name]:errors.append(name+': nonbreast element differs')
        if e[name]['uuid']!=s[name]['uuid']:errors.append(name+': UUID changed')
    for k in ('textures','outliner','groups','resolution'):
        if model.get(k)!=source.get(k):errors.append(k+': unrelated model data differs')
    return {'errors':errors,'unchanged_nonbreast_elements':sum(e.get(n)==s[n] for n in s if n not in BREASTS),
            'expected_unchanged_nonbreast_elements':len(s)-2,'unchanged_element_count':len(e)==len(s)}

def protected_files():
    raw=subprocess.check_output(['git','ls-tree','-r','-z',BASE_COMMIT],cwd=REPO)
    allowed={'README.md','docs/experience-design/progress.md','docs/experience-design/phase-01-person.md',
             'docs/experience-design/design-person/01-01/README.md'}
    rows=[];errors=[]
    for item in raw.split(b'\0'):
        if not item:continue
        meta,p=item.split(b'\t',1);mode,kind,want=meta.decode().split();path=p.decode()
        if path in allowed:continue
        fp=REPO/path
        if not fp.is_file():errors.append(path+': missing protected source');continue
        b=fp.read_bytes();actual=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
        if actual!=want:errors.append(path+': protected Git blob differs')
        rows.append({'path':path,'git_blob_sha1':actual,'expected_git_blob_sha1':want,'bytes':len(b),
                     'status':'PASS' if actual==want else 'FAIL'})
    return {'base_commit':BASE_COMMIT,'checked_files':len(rows),'errors':errors,'files':rows}

def skeleton_bust_fixed_audit():
    """Check the female representative comparison without its authoring code."""
    path=ROOT/'data/skeleton-cases.json'
    if not path.exists():return {'status':'NOT_AVAILABLE','errors':['skeleton cases missing']}
    cases=read(path)['cases'];prior=ROOT.parent/'body-r4'
    standard=next(c for c in read(prior/'data/cases.json')['cases'] if c['id']=='F-standard')
    rows=[];errors=[]
    for case in cases:
        if case['sex']!='F':continue
        for pose,raw in case['models'].items():
            model=read(ROOT/raw);es=elements(model);src=elements(read(prior/standard['models'][pose]));ch,sc=es['chest'],src['chest']
            shift=np.array([0,ch['to'][1]-sc['to'][1],ch['from'][2]-sc['from'][2]])
            maxerr=0.;part_rows=[]
            for name in BREASTS:
                e,s=es[name],src[name]
                for key in ('from','to','origin'):
                    maxerr=max(maxerr,float(np.max(abs(np.asarray(e[key])-s[key]-shift))))
                if e['rotation']!=s['rotation']:errors.append(case['id']+'/'+pose+'/'+name+': standard bust rotation changed')
                ps=points(e);part_rows.append({'name':name,'dimensions_u':(np.asarray(e['to'])-e['from']).tolist(),
                         'rotation_degrees':e['rotation'],'front_projection_u':float(ch['from'][2]-ps[:,2].min()),
                         'rear_clearance_u':float(ch['to'][2]-ps[:,2].max())})
            if maxerr>EPS:errors.append(case['id']+'/'+pose+': breast shape differs from rigidly translated standard')
            actual=digest(ROOT/raw)
            if actual!=case['model_files'][pose]['sha256']:errors.append(case['id']+'/'+pose+': model hash differs')
            rows.append({'case_id':case['id'],'pose':pose,'path':raw,'sha256':actual,
                         'standard_source_path':str((prior/standard['models'][pose]).resolve().relative_to(REPO)),
                         'translation_u':shift.tolist(),'maximum_coordinate_error_u':maxerr,'breasts':part_rows})
    return {'status':'PASS' if not errors else 'FAIL','original_count':len(rows),'errors':errors,'originals':rows,
            'contract':'All dimensions and rotation are those of the saved female standard. Only chest-top Y and chest-front Z translation is allowed.'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--skip-protected',action='store_true');args=ap.parse_args()
    cases=read(ROOT/'data/bust-cases.json')['cases'];rows=[];errors=[];canonical_by_case={}
    for case in cases:
        cc={}
        for pose,path in case['models'].items():
            model=read(ROOT/path);source=read(ROOT/case['source_models'][pose]);u=unchanged_audit(model,source)
            g=breast_geometry_audit(model,case['parameters']);cc[pose]=g.pop('canonical')
            ee=u['errors']+g['errors']
            expected=case['model_files'][pose]['sha256'];actual=digest(ROOT/path)
            if actual!=expected:ee.append('manifest model hash mismatch')
            row={'case_id':case['id'],'pose':pose,'path':path,'source_path':case['source_models'][pose],
                 'sha256':actual,'source_sha256':digest(ROOT/case['source_models'][pose]),
                 'status':'PASS' if not ee else 'FAIL','errors':ee,'unchanged':u,'geometry':g}
            rows.append(row);errors.extend({'case_id':case['id'],'pose':pose,'error':e} for e in ee)
        canonical_by_case[case['id']]=cc
        ref=cc['measurement']
        for pose,cur in cc.items():
            err=max(float(np.max(np.abs(np.asarray(cur[n][k])-ref[n][k]))) for n in BREASTS for k in ref[n])
            if err>EPS:errors.append({'case_id':case['id'],'pose':pose,'error':'T/seat local mesh differs from measurement','max_error_u':err})
    posture_rows=[];case_lookup={c['id']:c for c in cases};documented_rejections=[]
    for row in read(ROOT/'data/posture-rechecks.json')['poses']:
        p=ROOT/row['model_path'];j=read(p);src=read(ROOT/row['source_model_path']);body=read(ROOT/row['source_body_path'])
        u=unchanged_audit(j,src);cid=row['source_body_case'];g=breast_geometry_audit(j,case_lookup[cid]['parameters'])
        can=g.pop('canonical');ref=canonical_by_case[cid]['measurement']
        localerr=max(float(np.max(np.abs(np.asarray(can[n][k])-ref[n][k]))) for n in BREASTS for k in ref[n])
        # Chest-frame coordinates should be the same after a rigid posture transform.
        ee=u['errors']+g['errors']
        if localerr>EPS:ee.append('posture changes breast local geometry')
        if digest(p)!=row['model_sha256']:ee.append('posture hash differs from manifest')
        expected_pairs=EXPECTED_POSTURE_REJECTIONS.get(row['posture_key'],set())
        actual_pairs={frozenset(x['parts']) for x in g['interior_overlaps']}
        expected_error_strings={f'new mesh intersects {b}/{a}' for pair in expected_pairs for b in pair if b.startswith('breast_') for a in pair if not a.startswith('breast_')}
        documented=bool(expected_pairs) and actual_pairs==expected_pairs and set(ee)==expected_error_strings
        if documented:
            documented_rejections.append({'id':row['id'],'posture_key':row['posture_key'],
                                          'errors':ee,'overlaps':g['interior_overlaps'],
                                          'reason_ja':'保存した腕配置では小さめの外側付け根が上腕へ入るため、この体格と姿勢の組合せは不許容。姿勢や付け根を無言で修正しない。'})
        pr={'id':row['id'],'path':row['model_path'],'sha256':digest(p),'source_path':row['source_model_path'],
            'source_sha256':digest(ROOT/row['source_model_path']),'status':'PASS' if not ee else 'FAIL',
            'allowed':not ee,'classification':'DOCUMENTED_REJECTED_COMBINATION' if documented else 'ACCEPTED_STATIC_SAMPLE' if not ee else 'UNEXPECTED_FAILURE',
            'errors':ee,'unchanged':u,'geometry':g,'chest_relative_maximum_error_u':localerr}
        posture_rows.append(pr)
        if not documented:errors.extend({'posture_id':row['id'],'error':e} for e in ee)
    # Compare only saved models that share the same source body.  A changed
    # projection or edge angle must not alter a single root/collar coordinate.
    root_groups=[]
    for source_id in sorted({c['source_case_id'] for c in cases}):
        cs=[c for c in cases if c['source_case_id']==source_id];ref=canonical_by_case[cs[0]['id']]['measurement'];mx=0.
        for c in cs:
            cur=canonical_by_case[c['id']]['measurement']
            mx=max(mx,max(float(np.max(abs(np.asarray(cur[n][k])-ref[n][k]))) for n in BREASTS for k in ref[n] if k.startswith(('root','rear'))))
        root_groups.append({'source_case_id':source_id,'case_ids':[c['id'] for c in cs],'maximum_root_coordinate_difference_u':mx,'status':'PASS' if mx<=EPS else 'FAIL'})
        if mx>EPS:errors.append({'source_case_id':source_id,'error':'root/collar varies with projection or ridge angle'})
    prot={'skipped':True,'errors':[]} if args.skip_protected else protected_files()
    errors.extend({'error':e} for e in prot['errors'])
    skeleton_fixed=skeleton_bust_fixed_audit();errors.extend({'error':e} for e in skeleton_fixed['errors'])
    status='FAIL' if errors else 'PASS_WITH_DOCUMENTED_REJECTIONS' if documented_rejections else 'PASS'
    out={'version':'P01-01-BODY-R5','status':status,'scope':'Independent read-back of saved mesh surfaces, actual convex SAT contacts, preserved nonbreast elements and fixed Git source bytes.',
         'finite_samples_only':True,'case_count':len(cases),'body_original_count':len(rows),
         'posture_original_count':len(posture_rows),'unexpected_failures':errors,'unexpected_failure_count':len(errors),
         'expected_rejections':documented_rejections,'errors':errors,'body_originals':rows,'fixed_root_groups':root_groups,
         'posture_originals':posture_rows,'protected_sources':prot,'female_skeleton_bust_fixed':skeleton_fixed}
    (ROOT/'proof').mkdir(exist_ok=True);write(ROOT/'proof/revision-geometry-audit.json',out)
    print(json.dumps({'status':out['status'],'body_originals':len(rows),'posture_originals':len(posture_rows),
                      'protected_files':prot.get('checked_files'),'errors':errors},ensure_ascii=False,indent=2))
    if errors:raise SystemExit(1)

if __name__=='__main__':main()
