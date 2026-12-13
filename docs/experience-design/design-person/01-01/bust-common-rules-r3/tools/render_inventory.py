#!/usr/bin/env python3
"""Render the current explicit review candidates for all visible measured cases."""
from pathlib import Path
import argparse,sys,json,math,concurrent.futures
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parents[1];BASE=HERE.parent
REPO=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(BASE/'final-review-r1/tools'))
import final_geometry as g
import common_audit as ca
from render_review import close_view,render_job,sheet,rel,font
from build_comparison import APPROVED_SMALL_SHA256
FIG=HERE/'figures';REND=HERE/'renders'

CURRENT_DERIVATIVE_LABELS={
    'F-control-flesh-high':'旧S2.20固定条件からの派生（体脂肪+1）',
    'bust-s220-face60':'旧S2.20・面角60°からの派生',
    'bust-s180-fixed-direction':'旧S1.80・面角71°からの派生（承認小さめ基準）',
}

def compose_inventory_sheet(page,group,total_pages):
    """Compose existing saved renders only; never open or regenerate models."""
    W=1800;M=30;gap=18;cw=(W-2*M-2*gap)//3;rowh=650;H=125+rowh*len(group)+70
    out=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(out)
    d.text((M,20),f'全測定ケースの胸部｜{page+1:02d} / {total_pages:02d}',font=font(39),fill='#193840')
    d.text((M,78),'同じ縮尺の正面・真横・斜め下。行見出しのS・面角は現行原本の値。',font=font(24),fill='#46646e')
    includes_approved=False
    for ri,c in enumerate(group):
        y=125+ri*rowh;a=c['audit']['sides']['R'];keep=c['decision']=='RETAIN_PASSING_SHAPE';alt='ALTERNATIVE' in c['decision']
        approved=c['current_sha256']==APPROVED_SMALL_SHA256
        includes_approved|=approved
        state='小さめ基準として承認' if approved else '保持' if keep else '別開き候補' if alt else '修正候補'
        title=f"{c['id']} ｜ {state} ｜ 出幅 {a['projection_u']:.3f}u / S {a['edge_u']:.3f}u"
        if c.get('inputs'):title+=f" / 面角 {c['inputs']['pitch_deg']:.3f}°"
        d.text((M,y+8),title,font=font(27),fill='#8b5d20' if alt else '#193840')
        for vi,(v,vl) in enumerate([('front','正面'),('side','真横'),('under','斜め下')]):
            x=M+vi*(cw+gap);yy=y+58
            d.rounded_rectangle((x,yy,x+cw,yy+565),9,fill='#f2f5f6',outline='#d4e0e4',width=2)
            d.text((x+14,yy+8),vl,font=font(22),fill='#46646e')
            im=Image.open(REPO/c['images'][v]).convert('RGBA');im=im.resize((520,520),Image.Resampling.LANCZOS)
            out.paste(im,(x+(cw-520)//2,yy+38),im)
    footer=('D134は小さめの見た目基準として承認。その他の外観・全体の正式採用・Blockbench再読込は別枠。'
            if includes_approved else '原本は保持。別開きは元入力と異なる候補。各図の外観確認・全体の正式採用・Blockbench再読込は別枠。')
    d.text((M,H-48),footer,font=font(23),fill='#46646e')
    dest=FIG/f'inventory-{page+1:02d}.png';out.save(dest,optimize=True)
    return dict(id=f'inventory-{page+1:02d}',title=f'全測定ケースの胸部 {page+1:02d}',path=rel(dest),sha256=g.sha(dest),
                case_ids=[c['id'] for c in group],source_models=[c['current_path'] for c in group],
                source_sha256={c['current_path']:c['current_sha256'] for c in group},same_scale=True,
                rows_show_current_saved_inputs=True,source_case_labels_are_historical=True,
                approved_small_reference_present=includes_approved)

def refresh_labels_only():
    """Update three stale source labels and only the two affected sheets."""
    dest=HERE/'data/measured-case-review.json';data=g.load(dest);cases=data['cases'];changed=[]
    render_snapshot={p:g.sha(REPO/p) for c in cases for p in c['images'].values()}
    model_snapshot={c['current_path']:g.sha(REPO/c['current_path']) for c in cases}
    for c in cases:
        if c['id'] not in CURRENT_DERIVATIVE_LABELS:continue
        c.setdefault('source_case_label',c['label'])
        c['label']=CURRENT_DERIVATIVE_LABELS[c['id']]
        c['source_label_refers_to_original_inputs']=True
        c['current_label_describes_derivative']=True
        if c['current_sha256']==APPROVED_SMALL_SHA256:
            c['appearance_status']='APPROVED_SMALL_VISUAL_REFERENCE'
        changed.append(c['id'])
    updated=[];index={f['id']:i for i,f in enumerate(data['figures'])};total=math.ceil(len(cases)/3)
    for page in range(total):
        group=cases[page*3:page*3+3]
        if not any(c['id'] in CURRENT_DERIVATIVE_LABELS for c in group):continue
        record=compose_inventory_sheet(page,group,total)
        data['figures'][index[record['id']]]=record;updated.append(record['id'])
    assert all(g.sha(REPO/p)==sha for p,sha in render_snapshot.items())
    assert all(g.sha(REPO/p)==sha for p,sha in model_snapshot.items())
    data['source_label_correction']=dict(case_ids=changed,figure_ids=updated,
        source_labels_retained=True,models_changed=0,renders_regenerated=0)
    g.save(dest,data)
    print(json.dumps(data['source_label_correction'],ensure_ascii=False),flush=True)

def labels():
    out={}
    for ed in ['final-review-r1','final-review-r2']:
        for fn in ['body-cases.json','age-cases.json','bust-cases.json']:
            p=BASE/ed/'data'/fn
            if p.exists():
                for c in g.load(p).get('cases',[]):out[c['id']]=c.get('label_ja',c.get('label',c['id']))
    return out

def main():
    der=g.load(HERE/'data/derivative-cases.json');by={r['source_path']:r for r in der['rows']}
    old={r['source_path']:r for r in g.load(HERE/'data/inherited-audit.json')['rows']};names=labels()
    cases=[];jobs={}
    for c in g.load(BASE/'final-review-r2/data/measurements-combined.json')['values']:
        path=c['measurement_model'];before=old[path]['audit']
        if c['sex']!='F' or before['contour_kind']!='VISIBLE_BREAST_PAIR':continue
        r=by[path];current=r.get('current_path',path);after=r.get('audit',before)
        row=dict(id=c['id'],label=names.get(c['id'],c['id']),age=c['age_years'],source_path=path,current_path=current,
            source_sha256=g.sha(REPO/path),current_sha256=g.sha(REPO/current),decision=r['decision'],
            inputs=r.get('inputs'),original_inputs=r.get('original_inputs'),audit=after,images={})
        if c['id'] in CURRENT_DERIVATIVE_LABELS:
            row['source_case_label']=row['label'];row['label']=CURRENT_DERIVATIVE_LABELS[c['id']]
            row['source_label_refers_to_original_inputs']=True;row['current_label_describes_derivative']=True
        for v in ['front','side','under']:
            dest=REND/f'inventory-{c["id"]}-{v}.png';view=close_view(g.load(REPO/current),v);view.update(width=540,height=540,span=11.8)
            key=str(dest);jobs[key]=(current,key,view);row['images'][v]=rel(dest)
        cases.append(row)
    assert len(cases)==53,len(cases)
    focus=['F-lean-cube-small','F-thorax-low-cube-small','F-thinlean','bust-low-s280-explicit-face87']
    index={c['id']:c for c in cases}
    for cid in focus:
        row=index[cid]
        for v in ['front','side','under']:
            path=row['source_path'];dest=REND/f'before-{cid}-{v}.png';view=close_view(g.load(REPO/path),v);view.update(width=540,height=540,span=11.8)
            jobs[str(dest)]=(path,str(dest),view)
    with concurrent.futures.ProcessPoolExecutor(max_workers=2) as ex:
        records=[]
        for i,r in enumerate(ex.map(render_job,jobs.values())):
            records.append(r)
            if (i+1)%30==0:print('Rendered inventory',i+1,'/',len(jobs),flush=True)
    clipped=[r for r in records if r['clipped_vertex_count']]
    assert not clipped,[(r['image'],r['projected_bbox_px']) for r in clipped]
    g.save(HERE/'data/inventory-render-manifest.json',dict(edition=der['edition'],records=records))
    figs=[]
    for page in range(math.ceil(len(cases)/3)):
        figs.append(compose_inventory_sheet(page,cases[page*3:page*3+3],math.ceil(len(cases)/3)))
    for cid in focus:
        c=index[cid];items=[]
        for v,vl in [('front','正面'),('side','真横'),('under','斜め下')]:
            for version in ['before','after']:
                image=rel(REND/f'before-{cid}-{v}.png') if version=='before' else c['images'][v]
                label='変更前・元入力' if version=='before' else '変更後・別開き候補'
                inputs=c.get('original_inputs') if version=='before' else c.get('inputs')
                detail=vl+f" / 開き {inputs['yaw_deg']:.3f}° / S {inputs['edge_u']:.3f}u"
                items.append(dict(label=label,detail=detail,image=image))
        dest=FIG/f'boundary-{cid}.png';sheet(dest,'出幅を保つ別入力｜'+cid,'元の出幅を保つ。開きの変更と、元入力の不成立を別欄に記録する。',items,cell_h=620)
        figs.append(dict(id='boundary-'+cid,title='出幅を保つ別入力 '+cid,path=rel(dest),sha256=g.sha(dest),case_ids=[cid],
                         source_models=[c['source_path'],c['current_path']],source_sha256={c['source_path']:c['source_sha256'],c['current_path']:c['current_sha256']},same_scale=True))
    g.save(HERE/'data/measured-case-review.json',dict(edition=der['edition'],visible_case_count=len(cases),cases=cases,figures=figs))
    print(json.dumps({'visible_cases':len(cases),'renders':len(records),'figures':len(figs)}),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--refresh-labels-only',action='store_true');args=parser.parse_args()
    refresh_labels_only() if args.refresh_labels_only else main()
