#!/usr/bin/env python3
"""Reuse 18 male static originals; selectively replace the two female bust cubes.

All transforms are measured from saved chest transforms. This script never
alters saved source originals, body shape, arm pose, or support-foot pose.
It stops at the first unexpected overlap, before proliferating a failing
condition. Any explicit pose redesign must be separately requested in data.
"""
from __future__ import annotations
import argparse, copy, itertools, json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull, HalfspaceIntersection
from scipy.spatial.transform import Rotation
from measure_models import HERE, REPO, read, write, sha, resolve, rot, points, elements, size, validate_flat_model

EPS=1e-8
BREASTS=('breast_R','breast_L')

def replace_bust_in_pose(pose,body):
    """Rigidly transfer the current measured bust into the saved chest frame."""
    result=copy.deepcopy(pose);src=elements(body);dst=elements(result)
    sc,dc=src['chest'],dst['chest']
    # A static author may choose a different rotation pivot in the pose. Actual
    # chest centers, dimensions and orientation define the rigid transport;
    # using origin-to-origin alone would mistake a re-pivot for a translation.
    so=points(sc).mean(0);do=points(dc).mean(0)
    transport=rot(dc)@rot(sc).T
    for name in BREASTS:
        e=copy.deepcopy(src[name]);old_o=np.asarray(e['origin'],float)
        new_o=do+transport@(old_o-so)
        for key in ['from','to']:e[key]=(new_o+np.asarray(e[key])-old_o).tolist()
        e['origin']=new_o.tolist()
        e['rotation']=Rotation.from_matrix(transport@rot(src[name])).as_euler('xyz',degrees=True).tolist()
        e['uuid']=dst[name]['uuid']
        result['elements'][next(i for i,x in enumerate(result['elements']) if x['name']==name)]=e
    # R3 posture geometry may retain an expanded historical atlas. Face UVs
    # and texture images must travel together from the current measured body.
    # This only replaces face mappings; no nonbreast shape/pivot is edited.
    for e in result['elements']:
        if e['name'] not in BREASTS:e['faces']=copy.deepcopy(src[e['name']]['faces'])
    # UV/texture data correspond to the current body; unrelated geometry remains
    # byte-for-byte the stored pose. An atlas expansion is not a shape change.
    for key in ['textures','resolution']:result[key]=copy.deepcopy(body[key])
    result['name']='LifeRP final review R1 static '+pose.get('name','')
    return result

def outward_arm_rotation(model,degrees):
    """One declared static-pose edit; preserve each complete arm rigidly."""
    result=copy.deepcopy(model);es=elements(result);changed=[]
    for side,sign in [('R',1),('L',-1)]:
        q=Rotation.from_euler('z',sign*degrees,degrees=True).as_matrix()
        pivot=np.asarray(es['arm_'+side+'_upper']['origin'])
        for name,e in es.items():
            if not name.startswith(('arm_'+side+'_','hand_'+side+'_')):continue
            old=np.asarray(e['origin']);new=pivot+q@(old-pivot);rotation=rot(e)
            for k in ('from','to'):e[k]=(new+np.asarray(e[k])-old).tolist()
            e['origin']=new.tolist();e['rotation']=Rotation.from_matrix(q@rotation).as_euler('xyz',degrees=True).tolist()
            changed.append(name)
    return result,changed

def feature(e):
    p=points(e);h=ConvexHull(p)
    normals=h.equations[:,:3]
    if e.get('type','cube')=='cube':edges=rot(e).T
    else:
        pairs=set()
        for tri in h.simplices:
            pairs.update(tuple(sorted((int(a),int(b)))) for a,b in zip(tri,np.roll(tri,-1)))
        edges=np.asarray([p[b]-p[a] for a,b in pairs])
    return p,normals,edges

def sat(a,b):
    pa,na,ea=a;pb,nb,eb=b
    axes=np.vstack([na,nb,np.cross(ea[:,None,:],eb[None,:,:]).reshape(-1,3)])
    lengths=np.linalg.norm(axes,axis=1);axes=axes[lengths>1e-9]/lengths[lengths>1e-9,None]
    aa=pa@axes.T;bb=pb@axes.T
    sep=float(np.maximum(bb.min(0)-aa.max(0),aa.min(0)-bb.max(0)).max())
    depth=float(np.minimum(aa.max(0)-bb.min(0),bb.max(0)-aa.min(0)).min())
    return {'separation_u':max(0.,sep),'minimum_separating_translation_u':max(0.,depth),
            'interior_overlap':bool(sep<-EPS),'contact_or_overlap':bool(sep<=EPS)}

def overlap_detail(a,b,chest):
    eq=np.vstack([ConvexHull(points(a)).equations,ConvexHull(points(b)).equations])
    sol=linprog([0,0,0,-1],A_ub=np.column_stack([eq[:,:3],np.ones(len(eq))]),
                b_ub=-eq[:,3],bounds=[(None,None)]*3+[(0,None)],method='highs')
    if not sol.success or sol.x[3]<=1e-10:
        return {'positive_volume':False,'inside_chest':False,'outside_chest_u':None}
    v=HalfspaceIntersection(eq,sol.x[:3]).intersections;h=ConvexHull(v)
    ce=ConvexHull(points(chest)).equations;outside=float((v@ce[:,:3].T+ce[:,3]).max())
    return {'positive_volume':True,'volume_u3':float(h.volume),'vertices_u':v.tolist(),
            'outside_chest_u':max(0.,outside),'maximum_signed_chest_plane_distance_u':outside,
            'inside_chest':bool(outside<=EPS)}

def audit_pose(model,source,body,pose_record,declared_edit=None):
    validate_flat_model(model);es=elements(model);ss=elements(source);bs=elements(body)
    no_faces=lambda e:{k:v for k,v in e.items() if k!='faces'}
    unchanged=[n for n in es if n not in BREASTS and no_faces(es[n])==no_faces(ss[n])]
    unexpected=[n for n in es if n not in BREASTS and no_faces(es[n])!=no_faces(ss[n])]
    uv_changes=[n for n in es if n not in BREASTS and es[n]['faces']!=ss[n]['faces']]
    uv_current=all(es[n]['faces']==bs[n]['faces'] for n in es if n in bs)
    dim_errors={n:float(np.max(abs(size(es[n])-size(bs[n])))) for n in es if n in bs and es[n].get('type','cube')=='cube' and bs[n].get('type','cube')=='cube'}
    soles={}
    for s in ['R','L']:
        e=es['leg_'+s+'_foot'];lo,hi=np.asarray(e['from']),np.asarray(e['to']);o=np.asarray(e['origin'])
        p=np.asarray([[x,lo[1],z] for x in [lo[0],hi[0]] for z in [lo[2],hi[2]]]);p=(p-o)@rot(e).T+o
        soles[s]={'corners_u':p.tolist(),'min_y_u':float(p[:,1].min()),'max_y_u':float(p[:,1].max()),
                  'flat_on_floor':bool(np.max(abs(p[:,1]))<=EPS)}
    gaze=rot(es['head'])@np.array([0,0,-1.])
    local_error=0.;overlaps=[];fails=[]
    if 'breast_R' in es:
        co=points(es['chest']).mean(0);ro=rot(es['chest'])
        bo=points(bs['chest']).mean(0);br=rot(bs['chest'])
        for name in BREASTS:
            p=(points(es[name])-co)@ro
            q=(points(bs[name])-bo)@br
            local_error=max(local_error,float(np.max(abs(p-q))))
        features={n:feature(e) for n,e in es.items()}
        done=set()
        for name in BREASTS:
            for other in es:
                pair=tuple(sorted((name,other)))
                if other in (name,'chest') or pair in done:continue
                done.add(pair);s=sat(features[name],features[other])
                if not s['interior_overlap']:continue
                detail=overlap_detail(es[name],es[other],es['chest'])
                r={'parts':list(pair),**s,**detail};overlaps.append(r)
                if not detail['inside_chest']:fails.append(r)
    errors=[]
    if 'breast_R' in es and not uv_current:errors.append('faces do not match current body texture mapping')
    declared_names=[];edit_check=None
    if declared_edit:
        expected,declared_names=outward_arm_rotation(replace_bust_in_pose(source,body),declared_edit['arm_outward_degrees'])
        ee=elements(expected)
        edit_exact=all(es[n]==ee[n] for n in es)
        shoulder_contacts={s:sat(feature(es['chest']),feature(es['arm_'+s+'_upper'])) for s in ['R','L']}
        # The full arm is one rigid transform, so each elbow, wrist and finger
        # interface is unchanged. Verify the actual complete sets of vertices,
        # and inspect all changed arm-to-body nonjoint relations as well.
        oldf={n:feature(e) for n,e in ss.items() if n not in BREASTS}
        newf={n:feature(e) for n,e in es.items() if n not in BREASTS}
        new_contacts=[];checked=set()
        for n in declared_names:
            side=n.split('_')[1]
            for other in newf:
                pair=tuple(sorted((n,other)))
                if other==n or pair in checked:continue
                checked.add(pair)
                if other.startswith(('arm_'+side+'_','hand_'+side+'_')):continue
                if n=='arm_'+side+'_upper' and other=='chest':continue
                before=sat(oldf[n],oldf[other]);after=sat(newf[n],newf[other])
                if after['interior_overlap'] and after['minimum_separating_translation_u']>before['minimum_separating_translation_u']+1e-7:
                    new_contacts.append({'parts':list(pair),'before':before,'after':after})
        edit_check={'declared_arm_outward_degrees':declared_edit['arm_outward_degrees'],
            'exact_declared_transform':edit_exact,'changed_elements':declared_names,
            'unchanged_shoulder_pivots':all(np.allclose(es['arm_'+s+'_upper']['origin'],ss['arm_'+s+'_upper']['origin'],atol=EPS,rtol=0) for s in ['R','L']),
            'shoulder_contacts':shoulder_contacts,'internal_arm_connections_rigidly_preserved':edit_exact,
            'new_or_deeper_nonjoint_arm_contacts':new_contacts}
        if not edit_exact:errors.append('pose differs from declared rigid arm edit')
        if not all(r['contact_or_overlap'] for r in shoulder_contacts.values()):errors.append('modified shoulder disconnected')
        if new_contacts:errors.append('modified arms cause new/deeper nonjoint contact')
    undeclared=[n for n in unexpected if n not in declared_names]
    if undeclared:errors.append('undeclared nonbreast geometry changed: '+','.join(undeclared))
    if max(dim_errors.values(),default=0)>EPS:errors.append('local dimensions changed relative to body')
    if not np.allclose(gaze,[0,0,-1],atol=EPS,rtol=0):errors.append('gaze is not horizontal forward')
    if not all(v['flat_on_floor'] for v in soles.values()):errors.append('foot sole leaves floor')
    if local_error>EPS:errors.append('bust chest-frame coordinates differ')
    if fails:errors.append('new bust intersects a nonchest part outside chest')
    return {'status':'PASS' if not errors else 'FAIL','errors':errors,
        'nonbreast_elements_unchanged':len(unchanged),'nonbreast_changed':unexpected,
        'nonbreast_comparison_scope':'all element fields except faces; current face mapping follows current texture',
        'nonbreast_uv_face_changes':uv_changes,'all_faces_match_current_body':uv_current,
        'uv_mapping_contract':'current measured female body faces and images' if 'breast_R' in es else 'unchanged saved male posture faces and images',
        'declared_pose_edit_audit':edit_check,
        'maximum_local_dimension_error_u':max(dim_errors.values(),default=0),
        'gaze_forward':gaze.tolist(),'sole_contacts':soles,
        'bust_chest_frame_error_u':local_error,'bust_intersections':overlaps,
        'external_bust_intersections':fails,
        'saved_joint_contact_evidence':{'source_pose':pose_record['id'],
            'inherited_from_identical_nonbreast_elements':not unexpected,
            'source_audit_status':pose_record.get('audit',{}).get('status')},
        'scope':'finite static geometry and visual support; no physical COM, mass, joint range or motion contact result'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--body-manifest',required=True)
    ap.add_argument('--pilot',action='store_true')
    ap.add_argument('--legacy-body-id',help='Explicit current body for the two R5 thinlean rejected postures')
    args=ap.parse_args()
    manifest=resolve(args.body_manifest);j=read(manifest)
    bodies={c['id']:c for c in j.get('cases',j.get('bodies',[]))}
    edits=read(HERE/'data/posture-adjustments.json')['adjustments'] if (HERE/'data/posture-adjustments.json').exists() else {}
    oldroot=HERE.parent/'body-r3';source_data=read(oldroot/'data/postures.json')
    source_poses=copy.deepcopy(source_data['poses'])
    for p in source_poses:p['_source_root']=str(oldroot)
    if args.pilot:source_poses=[p for p in source_poses if p['sex']=='F' and p['body_case']=='lean' and p['posture_key']=='forward']
    elif args.legacy_body_id:
        if args.legacy_body_id not in bodies:raise ValueError('legacy current body not in manifest')
        r5=HERE.parent/'body-r5'
        for p in read(r5/'data/posture-rechecks.json')['poses']:
            if p['posture_key'] not in ('forward','braced'):continue
            p=copy.deepcopy(p);p['_source_root']=str(r5)
            p['_old_source_body_case']=p['source_body_case'];p['source_body_case']=args.legacy_body_id
            p['label_ja']=p.get('original_label_ja',p['label_ja']).replace('（不許容）','')
            p['id']='posture-F-thinlean-v09-recheck-'+p['posture_key']
            source_poses.append(p)
    rows=[]
    for p in source_poses:
        cid=p['source_body_case'];bc=bodies[cid];body_path=resolve(bc['models']['measurement'],manifest.parent.parent)
        body=read(body_path);source_path=Path(p['_source_root'])/p['model_path'];source=read(source_path)
        if sha(source_path)!=p['model_sha256']:raise ValueError('source posture hash mismatch '+p['id'])
        if p['sex']=='F':
            model=replace_bust_in_pose(source,body)
            edit=edits.get(p['id'])
            if edit:model,_=outward_arm_rotation(model,edit['arm_outward_degrees'])
            target=HERE/'models/postures'/(p['id']+'.bbmodel')
            audit=audit_pose(model,source,body,p,edit)
            if audit['status']!='PASS':
                diagnostic=HERE/'diagnostics/postures'/(p['id']+'.bbmodel');write(diagnostic,model)
                failure={'id':p['id'],'path':str(diagnostic.relative_to(REPO)),
                    'audit':audit,'decision':'Stop before expanding; do not silently alter arms, shape or input.'}
                write(HERE/'data/posture-failures'/(p['id']+'.json'),failure)
                if not (HERE/'data/posture-first-failure.json').exists():
                    write(HERE/'data/posture-first-failure.json',failure)
                raise ValueError('Pilot/first new posture failure: '+p['id'])
            write(target,model)
        else:
            model=source;target=source_path;audit=audit_pose(model,source,body,p)
        rows.append({'id':p['id'],'sex':p['sex'],'body_case':p['body_case'],'posture_key':p['posture_key'],
            'label_ja':p['label_ja'],'parameters':p['parameters'],'support_label_ja':p['support_label_ja'],
            'source_body_case':cid,'source_body_model':str(body_path.relative_to(REPO)),
            'source_body_sha256':sha(body_path),'source_pose':str(source_path.relative_to(REPO)),
            'source_pose_sha256':sha(source_path),'model_path':str(target.relative_to(REPO)),
            'model_sha256':sha(target),'mode':('new bust and declared static arm edit' if p['id'] in edits else 'new bust only') if p['sex']=='F' else 'unchanged saved reference',
            'declared_pose_adjustment':edits.get(p['id']),
            'audit':audit,'allowed':audit['status']=='PASS'})
    name='posture-pilot.json' if args.pilot else 'postures.json'
    write(HERE/'data'/name,{'version':'P01-01-FINAL-REVIEW-R1','poses':rows,
        'pose_count':len(rows),'new_female_count':sum(p['sex']=='F' for p in rows),
        'reused_male_count':sum(p['sex']=='M' for p in rows),'formal_adoption':False,
        'required_comparison_count':sum('v09-recheck' not in p['id'] for p in rows),
        'legacy_recheck_count':sum('v09-recheck' in p['id'] for p in rows),
        'declared_pose_adjustment_count':sum(bool(p['declared_pose_adjustment']) for p in rows),
        'physical_com_tested':False,'dynamic_contact_tested':False})
    print(json.dumps({'postures':len(rows),'passed':sum(p['allowed'] for p in rows),'pilot':args.pilot}))

if __name__=='__main__':main()
