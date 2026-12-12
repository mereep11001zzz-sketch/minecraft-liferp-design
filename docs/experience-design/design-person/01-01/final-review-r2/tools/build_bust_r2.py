#!/usr/bin/env python3
"""Only missing R2 chest comparisons; immutable R1 sources, explicit inputs.

The feasible anchor intervals are an exact Cartesian interval for containment
of the named root/down faces and global vertical/rear constraints. The full
serialized-vertex audit separately checks true cubes, central separation, and
forward orientation. Empty intervals reject inputs; nothing is clamped.
"""
from pathlib import Path
import copy, csv, itertools, json, math, os, sys
import numpy as np
from scipy.spatial.transform import Rotation

HERE=Path(__file__).resolve().parents[1]
R1=HERE.parent/'final-review-r1'
REPO=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(R1/'tools'))
import final_geometry as g
import uv_audit as uv

def rel(p): return str(Path(p).resolve().relative_to(REPO))
def save(p,v): g.save(p,v)
def read(p): return g.load(p)

def anchor_domain(chest,edge_u,yaw_deg,pitch_deg):
    """Exact containment domain for a,q,d; EPS/open bottom is stated apart."""
    S=float(edge_u)
    local=np.asarray(list(itertools.product([0,S],[-S,0],[-S,0])))
    R=Rotation.from_euler('xyz',[-pitch_deg,-yaw_deg,0],degrees=True).as_matrix()
    v=local@R.T
    root=v[np.isclose(local[:,2],0)]
    down=v[np.isclose(local[:,1],-S)]
    inside=np.vstack([root,down])
    lo=np.asarray(chest['from'],float);hi=np.asarray(chest['to'],float)
    a=[max(0.,float(lo[0]-inside[:,0].min())),float(hi[0]-inside[:,0].max())]
    ay=[float(lo[1]-v[:,1].min()),float(hi[1]-v[:,1].max())]
    q=[float(hi[1]-ay[1]),float(hi[1]-ay[0])]
    d=[float(-inside[:,2].min()),float(hi[2]-lo[2]-v[:,2].max())]
    intervals={'anchor_x_u':a,'top_clearance_u':q,'front_inset_u':d}
    empty=[k for k,(x,y) in intervals.items() if y<x-1e-10]
    # a=0 and touching the bottom are excluded by the preserved R1 contract.
    if a[1]<=1e-8 and 'anchor_x_u' not in empty: empty.append('anchor_x_u')
    if q[1]<=q[0]+1e-8 and 'top_clearance_u' not in empty: empty.append('top_clearance_u')
    return {'input_shape':{'edge_u':S,'yaw_deg':float(yaw_deg),'pitch_deg':float(pitch_deg)},
      'chest_bounds_u':[lo.tolist(),hi.tolist()],
      'chest_size_u':(hi-lo).tolist(),'intervals_u':intervals,
      'a_lower_open':a[0]==0,'q_upper_open':True,'minimum_bottom_margin_u':1e-8,
      'empty_axes':empty,'containment_domain_nonempty':not empty,
      'translation_cannot_repair_empty_domain':bool(empty),
      'vertical_span_u':float(np.ptp(v[:,1])),
      'required_chest_depth_u':float(v[:,2].max()-inside[:,2].min()),
      'required_right_root_extent_from_anchor_u':float(inside[:,0].max()),
      'method':'Intersect per-vertex linear half-spaces for root/down faces, all Y and all rear Z. x sign mirrors for left; a>0 and central gap are checked on saved model.',
      'automatic_input_adjustment':False}

def original_sources():
    body={c['id']:c for c in read(R1/'data/body-cases.json')['cases']}
    age={c['id']:c for c in read(R1/'data/age-cases.json')['cases']}
    source={
      'standard':{k:(R1/v).resolve() for k,v in body['F-standard']['models'].items()},
      'thin':{k:(R1/v).resolve() for k,v in body['F-thorax-low-cube-middle']['models'].items()},
      'lean':{k:(R1/v).resolve() for k,v in body['F-lean']['models'].items()},
      'low':{k:(R1/v).resolve() for k,v in age['AGE-F-25-low']['models'].items()},
    }
    # The R1 age review has no extra T export. Its current R5 height original
    # already contains the same nonbreast geometry and is reused as source.
    r5=HERE.parent/'body-r5'
    c=next(c for c in read(r5/'data/cases.json')['cases'] if c['id']=='F-height-low')
    source['low']['T']=(r5/c['models']['T']).resolve()
    return source,body,age

SPECS=[
 ('bust-s220-face60','standard','一辺2.20固定・面角60°',{'edge_u':2.2,'pitch_deg':60.},'same_size_orientation'),
 ('bust-s180-fixed-direction','standard','開き8°・面角71°固定、一辺1.80',{'edge_u':1.8},'same_orientation_size'),
 ('bust-s250-fixed-direction','standard','開き8°・面角71°固定、一辺2.50',{'edge_u':2.5},'same_orientation_size'),
 ('bust-low-s280-explicit-face87','low','低身長・S2.80保持・面角87°明示候補',
  {'edge_u':2.8,'pitch_deg':87.,'top_clearance_u':.005,'front_inset_u':.02},'explicit_direction_alternative'),
 ('bust-thin-s280-explicit-opening0p5','thin','薄胸・S2.80保持・開き0.5°明示候補',
  {'edge_u':2.8,'yaw_deg':.5,'anchor_x_u':.05,'top_clearance_u':.02,'front_inset_u':.02},'explicit_direction_alternative'),
 ('bust-s290-volume-comparison','standard','一辺2.90・箱体積を増す比較候補',
  {'edge_u':2.9,'pitch_deg':74.,'yaw_deg':4.,'anchor_x_u':.15,'top_clearance_u':.01,'front_inset_u':.02},'volume_not_prominence'),
]

def main():
    sources,body,ages=original_sources();cases=[];snapshots={};domains=[]
    for source_key in ['standard','thin','lean','low']:
        p=sources[source_key]['measurement'];m=read(p);ch=g.elems(m)['chest']
        d=anchor_domain(ch,2.8,8.,71.)
        d.update(id='domain-'+source_key+'-v09-unchanged',source=rel(p),source_sha256=g.sha(p),
          requested_inputs=copy.deepcopy(g.STANDARD))
        domains.append(d)
    for cid,source_key,label,overrides,group in SPECS:
        params={**g.STANDARD,**overrides};row={'id':cid,'sex':'F','age':25,'label_ja':label,'group':group,
          'source_body':source_key,'inputs':params,'implicit_correction':False,
          'formal_adoption':False,'appearance_status':'要判断','models':{},'model_files':{},'sources':{},'checks':{}}
        for pose in ['measurement','T','seat']:
            p=sources[source_key][pose];snapshots[rel(p)]=g.sha(p);old=read(p)
            model,check=g.apply_bust(old,**params);model,uvrec=uv.add_bust_texture(model)
            # add_bust_texture is pure UV work; every nonchest JSON element
            # remains exactly the source value, including all editing IDs.
            assert all(g.elems(model)[n]==e for n,e in g.elems(old).items() if not n.startswith('breast_'))
            if not check['audit']['pass']: raise AssertionError((cid,pose,check['audit']['failures']))
            domain=anchor_domain(g.elems(model)['chest'],**{k:params[k] for k in ('edge_u','yaw_deg','pitch_deg')})
            assert domain['containment_domain_nonempty']
            for k,(lo,hi) in domain['intervals_u'].items(): assert lo-1e-8<=params[k]<=hi+1e-8,(cid,k)
            model['name']='LifeRP FINAL-REVIEW-R2 '+cid+' '+pose
            model['model_identifier']='liferp_r2_'+cid.replace('-','_')+'_'+pose.lower()
            target=HERE/'models'/f'{cid}__{pose}.bbmodel';save(target,model)
            uvresult=uv.audit_model(target)
            assert uvresult['pass'],(cid,pose,uvresult['issues'])
            check.update(anchor_domain=domain,UV={**uvrec,'saved_pass':True},
                         non_bust_elements_exactly_preserved=True)
            row['models'][pose]=rel(target);row['model_files'][pose]={'path':rel(target),'sha256':g.sha(target)}
            row['sources'][pose]={'path':rel(p),'sha256':g.sha(p)};row['checks'][pose]=check
        row['containment_status']='確認済み（数値・有限代表）'
        cases.append(row)
    # Existing valid independent opening examples and sizes are not regenerated.
    reused=[]
    for cid in ['F-standard','F-control-standard','F-cube-opening-6','F-cube-opening-10',
                'F-cube-small','F-cube-small-mid','F-cube-large-mid','F-cube-large',
                'F-lean-cube-small','F-lean-cube-middle','F-lean-cube-large',
                'F-thorax-low-cube-small','F-thorax-low-cube-middle','F-thorax-low-cube-large','F-thinlean']:
        c=body[cid];reused.append({'id':cid,'inputs':c.get('bust_inputs'),
          'models':{k:rel((R1/v).resolve()) for k,v in c['models'].items()},
          'model_files':{k:{'path':rel((R1/v).resolve()),'sha256':g.sha((R1/v).resolve())} for k,v in c['models'].items()},
          'status':'継承・原本不変','appearance_status':'要判断'})
    failures=[]
    for c in read(R1/'data/bust-rejected-inputs.json')['cases']:
        p=(R1/c['path']).resolve();failures.append({'id':c['id'],'path':rel(p),'sha256':g.sha(p),
          'inputs':c['inputs'],'audit':c['audit'],'status':'未成立・候補に含めない','reused':True})
    c=read(R1/'data/age-rejected-example.json');p=R1/c['model']
    failures.append({'id':c['case_id'],'path':rel(p),'sha256':g.sha(p),'inputs':c['parameters'],
      'audit':c['record']['audit'],'status':'未成立・候補に含めない','reused':True})
    for p,h in snapshots.items(): assert g.sha(REPO/p)==h
    # Retain the initial placement that passed chest containment but failed
    # the affected forward/braced static poses. This is an explicit before
    # example, never a current all-pose candidate.
    before_inputs={**g.STANDARD,'yaw_deg':.5,'front_inset_u':.02}
    before,rec=g.apply_bust(read(sources['thin']['measurement']),**before_inputs)
    before,_=uv.add_bust_texture(before)
    before['name']='LifeRP FINAL-REVIEW-R2 thin initial placement diagnostic'
    before['model_identifier']='liferp_r2_thin_initial_placement_diagnostic'
    beforepath=HERE/'diagnostics/bust-thin-initial-placement__measurement.bbmodel'
    save(beforepath,before)
    save(HERE/'data/bust-thin-initial-placement.json',{'id':'bust-thin-initial-placement',
      'inputs':before_inputs,'model':rel(beforepath),'sha256':g.sha(beforepath),
      'source_model':rel(sources['thin']['measurement']),'source_sha256':g.sha(sources['thin']['measurement']),
      'chest_containment':rec['audit'],'status':'胸単体は成立・前かがみと身構えで未成立',
      'final_candidate_id':'bust-thin-s280-explicit-opening0p5',
      'declared_position_change':{'anchor_x_u':{'before':g.STANDARD['anchor_x_u'],'after':.05}},
      'automatic_adjustment':False})
    comparisons=[
      {'id':'same-size-opening','fixed':{'edge_u':2.2,'pitch_deg':71.,'anchor':'R1 standard a,q,d'},
       'varied':['yaw_deg'],'cases':['F-cube-opening-6','F-control-standard','F-cube-opening-10']},
      {'id':'same-size-face-direction','fixed':{'edge_u':2.2,'yaw_deg':8.,'anchor':'R1 standard a,q,d'},
       'varied':['pitch_deg'],'cases':['bust-s220-face60','F-control-standard','F-cube-small']},
      {'id':'same-opening-and-face-size','fixed':{'yaw_deg':8.,'pitch_deg':71.,'anchor':'R1 standard a,q,d'},
       'varied':['edge_u'],'cases':['bust-s180-fixed-direction','F-control-standard','bust-s250-fixed-direction','F-standard']},
      {'id':'R1-prominence-versus-volume','cases':['F-standard','F-cube-large','bust-s290-volume-comparison'],
       'decision':'R1 large has more projection but smaller cube volume; S2.9 comparison has more volume but less projection. Neither silently becomes the standard.'},
      {'id':'low-unmodified-versus-explicit-direction','cases':['AGE-F-25-low-default-size-REJECTED','bust-low-s280-explicit-face87'],
       'decision':'Unchanged S/yaw/pitch cannot fit by translation. Alternative explicitly changes pitch and q,d; its tiny projection is appearance-review pending.'},
      {'id':'thin-unmodified-versus-explicit-direction','cases':['thin-standard-size','bust-thin-s280-explicit-opening0p5'],
       'decision':'Unchanged S/yaw/pitch cannot fit by translation. Alternative explicitly narrows opening and changes a,d; near-parallel appearance and narrow central corridor are review-pending.'},
    ]
    save(HERE/'data/bust-cases.json',{'edition':'P01-01-FINAL-REVIEW-R2','cases':cases,
      'new_case_count':len(cases),'new_original_count':sum(len(c['models']) for c in cases),
      'reused_cases':reused,'reused_failure_cases':failures,'comparisons':comparisons,
      'standard_originals_changed':False,'all_input_combinations_verified':False})
    save(HERE/'data/bust-anchor-domains.json',{'domains':domains,
      'placement_only_scope':'Fixed S, yaw, pitch; solve anchor a,q,d. Empty domain is a geometric impossibility under the specified cube/faces rules.',
      'candidate_domains':[{ 'id':c['id'],**c['checks']['measurement']['anchor_domain']} for c in cases]})
    with (HERE/'data/bust-inputs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['id','label_ja','source_body',*g.STANDARD,'projection_u','cube_volume_u3','bottom_clearance_u','rear_clearance_u','measurement_model','status']
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for c in cases:
            q=c['checks']['measurement']['audit']['sides']['R']
            w.writerow({'id':c['id'],'label_ja':c['label_ja'],'source_body':c['source_body'],**c['inputs'],
              'projection_u':q['projection_u'],'cube_volume_u3':c['inputs']['edge_u']**3,
              'bottom_clearance_u':q['bottom_clearance_u'],'rear_clearance_u':q['rear_clearance_u'],
              'measurement_model':c['models']['measurement'],'status':'数値成立・外観要判断'})
    print(json.dumps({'new_cases':len(cases),'new_models':sum(len(c['models']) for c in cases),
      'reused_cases':len(reused),'reused_failure_models':len(failures),'empty_standard_domains':[d['id'] for d in domains if not d['containment_domain_nonempty']]}))

if __name__=='__main__': main()
