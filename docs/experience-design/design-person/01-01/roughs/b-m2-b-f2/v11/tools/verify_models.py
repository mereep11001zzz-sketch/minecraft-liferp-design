"""Independent geometry audit of saved v11 JSON against saved v10 JSON.

No generator, metrics or change table is imported or read as evidence. The
models' free-format Euler order is ZYX: column-vector transform Rz @ Ry @ Rx.
Primary source: Blockbench js/io/format.ts (euler_order default ZYX),
js/formats/generic.ts (free has no override), js/outliner/types/cube.js.
Static geometry only; visual/PDF review and application opening are separate.
"""
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import math
import sys
import numpy as np
from scipy.spatial import ConvexHull

BASE = Path(__file__).resolve().parents[2]
OUT = BASE / 'v11'
TOL = 2e-7
SOURCE_COMMIT = '61f2b4157f65b115e97ca88641de1cfca6c350f1'
FINGERS = ('index', 'middle', 'ring', 'little', 'thumb')
EXPECTED = {
    'B-M2': dict(count=27, height=29.6, pelvis=[5.5, 1.5, 2.4],
                 upper=[2.1,2.1], lower=[2.0,1.9], finger=[.42,.60], thumb=[.49,.60]),
    'B-F2': dict(count=29, height=28.4, pelvis=[5.3, 1.5, 2.2],
                 upper=[2.0,2.0], lower=[1.55,1.45], finger=[.38,.55], thumb=[.45,.55]),
}


def native(v):
    if isinstance(v, np.ndarray): return v.tolist()
    if isinstance(v, (np.floating, np.integer)): return v.item()
    if isinstance(v, dict): return {k:native(x) for k,x in v.items()}
    if isinstance(v, (list,tuple)): return [native(x) for x in v]
    return v


def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dims(e): return np.subtract(e['to'], e['from'])
def local_center(e): return np.mean([e['from'], e['to']], axis=0)


def matrix(e):
    """Free format uses ZYX Euler, giving Rz @ Ry @ Rx for column vectors."""
    x,y,z = np.radians(e.get('rotation',[0,0,0]))
    cx,sx,cy,sy,cz,sz = math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return (np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
            @ np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
            @ np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]))


def transform(e,p):
    origin=np.asarray(e['origin'],float)
    return origin+(np.asarray(p,float)-origin)@matrix(e).T


def vertices(e): return transform(e,list(product(*zip(e['from'],e['to']))))


def face_center(e,axis,upper):
    p=local_center(e); p[axis]=e['to' if upper else 'from'][axis]
    return transform(e,p)


def planes(e):
    center=transform(e,local_center(e)); half=dims(e)/2
    normals=[]; bounds=[]
    for i,axis in enumerate(matrix(e).T):
        for sign in (-1,1):
            n=sign*axis; normals.append(n); bounds.append(n@center+half[i])
    return np.asarray(normals),np.asarray(bounds)


def sat(a,b):
    """Positive maximum projection gap proves disjoint oriented cuboids."""
    av,bv=vertices(a),vertices(b); aa,ba=matrix(a).T,matrix(b).T
    gaps=[]
    for axis in [*aa,*ba,*(np.cross(u,v) for u in aa for v in ba)]:
        norm=np.linalg.norm(axis)
        if norm<1e-9: continue
        axis=axis/norm; ap,bp=av@axis,bv@axis
        gaps.append(max(bp.min()-ap.max(),ap.min()-bp.max()))
    return float(max(gaps))


def intersection_volume(a,b):
    an,ab=planes(a); bn,bb=planes(b)
    ns,bs=np.concatenate([an,bn]),np.concatenate([ab,bb]); points=[]
    for ids in combinations(range(len(bs)),3):
        ns3=ns[list(ids)]
        if abs(np.linalg.det(ns3))<1e-9: continue
        p=np.linalg.solve(ns3,bs[list(ids)])
        if np.all(ns@p<=bs+1e-8): points.append(p)
    if not points: return 0.
    points=np.unique(np.round(points,9),axis=0)
    return float(ConvexHull(points).volume) if len(points)>=4 else 0.


def visible_from_front(point,blockers):
    direction=np.array([0.,0.,-1.])
    for e in blockers:
        ns,bs=planes(e); low,high=1e-8,float('inf')
        for n,b in zip(ns,bs):
            den=float(n@direction); residual=float(b-n@point)
            if abs(den)<1e-10:
                if residual < -1e-8: low,high=1.,0.; break
            elif den>0: high=min(high,residual/den)
            else: low=max(low,residual/den)
        if high>=low: return False
    return True


def face_visibility_fraction(e,axis,upper,blockers):
    axes=[i for i in range(3) if i!=axis]; samples=[]
    for s,t in product(np.linspace(.04,.96,11),repeat=2):
        p=local_center(e); p[axis]=e['to' if upper else 'from'][axis]
        for i,f in zip(axes,(s,t)): p[i]=e['from'][i]+f*dims(e)[i]
        samples.append(visible_from_front(transform(e,p),blockers))
    return sum(samples)/len(samples)


def front_section(e,chest):
    """Intersect breast mid-X cross-section edges with chest's front plane."""
    x=local_center(e)[0]; ya,yb=e['from'][1],e['to'][1]; za,zb=e['from'][2],e['to'][2]
    polygon=transform(e,[[x,ya,za],[x,yb,za],[x,yb,zb],[x,ya,zb]])
    z=chest['from'][2]; roots=[]
    for p,q in zip(polygon,np.roll(polygon,-1,axis=0)):
        if (p[2]-z)*(q[2]-z)<0:
            roots.append(p+(z-p[2])/(q[2]-p[2])*(q-p))
    return polygon,sorted(roots,key=lambda p:p[1])


class Audit:
    def __init__(self): self.rows=[]
    def check(self,name,condition,observed=None,expected=None):
        row=dict(name=name,passed=bool(condition))
        if observed is not None: row['observed']=native(observed)
        if expected is not None: row['expected']=native(expected)
        self.rows.append(row)
    def close(self,name,value,expected):
        x,y=np.asarray(value,float),np.asarray(expected,float)
        self.check(name,x.shape==y.shape and np.allclose(x,y,rtol=0,atol=TOL),value,expected)


def audit_model(code,pose):
    p=EXPECTED[code]; before_path=BASE/'v10/models'/f'LifeRP_{code}_{pose}_v10.bbmodel'
    after_path=OUT/'models'/f'LifeRP_{code}_{pose}_v11.bbmodel'
    before,after=[json.loads(f.read_text()) for f in (before_path,after_path)]
    old,new=[{e['name']:e for e in m['elements']} for m in (before,after)]
    a=Audit(); changed=[n for n in old if old[n]!=new.get(n)]
    allowed={'pelvis'}|({'breast_R','breast_L'} if code=='B-F2' else set())
    a.check('exact_authorized_changed_elements',set(changed)==allowed,changed,sorted(allowed))
    a.check('same_element_names_order_and_UUIDs',list(old)==list(new) and
        [e['uuid'] for e in old.values()]==[e['uuid'] for e in new.values()])
    a.check('cube_count_and_unique_UUIDs',len(new)==p['count'] and
        len({e['uuid'] for e in new.values()})==p['count'] and all(e['type']=='cube' for e in new.values()))
    a.check('unchanged_elements_are_exact_JSON_matches',all(new[n]==old[n] for n in old if n not in allowed))
    a.check('all_top_level_structure_materials_animations_preserved',all(before.get(k)==after.get(k)
        for k in set(before)|set(after) if k not in ('name','model_identifier','elements')))
    a.check('no_parent_transforms_or_inflation',after['groups']==[] and all(e.get('inflate',0)==0 for e in new.values()))
    a.check('every_rotation_exactly_preserved',all(new[n]['rotation']==old[n]['rotation'] for n in old))
    a.check('every_unmodified_element_metadata_field_preserved',all(
        {k:v for k,v in new[n].items() if k not in ('from','to','origin')}==
        {k:v for k,v in old[n].items() if k not in ('from','to','origin')} for n in old))
    a.check('all_box_dimensions_positive',all(np.all(dims(e)>TOL) for e in new.values()))
    pelvis,opelvis=new['pelvis'],old['pelvis']
    a.close('pelvis_dimensions',dims(pelvis),p['pelvis'])
    a.close('pelvis_center_preserved',local_center(pelvis),local_center(opelvis))
    a.close('pelvis_origin_preserved',pelvis['origin'],opelvis['origin'])
    a.close('pelvis_Y_bounds_preserved',[pelvis['from'][1],pelvis['to'][1]],[opelvis['from'][1],opelvis['to'][1]])
    a.check('pelvis_X_Z_dimensions_both_reduced',np.all(dims(pelvis)[[0,2]]<dims(opelvis)[[0,2]]))
    a.close('abdomen_pelvis_contact',sat(new['abdomen'],pelvis),0.)
    widths={n:float(dims(new[n])[0]) for n in ('chest','abdomen','pelvis')}
    if code=='B-F2':
        a.close('female_abdomen_width_preserved_no_further_narrowing',dims(new['abdomen'])[0],5.)
        a.check('female_pelvis_abdomen_width_contrast_reduced',
            0<widths['pelvis']-widths['abdomen']<dims(opelvis)[0]-dims(old['abdomen'])[0])
    limbs={}; hands={}; breasts={}; waist_contacts={}
    for side in ('R','L'):
        thigh,shin,foot=[new[f'leg_{side}_{part}'] for part in ('thigh','shin','foot')]
        a.check(f'{side}/all_three_leg_boxes_exactly_preserved',all(new[e['name']]==old[e['name']] for e in (thigh,shin,foot)))
        a.close(f'{side}/waist_thigh_Y_contact',thigh['to'][1],pelvis['from'][1])
        a.close(f'{side}/waist_thigh_SAT_contact',sat(pelvis,thigh),0.)
        overlap=np.minimum(pelvis['to'],thigh['to'])-np.maximum(pelvis['from'],thigh['from'])
        a.check(f'{side}/waist_thigh_nonzero_contact_area',overlap[0]>TOL and overlap[2]>TOL,overlap[[0,2]])
        outer=thigh['to'][0]-pelvis['to'][0] if side=='R' else pelvis['from'][0]-thigh['from'][0]
        front_step=pelvis['from'][2]-thigh['from'][2]; back_step=thigh['to'][2]-pelvis['to'][2]
        a.close(f'{side}/waist_thigh_outer_step',outer,.2)
        a.close(f'{side}/waist_thigh_depth_steps',[front_step,back_step],[.2,.2])
        a.check(f'{side}/waist_and_thigh_depths_not_equal',abs(dims(pelvis)[2]-dims(thigh)[2])>TOL)
        a.close(f'{side}/thigh_shin_contact',sat(thigh,shin),0.)
        a.close(f'{side}/shin_foot_contact',sat(shin,foot),0.)
        thigh_length,shin_length=float(dims(thigh)[1]),float(dims(shin)[1])
        a.close(f'{side}/leg_ratio_excluding_foot',thigh_length/(thigh_length+shin_length),.48)
        a.check(f'{side}/shin_longer_than_thigh',shin_length>thigh_length)
        waist_contacts[side]=dict(contact_area_u2=overlap[0]*overlap[2],outer_step_u=outer,
            front_step_u=front_step,back_step_u=back_step,thigh_dimensions_u=dims(thigh))
        upper,lower,palm=[new[f'{kind}_{side}_{part}'] for kind,part in [('arm','upper'),('arm','lower'),('hand','palm')]]
        shoulder,elbow,wrist=[np.array(e['origin']) for e in (upper,lower,palm)]
        ul,ll=np.linalg.norm(elbow-shoulder),np.linalg.norm(wrist-elbow)
        a.close(f'{side}/arm_joint_axis_ratio_preserved',ul/(ul+ll),.48)
        a.check(f'{side}/forearm_longer_by_axis_and_box',ul<ll and dims(upper)[1]<dims(lower)[1])
        a.close(f'{side}/upper_arm_section_preserved',dims(upper)[[0,2]],p['upper'])
        a.close(f'{side}/forearm_section_preserved',dims(lower)[[0,2]],p['lower'])
        a.close(f'{side}/upper_distal_face_at_elbow',face_center(upper,1,False),elbow)
        a.close(f'{side}/lower_distal_face_at_wrist',face_center(lower,1,False),wrist)
        a.close(f'{side}/elbow_contact',sat(upper,lower),0.)
        a.close(f'{side}/wrist_contact',sat(lower,palm),0.)
        a.check(f'{side}/shoulder_contact_chest',sat(upper,new['chest'])<=TOL,sat(upper,new['chest']))
        a.check(f'{side}/neck_clearance',sat(upper,new['neck'])>TOL,sat(upper,new['neck']))
        if pose=='relaxed_down':
            a.check(f'{side}/shoulder_below_neck_bottom',vertices(upper)[:,1].max()<=new['neck']['from'][1]+TOL)
        edge_steps=abs(dims(upper)[[0,2]]-dims(lower)[[0,2]])/2
        if code=='B-M2':
            a.check(f'{side}/male_elbow_edge_steps_at_most_0_1u',np.all(edge_steps<=.1+TOL),edge_steps)
            a.check(f'{side}/male_forearm_not_bulging_beyond_upper_section',np.all(dims(lower)[[0,2]]<=dims(upper)[[0,2]]+TOL))
        limbs[side]=dict(shoulder_u=shoulder,elbow_u=elbow,wrist_u=wrist,upper_axis_u=ul,forearm_axis_u=ll,
            thigh_u=thigh_length,shin_u=shin_length,knee_Y_u=thigh['from'][1],elbow_edge_steps_u=edge_steps)
        for finger in FINGERS:
            e=new[f'hand_{side}_{finger}']; expected=p['thumb'] if finger=='thumb' else p['finger']
            a.check(f'{side}/{finger}_exact_JSON_inherited',e==old[e['name']])
            a.close(f'{side}/{finger}_inherited_cross_section',dims(e)[[1,2]],expected)
            a.check(f'{side}/{finger}_palm_contact',sat(e,palm)<=TOL,sat(e,palm))
        gaps={f'{f}-{g}':sat(new[f'hand_{side}_{f}'],new[f'hand_{side}_{g}']) for f,g in combinations(FINGERS,2)}
        a.check(f'{side}/all_finger_pairs_separate',min(gaps.values())>TOL,min(gaps.values()))
        thumb=new[f'hand_{side}_thumb']; thumb_volume=intersection_volume(thumb,palm)
        a.check(f'{side}/thumb_root_has_positive_palm_overlap',thumb_volume>1e-5,thumb_volume)
        a.check(f'{side}/thumb_clear_of_forearm',sat(thumb,lower)>TOL,sat(thumb,lower))
        if pose=='open':
            a.check(f'{side}/thumb_pivot_on_upper_side_near_wrist',thumb['origin'][1]>palm['origin'][1] and
                abs(thumb['origin'][0]-palm['origin'][0])<dims(palm)[0]/2)
        hands[side]=dict(minimum_pair_SAT_gap_u=min(gaps.values()),pair_SAT_gaps_u=gaps,thumb_palm_volume_u3=thumb_volume)
        if code=='B-F2':
            b,ob=new[f'breast_{side}'],old[f'breast_{side}']; chest=new['chest']
            a.close(f'{side}/breast_dimensions_preserved',dims(b),[2.1,2.1,2.1])
            a.close(f'{side}/breast_rotation_preserved',b['rotation'],[-35,0,0])
            for field in ('from','to','origin'):
                a.close(f'{side}/breast_{field}_rigid_Z_translation',np.subtract(b[field],ob[field]),[0,0,.8])
            a.close(f'{side}/breast_world_vertices_rigid_translation',vertices(b)-vertices(ob),np.tile([0,0,.8],(8,1)))
            volume=intersection_volume(b,chest)
            a.check(f'{side}/breast_positive_chest_overlap',volume>1e-5,volume)
            protrusion=chest['from'][2]-vertices(b)[:,2].min()
            old_protrusion=chest['from'][2]-vertices(ob)[:,2].min()
            a.check(f'{side}/breast_protrusion_positive_and_reduced',0<protrusion<old_protrusion,[old_protrusion,protrusion])
            a.close(f'{side}/breast_protrusion_reduction',old_protrusion-protrusion,.8)
            section,roots=front_section(b,chest); ridge=section[1]
            a.check(f'{side}/breast_two_silhouette_roots_on_chest_front',len(roots)==2 and all(
                chest['from'][1]<r[1]<chest['to'][1] and abs(r[2]-chest['from'][2])<TOL for r in roots),roots)
            a.check(f'{side}/breast_top_back_and_front_lower_edges_buried',section[0,2]>chest['from'][2] and section[2,2]>chest['from'][2],section[[0,2],2])
            a.check(f'{side}/breast_ridge_between_continuous_roots',len(roots)==2 and roots[0][1]<ridge[1]<roots[1][1] and ridge[2]<chest['from'][2],ridge)
            a.check(f'{side}/breast_within_chest_height_and_width',np.all(vertices(b)[:,1]>=chest['from'][1]-TOL) and
                np.all(vertices(b)[:,1]<=chest['to'][1]+TOL) and np.all(vertices(b)[:,0]>=chest['from'][0]-TOL) and
                np.all(vertices(b)[:,0]<=chest['to'][0]+TOL))
            blockers=[e for n,e in new.items() if n!=b['name']]
            front_visible=face_visibility_fraction(b,2,False,blockers); top_visible=face_visibility_fraction(b,1,True,blockers)
            front_normal=matrix(b)@np.array([0.,0.,-1.]); top_normal=matrix(b)@np.array([0.,1.,0.])
            a.check(f'{side}/breast_front_downward_and_top_front_facing',front_normal[1]<0 and front_normal[2]<0 and top_normal[2]<0)
            a.check(f'{side}/breast_both_exposed_planes_visible_from_front',front_visible>.1 and top_visible>.1,[front_visible,top_visible])
            a.check(f'{side}/breast_shared_edge_visible_from_front',visible_from_front(ridge,blockers))
            breasts[side]=dict(before_protrusion_u=old_protrusion,after_protrusion_u=protrusion,
                chest_overlap_u3=volume,section_points_u=section,chest_front_roots_u=roots,
                ridge_u=ridge,front_face_visible_fraction=front_visible,top_face_visible_fraction=top_visible,
                front_normal=front_normal,top_normal=top_normal)
    mirrors={}
    for name in new:
        if '_R' in name:
            rv=vertices(new[name])*[-1,1,1]; lv=vertices(new[name.replace('_R','_L')])
            mirrors[name]=float(np.linalg.norm(rv[:,None,:]-lv[None,:,:],axis=2).min(axis=1).max())
    a.check('all_left_right_cuboids_mirrored',max(mirrors.values())<TOL,max(mirrors.values()))
    points=np.concatenate([vertices(e) for e in new.values()])
    a.close('floor_and_full_height_fixed',[points[:,1].min(),points[:,1].max()],[0,p['height']])
    return native(dict(code=code,pose=pose,source_path=str(before_path.relative_to(BASE)),source_sha256=digest(before_path),
        model_path=str(after_path.relative_to(BASE)),model_sha256=digest(after_path),changed_elements=changed,
        widths_u=widths,waist_contacts=waist_contacts,limbs=limbs,hands=hands,breasts=breasts,
        total_checks=len(a.rows),passed=sum(x['passed'] for x in a.rows),failed=sum(not x['passed'] for x in a.rows),checks=a.rows))


def main():
    rows=[audit_model(code,pose) for code in EXPECTED for pose in ('open','relaxed_down')]
    cross=[]
    for code in EXPECTED:
        models=[json.loads((OUT/'models'/f'LifeRP_{code}_{pose}_v11.bbmodel').read_text()) for pose in ('open','relaxed_down')]
        es=[{e['name']:e for e in m['elements']} for m in models]
        same=all(np.allclose(dims(es[0][n]),dims(es[1][n]),rtol=0,atol=TOL) for n in es[0])
        cross.append(dict(name=f'{code}/both_poses_same_box_dimensions',passed=bool(same)))
        non_limbs=[n for n in es[0] if not n.startswith(('arm_','hand_'))]
        cross.append(dict(name=f'{code}/static_body_identical_between_poses',passed=all(es[0][n]==es[1][n] for n in non_limbs)))
    total=sum(r['total_checks'] for r in rows)+len(cross)
    passed=sum(r['passed'] for r in rows)+sum(r['passed'] for r in cross)
    report=dict(edition='LifeRP 01-01 v11 independent saved-model numeric audit',source_commit=SOURCE_COMMIT,
        source_candidate='v10',units='16u = 1m; 1 Minecraft block = 1m',tolerance_u=TOL,
        method='Direct model JSON comparison; ZYX free-format rotations; oriented box SAT; convex volume; chest-front section intersections; front-facing visibility ray samples. No generator or generated metric table is used as evidence.',
        rotation_sources=['https://github.com/JannisX11/blockbench/blob/master/js/io/format.ts',
            'https://github.com/JannisX11/blockbench/blob/master/js/formats/generic.ts',
            'https://github.com/JannisX11/blockbench/blob/master/js/outliner/types/cube.js'],
        ratio_definition='Arm joint axes shoulder-to-elbow / elbow-to-wrist; 0.3u proximal upper-arm cap is not joint-axis length. Legs exclude feet.',
        scope='Static numerical geometry only. Front visibility is sampled; figure and PDF visual review and actual Blockbench application opening are separate.',
        finger_gap_note='SAT gap proves spatial clearance, not guaranteed visibility at every screen scale. Enlarged hands and their silhouettes require visual review.',
        male_elbow_note='At-most-0.1u centered edge steps are a local trial criterion, not a universal adoption threshold.',
        models=rows,cross_pose_checks=cross,total_checks=total,passed=passed,failed=total-passed,
        total_failures=total-passed,pass_status=passed==total)
    report['pass']=passed==total
    (OUT/'numeric-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('total_checks','passed','failed')}))
    for row in rows:
        for check in row['checks']:
            if not check['passed']: print(json.dumps(dict(code=row['code'],pose=row['pose'],**check)))
    for check in cross:
        if not check['passed']: print(json.dumps(check))
    return 0 if passed==total else 1


if __name__=='__main__': sys.exit(main())
