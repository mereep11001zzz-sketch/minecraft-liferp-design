#!/usr/bin/env python3
"""Exact geometry plots for continuous inputs and the missed flank condition."""
from pathlib import Path
import sys,json,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Polygon,Rectangle
HERE=Path(__file__).resolve().parents[1];BASE=HERE.parent;REPO=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(BASE/'final-review-r1/tools'))
import final_geometry as g
import common_audit as ca
from build_comparison import continuous_family,source_index,rel,APPROVED_SMALL_SHA256,REVISION
from render_review import plane_section
FP=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Noto Sans CJK JP'],'axes.unicode_minus':False})
def style(ax):
    ax.grid(color='#dde5e8',lw=.7);ax.set_axisbelow(True)
    for t in ax.get_xticklabels()+ax.get_yticklabels():t.set_fontproperties(FP)
def clip(poly,axis,limit,greater):
    if poly is None or not len(poly):return np.empty((0,2))
    out=[]
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        da,db=a[axis]-limit,b[axis]-limit
        ain=da>=-1e-10 if greater else da<=1e-10;bin=db>=-1e-10 if greater else db<=1e-10
        if ain:out.append(a)
        if ain!=bin:out.append(a+(b-a)*(-da/(db-da)))
    return np.asarray(out)
def area(poly):
    return abs(float(np.dot(poly[:,0],np.roll(poly[:,1],-1))-np.dot(poly[:,1],np.roll(poly[:,0],-1))))*.5 if len(poly)>=3 else 0.

def main():
    comparison=g.load(HERE/'data/comparison-cases.json')
    sweep=g.load(HERE/'data/family-sweep-independent.json')
    assert comparison['revision']==sweep['revision']==REVISION
    assert sweep['approved_small_visual_reference_sha256']==APPROVED_SMALL_SHA256
    node_sources={n['path']:n['sha256'] for n in comparison['proposed_rule']['nodes']}
    assert all(g.sha(REPO/p)==h for p,h in node_sources.items())
    source=source_index()['F-standard'];model=g.load(source);rows=[]
    for t in np.linspace(0,2,201):
        inputs=continuous_family(float(t));m,_=g.apply_bust(model,**inputs);a=ca.audit_model(m,include_contacts=False);s=a['sides']['R'];root=s['root_section']
        rows.append(dict(t=float(t),inputs=inputs,projection_u=s['projection_u'],root_start_below_top_u=root['start_depth_below_top_u'],
                         root_return_below_top_u=3.6-root['return_height_above_bottom_u'],root_width_u=root['width_u'],
                         geometry_pass=a['geometry_gate']['pass'],broad_root_pass=a['proposed_broad_root_gate']['pass']))
    assert all(r['geometry_pass'] and r['broad_root_pass'] for r in rows)
    g.save(HERE/'data/continuous-rule-plot-data.json',dict(edition=ca.EDITION,revision=REVISION,
           source_model=rel(source),source_sha256=g.sha(source),trajectory_nodes=comparison['proposed_rule']['nodes'],samples=rows,
           independent_sweep_sha256=g.sha(HERE/'data/family-sweep-independent.json'),
           approved_small_visual_reference_sha256=APPROVED_SMALL_SHA256,root_entry_and_return_fixed=False,
           note=f'Plot samples201; fresh independent sweep{sweep["unique_sample_count"]} in family-sweep-independent.json. Contacts and arbitrary continuous inputs are not proven.'))
    x=np.asarray([r['t'] for r in rows]);fig,axs=plt.subplots(3,1,figsize=(10.2,13.2),dpi=180)
    axs[0].plot(x,[r['projection_u'] for r in rows],color='#087c6e',lw=3,label='前への出幅 P')
    axs[0].plot(x,[r['inputs']['edge_u'] for r in rows],color='#b16e22',lw=2,label='立方体の一辺 S')
    axs[0].set_ylabel('長さ [u]',fontproperties=FP);axs[0].set_ylim(0,3.1);axs[0].legend(prop=FP)
    axs[0].scatter([0],[rows[0]['projection_u']],color='#087c6e',s=65,zorder=5)
    axs[0].set_title('承認した小さめを始点に、一辺と出幅を分けて変える',fontproperties=FP,fontsize=16)
    axs[1].plot(x,[r['root_start_below_top_u'] for r in rows],color='#247d9b',lw=2.5,label='輪郭の出始め')
    axs[1].plot(x,[r['root_return_below_top_u'] for r in rows],color='#12856c',lw=2.5,label='胸郭への戻り')
    axs[1].axhline(3.6,color='#b3483f',ls='--',label='胸郭の底面')
    axs[1].set_ylim(3.8,-.1);axs[1].set_ylabel('胸郭上面から下へ [u]',fontproperties=FP);axs[1].legend(prop=FP,loc='center left')
    axs[1].set_title('出始め・戻りも、保存された5節点の間で連続して変わる',fontproperties=FP,fontsize=16)
    axs[2].plot(x,[r['root_width_u'] for r in rows],color='#635192',lw=2.5,label='胸郭前面との断面幅')
    axs[2].plot(x,[r['root_return_below_top_u']-r['root_start_below_top_u'] for r in rows],color='#16816d',lw=2.5,label='同断面の高さ')
    axs[2].set_ylim(0,3.5);axs[2].set_ylabel('長さ [u]',fontproperties=FP);axs[2].legend(prop=FP)
    axs[2].set_title('付け根の輪郭が途中で急に切り替わらない',fontproperties=FP,fontsize=16)
    ticks=[0,.5,1,1.5,2];names=['承認小さめ','中間','標準接合修正','大きめ中間','既存大きめ']
    for ax in axs:
        ax.set_xlim(0,2);ax.set_xticks(ticks,names,fontproperties=FP);style(ax)
        for t in [.5,1,1.5]:ax.axvline(t,color='#ccd8dd',lw=1,ls=':')
    fig.suptitle('承認小さめを通る共通曲線 / 保存5節点の明示補間',fontproperties=FP,fontsize=20,y=.995)
    fig.text(.5,.008,'標準胸郭の有限確認。小さめの見た目基準のみ承認。全体の正式採用・実アプリ確認は別枠。',ha='center',fontproperties=FP,fontsize=10)
    fig.tight_layout(rect=[.015,.035,.985,.97]);p=HERE/'figures/rule-continuity.png';fig.savefig(p,facecolor='white');plt.close(fig)
    rule_sources={rel(source):g.sha(source),**node_sources}
    records=[dict(id='rule-continuity',title='承認小さめを通る共通曲線と連続性',path=rel(p),sha256=g.sha(p),
                  source_models=list(rule_sources),source_sha256=rule_sources,
                  independent_sweep_sha256=g.sha(HERE/'data/family-sweep-independent.json'))]
    cases={c['id']:c for c in g.load(HERE/'data/comparison-cases.json')['cases']}
    fig,axs=plt.subplots(2,2,figsize=(10.6,12.5),dpi=200)
    details=[]
    for col,cid in enumerate(['current-standard','standard-junction']):
        c=cases[cid];m=g.load(REPO/c['path']);es=g.elems(m);ch=es['chest'];a=ca.audit_model(m,False);root=np.asarray(a['sides']['R']['root_section']['polygon_chest_centered_u'])
        xy=np.c_[root[:,0],root[:,1]-1.8];outside=clip(xy,0,3.1,True)
        ax=axs[0,col];ax.add_patch(Rectangle((0,-3.6),3.1,3.6,fc='#e4e9ed',ec='#657e88',lw=2))
        ax.add_patch(Polygon(xy,fc='#a4d7cb',ec='#187763',alpha=.8,lw=2))
        if len(outside)>=3:ax.add_patch(Polygon(outside,fc='#cb5947',ec='#a0352b',lw=1))
        ax.axvline(3.1,color='#a0352b',ls='--');ax.set_xlim(-.05,3.4);ax.set_ylim(-3.75,.15);ax.set_aspect('equal')
        ax.set_title(('変更前：脇の条件は不合格' if col==0 else '変更後：a=0.25u の別候補'),fontproperties=FP,fontsize=13)
        ax.set_xlabel('右側の X [u]',fontproperties=FP);ax.set_ylabel('胸郭上面からの高さ [u]',fontproperties=FP);style(ax)
        ax=axs[1,col];poly=plane_section(g.points(es['breast_R']),0,3.1)
        if poly is not None:
            yz=np.c_[poly[:,1]-ch['from'][2],poly[:,0]-ch['to'][1]];back=clip(yz,0,0,True)
            ax.add_patch(Polygon(yz,fc='#a4d7cb',ec='#187763',alpha=.8,lw=2))
            if len(back)>=3:ax.add_patch(Polygon(back,fc='#cb5947',ec='#a0352b',alpha=.85,lw=1))
        else:back=np.empty((0,2))
        ax.axvline(0,color='#a0352b',ls='--');ax.set_xlim(-.65,.23);ax.set_ylim(-3.7,.05)
        ax.set_title('実際の脇面 X=3.10u の断面',fontproperties=FP,fontsize=13)
        ax.set_xlabel('前 ← 胸郭前面からの Z [u] → 後',fontproperties=FP);ax.set_ylabel('胸郭上面からの高さ [u]',fontproperties=FP);style(ax)
        ext=a['sides']['R']['backing_overflow_u']['flank'];ax.text(-.60,-3.53,f'後ろ側の脇露出：{ext:.6f}u',fontproperties=FP,fontsize=11,color='#9e3c32' if ext>1e-8 else '#16735f')
        details.append(dict(id=cid,source_path=c['path'],source_sha256=c['sha256'],flank_overflow_u=ext,side_plane_back_area_u2=area(back),root_plane_outside_area_u2=area(outside)))
    fig.suptitle('前方のふくらみと、脇の突き抜けを分けて測る',fontproperties=FP,fontsize=19,y=.992)
    fig.text(.5,.012,'緑：立方体断面。赤：胸郭前面より後ろで脇から出る部分。前側のふくらみは許容。',ha='center',fontproperties=FP,fontsize=10)
    fig.tight_layout(rect=[.015,.04,.985,.96]);p=HERE/'figures/standard-flank-detail.png';fig.savefig(p,facecolor='white');plt.close(fig)
    records.append(dict(id='standard-flank-detail',title='標準の脇の実断面と修正候補',path=rel(p),sha256=g.sha(p),source_models=[cases[i]['path'] for i in ['current-standard','standard-junction']],
       source_sha256={cases[i]['path']:cases[i]['sha256'] for i in ['current-standard','standard-junction']}))
    g.save(HERE/'data/rule-figures.json',dict(edition=ca.EDITION,revision=REVISION,figures=records,flank_measurements=details))
    comp=g.load(HERE/'data/comparison-cases.json')
    for c in comp['cases']:
        a=ca.audit_model(g.load(REPO/c['path']),include_contacts=True);c['audit']=a
        c['geometry_status']=a['geometry_gate']['status'];c['proposed_breadth_status']=a['proposed_broad_root_gate']['status'];c['static_contact_status']=a['contact_gate']['status']
        if c['id']=='small-broad-root':
            assert c['sha256']==g.sha(REPO/c['path'])==APPROVED_SMALL_SHA256
            c['appearance_status']='小さめの見た目の基準として承認'
            c['visual_reference_approved']=True
            c['approved_exact_sha256']=APPROVED_SMALL_SHA256
        else:
            c['appearance_status']='旧小さめは外観不採用' if c['id'].startswith('old-') else '共通規則を適用・外観の個別判断は未実施'
    g.save(HERE/'data/comparison-cases.json',comp)
    print('Rule figures2 and comparison statuses updated')

if __name__=='__main__':main()
