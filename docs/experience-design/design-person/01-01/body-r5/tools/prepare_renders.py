"""Select changed R5 views and verify/reuse unchanged R4 raw views."""
from pathlib import Path
import argparse, copy, json, shutil, sys
import numpy as np
from geometry import read,write,sha,elems,section
E=Path(__file__).resolve().parents[1];R4=E.parent/'body-r4'
REPO=next(p for p in E.parents if (p/'.git').exists())
DIRS={'front':[0,0,-1],'side':[1,0,0],'oblique':[.65,.12,-1]}

def detail(cid,path):
    es=elems(read(path));ch=es['chest'];cy=(ch['from'][1]+ch['to'][1])/2-.3
    return {'id':'detail-'+cid,'case_id':cid,'model_path':str(path.relative_to(REPO)),
      'pose':'measurement','views':[{'name':v,'direction':d,'center':[0,cy,-.3],'span':9.,
         'width':720,'height':720,'selected_names':[n for n in ['chest','abdomen','neck','breast_R','breast_L'] if n in es],
         'intentional_partial_body_crop':True,'crop_purpose':'Chest, breast, abdomen and neck at fixed framing'} for v,d in DIRS.items()]}

def prepare(output,old_renders):
    cases=read(E/'data/bust-cases.json')['cases'];jobs=[]
    for c in cases:jobs.append(detail(c['id'],(E/c['models']['measurement']).resolve()))
    for c in cases:
        if c['id']=='F-bust-small':jobs.append({'id':c['id'],'case_id':c['id'],'model_path':str((E/c['models']['measurement']).relative_to(REPO)),'pose':'measurement','views':['front','side','oblique']})
    for row in read(E/'data/posture-rechecks.json')['poses']:
        jobs.append({'id':row['id'],'case_id':row['source_body_case'],'model_path':str((E/row['model_path']).relative_to(REPO)),
                     'pose':'static_posture','views':['front','side']})
    new=copy.deepcopy(jobs)
    before=['F-bust-small','F-thin-bust-small','F-lean-bust-small']
    refs=['F-standard','F-bust-large','F-thorax-low','F-thin-bust-large','F-lean','F-lean-bust-large']
    prior={c['id']:c for c in read(R4/'data/cases.json')['cases']}
    manifest_path=output/'render-manifest.json';manifest=read(manifest_path) if manifest_path.exists() else {'models':[]}
    existing={r['id']:r for r in manifest['models']};old=read(old_renders/'render-manifest.json') if old_renders else None
    ol={r['id']:r for r in old['models']} if old else {}
    for cid in before+refs:
        alias=('r4-' if cid in before else 'saved-')+cid
        path=(R4/prior[cid]['models']['measurement']).resolve();j=detail(cid,path);j['id']=alias;j['role']='unchanged fixed R4 reference'
        jobs.append(j);oldid=('detail-' if cid in before else 'bustdetail-')+cid
        if oldid in ol:
            row=copy.deepcopy(ol[oldid]);assert sha(path)==row['source_sha256']
            row.update(id=alias,case_id=cid,model_path=str(path.relative_to(REPO)),
               reuse_source={'edition':'BODY-R4','job':oldid,'renderer':old['renderer'],'verified_source_sha256':sha(path)})
            for view,rec in row['views'].items():
                src=old_renders/rec['image'];assert sha(src)==rec['image_sha256']
                name=alias+'__'+view+'.png';shutil.copy2(src,output/name);rec['image']=name
            existing[alias]=row
        else:new.append(j)
    for cid in ('M-mixed-edge','F-mixed-edge'):
        alias='context-'+cid;path=(R4/prior[cid]['models']['measurement']).resolve()
        j={'id':alias,'case_id':cid,'model_path':str(path.relative_to(REPO)),
           'pose':'measurement','views':['front'],'role':'unchanged R4 combination reference'}
        jobs.append(j)
        if cid in ol:
            row=copy.deepcopy(ol[cid]);assert sha(path)==row['source_sha256']
            row.update(id=alias,case_id=cid,model_path=str(path.relative_to(REPO)),
                       reuse_source={'edition':'BODY-R4','job':cid,'renderer':old['renderer'],'verified_source_sha256':sha(path)})
            row['views']={'front':row['views']['front']}
            rec=row['views']['front'];src=old_renders/rec['image'];assert sha(src)==rec['image_sha256']
            name=alias+'__front.png';shutil.copy2(src,output/name);rec['image']=name;existing[alias]=row
        else:new.append(j)
    skeleton=read(E/'data/skeleton-render-jobs.json')['jobs'];jobs+=skeleton
    manifest['models']=list(existing.values());write(manifest_path,manifest)
    write(E/'data/render-jobs.json',{'version':'P01-01-BODY-R5','jobs':jobs})
    write(E/'data/new-render-jobs.json',{'version':'P01-01-BODY-R5','jobs':new})
    print(json.dumps({'jobs':len(jobs),'new_render_jobs':len(new),'reference_jobs':len(before+refs)+2}))

def sections(output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    from matplotlib import font_manager
    JP=font_manager.FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    plt.rcParams['axes.unicode_minus']=False
    manifest=read(output/'render-manifest.json');records={r['id']:r for r in manifest['models']};sections=[]
    styles={'neck':('#a8b9b2','#647b75'),'abdomen':('#b8c3cb','#667a88'),'chest':('#70bbcf','#26778c'),'breast_R':('#f2b070','#ac6124')}
    for j in read(E/'data/render-jobs.json')['jobs']:
        if not (j['id'].startswith(('detail-','r4-','saved-'))):continue
        row=records[j['id']];path=REPO/j['model_path'];assert sha(path)==row['source_sha256'];es=elems(read(path));ch=es['chest'];cy=(ch['from'][1]+ch['to'][1])/2-.3
        polys={n:section(es[n],1.) for n in styles if n in es}
        fig,ax=plt.subplots(figsize=(6,6),dpi=120);fig.patch.set_facecolor('#f3f6f7');ax.set_facecolor('#f3f6f7')
        for name,(color,edge) in styles.items():
            if not polys.get(name):continue
            yz=np.asarray(polys[name]);ax.add_patch(Polygon(yz[:,::-1],facecolor=color,edgecolor=edge,alpha=.55,lw=1.4))
        ax.set_xlim(3.7,-4.3);ax.set_ylim(cy-4,cy+4);ax.set_aspect('equal')
        ax.grid(color='#dbe3e7',lw=.5);ax.tick_params(labelsize=9)
        ax.set_title('実断面 X=1.0u',fontproperties=JP,fontsize=12,pad=12)
        ax.set_xlabel('前後 Z（u）  右が前方',fontproperties=JP,fontsize=10)
        ax.set_ylabel('高さ Y（u）',fontproperties=JP,fontsize=10)
        ax.axvline(ch['from'][2],color='#26778c',ls='--',lw=.8)
        ax.axvline(ch['to'][2],color='#26778c',ls='--',lw=.8)
        ax.text(.04,.95,'青：胸郭  橙：胸\n実際の辺と切断面の交点',transform=ax.transAxes,fontproperties=JP,fontsize=9,va='top',bbox={'facecolor':'white','alpha':.8,'edgecolor':'none'})
        fig.subplots_adjust(left=.12,right=.96,bottom=.12,top=.9)
        dest=output/(j['id']+'__section.png');fig.savefig(dest,dpi=120);plt.close(fig)
        row['views']['section']={'name':'section','projection':'exact_section','width':720,'height':720,'image':dest.name,'image_sha256':sha(dest),
          'plane_x_u':1.,'source_sha256':sha(path),'limits':{'y':[cy-4,cy+4],'z':[-4.3,3.7]},'polygons_yz_u':polys,'same_limits_within_context':True}
        sections.append({'id':j['id'],'model_path':j['model_path'],'model_sha256':sha(path),**row['views']['section']})
    manifest['models']=list(records.values());manifest['edition']='P01-01-BODY-R5';write(output/'render-manifest.json',manifest)
    write(E/'data/section-records.json',{'version':'P01-01-BODY-R5','sections':sections})
    print(json.dumps({'section_count':len(sections)}))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--old-renders',type=Path);ap.add_argument('--sections',action='store_true');a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    sections(a.output) if a.sections else prepare(a.output,a.old_renders)
