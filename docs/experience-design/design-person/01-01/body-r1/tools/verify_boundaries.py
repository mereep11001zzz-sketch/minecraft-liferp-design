#!/usr/bin/env python3
"""Deterministic in-memory boundary probes; never edits or approves all inputs.

Generation is the system under test.  Numeric constraints, world vertices and
15-axis SAT are evaluated independently from the authoring formulas.  The
sample set is explicit and finite; geometric rejection is not silent clamping.
"""
from __future__ import annotations
import argparse, hashlib, itertools, json, math
from pathlib import Path
import numpy as np
import body_rules as generator
import build_models as builder
import verify_geometry as geometry

EDITION=Path(__file__).resolve().parents[1]
DELTA=1e-5
KNOTS=(0,.5,3,6,10,13,16,25,70,100)

def independent_constraints(model, values):
    em=geometry.elements(model);p=values['p'];g=values['a']['limb'];errors=[]
    d=lambda name: geometry.dimensions(em[name])
    if max(0,p['muscle'])+max(0,p['flesh'])>1.35+1e-9:errors.append('positive muscle + positive flesh > 1.35')
    if min(float(geometry.dimensions(e).min()) for e in em.values())<=.02:errors.append('nonpositive/tiny cube dimension')
    if d('arm_R_upper')[0]-d('arm_R_lower')[0]<.04*g:errors.append('forearm wider than upper arm margin')
    if d('leg_R_thigh')[0]-d('leg_R_shin')[0]<.08*g:errors.append('shin exceeds thigh width margin')
    if d('leg_R_thigh')[2]-d('leg_R_shin')[2]<.05*g:errors.append('shin exceeds thigh depth margin')
    for part in ('thigh','shin','foot'):
        if em[f'leg_R_{part}']['from'][0]-em[f'leg_L_{part}']['to'][0]<.12*g:errors.append(part+' left/right clearance')
    over=max(abs(em['leg_R_thigh']['to'][0]),abs(em['leg_L_thigh']['from'][0]))-d('pelvis')[0]/2
    if over>.90*g:errors.append('thigh outer overhang beyond pelvis > 0.90*age limb scale')
    return errors

def shape_check(model,sex,age,params,pose,layout,allowances):
    em=geometry.elements(model);errors=[];allv=np.vstack([geometry.vertices(e) for e in em.values()])
    min_dimension=min(float(geometry.dimensions(e).min()) for e in em.values())
    if min_dimension<=.02:errors.append('nonpositive/tiny cube dimension')
    anchor=geometry.interpolate(geometry.ANCHORS[sex],age)
    low,high=geometry.interpolate(geometry.HEIGHT_SPANS,age);h=params.get('height',0)
    expected_height=float(anchor[0]+h*(high if h>=0 else low))
    if abs(allv[:,1].min())>1e-7:errors.append('floor is not Y=0')
    if abs(allv[:,1].max()-expected_height)>1e-7:errors.append('whole-model height differs from independent height anchor')
    uv_overflow=[]
    for name,e in em.items():
        x,y,z=geometry.dimensions(e)
        sizes={'north':(x,y),'south':(x,y),'east':(z,y),'west':(z,y),'up':(x,z),'down':(x,z)}
        for face,physical in sizes.items():
            wh=(8,8) if name=='head' and face=='north' else tuple(max(1,math.floor(float(v)+.5+1e-8)) for v in physical)
            cap=layout['slots'][name+'.'+face]['max_px']
            if any(w>c for w,c in zip(wh,cap)):uv_overflow.append(name+'.'+face)
    if uv_overflow:errors.append('reserved UV slot exceeded: '+','.join(uv_overflow))
    joints=geometry.required_joints(em);adjacent={frozenset(p) for p in joints};joint_min=1e9
    for a,b in joints:
        value=geometry.sat_overlap(em[a],em[b]);joint_min=min(joint_min,value)
        if value < -1e-7:errors.append(f'joint gap {a}/{b}: {-value:.10g}u')
        elif abs(value)<=1e-7 and geometry.contact_dimension(em[a],em[b])<2:errors.append(f'joint has no face area {a}/{b}')
    unexpected=[]
    for a,b in itertools.combinations(em,2):
        if frozenset((a,b)) in adjacent:continue
        if any(a.startswith(f'hand_{side}_') and b.startswith(f'hand_{side}_') for side in ('R','L')):continue
        overlap=geometry.sat_overlap(em[a],em[b])
        if overlap<=1e-7:continue
        case={'id':'boundary-probe','sex':sex,'age':age}
        allowance=geometry.find_allowance(case,pose,(a,b),overlap,allowances)
        if allowance:continue
        unexpected.append({'parts':[a,b],'sat_overlap_u':overlap})
    if unexpected:errors.append('nonadjacent overlap outside declared caps')
    adjunct_inside=None
    if sex=='F' and age<=10+DELTA:
        chest=em['chest'];lo=np.array(chest['from']);hi=np.array(chest['to'])
        margin=min(float(np.min(np.minimum(geometry.vertices(em['breast_'+side])-lo,hi-geometry.vertices(em['breast_'+side])))) for side in ('R','L'))
        adjunct_inside=margin>=-1e-7
        if age<=10+DELTA and not adjunct_inside:errors.append('child adjunct leaves chest around age10 onset')
    return {'errors':errors,'height_u':float(allv[:,1].max()),'expected_height_u':expected_height,'minimum_box_dimension_u':min_dimension,'minimum_joint_sat_u':joint_min,'uv_capacity_pass':not uv_overflow,'child_adjunct_contained':adjunct_inside,'unexpected_overlaps':unexpected}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',default=str(EDITION/'proof/boundary-audit.json'));args=parser.parse_args()
    manifest=json.loads((EDITION/'data/cases.json').read_text());layout=json.loads((EDITION/'data/atlas-layout.json').read_text());records=[];failures=[];cache={};continuity=[];budget=[]
    sources_before={f'{s}/{p}':geometry.sha256(geometry.source_path(s,p)) for s,p in geometry.SOURCE_HASHES}
    def probe(label,sex,age,params=None,pose='open',expect='accept'):
        params=params or {};record={'id':label,'sex':sex,'age':age,'parameters':params,'pose':pose,'expectation':expect}
        # Keep nonfinite deliberately invalid values JSON-portable.
        record['parameters']={k:(v if math.isfinite(float(v)) else str(v)) for k,v in params.items()}
        try:model,values=generator.derive(sex,pose,age,**params)
        except (ValueError,KeyError) as exc:
            record.update(result='INPUT_REJECTED',reasons=[str(exc)])
            if expect!='reject':failures.append(label+': unexpected input rejection')
            records.append(record);return None
        actual=builder.admissibility(model,values);expected=independent_constraints(model,values)
        if actual!=expected:failures.append(label+': dimensional admissibility disagrees with independent calculation')
        # Parameter values must remain exact after accepted generator evaluation.
        if any(values['p'][k]!=float(v) for k,v in params.items()):failures.append(label+': silent parameter clamping')
        record['dimensional_constraint_errors']=actual
        if actual:
            record.update(result='DIMENSIONAL_REJECTED',reasons=actual)
            if expect=='accept':failures.append(label+': expected accepted sample violates dimensional constraints')
        else:
            check=shape_check(model,sex,age,params,pose,layout,manifest['collision_allowances']);record['geometry']=check
            if check['errors']:
                record.update(result='GEOMETRY_REJECTED',reasons=check['errors'])
                if expect=='accept':failures.append(label+': expected accepted sample rejected geometrically')
            else:
                record.update(result='ACCEPTED',reasons=[])
                if expect=='reject':failures.append(label+': invalid request accepted')
        records.append(record)
        return model
    for sex in ('M','F'):
        for knot in KNOTS:
            for step in (-2,-1,0,1,2):
                age=knot+step*DELTA
                if not 0<=age<=100:continue
                model=probe(f'{sex}-age-{knot:g}-step-{step}',sex,age)
                cache[sex,knot,step]=model
            center=cache[sex,knot,0]
            for sign in (-1,1):
                if (sex,knot,sign*2) not in cache:continue
                points=lambda j:np.vstack([geometry.vertices(geometry.elements(j)[n]) for n in sorted(geometry.elements(j))])
                base=points(center);d1=float(np.linalg.norm(points(cache[sex,knot,sign])-base,axis=1).max());d2=float(np.linalg.norm(points(cache[sex,knot,sign*2])-base,axis=1).max())
                # 12-place coordinate serialization is tolerated, integer snapping is not.
                ok=d1<=20*DELTA+1e-8 and abs(d2-2*d1)<=2e-8
                continuity.append({'sex':sex,'age_knot':knot,'side':sign,'epsilon_years':DELTA,'max_vertex_delta_epsilon_u':d1,'max_vertex_delta_2epsilon_u':d2,'pass':ok})
                if not ok:failures.append(f'{sex} continuity knot {knot} side {sign}')
        for age in KNOTS:
            for height in (-1,1):probe(f'{sex}-height-{height}-age-{age:g}',sex,age,{'height':height},expect='classify')
        profiles={'tall-lean':{'height':1,'muscle':-.7,'flesh':-1},'short-strong':{'height':-1,'shoulder':1,'hip':1,'muscle':1,'flesh':.25},'mixed-edge':{'thorax':-1,'hip':-.4,'muscle':.75,'flesh':.6}}
        for age in (3,10,25):
            for name,params in profiles.items():probe(f'{sex}-{name}-age-{age}',sex,age,params,expect='accept' if age==25 else 'classify')
        for age in (3-DELTA,3,3+DELTA):probe(f'{sex}-M10-policy-{age:g}',sex,age,pose='relaxed_down',expect='reject' if age<3 else 'accept')
        # 7.5u male / 6.5u female chest width: integer UV allocation changes,
        # but physical cube width must move by exactly 0.8 * input delta.
        uv_models=[]
        for step in (-1,0,1):uv_models.append(probe(f'{sex}-UV-threshold-{step}',sex,25,{'shoulder':.375+step*DELTA}))
        widths=[float(geometry.dimensions(geometry.elements(j)['chest'])[0]) for j in uv_models]
        px=[max(1,math.floor(w+.5+1e-8)) for w in widths]
        ok=all(abs((widths[i+1]-widths[i])-.8*DELTA)<1e-9 for i in (0,1)) and px[0]+1==px[1]==px[2]
        budget.append({'sex':sex,'widths_u':widths,'pixel_widths':px,'geometry_unsnapped':ok})
        if not ok:failures.append(sex+': geometry snapped at UV allocation threshold')
        for label,age,params in [('unknown-axis',25,{'unknown':0}),('nonfinite',25,{'height':float('nan')}),('below-axis',25,{'height':-1.000001}),('above-axis',25,{'height':1.000001}),('below-age',-DELTA,{}),('above-age',100+DELTA,{})]:probe(sex+'-'+label,sex,age,params,expect='reject')
        probe(sex+'-positive-sum-over',sex,25,{'muscle':.75,'flesh':.600001},expect='reject')
        probe(sex+'-positive-sum-on',sex,25,{'muscle':.75,'flesh':.60},expect='classify')
        for name,params in [('thin-narrow',{'hip':-1,'muscle':-1,'flesh':-1}),('thick-narrow',{'hip':-1,'muscle':1,'flesh':.35})]:probe(sex+'-'+name,sex,25,params,expect='classify')
    # Existing approved samples are an exact geometry regression gate, separate
    # from arbitrary requests accepted/rejected by the dimensional/SAT gate.
    stored=[]
    for case in manifest['cases']:
        model,values=generator.derive(case['sex'],'open',case['age'],**case['parameters'])
        saved=geometry.read_model(EDITION/case['models']['T']);a,b=geometry.elements(model),geometry.elements(saved)
        error=max(float(np.max(np.abs(np.array(a[n][k])-b[n][k]))) for n in a for k in geometry.GEOMETRY_FIELDS)
        ok=error<=1e-9 and not builder.admissibility(model,values)
        stored.append({'id':case['id'],'exact_geometry_max_error_u':error,'pass':ok})
        if not ok:failures.append(case['id']+': stored case regression')
    sources_after={f'{s}/{p}':geometry.sha256(geometry.source_path(s,p)) for s,p in geometry.SOURCE_HASHES}
    source_ok=sources_before==sources_after and all(sources_after[f'{s}/{p}']==expected[0] for (s,p),expected in geometry.SOURCE_HASHES.items())
    if not source_ok:failures.append('immutable source hash mismatch')
    counts={kind:sum(r['result']==kind for r in records) for kind in ('ACCEPTED','INPUT_REJECTED','DIMENSIONAL_REJECTED','GEOMETRY_REJECTED')}
    report={'version':'P01-01-BODY-R1','status':'FAIL' if failures else 'PASS','scope':'Deterministic finite in-memory probes plus 56 stored-case exact geometry regressions. No exhaustive continuous-domain, animation or engine approval claim. Rejected arbitrary inputs are classified, never silently clamped.','probe_count':len(records),'stored_case_count':len(stored),'total_sample_requests':len(records)+len(stored),'result_counts':counts,'continuity_check_count':len(continuity),'immutable_sources_unchanged':source_ok,'source_sha256':sources_after,'tool_sha256':{name:geometry.sha256(EDITION/'tools'/name) for name in ('body_rules.py','build_models.py','verify_geometry.py','verify_boundaries.py')},'failures':failures,'age_continuity':continuity,'uv_threshold_geometry':budget,'samples':records,'stored_case_regression':stored}
    out=Path(args.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:report[k] for k in ('status','probe_count','stored_case_count','result_counts','continuity_check_count','failures')}))
    return bool(failures)
if __name__=='__main__':raise SystemExit(main())
