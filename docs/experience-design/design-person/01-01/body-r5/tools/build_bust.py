"""Write the explicitly selected R5 small-bust derivatives; never edit a source."""
from pathlib import Path
import copy, json, os
import numpy as np
from scipy.spatial.transform import Rotation
from bust_rules import apply_bust_mesh
from geometry import read, write, sha, elems, points, breast_metrics

E=Path(__file__).resolve().parents[1];R4=E.parent/'body-r4'
VERSION='P01-01-BODY-R5'
BASE_COMMIT='495d2918afa94d94121449c887861a70cd4ad9da'
def rel(p):return os.path.relpath(Path(p).resolve(),E)

def definitions():
    out=[]
    for cid,context in [('F-bust-small','標準胸郭'),('F-thin-bust-small','薄い胸郭'),('F-lean-bust-small','細身')]:
        for suffix,a,label in [('-edge-negative',-15,'外下がり15度'),('-edge-zero',0,'水平'),('',15,'外上がり15度')]:
            out.append((cid+suffix,cid,.64,a,context+'・'+label))
    for suffix,a,label in [('negative',-15,'外下がり15度'),('zero',0,'水平'),('positive',15,'外上がり15度')]:
        out.append(('F-thinlean-edge-'+suffix,'F-thinlean-fit-strong',.64,a,'薄い細身・'+label))
    for tag,p in [('low',.32),('mid',.48)]:
        out.append(('F-small-projection-'+tag,'F-bust-small',p,15,'出幅 '+str(p)+'u'))
    for tag,a in [('negative',-7.5),('zero',0),('positive',7.5)]:
        out.append(('F-small-mid-edge-'+tag,'F-bust-small',.48,a,'出幅0.48u・辺 '+str(a)+'度'))
    return out

def main():
    prior=read(R4/'data/cases.json');lookup={c['id']:c for c in prior['cases']}
    lookup.update({c['id']:c for c in read(R4/'data/comparison-cases.json')['cases']})
    cases=[];edits=[];measurements=[]
    for cid,source,p,a,label in definitions():
        src=lookup[source]
        c={'id':cid,'sex':'F','age':25,'label':label,'source_case_id':source,
           'source_parameters':copy.deepcopy(src['parameters']),
           'parameters':{'bust_projection_u':p,'bust_edge_degrees':a},
           'fixed_body_inputs':{k:v for k,v in src['parameters'].items() if k not in ('bust','bust_fit','bust_tilt')},
           'source_models':{},'models':{},'model_files':{},
           'description':{'state':label+'の小さめ。','changed':'胸郭側の付け根を固定し、指定した前方突出と辺の角度を適用。',
             'held':'同じ入力元の胸郭・身長・筋肉量・体脂肪・姿勢。胸以外の要素は同一。',
             'look':'横と下の接合、最前方の一本の辺、出幅、背面余裕。'}}
        for pose,path in src['models'].items():
            source_path=(R4/path).resolve();original=read(source_path)
            model,record=apply_bust_mesh(original,projection=p,edge_angle_degrees=a)
            model['name']='LifeRP '+VERSION+' '+cid+' '+pose
            model['model_identifier']=cid.lower().replace('-','_')+'_body_r5'
            target=E/'models'/(cid+'__'+pose+'.bbmodel');write(target,model)
            c['source_models'][pose]=rel(source_path);c['models'][pose]=rel(target)
            c['model_files'][pose]={'path':rel(target),'sha256':sha(target)}
            edits.append({'case_id':cid,'pose':pose,'source_path':rel(source_path),'source_sha256':sha(source_path),
                          'output_path':rel(target),'output_sha256':sha(target),'record':record})
            measurements.append({'case_id':cid,'pose':pose,**breast_metrics(model)})
        cases.append(c)
    write(E/'data/bust-cases.json',{'version':VERSION,'base_commit':BASE_COMMIT,'case_count':len(cases),
          'new_original_count':len(edits),'cases':cases})
    write(E/'data/bust-edits.json',{'version':VERSION,'edits':edits})
    write(E/'data/bust-measurements.json',{'version':VERSION,'unit':'1 block = 1 m = 16 u','values':measurements})
    new={c['id']:c for c in cases};current=copy.deepcopy(prior)
    current['version']=VERSION;current['base_commit']=BASE_COMMIT
    current['updated_existing_cases']=['F-bust-small','F-thin-bust-small','F-lean-bust-small']
    current['unchanged_existing_cases']=[c['id'] for c in prior['cases'] if c['id'] not in current['updated_existing_cases']]
    for i,c in enumerate(current['cases']):
        if c['id'] in current['updated_existing_cases']:current['cases'][i]=copy.deepcopy(new[c['id']])
        else:
            c['models']={p:rel(R4/v) for p,v in c['models'].items()}
            c['model_files']={p:{'path':v,'sha256':sha(E/v)} for p,v in c['models'].items()}
    current['comparison_cases_manifest']='comparison-cases.json'
    write(E/'data/cases.json',current)
    # Only six affected postures are re-exported, with every non-breast element
    # copied byte-for-byte as a JSON value from the saved R4 posture.
    posed=[];r4posts=read(R4/'data/posture-rechecks.json')['poses']
    body=new['F-thinlean-edge-positive'];source_body=read(E/body['models']['measurement']);sb=elems(source_body)
    for previous in r4posts:
        if previous.get('source_body_case',previous.get('case_id'))!='F-thinlean-fit-strong':continue
        srcpath=(R4/previous['model_path']).resolve();old=read(srcpath);model=copy.deepcopy(old);oldes=elems(old)
        cs,ct=sb['chest'],oldes['chest'];Rs=Rotation.from_euler('xyz',cs['rotation'],degrees=True).as_matrix()
        Rt=Rotation.from_euler('xyz',ct['rotation'],degrees=True).as_matrix();R=Rt@Rs.T
        osrc=np.asarray(cs['origin']);odst=np.asarray(ct['origin'])
        for i,e in enumerate(model['elements']):
            if e['name'] not in ('breast_R','breast_L'):continue
            mesh=copy.deepcopy(sb[e['name']]);v=(points(mesh)-osrc)@R.T+odst
            mesh['vertices']={k:q.round(12).tolist() for k,q in zip(mesh['vertices'],v)}
            mesh['origin']=[0.,0.,0.];mesh['rotation']=[0.,0.,0.];model['elements'][i]=mesh
        pid='posture-F-thinlean-edge-positive-'+previous['posture_key'];model['name']='LifeRP '+VERSION+' '+pid
        model['model_identifier']=pid.lower().replace('-','_')+'_body_r5'
        rejected=previous['posture_key'] in ('forward','braced')
        path=E/('diagnostics' if rejected else 'models')/(pid+'.bbmodel');write(path,model)
        previous_output=E/'models'/(pid+'.bbmodel')
        if rejected and previous_output.exists():previous_output.unlink()
        row={k:copy.deepcopy(v) for k,v in previous.items() if k not in ('audit','allowed','classification','model_sha256','source_sha256')}
        row.update(id=pid,source_body_case=body['id'],model_path=rel(path),source_model_path=rel(srcpath),
                   source_body_path=body['models']['measurement'],model_sha256=sha(path),source_model_sha256=sha(srcpath),
                   source_body_sha256=sha(E/body['models']['measurement']),
                   source_model=body['models']['measurement'],source_sha256=sha(E/body['models']['measurement']),
                   case_id=body['id'],body_case=body['id'][2:],
                   input_body_parameters={**body['fixed_body_inputs'],**body['parameters']},
                   source_r4_parameters=copy.deepcopy(previous.get('input_body_parameters',{})),
                   status='NUMERIC_REVIEW_REQUIRED',formal_adoption=False,
                   edit_scope='Only breast_R/breast_L replaced with rigid chest-relative R5 meshes; all saved posture body parts unchanged.')
        row.update(allowed=not rejected,classification='DOCUMENTED_REJECTED_COMBINATION' if rejected else 'ACCEPTED_STATIC_SAMPLE',
                   original_label_ja=previous.get('label_ja',previous['posture_key']))
        if rejected:
            row['label_ja']=row['original_label_ja']+'（不許容）'
            row['rejection']={'reason_ja':'同側上腕が新しい胸の付け根へ入り込む。保存姿勢と腕を変えず、この組み合わせは不許容とする。',
                              'pairs':[['breast_R','arm_R_upper'],['breast_L','arm_L_upper']]}
        posed.append(row)
    assert len(posed)==6,len(posed)
    write(E/'data/posture-rechecks.json',{'version':VERSION,'preserved_saved_postures':True,
          'affected_body_case':body['id'],'new_original_count':6,'poses':posed})
    print(json.dumps({'body_cases':len(cases),'body_models':len(edits),'selected_postures':len(posed),'current_roster':len(current['cases'])}))

if __name__=='__main__':main()
