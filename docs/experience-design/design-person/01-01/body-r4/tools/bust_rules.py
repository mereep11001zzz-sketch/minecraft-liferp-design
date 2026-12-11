#!/usr/bin/env python3
"""BODY-R4 small-bust fitting and edge-angle authoring.

Applied once to a BODY-R3-derived, skeleton-adjusted upright/T/seat model.
No breast boxes are added. Standard/large source geometry is never changed.
The inputs are normalized appearance controls, not anatomy measurements.
"""
from __future__ import annotations
import copy
import itertools
import math
import numpy as np

VERSION = 'P01-01-BODY-R4'
TILT_EXCURSION_DEGREES = 8.0
FIT_GAP_REDUCTION_FRACTION = .60
FIT_PROJECTION_REDUCTION_U = .06
FIT_LOWER_CLEARANCE_U = .08
REAR_CLEARANCE_U = .10
TOP_CLEARANCE_U = .04
ROOT_EMBEDDING_U = .10


def _clean(value):
    return np.asarray(value, dtype=float).round(12).tolist()


def _rotation(ob):
    x, y, z = np.radians(ob.get('rotation', [0., 0., 0.]))
    sx,cx = math.sin(x),math.cos(x)
    sy,cy = math.sin(y),math.cos(y)
    sz,cz = math.sin(z),math.cos(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]) @ np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]) @ np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])


def _corners(ob):
    origin = np.asarray(ob['origin'], float)
    points = np.array(list(itertools.product(*zip(ob['from'], ob['to']))))
    return (points-origin) @ _rotation(ob).T + origin


def _size(ob):
    return np.asarray(ob['to'], float)-np.asarray(ob['from'], float)


def _front_top(ob):
    origin = np.asarray(ob['origin'], float)
    point = np.array([(ob['from'][0]+ob['to'][0])/2, ob['to'][1], ob['from'][2]])
    return origin + _rotation(ob) @ (point-origin)


def _section_polygon(ob):
    """Convex sagittal section through the midpoint of an X-only box."""
    origin = np.asarray(ob['origin'], float)
    x = (ob['from'][0]+ob['to'][0])/2
    points = np.array([[x,ob['from'][1],ob['from'][2]],
                       [x,ob['to'][1],ob['from'][2]],
                       [x,ob['to'][1],ob['to'][2]],
                       [x,ob['from'][1],ob['to'][2]]])
    return ((points-origin) @ _rotation(ob).T + origin)[:,[1,2]]


def _clip(poly, axis, limit, lower):
    if not len(poly): return np.empty((0,2))
    out=[]
    def inside(p): return p[axis]>=limit-1e-12 if lower else p[axis]<=limit+1e-12
    prev=poly[-1]; pin=inside(prev)
    for cur in poly:
        cin=inside(cur)
        if cin != pin:
            t=(limit-prev[axis])/(cur[axis]-prev[axis])
            out.append(prev+t*(cur-prev))
        if cin:out.append(cur)
        prev=cur;pin=cin
    return np.asarray(out, float).reshape((-1,2))


def attachment_metrics(ob, chest):
    """Measure the actual rotated solid, including its chest-front section."""
    pts=_corners(ob);poly=_section_polygon(ob);clipped=poly.copy()
    for axis,lo,hi in [(0,chest['from'][1],chest['to'][1]),(1,chest['from'][2],chest['to'][2])]:
        clipped=_clip(clipped,axis,lo,True);clipped=_clip(clipped,axis,hi,False)
    area=abs(float(np.sum(clipped[:,0]*np.roll(clipped[:,1],-1)-clipped[:,1]*np.roll(clipped[:,0],-1))))/2 if len(clipped)>=3 else 0.
    contactx=max(0.,min(ob['to'][0],chest['to'][0])-max(ob['from'][0],chest['from'][0]))
    z=chest['from'][2];ys=[]
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        if abs(a[1]-z)<1e-10:ys.append(float(a[0]))
        if (a[1]-z)*(b[1]-z)<0:
            ys.append(float(a[0]+(z-a[1])/(b[1]-a[1])*(b[0]-a[0])))
    rootlo=max(min(ys),chest['from'][1]) if ys else None
    roothi=min(max(ys),chest['to'][1]) if ys else None
    rootheight=max(0.,roothi-rootlo) if ys else 0.
    return {
      'local_dimensions_u':_clean(_size(ob)),
      'rotation_x_degrees':float(ob['rotation'][0]),
      'front_projection_u':float(chest['from'][2]-pts[:,2].min()),
      'rear_clearance_u':float(chest['to'][2]-pts[:,2].max()),
      'top_clearance_u':float(chest['to'][1]-pts[:,1].max()),
      'lowest_front_clearance_above_rib_bottom_u':float(pts[:,1].min()-chest['from'][1]),
      'chest_front_contact_y_u':[rootlo,roothi] if ys else None,
      'chest_front_contact_height_u':rootheight,
      'chest_front_contact_width_u':contactx,
      'embedded_section_area_u2':area,
      'embedded_volume_u3':area*contactx,
      'world_bbox_u':[_clean(pts.min(0)),_clean(pts.max(0))],
      'section_yz_u':_clean(poly),
    }


def apply_bust(model, sex, age, parameters):
    """Return (copied_model, record), preserving geometry for zero new inputs.

    parameters: bust in [-1,1], bust_fit in [0,1], bust_tilt in [-1,1].
    Unrelated authoring axes are ignored. Nonzero fit/tilt is only specified
    for the 25-year female, negative-bust domain. A refusal gives its geometric
    reason instead of silently changing the request.
    """
    bust=float(parameters.get('bust',0.))
    fit=float(parameters.get('bust_fit',0.))
    tilt=float(parameters.get('bust_tilt',0.))
    if not all(math.isfinite(x) for x in (bust,fit,tilt)):
        raise ValueError('bust, bust_fit and bust_tilt must be finite')
    if not -1<=bust<=1 or not 0<=fit<=1 or not -1<=tilt<=1:
        raise ValueError('bust [-1,1], bust_fit [0,1], bust_tilt [-1,1]; no silent clamping')
    j=copy.deepcopy(model)
    record={'version':VERSION,'inputs':{'bust':bust,'bust_fit':fit,'bust_tilt':tilt},
            'applied':bool(fit or tilt),'box_count_before':len(model['elements']),
            'box_count_after':len(j['elements']),'no_added_boxes':True,
            'source_dimensions_preserved':'width and local height; only hidden support depth may be capped',
            'parts':[]}
    if not fit and not tilt:
        record['zero_input_geometry_identity']=True
        record['note']='No operation: current attachment, gap, angle and support retained exactly.'
        return j,record
    if sex!='F' or float(age)!=25 or bust>=0:
        raise ValueError('bust_fit/bust_tilt are defined only for adult female age25 with bust < 0; standard and large unchanged')
    elements={e['name']:e for e in j['elements']}
    source={e['name']:e for e in model['elements']}
    chest=elements['chest']
    if np.max(np.abs(chest.get('rotation',[0,0,0])))>1e-8:
        raise ValueError('Apply bust rule before static posture rotation; chest must be unrotated')
    t=-bust;weight=t*fit
    scaleh=(chest['to'][1]-chest['from'][1])/3.6
    oldgap=source['breast_R']['from'][0]-source['breast_L']['to'][0]
    gap=oldgap*(1-FIT_GAP_REDUCTION_FRACTION*weight)
    if gap<=.02:raise ValueError('small-bust fit would remove the positive central gap')
    record.update(smallness=t,fit_effective=weight,central_gap_before_u=oldgap,
                  central_gap_after_u=gap,angle_delta_degrees=-TILT_EXCURSION_DEGREES*t*tilt)
    rear_margin=min(REAR_CLEARANCE_U,.10*(chest['to'][2]-chest['from'][2]))
    top_margin=TOP_CLEARANCE_U*scaleh
    for side,sign in [('R',1),('L',-1)]:
        ob=elements['breast_'+side];old=source[ob['name']]
        if abs(old['rotation'][1])+abs(old['rotation'][2])>1e-8:
            raise ValueError('small-bust fitting expects pure X source rotation')
        oldmetric=attachment_metrics(old,chest);oldangle=float(old['rotation'][0])
        angle=oldangle-TILT_EXCURSION_DEGREES*t*tilt
        if not -70<angle<-.1:raise ValueError('requested small-bust angle outside analytic mounting domain (-70,-.1) degrees')
        a=math.radians(-angle);sin,cos=math.sin(a),math.cos(a)
        width,height,depth=_size(old)
        anchor=_front_top(old)
        before_floor=oldmetric['world_bbox_u'][0][1]
        target_floor=chest['from'][1]+FIT_LOWER_CLEARANCE_U*scaleh
        floor=before_floor*(1-weight)+target_floor*weight
        projection=oldmetric['front_projection_u']-FIT_PROJECTION_REDUCTION_U*weight
        if projection<.20:raise ValueError('small-bust mounting would erase the modest forward projection')
        # Angle changes keep both the frontmost projection and lowest front
        # point fixed. Root alignment changes those two only through `fit`.
        anchor[1]=floor+height*cos;anchor[2]=chest['from'][2]-projection
        dx=sign*(gap-oldgap)/2
        x0=old['from'][0]+dx;x1=old['to'][0]+dx
        anchor[0]=(x0+x1)/2
        rear_limit=(chest['to'][2]-rear_margin-anchor[2]-height*sin)/cos
        top_limit=(chest['to'][1]-top_margin-anchor[1])/sin
        support=min(float(depth),rear_limit,top_limit)
        minimum_support=(projection+ROOT_EMBEDDING_U)/cos
        if support<minimum_support-1e-9:
            raise ValueError(f'{ob["name"]}: root support {support:.6f}u cannot embed {ROOT_EMBEDDING_U}u without crossing chest top/back; need {minimum_support:.6f}u')
        ob['origin']=_clean(anchor)
        ob['from']=_clean([x0,anchor[1]-height,anchor[2]])
        ob['to']=_clean([x1,anchor[1],anchor[2]+support])
        ob['rotation']=[round(angle,12),0.,0.]
        metric=attachment_metrics(ob,chest)
        if metric['rear_clearance_u']<rear_margin-1e-8 or metric['top_clearance_u']<top_margin-1e-8:
            raise AssertionError('analytical small-bust root cap failed')
        if metric['chest_front_contact_height_u']<.08 or metric['embedded_volume_u3']<=0:
            raise ValueError('small-bust root does not make a positive-area intersection with the rib cage')
        if abs(metric['front_projection_u']-projection)>1e-8:
            raise AssertionError('angle changed the controlled forward projection')
        record['parts'].append({'name':ob['name'],'before':oldmetric,'after':metric,
             'front_top_anchor_before_u':_clean(_front_top(old)),
             'front_top_anchor_after_u':_clean(anchor),
             'translation_to_center_u':dx,'local_width_error_u':float(_size(ob)[0]-width),
             'local_height_error_u':float(_size(ob)[1]-height),
             'lowest_front_y_target_u':floor,'projection_target_u':projection,
             'rear_support_cap_u':float(depth)-support,'support_depth_u':support,
             'minimum_embedded_support_depth_u':minimum_support,
             'rear_limit_local_depth_u':rear_limit,'top_limit_local_depth_u':top_limit,
             'required_rear_clearance_u':rear_margin,'required_top_clearance_u':top_margin})
    return j,record
