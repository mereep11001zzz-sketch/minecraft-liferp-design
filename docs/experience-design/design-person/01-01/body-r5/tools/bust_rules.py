#!/usr/bin/env python3
"""BODY-R5 fixed-root small-bust mesh authoring, not a game implementation.

Replace the two breast elements in an explicitly selected adult female source.
All other elements, textures, UUIDs and outliner references stay unchanged.
The mesh vertices are in Blockbench element-local coordinates, with origin zero.
The front is -Z. No pitch/roll rotation is used to change the ridge angle.
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
import math
from collections import Counter
from pathlib import Path
import numpy as np

VERSION = 'P01-01-BODY-R5'
CENTRAL_GAP_U = 0.08
EMBEDDING_U = 0.08
REAR_INSET_U = 0.01
ROOT_TOP_CLEARANCE_U = 0.20
RIDGE_HEIGHT_FRACTION = 0.65
PROJECTION_DOMAIN_U = (0.32, 0.90)
EDGE_ANGLE_DOMAIN_DEGREES = (-15.0, 15.0)
ROOT_KEYS = ('root00', 'root10', 'root11', 'root01')
REAR_KEYS = ('rear00', 'rear10', 'rear11', 'rear01')
RIDGE_KEYS = ('ridge0', 'ridge1')


def clean(values):
    return np.asarray(values, float).round(12).tolist()


def rotation(element):
    x,y,z = np.radians(element.get('rotation', [0.,0.,0.]))
    sx,cx = math.sin(x),math.cos(x)
    sy,cy = math.sin(y),math.cos(y)
    sz,cz = math.sin(z),math.cos(z)
    return (np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
            @ np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
            @ np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]))


def mesh_vertex_map(element):
    """Named world vertices for a native Blockbench mesh (local + origin)."""
    if element.get('type') != 'mesh':
        raise ValueError('mesh_vertex_map requires a native mesh element')
    origin = np.asarray(element.get('origin',[0.,0.,0.]),float)
    mat = rotation(element)
    return {k: origin+mat@np.asarray(v,float) for k,v in element['vertices'].items()}


def mesh_vertices(element):
    """World vertex array, preserving serialized vertex insertion order."""
    return np.asarray(list(mesh_vertex_map(element).values()),float)


def element_vertices(element):
    """World vertices for a cube or a mesh; cubes rotate around their origin."""
    if element.get('type')=='mesh':
        return mesh_vertices(element)
    points=np.asarray(list(itertools.product(*zip(element['from'],element['to']))),float)
    origin=np.asarray(element.get('origin',[0.,0.,0.]),float)
    return (points-origin)@rotation(element).T+origin


def face_polygons(element):
    verts=mesh_vertex_map(element)
    return {name:np.asarray([verts[k] for k in f['vertices']]) for name,f in element['faces'].items()}


def mesh_edges(element):
    """Unique actual mesh edges as pairs of world points, including the ridge."""
    verts=mesh_vertex_map(element); edges=set()
    for face in element['faces'].values():
        ids=face['vertices']
        edges.update(tuple(sorted((a,b))) for a,b in zip(ids,ids[1:]+ids[:1]))
    return [(verts[a],verts[b]) for a,b in sorted(edges)]


def section_polygon(element, axis=0, value=1.0):
    """Actual convex mesh section. Results retain the other two world axes."""
    pts=[]
    for a,b in mesh_edges(element):
        da=a[axis]-value; db=b[axis]-value
        if abs(da)<1e-10: pts.append(a)
        if abs(db)<1e-10: pts.append(b)
        if da*db < -1e-20: pts.append(a+(b-a)*(-da)/(db-da))
    if not pts: return np.empty((0,2))
    other=[i for i in range(3) if i!=axis]
    points=np.unique(np.round(np.asarray(pts)[:,other],10),axis=0)
    if len(points)<3:return points
    center=points.mean(0)
    angles=np.arctan2(points[:,1]-center[1],points[:,0]-center[0])
    return points[np.argsort(angles)]


def _tile(source, face):
    u0,v0,u1,v1=source['faces'][face]['uv']
    vals=(min(u0,u1),min(v0,v1),max(u0,u1),max(v0,v1))
    if any(abs(x-round(x))>1e-9 for x in vals):
        raise ValueError('R5 mesh reuses only integer source UV tiles')
    return tuple(int(round(v)) for v in vals)


def _quad_uv(keys, rect):
    u0,v0,u1,v1=rect
    return dict(zip(keys,([u0,v0],[u1,v0],[u1,v1],[u0,v1])))


def _area(poly):
    return sum(float(np.linalg.norm(np.cross(poly[i]-poly[0],poly[i+1]-poly[0])))/2 for i in range(1,len(poly)-1))


def _signed_volume(polygons):
    return sum(float(np.dot(poly[0],np.cross(poly[i],poly[i+1])))/6 for poly in polygons for i in range(1,len(poly)-1))


def _make_mesh(source, chest, side, projection, edge_angle_degrees):
    xlo,ylo,zfront=map(float,chest['from']); xhi,chest_yhi,zback=map(float,chest['to'])
    yhi=chest_yhi-ROOT_TOP_CLEARANCE_U
    h=yhi-ylo; depth=zback-zfront; cx=(xlo+xhi)/2
    if min(h,depth,xhi-xlo)<=0: raise ValueError('Chest dimensions must be positive')
    if depth <= EMBEDDING_U+0.10:
        raise ValueError('Rib depth cannot contain the fixed .08u collar plus .10u rear clearance')
    x0,x1=(cx+CENTRAL_GAP_U/2,xhi) if side=='R' else (xlo,cx-CENTRAL_GAP_U/2)
    w=x1-x0
    if min(w,h)<=2*REAR_INSET_U: raise ValueError('Root dimensions cannot contain the inset rear ring')
    signed_angle=edge_angle_degrees if side=='R' else -edge_angle_degrees
    center_y=ylo+RIDGE_HEIGHT_FRACTION*h
    half_rise=w*math.tan(math.radians(signed_angle))/2
    if not ylo+0.04 <= center_y-abs(half_rise) <= center_y+abs(half_rise) <= yhi-0.04:
        raise ValueError('Requested ridge slope leaves the fixed root height')
    vs={
      'root00':[x0,ylo,zfront], 'root10':[x1,ylo,zfront],
      'root11':[x1,yhi,zfront], 'root01':[x0,yhi,zfront],
      'rear00':[x0+REAR_INSET_U,ylo+REAR_INSET_U,zfront+EMBEDDING_U],
      'rear10':[x1-REAR_INSET_U,ylo+REAR_INSET_U,zfront+EMBEDDING_U],
      'rear11':[x1-REAR_INSET_U,yhi-REAR_INSET_U,zfront+EMBEDDING_U],
      'rear01':[x0+REAR_INSET_U,yhi-REAR_INSET_U,zfront+EMBEDDING_U],
      'ridge0':[x0,center_y-half_rise,zfront-projection],
      'ridge1':[x1,center_y+half_rise,zfront-projection],
    }
    # A nonhorizontal ridge makes the apparent upper/lower quads non-planar.
    # Use the convex diagonal on each side; at angle zero both choices coincide.
    if signed_angle>=0:
        upper=[['root01','ridge0','ridge1'],['root01','ridge1','root11']]
        lower=[['root00','root10','ridge0'],['root10','ridge1','ridge0']]
    else:
        upper=[['root11','ridge1','ridge0'],['root11','ridge0','root01']]
        lower=[['root10','root00','ridge1'],['root00','ridge0','ridge1']]
    raw=[('upper_a',upper[0]),('upper_b',upper[1]),('lower_a',lower[0]),('lower_b',lower[1]),
      ('side_xlow',['root00','root01','ridge0']),('side_xhigh',['root10','ridge1','root11']),
      ('collar_bottom',['root00','rear00','rear10','root10']),
      ('collar_xhigh',['root10','rear10','rear11','root11']),
      ('collar_top',['root11','rear11','rear01','root01']),
      ('collar_xlow',['root01','rear01','rear00','root00']),
      ('back',['rear00','rear01','rear11','rear10'])]
    # Visible faces reuse the old four lateral tiles without overlap.
    upmap=_quad_uv(['root01','root11','ridge1','ridge0'],_tile(source,'north'))
    lomap=_quad_uv(['ridge0','ridge1','root10','root00'],_tile(source,'south'))
    sides={
      'side_xlow':dict(zip(['root00','root01','ridge0'],
           [[_tile(source,'west')[0],_tile(source,'west')[3]],
            [_tile(source,'west')[0],_tile(source,'west')[1]],
            [_tile(source,'west')[2],_tile(source,'west')[1]]])),
      'side_xhigh':dict(zip(['root10','ridge1','root11'],
           [[_tile(source,'east')[0],_tile(source,'east')[3]],
            [_tile(source,'east')[2],_tile(source,'east')[1]],
            [_tile(source,'east')[0],_tile(source,'east')[1]]])),
    }
    u0,v0,u1,v1=_tile(source,'up')
    if u1-u0<2 or v1-v0<2: raise ValueError('Original upper UV tile must have at least 2x2 integer pixels')
    um=(u0+u1)//2; vm=(v0+v1)//2
    collar_tiles=[(u0,v0,um,vm),(um,v0,u1,vm),(um,vm,u1,v1),(u0,vm,um,v1)]
    centroid=np.asarray(list(vs.values())).mean(0)
    faces={}; uv_records=[]
    for name,keys in raw:
        if name.startswith('upper_'):uv={k:upmap[k] for k in keys}; tile='north'
        elif name.startswith('lower_'):uv={k:lomap[k] for k in keys};tile='south'
        elif name in sides:uv=sides[name];tile='west' if name=='side_xlow' else 'east'
        elif name.startswith('collar_'):
            idx=['collar_bottom','collar_xhigh','collar_top','collar_xlow'].index(name)
            uv=_quad_uv(keys,collar_tiles[idx]);tile='up quarter '+str(idx+1)
        else:uv=_quad_uv(keys,_tile(source,'down'));tile='down'
        points=np.asarray([vs[k] for k in keys],float)
        normal=np.cross(points[1]-points[0],points[2]-points[0])
        if np.dot(normal,points.mean(0)-centroid)<0:keys=list(reversed(keys))
        faces[name]={'vertices':keys,'uv':{k:uv[k] for k in keys},'texture':source['faces']['north'].get('texture',0)}
        uv_records.append({'face':name,'source_tile':tile,'vertices':keys,'uv':faces[name]['uv'],'hidden_inside_chest':name.startswith('collar_') or name=='back'})
    result={
      'name':source['name'],'type':'mesh','uuid':source['uuid'],
      'origin':[0.,0.,0.],'rotation':[0.,0.,0.],
      'color':source.get('color',0),'visibility':source.get('visibility',True),
      'export':source.get('export',True),'shading':'flat',
      'vertices':{k:clean(v) for k,v in vs.items()},'faces':faces,
    }
    areas={k:_area(p) for k,p in face_polygons(result).items()}
    collar_vol=EMBEDDING_U/6*(w*h+4*(w-REAR_INSET_U)*(h-REAR_INSET_U)+(w-2*REAR_INSET_U)*(h-2*REAR_INSET_U))
    record={
      'name':source['name'],'uuid':source['uuid'],'element_type_before':source.get('type','cube'),
      'element_type_after':'mesh','vertex_count':10,'face_count':11,
      'root_vertex_keys':list(ROOT_KEYS),'rear_vertex_keys':list(REAR_KEYS),'ridge_vertex_keys':list(RIDGE_KEYS),
      'root_rectangle_u':[x0,x1,ylo,yhi,zfront],
      'root_dimensions_u':[w,h],'root_area_u2':w*h,
      'root_top_clearance_u':ROOT_TOP_CLEARANCE_U,'chest_height_u':chest_yhi-ylo,
      'rear_embedding_u':EMBEDDING_U,'rear_ring_inset_xy_u':REAR_INSET_U,
      'ridge_center_y_u':center_y,'ridge_height_fraction':RIDGE_HEIGHT_FRACTION,
      'front_projection_u':projection,'outer_rise_angle_degrees':edge_angle_degrees,
      'model_x_slope_degrees':signed_angle,'ridge_endpoints_u':[clean(vs[k]) for k in RIDGE_KEYS],
      'ridge_length_u':float(np.linalg.norm(np.asarray(vs['ridge1'])-vs['ridge0'])),
      'front_projected_area_u2':w*h,
      'side_projected_area_u2':projection*(h/2+abs(half_rise)),
      'exposed_surface_area_u2':sum(v for k,v in areas.items() if not k.startswith('collar_') and k!='back'),
      'mesh_volume_u3':_signed_volume(list(face_polygons(result).values())),
      'embedded_collar_volume_u3':collar_vol,
      'face_areas_u2':areas,'uv_faces':uv_records,
      'note':'Same fixed root and projection. Ridge angle changes ridge length, lateral projection, exposed area and enclosed volume.'
    }
    return result,record


def apply_bust_mesh(model, projection=.64, edge_angle_degrees=15):
    """Return (copied model, measured authoring record).

    Explicit R5 small-bust proposal only. The selected source must have exactly
    two cube breast elements and an unrotated chest. Existing standard/large
    records are comparison references and must not be passed implicitly.
    Projection accepts [.32,.90] u; the edge angle accepts [-15,+15] degrees.
    A positive angle raises the OUTER ridge end in both mirrored halves.
    """
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) for v in (projection,edge_angle_degrees)):
        raise ValueError('Projection and ridge angle must be real numeric values, not bool or strings')
    projection=float(projection);angle=float(edge_angle_degrees)
    if not all(math.isfinite(v) for v in (projection,angle)):
        raise ValueError('Projection and ridge angle must be finite')
    if not PROJECTION_DOMAIN_U[0]<=projection<=PROJECTION_DOMAIN_U[1]:
        raise ValueError('R5 projection domain is [.32,.90]u; no silent clamping')
    if not EDGE_ANGLE_DOMAIN_DEGREES[0]<=angle<=EDGE_ANGLE_DOMAIN_DEGREES[1]:
        raise ValueError('R5 front-view ridge-angle domain is [-15,+15] degrees; no silent clamping')
    j=copy.deepcopy(model);elements={e['name']:e for e in model['elements']}
    if not all(n in elements for n in ('chest','breast_R','breast_L')):
        raise ValueError('R5 small-bust source requires chest and two breast elements')
    chest=elements['chest']
    if max(abs(float(v)) for v in chest.get('rotation',[0,0,0]))>1e-9:
        raise ValueError('Apply R5 mesh before static chest posture rotation')
    if any(elements[n].get('type','cube')!='cube' for n in ('breast_R','breast_L')):
        raise ValueError('An R5 mesh is not an R4 source; do not apply the replacement twice')
    replacements={};parts=[]
    for side in ('R','L'):
        name='breast_'+side
        replacements[name],rec=_make_mesh(elements[name],chest,side,projection,angle)
        parts.append(rec)
    j['elements']=[replacements.get(e['name'],e) for e in j['elements']]
    j.setdefault('meta',{})['model_format']='free'
    record={
      'version':VERSION,'rule':'fixed-rib-root/front-ridge/one-piece-inset-collar',
      'inputs':{'projection_u':projection,'edge_angle_degrees':angle},
      'source_bust_control_semantics':'Explicit shallow-mesh proposal, not a replacement of standard/large presets',
      'element_count_before':len(model['elements']),'element_count_after':len(j['elements']),
      'cube_count_after':sum(e.get('type','cube')=='cube' for e in j['elements']),
      'mesh_count_after':sum(e.get('type')=='mesh' for e in j['elements']),
      'central_gap_u':CENTRAL_GAP_U,'no_added_elements':True,'no_gap_filler_box':True,
      'other_elements_preserved':all(a==b for a,b in zip(model['elements'],j['elements']) if not a['name'].startswith('breast_')),
      'textures_preserved':model.get('textures')==j.get('textures'),
      'outliner_preserved':model.get('outliner')==j.get('outliner'),
      'parts':parts,
    }
    errors=audit_bust_mesh(j,record,source_model=model)
    if errors:raise AssertionError(json.dumps(errors,ensure_ascii=False))
    return j,record


def audit_bust_mesh(model, record, source_model=None):
    """Checks the serialized mesh, independent of _make_mesh's face builder."""
    errors=[];es={e['name']:e for e in model['elements']};chest=es['chest']
    lo=np.asarray(chest['from'],float);hi=np.asarray(chest['to'],float)
    width,height=model['resolution']['width'],model['resolution']['height']
    eps=2e-8
    for rr in record['parts']:
        el=es[rr['name']];vm=mesh_vertex_map(el);pts=np.asarray(list(vm.values()))
        label=rr['name'];polys=face_polygons(el);incidence=Counter();directed=Counter()
        if el.get('rotation') != [0.,0.,0.]:errors.append(label+': unexpected whole-element rotation')
        if len(vm)!=10 or len(polys)!=11:errors.append(label+': topology count changed')
        if abs(lo[2]-pts[:,2].min()-record['inputs']['projection_u'])>eps:errors.append(label+': protrusion mismatch')
        if pts[:,2].max()>hi[2]-.10+eps:errors.append(label+': back protrusion/rear clearance')
        if pts[:,1].min()<lo[1]-eps or pts[:,1].max()>hi[1]+eps:errors.append(label+': y outside rib limits')
        front=[k for k,p in vm.items() if abs(p[2]-pts[:,2].min())<eps]
        if set(front)!=set(RIDGE_KEYS):errors.append(label+': frontmost set is not the named single edge')
        roots=np.asarray([vm[k] for k in ROOT_KEYS]);back=np.asarray([vm[k] for k in REAR_KEYS])
        if np.max(np.abs(roots[:,2]-lo[2]))>eps:errors.append(label+': root front plane not exact')
        if abs(roots[:,1].min()-lo[1])>eps:errors.append(label+': bottom root gap')
        if abs(roots[:,1].max()-(hi[1]-ROOT_TOP_CLEARANCE_U))>eps:errors.append(label+': fixed upper root clearance changed')
        outer=roots[:,0].max() if label.endswith('_R') else roots[:,0].min()
        if abs(outer-(hi[0] if label.endswith('_R') else lo[0]))>eps:errors.append(label+': side root gap')
        if np.max(np.abs(back[:,2]-(lo[2]+EMBEDDING_U)))>eps:errors.append(label+': collar depth changed')
        if not np.all(back[:,0]>lo[0]+eps) or not np.all(back[:,0]<hi[0]-eps):errors.append(label+': coplanar/outside collar side')
        if not np.all(back[:,1]>lo[1]+eps) or not np.all(back[:,1]<hi[1]-eps):errors.append(label+': coplanar/outside collar bottom/top')
        actualangle=math.degrees(math.atan2(vm['ridge1'][1]-vm['ridge0'][1],vm['ridge1'][0]-vm['ridge0'][0]))
        target=record['inputs']['edge_angle_degrees']*(1 if label.endswith('_R') else -1)
        if abs(actualangle-target)>eps:errors.append(label+': frontal ridge slope mismatch')
        for fname,face in el['faces'].items():
            keys=face['vertices'];poly=polys[fname]
            if _area(poly)<=1e-9:errors.append(label+'/'+fname+': degenerate face')
            normal=np.cross(poly[1]-poly[0],poly[2]-poly[0]);nn=np.linalg.norm(normal)
            if len(keys)>3 and max(abs(np.dot(p-poly[0],normal/nn)) for p in poly)>eps:errors.append(label+'/'+fname+': nonplanar quad')
            # All faces should face away from the solid's interior mean point.
            if np.dot(normal,poly.mean(0)-pts.mean(0))<=0:errors.append(label+'/'+fname+': inward winding')
            if all(k in front for k in keys):errors.append(label+'/'+fname+': broad frontmost face')
            for a,b in zip(keys,keys[1:]+keys[:1]):incidence[tuple(sorted((a,b)))]+=1;directed[(a,b)]+=1
            uvs=np.asarray([face['uv'][k] for k in keys],float)
            if np.max(abs(uvs-np.round(uvs)))>eps:errors.append(label+'/'+fname+': fractional UV')
            if np.any(uvs<0) or np.any(uvs[:,0]>width) or np.any(uvs[:,1]>height):errors.append(label+'/'+fname+': UV outside atlas')
            uvarea=abs(float(np.sum(uvs[:,0]*np.roll(uvs[:,1],-1)-uvs[:,1]*np.roll(uvs[:,0],-1))))/2
            if uvarea<=0:errors.append(label+'/'+fname+': degenerate UV')
        if any(n!=2 for n in incidence.values()):errors.append(label+': open/nonmanifold edge')
        if any(directed[(b,a)]!=1 for a,b in directed):errors.append(label+': inconsistent edge winding')
        if len(vm)-len(incidence)+len(polys)!=2:errors.append(label+': Euler characteristic is not 2')
        if _signed_volume(list(polys.values()))<=0:errors.append(label+': nonpositive signed volume')
        if incidence[tuple(sorted(RIDGE_KEYS))]!=2:errors.append(label+': ridge not a shared real mesh edge')
    left=mesh_vertices(es['breast_L']);right=mesh_vertices(es['breast_R'])
    if abs(right[:,0].min()-left[:,0].max()-CENTRAL_GAP_U)>eps:errors.append('central separation changed')
    if source_model:
        src={e['name']:e for e in source_model['elements']}
        if set(src)!=set(es):errors.append('element names/count changed')
        for name,ob in es.items():
            if name not in ('breast_R','breast_L') and ob!=src[name]:errors.append(name+': unrelated element changed')
        for key in ('textures','outliner','groups','resolution'):
            if model.get(key)!=source_model.get(key):errors.append(key+': source data changed')
    return errors


def finite_probes(output_path=None):
    """336 finite saved-source probes: four contexts, three poses, 4p x 7 angles."""
    root=Path(__file__).resolve().parents[1];prior=root.parent/'body-r4'
    contexts=['F-bust-small','F-thin-bust-small','F-lean-bust-small','F-thinlean-fit-current']
    rows=[];sources=[];failures=[]
    for cid,pose in itertools.product(contexts,('measurement','T','seat')):
        path=prior/'models'/f'{cid}__{pose}.bbmodel'
        raw=path.read_bytes();model=json.loads(raw)
        sources.append({'case_id':cid,'pose':pose,'path':str(path.relative_to(root.parent)),
                        'sha256':hashlib.sha256(raw).hexdigest()})
        fixed=None
        for projection,angle in itertools.product((.32,.48,.64,.90),(-15,-10,-5,0,5,10,15)):
            result,record=apply_bust_mesh(model,projection,angle)
            errors=audit_bust_mesh(result,record,model)
            roots=[rr['root_rectangle_u'] for rr in record['parts']]
            if fixed is None:fixed=roots
            if roots!=fixed:errors.append('fixed-root invariant changed between p/angle probes')
            rows.append({'case_id':cid,'pose':pose,'projection_u':projection,'edge_angle_degrees':angle,
                         'pass':not errors,'errors':errors,
                         'rear_clearance_u':min(float(next(e for e in model['elements'] if e['name']=='chest')['to'][2]) - float(mesh_vertices(e)[:,2].max()) for e in result['elements'] if e.get('type')=='mesh')})
            if errors:failures.append(rows[-1])
    rejected=[]
    sample=json.loads((prior/'models/F-bust-small__measurement.bbmodel').read_text())
    for p,a in ((.31,0),(.91,0),(.64,-15.01),(.64,15.01),(float('nan'),0),(.64,float('inf')),(True,0),(.64,True),('0.64',0),(.64,'15')):
        try:apply_bust_mesh(sample,p,a)
        except ValueError as exc:rejected.append({'projection':str(p),'edge_angle':str(a),'reason':str(exc)})
        else:failures.append({'invalid_input_accepted':[str(p),str(a)]})
    result={'version':VERSION,'status':'PASS' if not failures else 'FAIL','probe_count':len(rows),
       'part_mesh_count':2*len(rows),'source_model_count':len(sources),'sources':sources,
       'invariants':['root front plane and full side/bottom attachment','fixed p with angle','single real frontmost edge',
         'no back protrusion','closed outward-wound planar-face mesh','integer nondegenerate in-range UV',
         'same original textures and all unrelated elements','root rectangle fixed across p and angle'],
       'finite_scope_note':'Finite measurement/T/seat saved-source cases only; not a claim covering every continuous input combination or animation. Separate rigid-posture diagnostics retain forward-lean and braced as inadmissible because of upper-arm overlap.',
       'rejected_invalid_inputs':rejected,'failures':failures,'probes':rows}
    if output_path is not None:
        Path(output_path).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result


if __name__=='__main__':
    destination=Path(__file__).resolve().parents[1]/'proof/bust-probes.json'
    result=finite_probes(destination)
    print(json.dumps({k:result[k] for k in ('status','probe_count','part_mesh_count','source_model_count','failures')},ensure_ascii=False))
