#!/usr/bin/env python3
"""Select BODY-R4 render jobs from saved originals; never author body geometry.

The R3 job list supplies unchanged coverage. Only pointers of affected cases are
replaced. Extra groups request the precise views they need. --sections adds
mathematically exact saved-cuboid sections after the ordinary Blender renders.
"""
from __future__ import annotations
import argparse,copy,json,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PRIOR=ROOT.parent/'body-r3'
R2=ROOT.parent/'body-r2'
REPO=next(p for p in ROOT.parents if (p/'.git').exists())
VERSION='P01-01-BODY-R4'
BASE_COMMIT='3243e748b5841a7398bc098b8dfbe4aeea86a3f8'
DIRECTIONS={'front':[0,0,-1],'side':[1,0,0],'back':[0,0,1],'oblique':[.65,.12,-1]}

def load(p):return json.loads(Path(p).read_text())
def write(p,j):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
def resolve_model(raw,edition=ROOT):
 p=Path(raw);return p.resolve() if p.is_absolute() else (edition/p).resolve()
def model_elements(path):return {e['name']:e for e in load(path)['elements']}
def cases():
 result={r['id']:r for r in load(ROOT/'data/cases.json')['cases']}
 p=ROOT/'data/comparison-cases.json'
 if p.exists():result.update({r['id']:r for r in load(p)['cases']})
 return result

def make_jobs():
 current=cases()
 canonical={r['id']:r for r in load(ROOT/'data/cases.json')['cases']}
 names={Path(raw).name:(cid,pose,resolve_model(raw)) for cid,c in canonical.items() for pose,raw in c['models'].items()}
 jobs=[];section_jobs={}
 measures={r['case_id']:r for r in load(ROOT/'data/measurements.json')['values']}
 prior_cases={r['id']:r for r in load(PRIOR/'data/cases.json')['cases']}
 for cid,c in prior_cases.items():
  for pose,raw in c['models'].items():
   if cid in canonical and pose in canonical[cid]['models']:
    names[Path(raw).name]=(cid,pose,resolve_model(canonical[cid]['models'][pose]))
 for old in load(PRIOR/'data/render-jobs.json')['jobs']:
  j=copy.deepcopy(old);jid=j['id']
  if jid.startswith('oldsmall-'):
   cid=jid.removeprefix('oldsmall-')
   p=resolve_model(prior_cases[cid]['models']['measurement'],PRIOR)
   j.update(model_path=str(p.relative_to(REPO)),role='explicit preserved BODY-R3 small-bust reference; not current R4 proposal')
  elif not jid.startswith('before-') and Path(j['model_path']).name in names:
   cid,pose,p=names[Path(j['model_path']).name]
   j.update(model_path=str(p.relative_to(REPO)),case_id=cid)
  if jid.startswith('bustdetail-'):
   p=REPO/j['model_path'];es=model_elements(p);cy=(es['chest']['from'][1]+es['chest']['to'][1])/2-.3
   section_jobs[jid]=(p,cy)
  jobs.append(j)
 # Updated/targeted posture rows can be appended without regenerating R3's 36.
 for postpath in (ROOT/'data/postures.json',ROOT/'data/posture-rechecks.json'):
  if postpath.exists():
   for row in load(postpath).get('jobs',[]):
    j=copy.deepcopy(row);p=Path(j['model_path'])
    if not p.is_absolute() and not str(p).startswith('docs/'):
     j['model_path']=str(resolve_model(p).relative_to(REPO))
    jobs.append(j)
 lookup={j['id']:j for j in jobs}
 planpath=ROOT/'data/comparison-plan.json';plan=load(planpath) if planpath.exists() else {'groups':[]}
 for g in plan.get('groups',[]):
  views=g.get('views',['front','side']);pose=g.get('pose','measurement')
  suffix='' if pose=='measurement' else '-'+pose
  ids=g.get('case_ids',[])
  jids=g.get('job_ids') or [g.get('job_prefix','')+cid+suffix for cid in ids]
  detail='detail' in g.get('job_prefix','')
  first_path=(REPO/lookup[jids[0]]['model_path']) if g.get('job_ids') and jids[0] in lookup else resolve_model(current[ids[0]]['models'][pose]) if ids else None
  first_es=model_elements(first_path) if first_path else None
  if first_es:
   chest=first_es['chest'];cy=(chest['from'][1]+chest['to'][1])/2-.3
   if 'belly' in g.get('kind',g.get('id','')):
    cy=(first_es['abdomen']['to'][1]+first_es['pelvis']['from'][1])/2
  for i,jid in enumerate(jids):
   if g.get('job_ids') and jid in lookup:
    j=lookup[jid];cid=j.get('case_id') or (ids[0] if len(ids)==1 else ids[i] if i<len(ids) else None);p=REPO/j['model_path']
   elif i<len(ids):
    cid=ids[i];p=resolve_model(current[cid]['models'][pose])
   elif jid in lookup:
    j=lookup[jid];cid=j.get('case_id');p=REPO/j['model_path']
   else:raise KeyError('Unknown explicit render job: '+jid)
   if jid not in lookup:
    lookup[jid]={'id':jid,'model_path':str(p.relative_to(REPO)),'pose':pose,'views':[]}
   j=lookup[jid]
   if cid:j['case_id']=cid
   if pose=='seat' and not j.get('seat_helper') and cid in measures:
    template=lookup.get(current[cid]['sex']+'-standard-seat',{}).get('seat_helper',{'half_width':4.8,'z_min':-6.2,'z_max':1.8})
    j['seat_helper']={**template,'y':measures[cid]['seat_surface_y_u']}
   assert (REPO/j['model_path']).resolve()==p,'One render ID points at different models: '+jid
   current_views={v if isinstance(v,str) else v['name']:v for v in j['views']}
   for view in views:
    if view=='section':
     section_jobs[jid]=(p,cy)
     continue
    if view in current_views:continue
    if detail:
     belly='belly' in g.get('kind',g.get('id',''))
     selected=(['chest','breast_R','breast_L','abdomen','pelvis','leg_R_thigh','leg_L_thigh'] if belly else ['chest','abdomen','neck','breast_R','breast_L'])
     selected=[n for n in selected if n in model_elements(p)]
     spec={'name':view,'direction':DIRECTIONS[view],'center':[0,cy,-.3], 'span':10 if belly else 9,'width':720,'height':720,'selected_names':selected}
    elif pose=='seat':
     spec={'name':view,'direction':DIRECTIONS[view],'center':[0,12,-4],'span':30,'width':1080,'height':900}
    elif pose=='T':
     spec={'name':view,'direction':DIRECTIONS[view],'center':[0,16,0],'span':36,'width':1080,'height':900}
    else:spec=view
    current_views[view]=spec
   j['views']=list(current_views.values())
   # A section-only job still needs a provenance row from the main renderer.
   if not j['views']:
    j['views']=[{'name':'side','direction':[1,0,0],'center':[0,cy,-.3],'span':9,'width':720,'height':720,'selected_names':['chest','abdomen','neck','breast_R','breast_L']}]
   lookup[jid]=j
  # Preserve full-body comparisons, then expose the lower-abdomen junction in a
  # same-source inset with the occluding arms omitted from the render only.
  if ids and not g.get('job_ids') and (g.get('kind') in ('belly','seat')):
   inset_prefix='seatdetail-' if pose=='seat' else 'bellydetail-'
   ces=first_es
   if pose=='seat':
    icy=(ces['abdomen']['to'][1]+ces['pelvis']['from'][1])/2-1.2
    icenter=[0,icy,-2.2];ispan=12.
   else:
    icy=(ces['abdomen']['to'][1]+ces['pelvis']['from'][1])/2
    icenter=[0,icy,-.3];ispan=10.
   for cid in ids:
    ip=resolve_model(current[cid]['models'][pose]);iid=inset_prefix+cid+suffix
    selected=[name for name in ('chest','breast_R','breast_L','abdomen','pelvis','leg_R_thigh','leg_L_thigh') if name in model_elements(ip)]
    lookup[iid]={'id':iid,'case_id':cid,'model_path':str(ip.relative_to(REPO)),'pose':pose,
                 'role':'same-source lower-abdomen junction inset; original breasts retained, arms excluded from drawing only',
                 'views':[{'name':'side','direction':[1,0,0],'center':icenter,'span':ispan,'width':720,'height':720,'selected_names':selected,'intentional_partial_body_crop':True,'crop_purpose':'Lower abdomen/pelvis/thigh junction at shared framing; arms not shown'}]}
 return list(lookup.values()),section_jobs

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--sections',type=Path);args=ap.parse_args()
 jobs,section_jobs=make_jobs()
 write(ROOT/'data/render-jobs.json',{'version':VERSION,'base_commit':BASE_COMMIT,'jobs':jobs})
 if args.sections:
  sys.path.insert(0,str(R2/'tools'));import section_figures as sec
  original=sec.section_data
  sec.section_data=lambda model_path,plane_x=None:original(model_path,1.0)
  records=[];args.sections.mkdir(parents=True,exist_ok=True)
  for jid,(path,cy) in section_jobs.items():
   rec=sec.render_compact_section(path,args.sections/(jid+'__section.png'),{'y_u':[cy-4,cy+4],'z_u':[-4.3,3.7]},jid)
   records.append(rec)
  write(ROOT/'data/section-render-records.json',{'version':VERSION,'common_x_u':1.0,'method':'Exact oriented cube edge intersections; same plane and coordinate limits','models':records})
  mf=args.sections/'render-manifest.json';manifest=load(mf);lookup={r['id']:r for r in manifest['models']}
  for rec in records:
   assert rec['id'] in lookup,'render ordinary views before sections: '+rec['id']
   assert lookup[rec['id']]['source_sha256']==rec['source_sha256'],'render source changed: '+rec['id']
   lookup[rec['id']]['views'].update(rec['views'])
  manifest['edition']=VERSION;manifest['models']=list(lookup.values());write(mf,manifest)
 print(json.dumps({'jobs':len(jobs),'ordinary_views':sum(len(j['views']) for j in jobs),'section_jobs':len(section_jobs),'edition':VERSION}))

if __name__=='__main__':main()
