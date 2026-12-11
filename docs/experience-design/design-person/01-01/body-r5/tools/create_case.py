#!/usr/bin/env python3
"""Export one saved or explicitly specified BODY-R5 case.

Saved cases are copied byte-for-byte from their referenced originals. New
small-bust and controlled skeleton cases export only measurement/T/seat.
They receive numeric read-back verification and still require visual review.
Existing destinations are refused, and no saved source model is overwritten.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import shutil
import sys
import tempfile

EDITION = Path(__file__).resolve().parents[1]
REPO = next(p for p in EDITION.parents if (p/'.git').exists())
R4 = EDITION.parent/'body-r4'
VERSION = 'P01-01-BODY-R5'
BASE_COMMIT = '495d2918afa94d94121449c887861a70cd4ad9da'
POSES = ('measurement','T','seat')
SMALL_SOURCES = ('F-bust-small','F-thin-bust-small','F-lean-bust-small','F-thinlean-fit-strong')
SKELETON_AXES = {'shoulder_span','rib_width','rib_depth','pelvis_width','torso_leg','arm_length'}


def load(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path, value):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def module(name, path):
    """Load by explicit path; R4 and R5 both have a file named bust_rules.py."""
    if name in sys.modules:return sys.modules[name]
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod
    spec.loader.exec_module(mod)
    return mod


def rel(path):
    p=Path(path).resolve()
    return str(p.relative_to(REPO)) if p.is_relative_to(REPO) else str(p)


def case_index(edition):
    """Accept incomplete publication assembly without inventing a manifest."""
    names=('cases.json','comparison-cases.json','bust-cases.json','skeleton-cases.json')
    result={};origins={}
    for name in names:
        path=edition/'data'/name
        if not path.is_file():continue
        for row in load(path).get('cases',[]):
            cid=row['id']
            if cid in result:
                before={k:str((edition/v).resolve()) for k,v in result[cid]['models'].items()}
                after={k:str((edition/v).resolve()) for k,v in row['models'].items()}
                if before!=after:raise ValueError('Conflicting saved model references for '+cid)
            result[cid]=copy.deepcopy(row)
            origins.setdefault(cid,[]).append(rel(path))
    return result,origins


def source_models(case, edition):
    models={}
    for pose,raw in case['models'].items():
        path=(edition/raw).resolve()
        if not path.is_file() or path.suffix!='.bbmodel' or not path.is_relative_to(REPO):
            raise ValueError('Source model is missing or outside this repository: '+str(path))
        expected=case.get('model_files',{}).get(pose,{}).get('sha256')
        actual=digest(path)
        if expected and expected!=actual:raise ValueError('Saved source hash mismatch: '+str(path))
        models[pose]=path
    if len(models)!=3:raise ValueError('A saved body case must reference exactly three fixture originals')
    return models


def validate_id(value):
    if not isinstance(value,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',value):
        raise ValueError('Identifier must use 1-80 ASCII letters, digits, dots, hyphens or underscores')
    return value


def validate_skeleton(sex, parameters):
    if sex not in ('M','F'):raise ValueError('A skeleton case requires --sex M or F')
    if not isinstance(parameters,dict):raise ValueError('Skeleton parameters must be a JSON object')
    extra=set(parameters)-SKELETON_AXES
    if extra:raise ValueError('Unknown skeleton inputs: '+', '.join(sorted(extra)))
    for name,value in parameters.items():
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not -1<=value<=1:
            raise ValueError(name+' must be a finite number in [-1,1]; bool, strings and clamping are not accepted')


def export_case(output, *, saved_case_id=None, source_case=None, projection_u=None,
                edge_degrees=None, sex=None, skeleton_parameters=None, identifier=None):
    dest=Path(output).expanduser()
    if dest.exists() or dest.is_symlink():raise ValueError('Destination already exists; no overwrite')
    mode_count=sum(x is not None for x in (saved_case_id,source_case,skeleton_parameters))
    if mode_count!=1:raise ValueError('Choose exactly one saved ID, small-bust source, or skeleton parameter object')
    if saved_case_id is not None:
        if any(x is not None for x in (projection_u,edge_degrees,sex)):
            raise ValueError('Saved-case copying does not accept geometry inputs')
        index,origins=case_index(EDITION)
        if saved_case_id not in index:raise ValueError('Unknown saved case ID: '+saved_case_id)
        case=copy.deepcopy(index[saved_case_id]);sources=source_models(case,EDITION)
        ident=validate_id(identifier or saved_case_id);mode='saved-byte-copy'
    elif source_case is not None:
        if sex is not None:raise ValueError('The explicit small-bust sources already specify adult female sex')
        if source_case not in SMALL_SOURCES:raise ValueError('Unsupported R4 small-bust source')
        index,origins=case_index(R4)
        if source_case not in index:raise ValueError('The selected saved R4 source is unavailable')
        source=copy.deepcopy(index[source_case]);sources=source_models(source,R4)
        if set(sources)!=set(POSES):raise ValueError('Small-bust source must provide measurement, T and seat')
        ident=validate_id(identifier or 'custom-small')
        p=.64 if projection_u is None else projection_u;a=15 if edge_degrees is None else edge_degrees
        # Apply's input checks are run before any output directory is created.
        author=module('r5_single_bust_rules',EDITION/'tools/bust_rules.py')
        independent=module('r5_single_mesh_verify',EDITION/'tools/verify_revision.py')
        author.apply_bust_mesh(load(sources['measurement']),p,a)
        mode='explicit-small-bust'
        case={'id':ident,'sex':'F','age':25,'source_case_id':source_case,
              'parameters':{'bust_projection_u':float(p),'bust_edge_degrees':float(a)},
              'source_parameters':copy.deepcopy(source['parameters']),
              'fixed_body_inputs':{k:copy.deepcopy(v) for k,v in source['parameters'].items() if k not in ('bust','bust_fit','bust_tilt')}}
    else:
        if projection_u is not None or edge_degrees is not None:
            raise ValueError('Controlled skeleton cases do not accept small-bust inputs')
        validate_skeleton(sex,skeleton_parameters)
        author=module('r5_single_skeleton_rules',EDITION/'tools/build_skeleton.py')
        author.inherited.validate(sex,25,{k:v for k,v in skeleton_parameters.items() if k!='arm_length'})
        ident=validate_id(identifier or 'custom-'+sex+'-skeleton');mode='explicit-skeleton'
        case={'id':ident,'sex':sex,'age':25,'parameters':copy.deepcopy(skeleton_parameters),
              'fixed_inputs':{'height':0.,'muscle':0.,'flesh':0.,'belly':0.,'bust':0.}}
        sources={}
        for pose in ('open','relaxed_down'):
            path=author.independent.geometry.source_path(sex,pose)
            sources['standard-'+pose]=Path(path).resolve()
    initial_sources={k:{'path':rel(p),'sha256':digest(p)} for k,p in sources.items()}
    with tempfile.TemporaryDirectory(prefix='liferp-r5-one-case-') as td:
        temp=Path(td);(temp/'models').mkdir();reviews=[];records={};outputs={}
        if mode=='explicit-skeleton':
            pool={pose:author.derive_one(sex,pose,skeleton_parameters) for pose in POSES}
            layout=author.inherited.extended_layout(row[0] for row in pool.values())
            layout.update(version='BODY-R5-CUSTOM-SKELETON-UV',purpose='one explicit case only')
            write(temp/'atlas-layout.json',layout)
        poses=list(case['models']) if mode=='saved-byte-copy' else list(POSES)
        for pose in poses:
            target=temp/'models'/f'{ident}__{pose}.bbmodel'
            if mode=='saved-byte-copy':
                src=sources[pose];shutil.copyfile(src,target)
                same=digest(src)==digest(target)
                if not same:raise ValueError('Byte-copy verification failed: '+pose)
                reviews.append({'pose':pose,'pass':True,'kind':'byte-exact saved-original reproduction',
                                'source_path':rel(src),'source_sha256':digest(src),'output_sha256':digest(target)})
                records[pose]={'source_path':rel(src),'source_sha256':digest(src),'copied_byte_exactly':True}
            elif mode=='explicit-small-bust':
                original=load(sources[pose]);model,record=author.apply_bust_mesh(original,p,a)
                model['name']='LifeRP '+VERSION+' '+ident+' '+pose
                model['model_identifier']=ident.lower().replace('-','_')+'_'+pose.lower()
                write(target,model);actual=load(target)
                unchanged=independent.unchanged_audit(actual,original)
                geometry=independent.breast_geometry_audit(actual,case['parameters'])
                errors=unchanged['errors']+geometry['errors']
                review={'pose':pose,'pass':not errors,'errors':errors,'unchanged':unchanged,'geometry':geometry}
                reviews.append(review);records[pose]=record
                if errors:raise ValueError('New small-bust geometry rejected in '+pose+': '+'; '.join(errors))
            else:
                model,record,before=pool[pose]
                model,uv,png=author.inherited.base.apply_atlas(model,layout)
                model['name']='LifeRP '+VERSION+' '+ident+' '+pose
                model['model_identifier']=ident.lower().replace('-','_')+'_'+pose.lower()
                model['textures'][0]['name']=model['textures'][0]['name'].replace('BODY-R1','BODY-R5-custom')
                write(target,model);actual=load(target)
                review=author.independent.audit_model(case,pose,target,model=actual)
                standard,_=author.inherited.derive_one(sex,pose,25)
                inv=author.independent_invariants(actual,before,standard,skeleton_parameters,pose)
                review['R5_invariants']=inv;review['errors']+=inv['errors'];review['pass']=review['pass'] and inv['pass']
                # A temporary path is not a useful persisted artifact locator.
                review['path']='models/'+target.name
                reviews.append(review);records[pose]=record
                if not review['pass']:raise ValueError('New skeleton geometry rejected in '+pose+': '+'; '.join(review['errors']))
                if pose=='measurement':(temp/'plain.png').write_bytes(png)
            outputs[pose]={'path':'models/'+target.name,'sha256':digest(target)}
        if mode=='explicit-skeleton':
            import numpy as np
            sizes=[{e['name']:np.asarray(e['to'])-e['from'] for e in load(temp/outputs[pose]['path'])['elements']} for pose in POSES]
            if any(set(sizes[0])!=set(s) or any(not np.allclose(s[n],sizes[0][n],atol=1e-9,rtol=0) for n in s) for s in sizes[1:]):
                raise ValueError('Skeleton local dimensions disagree across three fixtures')
        after={k:digest(path) for k,path in sources.items()}
        if any(after[k]!=initial_sources[k]['sha256'] for k in sources):
            raise ValueError('A source original changed while creating the case')
        status='REPRODUCED_SHA256_MATCH' if mode=='saved-byte-copy' else 'NUMERIC_PASS_VISUAL_REVIEW_REQUIRED'
        case.update(id=ident,version=VERSION,base_commit=BASE_COMMIT,mode=mode,
                    models={k:v['path'] for k,v in outputs.items()},model_files=outputs,status=status,
                    formal_adoption=False,source_originals=initial_sources)
        if mode=='saved-byte-copy':case['source_manifests']=origins[saved_case_id]
        write(temp/'case.json',case)
        write(temp/'audit.json',{'version':VERSION,'status':status,'formal_adoption':False,
            'mode':mode,'numeric_reviews':reviews,'authoring_records':records,
            'sources':initial_sources,'source_hashes_after':after,'source_files_unchanged':True,
            'models':outputs,'whole_collection_regenerated':False,'input_clamping':False,
            'visual_review':'New inputs require review of front, side, oblique and actual sections before publication.',
            'static_postures':'This exports three fixtures only. Separate posture constraints still apply.'})
        # copytree creates the destination exclusively; any existing path fails.
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copytree(temp,dest)
    return {'status':status,'case_id':ident,'mode':mode,'output':str(dest.resolve()),'models':outputs,
            'formal_adoption':False,'source_files_unchanged':True}


def json_object(raw):
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:raise ValueError('Repeated JSON key: '+key)
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--case-id');modes.add_argument('--source-case',choices=SMALL_SOURCES)
    modes.add_argument('--skeleton-parameters',help='JSON object containing the six independent skeleton inputs')
    parser.add_argument('--sex',choices=('M','F'))
    parser.add_argument('--projection-u',type=float);parser.add_argument('--edge-degrees',type=float)
    parser.add_argument('--id',dest='identifier');parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    try:
        parameters=json_object(args.skeleton_parameters) if args.skeleton_parameters is not None else None
        result=export_case(args.output,saved_case_id=args.case_id,source_case=args.source_case,
                           projection_u=args.projection_u,edge_degrees=args.edge_degrees,
                           sex=args.sex,skeleton_parameters=parameters,identifier=args.identifier)
    except (ValueError,TypeError,KeyError,FileExistsError,json.JSONDecodeError) as exc:
        print(json.dumps({'status':'REJECTED','reason':str(exc),'exported':False},ensure_ascii=False));return 2
    print(json.dumps(result,ensure_ascii=False));return 0


if __name__=='__main__':raise SystemExit(main())
