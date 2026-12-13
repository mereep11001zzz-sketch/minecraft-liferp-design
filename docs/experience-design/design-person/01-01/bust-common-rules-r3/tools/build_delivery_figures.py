#!/usr/bin/env python3
"""Two review sheets from the same saved models used in this R3 edition."""
from pathlib import Path
import concurrent.futures
import json
import sys

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(HERE.parent/'final-review-r1/tools'))
import final_geometry as g
import render_final as renderer
from render_review import sheet, rel

def read(p):return json.loads(p.read_text())

def job(row):
    return renderer.render_model(REPO/row['model'],HERE/'renders'/row['file'],row['view'])

def main():
    comp=read(HERE/'data/comparison-cases.json')
    ci={r['id']:r for r in comp['cases']}
    records=[];items=[]
    names={'small-broad-root':'小さめ｜承認基準 D134','middle-broad-root':'中間｜出幅を保持','large-retained':'大きめ｜既存形を保持'}
    source=[]
    for view,label in [('front','正面'),('side','真横'),('under','斜め下')]:
        for cid in names:
            c=ci[cid];r=HERE/'renders'/f'{cid}-{view}.png'
            rr=read(r.with_suffix('.json'))
            assert rr['inputs']['model_sha256']==c['sha256']
            es=g.elems(read(REPO/c['path']));a=g.audit_bust({'elements':list(es.values())})['sides']['R']
            items.append(dict(label=names[cid],detail=f"{label} ／ 前への出幅 {a['projection_u']:.6f}u",image=rel(r)))
            source.append(c['path'])
    out=HERE/'figures/major-size-comparison.png'
    layout=sheet(out,'承認された小さめから、中間・大きめへ','保存原本の正面・真横・斜め下を、同じ縮尺・同じ照明で比較。',items,cols=3,cell_h=560,
                 footer='小さめD134のみ見た目の基準として承認。他の入力は同じ規則のレビュー候補。正式採用なし。')
    records.append(dict(id='major-size-comparison',title='承認小さめ・中間・大きめの主要比較',path=rel(out),sha256=g.sha(out),same_scale=True,
                        source_models=list(dict.fromkeys(source)),source_sha256={p:g.sha(REPO/p) for p in source},**layout))

    atlas=read(HERE/'data/measured-case-review.json');ai={r['id']:r for r in atlas['cases']}
    poses=read(HERE/'data/pose-coverage.json')
    alt=next(r for r in poses['thin_large_position_alternative']['body_exports'] if r['mode']=='measurement')
    families=[]
    for kind,prefix,label in [('thin','F-thorax-low-cube-','薄い胸郭'),('lean','F-lean-cube-','Lean')]:
        for size,sl in [('small','小さめ'),('middle','中間'),('large','大きめ')]:
            cid=prefix+size;c=ai[cid];path=alt['path'] if kind=='thin' and size=='large' else c['current_path']
            families.append(dict(id=cid,kind=kind,size=size,label=label+' / '+sl,path=path))
    jobs=[]
    for row in families:
        m=read(REPO/row['path']);ch=g.elems(m)['chest'];center=g.points(ch).mean(0);center[1]-=.8;center[2]=-.2
        for view in ['front','side']:
            jobs.append(dict(model=row['path'],file=f"delivery-{row['id']}-{view}.png",
                             view=dict(name=view,direction=renderer.DIRECTIONS[view],center=center.tolist(),span=9.6,width=720,height=720,
                                       selected_names=['neck','chest','abdomen','breast_R','breast_L'])))
    with concurrent.futures.ProcessPoolExecutor(max_workers=2) as pool:renders=list(pool.map(job,jobs))
    assert all(r['clipped_vertex_count']==0 for r in renders)
    items=[];source=[]
    for kind in ['thin','lean']:
        for view,vl in [('front','正面'),('side','真横')]:
            for row in [r for r in families if r['kind']==kind]:
                m=read(REPO/row['path']);a=g.audit_bust(m)['sides']['R'];p=HERE/'renders'/f"delivery-{row['id']}-{view}.png"
                extra=' / a=0.22 別入力' if kind=='thin' and row['size']=='large' else ''
                items.append(dict(label=row['label'],detail=f"{vl} / P={a['projection_u']:.4f}u"+extra,image=rel(p)))
                source.append(row['path'])
    out=HERE/'figures/thin-lean-size-comparison.png'
    layout=sheet(out,'薄い胸郭・Lean｜小さめ・中間・大きめ','主要比較と同じ縮尺。元の出幅を保持し、開き・位置の変更値は別入力として記録。',items,cols=3,cell_h=560,
                 footer='薄胸の大きめは全6姿勢を通るa=0.22u候補。元の身構え不成立も保存。数値確認と外観の採否は別。')
    records.append(dict(id='thin-lean-size-comparison',title='薄い胸郭とLeanの大小・同縮尺比較',path=rel(out),sha256=g.sha(out),same_scale=True,
                        source_models=list(dict.fromkeys(source)),source_sha256={p:g.sha(REPO/p) for p in source},**layout))
    g.save(HERE/'data/delivery-figures.json',dict(edition=comp['edition'],figures=records,render_records=renders))
    print(json.dumps({'figures':[r['path'] for r in records],'source_checks':True},ensure_ascii=False))

if __name__=='__main__':main()
