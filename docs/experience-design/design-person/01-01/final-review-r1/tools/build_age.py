#!/usr/bin/env python3
"""Re-use age representatives and add only missing height ends / v09 breasts.

The old source tree is read-only. Each output includes measurement and a saved
seat (age >= 3) or supine fixture. No all-72 rebuild occurs. For female 16/25/70
height comparisons, an explicitly requested 2.20u cube is shared by low,
central and high cases. Default age examples are kept separately.
"""
from __future__ import annotations
import copy,csv,hashlib,importlib.util,json,math,sys
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parents[1]
P01=HERE.parent
REPO=next(p for p in HERE.parents if (p/'.git').exists())
R1=P01/'body-r1';R5=P01/'body-r5'
AGES=(.5,3,6,10,13,16,25,70)

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

base=module('final_age_saved_body_rules',R1/'tools/body_rules.py')
geo=module('final_age_cube_geometry',HERE/'tools/final_geometry.py')
uv=module('final_age_uv',HERE/'tools/uv_audit.py')

def read(p):return json.loads(Path(p).read_text())
def write(p,obj):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p):return str(Path(p).resolve().relative_to(REPO))
def hrel(p):return str(Path(p).resolve().relative_to(HERE)) if Path(p).resolve().is_relative_to(HERE) else __import__('os').path.relpath(Path(p).resolve(),HERE)
def age_slug(a):return str(a).replace('.','p')

def age_bust_inputs(age,edge_override=None):
    if isinstance(age,bool) or not isinstance(age,(int,float)) or not math.isfinite(age) or not 0<=age<=100:
        raise ValueError('Age must be a finite number in [0,100]; no clamping')
    v=base.age_values('F',age);g=v['frame'];t=v['breast']
    default=2.8*g*(.2+.8*t);S=default if edge_override is None else float(edge_override)
    return {'edge_u':S,'yaw_deg':8.,'pitch_deg':71.,
      'anchor_x_u':geo.STANDARD['anchor_x_u']*g,'top_clearance_u':.02*g,
      'front_inset_u':(1-t)*S*math.cos(math.radians(71))*math.cos(math.radians(8))+geo.STANDARD['front_inset_u']*g},\
      {'frame_scale':g,'shape_stage_t':t,'default_edge_u':default,'explicit_edge_override_u':edge_override,
       'shape_stage_not_developmental_assessment':True}

def source_id(sex,age,height):
    if age==25:return sex+'-'+({-1:'height-low',0:'standard',1:'height-high'}[height])
    cid=f'{sex}-age-{age_slug(age)}'
    return cid+({-1:'-low',0:'',1:'-high'}[height])

def fetch_case(index,cid):
    c=copy.deepcopy(index[cid]);files={}
    for pose in ('measurement','supine' if c['age']<3 else 'seat'):
        p=(R5/c['models'][pose]).resolve()
        if not p.is_file():raise FileNotFoundError(p)
        expected=c.get('model_files',{}).get(pose,{}).get('sha256')
        actual=sha(p)
        if expected and expected!=actual:raise ValueError(f'Source hash mismatch: {p}')
        files[pose]={'path':rel(p),'sha256':actual}
    return c,files

def raw_models(sex,age,height,index,layout):
    requested=source_id(sex,age,height)
    if requested in index:
        c,files=fetch_case(index,requested)
        return {pose:read(REPO/r['path']) for pose,r in files.items()},files,True,requested,c['parameters']
    baseline=source_id(sex,age,0);c,files=fetch_case(index,baseline)
    baseparams=copy.deepcopy(c['parameters']);params=copy.deepcopy(baseparams);params['height']=height
    measure_pose='open' if age<3 else 'relaxed_down'
    measurement,v=base.derive(sex,measure_pose,age,**params)
    T,_=base.derive(sex,'open',age,**params)
    measurement0,_=base.derive(sex,measure_pose,age,**baseparams)
    T0,_=base.derive(sex,'open',age,**baseparams)
    second='supine' if age<3 else 'seat'
    fixture=base.supine_fixture(T) if age<3 else base.seat_fixture(T)
    fixture0=base.supine_fixture(T0) if age<3 else base.seat_fixture(T0)
    models={}
    # Only the height-axis delta is applied to the CURRENT saved case.
    # For example the R5 age-70 references point to R3, which already has a
    # revised muscle-width distribution. Rebuilding from R1 would lose it.
    for pose,after,before in [('measurement',measurement,measurement0),(second,fixture,fixture0)]:
        m=read(REPO/files[pose]['path']);ae=geo.elems(after);be=geo.elems(before)
        for ob in m['elements']:
            name=ob['name']
            for key in ('from','to','origin'):
                ob[key]=(np.asarray(ob[key])+np.asarray(ae[name][key])-be[name][key]).tolist()
        m,_,_=base.apply_atlas(m,layout)
        models[pose]=m
    # Same-age height changes preserve every local X/Z dimension and rotation.
    centre=read(REPO/files['measurement']['path']);ce=geo.elems(centre)
    for e in models['measurement']['elements']:
        if e['name'].startswith('breast_'):continue
        prev=ce[e['name']]
        ds=np.asarray(e['to'])-e['from'];ps=np.asarray(prev['to'])-prev['from']
        if not np.allclose(ds[[0,2]],ps[[0,2]],atol=1e-9,rtol=0):raise ValueError(f'{sex}/{age}/{height}: Height changed X/Z '+e['name'])
        if not np.allclose(geo.rot(e),geo.rot(prev),atol=1e-9,rtol=0):raise ValueError(f'{sex}/{age}/{height}: Height changed pose '+e['name'])
    return models,files,False,baseline,params

def verify_model(model,sex,age,height,expected_H,pose):
    es=geo.elems(model);points=np.concatenate([geo.points(e) for e in model['elements']]);errors=[]
    all_positive=all(np.min(np.asarray(e['to'])-e['from'])>0 for e in model['elements'])
    if not all_positive:errors.append('nonpositive cube')
    rec={'all_positive_cube_sizes':all_positive,'element_count':len(es),'actual_world_bounds_u':[points.min(0).tolist(),points.max(0).tolist()]}
    if pose=='measurement':
        H=float(points[:,1].max()-points[:,1].min());rec.update(height_or_axial_length_u=H,expected_height_u=expected_H)
        if abs(H-expected_H)>1e-8:errors.append('height mismatch')
        feet=np.concatenate([geo.points(es[n]) for n in ['leg_R_foot','leg_L_foot']]);floor=float(feet[:,1].min());rec['floor_y_u']=floor
        if abs(floor)>1e-8:errors.append('foot not on floor')
        rec['head_forward_world']=(geo.rot(es['head'])@np.array([0,0,-1.])).tolist()
        if not np.allclose(rec['head_forward_world'],[0,0,-1],atol=1e-8):errors.append('gaze not forward')
        rec['chest_height_u']=float(np.asarray(es['chest']['to'])[1]-es['chest']['from'][1])
        rec['head_height_u']=float(np.asarray(es['head']['to'])[1]-es['head']['from'][1])
        rec['head_count']=H/rec['head_height_u']
    elif pose=='seat':
        surface=float(min(geo.points(es[n])[:,1].min() for n in ['leg_R_thigh','leg_L_thigh']))
        top=float(geo.points(es['head'])[:,1].max());rec.update(seat_surface_y_u=surface,seated_head_y_u=top,static_sitting_height_u=top-surface)
        if top<=surface:errors.append('seat height nonpositive')
    else:
        rec['supine_support_min_y_u']=float(points[:,1].min())
        if abs(rec['supine_support_min_y_u'])>1e-8:errors.append('supine support not on floor')
    if sex=='F':
        rec['bust']=geo.audit_bust(model)
        if not rec['bust']['pass']:errors.extend(rec['bust']['failures'])
    rec['errors']=errors;rec['pass']=not errors;return rec

def build():
    index={c['id']:c for c in read(R5/'data/cases.json')['cases']};layout=read(R1/'data/atlas-layout.json')
    snapshots={};case_rows=[];numeric=[];limits=[];new_files=[]
    specs=[]
    for sex in ['M','F']:
        for age in AGES:
            override=2.20 if sex=='F' and age in (16,25,70) else None
            for height in (-1,0,1):specs.append((sex,age,height,override,'same-age-height'))
            if override is not None:specs.append((sex,age,0,None,'age-reference'))
    for sex,age,height,edge_override,role in specs:
        cid=f'AGE-{sex}-{age_slug(age)}-'+('reference' if role=='age-reference' else {-1:'low',0:'center',1:'high'}[height])
        models,files,reuse,source_cid,params=raw_models(sex,age,height,index,layout)
        for f in files.values():snapshots[f['path']]=f['sha256']
        outputs={};audits={};records={};uv_records={};nonchest_equal={}
        H=base.age_values(sex,age)['H']+height*base.height_span(age)[0 if height<0 else 1]
        for pose,raw in models.items():
            if sex=='F':
                args,stage=age_bust_inputs(age,edge_override)
                new,record=geo.apply_bust(raw,**args)
                new,uvrecord=uv.add_bust_texture(new)
                records[pose]=record;uv_records[pose]=uvrecord
                nonchest_equal[pose]=all(e==geo.elems(raw)[e['name']] for e in new['elements'] if not e['name'].startswith('breast_'))
                if not nonchest_equal[pose]:raise ValueError('Nonchest element changed: '+cid+'/'+pose)
            else:new=raw
            audit=verify_model(new,sex,age,height,H,pose);audits[pose]=audit
            if not audit['pass']:raise ValueError(cid+'/'+pose+': '+','.join(audit['errors']))
            if reuse and sex=='M':
                target=REPO/files[pose]['path'];outputs[pose]=hrel(target)
            else:
                new['name']='LifeRP FINAL-R1 '+cid+' '+pose
                new['model_identifier']=cid.lower().replace('-','_')+'_'+pose
                target=HERE/'models/age'/f'{cid}__{pose}.bbmodel';write(target,new);new_files.append(rel(target));outputs[pose]=hrel(target)
            audits[pose]['saved_path']=rel(target);audits[pose]['sha256']=sha(target)
        row={'id':cid,'sex':sex,'age':age,'role':role,'parameters':params,'height_input':height,
             'models':outputs,'source_case_id':source_cid,'source_originals':files,
             'body_reused_from_saved_case':reuse,'body_height_delta_generated':not reuse,
             'old_non_bust_elements_unchanged':nonchest_equal if sex=='F' else True,
             'bust_edge_override_u':edge_override,'status':'NUMERIC_PASS_VISUAL_REVIEW_REQUIRED',
             'formal_adoption':False,'audit':audits,
             'model_files':{p:{'path':outputs[p],'sha256':a['sha256']} for p,a in audits.items()}}
        if sex=='F':
            row.update(bust_age_mapping=stage,bust_records=records,uv_records=uv_records)
            ch=geo.elems(models['measurement'])['chest'];bounds=geo.size_bounds(ch,**{k:v for k,v in args.items() if k!='edge_u'})
            default_args,_=age_bust_inputs(age);_,default_record=geo.apply_bust(models['measurement'],**default_args)
            lr={'id':cid,'age':age,'height_input':height,'height_u':H,'height_m':H/16,
               'chest_height_u':float(ch['to'][1]-ch['from'][1]),'default_edge_u':stage['default_edge_u'],
               'tested_edge_u':args['edge_u'],'height_edge_max_u':bounds['height_edge_max_u'],
               'root_side_edge_max_u':bounds['root_side_edge_max_u'],'rear_edge_max_u':bounds['rear_edge_max_u'],
               'default_input_pass':default_record['audit']['pass'],'default_failures':default_record['audit']['failures'],
               'tested_input_pass':True,'implicit_clamping':False};limits.append(lr)
        case_rows.append(row)
        nr={'case_id':cid,'sex':sex,'age_years':age,'role':role,'height_input':height,'H_u':H,'H_m':H/16,
          'body_reused':reuse,'source_case':source_cid,'head_height_u':audits['measurement']['head_height_u'],
          'head_count':audits['measurement']['head_count'],'chest_height_u':audits['measurement']['chest_height_u'],
          'static_sitting_height_u':audits.get('seat',{}).get('static_sitting_height_u'),'bust_edge_u':args['edge_u'] if sex=='F' else None,
          'measurement_path':outputs['measurement'],'fixture_path':outputs.get('seat',outputs.get('supine'))};numeric.append(nr)
    for p,h in snapshots.items():
        if sha(REPO/p)!=h:raise ValueError('Source changed during age build: '+p)
    write(HERE/'data/age-cases.json',{'version':'P01-01-FINAL-R1','case_count':len(case_rows),'cases':case_rows,
       'whole_collection_regenerated':False,'input_clamping':False,'source_files_unchanged':True,'new_model_files':new_files})
    write(HERE/'data/age-measurements.json',{'rows':numeric,'unit':'1m = 16u','seat_definition':'saved rotated thigh underside to head top; not actual chair contact'})
    write(HERE/'data/age-bust-limits.json',{'rows':limits,'bounds_are_necessary_not_sufficient':True,'full_saved_vertex_audit_required':True})
    continuity=[]
    for sex in ('M','F'):
        aa=base.AGE_ROWS[sex]
        for i,row in enumerate(aa):
            actual=base.age_values(sex,row[0]);expected=dict(zip(base.AGE_KEYS,row))
            error=max(abs(actual[k]-expected[k]) for k in base.AGE_KEYS)
            continuity.append({'sex':sex,'age':row[0],'anchor_error_max':error,'pass':error<1e-10})
        middle=base.age_values(sex,13);r10=base.age_values(sex,10);r16=base.age_values(sex,16)
        error=max(abs(middle[k]-(r10[k]+r16[k])/2) for k in base.AGE_KEYS)
        continuity.append({'sex':sex,'age':13,'midpoint_error_max':error,'pass':error<1e-10})
    assert all(x['pass'] for x in continuity)
    bound_rows=[]
    k=math.sin(math.radians(71))+math.cos(math.radians(71))
    for age in AGES:
        args,stage=age_bust_inputs(age);a=base.age_values('F',age);lo,hi=base.height_span(age)
        required=args['top_clearance_u']+args['edge_u']*k
        hmin=(required-a['chest'])/(.2*lo)
        bound_rows.append({'age':age,'default_edge_u':args['edge_u'],'required_chest_height_strictly_greater_than_u':required,
          'vertical_only_height_input_lower_bound':hmin,'already_satisfies_whole_requested_height_range':hmin<-1,
          'vertical_only_stature_lower_bound_m':(a['H']+lo*hmin)/16,
          'other_vertex_conditions_still_required':True})
    write(HERE/'data/age-interpolation-audit.json',{'anchor_and_midpoint_checks':continuity,
      'all_checks_pass':True,'continuity_contract':'C0 piecewise linear; no claim of continuous growth velocity',
      'default_bust_vertical_bounds':bound_rows,'input_clamping':False,'whole_continuous_multiaxis_domain_verified':False})
    for name,rows in [('age-measurements',numeric),('age-bust-limits',limits)]:
        with (HERE/'data'/f'{name}.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in r.items()} for r in rows)
    # A single explicit failed combination is retained. It is not in the accepted case catalog.
    source=read((R5/index['F-height-low']['models']['measurement']).resolve())
    args,_=age_bust_inputs(25);failed,record=geo.apply_bust(source,**args);failed,_=uv.add_bust_texture(failed)
    assert not record['audit']['pass']
    dp=HERE/'diagnostics/age/AGE-F-25-low-default-size-REJECTED.bbmodel';write(dp,failed)
    write(HERE/'data/age-rejected-example.json',{'case_id':'AGE-F-25-low-default-size-REJECTED','parameters':{'age':25,'height':-1,**args},
      'model':hrel(dp),'sha256':sha(dp),'status':'REJECTED_NOT_FOR_USE','record':record,
      'reason_ja':'低身長で胸郭の高さが2.96uになる。一辺2.8u・71度の胸は上下の指定条件を同時に満たせない。',
      'explicit_comparison_choice':'同年齢の身長比較には低・基準・高の全てで一辺2.20uを明示固定。既定サイズ入力は自動補正しない。'})
    print(json.dumps({'age_cases':len(case_rows),'new_model_count':len(new_files),'source_count':len(snapshots),'all_numeric_pass':True,'rejected_diagnostic_count':1}))

if __name__=='__main__':build()
