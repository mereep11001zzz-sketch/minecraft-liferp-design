#!/usr/bin/env python3
"""R2 chest and affected-pose figures, using exact saved R1/R2 model files.

Produces fixed camera render jobs, labelled comparison sheets, exact planar
sections, and figure-to-model manifests. No model or texture is modified.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
from pathlib import Path
import argparse, concurrent.futures, copy, hashlib, itertools, json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parents[1]
R1=HERE.parent/'final-review-r1'
REPO=next(p for p in HERE.parents if (p/'.git').exists())
sys.path.insert(0,str(R1/'tools'))
import final_geometry as g
import render_final as renderer

FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
OUT=HERE/'renders'
FIG=HERE/'figures'
COLORS={'ink':'#193640','muted':'#476571','line':'#d9e3e6','panel':'#f4f7f8','teal':'#147d70','red':'#a03c36'}

def read(p):return g.load(p)
def save(p,o):g.save(p,o)
def rel(p):return str(Path(p).resolve().relative_to(REPO))
def fp(size):return ImageFont.truetype(FONT,size)

def case_index():
    data=read(HERE/'data/bust-cases.json');out={}
    for c in data['cases']+data['reused_cases']:
        p=c['models']['measurement'];out[c['id']]={'path':p,'inputs':c.get('inputs',c.get('bust_inputs'))}
    for c in data['reused_failure_cases']:out[c['id']]={'path':c['path'],'inputs':c['inputs']}
    first=read(HERE/'data/bust-thin-initial-placement.json')
    out[first['id']]={'path':first['model'],'inputs':first['inputs']}
    return out

def close_view(model,name,include_arms=False):
    ch=g.elems(model)['chest'];center=[0,(ch['from'][1]+ch['to'][1])/2-.9,-.2]
    selected=['neck','chest','abdomen','breast_R','breast_L']
    if include_arms:selected+=['arm_R_upper','arm_L_upper']
    if name=='top':
        center=[0,(ch['from'][1]+ch['to'][1])/2,0]
        selected=['chest','breast_R','breast_L']
        return {'name':name,'direction':[0,1,0],'center':center,'span':7.5,'width':720,'height':650,'selected_names':selected}
    return {'name':name,'direction':renderer.DIRECTIONS[name],'center':center,'span':12.0 if include_arms else 9.6,
            'width':720,'height':720,'selected_names':selected}

def whole_view(name):
    return {'name':name,'direction':renderer.DIRECTIONS[name],'center':[0,15.0,0],
            'span':33.0,'width':600,'height':900}

def render_one(task):
    path,out,view=task
    rec=renderer.render_model(REPO/path,Path(out),view)
    if rec['clipped_vertex_count']:raise ValueError((out,'clipped',rec['clipped_vertex_count']))
    return rec

def compose_sheet(path,title,subtitle,items,cols=3,foot=None,cell_h=650):
    W=2400;margin=32;gap=14;cw=(W-margin*2-gap*(cols-1))//cols
    rows=math.ceil(len(items)/cols);header=150;footer=110 if foot else 36
    H=header+rows*cell_h+(rows-1)*gap+footer
    sheet=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(sheet)
    d.text((margin,24),title,font=fp(42),fill=COLORS['ink'])
    d.text((margin,87),subtitle,font=fp(25),fill=COLORS['muted'])
    for i,item in enumerate(items):
        x=margin+(i%cols)*(cw+gap);y=header+(i//cols)*(cell_h+gap)
        d.rounded_rectangle((x,y,x+cw,y+cell_h),radius=8,fill=COLORS['panel'],outline=COLORS['line'],width=2)
        image=Image.open(REPO/item['image']).convert('RGBA')
        labelh=110 if item.get('detail') else 74
        avail=(cw-20,cell_h-labelh-18);scale=min(avail[0]/image.width,avail[1]/image.height)
        sz=(max(1,int(image.width*scale)),max(1,int(image.height*scale)))
        image=image.resize(sz,Image.Resampling.LANCZOS)
        px=x+(cw-sz[0])//2;py=y+labelh+(cell_h-labelh-sz[1])//2
        if item.get('floor_guide'):
            render=read((REPO/item['image']).with_suffix('.json'))
            fy=py+render['floor_origin_px'][1]*scale
            if y+labelh<fy<y+cell_h-24:
                d.line((x+12,fy,x+cw-12,fy),fill='#879da6',width=2)
                d.text((x+14,fy+4),'Y=0',font=fp(20),fill=COLORS['muted'])
        sheet.paste(image,(px,py),image)
        d.text((x+14,y+12),item['label'],font=fp(27 if cols<6 else 24),fill=COLORS['ink'])
        if item.get('detail'):d.text((x+14,y+52),item['detail'],font=fp(23 if cols<6 else 20),fill=COLORS['muted'])
    if foot:
        yy=H-footer+20
        for line in foot.split('\n'):
            d.text((margin,yy),line,font=fp(24),fill=COLORS['muted']);yy+=36
    path.parent.mkdir(parents=True,exist_ok=True);sheet.save(path,optimize=True)
    return {'width_px':W,'height_px':H,'minimum_label_px':20}

def section(element,axis,value):
    from scipy.spatial import ConvexHull
    v=g.points(element);keep=[i for i in range(3) if i!=axis];hits=[]
    for i in range(8):
        if abs(v[i,axis]-value)<1e-9:hits.append(v[i,keep])
        for bit in (1,2,4):
            j=i^bit
            if j<=i:continue
            a,b=v[i],v[j];da,db=a[axis]-value,b[axis]-value
            if da*db<0:hits.append((a+(b-a)*(-da/(db-da)))[keep])
    if len(hits)<3:return None
    p=np.unique(np.asarray(hits).round(10),axis=0)
    if len(p)<3:return None
    return p[ConvexHull(p).vertices]

def section_figures(index):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.font_manager import FontProperties
    from matplotlib.patches import Polygon
    font=FontProperties(fname=FONT)
    def styling(ax):
        ax.grid(color='#dbe4e6',lw=.6);ax.set_aspect('equal');ax.set_axisbelow(True)
        for t in ax.get_xticklabels()+ax.get_yticklabels():t.set_fontproperties(font)
    def side(ax,cid,title):
        es=g.elems(read(REPO/index[cid]['path']));ch=es['chest'];top=ch['to'][1];front=ch['from'][2]
        q=g.audit_bust({'elements':list(es.values())})['sides']['R']
        for name,fc,ec in [('chest','#e2e8eb','#708b95'),('abdomen','#eff2f3','#8ca1aa'),('breast_R','#ace0d4','#157d70')]:
            poly=section(es[name],0,1.5)
            if poly is not None:ax.add_patch(Polygon(np.column_stack([poly[:,1]-front,poly[:,0]-top]),facecolor=fc,edgecolor=ec,lw=2,alpha=.78))
        ax.axhline(ch['from'][1]-top,color='#b04840',ls='--',lw=1.5)
        for key,color in [('upper_edge_u','#774db2'),('lower_edge_u','#c45339')]:
            a,b=np.asarray(q[key]);x=1.5
            if min(a[0],b[0])<=x<=max(a[0],b[0]):
                p=a+(b-a)*(x-a[0])/(b[0]-a[0]);ax.scatter(p[2]-front,p[1]-top,c=color,s=55,zorder=5)
        ax.set_xlim(-1.7,3.45);ax.set_ylim(-4.25,.4)
        ax.set_title(title,fontproperties=font,fontsize=16)
        ax.set_xlabel('前 ← Z−胸郭前面 [u] → 後',fontproperties=font)
        ax.set_ylabel('Y−胸郭上面 [u]',fontproperties=font);styling(ax)
        ax.text(-1.5,-4.02,f"下余白 {q['bottom_clearance_u']:+.6f}u\n背面余白 {q['rear_clearance_u']:+.6f}u",fontproperties=font,fontsize=12,color='#1b4350')
    volume=['F-standard','F-cube-large','bust-s290-volume-comparison']
    titles=['標準 v09 / S2.80・71°','R1 大きめ / S2.60・60°','一辺増大候補 / S2.90・74°']
    fig,axes=plt.subplots(1,3,figsize=(18,7.4),dpi=180)
    for ax,cid,title in zip(axes,volume,titles):side(ax,cid,title)
    fig.suptitle('保存原本の真横断面 X=1.50u / 紫: 上指定辺・赤: 下指定辺',fontproperties=font,fontsize=21,y=.99)
    fig.tight_layout(rect=[0,0,1,.94]);path=FIG/'bust-volume-sections.png';fig.savefig(path,facecolor='white');plt.close(fig)
    records=[{'id':'bust-volume-sections','path':rel(path),'title_ja':'標準・R1大きめ・一辺増大の実断面',
        'description_ja':'一辺の増大と前方への出幅は別。胸郭に対して同じ座標・縮尺の真横断面で上下の指定辺と背面を確認する。',
        'case_ids':volume,'source_models':[index[c]['path'] for c in volume],'status':'実断面確認・輪郭の採否は要判断'}]
    ids=['AGE-F-25-low-default-size-REJECTED','bust-low-s280-explicit-face87',
         'thin-standard-size','bust-thin-s280-explicit-opening0p5']
    titles=['低身長 / v09 入力のまま: 未成立','低身長 / 面角87°を明示: 候補',
            '薄い胸郭 / v09 入力のまま: 未成立','薄い胸郭 / 開き0.5°・a0.05u: 候補']
    fig,axes=plt.subplots(2,2,figsize=(16,12),dpi=180)
    for ax,cid,title in zip(axes.flat,ids,titles):side(ax,cid,title)
    fig.suptitle('基準角を置ける範囲と不成立 / 同一の胸郭原本で比較',fontproperties=font,fontsize=22,y=.99)
    fig.tight_layout(rect=[0,0,1,.95]);path=FIG/'bust-placement-sections.png';fig.savefig(path,facecolor='white');plt.close(fig)
    records.append({'id':'bust-placement-sections','path':rel(path),'title_ja':'低身長・薄胸の不成立と明示候補の実断面',
      'description_ja':'v09のS/角度を固定すると基準角の可配置区間は空。別の角度と位置を入力した候補を原本から切断した。標準原本は変更しない。',
      'case_ids':ids,'source_models':[index[c]['path'] for c in ids],'status':'不成立を分離・候補の外観は要判断'})
    # Horizontal slices make the narrow candidate opening and actual corridor
    # visible rather than calling any positive yaw an aesthetic pass.
    ids=['F-standard','bust-thin-initial-placement','bust-thin-s280-explicit-opening0p5']
    titles=['標準 v09 / 開き8°','薄胸の初回位置 / 開き0.5°・a0.283','薄胸の位置候補 / 開き0.5°・a0.050']
    fig,axes=plt.subplots(1,3,figsize=(18,7.2),dpi=180)
    for ax,cid,title in zip(axes,ids,titles):
        es=g.elems(read(REPO/index[cid]['path']));ch=es['chest'];y=(ch['from'][1]+ch['to'][1])/2
        for n,fc,ec in [('chest','#e0e7e9','#7d969f'),('breast_R','#a6ded2','#147d70'),('breast_L','#bfdbe6','#336b82')]:
            p=section(es[n],1,y)
            if p is not None:ax.add_patch(Polygon(p,fc=fc,ec=ec,lw=2,alpha=.77))
        q=g.audit_bust({'elements':list(es.values())})['sides']['R']
        ax.plot([0,0],[-3.0,ch['from'][2]],color='#c1883f',ls='--',lw=2)
        ax.set_xlim(-3.7,3.7);ax.set_ylim(1.9,-3.1);styling(ax)
        ax.set_title(title,fontproperties=font,fontsize=15)
        ax.set_xlabel('X [u]',fontproperties=font);ax.set_ylabel('Z [u]',fontproperties=font)
        ax.text(-3.5,1.58,f"最小中央間隔 {2*q['exterior_half_gap_u']:.6f}u",fontproperties=font,fontsize=13)
    fig.suptitle('水平断面 / 狭い開きと中央奥の胸郭を別に判断する',fontproperties=font,fontsize=22,y=.99)
    fig.tight_layout(rect=[0,0,1,.94]);path=FIG/'bust-thin-horizontal.png';fig.savefig(path,facecolor='white');plt.close(fig)
    records.append({'id':'bust-thin-horizontal','path':rel(path),'title_ja':'薄胸の開きと基準角位置の水平断面',
      'description_ja':'0.5°は数値上の左右外向きであり、見た目として十分なハの字とは未判定。a0.05u候補の露出部中央間隔は約0.10035u。',
      'case_ids':ids,'source_models':[index[c]['path'] for c in ids],'status':'中央露出の数値成立・ハの字の外観は要判断'})
    for r in records:r['sha256']=g.sha(REPO/r['path']);r['source_sha256']={p:g.sha(REPO/p) for p in r['source_models']}
    return records

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workers',type=int,default=3);ap.add_argument('--prepare-only',action='store_true');a=ap.parse_args()
    index=case_index();jobs={};sheets=[]
    def item(cid,label,view,detail=''):
        path=index[cid]['path'];key='bust-'+cid+'-'+view
        if key not in jobs:jobs[key]={'id':key,'model_path':path,'view':close_view(read(REPO/path),view),
                                     'output':str(OUT/(key+'.png')),'scope':'chest'}
        return {'case_id':cid,'image':rel(OUT/(key+'.png')),'model':path,'label':label,'detail':detail}
    def bustsheet(sid,title,subtitle,ids,labels,views=('side','under'),cols=None,foot=''):
        its=[item(c,l+' / '+{'side':'真横','under':'斜め下','front':'正面','top':'真上'}[v],v) for v in views for c,l in zip(ids,labels)]
        sheets.append({'id':sid,'kind':'bust','title_ja':title,'description_ja':subtitle,'items':its,
          'cols':cols or len(ids),'foot':foot,'cell_h':640,'case_ids':ids,
          'status':'原本同版・数値判定は台帳参照・外観要判断'})
    bustsheet('bust-same-size-opening','同じ一辺・同じ面角で、開きだけ変える','S2.20u・面角71°・基準角a/q/d固定。入力は固定プリセットにしない。',
              ['F-cube-opening-6','F-control-standard','F-cube-opening-10'],['開き6°','開き8°','開き10°'],('front','top'))
    bustsheet('bust-same-size-face','同じ一辺・同じ開きで、面の向きだけ変える','S2.20u・開き8°・基準角固定。80°原本はR1小さめをそのまま再利用。',
              ['bust-s220-face60','F-control-standard','F-cube-small'],['面角60°','面角71°','面角80°'])
    bustsheet('bust-same-direction-size','同じ開き・同じ面角で、一辺だけ変える','開き8°・面角71°・基準角a/q/d固定。S2.50uを中間として補う。',
              ['bust-s180-fixed-direction','F-control-standard','bust-s250-fixed-direction','F-standard'],['S1.80u','S2.20u','S2.50u','S2.80u'])
    bustsheet('bust-prominence-volume','前への出幅と、箱の一辺・体積を見分ける','R1の大きめは一辺が標準より小さい。体積を増す候補は出幅が減る。',
              ['F-standard','F-cube-large','bust-s290-volume-comparison'],['標準 S2.80・71°','R1大 S2.60・60°','体積増 S2.90・74°'],
              foot='前への出幅: 0.86814 / 1.25277 / 0.77740u。1箱の体積: 21.952 / 17.576 / 24.389u³。\nこの大小の読み方が意図した輪郭か、真横・斜め下・実断面で判断する。')
    bustsheet('bust-low-fit','低身長: v09入力の不成立と、一辺を保った方向候補','同じ低身長157.5cm・胸郭高2.96u。基準角を動かすだけではv09の角度を保てない。',
              ['AGE-F-25-low-default-size-REJECTED','bust-low-s280-explicit-face87'],['S2.80・71° / 未成立','S2.80・87° / 明示候補'],
              foot='候補はSを縮めず、面角87°・q0.005u・d0.020uを明示。前方出幅は0.12511u。\n標準輪郭を保持した候補ではない。数値成立と、意図する輪郭の採否を分ける。')
    bustsheet('bust-thin-fit','薄い胸郭: v09入力の不成立と、一辺を保った開き候補','同じ胸郭厚2.70u。標準のS2.80u/8°/71°は基準角の可配置域が空。',
              ['thin-standard-size','bust-thin-s280-explicit-opening0p5'],['v09入力 / 背面へ露出','開き0.5°・a0.050 / 明示候補'],
              foot='候補は面角71°・S2.80u保持。開き0.5°、a0.050u、d0.020uを別入力として明示。\n中央が狭く、ハの字が弱い見え方は要判断。標準原本や既定入力への自動変更はしない。')
    bustsheet('bust-lean-limit','Lean: 標準入力の不成立を、小さい胸へ隠して置換しない','同じ保存Lean胸郭厚2.62u。比較用S2.20uを別の明示入力として示す。',
              ['lean-standard-size','F-lean-cube-middle'],['S2.80・8°・71° / 未成立','S2.20・8°・71° / 既存の別入力'],
              foot='標準S2.80u/8°/71°の基準角d区間は[0, -0.39137]uで空。\n右は標準胸の成立候補ではなく、S2.20uを明示したR1の別入力例。')
    bustsheet('bust-thin-anchor','薄胸: 腕交差を解消する基準角Xの候補','S2.80u・面角71°・開き0.5°・q0.02u・d0.02uを固定し、aだけを明示変更。',
              ['bust-thin-initial-placement','bust-thin-s280-explicit-opening0p5'],['初回 a0.28256u','候補 a0.05000u'],('front','top'),
              foot='初回は胸単体包含が成立しても前かがみ・身構えで上腕交差。a0.05u候補は6姿勢で再検査。\n中央の間隔は約0.10035u。詰まった印象と、弱い開きの採否は別に判断する。')
    poses=read(HERE/'data/posture-cases.json');post_index={p['id']:p for p in poses['poses']+poses['diagnostic_poses']}
    names={'natural':'自然立ち','upright':'直立','forward':'前かがみ','imposing':'胸張り','weight_shift':'片足支持','braced':'身構え'}
    def pitem(pid,view,label=None):
        p=post_index[pid];path=p['model_path'];key=pid+'-'+view
        jobs[key]={'id':key,'model_path':path,'view':whole_view(view),'output':str(OUT/(key+'.png')),'scope':'posture'}
        return {'case_id':p.get('body_case',pid),'image':rel(OUT/(key+'.png')),'model':path,
                'label':label or names[p['posture_key']]+' / '+('正面' if view=='front' else '側面'),
                'detail':('正面' if view=='front' else '側面') if label and not ('正面' in label or '側面' in label) else '',
                'floor_guide':True}
    for bid,label in [('bust-low-s280-explicit-face87','低身長・面角87°候補'),('bust-thin-s280-explicit-opening0p5','薄胸・a0.05u候補'),('bust-s290-volume-comparison','一辺2.90u比較候補')]:
        ids=['posture-'+bid+'-'+k for k in names]
        its=[pitem(pid,v) for v in ['front','side'] for pid in ids]
        sheets.append({'id':'posture-'+bid+'-six','kind':'posture','title_ja':label+' / 同じ胸版の6姿勢',
          'description_ja':'保存原本から同縮尺で描画。足裏Y=0・前向き視線・胸郭外の腕交差を各原本で照合。',
          'items':its,'cols':6,'cell_h':700,'case_ids':[bid],
          'foot':'静止した有限代表の検査。質量を伴う支持、動作中の衝突、可動範囲、実際の接触は01-02で確認。',
          'status':'6姿勢の数値成立・外観要判断'})
    bids=['bust-s220-face60','bust-s220-face80','bust-s180-fixed-direction','bust-s250-fixed-direction']
    labels=['S2.20 / 面角60°','S2.20 / 面角80°','S1.80 / 面角71°','S2.50 / 面角71°']
    for key in ['forward','braced']:
        its=[pitem('posture-'+bid+'-'+key,v,label+' / '+('正面' if v=='front' else '側面')) for v in ['front','side'] for bid,label in zip(bids,labels)]
        sheets.append({'id':'posture-small-comparisons-'+key,'kind':'posture','title_ja':'標準胸郭の差分4例 / '+names[key],
          'description_ja':'胸を替えた原本と同じ版で、腕が接近する前かがみ・身構えを再確認する。',
          'items':its,'cols':4,'cell_h':760,'case_ids':['F-cube-small' if b=='bust-s220-face80' else b for b in bids],'status':'指定2姿勢で数値成立・他4姿勢は未検証',
          'foot':'身構えは保存R1標準候補の腕追加2°を引き継ぐ。胸に合わせて腕を自動で開く規則にはしない。\nこの4入力について自然立ち・直立・胸張り・片足支持を再検証済みとは扱わない。'})
    its=[]
    for v in ['front','side']:
        for key in ['forward','braced']:
            its.append(pitem('posture-bust-thin-initial-placement-'+key,v,names[key]+' / 初回位置・未成立'))
            its.append(pitem('posture-bust-thin-s280-explicit-opening0p5-'+key,v,names[key]+' / a0.05u候補'))
    sheets.append({'id':'posture-thin-anchor-before-after','kind':'posture','title_ja':'薄胸 / 基準角Xの変更前後と腕の交差',
      'description_ja':'一辺・方向・身体・姿勢は固定。基準角aのみ0.28256→0.05000u。診断と成立候補を並べる。',
      'items':its,'cols':4,'cell_h':760,'case_ids':['bust-thin-initial-placement','bust-thin-s280-explicit-opening0p5'],
      'foot':'初回の交差は胸郭外へ前かがみ0.008213u / 身構え0.171384u。a0.05u候補は外部交差なし。\n左の初回原本は不成立診断として保存し、候補へ数えない。','status':'初回未成立と修正候補の数値成立を分離'})
    arm=read(HERE/'data/posture-r1-arm-comparison.json');its=[]
    for v in ['front','side']:
        for version,path,label in [('before',arm['before']['path'],'変更前 / 未成立'),('after',arm['after']['model_path'],'外開き追加2° / 候補')]:
            key='posture-r1-braced-'+version+'-'+v;model=read(REPO/path)
            jobs[key]={'id':key,'model_path':path,'view':close_view(model,v,include_arms=True),'output':str(OUT/(key+'.png')),'scope':'posture'}
            its.append({'case_id':'F-standard','model':path,'image':rel(OUT/(key+'.png')),'label':label+' / '+('正面' if v=='front' else '側面')})
    sheets.append({'id':'posture-r1-arm-plus2','kind':'posture','title_ja':'標準女性の身構え / 腕を追加2°開いた前後',
      'description_ja':'R1の変更前診断と変更後候補をそのまま使用。胸v09、身体寸法、床、カメラを揃える。',
      'items':its,'cols':2,'cell_h':650,'case_ids':['F-standard'],'foot':'追加2°は標準女性の静止候補に明示した変更。全ての体格に自動適用する規則ではない。',
      'status':'保存R1比較の再表示・正式採用なし'})
    records=[{'id':j['id'],'model_path':j['model_path'],'views':[j['view']],'output':j['output']} for j in jobs.values()]
    save(HERE/'data/bust-render-jobs.json',{'jobs':records,'scope':'Exact saved R1/R2 originals; current chest and posture version.'})
    save(HERE/'data/bust-figure-plan.json',{'sheets':sheets})
    if a.prepare_only:print('Prepared',len(jobs),'renders',len(sheets),'sheets');return
    OUT.mkdir(exist_ok=True);FIG.mkdir(exist_ok=True)
    tasks=[(j['model_path'],j['output'],j['view']) for j in jobs.values()]
    with concurrent.futures.ProcessPoolExecutor(max_workers=a.workers) as pool:
        rendered=[]
        for i,r in enumerate(pool.map(render_one,tasks)):
            rendered.append(r)
            if (i+1)%10==0:print('rendered',i+1,'/',len(tasks),flush=True)
    save(HERE/'data/bust-render-manifest.json',{'renderer_sha256':g.sha(Path(renderer.__file__)),'records':rendered})
    manifests={'bust':[],'posture':[]}
    for s in sheets:
        path=FIG/(s['id']+'.png');layout=compose_sheet(path,s['title_ja'],s['description_ja'],s['items'],s['cols'],s.get('foot'),s['cell_h'])
        models=list(dict.fromkeys(i['model'] for i in s['items']))
        record={k:s[k] for k in ['id','title_ja','description_ja','case_ids','status']}
        record.update(path=rel(path),sha256=g.sha(path),source_models=models,
           source_sha256={p:g.sha(REPO/p) for p in models},render_images=[i['image'] for i in s['items']],**layout)
        manifests[s['kind']].append(record)
    manifests['bust'].extend(section_figures(index))
    for kind,rows in manifests.items():
        for r in rows:r.update(image=r['path'],caption_ja=r['description_ja'],models=r['source_models'],criteria=[3] if kind=='bust' else [4])
        save(HERE/'data'/f'{kind}-figures.json',{'edition':'P01-01-FINAL-REVIEW-R2','figures':rows})
    print(json.dumps({'rendered':len(rendered),'bust_figures':len(manifests['bust']),'posture_figures':len(manifests['posture'])}))

if __name__=='__main__':main()
