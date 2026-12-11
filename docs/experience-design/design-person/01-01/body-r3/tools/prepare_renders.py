#!/usr/bin/env python3
"""Select current source paths; never generate or alter body geometry."""
import copy,json,sys,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; R2=ROOT.parent/'body-r2'
REPO=next(p for p in ROOT.parents if (p/'.git').exists())
def load(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--sections',type=Path);args=ap.parse_args()
    cases={r['id']:r for r in load(ROOT/'data/cases.json')['cases']}
    names={Path(v).name:(ROOT/v).resolve() for c in cases.values() for v in c['models'].values()}
    names.update({p.name:p for p in (ROOT/'models').glob('*_checker.bbmodel')})
    names.update({p.name:p for p in (ROOT/'models').glob('*_lines.bbmodel')})
    jobs=[]
    for j in load(R2/'data/render-jobs.json')['jobs']:
        j=copy.deepcopy(j)
        if j['id'].startswith(('posture-','diagnostic-')):continue
        if j['id'].startswith(('before-','detail-')) and not j['id'].endswith('lean-narrow'):continue
        if not j['id'].startswith('before-') and Path(j['model_path']).name in names:
            j['model_path']=str(names[Path(j['model_path']).name].relative_to(REPO))
        jobs.append(j)
    groups=load(R2/'data/review-plan.json')['bust_groups']
    section_jobs=[]
    for g in groups:
        mid=load(ROOT/cases[g['ids'][1]]['models']['measurement']);ch=next(e for e in mid['elements'] if e['name']=='chest')
        cy=(ch['from'][1]+ch['to'][1])/2-.3
        for cid in g['ids']:
            path=(ROOT/cases[cid]['models']['measurement']).resolve();rid='bustdetail-'+cid
            jobs.append({'id':rid,'model_path':str(path.relative_to(REPO)), 'views':[{'name':v,'direction':d,'center':[0,cy,-.3],'span':9,'width':720,'height':720,'selected_names':['chest','abdomen','neck','breast_R','breast_L']} for v,d in [('front',[0,0,-1]),('side',[1,0,0]),('oblique',[.65,.12,-1])]]})
            section_jobs.append((rid,path,cy))
        cid=g['ids'][0];path=R2/'models'/(cid+'__measurement.bbmodel')
        jobs.append({'id':'oldsmall-'+cid,'model_path':str(path.relative_to(REPO)),'role':'explicit old R2 small-bust comparison only','views':[{'name':v,'direction':d,'center':[0,cy,-.3],'span':9,'width':720,'height':720,'selected_names':['chest','abdomen','neck','breast_R','breast_L']} for v,d in [('front',[0,0,-1]),('side',[1,0,0])]]})
    jobs.extend(load(ROOT/'data/postures.json')['jobs'])
    write(ROOT/'data/render-jobs.json',{'version':'P01-01-BODY-R3','base_commit':'bcd6fd3b6f571a9861508a8c9052da143069b232','jobs':jobs})
    if args.sections:
        args.sections.mkdir(parents=True,exist_ok=True)
        sys.path.insert(0,str(R2/'tools'));import section_figures as sec
        original=sec.section_data
        sec.section_data=lambda model_path,plane_x=None:original(model_path,1.0)
        records=[]
        for rid,path,cy in section_jobs:
            rec=sec.render_compact_section(path,args.sections/(rid+'__section.png'),{'y_u':[cy-4,cy+4],'z_u':[-4.3,3.7]},rid)
            records.append(rec)
        write(ROOT/'data/section-render-records.json',{'version':'P01-01-BODY-R3','common_x_u':1.0,'method':'Exact oriented cube edge intersections; same plane and coordinate limits within group','models':records})
        mf=args.sections/'render-manifest.json';manifest=load(mf);lookup={r['id']:r for r in manifest['models']}
        for rec in records:
            assert rec['id'] in lookup,'render views first'
            assert lookup[rec['id']]['source_sha256']==rec['source_sha256'],'source changed after render'
            lookup[rec['id']]['views'].update(rec['views'])
        manifest['edition']='P01-01-BODY-R3';manifest['models']=list(lookup.values());write(mf,manifest)
    print(json.dumps({'jobs':len(jobs),'views':sum(len(j['views']) for j in jobs),'section_jobs':len(section_jobs)}))
if __name__=='__main__':main()
