#!/usr/bin/env python3
"""Selective BODY-R4 authoring. Saved R3 and frozen v16/v17 are immutable.

Normalized design controls, never body-fat percentages or game UI code.
All zero added controls exactly preserve the selected R3 source geometry.
"""
from __future__ import annotations
import copy, json, math, sys, uuid
from pathlib import Path
import numpy as np

EDITION=Path(__file__).resolve().parents[1]
R3=EDITION.parent/'body-r3'
sys.path.insert(0,str(R3/'tools'))
import composition_rules as r3
sys.path.insert(0,str(EDITION/'tools'))
from bust_rules import apply_bust
base=r3.base
REPO=base.REPO
VERSION='P01-01-BODY-R4'
BASE_COMMIT='3243e748b5841a7398bc098b8dfbe4aeea86a3f8'
ALIASES={'rib_depth':'thorax','pelvis_width':'hip','torso_leg':'leg_ratio'}
NEW_AXES=('belly','bust_fit','bust_tilt','shoulder_span','rib_width',*ALIASES)
AXES=(*r3.AXES,*NEW_AXES)
BOUNDS={k:([0.,1.] if k in ('belly','bust_fit') else [-1.,1.]) for k in AXES}

def read(p):return json.loads(Path(p).read_text())
def normalize(p):return {k:float(v) for k,v in p.items() if v!=0}
def validate(sex,age,p):
    if sex not in ('M','F') or not math.isfinite(age) or not 0<=age<=100:raise ValueError('invalid sex or age')
    if not isinstance(p,dict):raise ValueError('parameters must be an object')
    if set(p)-set(AXES):raise ValueError('unknown input: '+','.join(sorted(set(p)-set(AXES))))
    for k,v in p.items():
        lo,hi=BOUNDS[k]
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi:
            raise ValueError(f'{k} must be finite in [{lo},{hi}]; no silent clamping')
    if any(p.get(k,0) for k in NEW_AXES) and age!=25:
        raise ValueError('new R4 controls are specified at the adult age25 anchor; age examples retain R3')
    for new,old in ALIASES.items():
        if new in p and old in p:raise ValueError(f'use {new} or legacy {old}, not both')
    if 'shoulder' in p and ('shoulder_span' in p or 'rib_width' in p):
        raise ValueError('legacy shoulder is coupled; cannot combine it with new independent shoulder/rib controls')
    if p.get('bust',0) and (sex!='F' or age!=25):raise ValueError('bust is defined for adult female age25')
    if (p.get('bust_fit',0) or p.get('bust_tilt',0)) and (sex!='F' or age!=25 or p.get('bust',0)>=0):
        raise ValueError('fit and tilt require adult female small bust<0; standard and large are unchanged')

def legacy_parameters(parameters):
    p={k:float(v) for k,v in parameters.items() if k in r3.AXES}
    for new,old in ALIASES.items():
        if new in parameters:p[old]=float(parameters[new])
    return normalize(p)

def get_r3_source(sex,pose,age,parameters):
    """Reuse an exact saved source when available, otherwise derive this one input."""
    p=legacy_parameters(parameters)
    for case in read(R3/'data/cases.json')['cases']:
        if case['sex']==sex and case['age']==age and normalize(case['parameters'])==p:
            path=(R3/case['models'][pose]).resolve()
            return read(path),{'source_case_id':case['id'],'source_path':str(path.relative_to(REPO)),
                'source_sha256':base.sha(path),'source_mode':'saved exact R3 reference','legacy_parameters':p}
    model,details=r3.derive_one(sex,pose,age,**p)
    return model,{'source_case_id':None,'source_path':None,'source_sha256':None,
                 'source_mode':'one explicit input through frozen v16/v17 and R2/R3 rules',
                 'legacy_parameters':p,'derivation':details}

def translate(e,dx):
    for k in ('from','to','origin'):e[k]=base.clean(np.asarray(e[k])+dx)

def geometry_delta(source,updated):
    old=base.elems(source);out=[]
    for ob in updated['elements']:
        if ob['name'] not in old:
            out.append({'element':ob['name'],'operation':'added shoulder-girdle bridge',
                'size_before_u':[0,0,0],'size_after_u':base.clean(base.size(ob)),
                'size_delta_u':base.clean(base.size(ob)),
                'coordinate_delta':{k:ob[k] for k in ('from','to','origin','rotation')}})
        else:
            out.extend(base.geometry_delta({'elements':[old[ob['name']]]},{'elements':[ob]}))
    return out

def apply_skeleton(model,parameters,pose='measurement'):
    """Separate shoulder-root span from rib-cage width without hiding T gaps.

    Two simple girdle bridges are explicit new structural cubes only in
    independent-width derivatives. The original 27/29 cubes keep their UUIDs.
    Their dimensions are identical in measurement/T/seat; no pose-dependent
    snapping of shoulder pivots is performed.
    """
    j=copy.deepcopy(model);e=base.elems(j);s=float(parameters.get('shoulder_span',0));w=float(parameters.get('rib_width',0))
    if not s and not w:return j,{'applied':False,'zero_input_geometry_identity':True}
    ch=e['chest'];old_width=float(base.size(ch)[0]);ch['from'][0]=round(ch['from'][0]-.40*w,12);ch['to'][0]=round(ch['to'][0]+.40*w,12)
    for side,sign in (('R',1),('L',-1)):
        for name,ob in e.items():
            if name.startswith('arm_'+side+'_') or name.startswith('hand_'+side+'_'):
                translate(ob,np.array([sign*.35*s,0.,0.]))
    bridges=[]
    for side,sign in (('R',1),('L',-1)):
        upper=e['arm_'+side+'_upper'];edge=abs(ch['to' if sign>0 else 'from'][0]);root=abs(upper['origin'][0])
        # R3 has a +.50*f arm-down surface offset. A single common envelope
        # spans both mounts, so bridge size never changes with the pose.
        if pose!='measurement':root+=.50*max(float(parameters.get('flesh',0)),0.)
        outer=max(root+.15,edge-.06);inner=min(edge-.18,outer-.15)
        zhalf=min(.80,float(base.size(ch)[2])*.40,float(base.size(upper)[2])*.45)
        # The original narrow posterior connector read as a mechanical pin
        # in T. A common-height cap now reaches the raised arm's upper edge.
        # It grows downward in arms-down, then translates upward in T/seat;
        # no shoulder pivot moves and the local edge lengths stay identical.
        # Scale the rise continuously: an epsilon input creates no full tab.
        strength=max(abs(s),abs(w));top0=ch['to'][1]-.10
        rise=strength*max(0.,upper['origin'][1]+float(base.size(upper)[0])/2-.02-top0)
        cap_height=.60+rise
        mount_raise=0. if pose=='measurement' else rise
        top=top0+mount_raise;bottom=top-cap_height
        # Female roots occupy the front of this band. Keep a fixed posterior
        # cap for every bust size/fit/angle, instead of adapting the shoulder
        # shape when the separate bust controls change. Male caps can cover
        # the whole safe arm/chest depth. Unsupported contacts are rejected
        # after the actual bust adjustment, not hidden by moving this cap.
        zfront=.35 if 'breast_R' in e else -zhalf
        if zhalf-zfront<=.02:raise ValueError('shoulder cap has insufficient local depth')
        ob=copy.deepcopy(ch);ob['name']='shoulder_'+side+'_bridge';ob['uuid']=str(uuid.uuid5(uuid.NAMESPACE_URL,'LifeRP/BODY-R4/'+ob['name']))
        ob['from']=base.clean([inner if sign>0 else -outer,bottom,zfront]);ob['to']=base.clean([outer if sign>0 else -inner,top,zhalf]);ob['origin']=base.clean([(ob['from'][0]+ob['to'][0])/2,(bottom+top)/2,(zfront+zhalf)/2]);ob['rotation']=[0,0,0]
        j['elements'].append(ob);j['outliner'].append(ob['uuid']);bridges.append({'name':ob['name'],'size_u':base.clean(base.size(ob)),'chest_inner_overlap_u':edge-inner,
            'cap_strength':strength,'common_cap_height_u':cap_height,'T_cap_raise_u':rise,
            'fixture_mount_raise_u':mount_raise,'fixture_mount':pose,'y_bounds_u':[bottom,top],
            'z_bounds_u':[zfront,zhalf],'T_arm_top_inset_u':.02,
            'lower_T_armpit_notch':'intentional; upper shoulder outline remains connected'})
    return j,{'applied':True,'shoulder_span_input':s,'rib_width_input':w,'rib_width_delta_u':.80*w,
        'shoulder_root_translation_each_side_u':.35*s,'shoulder_pivot_span_u':e['arm_R_upper']['origin'][0]-e['arm_L_upper']['origin'][0],
        'rib_width_before_u':old_width,'rib_width_after_u':float(base.size(ch)[0]),'bridges':bridges,
        'chest_depth_height_and_bust_dimensions_unchanged':True,'pose_dependent_shoulder_snap':False,
        'cap_mounting':'same local cap dimensions; T/seat translate upward, six static poses use the arms-down mounting'}

def check_shoulder_caps_after_bust(model):
    """Refuse a genuine root/cap collision without altering an isolated input."""
    e=base.elems(model);rows=[]
    for side in ('R','L'):
        cap='shoulder_'+side+'_bridge'
        if cap not in e:continue
        for name in e:
            if not name.startswith('breast_'):continue
            overlap=float(r3.r2.independent.sat_overlap(e[cap],e[name]))
            rows.append({'parts':[cap,name],'sat_overlap_u':overlap})
            if overlap>1e-7:
                raise ValueError(f'{cap}/{name}: requested bust/skeleton combination intersects the fixed shoulder cap ({overlap:.6f}u); no silent cap or bust adjustment')
    return rows

def apply_belly(model,parameters):
    j=copy.deepcopy(model);e=base.elems(j);v=float(parameters.get('belly',0))
    if not v:return j,{'applied':False,'zero_input_geometry_identity':True}
    rows=[]
    for name,amount in [('abdomen',1.40*v),('pelvis',.35*v)]:
        ob=e[name];before=copy.deepcopy(ob);ob['from'][2]=round(ob['from'][2]-amount,12)
        rows.append({'name':name,'forward_extension_u':amount,'from_before_u':before['from'],'from_after_u':ob['from'],
                     'width_unchanged':ob['from'][0]==before['from'][0] and ob['to'][0]==before['to'][0],
                     'back_unchanged':ob['to'][2]==before['to'][2]})
    return j,{'applied':True,'input':v,'parts':rows,'chest_back_width_legs_and_height_unchanged':True,
       'design':'Existing abdominal front moves forward; quarter-strength pelvic-front blend makes a two-step cuboid silhouette. No extra belly boxes.'}

def derive_one(sex,pose='measurement',age=25,**parameters):
    validate(sex,float(age),parameters)
    source,provenance=get_r3_source(sex,pose,age,parameters)
    j,skeleton=apply_skeleton(source,parameters,pose)
    j,belly=apply_belly(j,parameters)
    j,bust=apply_bust(j,sex,age,parameters)
    skeleton['breast_cap_contact_checks']=check_shoulder_caps_after_bust(j)
    return j,{'version':VERSION,'base_commit':BASE_COMMIT,'source':provenance,
       'parameters':copy.deepcopy(parameters),'skeleton':skeleton,'belly':belly,'bust':bust,
       'geometry_changes':geometry_delta(source,j)}

def extended_layout(models):
    layout=copy.deepcopy(read(R3/'data/atlas-layout.json'));demand={}
    for model in models:
        for ob in model['elements']:
            for face in base.FACES:
                key=ob['name']+'.'+face;wh=(8,8) if key=='head.north' else tuple(base.pixel_budget(x) for x in base.face_size(ob,face))
                cap=layout['slots'].get(key,{}).get('max_px',[0,0])
                if any(x>y for x,y in zip(wh,cap)):
                    demand[key]=[max(wh[i],cap[i],demand.get(key,[0,0])[i]) for i in range(2)]
    x=1;y=layout['height']+1;rowh=0;moved=[]
    for key,wh in sorted(demand.items()):
        w,h=wh
        if x+w+1>layout['width']:x=1;y+=rowh+2;rowh=0
        old=copy.deepcopy(layout['slots'].get(key));layout['slots'][key]={'xy':[x,y],'max_px':[w,h]}
        moved.append({'face':key,'before':old,'after':layout['slots'][key]});x+=w+2;rowh=max(rowh,h)
    if moved:layout['height']=int(math.ceil((y+rowh+1)/16))*16
    layout.update(version='BODY-R4-UV4',base_layout='../body-r3/data/atlas-layout.json',supplemental_slots=moved)
    return layout
