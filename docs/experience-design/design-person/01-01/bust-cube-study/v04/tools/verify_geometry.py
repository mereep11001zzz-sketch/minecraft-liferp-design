#!/usr/bin/env python3
"""Independent saved-JSON checks for the three v04 orientation trials.

No model-generation code or its calculated metadata is imported. Halfspaces,
vertices and ray intervals are rebuilt from Blockbench from/to/origin/rotation.
The reported PASS covers these static geometric constraints, not appearance.
"""
from __future__ import annotations
import hashlib, itertools, json, math
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parents[1]
BASE = HERE.parent / 'v03/models/F-attachment-candidate__measurement.bbmodel'
EPS = 1e-9
S = 2.8
H = S / 2
ROOT_Y = 19.8
SPACING = 3.2
PROJECTION = .64
EXPECTED_ANGLES = {'front': [0, 0, 0], 'outward': [0, -8, 0], 'downward': [-15, 0, 0]}

def near(a, b, eps=EPS):
    return bool(np.allclose(a, b, rtol=0, atol=eps))

def rotate(angles):
    x, y, z = [math.radians(v) for v in angles]
    cx,sx,cy,sy,cz,sz = math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    rx = np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    ry = np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
    rz = np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return rz @ ry @ rx

def geometry(e):
    lo, hi, origin = [np.asarray(e[k], float) for k in ('from','to','origin')]
    r = rotate(e.get('rotation',[0,0,0]))
    points = np.array([origin + r @ (np.array(v)-origin) for v in itertools.product(*zip(lo,hi))])
    center = origin + r @ ((lo+hi)/2-origin)
    a=[];b=[]
    for i in range(3):
        n = r[:,i]
        a += [n, -n]
        b += [float(n@origin + hi[i]-origin[i]), float(-n@origin - lo[i]+origin[i])]
    return {'lo':lo, 'hi':hi, 'origin':origin, 'r':r, 'vertices':points,
            'center':center, 'A':np.array(a), 'b':np.array(b)}

def vertices(a,b):
    """All vertices of a bounded convex halfspace intersection A p <= b."""
    out=[]
    for ids in itertools.combinations(range(len(a)),3):
        aa=a[list(ids)]; bb=b[list(ids)]
        if abs(np.linalg.det(aa)) < 1e-12: continue
        p=np.linalg.solve(aa,bb)
        if np.all(a@p<=b+1e-8) and not any(np.linalg.norm(p-q)<1e-8 for q in out): out.append(p)
    return np.array(out)

def hull2(points):
    unique=sorted(set(tuple(float(x) for x in p) for p in points))
    if len(unique)<=2:return [np.array(p) for p in unique]
    def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    low=[];up=[]
    for p in unique:
        while len(low)>=2 and cross(low[-2],low[-1],p)<=1e-11:low.pop()
        low.append(p)
    for p in reversed(unique):
        while len(up)>=2 and cross(up[-2],up[-1],p)<=1e-11:up.pop()
        up.append(p)
    return [np.array(p) for p in low[:-1]+up[:-1]]

def clip(poly,axis,value,keep_greater):
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        pin=(p[axis]>=value-EPS) if keep_greater else (p[axis]<=value+EPS)
        qin=(q[axis]>=value-EPS) if keep_greater else (q[axis]<=value+EPS)
        if pin:out.append(p)
        if pin != qin:
            t=(value-p[axis])/(q[axis]-p[axis]);out.append(p+t*(q-p))
    return out

def ray_interval(g,axis,pair):
    axes=[i for i in range(3) if i!=axis]
    p=np.zeros(3);p[axes]=pair
    low=-float('inf');high=float('inf')
    for n,b in zip(g['A'],g['b']):
        rest=b-n@p
        if abs(n[axis])<1e-12:
            if rest < -1e-8:return None
        elif n[axis]>0:high=min(high,rest/n[axis])
        else:low=max(low,rest/n[axis])
    return None if low>high+1e-8 else (float(low),float(high))

def root_gap(g,support,axis,boundary,outward_sign):
    """Max gap at a support face over the full relevant projected domain.

    Project the cube portion beyond the support face, clip to the support's
    face rectangle, then evaluate every polygon vertex. The inward ray endpoint
    is a min or max of affine functions. The positive gap is convex and its
    maximum over this convex polygon is attained at one of these vertices.
    """
    axes=[i for i in range(3) if i!=axis]
    plane=np.zeros(3);plane[axis]=-outward_sign
    a=np.vstack([g['A'],plane]);b=np.append(g['b'],-outward_sign*boundary)
    v=vertices(a,b)
    if not len(v):return {'domain_present':False,'maximum_air_gap_u':0.0,'evaluations':[]}
    poly=hull2(v[:,axes])
    for k,axis2 in enumerate(axes):
        poly=clip(poly,k,support['lo'][axis2],True)
        if not poly:break
        poly=clip(poly,k,support['hi'][axis2],False)
        if not poly:break
    evaluated=[]
    for p in poly:
        interval=ray_interval(g,axis,p)
        if interval is None:raise AssertionError('Projected-domain point missed the cube')
        gap=interval[0]-boundary if outward_sign>0 else boundary-interval[1]
        evaluated.append({'projected_coordinates_u':p.tolist(),'ray_interval_u':list(interval),'air_gap_u':max(0.,gap)})
    maximum=max((x['air_gap_u'] for x in evaluated),default=0.)
    if maximum<EPS:maximum=0.
    return {'domain_present':bool(poly),'axis':'XYZ'[axis],'support_face_u':boundary,
            'projection_axes':['XYZ'[i] for i in axes], 'domain_polygon_u':[p.tolist() for p in poly],
            'maximum_air_gap_u':maximum,'evaluations':evaluated}

def north_face(g):
    lo,hi,o,r=g['lo'],g['hi'],g['origin'],g['r']
    local=[[lo[0],lo[1],lo[2]],[lo[0],hi[1],lo[2]],[hi[0],hi[1],lo[2]],[hi[0],lo[1],lo[2]]]
    return np.array([o+r@(np.array(p)-o) for p in local])

def exposed_x_extent(g, y=None):
    """Closure of the front-visible cube projection, excluding embedded Z.

    Z <= -1.6 includes the cut boundary. The same extent is approached by
    exposed points with Z < -1.6; buried rear vertices are not counted.
    """
    rows=[np.array([0.,0.,1.])]; bounds=[-1.6]
    if y is not None:
        rows += [np.array([0.,1.,0.]),np.array([0.,-1.,0.])]
        bounds += [float(y),-float(y)]
    v=vertices(np.vstack([g['A'],*rows]),np.r_[g['b'],bounds])
    if not len(v): return None
    return [float(v[:,0].min()),float(v[:,0].max())]

def main():
    baseline=json.loads(BASE.read_text());base={e['name']:e for e in baseline['elements']}
    reports=[]
    for ident in ('front','outward','downward'):
        path=HERE/'working-models'/f'F-{ident}__measurement.bbmodel'
        model=json.loads(path.read_text()); es={e['name']:e for e in model['elements']}
        checks={}
        checks['baseline_matches_fixed_blob_sha256']=hashlib.sha256(BASE.read_bytes()).hexdigest()=='2c0adb2c84c32ee9e1f066c6c22fc888d8a84f09606216b66e052f967751b65a'
        changed=[name for name in base if es.get(name)!=base[name]]
        checks['only_chest_and_two_breasts_changed']=set(changed)=={'chest','breast_R','breast_L'} and set(es)==set(base)
        original_chest=json.loads(json.dumps(base['chest']))
        original_chest['from'][0]=-2.9;original_chest['to'][0]=2.9
        checks['chest_only_width_changed']=es['chest']==original_chest
        checks['abdomen_identical']=es['abdomen']==base['abdomen']
        checks['no_added_groups']=model.get('groups')==baseline.get('groups')==[]
        checks['outliner_identical']=model.get('outliner')==baseline.get('outliner')
        chest=geometry(es['chest']);sides={}
        for name,sign in [('breast_R',1),('breast_L',-1)]:
            e=es[name];g=geometry(e);v=g['vertices'];o=g['origin'];c=g['center']
            expected_angles=EXPECTED_ANGLES[ident].copy(); expected_angles[1]*=sign
            normal=g['r']@np.array([0.,0.,-1.])
            p0=np.array([sign*SPACING/2,ROOT_Y,-1.6]);c0=np.array([sign*SPACING/2,ROOT_Y,-.84]);shift=o-p0
            bmin,bmax=v.min(axis=0),v.max(axis=0)
            intersect=vertices(np.vstack([g['A'],chest['A']]),np.r_[g['b'],chest['b']])
            volume=float(ConvexHull(intersect).volume) if len(intersect)>=4 else 0.
            anterior=root_gap(g,chest,2,-1.6,-1)
            lateral=root_gap(g,chest,0,sign*2.9,sign)
            actual_outside=bmax[0]-2.9 if sign>0 else -2.9-bmin[0]
            side_checks={
              'cube_2_8_equal_edges':e.get('type')=='cube' and near(g['hi']-g['lo'],[S,S,S]),
              'no_inflate_or_stretch':e.get('inflate',0)==0 and near(e.get('stretch',[1,1,1]),[1,1,1]),
              'six_faces_kept':set(e.get('faces',{}))=={'north','south','east','west','up','down'},
              'orientation_matches_requested_case':near(e.get('rotation'),expected_angles),
              'front_face_is_north':normal[2]<0,
              'center_x_fixed':abs(c[0]-sign*SPACING/2)<EPS,
              'projection_0_64':abs((-1.6-bmin[2])-PROJECTION)<EPS,
              'no_normalization_y_translation':abs(shift[1])<EPS,
              'rotated_about_root_without_y_reposition':near(g['lo'],c0-H+shift) and near(g['hi'],c0+H+shift) and near(c,p0+g['r']@(c0-p0)+shift),
              'editable_root_on_or_inside_chest':bool(np.all(chest['A']@o<=chest['b']+EPS)),
              'editable_root_inside_cube':bool(np.all(g['A']@o<=g['b']+EPS)),
              'outline_outside_chest_each_side':actual_outside>EPS,
              'no_back_penetration':bmax[2]<=1.6+EPS,
              'cube_vertical_span_within_chest':bmin[1]>=18.2-EPS and bmax[1]<=21.8+EPS,
              'positive_root_overlap_volume':volume>EPS,
              'no_anterior_or_lower_root_air_gap':anterior['maximum_air_gap_u']<=EPS,
              'no_lateral_root_air_gap':lateral['maximum_air_gap_u']<=EPS,
            }
            face=north_face(g)
            sides[name]={'checks':{k:bool(v) for k,v in side_checks.items()},'world_center_u':c.tolist(),'editable_root_u':o.tolist(),
                        'normalization_translation_u':shift.tolist(),'front_face_normal':normal.tolist(),
                        'front_face_vertices_u':face.tolist(),'front_face_center_u':face.mean(axis=0).tolist(),
                        'front_face_center_projection_u':float(-1.6-face.mean(axis=0)[2]),'bounds_u':[bmin.tolist(),bmax.tolist()],
                        'projection_u':float(-1.6-bmin[2]),'outboard_each_side_u':float(actual_outside),
                        'back_clearance_u':float(1.6-bmax[2]),'chest_overlap_volume_u3':volume,
                        'anterior_and_lower_root_gap':anterior,'lateral_root_gap':lateral}
        gr,gl=[geometry(es[n]) for n in ('breast_R','breast_L')]
        spacing=float(np.linalg.norm(gr['center']-gl['center']))
        checks['center_distance_3_2']=abs(spacing-SPACING)<EPS
        whole_gap=float(gr['vertices'][:,0].min()-gl['vertices'][:,0].max())
        face_gap=float(north_face(gr)[:,0].min()-north_face(gl)[:,0].max())
        exposed_whole=[exposed_x_extent(g) for g in (gr,gl)]
        exposed_at_root_y=[exposed_x_extent(g,ROOT_Y) for g in (gr,gl)]
        exposed_gap=float(exposed_whole[0][0]-exposed_whole[1][1])
        exposed_gap_at_root_y=float(exposed_at_root_y[0][0]-exposed_at_root_y[1][1])
        checks['center_slot_has_rib_backdrop']=whole_gap>0 and all(ray_interval(g,2,[0,20.]) is None for g in (gr,gl))
        backdrop=ray_interval(chest,2,[0,20.])
        checks['central_ray_hits_chest_front']=backdrop is not None and abs(backdrop[0]+1.6)<EPS
        report={'id':ident,'model':str(path.relative_to(HERE)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                'changed_elements':changed,'checks':checks,'center_distance_u':spacing,
                'projected_whole_cube_gap_u':whole_gap,'projected_front_face_gap_u':face_gap,
                'exposed_bust_silhouette_gap':{
                    'definition':'Orthographic front projection of cube portion Z <= chest front (-1.6u); embedded rear geometry excluded; cut boundary included as closure',
                    'all_y_gap_u':exposed_gap,'all_y_right_x_extent_u':exposed_whole[0],'all_y_left_x_extent_u':exposed_whole[1],
                    'sample_y_u':ROOT_Y,'sample_y_gap_u':exposed_gap_at_root_y,
                    'sample_y_right_x_extent_u':exposed_at_root_y[0],'sample_y_left_x_extent_u':exposed_at_root_y[1]},
                'front_face_center_projection_u':float(-1.6-north_face(gr).mean(axis=0)[2]),
                'central_backdrop_ray':{'x_u':0.,'y_u':20.,'first_z_u':backdrop[0]},'sides':sides}
        report['geometric_pass']=all(checks.values()) and all(all(s['checks'].values()) for s in sides.values())
        reports.append(report)
    old_path=HERE.parent/'v03/models/F-current__measurement.bbmodel'
    old_model=json.loads(old_path.read_text());old_elements={e['name']:e for e in old_model['elements']}
    old_gap=root_gap(geometry(old_elements['breast_R']),geometry(old_elements['chest']),2,-1.6,-1)['maximum_air_gap_u']
    old_expected=.01883429175394946
    regression={'source':'../v03/models/F-current__measurement.bbmodel','sha256':hashlib.sha256(old_path.read_bytes()).hexdigest(),
                'known_maximum_lower_root_gap_u':old_expected,'independently_recovered_gap_u':old_gap,
                'absolute_difference_u':abs(old_gap-old_expected),'pass':abs(old_gap-old_expected)<EPS,
                'purpose':'Checks that the same ray-domain verifier detects the known minute v03 gap instead of accepting all inputs.'}
    result={'edition':'P01-01-BUST-TOP-FACE-v04','method':'Independent saved Blockbench JSON; no generator import; all convex projection-polygon extrema for root gaps',
            'tolerance_u':EPS,'overall_geometric_pass':all(r['geometric_pass'] for r in reports) and regression['pass'],'models':reports,'known_microgap_regression':regression,
            'limits':['Static adult female measurement posture only. Appearance, silhouette quality and user acceptance are separate.',
              'Ray-gap tests certify the anterior and side root support domains against the unchanged-height/depth chest. Outboard solid undersides are not classified as holes merely because they are visible.',
              'All three cubes stay vertically inside chest bounds. No extrapolation is made to thinner chest, altered spacing, smaller forward projection, animation, clothes, GUI import or game rendering.',
              'The top face is the saved north face. Projection means foremost vertex/edge extent, not top-face-center distance; the latter differs with orientation.',
              'Whole-cube projected gap includes embedded geometry and is not the visible center spacing. Exposed silhouette gap clips to the anterior halfspace before projection; north-face gap, whole-cube gap and exposed silhouette gap are recorded separately.'],
            'discarded_preliminary_numeric_setting':{'cube_edge_u':2.8,'down_angle_degrees':-12.,'projection_u':.64,
              'analytic_maximum_lower_root_gap_u':max(0.,.64-2.8*math.sin(math.radians(12))),
              'minimum_down_angle_for_zero_gap_degrees':math.degrees(math.asin(.64/2.8)),
              'status':'Not one of the three delivered trial models; used only to select a geometry-valid initial downward angle.'}}
    out=HERE/'data/independent-geometry.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'overall_geometric_pass':result['overall_geometric_pass'],'models':[{'id':r['id'],'pass':r['geometric_pass'],'checks':r['checks']} for r in reports]},ensure_ascii=False))
    if not result['overall_geometric_pass']:raise SystemExit(1)

if __name__=='__main__':main()
