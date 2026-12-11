#!/usr/bin/env python3
"""Compose the BODY-R1 design review from saved models, data and faithful renders.

No old inventory PDF or previous adult comparison model is an input.
PDF is built only when the independent geometry audit is PASS and every used
render is hash-matched to its saved model. Geometry is never modified here.
"""
from __future__ import annotations
import argparse, hashlib, json, math, re, shutil, sys, tempfile
from pathlib import Path
from collections import defaultdict
import fitz
from PIL import Image, ImageDraw, ImageFont
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT=Path(__file__).resolve().parents[1]
REPO=next(p for p in ROOT.parents if (p/'.git').exists())
W,H=841.889764,1190.551181
M=42; CONTENT=W-2*M
INK=(.10,.18,.22); MUTED=(.34,.41,.45); ACCENT=(.08,.43,.39)
PALE=(.94,.965,.967); LINE=(.78,.84,.85)
JP_REG='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
JP_BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
VIEW_LABELS={'front':'正面','side':'真横','back':'背面','oblique':'斜め','play2':'2 m','play4':'4 m','play8':'8 m'}
AXIS_LABELS={'height':'身長','shoulder':'肩・胸郭幅','thorax':'胸郭奥行き','hip':'腰骨格幅','leg_ratio':'胴脚配分','muscle':'筋肉','flesh':'肉付き'}
PARTS=[('head','頭'),('neck','首'),('chest','胸郭'),('abdomen','胴'),('pelvis','腰'),
       ('breast_R','胸部左右'),('arm_R_upper','上腕左右'),('arm_R_lower','前腕左右'),
       ('hand_R_palm','掌左右'),('hand_R_index','4指・代表'),('hand_R_thumb','親指左右'),
       ('leg_R_thigh','太腿左右'),('leg_R_shin','すね左右'),('leg_R_foot','足左右')]

def load(path):return json.loads(Path(path).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def savej(path,j):Path(path).write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
def n(x,places=3):
    if x is None:return '対象外'
    if abs(x)<1e-9:x=0
    return f'{x:.{places}f}'.rstrip('0').rstrip('.')
def signed(x):return ('+' if x>1e-8 else '')+n(x)
def triple(v):return '/'.join(signed(x) for x in v)

class Review:
    def __init__(self,args):
        self.args=args; self.data={p.stem:load(p) for p in (ROOT/'data').glob('*.json')}
        self.audit_files=['geometry-audit.json','uv-audit.json','boundary-audit.json','authoring-tool-audit.json']
        self.audits={name:load(ROOT/'proof'/name) for name in self.audit_files}
        for name,audit in self.audits.items():
            assert audit['status']=='PASS', f'{name} must PASS before publication'
        self.audit=self.audits['geometry-audit.json']
        self.cases={r['id']:r for r in self.data['cases']['cases']}
        self.measures={r['case_id']:r for r in self.data['measurements']['values']}
        self.params={r['id']:r for r in self.data['case-parameters']['cases']}
        self.deltas={r['case_id']:r['changes'] for r in self.data['geometry-deltas']['cases'] if r['pose']=='measurement'}
        self.render_dir=args.renders.resolve(); self.render_manifest=load(self.render_dir/'render-manifest.json')
        self.renders={r['id']:r for r in self.render_manifest['models']}
        self.fig_dir=ROOT/'figures'; self.fig_dir.mkdir(exist_ok=True)
        self.figures=[]; self.pages=[]; self.text_checks=[]; self.used_views=[];self.coverage=defaultdict(set)
        self.verified_models=set();self.verified_png=set(); self.temp=Path(tempfile.mkdtemp(prefix='liferp-body-pdf-'))
        corpus=Path(__file__).read_text()+'\n'+''.join(json.dumps(d,ensure_ascii=False) for d in self.data.values())
        corpus+=''.join(chr(i) for i in range(32,127))+'−×Δ＝＋／→・〜：％℃²³±'
        self.fontpaths={}
        for name,src in [('JP',JP_REG),('JPB',JP_BOLD)]:
            font=TTFont(src,fontNumber=0);opts=subset.Options(retain_gids=True)
            sub=subset.Subsetter(options=opts);sub.populate(text=corpus);sub.subset(font)
            path=self.temp/(name+'.otf');font.save(path);self.fontpaths[name]=path
        self.fonts={k:fitz.Font(fontfile=str(v)) for k,v in self.fontpaths.items()}
        self.pilfont=ImageFont.truetype(JP_REG,22,index=0)
        self.doc=fitz.open(); self.page=None;self.current=None

    def lines(self,text,width,fs=10,bold=False):
        f=self.fonts['JPB' if bold else 'JP'];result=[]
        for para in str(text).split('\n'):
            line=''
            for ch in para:
                if line and f.text_length(line+ch,fontsize=fs)>width:
                    result.append(line);line=ch
                else:line+=ch
            result.append(line)
        return result

    def text(self,text,x,y,width,fs=10,bold=False,color=INK,leading=1.45):
        lines=self.lines(text,width,fs,bold); bottom=y+len(lines)*fs*leading
        assert x>=M-1 and x+width<=W-M+1 and y>=20 and bottom<H-39,(self.current['page'],text[:45],x,y,width,bottom)
        for i,line in enumerate(lines):
            self.page.insert_text((x,y+fs+i*fs*leading),line,fontname='JPB' if bold else 'JP',fontsize=fs,color=color)
        self.text_checks.append({'page':self.current['page'],'text':str(text),'rect':[x,y,x+width,bottom],'font_size':fs})
        return bottom

    def new(self,title,subtitle='',section='比較'):
        self.page=self.doc.new_page(width=W,height=H)
        for name,path in self.fontpaths.items():self.page.insert_font(fontname=name,fontfile=str(path))
        self.current={'page':len(self.doc),'title':title,'section':section,'case_ids':[],'figures':[],'source_views':[]}
        self.pages.append(self.current)
        self.page.draw_rect(fitz.Rect(M,32,M+36,36),color=None,fill=ACCENT)
        self.text('LIFERP  /  01-01  /  BODY-R1',M+48,26,440,9,bold=True,color=MUTED)
        self.text(section,W-M-140,26,140,9,bold=True,color=ACCENT)
        self.text(title,M,57,CONTENT,23,bold=True)
        if subtitle:self.text(subtitle,M,99,CONTENT,10,color=MUTED)
        return self.page

    def table(self,headers,rows,x,y,width,colwidths=None,fs=9.3):
        colwidths=colwidths or [width/len(headers)]*len(headers)
        assert abs(sum(colwidths)-width)<1e-4
        for ri,row in enumerate([headers]+list(rows)):
            lines=[self.lines(str(c),w-14,fs,ri==0) for c,w in zip(row,colwidths)]
            rh=max(len(l) for l in lines)*fs*1.4+16
            assert y+rh<H-49,(self.current['page'],'table overflow',y,rh)
            self.page.draw_rect(fitz.Rect(x,y,x+width,y+rh),color=None,fill=INK if ri==0 else PALE if ri%2 else (1,1,1))
            xx=x
            for c,w in zip(row,colwidths):
                self.text(str(c),xx+7,y+7,w-14,fs,bold=ri==0,color=(1,1,1) if ri==0 else INK,leading=1.4);xx+=w
            self.page.draw_line((x,y+rh),(x+width,y+rh),color=LINE,width=.4);y+=rh
        return y

    def view(self,job,view):
        row=self.renders[job]; rec=row['views'][view]
        p=Path(row['model_path']);p=p if p.is_absolute() else REPO/p
        if job not in self.verified_models:
            assert sha(p)==row['source_sha256'],f'Stale rendered model: {job}'
            self.verified_models.add(job)
        png=self.render_dir/rec['image']
        if str(png) not in self.verified_png:
            assert png.exists() and sha(png)==rec['image_sha256'],f'Missing or changed PNG: {job}/{view}'
            self.verified_png.add(str(png))
        self.used_views.append((job,view));self.current['source_views'].append({'job':job,'view':view})
        if job in self.cases:
            self.coverage[job].add(view)
            if job not in self.current['case_ids']:self.current['case_ids'].append(job)
        return row,rec,png

    def plate(self,name,items,cols=4,cell_h=540,cell_w=None,labels=True):
        inspected=[(job,view,*self.view(job,view)) for job,view in items]
        if cell_w is None:cell_w=max(round(rec['width']/rec['height']*cell_h) for _,_,_,rec,_ in inspected)
        lh=42 if labels else 0; gap=12; cell_total=cell_h+lh
        rows=math.ceil(len(items)/cols); im=Image.new('RGB',(cols*cell_w+(cols-1)*gap,rows*cell_total+(rows-1)*16),'#f3f6f7'); d=ImageDraw.Draw(im)
        mappings=[]
        for i,(job,view,row,rec,png) in enumerate(inspected):
            x=(i%cols)*(cell_w+gap);y=(i//cols)*(cell_total+16)
            src=Image.open(png).convert('RGBA'); scale=cell_h/src.height
            tw,th=round(src.width*scale),cell_h
            assert tw<=cell_w+1,(job,tw,cell_w)
            src=src.resize((tw,th),Image.Resampling.LANCZOS);xx=x+(cell_w-tw)//2
            if rec['projection']=='orthographic' and abs(rec['direction'][1])<1e-8 and 'age-0p5' not in job:
                floor=y+lh+rec['floor_origin_px'][1]*scale
                if y+lh<=floor<=y+lh+cell_h:d.line((x,floor,x+cell_w,floor),fill='#889da2',width=2)
            im.paste(src,(xx,y+lh),src)
            if labels:
                text=job+'  /  '+VIEW_LABELS.get(view,view)
                label_font=self.pilfont;label_size=22
                while d.textlength(text,font=label_font)>cell_w-14 and label_size>8:
                    label_size-=1;label_font=ImageFont.truetype(JP_REG,label_size,index=0)
                assert d.textlength(text,font=label_font)<=cell_w-14,(job,view,'label overflow')
                d.text((x+7,y+8),text,font=label_font,fill='#29414a')
            mappings.append({'job':job,'view':view,'raw_png':rec['image'],'raw_png_sha256':rec['image_sha256'],
              'model_path':row['model_path'],'model_sha256':row['source_sha256'],'source_px':[rec['width'],rec['height']],
              'placement_px':[xx,y+lh,tw,th],'resize_factor':scale,'no_individual_body_crop':True,
              'label':text if labels else None,'label_font_size_px':label_size if labels else None})
        lossless=any(('checker' in job or 'lines' in job) for job,_ in items)
        out=self.fig_dir/(name+('.png' if lossless else '.jpg'))
        if lossless:im.save(out,optimize=True)
        else:im.save(out,quality=94,subsampling=0,optimize=True)
        self.figures.append({'path':str(out.relative_to(ROOT)),'sha256':sha(out),'width':im.width,'height':im.height,'sources':mappings})
        return out,im.width,im.height

    def image(self,plate,x,y,width):
        path,pw,ph=plate;height=width*ph/pw
        assert y+height<H-48,(self.current['page'],'image overflow',y,height)
        self.page.insert_image(fitz.Rect(x,y,x+width,y+height),filename=str(path))
        self.current['figures'].append(str(path.relative_to(ROOT)))
        return y+height

    def params_line(self,cid):
        c=self.cases[cid];p=c['parameters']
        return ('全軸0' if not p else ' / '.join(AXIS_LABELS[k]+signed(v) for k,v in p.items()))+f"  ·  {n(c['age'])}歳"

    def delta_lines(self,cid):
        changes={c['element']:c for c in self.deltas[cid]};out=[]
        for key,label in PARTS:
            if key not in changes:continue
            c=changes[key];v=c['size_delta_u']
            if max(abs(x) for x in v)<1e-8:
                shift=c['coordinate_delta'].get('origin',c['coordinate_delta'].get('from',[0,0,0]));vtext='移動 '+triple(shift)
            else:vtext=triple(v)
            out.append(label+'  '+vtext)
        return out

    def summary_side(self,cid,x,y,w):
        m=self.measures[cid]
        y=self.text('数値検査 PASS',x,y,w,10,bold=True,color=ACCENT)
        y=self.text(('身体軸長 ' if m['age_years']<1 else '全高 ')+n(m['height_or_recumbent_length_u'])+'u\n頭 '+n(m['head_u'])+'u / '+n(m['head_count'],2)+'頭身',x,y+6,w,9.3)
        delta=self.delta_lines(cid)
        if delta:
            y=self.text('原本との差 ΔX/Y/Z [u]',x,y+10,w,8.5,bold=True)
            for line in delta:y=self.text(line,x,y+2,w,8.1,leading=1.2)
            self.text('左右の同寸部位は代表値。\n全箱の座標差は geometry-deltas.json。',x,y+8,w,7.6,color=MUTED,leading=1.3)
        else:
            self.text('形状は指定原本を保持。\nUVだけ共通アトラスへ移行。\n男性27箱 / 女性29箱。\n全高の基準は裸足底から頭頂。',x,y+12,w,9.2)

    def two(self,title,ids,note,section='四方向比較'):
        self.new(title,'同じ縮尺・照明・床基準。原本からの差分を図の横に記載。正式採否はレビュー待ち。',section)
        for i,cid in enumerate(ids):
            y=147+i*330;c=self.cases[cid]
            self.text(('男性 ' if c['sex']=='M' else '女性 ')+c['label']+'  /  '+cid,M,y,CONTENT,14,bold=True)
            self.text(self.params_line(cid),M,y+23,CONTENT,8.7,color=MUTED)
            plate=self.plate(f'p{len(self.doc):02d}-{cid}',[(cid,v) for v in ['front','side','back','oblique']])
            self.image(plate,M,y+48,566)
            self.summary_side(cid,M+582,y+50,CONTENT-582)
        rows=[]
        for cid in ids:
            m=self.measures[cid];rows.append([cid,n(m['height_or_recumbent_length_u']),n(m['eye_reference_y_u']),n(m['waist_top_y_u']),n(m['design_inseam_u']),n(m['sitting_height_u'])])
        y=self.table(['ケース','全高/長さu','目線基準u','腰上端u','股下基準u','座高u'],rows,M,855,CONTENT,[216,108,108,108,108,CONTENT-648],8.7)
        self.text(note,M,y+22,CONTENT,10.1,leading=1.55)

    def core(self,sex):
        ids=[sex+'-'+k for k in ['standard','lean','muscle-high','flesh-high']]
        self.new(('男性' if sex=='M' else '女性')+'｜同じ身長で、量感を読み分ける','標準・細身・筋肉の張り・肉付き。骨格入力と身長入力は全ケース0。','成人の体格差')
        self.image(self.plate(f'p{len(self.doc):02d}-{sex}-body',[(cid,v) for v in ['front','side'] for cid in ids],cols=4),M,142,CONTENT)
        rows=[]
        for field,label in [('height_or_recumbent_length_u','全高'),('chest_depth_u','胸郭奥行き'),('abdomen_width_u','胴幅'),('abdomen_depth_u','胴奥行き'),('thigh_width_u','太腿幅'),('thigh_depth_u','太腿奥行き')]:
            base=self.measures[ids[0]][field]
            rows.append([label]+[n(self.measures[c][field])+' ('+signed(self.measures[c][field]-base)+')' for c in ids])
        y=self.table(['寸法 u（標準との差）','標準','細身','筋肉','肉付き'],rows,M,770,CONTENT,[170]+[(CONTENT-170)/4]*4,9.2)
        self.text('細身＝筋肉−0.7・肉付き−1。筋肉は上腕・前腕・脚・胸郭の張り、肉付きは胴・腰にも量を加える。各入力を独立に保存する。数値検査PASS。背面・斜めは19・20頁。',M,y+19,CONTENT,9.8)

    def core_reverse_age(self,sex):
        ids=[sex+'-'+k for k in ['lean','muscle-high','flesh-high']]
        self.new(('男性' if sex=='M' else '女性')+'｜背面の量感と年齢の全体差','上段は同身長3体の背面・斜め。下段は年齢代表を同じ縮尺で並べる。','体格・年齢の読み取り')
        end=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-reverse',[(cid,v) for v in ['back','oblique'] for cid in ids],cols=3),M,145,600)
        self.text('上段も全高を固定。\n骨格や腕長を変えて\n量感の差を作らない。\n\n各ケースの変更箱・\n座標差はデータ台帳\nと2・3頁の数値を参照。',M+618,160,CONTENT-618,9.7)
        ages=[sex+'-age-'+str(a) for a in [6,10,13,16]]+[sex+'-standard',sex+'-age-70']
        self.text('年齢代表：6 / 10 / 13 / 16 / 25 / 70歳',M,end+22,CONTENT,13,bold=True)
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-ages',[(cid,'front') for cid in ages],cols=6),M,end+48,CONTENT)
        self.text('年齢図は頭・胴・脚・手足の配分を別々に変形。70歳の標準身長は成人から一律に縮めず、筋肉−0.35・肉付き＋0.15の中立姿勢例を示す。',M,y+14,CONTENT,9.7)

    def dimensions_table(self):
        self.new('後工程へ渡す静的寸法','いずれもモデルから再測定した設計値。人口統計の平均や、動作中の可動範囲ではない。','寸法契約')
        fields=[('height_or_recumbent_length_u','全高','裸足底Y=0から頭頂'),('shoulder_anchor_y_u','肩高','左右上腕の取付基準点Y'),('shoulder_anchor_span_u','肩取付幅','左右取付基準点のX差'),('eye_reference_y_u','目線基準','空顔8×8の指定格子位置'),('waist_top_y_u','腰高','腰箱の上端Y'),('hip_anchor_y_u','股取付高','太腿の静止取付基準点Y'),('design_inseam_u','股下基準','腰下面中央から床の設計距離'),('sitting_height_u','座高','座面から座位の頭頂まで'),('finger_lowest_y_u','指先下端','M10姿勢の全指の最小Y'),('body_outer_width_u','全身外幅','測定姿勢の全頂点X外寸'),('body_outer_depth_u','全身奥行き','測定姿勢の全頂点Z外寸'),('feet_outer_width_u','両足外幅','足箱の左右外寸'),('foot_depth_u','片足奥行き','足箱の前後外寸')]
        rows=[[label,desc,n(self.measures['M-standard'][f]),n(self.measures['F-standard'][f])] for f,label,desc in fields]
        y=self.table(['測定項目','定義','男性 u','女性 u'],rows,M,145,CONTENT,[144,CONTENT-324,90,90],10)
        self.text('1u＝0.0625m。測定直立M10は体幹直立・既存の約10度外開き腕。T姿勢は構造確認用。股下は本モデルの静的設計基準で、人の医療・衣料測定と同一視しない。乳児は仰臥の身体軸長が主で、独立座高は対象外。',M,y+19,CONTENT,10)
        self.image(self.plate('p41-standard-measure-small',[(c,v) for c in ['M-standard','F-standard'] for v in ['front','side']],cols=4,cell_h=360),M,y+90,440)

    def finish(self):
        assert len(self.doc)==44,len(self.doc)
        for p,meta in zip(self.doc,self.pages):
            p.draw_line((M,H-44),(W-M,H-44),color=LINE,width=.6)
            p.insert_text((M,H-28),'BODY-R1  /  数値検査PASS・正式採否待ち  /  2026-12-11',fontname='JP',fontsize=8,color=MUTED)
            p.insert_text((W-M-64,H-28),f"{meta['page']:02d} / {len(self.doc)}",fontname='JPB',fontsize=9,color=ACCENT)
        # Ensure all 56 saved comparison cases have all four actual views included.
        missing={cid:sorted(set(['front','side','back','oblique'])-self.coverage[cid]) for cid in self.cases if set(['front','side','back','oblique'])-self.coverage[cid]}
        assert not missing,missing
        self.doc.set_metadata({'title':'LifeRP 01-01 素体と体格差 BODY-R1','author':'LifeRP design review','subject':'Current-source-derived bodies, deformation rules and static dimensional handoff','keywords':'P01-01-BODY-R1, B-M2 v16, B-F2 v17, technical review pending formal adoption'})
        pdf=ROOT/'review.pdf';self.doc.save(pdf,garbage=4,deflate=True);self.doc.close()
        reopened=fitz.open(pdf);issues=[]
        for p,meta in zip(reopened,self.pages):
            if not p.get_images():issues.append({'page':p.number+1,'issue':'no model figure'})
            if meta['title'] not in p.get_text():issues.append({'page':p.number+1,'issue':'title text extraction mismatch'})
        assert not issues,issues
        savej(ROOT/'page-map.json',{'version':'P01-01-BODY-R1','pages':self.pages,'case_four_view_coverage':{k:sorted(v) for k,v in self.coverage.items()}})
        savej(ROOT/'proof/pdf-figure-manifest.json',{'version':'P01-01-BODY-R1','figures':self.figures,'raw_render_location':'intermediate render directory; reproducible with data/render-jobs.json and tools/render_models.py; composed figures are the published files','raw_manifest_sha256':sha(self.render_dir/'render-manifest.json')})
        shutil.copy2(self.render_dir/'render-manifest.json',ROOT/'proof/pdf-render-manifest.json')
        savej(ROOT/'proof/pdf-generation.json',{'version':'P01-01-BODY-R1','pdf':'review.pdf','sha256':sha(pdf),'pages':len(reopened),'figure_files':len(self.figures),'used_raw_views':len(set(self.used_views)),'cases_with_all_four_views':len(self.coverage),'all_input_models_hash_matched':True,'all_used_raw_images_hash_matched':True,'geometry_audit_sha256':sha(ROOT/'proof/geometry-audit.json'),'audit_hashes':{name:sha(ROOT/'proof'/name) for name in self.audit_files},'source_commit':self.data['source-register']['base_commit'],'font_strategy':'Noto Sans CJK JP, each original weight independently subset with retain_gids=True, embedded; extracted text checked; visual review is separate','data_hashes':{str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'data').glob('*.json')},'script_sha256':sha(__file__),'visual_review':'separate all-page inspection required; not claimed by generation'})
        savej(ROOT/'proof/pdf-layout-audit.json',{'page_count':len(reopened),'every_page_contains_model_figures':True,'title_text_extraction':True,'text_box_count':len(self.text_checks),'all_drawn_text_inside_page':True,'text_boxes':self.text_checks,'visual_audit_separate':True})
        print(json.dumps({'pdf':str(pdf),'pages':len(reopened),'bytes':pdf.stat().st_size,'figures':len(self.figures),'raw_views':len(set(self.used_views)),'four_view_cases':len(self.coverage)},ensure_ascii=False))

    def build(self):
        self.two('01-01｜現行標準から、身体の寸法を渡す',['M-standard','F-standard'],'男性B-M2 v16・女性B-F2 v17の実ファイルを起点にした設計レビュー版。標準形状は保持し、独立した変形軸・年齢代表・静的測定契約を同じ版へまとめた。最初は1頁→2・3頁、その後4・5頁で身長軸を確認する。','現行の男女標準')
        self.core('M');self.core('F')
        for sex in ['M','F']:
            self.two(('男性' if sex=='M' else '女性')+'｜身長だけの上下限',[sex+'-height-low',sex+'-height-high'],'成人の身長入力−1／＋1。標準から−3.2u／＋2.4u。頭・掌・指・足・横幅と奥行きは固定し、体幹と四肢の長さへ配分する。体格入力は0。','身長の独立軸')
        for key,title,note in [('shoulder','肩・胸郭幅','胸郭幅を成人標準から±0.8u。腕の取付位置は左右各±0.4u連動し、四肢の長さ・太さ・腰幅は固定。女性の胸パーツは胸郭の横幅に連動する。'),('thorax','胸郭奥行き','胸郭の奥行きを±0.5u。前後中心を固定し、女性胸パーツの接合を連動。肩幅・胴幅・腰幅・全高は保持する。'),('hip','腰骨格幅','腰骨格幅は±12％。太腿内側と脚の取付Xが同率で連動し、すね・足を同じ取付列へ移動する。筋肉や肉付きの入力とは分離する。'),('leg','同身長の胴脚配分','脚長側は成人の脚合計＋0.8u、胸郭高−0.32u、胴高−0.48u。胴長側は逆。全高・頭・首・腰の箱高・足は保持し、膝は元の太腿／すね配分で連動する。')]:
            for sex in ['M','F']:self.two(('男性' if sex=='M' else '女性')+'｜'+title,[sex+'-'+key+'-low',sex+'-'+key+'-high'],note,'骨格の独立軸')
        for sex in ['M','F']:self.two(('男性' if sex=='M' else '女性')+'｜筋肉と肉付き、それぞれの下限',[sex+'-muscle-low',sex+'-flesh-low'],'筋肉−1と肉付き−1を別々に与える。細身プリセットはこの2入力を組み合わせるため、1つの「細さ」入力へ統合しない。指定外の骨格・全高を保持したまま接合を検査。','量感の独立軸')
        for sex in ['M','F']:self.two(('男性' if sex=='M' else '女性')+'｜許容域の組み合わせの端',[sex+'-tall-lean',sex+'-short-strong'],'高身長＋細身と、低身長＋がっしり。後者は身長−1・肩幅＋1・腰幅＋1・筋肉＋1・肉付き＋0.25。入力の意味を明記し、接合を隠す追加箱や個別の拡大縮小を使わない。','複合端の比較')
        self.two('男女｜骨格と量感が交わる境界',['M-mixed-edge','F-mixed-edge'],'胸郭奥行き−1・腰骨格幅−0.4・筋肉＋0.75・肉付き＋0.6。筋肉の正値＋肉付きの正値＝1.35の上限。入力値の範囲だけで許可せず、接合・交差・UVも判定する。','複合制約')
        self.core_reverse_age('M');self.core_reverse_age('F')
        age_notes={
          '0p5':'6か月の仰臥代表。図の正面は腹側の上面視、背面は支持面側。成人を等倍縮小せず、頭・体幹・四肢・手足の比率を分ける。数値欄の「全高」は身体軸長。独立した座位測定は対象外で、未検証の座高を埋めない。',
          '3':'歩行幼児代表。乳児と同じ姿勢・比率へまとめず、足底を基準とする支持と体幹／脚の配分を確認する。歩行能力の実装や可動域の採用ではない。',
          '6':'学童入口の代表。頭比率・体幹・脚・掌と指を別々に変える。同年齢の身長差はこの代表へ独立した身長入力を加える。',
          '10':'小学生代表。プレイヤーの既定の開始区分との対応を持つ。6歳と10歳を同じ「子ども」の一律倍率にせず、異なる比率アンカーで設計する。',
          '13':'10歳と16歳の区間を連続補間した中学生見本。独立した新しい形状アンカーは追加せず、この補間点を実物で確認した。中学生を開始区分に追加する決定ではない。',
          '16':'高校生代表。標準全高は男性28.4u・女性27.6u。成人原本との間でも頭・体幹・四肢を項目別に補間し、全身の等倍変換でつながない。',
          '70':'高齢者代表。成人と同じ全高を保持した中立姿勢に、筋肉−0.35・肉付き＋0.15を与えた例。高齢者全員に小型化や猫背を強制する規則ではない。身長・体格の個人差は同じ独立入力で扱う。'}
        for age,title in [('0p5','乳児'),('3','歩行幼児'),('6','学童入口'),('10','小学生'),('13','中学生・補間'),('16','高校生'),('70','高齢者')]:
            self.two('年齢代表｜'+title,['M-age-'+age,'F-age-'+age],age_notes[age],'年齢で変わる比率')
        for sex in ['M','F']:self.two(('男性系' if sex=='M' else '女性系')+'｜同じ10歳の身長差',[sex+'-age-10-low',sex+'-age-10-high'],'同年齢の個人差は年齢アンカーを変更しない。10歳の身長入力端は標準22.4uから±2u。頭・手・足・断面を保持し、体幹と四肢の長さへ配分する。','年齢と個人差の分離')
        self.measurement_page();self.seat_page();self.age_seat_page();self.hands_page();self.atlas_page();self.checker_page();self.edge_uv_page();self.gameplay('M');self.gameplay('F');self.gameplay_edges('M');self.gameplay_edges('F');self.dimensions_table();self.rules_page();self.references_page();self.handoff_page();self.finish()

    def measurement_page(self):
        self.new('測定直立とT姿勢を使い分ける','体幹・床・単位は共通。腕の見せ方を、身体寸法の変更に数えない。','静的測定の姿勢')
        for i,sex in enumerate(['M','F']):
            y=149+i*345;cid=sex+'-standard';m=self.measures[cid]
            self.text(('男性' if sex=='M' else '女性')+'：M10測定直立 / T構造確認',M,y,CONTENT,14,bold=True)
            self.image(self.plate(f'p30-{sex}-measure',[(cid,'front')],cols=1),M,y+35,150)
            self.image(self.plate(f'p30-{sex}-T',[(cid+'-T','front')],cols=1),M+170,y+35,270)
            rows=[['全高',n(m['height_or_recumbent_length_u'])+'u'],['肩高',n(m['shoulder_anchor_y_u'])+'u'],['目線基準',n(m['eye_reference_y_u'])+'u'],['腰上端',n(m['waist_top_y_u'])+'u'],['股下基準',n(m['design_inseam_u'])+'u'],['掌中心R', '/'.join(n(x) for x in m['palm_center_R_xyz_u'])]]
            self.table(['測定値','u / xyz'],rows,M+464,y+35,CONTENT-464,[100,CONTENT-564],8.7)
        self.text('M10：既存の腕下ろし姿勢を、体幹直立・左右対称の静的測定姿勢として明示する。腕の外開きは約10度。T：原本の開き手・水平腕を使い、取付、左右、指の接合を確認する。両姿勢で箱の局所寸法は一致する。',M,884,CONTENT,11)
        self.text('原点は左右中央X=0・前後基準Z=0・裸足床Y=0。正面−Z、上＋Y。空顔の静的目線は参照点であり、顔の造作・表情・視線動作はこの版で追加しない。',M,983,CONTENT,10.4)

    def seat_page(self):
        self.new('座面からの座高を、実物で測る','青灰色の面は座高測定用の支持面。人体モデル・家具製品の部品には含めない。','座高の測定')
        for i,sex in enumerate(['M','F']):
            cid=sex+'-standard';m=self.measures[cid];y=148+i*345
            self.text(('男性' if sex=='M' else '女性')+'：座位寸法治具 / '+cid,M,y,CONTENT,14,bold=True)
            self.image(self.plate(f'p31-{sex}-seat',[(cid+'-seat','side'),(cid+'-seat','oblique')],cols=2),M,y+34,570)
            self.text('座面 Y '+n(m['seat_surface_y_u'])+'u\n座位頭頂 Y '+n(m['seated_head_y_u'])+'u\n\n座高 '+n(m['sitting_height_u'])+'u\n＝'+n(m['sitting_height_u']/16,4)+'m\n\n太腿を水平、下腿を垂直にした静的治具。腕はT配置で接触を分離。',M+590,y+47,CONTENT-590,10)
        self.text('座高＝座位頭頂Y−支持面Y。支持面は水平にした太腿の下面へ合わせる。立位の頭頂から腰下面を引いた値で代用しない。支持面・太腿の厚み・座位頭頂を版付きで引き渡す。',M,887,CONTENT,11)
        self.text('これは01-01の静的寸法を測る姿勢。股・膝の正式な可動域、動作中の接点、椅子へ座る動作の採用は01-02以降で扱う。乳児の独立座高は対象外。',M,987,CONTENT,10.4)

    def age_seat_page(self):
        self.new('年齢で変わる座面と座高','全図は同じ縦30uの画角。年齢ごとに画像を人物の大きさへ合わせて拡大しない。','年齢別の静的測定')
        ids=[sex+'-age-'+str(age) for age in [3,6,10,13,16,70] for sex in ['M','F']]
        y=self.image(self.plate('p32-age-seats',[(cid+'-seat','side') for cid in ids],cols=4,cell_h=360),M,145,CONTENT)
        rows=[]
        for age in [3,6,10,13,16,70]:
            a,b=[self.measures[s+'-age-'+str(age)] for s in ['M','F']]
            rows.append([str(age)+'歳',n(a['seat_surface_y_u']),n(a['sitting_height_u']),n(b['seat_surface_y_u']),n(b['sitting_height_u'])])
        y=self.table(['代表年齢','男性 座面Y u','男性 座高u','女性 座面Y u','女性 座高u'],rows,M,y+23,CONTENT,fs=9.4)
        self.text('値は測定治具の実形状から抽出。成長区間の寸法と個人差を別入力にし、家具側は座高に加えて太腿厚・膝高・足の支持を参照する。乳児は仰臥の身体軸長を主測定とし、独立座高欄は「対象外」とする。',M,y+20,CONTENT,10)

    def hands_page(self):
        self.new('5本指と掌の接合を残す','左右の手をT原本から直接描画。全体像と同じモデルで、手の部品だけを見せた構造図。','掌・指の保持')
        jobs=[sex+'-hand-'+side for sex in ['M','F'] for side in ['R','L']]
        y=self.image(self.plate('p33-hand-details',[(job,view) for view in ['front','oblique'] for job in jobs],cols=4,cell_h=420),M,145,CONTENT)
        models={s:load(ROOT/self.cases[s+'-standard']['models']['T']) for s in ['M','F']}
        rows=[]
        for part,label in [('palm','掌'),('index','人差指'),('middle','中指'),('ring','薬指'),('little','小指'),('thumb','親指')]:
            vals=[]
            for sex in ['M','F']:
                e=next(e for e in models[sex]['elements'] if e['name']=='hand_R_'+part)
                vals.append(' / '.join(n(e['to'][i]-e['from'][i]) for i in range(3)))
            rows.append([label]+vals)
        y=self.table(['部位','男性 局所X/Y/Z u','女性 局所X/Y/Z u'],rows,M,y+26,CONTENT,[150,(CONTENT-150)/2,(CONTENT-150)/2],9.6)
        self.text('掌と各指は独立した箱ID・UUIDを引き継ぐ。左右各5指、全モデル計10指。表は回転前の局所X/Y/Zの箱辺長。各指の長い辺はXであり、回転後の全身軸とは区別する。親指の支点と開き方、手首・指根の接続を保持し、年齢では手全体を連動する。',M,y+22,CONTENT,10)
        self.image(self.plate('p33-hand-context',[(s+'-standard-T','front') for s in ['M','F']],cols=2,cell_h=280),M,y+103,470)

    def atlas_page(self):
        layout=self.data['atlas-layout'];self.new('整数UVと、空の8×8顔枠','余白と必要面積を先に満たす。全モデルの同じ面IDを共通の予約位置へ配置する。','UV契約')
        paths=[ROOT/'textures/M-standard-plain.png',ROOT/'textures/F-short-strong-lines.png']
        scale=6;tw,th=layout['width']*scale,layout['height']*scale
        atlas=Image.new('RGB',(tw*2+64,th+65),'#edf2f3');d=ImageDraw.Draw(atlas)
        mappings=[]
        for i,p in enumerate(paths):
            img=Image.open(p).convert('RGBA').resize((tw,th),Image.Resampling.NEAREST);x=16+i*(tw+32)
            atlas.paste(img,(x,45),img);d.rectangle((x-1,44,x+tw,45+th),outline='#8ca4a8',width=2)
            d.text((x,10),p.stem,font=ImageFont.truetype(JP_REG,18,index=0),fill='#29414a')
            mappings.append({'texture':str(p.relative_to(ROOT)),'sha256':sha(p),'integer_scale':scale})
        path=self.fig_dir/'p34-atlases.png';atlas.save(path)
        self.figures.append({'path':str(path.relative_to(ROOT)),'sha256':sha(path),'texture_sources':mappings})
        self.image((path,atlas.width,atlas.height),M,145,478)
        self.text(f"アトラス {layout['width']}×{layout['height']}px\n画像端1px以上\n面同士1px以上の空き\n全UVは整数\nUVの重複・外参照0\n\n各面の画素数は形状寸法に応じて整数割当。箱の寸法を画素へ丸めない。\n\n顔正面は全ケース8×8pxの空枠。",M+502,157,CONTENT-502,11)
        src=Image.open(paths[0]).convert('RGB');u,v=layout['slots']['head.north']['xy'];crop=src.crop((u,v,u+8,v+8)).resize((160,160),Image.Resampling.NEAREST)
        dc=ImageDraw.Draw(crop)
        for k in range(9):dc.line((k*20,0,k*20,160),fill='#577a83');dc.line((0,k*20,160,k*20),fill='#577a83')
        fp=self.fig_dir/'p34-face-8x8.png';crop.save(fp)
        self.figures.append({'path':str(fp.relative_to(ROOT)),'sha256':sha(fp),'source_texture':str(paths[0].relative_to(ROOT)),'crop_px':[u,v,8,8],'annotation':'8x8 grid lines over actual empty face texels; no face features'})
        self.image((fp,160,160),M+514,514,150)
        self.text('図の格子線は検査用の注記。\n原本に目・眉・口を描かない。',M+502,679,CONTENT-502,9.5)
        self.image(self.plate('p34-checker-context',[('F-standard-checker','oblique')],cols=1,cell_h=360),M+500,745,CONTENT-500)
        self.text('小さな指・首にも最小1pxを割り当て、物理寸法とu/pxを面台帳へ記録する。顔だけ8×8を優先するため、全身一律1u＝1pxとはしない。64×64固定を避け、48×144pxを必要面積と余白から選定した。',M,1010,CONTENT,10)

    def checker_page(self):
        self.new('標準男女｜チェックと1px線でUVを確認','形状は無地版と同一。左がチェック、右が面の端を示す1px線。','UVの実物確認')
        items=[(s+'-standard-'+variant,'front') for s in ['M','F'] for variant in ['checker','lines']]
        y=self.image(self.plate('p35-standard-uv',items,cols=2),M,145,CONTENT)
        uv=load(ROOT/'proof/uv-audit.json')
        self.text(f"UV数値検査 PASS：{uv['model_files']}編集ファイル、{uv['face_checks']}面検査、エラー{len(uv['errors'])}。男性162面・女性174面。姿勢や表示違いを別の体格数に数えない。",M,y+22,CONTENT,10.7)
        self.text('面別UVの切断箇所ではチェックの位相が一致しない場合がある。形状やUVの重複を隠す連続塗装は行わず、面IDと向き、物理寸法、整数の割当、余白を台帳で照合する。',M,y+90,CONTENT,10.2)

    def edge_uv_page(self):
        self.new('限界と乳児｜小面・大面のUVを確認','同じ共通アトラス内で、寸法だけが変わる。原本の形状へ塗りで輪郭を付け足さない。','UVの端点確認')
        ids=['M-tall-lean','F-short-strong','F-age-0p5']
        items=[(cid+'-'+variant,'oblique') for cid in ids for variant in ['checker','lines']]
        y=self.image(self.plate('p36-edge-uv',items,cols=2),M,145,594)
        self.text('高身長＋細身\n細い面の最小画素と\n伸長した長辺を確認。\n\n低身長＋がっしり\n張り出した四肢・胸郭の\n予約枠内収まりを確認。\n\n乳児\nT構造確認用の原本。\n自立能力を示す姿勢では\nない。一次見本は仰臥。\n\n全ケース：\n顔8×8保持\n整数UV\n画像外参照0\nUV面重複0\n最低1px余白',M+615,167,CONTENT-615,10)
        self.text('画素数の切替境界でも形状は連続。サイズを整数化する対象はUVの割当だけ。身体寸法、接点、左右の配置をアトラス都合で丸めない。',M,y+18,CONTENT,10)

    def gameplay(self,sex):
        label='男性' if sex=='M' else '女性';self.new(label+'｜プレイ距離でも体格を比較する','水平画角70度、960×540px。カメラ高1.6m、共通注視点1m。各フレームをそのまま縮小掲載。','プレイ距離')
        ids=[sex+'-'+k for k in ['standard','lean','muscle-high','flesh-high']]
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-play4',[(cid+'-play','play4') for cid in ids],cols=2,cell_h=270),M,145,CONTENT)
        self.text('上：全ケース4m。下：標準の2m / 8m。人物ごとにズームしない。',M,y+19,CONTENT,11,bold=True)
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-play2-8',[(sex+'-standard-play',v) for v in ['play2','play8']],cols=2,cell_h=270),M,y+46,CONTENT)
        crop=self.renders[sex+'-standard-play']['views']['play2']['clipped_vertex_count']
        self.text(f'2mは固定画角のため身体の一部が画面外になる（この標準で画面外頂点{crop}）。これは再現したカメラ条件の結果。4m・8mでは全身を収めた比較を確認する。実装済みMOD映像ではなく、同じモデルを指定した観察条件で描画した距離検査図。',M,y+21,CONTENT,10.5)

    def gameplay_edges(self,sex):
        self.new(('男性' if sex=='M' else '女性')+'｜複合端と年齢の見え方','全フレームで同じ画角・観察者高・照明。2mの画面外領域も切り取り直さない。','プレイ距離の端')
        ids=[sex+'-tall-lean',sex+'-short-strong']
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-mixdist',[(cid+'-play',v) for cid in ids for v in ['play2','play4','play8']],cols=3,cell_h=270),M,145,CONTENT)
        self.text('10歳 / 16歳 / 70歳：同じ4mのフレーム',M,y+22,CONTENT,13,bold=True)
        ages=[sex+'-age-'+str(a) for a in [10,16,70]]
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-agedist',[(cid+'-play','play4') for cid in ages],cols=3,cell_h=270),M,y+52,CONTENT)
        rows=[]
        for cid in ids+ages:
            v=self.renders[cid+'-play']['views']['play4'];bb=v['projected_bbox_px']
            rows.append([cid,n(self.measures[cid]['height_or_recumbent_length_u']),n(bb[3]-bb[1],1),str(v['clipped_vertex_count'])])
        y=self.table(['ケース','全高u','4mの投影高px','4m画面外頂点'],rows,M,y+25,CONTENT,[280,130,170,CONTENT-580],9.4)
        self.text('遠景で小さくなること自体を補正しない。輪郭は距離で読む情報量が減るため、近接の四方向図と同じケースIDで照合する。手指・小面の詳細判定は33・35・36頁の寄りと面台帳を用いる。',M,y+22,CONTENT,10.2)

    def rules_page(self):
        self.new('独立入力と合成後の禁止条件','各入力は−1／0／＋1を基準に連続値。範囲外を黙って補正せず、成立条件を判定する。','変形ルール')
        rows=[['身長','成人 −3.2 / 0 / ＋2.4u','頭・手・足・断面を保持。体幹と四肢を部位別伸縮。'],['肩・胸郭幅','胸郭幅 −0.8 / 0 / ＋0.8u','肩取付Xは片側±0.4u連動。腰と四肢の太さは保持。'],['胸郭奥行き','−0.5 / 0 / ＋0.5u','前後中心固定。女性胸パーツを接合へ平行移動。'],['腰骨格幅','0.88 / 1 / 1.12倍','腰、太腿内側、脚取付Xを連動。肉付きと分ける。'],['胴脚配分','脚合計 −0.8 / 0 / ＋0.8u','全高固定。胸郭高は逆に0.4倍、胴高は逆に0.6倍。'],['筋肉','独立入力 −1 / 0 / ＋1','胸郭・上腕・前腕・太腿・すねの張り。手足と骨格は保持。'],['肉付き','独立入力 −1 / 0 / ＋1','胴・腰、四肢・胸郭の断面量感。骨格取付を保持。']]
        y=self.table(['入力軸','成人の基準・端','変更と保持'],rows,M,145,CONTENT,[132,207,CONTENT-339],9.5)
        self.text('合成後の判定',M,y+24,CONTENT,14,bold=True)
        rules=[['筋肉・肉付き','max(筋肉,0)＋max(肉付き,0) ≤ 1.35。'],['寸法と接合','正の箱寸法、床、左右、指定接点の接触を維持。許容されない新規の非隣接交差は不合格。'],['女性胸部の既存取付','胸パーツ対胴のSAT重なり上限0.95u。同側上腕との上限1.25u。左右の胸同士などへ例外を拡張しない。'],['範囲外入力','数値域・合成条件・幾何条件を満たさない入力は拒否。勝手なクランプ、姿勢変更、追加箱で成立扱いにしない。'],['年齢と個人差','各年齢の設計アンカーを項目別に線形補間。その上へ独立入力を加える。児童の筋肉変位は年齢係数で制限。']]
        y=self.table(['条件','判定規則'],rules,M,y+51,CONTENT,[160,CONTENT-160],9.4)
        self.text('SAT値は正規化された分離軸への投影重なりで、物理的な侵入距離や重心ではない。検査合格は保存した代表・端点と記録した補間検査の範囲。連続入力の全域、可動、実機の合格へ拡張しない。',M,y+18,CONTENT,9.8)
        self.image(self.plate('p42-boundary-mini',[('M-mixed-edge','front'),('F-mixed-edge','front')],cols=2,cell_h=260,cell_w=240),M,y+89,380)

    def references_page(self):
        self.new('参考の実測値と、LifeRPの設計値を分ける','実測値は比率・年齢差の根拠資料。現在の標準モデルを平均身長へ置き換える入力には使わない。','出典と設計判断')
        refs=self.data['reference-values']; school={(r['sex'],r['age']):r for r in refs['school_2025']}; seated={(r['sex'],r['age']):r for r in refs['school_2015']}
        rows=[]
        for age in [6,10,13,16]:
            rows.append([str(age)+'歳',n(self.measures[f'M-age-{age}']['height_or_recumbent_length_u']*6.25),n(self.measures[f'F-age-{age}']['height_or_recumbent_length_u']*6.25),str(school['M',age]['height_mean_cm'])+' / '+str(school['F',age]['height_mean_cm']),str(seated['M',age]['sitting_height_mean_cm'])+' / '+str(seated['F',age]['sitting_height_mean_cm'])])
        y=self.table(['年齢','設計 M cm','設計 F cm','実測平均身長 M/F cm [S1]','実測平均座高 M/F cm [S2]'],rows,M,145,CONTENT,[72,110,110,230,CONTENT-522],9.1)
        self.text('S1は2025年度、S2は2015年度の別集団。平均同士の比と個人ごとの比率分布を混同しない。標準偏差・百分位はゲームの許容上限や下限ではない。',M,y+18,CONTENT,10)
        y+=89
        ar=[]
        for r in refs['aist_1991_1992']:
            ar.append([('男性' if r['sex']=='M' else '女性')+' '+('18〜29歳' if r['group'].startswith('18') else '60歳以上'),n(r['height_mean_mm']/10),n(r['sitting_height_mean_mm']/10),str(r['height_n'])+' / '+str(r['sitting_height_n'])])
        y=self.table(['AIST 1991-92 の参考標本 [S3]','平均身長cm','平均座高cm','人数 身長/座高'],ar,M,y,CONTENT,[280,150,150,CONTENT-580],9.3)
        self.text('世代の異なる標本平均差を、同じ人物の加齢による縮小率として使わない。LifeRPの成人原本は男性185cm・女性177.5cmを保持する。乳児参考[S4]は6〜7か月未満の平滑化中央値：男67.6cm・女66.3cm。設計0.5歳は67.5cm・66.25cm。',M,y+18,CONTENT,10)
        source_labels=[('S1','文部科学省 2025年度 学校保健統計・調査結果のポイント',refs['sources'][1]['url']),('S2','e-Stat 2015年度 学校保健統計 全国表1',refs['sources'][0]['url']),('S3','産業技術総合研究所 AIST人体寸法データベース1991-92',refs['sources'][2]['url']),('S4','こども家庭庁 2023年 乳幼児身体発育調査',refs['sources'][3]['url'])]
        y+=125
        for key,label,url in source_labels:
            end=self.text('['+key+'] '+label,M,y,CONTENT,10,color=ACCENT)
            self.page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(M,y,W-M,end),'uri':url});y=end+9
        self.text('詳細の表位置・取得日・実測値・出典URLは data/reference-values.json。年齢アンカーとその補間式は data/age-anchors.json に別保存。',M,y+7,CONTENT,9.7)
        y+=65
        self.image(self.plate('p43-source-compare',[(c,'front') for c in ['M-age-6','M-age-10','M-age-16','M-standard','F-standard','F-age-70']],cols=6,cell_h=320),M,y,CONTENT)

    def handoff_page(self):
        self.new('同じ版で再現し、後工程へ渡す','技術的な検査結果と、ユーザーによる正式採否を別の状態として保存する。','判定と原本')
        y=self.image(self.plate('p44-handoff',[(c,'oblique') for c in ['M-standard','F-standard','M-age-10','F-age-70']],cols=4,cell_h=360),M,145,620)
        rows=[['1 成人基準','指定4原本のハッシュ・原本保持・全箱寸法。現行標準形状から派生。'],['2 年齢','乳児・歩行幼児・6/10/16/70歳代表、13歳補間。同年齢差を分離。'],['3 身長と骨格','独立入力、上下限、連動、全高・目線・腰・股下・座高を版付きで保存。'],['4 量感と複合','筋肉／肉付きを分離し、成人4タイプと単独・複合の端で確認。'],['5 接合とUV','静止の接続、5指、顔8×8、整数UV、余白、面の重複・外参照を検査。'],['6 代表と境界','56ケース全四方向、距離図、静的治具、独立幾何検査168姿勢ファイル。'],['7 再現資料','編集原本・寸法CSV/JSON・変形規則・判定・比較図・PDFをBODY-R1へ統一。']]
        y=self.table(['01-01の判定項目','保存した根拠 / 技術検査PASS'],rows,M,y+22,CONTENT,[140,CONTENT-140],9.2)
        self.text('入力保存点：1475ccd6198ae43c02f816faca284fc6b1ed46e9',M,y+18,CONTENT,9.7,bold=True)
        y+=50
        source_rows=[]
        for r in self.data['source-register']['files']:
            source_rows.append([('男性 v16' if r['sex']=='M' else '女性 v17')+' / '+r['pose'],r['sha256'][:20]+'…'+r['sha256'][-12:],'保持'])
        y=self.table(['指定入力','SHA-256（全値はsource-register.json）','原本'],source_rows,M,y,CONTENT,[260,CONTENT-330,70],8.5)
        self.text('正式採否：レビュー待ち。01-02の関節・可動域、肌・表情・髪・服、MOD実装の合格を含めない。GitHub固定版の再取得・PDF全頁検版の記録は同じ版の刊行記録へ追記する。',M,y+18,CONTENT,9.7)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--renders',type=Path,required=True)
    args=ap.parse_args();Review(args).build()
