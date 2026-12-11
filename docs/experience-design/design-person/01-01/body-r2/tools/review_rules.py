#!/usr/bin/env python3
"""BODY-R2 review corrections. Design authoring only; never writes BODY-R1.

The frozen v16/v17 models and all R1 cases are inputs, not regeneration targets.
Breast front faces remain attached at the inherited chest-front offset. Only
the rear support of a rotated cube is shortened when the chest is too thin.
The shin and foot remain fixed; the thigh envelope is minimally corrected at
the knee. Adult bust is a visual control, not a cup size or body-fat estimate.
"""
from __future__ import annotations
import copy, json, math, sys
from pathlib import Path
import numpy as np

EDITION=Path(__file__).resolve().parents[1]
R1=EDITION.parent/'body-r1'
sys.path.insert(0,str(R1/'tools'))
import body_rules as base
import build_models as legacy
import verify_geometry as independent

VERSION='P01-01-BODY-R2'
BASE_COMMIT='1b1ddf46b9752bc152d74cc1edbc707f2b5634db'
AXES=(*base.AXES,'bust')
BREAST_REAR_MARGIN=.10
KNEE_EDGE_MARGIN=.04

def read(path): return json.loads(Path(path).read_text())
def write(path,value): base.write_json(path,value)
def geometry_equal(a,b):
    return all(x[k]==y[k] for x,y in zip(a['elements'],b['elements'])
               for k in ('name','uuid','from','to','origin','rotation'))

def review_corrections(model,sex,age,*,bust=0):
    """Apply only local review edits to an actual saved or newly derived model.

    Front is -Z. Existing source breast rotations are pure X rotations. Trimming
    local +Z changes the rear supporting face, while all local -Z face vertices
    and its rotated visible profile stay exactly fixed. It is not a translation
    of the whole breast and therefore does not alter visible bust projection
    to repair a thin chest. Standard breasts already have >0.1u clearance.
    """
    if not math.isfinite(bust) or abs(bust)>1:raise ValueError('bust outside [-1,1]')
    if bust and (sex!='F' or age!=25):
        raise ValueError('independent bust review is specified for the 25-year female design anchor')
    j=copy.deepcopy(model);e=base.elems(j);a=base.age_values(sex,age)
    edits=[]
    if sex=='F' and a['breast']>0:
        for side in ('R','L'):
            ob=e['breast_'+side];old=copy.deepcopy(ob)
            if bust:
                sy=1+bust*(.08 if bust>=0 else .10)
                sz=1+bust*(.22 if bust>=0 else .28)
                base.relocate(ob,ob['origin'],[1,sy,sz])
            assert abs(ob['rotation'][1])+abs(ob['rotation'][2])<1e-8
            rear_before=float(base.corners(ob)[:,2].max())
            front=float(e['chest']['from'][2]);rear=float(e['chest']['to'][2])
            margin=min(BREAST_REAR_MARGIN*a['frame'],.10*(rear-front))
            excess=max(0.,rear_before-(rear-margin))
            cut=excess/math.cos(math.radians(ob['rotation'][0]))
            if cut>0:
                ob['to'][2]=round(ob['to'][2]-cut,12)
            if base.size(ob)[2]<.20*a['frame']:
                raise ValueError('breast rear support would be thinner than 0.20*frame u')
            if not geometry_equal({'elements':[old]},{'elements':[ob]}):
                edits.append({'element':ob['name'],'operation':'bust dimensions then rear-support cap',
                    'bust':bust,'rear_support_cut_local_z_u':cut,
                    'chest_front_z_u':front,'chest_back_z_u':rear,
                    'rear_before_z_u':rear_before,'rear_after_z_u':float(base.corners(ob)[:,2].max()),
                    'rear_clearance_u':rear-float(base.corners(ob)[:,2].max()),
                    'required_rear_clearance_u':margin,
                    'visible_front_face_preserved_by_cap':True})
    # x-envelope correction applies equally to M10, T and the static seat jig.
    # No shin/foot width or position changes. Source knee/hip Y stay unchanged.
    edge=KNEE_EDGE_MARGIN*a['limb']
    for side in ('R','L'):
        thigh=e[f'leg_{side}_thigh'];shin=e[f'leg_{side}_shin'];old=copy.deepcopy(thigh)
        width=max(base.size(thigh)[0],base.size(shin)[0]+2*edge)
        center=(thigh['from'][0]+thigh['to'][0])/2
        low=shin['to'][0]+edge-width/2
        high=shin['from'][0]-edge+width/2
        target=max(low,min(high,center))
        thigh['from'][0]=round(float(target-width/2),12)
        thigh['to'][0]=round(float(target+width/2),12)
        if not geometry_equal({'elements':[old]},{'elements':[thigh]}):
            edits.append({'element':thigh['name'],'operation':'minimum thigh envelope at knee',
                'before_x_u':[old['from'][0],old['to'][0]],
                'after_x_u':[thigh['from'][0],thigh['to'][0]],
                'width_added_u':float(width-base.size(old)[0]),
                'center_shift_u':float(target-center),'edge_margin_u':edge,
                'shin_foot_and_hip_pivot_unchanged':True})
    return j,edits

def derive(sex,pose,age=25,**axes):
    unknown=set(axes)-set(AXES)
    if unknown:raise ValueError('unknown axes: '+', '.join(sorted(unknown)))
    b=float(axes.pop('bust',0))
    raw,v=base.derive(sex,pose,age,**axes)
    j,edits=review_corrections(raw,sex,age,bust=b)
    v=copy.deepcopy(v);v['p']['bust']=b;v['review_corrections']=edits
    return j,v

def dimensional_reasons(j,sex,age):
    """No muscle/fat sum gate and no universal abdomen/pelvis ratio gate."""
    e=base.elems(j);g=base.age_values(sex,age)['limb'];reasons=[]
    if min(min(base.size(o)) for o in j['elements'])<=.02:reasons.append('nonpositive or tiny cube')
    if base.size(e['arm_R_upper'])[0]-base.size(e['arm_R_lower'])[0]<.04*g-1e-8:
        reasons.append('upper/forearm width margin')
    for side in ('R','L'):
        th,sh=e[f'leg_{side}_thigh'],e[f'leg_{side}_shin']
        if sh['from'][0]-th['from'][0]<KNEE_EDGE_MARGIN*g-1e-8 or th['to'][0]-sh['to'][0]<KNEE_EDGE_MARGIN*g-1e-8:
            reasons.append('knee envelope '+side)
        if base.size(th)[2]-base.size(sh)[2]<.05*g-1e-8:reasons.append('thigh/shin depth margin '+side)
    for part in ('thigh','shin','foot'):
        if e[f'leg_R_{part}']['from'][0]-e[f'leg_L_{part}']['to'][0]<.12*g-1e-8:
            reasons.append(part+' left/right gap')
    return reasons

def updated_layout(models):
    """Retain every R1 slot unless new bust faces exceed its capacity.

    Relocate only those breast faces to a supplemental band. No old atlas or
    model is rewritten. New models explicitly carry the new atlas dimensions.
    """
    layout=copy.deepcopy(read(R1/'data/atlas-layout.json'))
    demand={}
    for model in models:
        for ob in model['elements']:
            for face in base.FACES:
                key=ob['name']+'.'+face
                wh=(8,8) if key=='head.north' else tuple(base.pixel_budget(x) for x in base.face_size(ob,face))
                cap=layout['slots'][key]['max_px']
                if any(w>c for w,c in zip(wh,cap)):
                    demand[key]=[max(w,c,*([demand[key][i]] if key in demand else [])) for i,(w,c) in enumerate(zip(wh,cap))]
    x=1;y=layout['height']+1;rowh=0;moved=[]
    for key,wh in sorted(demand.items()):
        if not key.startswith('breast_'):raise ValueError('new capacity outside reviewed breast scope: '+key)
        w,h=wh
        if x+w+1>layout['width']:x=1;y+=rowh+2;rowh=0
        old=copy.deepcopy(layout['slots'][key])
        layout['slots'][key]={'xy':[x,y],'max_px':[w,h]}
        moved.append({'face':key,'before':old,'after':layout['slots'][key]})
        x+=w+2;rowh=max(rowh,h)
    if moved:layout['height']=int(math.ceil((y+rowh+1)/16))*16
    layout.update(version='BODY-R2-UV2',base_layout='../body-r1/data/atlas-layout.json',
                  retained_source_atlas=[48,144],supplemental_slots=moved)
    return layout
