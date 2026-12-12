#!/usr/bin/env python3
"""Exact full north-face exposure from saved, rigid Blockbench cubes.

No generator metadata is imported. Rigid geometry is reconstructed from each
saved cube. A complete face is clipped in its own orthonormal UV coordinates.
For a camera direction, a ray's positive parameter t is eliminated from each
occluder's six halfspaces with Fourier-Motzkin elimination. This produces an
exact convex shadow polygon on the entire face. Union areas use finite
inclusion-exclusion over at most five other selected solids; edges use exact
one-dimensional interval unions. Corner-only or image sampling is not used.

Examples:
  python audit_tip_face.py path/to/D-standard.bbmodel --output report.json
  python audit_tip_face.py before.bbmodel after.bbmodel --output report.json
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np

EPS_U = 1e-8
AREA_TOL_U2 = 1e-8
RAY_START_U = 1e-7
SELECTED = ('neck', 'chest', 'abdomen', 'pelvis', 'breast_R', 'breast_L')
TORSO = ('neck', 'chest', 'abdomen', 'pelvis')
DEFAULT_VIEWS = {
    'front': [0., 0., -1.],
    'side': [1., 0., 0.],
    'tip_under': [0., -math.sin(math.radians(65.)), -math.cos(math.radians(65.))],
    'oblique_under': [.25, -1.7, -1.],
}


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')


def rotation(angles):
    """Blockbench generic/free saved XYZ angles, Euler order ZYX."""
    x, y, z = map(math.radians, angles)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return (np.array([[cz,-sz,0.],[sz,cz,0.],[0.,0.,1.]])
            @ np.array([[cy,0.,sy],[0.,1.,0.],[-sy,0.,cy]])
            @ np.array([[1.,0.,0.],[0.,cx,-sx],[0.,sx,cx]]))


def cube(element):
    if element.get('type','cube') != 'cube':
        raise ValueError('This auditor accepts exact saved cubes only.')
    if element.get('inflate',0) or element.get('rescale',False) or element.get('stretch',[1,1,1]) != [1,1,1]:
        raise ValueError('Nonrigid transforms must not be silently ignored.')
    lo, hi, pivot = [np.asarray(element[k],float) for k in ('from','to','origin')]
    r = rotation(element.get('rotation',[0.,0.,0.]))
    # local coordinate along basis r[:,i] equals r[:,i] dot(world-pivot)+pivot[i]
    aa, bb = [], []
    for i in range(3):
        n = r[:,i]
        aa.extend([n, -n])
        bb.extend([float(n@pivot+hi[i]-pivot[i]),float(-n@pivot-lo[i]+pivot[i])])
    return {'name':element['name'],'lo':lo,'hi':hi,'pivot':pivot,'R':r,
            'A':np.asarray(aa),'b':np.asarray(bb)}


def face_of(g):
    p = (g['lo']+g['hi'])/2
    p[2] = g['lo'][2]
    center = g['pivot'] + g['R']@(p-g['pivot'])
    half = (g['hi']-g['lo'])[:2]/2
    polygon = np.array([[-half[0],-half[1]],[half[0],-half[1]],
                        [half[0],half[1]],[-half[0],half[1]]])
    return {'center':center,'basis':g['R'][:,:2], 'normal':-g['R'][:,2],
            'polygon':polygon,'area':float(4*half[0]*half[1])}


def clip_halfspace(poly, a, b):
    """Sutherland-Hodgman clipping without outward epsilon inflation."""
    if len(poly) == 0:
        return np.empty((0,2))
    out = []
    for p, q in zip(poly, np.roll(poly,-1,axis=0)):
        pp, qq = float(a@p-b), float(a@q-b)
        pin, qin = pp <= 0., qq <= 0.
        if pin:
            out.append(p)
        if pin != qin:
            out.append(p+(q-p)*(pp/(pp-qq)))
    return np.asarray(out).reshape((-1,2))


def clipped(face, constraints):
    poly = face['polygon'].copy()
    for a,b in constraints:
        poly = clip_halfspace(poly,a,b)
        if len(poly) == 0:
            break
    return poly


def area(poly):
    if len(poly)<3:
        return 0.
    return abs(float(np.dot(poly[:,0],np.roll(poly[:,1],-1))
                     - np.dot(poly[:,1],np.roll(poly[:,0],-1))))/2


def embedded_constraints(face, occluder):
    aa = occluder['A']@face['basis']
    bb = occluder['b']-occluder['A']@face['center']
    return [(a,float(b)) for a,b in zip(aa,bb)]


def shadow_constraints(face, occluder, direction, ray_start=RAY_START_U):
    """Projection onto face UV of {A(P(u,v)+td)<=b, t>=ray_start}."""
    aa = occluder['A']@face['basis']
    at = occluder['A']@direction
    bb = occluder['b']-occluder['A']@face['center']
    zero, lower, upper = [], [], []
    for a,t,b in zip(aa,at,bb):
        if abs(t)<1e-13:
            zero.append((a,float(b)))
        elif t>0:
            upper.append((a/t,float(b/t)))
        else:
            lower.append((a/t,float(b/t)))
    # -t <= -ray_start, divided by -1: t >= ray_start.
    lower.append((np.array([0.,0.]),float(ray_start)))
    result = list(zero)
    for al,bl in lower:
        for au,bu in upper:
            result.append((au-al,bu-bl))
    return result


def union_area(face, constraint_sets):
    """Finite exact inclusion-exclusion of convex sets clipped to the face."""
    nonempty = [cc for cc in constraint_sets if area(clipped(face,cc))>AREA_TOL_U2*1e-3]
    total = 0.
    for count in range(1,len(nonempty)+1):
        sign = 1. if count%2 else -1.
        for chosen in itertools.combinations(nonempty,count):
            total += sign*area(clipped(face,[ab for cc in chosen for ab in cc]))
    if total < -AREA_TOL_U2 or total > face['area']+AREA_TOL_U2:
        raise AssertionError(('Unstable polygon union area',total,face['area']))
    return float(min(face['area'],max(0.,total)))


def segment_interval(p,q,constraints):
    lo,hi=0.,1.
    for a,b in constraints:
        value=float(a@(q-p));bound=float(b-a@p)
        if abs(value)<1e-13:
            if bound < -1e-12:return None
        elif value>0:
            hi=min(hi,bound/value)
        else:
            lo=max(lo,bound/value)
        if lo>hi+1e-12:return None
    return [max(0.,lo),min(1.,hi)]


def merge_intervals(intervals):
    result=[]
    for lo,hi in sorted(intervals):
        if hi<lo:continue
        if result and lo<=result[-1][1]+1e-12:
            result[-1][1]=max(result[-1][1],hi)
        else:result.append([lo,hi])
    return result


def point_constraints(p,constraints,eps=EPS_U):
    return all(float(a@p)<=b+eps for a,b in constraints)


def ray_blockers(point,direction,solids):
    hits=[]
    for solid in solids:
        lo,hi=RAY_START_U,math.inf
        valid=True
        for a,b in zip(solid['A'],solid['b']):
            rate=float(a@direction);bound=float(b-a@point)
            if abs(rate)<1e-13:
                if bound < -EPS_U:valid=False;break
            elif rate>0:hi=min(hi,bound/rate)
            else:lo=max(lo,bound/rate)
        if valid and hi>=lo-EPS_U:
            hits.append({'object':solid['name'],'enter_t_u':float(lo),'exit_t_u':float(hi),
                         'positive_ray_length_u':max(0.,float(hi-lo))})
    return hits


def region_report(face, named_constraints):
    sets=[c for _,c in named_constraints]
    hidden=union_area(face,sets)
    corners=[]
    for i,p in enumerate(face['polygon']):
        corners.append({'corner':'ABCD'[i], 'face_uv_u':p.tolist(),
            'world_xyz_u':(face['center']+face['basis']@p).tolist(),
            'occluding_objects':[name for name,c in named_constraints if point_constraints(p,c)]})
    edges=[]
    for i,(p,q) in enumerate(zip(face['polygon'],np.roll(face['polygon'],-1,axis=0))):
        segments=[];by_object=[]
        for name,c in named_constraints:
            interval=segment_interval(p,q,c)
            if interval is not None:
                segments.append(interval)
                by_object.append({'object':name,'edge_parameter_interval':interval})
        combined=merge_intervals(segments)
        fraction=sum(hi-lo for lo,hi in combined)
        edges.append({'edge':'ABCD'[i]+'ABCD'[(i+1)%4],
            'length_u':float(np.linalg.norm(q-p)), 'occluded_length_u':float(np.linalg.norm(q-p)*fraction),
            'visible_fraction':float(max(0.,1-fraction)), 'occluded_intervals':combined,
            'occluders':by_object})
    return {'occluded_area_u2':hidden,'visible_area_u2':face['area']-hidden,
        'visible_fraction':(face['area']-hidden)/face['area'],
        'all_area_visible':hidden<=AREA_TOL_U2,
        'all_four_corners_clear':all(not c['occluding_objects'] for c in corners),
        'all_four_edges_clear':all(e['occluded_length_u']<=EPS_U for e in edges),
        'corners':corners,'edges':edges,
        'occluder_polygons_uv':{name:clipped(face,c).tolist() for name,c in named_constraints},
        'occluder_area_before_union_u2':{name:area(clipped(face,c)) for name,c in named_constraints}}


def audit_model(path,views=None):
    path=Path(path);raw=path.read_bytes();model=json.loads(raw)
    if model.get('groups'):
        raise ValueError('Group transforms require separate support; none may be silently ignored.')
    elements={e['name']:e for e in model['elements']}
    solids={name:cube(elements[name]) for name in SELECTED}
    reports={}
    for name in ('breast_R','breast_L'):
        face=face_of(solids[name])
        other=[s for n,s in solids.items() if n!=name]
        physical=region_report(face,[(n,embedded_constraints(face,solids[n])) for n in TORSO])
        for corner in physical['corners']:
            point=np.asarray(corner['world_xyz_u'])
            corner['strictly_inside_objects']=[n for n in TORSO if np.all(solids[n]['A']@point<solids[n]['b']-EPS_U)]
        physical['interpretation']='Includes torso contact as closed-solid intersection; strict inside is separate for corners.'
        rendered={}
        for view,d in (views or DEFAULT_VIEWS).items():
            direction=np.asarray(d,float);direction/=np.linalg.norm(direction)
            cosine=float(face['normal']@direction)
            rr=region_report(face,[(s['name'],shadow_constraints(face,s,direction)) for s in other])
            for corner in rr['corners']:
                corner['ray_blockers']=ray_blockers(np.asarray(corner['world_xyz_u']),direction,other)
                # Direct slab ray check independently cross-checks elimination at corners.
                direct={r['object'] for r in corner['ray_blockers']}
                clipped_names=set(corner['occluding_objects'])
                if direct!=clipped_names:
                    raise AssertionError(('Corner slab/elimination disagreement',view,name,corner['corner'],direct,clipped_names))
            rr.update({'direction_from_surface_to_camera':direction.tolist(),
                'face_normal_dot_camera':cosine,'front_facing':cosine>EPS_U,
                'projected_full_face_area_u2':face['area']*abs(cosine),
                'projected_visible_face_area_u2':(face['area']-rr['occluded_area_u2'])*max(0.,cosine),
                'full_face_gate':cosine>EPS_U and rr['all_area_visible'] and rr['all_four_corners_clear'] and rr['all_four_edges_clear']})
            if cosine<=EPS_U:
                rr['note']='Face is back-facing/edge-on: body-shadow measurements are diagnostic; this view cannot pass.'
            rendered[view]=rr
        reports[name]={'face':'north','face_area_u2':face['area'],
            'normal':face['normal'].tolist(),'face_center_world_u':face['center'].tolist(),
            'UV_basis_columns_world':face['basis'].tolist(),
            'corner_order':'A=(-u,-v), B=(+u,-v), C=(+u,+v), D=(-u,+v); local north face',
            'physical_torso_intersection':physical,'views':rendered}
    return {'model_path':str(path),'model_sha256':hashlib.sha256(raw).hexdigest(),
        'selected_solids':list(SELECTED),'sides':reports}


def sanity_checks():
    """Minimal independent checks of geometric method; no production generator."""
    face={'center':np.array([0.,0.,0.]),'basis':np.array([[1.,0.],[0.,1.],[0.,0.]]),
          'normal':np.array([0.,0.,-1.]),'polygon':np.array([[-1.,-1.],[1.,-1.],[1.,1.],[-1.,1.]]),'area':4.}
    def box(name,lo,hi):
        return cube({'name':name,'from':lo,'to':hi,'origin':[0.,0.,0.]})
    full=box('front',[-2.,-2.,-3.],[2.,2.,-1.])
    behind=box('behind',[-2.,-2.,1.],[2.,2.,3.])
    half=box('left',[-2.,-2.,-3.],[0.,2.,-1.])
    right=box('right',[0.,-2.,-3.],[2.,2.,-1.])
    center=box('center',[-.5,-.5,-3.],[.5,.5,-1.])
    oblique=box('oblique',[-.5,-1.,-2.],[.5,1.,-1.])
    direction=np.array([0.,0.,-1.])
    assert abs(area(clipped(face,shadow_constraints(face,full,direction)))-4.)<1e-10
    assert area(clipped(face,shadow_constraints(face,behind,direction)))<1e-10
    assert abs(area(clipped(face,shadow_constraints(face,half,direction)))-2.)<1e-10
    assert abs(union_area(face,[shadow_constraints(face,half,direction),shadow_constraints(face,right,direction)])-4.)<1e-10
    assert abs(union_area(face,[shadow_constraints(face,full,direction),shadow_constraints(face,half,direction)])-4.)<1e-10
    center_constraints=shadow_constraints(face,center,direction)
    assert abs(area(clipped(face,center_constraints))-1.)<1e-10
    assert all(not point_constraints(p,center_constraints) for p in face['polygon'])
    oblique_direction=np.array([1.,0.,-1.])/math.sqrt(2.)
    assert abs(area(clipped(face,shadow_constraints(face,oblique,oblique_direction)))-1.)<1e-10
    return {'occluder_in_front':True,'occluder_behind':True,'half_face_shadow':True,
            'disjoint_union':True,'overlap_union':True,
            'middle_blocked_with_all_corners_clear':True,'oblique_ray_shadow':True}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('models',nargs='+',type=Path)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--views-json',type=Path,help='JSON object of view name -> 3D camera direction')
    args=p.parse_args()
    views=json.loads(args.views_json.read_text()) if args.views_json else DEFAULT_VIEWS
    result={'method':'Saved cube ZYX geometry; full-face halfspace clipping; positive-ray Fourier-Motzkin elimination; exact finite polygon-union inclusion-exclusion; edge interval unions; corner ray/slab cross-check',
        'tolerance_u':EPS_U,'area_tolerance_u2':AREA_TOL_U2,'positive_ray_start_u':RAY_START_U,
        'camera_directions_input':views,'sanity_checks':sanity_checks(),
        'models':[audit_model(path,views) for path in args.models]}
    dump(args.output,result)
    for row in result['models']:
        s=row['sides']['breast_R']
        print(json.dumps({'model':Path(row['model_path']).name,
            'physically_exposed_fraction':s['physical_torso_intersection']['visible_fraction'],
            'views':{v:{'visible_fraction':rr['visible_fraction'],'corners':rr['all_four_corners_clear'],'full_gate':rr['full_face_gate']} for v,rr in s['views'].items()}}))


if __name__=='__main__':main()
