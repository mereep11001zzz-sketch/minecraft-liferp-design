#!/usr/bin/env python3
"""BODY-R3 authoring deltas applied to saved BODY-R2 models only.

The skeletal input parameters are immutable. Chest/arm surface thickness and
fat envelopes are visual dimensions, not strength or body-fat percentages.
No all-case generation is performed and no existing edition is written.
"""
from __future__ import annotations
import copy, math, sys
from pathlib import Path
import numpy as np

EDITION=Path(__file__).resolve().parents[1]
R2=EDITION.parent/'body-r2'
R1=EDITION.parent/'body-r1'
sys.path.insert(0,str(R2/'tools'))
import review_rules as r2
base=r2.base
legacy=r2.legacy
AXES=r2.AXES
VERSION='P01-01-BODY-R3'
BASE_COMMIT='bcd6fd3b6f571a9861508a8c9052da143069b232'

def split(value,negative,positive):
    return value*(positive if value>=0 else negative)

def translate(part,delta):
    for k in ('from','to','origin'):
        part[k]=base.clean(np.asarray(part[k],float)+delta)

def width(part,delta):
    part['from'][0]=round(part['from'][0]-delta/2,12)
    part['to'][0]=round(part['to'][0]+delta/2,12)

def depth(part,front,back):
    part['from'][2]=round(part['from'][2]-front,12)
    part['to'][2]=round(part['to'][2]+back,12)

def apply_saved(source,case,pose):
    """Edit one saved case/pose, preserving identities and all unaffected parts.

All additions below are deltas relative to the saved R2 model. Existing R2
muscle/fat contributions remain; these terms strengthen their visual reading.
The visible breast geometry is not scaled by chest-width muscle changes.
"""
    p=case['parameters'];sex=case['sex'];age=case['age']
    if any(not math.isfinite(float(v)) or abs(v)>1 for v in p.values()):
        raise ValueError('nonfinite or out-of-range input')
    j=copy.deepcopy(source);e=base.elems(j);old=base.elems(source)
    a=base.age_values(sex,age);g=a['limb']
    me=float(np.interp(age,[0,3,6,10,16,25,100],[.15,.15,.25,.45,.8,1,1]))
    m=float(p.get('muscle',0))*me;f=float(p.get('flesh',0));b=float(p.get('bust',0))
    mp=max(m,0);fp=max(f,0)
    chest_delta=g*split(m,.20,1.20)
    width(e['chest'],chest_delta)
    # Front remains fixed: fat's extra chest depth is placed on the back side.
    depth(e['chest'],0,g*.28*fp)
    width(e['abdomen'],g*split(f,.10,.90))
    depth(e['abdomen'],g*split(f,.08,.72),g*split(f,.04,.33))
    width(e['pelvis'],g*split(f,.05,.55))
    depth(e['pelvis'],g*split(f,.03,.30),g*split(f,.03,.25))
    # The extra surface offset is needed only for arms-down measurement.
    # Horizontal T/seat arms already clear the abdomen; translating their
    # shoulder roots farther out would create a gap at the chest.
    arm_shift=chest_delta/2+(g*.50*fp if pose=='measurement' else 0.)
    upper_extra=g*(split(m,.03,.18)+.08*fp)
    for side,sign in (('R',1),('L',-1)):
        for name,part in e.items():
            if name.startswith('arm_'+side+'_') or name.startswith('hand_'+side+'_'):
                translate(part,np.array([sign*arm_shift,0,0]))
        upper=e['arm_'+side+'_upper']
        width(upper,upper_extra)
        depth(upper,upper_extra/2,upper_extra/2)
        thigh=e['leg_'+side+'_thigh']
        # Keep the inner thigh edge and original hip/knee/foot anchors fixed.
        field='to' if sign>0 else 'from'
        thigh[field][0]=round(thigh[field][0]+sign*g*.10*fp,12)
        depth(thigh,g*split(f,.04,.35),g*split(f,.04,.30))
    # Seat is the existing T-derived measurement fixture; preserve the support
    # reference and add only the lift required by this depth delta.
    lift=0.
    if pose=='seat':
        before=max(0.,float(base.size(old['leg_R_thigh'])[2]/2-base.size(old['pelvis'])[1]))
        # Front/back depth additions are asymmetric. At +90deg the thigh's
        # frontward addition raises its top by .35*f, not half total .325*f.
        thigh_top=max(float(base.corners(e['leg_'+s+'_thigh'])[:,1].max()) for s in ('R','L'))
        neutral_abdomen_bottom=float(base.corners(old['abdomen'])[:,1].min())-before
        after=max(0.,thigh_top-neutral_abdomen_bottom)
        lift=after-before
        if abs(lift)>1e-12:
            for name,part in e.items():
                if not name.startswith('leg_'):translate(part,np.array([0,lift,0]))
    if b<0:
        if sex!='F' or age!=25:raise ValueError('small-bust rule is adult female only')
        # A shallower small-only rotation exposes a taller front face without
        # approaching standard projection. The front-top anchor is explicit;
        # the entire small box remains above the chest/abdomen seam.
        t=-b;cut=.90*t*a['frame'];chest=e['chest']
        height_scale=float(base.size(chest)[1])/3.6
        for side in ('R','L'):
            ob=e['breast_'+side]
            old_size=base.size(ob);origin=np.array(ob['origin'],float)
            old_front_top=origin+base.rot(ob)@(np.array([origin[0],ob['to'][1],ob['from'][2]])-origin)
            target=np.array([origin[0],chest['to'][1]-.75*height_scale,chest['from'][2]-.70*a['frame']])
            anchor=old_front_top*(1-t)+target*t
            new_h=float(old_size[1]*(1-t)+2.4*height_scale*t)
            new_d=float(old_size[2]*(1-t)+1.9*a['frame']*t)
            x0=ob['from'][0]+(cut if side=='L' else 0)
            x1=ob['to'][0]-(cut if side=='R' else 0)
            ob['origin']=base.clean([(x0+x1)/2,anchor[1],anchor[2]])
            ob['from']=base.clean([x0,anchor[1]-new_h,anchor[2]])
            ob['to']=base.clean([x1,anchor[1],anchor[2]+new_d])
            ob['rotation']=[round(float(ob['rotation'][0]*(1-t)-20*t),12),0,0]
    # Existing R2 rear containment and knee correction remain valid without
    # reapplying bust multipliers. Chest back shrink is at most .04u, so cap
    # support only if that specific transformed model needs it.
    corrections=[]
    if sex=='F':
        for side in ('R','L'):
            ob=e['breast_'+side]
            rear=float(base.corners(ob)[:,2].max())
            margin=min(.10*a['frame'],.10*float(base.size(e['chest'])[2]))
            excess=max(0.,rear-(e['chest']['to'][2]-margin))
            if excess>1e-9:
                # Preserve all standard/large visible faces; only support rear
                # is shortened if chest's negative-fat back delta needs it.
                cut=excess/math.cos(math.radians(ob['rotation'][0]))
                ob['to'][2]=round(ob['to'][2]-cut,12)
                corrections.append({'part':ob['name'],'rear_support_cut_u':cut})
    edits=base.geometry_delta(source,j)
    details={'muscle_effective':m,'flesh':f,'bust':b,
             'chest_width_added_u':chest_delta,'arm_surface_attachment_shift_each_side_u':arm_shift,
             'upper_arm_cross_section_added_u':upper_extra,'seat_upper_lift_added_u':lift,
             'small_bust_outer_cut_u':.90*(-b)*a['frame'] if b<0 else 0.,
             'small_bust_target':{'width_u':2.2,'height_u':2.4,'depth_u':1.9,'rotation_x_degrees':-20,
                                 'front_projection_u':.70,'front_top_below_chest_top_u':.75} if b<0 else None,
             'rear_support_corrections':corrections,'geometry_changes':edits,
             'skeletal_input_unchanged':True,'pose_angles_unchanged':True}
    return j,details

def extended_layout(models):
    """Retain R2 slots; reserve only newly oversized faces in extra rows."""
    layout=copy.deepcopy(r2.read(R2/'data/atlas-layout.json'));demand={}
    for model in models:
        for ob in model['elements']:
            for face in base.FACES:
                key=ob['name']+'.'+face
                wh=(8,8) if key=='head.north' else tuple(base.pixel_budget(v) for v in base.face_size(ob,face))
                cap=layout['slots'][key]['max_px']
                if any(w>c for w,c in zip(wh,cap)):
                    demand[key]=[max(wh[i],cap[i],demand.get(key,[0,0])[i]) for i in range(2)]
    x=1;y=layout['height']+1;rowh=0;moved=[]
    for key,wh in sorted(demand.items()):
        w,h=wh
        if x+w+1>layout['width']:x=1;y+=rowh+2;rowh=0
        before=copy.deepcopy(layout['slots'][key])
        layout['slots'][key]={'xy':[x,y],'max_px':[w,h]}
        moved.append({'face':key,'before':before,'after':layout['slots'][key]})
        x+=w+2;rowh=max(rowh,h)
    if moved:layout['height']=int(math.ceil((y+rowh+1)/16))*16
    layout.update(version='BODY-R3-UV3',base_layout='../body-r2/data/atlas-layout.json',
                  retained_source_atlas=[48,160],supplemental_slots=moved)
    return layout

def derive_one(sex,pose='measurement',age=25,**axes):
    """Reproduce one requested case from frozen inputs, for finite probes only.

The batch publisher does not call this function: it edits saved R2 JSON.
This helper lets a reviewer evaluate a new explicit input without invoking
either historical all-case builder or changing an existing saved model.
"""
    if pose not in ('measurement','T','seat','supine'):raise ValueError('unknown pose')
    raw,r2_values=r2.derive(sex,'relaxed_down' if pose=='measurement' and age>=3 else 'open',age,**axes)
    if pose=='seat':raw=base.seat_fixture(raw)
    if pose=='supine':
        upright,record=derive_one(sex,'T',age,**axes)
        return base.supine_fixture(upright),record
    case={'id':'explicit-probe','sex':sex,'age':age,'parameters':copy.deepcopy(axes)}
    revised,record=apply_saved(raw,case,pose)
    return revised,{'r2_parameters_effective':r2_values,'r3_revision':record}
