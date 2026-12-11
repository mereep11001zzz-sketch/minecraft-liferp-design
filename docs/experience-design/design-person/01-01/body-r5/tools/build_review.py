"""Compose R5 by replacing affected R4 pages, retaining the 119-page map.

Unchanged pages are copied from the verified R4 PDF. Their visible edition
headers/footers identify them as preserved comparisons. New panels are drawn
only from saved, hash-verified originals and exact model-derived sections.
"""
from __future__ import annotations
import argparse, copy, importlib.util, json, math, os, shutil, tempfile
from collections import defaultdict
from pathlib import Path
import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools import subset
from fontTools.ttLib import TTFont
from geometry import read,write,sha,elems,points,face_indices,breast_metrics

E=Path(__file__).resolve().parents[1];R4=E.parent/'body-r4'
REPO=next(p for p in E.parents if (p/'.git').exists())
spec=importlib.util.spec_from_file_location('preserved_r4_layout',R4/'tools/build_review.py')
layout=importlib.util.module_from_spec(spec);spec.loader.exec_module(layout)
layout.ROOT=E
W,H=layout.W,layout.H;M=layout.M;CONTENT=layout.CONTENT
INK,MUTED,ACCENT,LINE=layout.INK,layout.MUTED,layout.ACCENT,layout.LINE
JP_REG,JP_BOLD=layout.JP_REG,layout.JP_BOLD
VIEWS=['front','side','oblique','section']
BASE_COMMIT='495d2918afa94d94121449c887861a70cd4ad9da'

def n(x):return f'{x:.4f}'.rstrip('0').rstrip('.')
def source_path(row):return REPO/row['model_path']
def part_plane(part,axis,value):
    vv=points(part);hits=[]
    for f in face_indices(part):
        for i,j in zip(f,f[1:]+f[:1]):
            a,b=vv[i],vv[j];da,db=a[axis]-value,b[axis]-value
            if abs(da)<1e-9:hits.append(a)
            if da*db<0:hits.append(a+(b-a)*(-da/(db-da)))
    return np.unique(np.asarray(hits).round(10),axis=0)

class Review(layout.Review):
    def __init__(self,renders,draft=False):
        self.draft=draft;self.render_dir=renders.resolve();self.render_manifest=read(renders/'render-manifest.json')
        self.renders={r['id']:r for r in self.render_manifest['models']}
        self.bust=read(E/'data/bust-cases.json')['cases'];self.skeleton=read(E/'data/skeleton-cases.json')['cases']
        self.cases={c['id']:c for c in read(E/'data/cases.json')['cases']+self.bust+self.skeleton}
        self.job_to_case={r['id']:r.get('case_id') for r in read(E/'data/render-jobs.json')['jobs']}
        self.labels={c['id']:c['label'] for c in self.bust+self.skeleton}
        self.bust_records={r['case_id']:r['record'] for r in read(E/'data/bust-edits.json')['edits'] if r['pose']=='measurement'}
        self.skel_measures=read(E/'data/skeleton-measurements.json')
        self.postures=read(E/'data/posture-rechecks.json')['poses']
        saved_poses=read(R4/'data/posture-rechecks.json')['poses']
        for row in self.postures:
            old=next(p for p in saved_poses if p.get('source_body_case')=='F-thinlean-fit-strong' and p['posture_key']==row['posture_key'])
            # Sole/landmark display comes from the exact preserved pose. The
            # independent R5 audit proves that these non-breast parts match.
            row['audit']={'sole_contacts':old['audit']['sole_contacts']}
        self.data={'postures':{'poses':self.postures}}
        self.fig_dir=E/'figures';self.figures=[];self.pages=[];self.text_checks=[];self.used_views=[]
        self.coverage=defaultdict(set);self.verified_models=set();self.verified_png=set()
        self.temp=Path(tempfile.mkdtemp(prefix='liferp-r5-pdf-'))
        corpus=Path(__file__).read_text()+Path(layout.__file__).read_text()
        for folder in (E/'data',E/'proof'):
            corpus+=''.join(p.read_text() for p in folder.glob('*.json'))
        corpus+=''.join(chr(i) for i in range(32,127))+'−×Δ＝＋／→・〜：％℃²³±'
        self.fontpaths={}
        for key,src in [('JP',JP_REG),('JPB',JP_BOLD)]:
            face=TTFont(src,fontNumber=0);opts=subset.Options(retain_gids=True);sub=subset.Subsetter(options=opts)
            sub.populate(text=corpus);sub.subset(face);path=self.temp/(key+'.otf');face.save(path);self.fontpaths[key]=path
        self.fonts={key:fitz.Font(fontfile=str(path)) for key,path in self.fontpaths.items()}
        self.pilfont=ImageFont.truetype(JP_REG,22,index=0)
        self.doc=fitz.open();self.current=None;self.page=None
        self.prior_map=read(R4/'page-map.json')['pages'];self.prior_pdf=fitz.open(R4/'review.pdf')
        assert len(self.prior_pdf)==119 and sha(R4/'review.pdf')=='2f6dd9b34055975d4ae4c1cded81d4d9e13e91950942696ecd84f09ea217798f'

    def text(self,text,x,y,width,fs=10,bold=False,color=INK,leading=1.45):
        lines=self.lines(text,width,fs,bold);bottom=y+len(lines)*fs*leading
        assert x>=M-1 and x+width<=W-M+1 and y>=20 and bottom<H-48,(self.current['page'],str(text)[:50],x,y,width,bottom)
        for i,line in enumerate(lines):self.page.insert_text((x,y+fs+i*fs*leading),line,fontname='R5JPB' if bold else 'R5JP',fontsize=fs,color=color)
        self.text_checks.append({'page':self.current['page'],'text':str(text),'rect':[x,y,x+width,bottom],'font_size':fs})
        return bottom

    def new(self,title,subtitle='',section='BODY-R5 レビュー'):
        self.page=self.doc.new_page(width=W,height=H)
        for k,p in self.fontpaths.items():self.page.insert_font(fontname='R5'+k,fontfile=str(p))
        self.current={'page':len(self.doc),'title':title,'section':section,'case_ids':[],'figures':[],
                      'source_views':[],'edition':'P01-01-BODY-R5','content_state':'updated_from_saved_originals'}
        self.pages.append(self.current)
        fs=22.
        while self.fonts['JPB'].text_length(title,fontsize=fs)>CONTENT:fs-=.5
        self.text(title,M,57,CONTENT,fs,bold=True)
        if subtitle:self.text(subtitle,M,99,CONTENT,10,color=MUTED)
        return self.page

    def image(self,plate,x,y,width):
        path,pw,ph=plate;height=width*ph/pw
        assert y+height<H-48,(self.current['page'],'image overflow',y,height)
        self.page.insert_image(fitz.Rect(x,y,x+width,y+height),filename=str(path))
        rel=os.path.relpath(path,E);self.current['figures'].append(rel)
        if not any(f['path']==rel for f in self.figures):
            self.figures.append({'path':rel,'sha256':sha(path),'width':pw,'height':ph,'role':'preserved R4 figure','sources_from':'../body-r4/proof/pdf-figure-manifest.json'})
        return y+height

    def saved_image(self,name,x,y,width):
        path=R4/'figures'/name;im=Image.open(path);return self.image((path,im.width,im.height),x,y,width)

    def plate(self,name,items,**kwargs):
        if not getattr(self,'reuse_saved_figures',False):
            return super().plate(name,items,**kwargs)
        # A text-only publication correction reuses the exact reviewed plate.
        # Read-back checks still bind it to the saved model and render sources.
        manifest=read(E/'proof/pdf-figure-manifest.json')['figures']
        entry=next(f for f in manifest if f['path']=='figures/'+name+'.jpg')
        path=E/entry['path'];assert sha(path)==entry['sha256'],path
        for job,view in items:self.view(job,view)
        self.figures.append(copy.deepcopy(entry))
        return path,entry['width'],entry['height']

    def short_label(self,job):
        if job.startswith('r4-'):return '修正前 R4'
        if job.startswith('saved-'):
            return '保存・大きめ' if 'large' in job else '保存・標準'
        raw=job.removeprefix('detail-').removesuffix('-T')
        return self.labels.get(raw,raw)

    def annotate_posture(self,src,job,view,rec):
        if job.startswith('posture-'):
            return layout.Review.annotate_posture(self,src,job,view,rec)
        if not job.startswith('detail-') or view not in ('front','side','oblique'):return src
        model=read(source_path(self.renders[job]));es=elems(model);draw=ImageDraw.Draw(src)
        normal=np.asarray(rec['direction'],float);normal/=np.linalg.norm(normal)
        right=np.cross([0,1,0],normal);right/=np.linalg.norm(right);up=np.cross(normal,right)
        center=np.asarray(rec['center']);scale=rec['height']/rec['span']
        for side in ('R','L'):
            e=es['breast_'+side]
            if e.get('type')!='mesh':continue
            vm=dict(zip(e['vertices'],points(e)));q=[vm[k] for k in ('ridge0','ridge1')]
            xy=[(rec['width']/2+np.dot(p-center,right)*scale,rec['height']/2-np.dot(p-center,up)*scale) for p in q]
            draw.line(xy,fill='#c72e65',width=5)
            for xx,yy in xy:draw.ellipse((xx-3,yy-3,xx+3,yy+3),fill='#c72e65')
        return src

    def notes(self,x,y,width,notes,fs=10.4):
        for title,content in notes:
            self.text(title,x,y,width,11,bold=True,color=ACCENT)
            y=self.text(content,x,y+22,width,fs,leading=1.43)+20
        return y

    def metrics(self,job):
        model=read(source_path(self.renders[job]));e=elems(model);b=breast_metrics(model)['R'];ch=e['chest']
        cut=part_plane(e['breast_R'],2,ch['from'][2]);b['side_root_gap_u']=ch['to'][0]-cut[:,0].max();b['lower_root_gap_u']=cut[:,1].min()-ch['from'][1]
        return b

    def grid_page(self,title,ids,labels,notes,rows,headers,subtitle='',views=VIEWS,footnote=''):
        self.new(title,subtitle or '同じカメラ・縮尺・照明。赤線は、モデルでいちばん前へ出る辺。')
        plate=self.plate('r5-p'+str(len(self.doc)),[(cid,v) for v in views for cid in ids],cols=len(ids),cell_h=440,label_overrides=dict(zip(ids,labels)))
        iw=min(526.,740.*plate[1]/plate[2]);end=self.image(plate,M,145,iw)
        yy=self.notes(M+iw+22,145,CONTENT-iw-22,notes,10.2)
        y=max(end,yy)+18
        widths=[164]+[(CONTENT-164)/(len(headers)-1)]*(len(headers)-1)
        y=self.table(headers,rows,M,y,CONTENT,widths,9.1)
        if footnote:self.text(footnote,M,y+15,CONTENT,9.2,leading=1.35)

    def before_after(self,cid,label):
        a='r4-'+cid;b='detail-'+cid;ma,mb=self.metrics(a),self.metrics(b)
        self.grid_page(label+'｜横と下をつなぎ、出幅で小さくする',[a,b],['修正前 R4','修正後 R5'],[
           ('状態','同じ胸郭条件の小さめ。左は保存R4、右は今回の候補。'),
           ('変えたもの','胸の2パーツを、胸郭に沿う付け根と最前方の辺を持つ形へ置換。横端・下端までつなぐ。'),
           ('揃えたもの','身長・筋肉量・体脂肪・胸郭・姿勢・前方突出0.64u。胸以外の全要素と下腹は同じ。'),
           ('見るところ','正面で横の空き、真横で下の接合、斜めで連続、断面で背面余裕。別の箱は追加しない。'),
           ('取り付けの上側','首側の上端は胸郭上端から0.20u下で固定。出幅や辺角度でこの余裕を増減しない。')],
           [['前方突出 u',n(ma['projection_u']),n(mb['projection_u'])],
            ['胸郭側の横空き u',n(ma['side_root_gap_u']),n(mb['side_root_gap_u'])],
            ['胸郭側の下空き u',n(ma['lower_root_gap_u']),n(mb['lower_root_gap_u'])],
            ['背面余裕 u',n(ma['rear_clearance_u']),n(mb['rear_clearance_u'])]],
           ['実原本からの測定','修正前 R4','修正後 R5'],footnote='青は胸郭、橙は胸の実断面。1u=0.0625m。横・下の付け根を保ち、出幅を独立入力にする。')

    def angle_page(self,ids,label,projection=.64,angles=(-15,0,15)):
        jobs=['detail-'+cid for cid in ids];records=[self.bust_records[c]['parts'][0] for c in ids]
        labs=[('外下がり '+n(abs(a))+'°' if a<0 else '水平 0°' if a==0 else '外上がり '+n(a)+'°') for a in angles]
        rows=[['辺の角度',*labs],['前方突出 u',*[n(r['front_projection_u']) for r in records]],
              ['付け根 W×H u',*[n(r['root_dimensions_u'][0])+'×'+n(r['root_dimensions_u'][1]) for r in records]],
              ['正面投影面積 u²',*[n(r['front_projected_area_u2']) for r in records]],
              ['真横・前方投影 u²',*[n(r['side_projected_area_u2']) for r in records]],
              ['露出する面積 u²',*[n(r['exposed_surface_area_u2']) for r in records]]]
        self.grid_page(label+'｜前端の辺だけを正面で傾ける',jobs,labs,[
            ('状態','同じ小さめ、同じ付け根、同じ前方突出 '+n(projection)+'u。'),
            ('変えたもの','赤い辺の両端の高さ。辺の平均高さを固定し、左右を鏡像にする。胸全体は回転させない。'),
            ('揃えたもの','胸郭・筋肉・脂肪・姿勢・付け根矩形。中央間隔は0.08u。辺の前後座標も同じ。'),
            ('見るところ','正面では赤線の傾き。真横では同じ出幅。断面では横・下の接合と後端を見る。'),
            ('面積の読み方','角度で側面投影と露出面積は変わる。表に差を示し、出幅やサイズ入力を変えた比較と区別する。')],rows,['測るもの',*labs],footnote='最前方の頂点は片側2点で、その2点をつなぐ一本の辺がトップ。各面は平面。丸めや描画側の形状補正はしていない。')

    def projection_page(self):
        ids=['F-small-projection-low','F-small-projection-mid','F-bust-small'];jobs=['detail-'+c for c in ids]
        rr=[self.bust_records[c]['parts'][0] for c in ids];labels=['出幅0.32u','出幅0.48u','出幅0.64u']
        self.grid_page('小さめ｜付け根を保ち、前への量だけ変える',jobs,labels,[
          ('状態','標準胸郭の小さめを、連続する出幅の3点で比較。'),('変えたもの','最前方の辺のZだけ。前方突出0.32 / 0.48 / 0.64u。'),
          ('揃えたもの','辺は外上がり15°。付け根の幅・高さ・横端・下端・中央間隔、身長・体格・姿勢。'),
          ('見るところ','正面の付け根は同じまま、真横の厚みが浅くなる。横や下の空きでサイズ差を作らない。')],
          [['前方突出 u',*[n(r['front_projection_u']) for r in rr]],['付け根 W×H u',*[n(r['root_dimensions_u'][0])+'×'+n(r['root_dimensions_u'][1]) for r in rr]],['辺の角度',*['外上がり15°']*3],['横／下の空き u',*['0 / 0']*3]],['独立入力',*labels],
          footnote='小さめ候補の設計範囲は出幅0.32〜0.90u・辺角度−15〜＋15°。保存標準・大きめは別の比較基準として保持。')

    def skeleton_page(self,sex,shoulder=False):
        jp='男性' if sex=='M' else '女性';cases=[c for c in self.skeleton if c['sex']==sex]
        title=jp+('｜3代表の肩を腕下ろしとTで確認' if shoulder else '｜骨格差を読む3つの代表例')
        self.new(title,'同じ性別内の身長・筋肉量・体脂肪・姿勢・無地。女性はバストの実寸と前方突出も固定。')
        for i,c in enumerate(cases):
            y=145+i*300;cid=c['id']
            if shoulder:
                items=[(cid+'-shoulder-measurement','front'),(cid+'-shoulder-T','front'),(cid+'-T','oblique')]
                labels={items[0][0]:'腕下ろし・肩拡大',items[1][0]:'T・肩拡大',items[2][0]:'T・斜め'}
                plate=self.plate('r5-p'+str(len(self.doc))+'-'+cid+'-joints',items[:2],cols=1,cell_h=600,label_overrides=labels)
                self.image(plate,M,y,238)
                plate=self.plate('r5-p'+str(len(self.doc))+'-'+cid+'-T',[items[2]],cols=1,cell_h=600,label_overrides=labels)
                self.image(plate,M+250,y,260)
                notes=[('状態',c['label']+'の同じ原本。'),('変えたもの','表示姿勢だけ。肩支点は骨格入力で決めた位置。'),('揃えたもの','同じ骨格値と局所寸法。肩接続部は保存R4の規則。'),('見るところ','肩と上腕の上側の接合。下側の脇の切り欠きとは区別する。')]
            else:
                plate=self.plate('r5-p'+str(len(self.doc))+'-'+cid,[(cid,v) for v in ('front','side','oblique')],cols=3,cell_h=500,label_overrides={cid:c['label']})
                self.image(plate,M,y,510)
                d=c['description'];notes=[('状態',c['label']+'：'+d['state']),('変えたもの',d['changed']),('揃えたもの','身長・筋肉0・体脂肪0・下腹0。女性バスト実寸も同じ。'),('見るところ',d['look'])]
            # Compact parallel labels beside every representative row.
            tx=M+530;tw=CONTENT-530;yy=y
            for heading,txt in notes:
                yy=self.text(heading+'：'+txt,tx,yy,tw,9.4,leading=1.38)+9
            p=c['parameters'];line='正規化入力（寸法値ではない）\n肩 '+n(p['shoulder_span'])+' / 胸幅 '+n(p['rib_width'])+' / 胸厚 '+n(p['rib_depth'])+'\n骨盤 '+n(p['pelvis_width'])+' / 胴脚 '+n(p['torso_leg'])+' / 腕長 '+n(p['arm_length'])
            self.text(line,tx,yy,tw,9.2,bold=True,color=ACCENT,leading=1.4)
            actual=next(v for v in self.skel_measures['values'] if v['case_id']==cid and v['pose']=='measurement')
            assert sha(E/actual['model_path'])==actual['sha256'],actual['model_path']
            a={k:n(v) for k,v in actual.items() if isinstance(v,(int,float))}
            if shoulder:
                measured='実寸 u（測定直立原本）\n肩支点間 '+a['shoulder_pivot_span_u']+' / 胸郭 幅'+a['rib_width_u']+'×厚'+a['rib_depth_u']+'\n骨盤幅 '+a['pelvis_width_u']+' / 股下基準Y '+a['crotch_reference_y_u']+'\n全高 '+a['stature_u']+' / 腕の経路長 '+a['shoulder_to_wrist_chain_u']
                self.text(measured,M+250,y+237,260,8.6,bold=True,color=INK,leading=1.28)
            else:
                measured='実寸 u：肩支点間 '+a['shoulder_pivot_span_u']+' / 胸郭 幅'+a['rib_width_u']+'×厚'+a['rib_depth_u']+' / 骨盤幅 '+a['pelvis_width_u']+'\n全高 '+a['stature_u']+' / 股下基準Y '+a['crotch_reference_y_u']+' / 腕（肩→肘→手首）'+a['shoulder_to_wrist_chain_u']
                self.text(measured,M,y+273,510,9.0,bold=True,color=INK,leading=1.3)
        self.text('筋肉・体脂肪の入力が同じでも、骨格が違えば輪郭は変わる。3名称は見本で、肩・胸郭・骨盤・胴脚・腕長は個別に調整できる。',M,1054,CONTENT,9.2)
        self.text('実寸は測定直立原本の値。肩支点間＝左右上腕支点の距離、股下基準Y＝太もも付け根支点の床からの高さ。腕長は肩→肘→手首の経路長。1u＝0.0625m。',M,1084,CONTENT,9.0)
        fixed=('女性バスト：入力0、局所3.1×3.1×3.1u、X回転−35°、前方突出1.4284uを固定。胸郭との重なり・見える面積は異なり得る。' if sex=='F' else '全高は3例とも29.6u＝1.85m。ナチュラルは腕を5%延長、股下基準を0.56u高くする。筋肉・体脂肪・下腹は各0、姿勢も共通。')
        self.text(fixed,M,1114,CONTENT,9.0)

    def sizes_page(self,context,ids,sections=False):
        jobs=['detail-'+ids[0],'saved-'+ids[1],'saved-'+ids[2]];labels=['修正・小さめ','保存・標準','保存・大きめ']
        ms=[self.metrics(j) for j in jobs]
        if not sections:
            self.grid_page(context+'｜小さめ・標準・大きめ',jobs,labels,[
             ('状態','同じ胸郭・筋肉・体脂肪・身長での3段階。'),('変えたもの','小さめの2パーツだけを今回の付け根と辺へ更新。標準・大きめは保存原本。'),
             ('揃えたもの','サイズ比較以外の身体入力・姿勢・カメラ・照明。'),('見るところ','小さめは横と下がつながり、前方突出が浅い。保存標準・大きめは比較基準。')],
             [['前方突出 u',*[n(m['projection_u']) for m in ms]],['背面余裕 u',*[n(m['rear_clearance_u']) for m in ms]],['胸の構成','左右の辺付きメッシュ','左右の保存回転箱','左右の保存回転箱']],['状態',*labels],views=['front','side','oblique'],footnote='小さめ域の辺入力と、保存標準・大きめのサイズ基準を混同しない。標準原本は変更していない。')
        else:
            self.new(context+'｜付け根と背面を実断面で確かめる','上段：保存R4と修正R5の正面・真横。下段：3段階の同一切断面。')
            pair=['r4-'+ids[0],jobs[0]]
            p=self.plate('r5-p'+str(len(self.doc))+'-pair',[(j,v) for v in ('front','side') for j in pair],cols=2,cell_h=400,label_overrides={pair[0]:'修正前 R4',pair[1]:'修正後 R5'})
            self.image(p,M,145,410)
            self.notes(M+434,145,CONTENT-434,[('状態','同じ条件の小さめ。'),('変えたもの','胸郭側の横端・下端まで届く一体の付け根。出幅は0.64uで同じ。'),('揃えたもの','胸以外の全要素、筋肉・脂肪・骨格、姿勢。'),('見るところ','下に空きを残さず、後端が胸郭内へ収まる。')])
            p=self.plate('r5-p'+str(len(self.doc))+'-section',[(j,'section') for j in jobs],cols=3,cell_h=500,label_overrides=dict(zip(jobs,labels)))
            end=self.image(p,M,650,CONTENT)
            rows=[['前方突出 u',*[n(m['projection_u']) for m in ms]],['背面余裕 u',*[n(m['rear_clearance_u']) for m in ms]]]
            y=self.table(['実断面 X=1u',*labels],rows,M,end+18,CONTENT,[170]+[(CONTENT-170)/3]*3,9.5)
            self.text('青は胸郭、橙は胸。実際の辺とX=1uの交点から描く。取り付けを隠す補助箱や、断面だけの輪郭修正はない。',M,y+15,CONTENT,9.8)

    def posture_page(self,half):
        keys=['natural','upright','forward'] if half==0 else ['imposing','weight_shift','braced']
        self.new('薄い細身｜新しい小さめを保存姿勢へ '+str(half+1),'保存姿勢の首・腕・胴・脚は同一。胸の2パーツだけを胸郭と同じ剛体変換で置き換える。')
        for i,k in enumerate(keys):
            row=next(p for p in self.postures if p['posture_key']==k);pid=row['id'];y=145+i*300
            p=self.plate('r5-p'+str(len(self.doc))+'-'+k,[(pid,v) for v in ('front','side')],cols=2,cell_h=490,label_overrides={pid:row.get('label_ja',k)})
            self.image(p,M,y,350)
            rejected=row.get('allowed') is False
            label=row.get('original_label_ja',row.get('label_ja',k)).replace('（不許容）','')
            self.text(label+('／不許容' if rejected else '／静止確認済み'),M+380,y,CONTENT-380,14,bold=True,color=(.64,.14,.18) if rejected else ACCENT)
            state='首と上腕を保存位置に固定した、新しい胸形状との組み合わせ。'
            look='同側の上腕が胸の付け根へ入り込む。腕を動かして隠さず、今回この組み合わせを使わない。' if rejected else '正面視線・足裏・横と下の接合。元の姿勢と胸以外が一致する。'
            self.notes(M+380,y+35,CONTENT-380,[('状態',state),('変えたもの','胸の形だけ。前方突出0.64u、辺は外上がり15°。'),('揃えたもの','保存R4の姿勢と胸以外の全要素・寸法。'),('見るところ',look)],10.0)
        self.text('保存R3・R4の姿勢原本は保持。今回の新しい6姿勢は4許容・2不許容。前かがみと身構えの腕配置の再設計は、この01-01レビューでは行わない。',M,1071,CONTENT,10.1)
        if any(next(p for p in self.postures if p['posture_key']==k).get('allowed') is False for k in keys):self.current['footer_status']='不許容の姿勢を明示・正式採用前'

    def intro(self):
        self.new('01-01｜BODY-R4から今回のレビューを反映','標準の男性B-M2 v16・女性B-F2 v17、下腹の独立入力、保存姿勢を引き継ぐ。','BODY-R5／設計比較')
        self.saved_image('p01-M-standard.jpg',M,150,CONTENT)
        self.saved_image('p01-F-standard.jpg',M,475,CONTENT)
        self.text('状態：現行の男女標準。変更：この2標準は変更なし。固定：編集原本4点・全寸法・無地。見るところ：以下の派生の基準となる全身と部位構成。',M,805,CONTENT,11)
        self.text('今回の変更',M,865,CONTENT,16,bold=True,color=ACCENT)
        self.text('小さめは胸郭に沿う付け根を保ち、前方突出で表現する。トップには正面で斜めに走る一本の辺を置く。男女各3種の骨格代表例は、量感と女性バストを揃えて比較する。',M,899,CONTENT,12)
        self.text('最初に見る頁：6〜11 → 17・18 → 26・27 → 30〜32。保存姿勢との制限は43・44。3段階の再比較は45〜50。',M,986,CONTENT,12,bold=True)
        self.text('開始点：495d2918afa94d94121449c887861a70cd4ad9da。全119頁の番号を保持し、形の変わった既存頁を差し替えた。正式採用・01-02・MOD実装・Codex起動は行っていない。',M,1050,CONTENT,10.5)

    def rules_page_r5(self,page):
        if page==75:
            title='入力を分け、保存した形状で判断する';image='p75-high-high.jpg'
            rows=[['標準','B-M2 v16・B-F2 v17の4原本を保持。1ブロック=1m=16u。'],['筋肉・体脂肪','保存R4の独立した分布を継承。入力の和だけによる拒否は行わない。'],['下腹','体脂肪とは別の前方入力。規則・原本・掲載比較を保持。'],['小さめ','付け根の横端・下端を保ち、前方突出を浅くする。トップの辺の正面角度を別入力にする。標準・大きめは保存形状。'],['骨格','ウェーブ／ストレート／ナチュラルは代表例。個別の肩・胸郭・骨盤・胴脚・腕長入力を保持。'],['姿勢','保存姿勢を保持し、影響する新6原本のみ作成。4許容、前かがみ・身構え2不許容。既存R4の不許容3件も継承。'],['範囲','静止した有限比較。全入力域、可動域・動作、実機、正式採用の合格を意味しない。']]
        elif page==117:
            title='身体の入力と静止姿勢を独立に記録する';image='r4-input-boundary.jpg'
            rows=[['身長・骨格','肩幅・胸郭幅と奥行き・骨盤幅・胴脚配分は個別入力。3名称を分類の制約にしない。腕長も独立した連続入力。'],['筋肉と体脂肪','保存R4を継承。骨格の3代表ではどちらも0に揃える。'],['下腹','既存の独立入力bellyと保存原本を変更しない。'],['小さめの付け根','胸郭側の横端・下端を固定。首側の上辺は全案共通0.20u下。別の箱は足さない。'],['前方突出と辺','出幅0.32〜0.90u、辺角度−15〜＋15°。付け根は両入力で変わらない。旧fit・箱全体のpitch比較は履歴専用。'],['女性骨格の固定','同じ標準バストの局所幅・高さ・奥行き・回転・前方突出を固定。胸郭前面と上面の移動だけ追従する。'],['姿勢','保存姿勢はそのまま。新しい胸形状と上腕が交差する2姿勢は不許容として診断原本へ分ける。'],['継承','変更派生のみR5へ書き出す。標準・R3・R4保存原本を保持し、他の原本は実パスとSHA-256で参照。']]
        else:
            title='同じ版の原本・図・数値を後工程へ渡す';image='p01-F-standard.jpg'
            rows=[['基準','B-M2 v16・B-F2 v17は保存原本。改訂の起点は495d2918。'],['現行72体格','小さめ3ケースだけ更新。残り69ケースの原本は参照を維持。'],['新しい原本','小さめ17ケース×3姿勢=51、骨格6ケース×3姿勢=18、影響する静止6原本。計75点。既存一括再生成なし。'],['比較条件','各図の横に状態・変更・固定・見るところ。入力値と実原本の寸法は台帳で対応。'],['設計資料','設計書、編集原本索引、寸法・入力台帳、比較図、PDF、検版記録をBODY-R5として揃える。'],['保存後','固定コミットからPDFと原本を別の取得先へ開き直し、ハッシュと全頁描画を検版版へ照合。'],['次の判断','今回の付け根・辺・骨格代表の見え方をレビュー。正式採用・01-02・MOD実装・Codex起動は行わない。']]
        self.new(title,'原本の保全、変更した範囲、確認済みの範囲を分けて記録する。','R5の設計契約')
        y=self.table(['項目','規則と確認範囲'],rows,M,145,CONTENT,[150,CONTENT-150],11)
        if page==75:
            # Preserve the two high-muscle/high-fat bodies used on this page.
            src=R4/'figures'/image
            if not src.exists():src=next((R4/'figures').glob('*high-high*'))
        else:src=R4/'figures'/image
        if page==117:
            plate=self.plate('r5-p117-context',[(c,'front') for c in ('context-M-mixed-edge','context-F-mixed-edge')],cols=2,cell_h=800,
                label_overrides={'context-M-mixed-edge':'男・保存の組合せ端','context-F-mixed-edge':'女・保存の組合せ端'})
            self.image(plate,M,y+30,440)
            notes=[('状態','保存R4の骨格と量感の組合せ端。今回の小さめ・辺の比較とは別の保存例。'),
                   ('変えたもの','図の配置と解像度。元の原本と画像はハッシュ一致で再利用。'),
                   ('揃えたもの','各例の入力・全身形状・無地・姿勢・撮影条件を保存版のまま保持。'),
                   ('見るところ','骨格と量感の入力を持つ保存例が、今回の部分改訂と区別して参照できること。')]
        else:
            im=Image.open(src);self.image((src,im.width,im.height),M,y+30,440)
            if page==75:
                notes=[('状態','筋肉と体脂肪の両方が多い、保存版の男女。'),('変えたもの','図の配置と条件説明。身体形状は保存版と同一。'),
                       ('揃えたもの','各例の体格入力・姿勢・無地・カメラ。今回の小さめは適用していない。'),('見るところ','下腹・骨格・バストと分けて使う、筋肉と体脂肪の量感。')]
            else:
                notes=[('状態','基準となる女性B-F2 v17由来の保存標準。'),('変えたもの','この基準の形状変更はない。資料の版と参照先をR5へ揃えた。'),
                       ('揃えたもの','保存標準の寸法・姿勢・無地・撮影条件。'),('見るところ','小さめと骨格の派生が参照する標準。新しい原本の選択はR5の台帳に従う。')]
        self.notes(M+464,y+30,CONTENT-464,notes,10.3)

    def clarify_uv_page(self):
        self.inherit(110)
        self.page.add_redact_annot(fitz.Rect(M,850,W-M,900),fill=(1,1,1))
        self.page.apply_redactions(images=0,graphics=0)
        for k,p in self.fontpaths.items():self.page.insert_font(fontname='R5'+k,fontfile=str(p))
        self.text('保存標準のUV図は形状・画像とも変更なし。R1の検査は178編集ファイル・29916面・エラー0。R4派生はR4の記録、今回のR5派生はR5の独立監査を参照する。掲載基準は男性162面・女性174面。姿勢・表示違いを別体格に数えない。',M,854,CONTENT,10.5)
        self.current['content_state']='preserved_R4_figures_with_R5_audit_reference'
        self.current['text_revision']='UV audit references distinguish R4 inherited derivatives and R5 new derivatives.'

    def atlas_r5(self):
        self.new('小さめの編集メッシュと、保存UVを対応させる','胸2パーツのみ10頂点・11面の編集可能な形へ。胸郭と他部位は保存の箱を使う。','原本の形とUV')
        # Only the first two unchanged panels are reused. The third R4 body
        # is never inserted into the new page.
        old=Image.open(R4/'figures/p109-uv-context.jpg').convert('RGB')
        # This is a figure layout crop, never an individual model rescale.
        cell_width=(old.width-24)//3
        cropped=old.crop((0,0,cell_width*2+12,old.height));fp=self.fig_dir/'r5-p109-preserved-bodies.jpg';cropped.save(fp,quality=94,subsampling=0)
        end=self.image((fp,cropped.width,cropped.height),M,145,425)
        pp=self.plate('r5-p109-small',[( 'F-bust-small','oblique')],cols=1,cell_h=600,label_overrides={'F-bust-small':'女性・修正した小さめ'})
        self.image(pp,M+440,145,210)
        self.notes(M,max(end,570)+18,CONTENT,[('状態','左2体は保存原本、右はR5小さめの実原本。'),('変えたもの','胸の要素型と頂点・面。元の胸面の整数UVタイルを三角面と取り付け部へ分割する。'),('揃えたもの','要素数・UUID・顔8×8・他部位のUV・埋め込み無地画像。胸のための補助箱は追加しない。'),('見るところ','原本の頂点・面・UV対応。これは無地素体用で、肌や表情の新設計は行わない。')],11)
        self.text('各面のUV：data/bust-edits.json → record.parts[].uv_faces。上下2面は三角分割、側面は三角形、胸郭内の取り付けは一体の閉じたメッシュ。描画でも同じ頂点と面を使用。',M,1020,CONTENT,10.2)

    def inherit(self,num):
        self.doc.insert_pdf(self.prior_pdf,from_page=num-1,to_page=num-1)
        self.page=self.doc[-1];self.current=copy.deepcopy(self.prior_map[num-1]);self.current.update(edition='P01-01-BODY-R5',content_state='preserved_R4_comparison',source_edition='BODY-R4',source_page=num,source_pdf_sha256=sha(R4/'review.pdf'))
        self.current['figures']=['../body-r4/'+p for p in self.current.get('figures',[])]
        self.pages.append(self.current)

    def stamp(self):
        for meta in self.pages:
            page=self.doc[meta['page']-1]
            page.add_redact_annot(fitz.Rect(0,15,W,45),fill=(1,1,1));page.add_redact_annot(fitz.Rect(0,H-47,W,H),fill=(1,1,1))
            page.apply_redactions(images=0,graphics=0)
            for k,p in self.fontpaths.items():page.insert_font(fontname='R5'+k,fontfile=str(p))
            page.draw_rect(fitz.Rect(M,32,M+36,36),color=None,fill=ACCENT)
            page.insert_text((M+48,36),'LIFERP  /  01-01  /  BODY-R5',fontname='R5JPB',fontsize=9,color=MUTED)
            label='R4保存比較・形状変更なし' if meta['content_state']=='preserved_R4_comparison' else '今回のレビュー反映'
            page.insert_text((W-M-210,36),label,fontname='R5JP',fontsize=9,color=ACCENT)
            page.draw_line((M,H-44),(W-M,H-44),color=LINE,width=.6)
            status=meta.get('footer_status','設計比較・正式採用前')
            page.insert_text((M,H-28),'BODY-R5 / '+status+' / 2026-12-11',fontname='R5JP',fontsize=8,color=MUTED)
            page.insert_text((W-M-68,H-28),f"{meta['page']:02d} / 119",fontname='R5JPB',fontsize=9,color=ACCENT)

    def build(self):
        contexts=[('F-bust-small','標準胸郭'),('F-thin-bust-small','薄い胸郭'),('F-lean-bust-small','細身')]
        groups=read(R4/'data/review-plan.json')['bust_groups']
        for page in range(1,120):
            if page==1:self.intro()
            elif page in (6,8,10):self.before_after(*contexts[(page-6)//2])
            elif page in (7,9,11):
                cid,label=contexts[(page-7)//2];self.angle_page([cid+'-edge-negative',cid+'-edge-zero',cid],label)
            elif page in (17,18,26,27):self.skeleton_page('M' if page<20 else 'F',page in (18,27))
            elif page==30:self.angle_page(['F-thinlean-edge-negative','F-thinlean-edge-zero','F-thinlean-edge-positive'],'薄い細身の複合条件')
            elif page==31:self.projection_page()
            elif page==32:self.angle_page(['F-small-mid-edge-negative','F-small-mid-edge-zero','F-small-mid-edge-positive'],'出幅も角度も中間',.48,(-7.5,0,7.5))
            elif page in (43,44):self.posture_page(page-43)
            elif page in range(45,51):
                g=groups[(page-45)//2];self.sizes_page(g['title'],g['ids'],page%2==0)
            elif page in (75,117,119):self.rules_page_r5(page)
            elif page==109:self.atlas_r5()
            elif page==110:self.clarify_uv_page()
            else:self.inherit(page)
            assert len(self.doc)==page
        self.stamp();self.doc.set_metadata({'title':'LifeRP 01-01 素体と体格差 BODY-R5','author':'LifeRP design review',
          'subject':'Fixed-root shallow bust, front-view ridge angle, six skeleton representatives; review pending adoption','keywords':'BODY-R5, B-M2 v16, B-F2 v17, 119 pages'})
        self.doc.save(E/'review.pdf',garbage=4,deflate=True);self.doc.close();self.prior_pdf.close()
        check=fitz.open(E/'review.pdf');assert len(check)==119
        missing=[p.number+1 for p in check if not p.get_images()];assert not missing,missing
        write(E/'page-map.json',{'version':'P01-01-BODY-R5','pages':self.pages,'replaced_pages':[p['page'] for p in self.pages if p['content_state']!='preserved_R4_comparison'],
            'kept_numbering':True,'source_pdf_sha256':sha(R4/'review.pdf')})
        write(E/'proof/pdf-figure-manifest.json',{'version':'P01-01-BODY-R5','figures':self.figures,
            'unchanged_pages_figure_manifest':'../body-r4/proof/pdf-figure-manifest.json','raw_manifest_sha256':sha(self.render_dir/'render-manifest.json')})
        shutil.copy2(self.render_dir/'render-manifest.json',E/'proof/pdf-render-manifest.json')
        write(E/'proof/pdf-layout-audit.json',{'version':'P01-01-BODY-R5','pages':119,'new_text_boxes':self.text_checks,'missing_model_figures':missing,
            'new_text_bounds_checked':True,'visual_review_required':True})
        write(E/'proof/pdf-generation.json',{'version':'P01-01-BODY-R5','draft':self.draft,'pages':119,'sha256':sha(E/'review.pdf'),
            'bytes':(E/'review.pdf').stat().st_size,'source_commit':BASE_COMMIT,'source_pdf_sha256':sha(R4/'review.pdf'),
            'new_page_count':sum(p['content_state']!='preserved_R4_comparison' for p in self.pages),'replaced_pages':[p['page'] for p in self.pages if p['content_state']!='preserved_R4_comparison'],
            'source_models_hash_matched':True,'source_images_hash_matched':True,'used_views':len(set(self.used_views)),
            'font_strategy':'Noto CJK JP, retain_gids=True per original weight; raster inspection remains required','script_sha256':sha(__file__)})
        print(json.dumps({'pdf':str(E/'review.pdf'),'pages':119,'new_pages':sum(p['content_state']!='preserved_R4_comparison' for p in self.pages),'bytes':(E/'review.pdf').stat().st_size}))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--renders',type=Path,required=True);ap.add_argument('--draft',action='store_true');args=ap.parse_args()
    if not args.draft:
        for name in ('revision-geometry-audit.json','skeleton-audit.json'):
            result=read(E/'proof'/name);assert result['status'] in ('PASS','PASS_WITH_DOCUMENTED_REJECTIONS'),name
    Review(args.renders,args.draft).build()
