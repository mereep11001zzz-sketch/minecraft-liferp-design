#!/usr/bin/env python3
"""Exact saved-cube, orthographic comparisons and actual plane sections."""
from pathlib import Path
import argparse, json, sys, math, concurrent.futures, itertools
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parents[1]
BASE=HERE.parent
REPO=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(BASE/'final-review-r1/tools'))
import final_geometry as g
import render_final as renderer
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FIG=HERE/'figures'; REND=HERE/'renders'
def font(n):return ImageFont.truetype(FONT,n)
def rel(p):return str(Path(p).resolve().relative_to(REPO))
def read(p):return g.load(p)

def close_view(model,v):
    ch=g.elems(model)['chest'];center=g.points(ch).mean(0)
    center[1]-=.8;center[2]=-.2
    return dict(name=v,direction=renderer.DIRECTIONS[v],center=center.tolist(),span=9.6,width=720,height=720,
                selected_names=['neck','chest','abdomen','breast_R','breast_L'])

def render_job(j):
    path,dest,v=j
    return renderer.render_model(REPO/path,Path(dest),v)

def sheet(dest,title,subtitle,items,cols=2,cell_h=660,footer='同じ縮尺・正投影・同じ照明。保存原本の実頂点を描画。正式採用なし。'):
    W=1600;M=28;G=20;cw=(W-2*M-G*(cols-1))//cols
    H=150+math.ceil(len(items)/cols)*(cell_h+G)+92
    out=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(out)
    d.text((M,20),title,font=font(40),fill='#193840')
    d.text((M,83),subtitle,font=font(24),fill='#46646e')
    for i,it in enumerate(items):
        x=M+(i%cols)*(cw+G);y=150+(i//cols)*(cell_h+G)
        d.rounded_rectangle((x,y,x+cw,y+cell_h),10,fill='#f2f5f6',outline='#d4e0e4',width=2)
        d.text((x+18,y+14),it['label'],font=font(30),fill=it.get('color','#193840'))
        d.text((x+18,y+61),it.get('detail',''),font=font(23),fill='#46646e')
        im=Image.open(REPO/it['image']).convert('RGBA')
        aw,ah=cw-28,cell_h-110;scale=min(aw/im.width,ah/im.height)
        im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
        out.paste(im,(x+(cw-im.width)//2,y+104+(ah-im.height)//2),im)
    d.text((M,H-65),footer,font=font(22),fill='#46646e')
    dest.parent.mkdir(parents=True,exist_ok=True);out.save(dest,optimize=True)
    return dict(width=W,height=H,cells=len(items),cols=cols)

def plane_section(vertices,axis,value):
    from scipy.spatial import ConvexHull
    v=np.asarray(vertices);keep=[k for k in range(3) if k!=axis];hits=[]
    for i in range(8):
        if abs(v[i,axis]-value)<1e-9:hits.append(v[i,keep])
        for bit in [1,2,4]:
            j=i^bit
            if j<=i:continue
            a,b=v[i],v[j];da,db=a[axis]-value,b[axis]-value
            if da*db<0:hits.append((a+(b-a)*(-da/(db-da)))[keep])
    if len(hits)<3:return None
    pts=np.unique(np.asarray(hits).round(11),axis=0)
    if len(pts)<3:return None
    try:return pts[ConvexHull(pts).vertices]
    except Exception:return None

def section_sheet(index,ids,kind='sagittal',x_value=1.5):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    from matplotlib.font_manager import FontProperties
    fp=FontProperties(fname=FONT)
    fig,axs=plt.subplots(3,2,figsize=(10.5,14.5),dpi=180)
    for ax,cid in zip(axs.flat,ids):
        c=index[cid];es=g.elems(read(REPO/c['path']));ch=es['chest'];top=ch['to'][1];front=ch['from'][2]
        for n,fc,ec in [('chest','#dfe7eb','#667f8a'),('abdomen','#edf0f2','#98aab2'),('breast_R','#9cd6c8','#116c5c'),('breast_L','#b8d7e6','#316783')]:
            v=g.points(es[n])
            if kind=='sagittal':
                if n=='breast_L':continue
                poly=plane_section(v,0,x_value)
                if poly is not None:
                    xy=np.c_[front-poly[:,1],poly[:,0]-top]
                    ax.add_patch(Polygon(xy,fc=fc,ec=ec,lw=1.7,alpha=.76))
            else:
                poly=plane_section(v,1,top-2.)
                if poly is not None:ax.add_patch(Polygon(np.c_[poly[:,0],front-poly[:,1]],fc=fc,ec=ec,lw=1.7,alpha=.76))
        if kind=='sagittal':
            ax.axvline(0,color='#84999f',lw=1,ls='--');ax.axhline(ch['from'][1]-top,color='#b75244',lw=1,ls='--')
            ax.set_xlim(-3.5,1.8);ax.set_ylim(-4.1,.35)
            ax.set_xlabel('後 ← 胸郭前面からの出幅 [u] → 前',fontproperties=fp,fontsize=9)
            ax.set_ylabel('胸郭上面からの高さ [u]',fontproperties=fp,fontsize=9)
            bp=plane_section(g.points(es['breast_R']),0,x_value)
            if bp is None:ax.text(-3.25,-3.85,'この X の胸断面なし',fontproperties=fp,fontsize=11,color='#9e403a')
        else:
            ax.axhline(0,color='#84999f',ls='--',lw=1);ax.set_xlim(-3.65,3.65);ax.set_ylim(-3.5,1.8)
            ax.set_xlabel('左右 X [u]',fontproperties=fp,fontsize=9);ax.set_ylabel('胸郭前面からの出幅 [u]',fontproperties=fp,fontsize=9)
        ax.set_title(c['label'],fontproperties=fp,fontsize=12,pad=10)
        ax.set_aspect('equal');ax.grid(lw=.5,color='#d7e1e5');ax.set_axisbelow(True)
        for label in ax.get_xticklabels()+ax.get_yticklabels():label.set_fontproperties(fp);label.set_fontsize(9)
    title=(f'真横の実断面 X={x_value:.2f}u' if kind=='sagittal' else '水平の実断面：胸郭上面から 2.00u 下')
    fig.suptitle(title+' / 全例同縮尺',fontproperties=fp,fontsize=17,y=.992)
    fig.text(.5,.008,'灰：胸郭と胴　緑・青：左右の胸立方体。透視を含む診断図。外観は不透明図で判定。',ha='center',fontproperties=fp,fontsize=10)
    fig.tight_layout(rect=[.015,.03,.985,.97]);cid=('section-x'+str(x_value).replace('.','p')) if kind=='sagittal' else 'section-horizontal'
    path=FIG/(cid+'.png');fig.savefig(path,facecolor='white');plt.close(fig)
    return dict(id=cid,title=title,path=rel(path),sha256=g.sha(path),case_ids=ids,source_models=[index[i]['path'] for i in ids],
                source_sha256={index[i]['path']:g.sha(REPO/index[i]['path']) for i in ids},exact_sections=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workers',type=int,default=3);args=ap.parse_args()
    data=read(HERE/'data/comparison-cases.json');index={c['id']:c for c in data['cases']};ids=data['comparison_order'];jobs=[]
    for cid in ids+['standard-junction','large-extension','large-middle-retained']:
        c=index[cid]
        for v in ['front','side','under']:
            jobs.append((c['path'],str(REND/f'{cid}-{v}.png'),close_view(read(REPO/c['path']),v)))
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:records=list(ex.map(render_job,jobs))
    assert not any(r['clipped_vertex_count'] for r in records)
    g.save(HERE/'data/comparison-render-manifest.json',dict(edition=data['edition'],records=records))
    figs=[]
    for v,label in [('front','正面'),('side','真横'),('under','斜め下')]:
        items=[]
        for cid in ids:
            c=index[cid];audit=g.audit_bust(read(REPO/c['path']));s=audit['sides']['R']
            detail=f"一辺 {s['edge_u']:.3f}u　前への出幅 {s['projection_u']:.3f}u"
            items.append(dict(label=c['label'],detail=detail,image=rel(REND/f'{cid}-{v}.png'),color='#a23e35' if cid.startswith('old-') else '#193840'))
        path=FIG/f'comparison-{v}.png';layout=sheet(path,'バスト共通ルール R3｜'+label,'旧小さめ2体 → 承認小さめD134 → 中間 → 現行標準 → 大きめ',items)
        figs.append(dict(id='comparison-'+v,title='同縮尺の'+label+'比較',path=rel(path),sha256=g.sha(path),case_ids=ids,
            source_models=[index[i]['path'] for i in ids],source_sha256={index[i]['path']:g.sha(REPO/index[i]['path']) for i in ids},same_scale=True,**layout))
    figs.extend([section_sheet(index,ids,'sagittal',1.5),section_sheet(index,ids,'sagittal',2.75),section_sheet(index,ids,'horizontal')])
    for group,title,sub,ordered in [
        ('standard-junction','現行標準の脇｜原本と修正候補','一辺・角度・前への出幅を維持。基準角 a だけを内側へ。',['current-standard','standard-junction']),
        ('large-extension','大きめの成立範囲｜一辺と出幅を分ける','大きめの中間・既存大きめ・追加の前方出幅を同縮尺で比較。',['large-middle-retained','large-retained','large-extension'])]:
        its=[]
        for v,vl in [('front','正面'),('side','真横'),('under','斜め下')]:
            for cid in ordered:its.append(dict(label=index[cid]['label'],detail=vl,image=rel(REND/f'{cid}-{v}.png')))
        path=FIG/(group+'.png');layout=sheet(path,title,sub,its,cols=len(ordered),cell_h=580 if len(ordered)==2 else 520)
        figs.append(dict(id=group,title=title,path=rel(path),sha256=g.sha(path),case_ids=ordered,source_models=[index[c]['path'] for c in ordered],source_sha256={index[c]['path']:g.sha(REPO/index[c]['path']) for c in ordered},same_scale=True,**layout))
    g.save(HERE/'data/comparison-figures.json',dict(edition=data['edition'],figures=figs))
    print(json.dumps({'renders':len(records),'figures':len(figs),'clipping':0}))

if __name__=='__main__':main()
