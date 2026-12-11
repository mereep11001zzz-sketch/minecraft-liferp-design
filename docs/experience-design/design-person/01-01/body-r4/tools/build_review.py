#!/usr/bin/env python3
"""Compose the BODY-R4 design review from saved models, data and faithful renders.

The old 15-candidate inventory and its PDF are not geometry inputs.
Preserved R3 body models and the frozen standards supply this selective revision.
PDF is built only when independent audits pass, or finite posture rejections are
explicit with zero unexpected failures, and every used render matches its model. Geometry is never modified here.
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
BASE=ROOT.parent/'body-r1'
PRIOR=ROOT.parent/'body-r3'
REPO=next(p for p in ROOT.parents if (p/'.git').exists())
W,H=841.889764,1190.551181
M=42; CONTENT=W-2*M
INK=(.10,.18,.22); MUTED=(.34,.41,.45); ACCENT=(.08,.43,.39)
PALE=(.94,.965,.967); LINE=(.78,.84,.85)
JP_REG='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
JP_BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
VIEW_LABELS={'front':'正面','side':'真横','back':'背面','oblique':'斜め','play2':'2 m','play4':'4 m','play8':'8 m','play4side':'4 m 真横','section':'断面'}
AXIS_LABELS={'height':'身長','shoulder':'旧・肩胸郭連動','thorax':'旧・胸郭奥行き','hip':'旧・骨盤幅','leg_ratio':'旧・胴脚配分','muscle':'筋肉','flesh':'体脂肪','bust':'バスト量','belly':'下腹前出','belly_forward':'下腹前出','bust_fit':'胸の取り付け','bust_tilt':'胸の傾き','shoulder_span':'肩取付幅','rib_width':'胸郭幅','rib_depth':'胸郭奥行き','pelvis_width':'骨盤幅','torso_leg':'胴脚配分'}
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

class ReviewBase:
    def __init__(self,args):
        self.args=args
        self.data={p.stem:load(p) for p in (BASE/'data').glob('*.json')}
        self.original_ids={r['id'] for r in self.data['cases']['cases']}
        for row in self.data['cases']['cases']:
            row['models']={k:'../body-r1/'+v for k,v in row['models'].items()}
        for p in (PRIOR/'data').glob('*.json'):
            self.data[p.stem]=load(p)
        # R4 manifests resolve paths relative to this edition. Earlier editions remain inputs.
        for p in (ROOT/'data').glob('*.json'):
            self.data[p.stem]=load(p)
        if self.data.get('posture-rechecks'):
            combined={r['id']:r for r in self.data['postures']['poses']}
            combined.update({r['id']:r for r in self.data['posture-rechecks']['poses']})
            self.data['postures']={**self.data['postures'],'poses':list(combined.values())}
        self.audit_paths={'revision-geometry-audit.json':ROOT/'proof/revision-geometry-audit.json',
                          'inherited-posture-audit.json':PRIOR/'proof/posture-audit.json',
                          'posture-recheck-audit.json':ROOT/'proof/posture-recheck-audit.json'}
        self.audit_files=list(self.audit_paths)
        self.audits={name:load(path) for name,path in self.audit_paths.items() if path.exists()}
        if not getattr(args,'draft',False):
            for name in self.audit_files:
                assert name in self.audits, f'{name} required before publication'
                status=self.audits[name]['status']
                if status=='PASS_WITH_DOCUMENTED_REJECTIONS':
                    unexpected=self.audits[name].get('unexpected_failures',self.audits[name].get('unexpected_failure_count',None))
                    assert unexpected==[] or unexpected==0,(name,'unexpected failures must be explicit and zero')
                    rejected=self.audits[name].get('expected_rejections',self.audits[name].get('expected_rejected_ids',[]))
                    assert rejected,(name,'documented rejections must be explicit')
                else:assert status=='PASS', name
        self.audit=self.audits.get('revision-geometry-audit.json',{})
        self.current_ids={r['id'] for r in self.data['cases']['cases']}
        self.cases={r['id']:r for r in self.data['cases']['cases']}
        self.cases.update({r['id']:r for r in self.data.get('comparison-cases',{}).get('cases',[])})
        self.job_to_case={r['id']:r.get('case_id') for r in self.data.get('render-jobs',{}).get('jobs',[]) if r.get('case_id')}
        self.measures={r['case_id']:r for r in self.data['measurements']['values']}
        self.params={r['id']:r for r in self.data['case-parameters']['cases']}
        self.deltas={r['case_id']:r['changes'] for r in self.data['geometry-deltas']['cases'] if r['pose']=='measurement'}
        self.plan=self.data.get('review-plan',{})
        self.render_dir=args.renders.resolve(); self.render_manifest=load(self.render_dir/'render-manifest.json')
        self.renders={r['id']:r for r in self.render_manifest['models']}
        self.fig_dir=ROOT/'figures'; self.fig_dir.mkdir(exist_ok=True)
        (ROOT/'proof').mkdir(exist_ok=True)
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
        self.text('LIFERP  /  01-01  /  BODY-R4',M+48,26,440,9,bold=True,color=MUTED)
        self.text(section,W-M-140,26,140,9,bold=True,color=ACCENT)
        title_fs=23.
        while self.fonts['JPB'].text_length(title,fontsize=title_fs)>CONTENT and title_fs>17:title_fs-=.5
        assert self.fonts['JPB'].text_length(title,fontsize=title_fs)<=CONTENT,('title too long',title)
        self.text(title,M,57,CONTENT,title_fs,bold=True)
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
        current_id=self.job_to_case.get(job,job.removeprefix('detail-').removeprefix('bustdetail-'))
        if job.startswith('posture-') and job not in self.current.setdefault('posture_ids',[]):
            self.current['posture_ids'].append(job)
        if current_id in self.cases:
            self.coverage[current_id].add(view)
            if current_id not in self.current['case_ids']:self.current['case_ids'].append(current_id)
        return row,rec,png

    def plate(self,name,items,cols=4,cell_h=540,cell_w=None,labels=True,label_overrides=None):
        inspected=[(job,view,*self.view(job,view)) for job,view in items]
        if cell_w is None:cell_w=max(round(rec['width']/rec['height']*cell_h) for _,_,_,rec,_ in inspected)
        lh=42 if labels else 0; gap=12; cell_total=cell_h+lh
        rows=math.ceil(len(items)/cols); im=Image.new('RGB',(cols*cell_w+(cols-1)*gap,rows*cell_total+(rows-1)*16),'#f3f6f7'); d=ImageDraw.Draw(im)
        mappings=[]
        for i,(job,view,row,rec,png) in enumerate(inspected):
            x=(i%cols)*(cell_w+gap);y=(i//cols)*(cell_total+16)
            src=Image.open(png).convert('RGBA'); src=self.annotate_posture(src,job,view,rec); annotated_size=[src.width,src.height]; scale=cell_h/src.height
            tw,th=round(src.width*scale),cell_h
            assert tw<=cell_w+1,(job,tw,cell_w)
            src=src.resize((tw,th),Image.Resampling.LANCZOS);xx=x+(cell_w-tw)//2
            if rec['projection']=='orthographic' and abs(rec['direction'][1])<1e-8 and 'age-0p5' not in job:
                floor=y+lh+rec['floor_origin_px'][1]*scale
                if y+lh<=floor<=y+lh+cell_h:d.line((x,floor,x+cell_w,floor),fill='#889da2',width=2)
            im.paste(src,(xx,y+lh),src)
            if labels:
                text=(label_overrides or {}).get(job,self.short_label(job))+' / '+VIEW_LABELS.get(view,view)
                label_font=self.pilfont;label_size=22
                while d.textlength(text,font=label_font)>cell_w-14 and label_size>8:
                    label_size-=1;label_font=ImageFont.truetype(JP_REG,label_size,index=0)
                assert d.textlength(text,font=label_font)<=cell_w-14,(job,view,'label overflow')
                d.text((x+7,y+1),text,font=label_font,fill='#29414a')
                idfont=ImageFont.truetype(JP_REG,12,index=0)
                d.text((x+7,y+27),job,font=idfont,fill='#60767d')
            mappings.append({'job':job,'view':view,'raw_png':rec['image'],'raw_png_sha256':rec['image_sha256'],
              'model_path':row['model_path'],'model_sha256':row['source_sha256'],'source_px':[rec['width'],rec['height']],'annotated_canvas_px':annotated_size,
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
        return ('全軸0' if not p else ' / '.join(AXIS_LABELS.get(k,k)+signed(v) for k,v in p.items()))+f"  ·  {n(c['age'])}歳"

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

    def short_label(self,job):
        raw=job.removeprefix('before-').removeprefix('detail-')
        for suffix in ('-play','-T','-seat','-checker','-lines'):
            if raw.endswith(suffix):raw=raw[:-len(suffix)]
        if raw in self.cases:
            c=self.cases[raw];label=('男 ' if c['sex']=='M' else '女 ')+c['label'].replace('肉付き','体脂肪')
        elif raw.startswith('posture-'):
            parts=raw.split('-');label=('男 ' if parts[1]=='M' else '女 ')+{'natural':'自然立ち','upright':'背筋を伸ばす','forward':'少し前かがみ'}.get(parts[-1],parts[-1])
        elif raw.startswith(('rejected-','diagnostic-')):label=('男性' if raw.split('-')[1]=='M' else '女性')+' 不許容の比較例'
        elif 'hand' in raw:label=('男性' if raw[0]=='M' else '女性')+'の手 '+('右' if raw.endswith('R') else '左')
        else:label=raw
        return ('修正前 ' if job.startswith('before-') else '')+label

    def state_note(self,cid):
        c=self.cases[cid];p=c.get('parameters',{});age=c['age'];key=cid.split('-',1)[1]
        if key=='standard':return '状態：成人の標準。\n変更：今回の形状変更なし。\n固定：男性v16・女性v17原本。\n注目：胴は腰より幅・奥行きとも細い。'
        if key.startswith('age-'):
            if age<3:return '状態：6か月の仰臥代表。\n変更：年齢に応じた各部の比率。\n固定：同じ単位・表示縮尺。\n注目：頭と体幹・手足の配分。独立座高は対象外。'
            if 'low' in key or 'high' in key:return '状態：同じ10歳の身長端。\n変更：身長だけ。\n固定：頭・手・足・断面と直立姿勢。\n注目：体幹と脚の長さの配分。'
            if age==70:return '状態：70歳の代表的な体格例。\n変更：筋肉−0.35・体脂肪＋0.15。\n固定：成人の全高・頭・四肢長・姿勢。\n注目：四肢の張りと胴・腰の厚み。一律に小型化しない。'
            return f'状態：{n(age)}歳の年齢代表。\n変更：頭・体幹・四肢の比率。\n固定：単位・縮尺・測定姿勢。\n注目：頭身と脚、掌の大きさ。年齢で立ち方は決めない。'
        if key.startswith('height'):return '状態：成人の身長端。\n変更：体幹と腕・脚の長さ。\n固定：頭・掌・足・横幅・奥行き。\n注目：頭頂と膝、腰の高さ。'
        if key.startswith('shoulder'):return '状態：BODY-R3の連動入力を保存した例。\n変更：今回の形状変更なし。\n固定：保存済み原本の寸法・座標。\n注目：新しい独立骨格比較との差。'
        if key.startswith('thorax'):return '状態：胸郭の厚みの端。\n変更：胸郭奥行き。\n固定：身長・肩幅・量感・姿勢。\n注目：真横の厚み。女性は背面の突き抜けも確認。'
        if key.startswith('hip'):return '状態：腰骨格幅の端。\n変更：腰と脚の取付幅。\n固定：身長・量感・測定姿勢。\n注目：腰から膝、足の支持。'
        if key.startswith('leg'):return '状態：同身長で胴脚配分を変更。\n変更：体幹と脚の長さ配分。\n固定：全高・頭・手足・断面。\n注目：腰と膝、脚の長さ。'
        m=p.get('muscle',0);f=p.get('flesh',0)
        state=('筋肉が多い' if m>0 else '筋肉が少ない' if m<0 else '筋肉は基準')+'・'+('体脂肪が多い' if f>0 else '体脂肪が少ない' if f<0 else '体脂肪は基準')
        fixed='身長・骨格・測定姿勢' if not any(k in p for k in ('height','hip','thorax','shoulder','leg_ratio')) else '指定外の入力・測定姿勢'
        return f'状態：{state}。\n変更：図上の入力値。\n固定：{fixed}。\n注目：肩・上腕・太腿の張り、下腹・脇腹・腰の厚み。'

    def summary_side(self,cid,x,y,w):
        m=self.measures[cid]
        y=self.text(self.state_note(cid),x,y,w,8.9,leading=1.38)
        y=self.text(('身体軸長 ' if m['age_years']<3 else '全高 ')+n(m['height_or_recumbent_length_u'])+'u\n頭 '+n(m['head_u'])+'u / '+n(m['head_count'],2)+'頭身',x,y+9,w,8.5)
        self.text('全箱の寸法・座標差は\n寸法台帳と差分JSONに併記。',x,y+9,w,8.1,color=MUTED)

    def two(self,title,ids,note,section='四方向比較'):
        self.new(title,'同じ縮尺・照明・床基準。原本からの差分を図の横に記載。正式採否はレビュー待ち。',section)
        for i,cid in enumerate(ids):
            y=147+i*330;c=self.cases[cid]
            self.text(('男性 ' if c['sex']=='M' else '女性 ')+c['label'].replace('肉付き','体脂肪')+'  /  '+cid,M,y,CONTENT,14,bold=True)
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
        self.new(('男性' if sex=='M' else '女性')+'｜同じ身長で、量感を読み分ける','標準・細身・筋肉の張り・体脂肪。骨格入力と身長入力は全ケース0。','成人の体格差')
        self.image(self.plate(f'p{len(self.doc):02d}-{sex}-body',[(cid,v) for v in ['front','side'] for cid in ids],cols=4),M,142,CONTENT)
        rows=[]
        for field,label in [('height_or_recumbent_length_u','全高'),('chest_depth_u','胸郭奥行き'),('abdomen_width_u','胴幅'),('abdomen_depth_u','胴奥行き'),('thigh_width_u','太腿幅'),('thigh_depth_u','太腿奥行き')]:
            base=self.measures[ids[0]][field]
            rows.append([label]+[n(self.measures[c][field])+' ('+signed(self.measures[c][field]-base)+')' for c in ids])
        y=self.table(['寸法 u（標準との差）','標準','細身','筋肉','体脂肪'],rows,M,770,CONTENT,[170]+[(CONTENT-170)/4]*4,9.2)
        self.text('細身＝筋肉−0.7・体脂肪−1。筋肉は上腕・前腕・脚・胸郭の張り、体脂肪は胴・腰にも量を加える。各入力を独立に保存する。背面・斜めは『背面の量感と年齢の全体差』で照合。',M,y+19,CONTENT,9.8)

    def core_reverse_age(self,sex):
        ids=[sex+'-'+k for k in ['lean','muscle-high','flesh-high']]
        self.new(('男性' if sex=='M' else '女性')+'｜背面の量感と年齢の全体差','上段は同身長3体の背面・斜め。下段は年齢代表を同じ縮尺で並べる。','体格・年齢の読み取り')
        end=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-reverse',[(cid,v) for v in ['back','oblique'] for cid in ids],cols=3),M,145,600)
        self.text('上段も全高を固定。\n骨格や腕長を変えて\n量感の差を作らない。\n\n各ケースの変更箱・\n座標差はデータ台帳\nと前の量感比較を参照。',M+618,160,CONTENT-618,9.7)
        ages=[sex+'-age-'+str(a) for a in [6,10,13,16]]+[sex+'-standard',sex+'-age-70']
        self.text('年齢代表：6 / 10 / 13 / 16 / 25 / 70歳',M,end+22,CONTENT,13,bold=True)
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-ages',[(cid,'front') for cid in ages],cols=6),M,end+48,CONTENT)
        self.text('年齢図は頭・胴・脚・手足の配分を別々に変形。70歳の標準身長は成人から一律に縮めず、筋肉−0.35・体脂肪＋0.15の中立姿勢例を示す。',M,y+14,CONTENT,9.7)

    def dimensions_table(self):
        self.new('後工程へ渡す静的寸法','いずれもモデルから再測定した設計値。人口統計の平均や、動作中の可動範囲ではない。','寸法契約')
        fields=[('height_or_recumbent_length_u','全高','裸足底Y=0から頭頂'),('shoulder_anchor_y_u','肩高','左右上腕の取付基準点Y'),('shoulder_anchor_span_u','肩取付幅','左右取付基準点のX差'),('eye_reference_y_u','目線基準','空顔8×8の指定格子位置'),('waist_top_y_u','腰高','腰箱の上端Y'),('hip_anchor_y_u','股取付高','太腿の静止取付基準点Y'),('design_inseam_u','股下基準','腰下面中央から床の設計距離'),('sitting_height_u','座高','座面から座位の頭頂まで'),('finger_lowest_y_u','指先下端','M10姿勢の全指の最小Y'),('body_outer_width_u','全身外幅','測定姿勢の全頂点X外寸'),('body_outer_depth_u','全身奥行き','測定姿勢の全頂点Z外寸'),('feet_outer_width_u','両足外幅','足箱の左右外寸'),('foot_depth_u','片足奥行き','足箱の前後外寸')]
        rows=[[label,desc,n(self.measures['M-standard'][f]),n(self.measures['F-standard'][f])] for f,label,desc in fields]
        y=self.table(['測定項目','定義','男性 u','女性 u'],rows,M,145,CONTENT,[144,CONTENT-324,90,90],10)
        self.text('1u＝0.0625m。測定直立M10は体幹直立・既存の約10度外開き腕。T姿勢は構造確認用。股下は本モデルの静的設計基準で、人の医療・衣料測定と同一視しない。乳児は仰臥の身体軸長が主で、独立座高は対象外。',M,y+19,CONTENT,10)
        self.image(self.plate('p41-standard-measure-small',[(c,v) for c in ['M-standard','F-standard'] for v in ['front','side']],cols=4,cell_h=360),M,y+90,440)

    def finish(self):
        assert len(self.doc)>=76,len(self.doc)
        for p,meta in zip(self.doc,self.pages):
            p.draw_line((M,H-44),(W-M,H-44),color=LINE,width=.6)
            status=meta.get('footer_status','数値検査PASS・正式採否待ち')
            p.insert_text((M,H-28),'BODY-R4  /  '+status+'  /  2026-12-11',fontname='JP',fontsize=8,color=MUTED)
            p.insert_text((W-M-64,H-28),f"{meta['page']:02d} / {len(self.doc)}",fontname='JPB',fontsize=9,color=ACCENT)
        # Ensure all 56 saved comparison cases have all four actual views included.
        missing={cid:sorted(set(['front','side','back','oblique'])-self.coverage[cid]) for cid in self.original_ids if set(['front','side','back','oblique'])-self.coverage[cid]}
        assert not missing,missing
        assert self.current_ids<=set(self.coverage), 'A current body case has no figure'
        expected_new={cid for g in self.data.get('comparison-plan',{}).get('groups',[]) for cid in g.get('case_ids',[])}
        assert expected_new<=set(self.coverage), 'A requested comparison case has no figure'
        self.doc.set_metadata({'title':'LifeRP 01-01 素体と体格差 BODY-R4','author':'LifeRP design review','subject':'Current-source-derived bodies, deformation rules and static dimensional handoff','keywords':'P01-01-BODY-R4, B-M2 v16, B-F2 v17, technical review pending formal adoption'})
        pdf=ROOT/'review.pdf';self.doc.save(pdf,garbage=4,deflate=True);self.doc.close()
        reopened=fitz.open(pdf);issues=[]
        for p,meta in zip(reopened,self.pages):
            if not p.get_images():issues.append({'page':p.number+1,'issue':'no model figure'})
            if meta['title'] not in p.get_text():issues.append({'page':p.number+1,'issue':'title text extraction mismatch'})
        assert not issues,issues
        savej(ROOT/'page-map.json',{'version':'P01-01-BODY-R4','pages':self.pages,'case_four_view_coverage':{k:sorted(v) for k,v in self.coverage.items()}})
        savej(ROOT/'proof/pdf-figure-manifest.json',{'version':'P01-01-BODY-R4','figures':self.figures,'raw_render_location':'intermediate render directory; reproducible with data/render-jobs.json and ../body-r1/tools/render_models.py; composed figures are the published files','raw_manifest_sha256':sha(self.render_dir/'render-manifest.json')})
        shutil.copy2(self.render_dir/'render-manifest.json',ROOT/'proof/pdf-render-manifest.json')
        savej(ROOT/'proof/pdf-generation.json',{'version':'P01-01-BODY-R4','draft_build':bool(getattr(self.args,'draft',False)),'pdf':'review.pdf','sha256':sha(pdf),'pages':len(reopened),'figure_files':len(self.figures),'used_raw_views':len(set(self.used_views)),'cases_with_figures':len(self.coverage),'cases_with_all_four_views':sum(set(['front','side','back','oblique'])<=vs for vs in self.coverage.values()),'all_input_models_hash_matched':True,'all_used_raw_images_hash_matched':True,'geometry_audit_sha256':sha(ROOT/'proof/revision-geometry-audit.json') if (ROOT/'proof/revision-geometry-audit.json').exists() else None,'audit_hashes':{name:sha(path) for name,path in self.audit_paths.items() if path.exists()},'source_commit':self.data['source-register']['base_commit'],'revision_base_commit':'3243e748b5841a7398bc098b8dfbe4aeea86a3f8','font_strategy':'Noto Sans CJK JP, each original weight independently subset with retain_gids=True, embedded; extracted text checked; visual review is separate','data_hashes':{str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'data').glob('*.json')},'script_sha256':sha(__file__),'visual_review':'separate all-page inspection required; not claimed by generation'})
        savej(ROOT/'proof/pdf-layout-audit.json',{'page_count':len(reopened),'every_page_contains_model_figures':True,'title_text_extraction':True,'text_box_count':len(self.text_checks),'all_drawn_text_inside_page':True,'text_boxes':self.text_checks,'visual_audit_separate':True})
        print(json.dumps({'pdf':str(pdf),'pages':len(reopened),'bytes':pdf.stat().st_size,'figures':len(self.figures),'raw_views':len(set(self.used_views)),'covered_case_ids':len(self.coverage),'four_view_cases':sum(set(['front','side','back','oblique'])<=vs for vs in self.coverage.values())},ensure_ascii=False))

    def build(self):
        self.two('01-01｜現行標準から、身体の寸法を渡す',['M-standard','F-standard'],'男性B-M2 v16・女性B-F2 v17の実ファイルを起点にした設計レビュー版。標準形状は保持し、独立した変形軸・年齢代表・静的測定契約を同じ版へまとめた。最初は次頁からの下腹・胸の取り付け・傾き・独立骨格・組み合わせ比較へ。目次と頁対応はpage-map.json。男性v16・女性v17の標準原本は今回も変更しない。','現行の男女標準')
        self.additional_review()
        self.focused_review()
        self.core('M');self.core('F')
        for sex in ['M','F']:
            self.two(('男性' if sex=='M' else '女性')+'｜身長だけの上下限',[sex+'-height-low',sex+'-height-high'],'成人の身長入力−1／＋1。標準から−3.2u／＋2.4u。頭・掌・指・足・横幅と奥行きは固定し、体幹と四肢の長さへ配分する。体格入力は0。','身長の独立軸')
        for key,title,note in [('shoulder','旧連動入力の保存比較','BODY-R3の保存原本をそのまま参照する旧連動入力の例。肩と胸郭を同時に変え、女性の胸幅も連動する。新規の独立骨格入力とは区別し、冒頭の肩取付幅・胸郭幅の別入力比較を現行の設計案として読む。'),('thorax','胸郭奥行き','胸郭の奥行きを±0.5u。前後中心を固定し、女性胸パーツの接合を連動。肩幅・胴幅・腰幅・全高は保持する。'),('hip','腰骨格幅','腰骨格幅は±12％。脚の取付Xも連動し、すね・足を同じ取付列へ移動する。太腿はその後で膝の輪郭を最小補正する。筋肉や体脂肪の入力とは分離する。'),('leg','同身長の胴脚配分','脚長側は成人の脚合計＋0.8u、胸郭高−0.32u、胴高−0.48u。胴長側は逆。全高・頭・首・腰の箱高・足は保持し、膝は元の太腿／すね配分で連動する。')]:
            for sex in ['M','F']:self.two(('男性' if sex=='M' else '女性')+'｜'+title,[sex+'-'+key+'-low',sex+'-'+key+'-high'],note,'骨格の保存例と現行設計')
        for sex in ['M','F']:self.two(('男性' if sex=='M' else '女性')+'｜筋肉と体脂肪、それぞれの下限',[sex+'-muscle-low',sex+'-flesh-low'],'筋肉−1と体脂肪−1を別々に与える。細身プリセットはこの2入力を組み合わせるため、1つの「細さ」入力へ統合しない。指定外の骨格・全高を保持したまま接合を検査。','量感の独立軸')
        for sex in ['M','F']:self.two(('男性' if sex=='M' else '女性')+'｜許容域の組み合わせの端',[sex+'-tall-lean',sex+'-short-strong'],'高身長＋細身と、低身長＋がっしり。後者は身長−1・肩幅＋1・腰幅＋1・筋肉＋1・体脂肪＋0.25。入力の意味を明記し、接合を隠す追加箱や個別の拡大縮小を使わない。','複合端の比較')
        self.two('男女｜骨格と量感が交わる境界',['M-mixed-edge','F-mixed-edge'],'胸郭奥行き−1・腰骨格幅−0.4・筋肉＋0.75・体脂肪＋0.6。BODY-R1で合計1.35と呼んでいた旧境界例。BODY-R3以降は合計上限を撤廃し、実際の接合・輪郭と交差から判定する。入力値の範囲だけで許可せず、接合・交差・UVも判定する。','複合制約')
        self.core_reverse_age('M');self.core_reverse_age('F')
        age_notes={
          '0p5':'6か月の仰臥代表。図の正面は腹側の上面視、背面は支持面側。成人を等倍縮小せず、頭・体幹・四肢・手足の比率を分ける。数値欄の「全高」は身体軸長。独立した座位測定は対象外で、未検証の座高を埋めない。',
          '3':'歩行幼児代表。乳児と同じ姿勢・比率へまとめず、足底を基準とする支持と体幹／脚の配分を確認する。歩行能力の実装や可動域の採用ではない。',
          '6':'学童入口の代表。頭比率・体幹・脚・掌と指を別々に変える。同年齢の身長差はこの代表へ独立した身長入力を加える。',
          '10':'小学生代表。プレイヤーの既定の開始区分との対応を持つ。6歳と10歳を同じ「子ども」の一律倍率にせず、異なる比率アンカーで設計する。',
          '13':'10歳と16歳の区間を連続補間した中学生見本。独立した新しい形状アンカーは追加せず、この補間点を実物で確認した。中学生を開始区分に追加する決定ではない。',
          '16':'高校生代表。標準全高は男性28.4u・女性27.6u。成人原本との間でも頭・体幹・四肢を項目別に補間し、全身の等倍変換でつながない。',
          '70':'高齢者代表。成人と同じ全高を保持した中立姿勢に、筋肉−0.35・体脂肪＋0.15を与えた例。高齢者全員に小型化や猫背を強制する規則ではない。身長・体格の個人差は同じ独立入力で扱う。'}
        for age,title in [('0p5','乳児'),('3','歩行幼児'),('6','学童入口'),('10','小学生'),('13','中学生・補間'),('16','高校生'),('70','高齢者')]:
            self.two('年齢代表｜'+title,['M-age-'+age,'F-age-'+age],age_notes[age],'年齢で変わる比率')
        for sex in ['M','F']:self.two(('男性系' if sex=='M' else '女性系')+'｜同じ10歳の身長差',[sex+'-age-10-low',sex+'-age-10-high'],'同年齢の個人差は年齢アンカーを変更しない。10歳の身長入力端は標準22.4uから±2u。頭・手・足・断面を保持し、体幹と四肢の長さへ配分する。','年齢と個人差の分離')
        self.measurement_page();self.seat_page();self.age_seat_page();self.hands_page();self.atlas_page();self.checker_page();self.edge_uv_page();self.gameplay('M');self.gameplay('F');self.gameplay_edges('M');self.gameplay_edges('F');self.dimensions_table();self.rules_page();self.references_page();self.handoff_page();self.finish()

    def model_for_job(self,job):
        p=Path(self.renders[job]['model_path'])
        return load(p if p.is_absolute() else REPO/p)

    def model_elements(self,job):
        return {e['name']:e for e in self.model_for_job(job)['elements']}

    def cube_vertices(self,e):
        import itertools
        import numpy as np
        from scipy.spatial.transform import Rotation
        lo=np.array(e['from'],float);hi=np.array(e['to'],float);o=np.array(e['origin'],float)
        pts=np.array(list(itertools.product(*zip(lo,hi))))
        return (pts-o)@Rotation.from_euler('xyz',e['rotation'],degrees=True).as_matrix().T+o

    def breast_metrics(self,job):
        e=self.model_elements(job);ch=e['chest'];b=e['breast_R'];v=self.cube_vertices(b)
        return {'rear':float(v[:,2].max()),'back':ch['to'][2],
                'clearance':float(ch['to'][2]-v[:,2].max()),
                'front_projection':float(ch['from'][2]-v[:,2].min()),
                'width':b['to'][0]-b['from'][0],'height':b['to'][1]-b['from'][1],
                'support_depth':b['to'][2]-b['from'][2],
                'chest_depth':ch['to'][2]-ch['from'][2]}

    def core(self,sex):
        ids=[sex+'-'+k for k in ['standard','lean','muscle-high','flesh-high']]
        self.new(('男性' if sex=='M' else '女性')+'｜同じ身長で、量感を読み分ける','標準・細身・筋肉の張り・体脂肪の見た目。身長・骨格入力・姿勢は全ケースで揃える。','成人の体格差')
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-body',[(cid,v) for v in ['front','side'] for cid in ids],cols=4),M,142,CONTENT)
        notes=['成人標準。形状は変更なし。胴は腰より幅・奥行きとも細い。','筋肉が少なく、体脂肪が少ない。上腕・太腿と下腹の細さを見る。','筋肉が多く、体脂肪は基準。肩・上腕・太腿の張りを見る。','体脂肪が多く、筋肉は基準。下腹・脇腹・腰の厚みを見る。']
        cw=(CONTENT-30)/4
        for i,(cid,txt) in enumerate(zip(ids,notes)):
            self.text(txt,M+i*(cw+10),y+13,cw,8.7,leading=1.35)
        rows=[]
        for field,label in [('abdomen_width_u','胴幅'),('abdomen_depth_u','胴奥行き'),('pelvis_width_u','腰幅'),('thigh_width_u','太腿幅')]:
            base=self.measures[ids[0]][field]
            rows.append([label]+[n(self.measures[c][field])+' ('+signed(self.measures[c][field]-base)+')' for c in ids])
        yy=self.table(['寸法u（標準との差）','標準','細身','筋肉','体脂肪'],rows,M,y+106,CONTENT,[170]+[(CONTENT-170)/4]*4,9.0)
        self.text('体格差は測定直立で比較。女性のバスト入力は0で固定する。体脂肪率・筋肉の実重量への換算はしない。派生の胴幅・奥行きには標準の腰との大小比を強制しない。',M,yy+18,CONTENT,9.7)




    def mass_notes(self):
        return [('筋肉が少なく、体脂肪が少ない','−1','−1'),('筋肉が多く、体脂肪が少ない','＋1','−1'),('筋肉が少なく、体脂肪が多い','−1','＋1'),('筋肉が多く、体脂肪が多い','＋1','＋1')]


    def mass_distance_page(self,sex,ids,view):
        sexja='男性' if sex=='M' else '女性';viewja='正面' if view=='play4' else '真横'
        self.new(sexja+'｜4mでも読み分ける：'+viewja,'水平画角70度・960×540px・カメラ高1.6m。全フレームを同じ縮率で掲載。個別の切り取りや拡大なし。','同じ距離の4象限')
        items=[]
        for cid in ids:
            job=cid+'-play' if cid+'-play' in self.renders else cid
            items.append((job,view))
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-matrix-{view}',items,cols=2,cell_h=350),M,145,CONTENT)
        cw=(CONTENT-22)/2
        for i,(cid,(txt,m,f)) in enumerate(zip(ids,self.mass_notes())):
            x=M+(i%2)*(cw+22);yy=y+24+(i//2)*137
            self.text(txt+'。',x,yy,cw,11,bold=True)
            self.text('変更：筋肉'+m+' / 体脂肪'+f+'。\n固定：身長・骨格・姿勢・照明・カメラ。'+('バスト0。' if sex=='F' else '')+'\n見るところ：'+('肩から上腕、太腿の外側と、脇腹・腰の幅。' if view=='play4' else '上腕・太腿の張りと、下腹から腰の前後の厚み。'),x,yy+26,cw,10.2,leading=1.45)
        self.text('遠景で細部が減ることも含めて比較する。筋肉と体脂肪の独立性は近景の同じID・同じ入力と照合する。これは保存モデルの距離検査図で、MODの実機映像ではない。',M,y+320,CONTENT,10)

    def knee_metrics(self,job):
        e=self.model_elements(job);th=e['leg_R_thigh'];sh=e['leg_R_shin']
        return {'inner':sh['from'][0]-th['from'][0],'outer':th['to'][0]-sh['to'][0],
                'tw':th['to'][0]-th['from'][0],'sw':sh['to'][0]-sh['from'][0],
                'gap':th['from'][1]-sh['to'][1]}

    def knee_page(self,sex,pair):
        cid=pair['case_id'];before=pair['before'];after=pair['after'];sexja='男性' if sex=='M' else '女性'
        self.new(sexja+'｜細身＋狭い腰で膝をつなぐ','同じ身長・骨格入力・筋肉−1・体脂肪−1・腰骨格−1。姿勢とすね・足は固定。','膝の輪郭と許容範囲')
        self.text('状態：筋肉と体脂肪が少なく、腰骨格が狭い。太腿とすねの幅だけでなく、内側・外側の位置も比較する。',M,145,CONTENT,11)
        items=[(job,v) for v in ['front','side'] for job in [before,after]]
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-knee-close',items,cols=2,cell_h=430),M,198,CONTENT)
        a,b=self.knee_metrics(before),self.knee_metrics(after)
        rows=[['修正前',n(a['tw']),n(a['sw']),n(a['inner']),n(a['outer']),n(a['gap'])],['今回版',n(b['tw']),n(b['sw']),n(b['inner']),n(b['outer']),n(b['gap'])]]
        yy=self.table(['状態','太腿幅u','すね幅u','内側余裕u','外側余裕u','上下隙間u'],rows,M,y+19,CONTENT,[148,116,116,126,126,CONTENT-632],9.0)
        self.text('変更：R2の膝幅補正とR3の脂肪分布を継承。今回、この保存原本の形は変更しない。すねと足、膝高、足裏Y=0は維持。余裕が負ならすねが輪郭から外へ出る。',M,yy+17,CONTENT,10)
        self.text('見るところ：正面の膝の内外輪郭、真横の接合と厚み。成人は内外各0.04u以上を包み、上下の接合隙間は0u。入力を黙って別の体格へ置き換えない。',M,yy+76,CONTENT,10)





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
        self.text('掌と各指は独立した箱ID・UUIDを引き継ぐ。左右各5指、各モデルで計10指。表は回転前の局所X/Y/Zの箱辺長。各指の長い辺はXであり、回転後の全身軸とは区別する。親指の支点と開き方、手首・指根の接続を保持し、年齢では手全体を連動する。',M,y+22,CONTENT,10)
        self.image(self.plate('p33-hand-context',[(s+'-standard-T','front') for s in ['M','F']],cols=2,cell_h=280),M,y+103,470)


    def checker_page(self):
        self.new('標準男女｜チェックと1px線でUVを確認','形状は無地版と同一。左がチェック、右が面の端を示す1px線。','UVの実物確認')
        items=[(s+'-standard-'+variant,'front') for s in ['M','F'] for variant in ['checker','lines']]
        y=self.image(self.plate('p35-standard-uv',items,cols=2),M,145,CONTENT)
        uv=load(BASE/'proof/uv-audit.json')
        self.text(f"継承元R1のUV検査：{uv['model_files']}編集ファイル、{uv['face_checks']}面、エラー{len(uv['errors'])}。新しい派生はR4の検査記録で別確認。ここに載せた継承基準は男性162面・女性174面。姿勢や表示違いを別の体格数に数えない。",M,y+22,CONTENT,10.7)
        self.text('面別UVの切断箇所ではチェックの位相が一致しない場合がある。形状やUVの重複を隠す連続塗装は行わず、面IDと向き、物理寸法、整数の割当、余白を台帳で照合する。',M,y+90,CONTENT,10.2)

    def edge_uv_page(self):
        self.new('限界と乳児｜小面・大面のUVを確認','部位のUV対応を維持し、必要な変更面だけ追加予約枠を使う。原本の形状へ塗りで輪郭を付け足さない。','UVの端点確認')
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
        self.text('遠景で小さくなること自体を補正しない。輪郭は距離で読む情報量が減るため、近接の四方向図と同じケースIDで照合する。手指・小面の詳細判定は『5本指と掌』『チェックと1px線』『限界と乳児』の寄りと面台帳を用いる。',M,y+22,CONTENT,10.2)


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
        self.text('詳細の表位置・取得日・実測値・出典URLは ../body-r1/data/reference-values.json。年齢アンカーと補間式は ../body-r1/data/age-anchors.json を継承。',M,y+7,CONTENT,9.7)
        y+=65
        self.image(self.plate('p43-source-compare',[(c,'front') for c in ['M-age-6','M-age-10','M-age-16','M-standard','F-standard','F-age-70']],cols=6,cell_h=320),M,y,CONTENT)

    def handoff_page(self):
        self.new('同じ版で再現し、後工程へ渡す','技術的な検査結果と、ユーザーによる正式採否を別の状態として保存する。','判定と原本')
        y=self.image(self.plate('p44-handoff',[(c,'oblique') for c in ['M-standard','F-standard','M-age-10','F-age-70']],cols=4,cell_h=360),M,145,620)
        rows=[['1 成人基準','指定4原本のハッシュ・原本保持・全箱寸法。現行標準形状から派生。'],['2 年齢','乳児・歩行幼児・6/10/16/70歳代表、13歳補間。同年齢差を分離。'],['3 身長と骨格','独立入力、上下限、連動、全高・目線・腰・股下・座高を版付きで保存。'],['4 量感と複合','筋肉量／体脂肪の見た目を分離。男女4象限・独立バスト・薄い胸郭・膝輪郭で確認。'],['5 接合とUV','静止の接続、5指、顔8×8、整数UV、余白、面の重複・外参照を検査。'],['6 代表と境界','保存72体格・36姿勢を保持。影響する小さめ派生を更新し、新規入力の中間・上下限・複合を別の比較台帳へ保存。'],['7 再現資料','編集原本・寸法CSV/JSON・変形規則・判定・比較図・PDFをBODY-R4へ統一。']]
        y=self.table(['01-01の判定項目','保存した根拠 / 検査結果と制限'],rows,M,y+22,CONTENT,[140,CONTENT-140],9.2)
        self.text('標準原本：1475ccd / 改訂起点：3243e748（全値は設計書と原本索引）',M,y+18,CONTENT,9.7,bold=True)
        y+=50
        source_rows=[]
        for r in self.data['source-register']['files']:
            source_rows.append([('男性 v16' if r['sex']=='M' else '女性 v17')+' / '+r['pose'],r['sha256'][:20]+'…'+r['sha256'][-12:],'保持'])
        y=self.table(['指定入力','SHA-256（全値は ../body-r1/data/source-register.json）','原本'],source_rows,M,y,CONTENT,[260,CONTENT-330,70],8.5)
        self.text('正式採否：レビュー待ち。01-02の関節・可動域、肌・表情・髪・服、MOD実装の合格を含めない。GitHub固定版の再取得・PDF全頁検版の記録は同じ版の刊行記録へ追記する。',M,y+18,CONTENT,9.7)

class Review(ReviewBase):
    """R4-specific review replaces the old focus pages; inherited subjects stay."""
    POSES=['natural','upright','forward','imposing','weight_shift','braced']
    POSE_JA={'natural':'自然立ち','upright':'背筋を伸ばす','forward':'少し前かがみ','imposing':'胸を張って威圧感のある立ち方','weight_shift':'片足に重さを預ける','braced':'身構える'}

    def short_label(self,job):
        rows={r['id']:r for r in self.data.get('postures',{}).get('poses',[])}
        if job in rows:
            r=rows[job];return ('男 ' if r['sex']=='M' else '女 ')+{'standard':'標準','lean':'細身','flesh-high':'体脂肪多め'}.get(r['body_case'],r.get('body_label_ja',r['body_case']))+' / '+r['label_ja']
        for prefix in ['bustdetail-','oldsmall-']:
            if job.startswith(prefix):return ('保存R3 ' if prefix=='oldsmall-' else '')+super().short_label(job[len(prefix):])
        return super().short_label(job)

    def comparison_jobs(self,g):
        if g.get('job_ids'):return list(g['job_ids'])
        pose=g.get('pose','measurement')
        suffix='' if pose=='measurement' else '-'+pose
        return [g.get('job_prefix','')+cid+suffix for cid in g.get('case_ids',[])]

    def comparison_metric_rows(self,g,jobs):
        kind=g.get('kind',g.get('id',''))
        rows=[]
        for i,job in enumerate(jobs):
            es=self.model_elements(job)
            width=lambda name:float(es[name]['to'][0]-es[name]['from'][0])
            depth=lambda name:float(es[name]['to'][2]-es[name]['from'][2])
            label=g.get('labels',{}).get(g.get('case_ids',[job]*len(jobs))[i] if i<len(g.get('case_ids',[])) else job,self.short_label(job))
            if any(k in kind for k in ('bust','fit','tilt','angle')) and 'breast_R' in es:
                b=self.breast_metrics(job)
                gap=float(es['breast_R']['from'][0]-es['breast_L']['to'][0])
                rows.append([label,n(b['width']),n(b['height']),n(gap),n(es['breast_R']['rotation'][0])+'°',n(b['front_projection']),n(b['clearance'])])
            elif 'seat' in kind or g.get('pose')=='seat':
                thigh=max(float(self.cube_vertices(es['leg_'+side+'_thigh'])[:,1].max()) for side in ['R','L'])
                bottom=float(self.cube_vertices(es['abdomen'])[:,1].min())
                rows.append([label,n(es['abdomen']['from'][2]),n(width('abdomen')),n(es['abdomen']['to'][2]),n(bottom-thigh)])
            elif 'belly' in kind:
                rows.append([label,n(es['abdomen']['from'][2]),n(width('abdomen')),n(es['abdomen']['to'][2]),n(depth('pelvis'))])
            elif 'posture' in kind:
                head=es['head'];right=self.cube_vertices(es['leg_R_foot']);left=self.cube_vertices(es['leg_L_foot'])
                rows.append([label,' / '.join(n(x) for x in head['rotation']),n(float(right[:,1].min())),n(float(left[:,1].min()))])
            elif g.get('id','').endswith('-ratio'):
                measure=self.measures[self.job_to_case.get(job,job)]
                rows.append([label,n(measure['height_or_recumbent_length_u']),n(measure['waist_top_y_u']),n(measure['design_inseam_u']),n(measure['sitting_height_u'])])
            else:
                shoulder=es['arm_R_upper']['origin'][0]-es['arm_L_upper']['origin'][0]
                rows.append([label,n(shoulder),n(width('chest')),n(depth('chest')),n(width('pelvis'))])
        if rows and len(rows[0])==7:
            headers=['状態','片側幅 u','局所高さ u','中央余白 u','傾き X','前出量 u','背面余裕 u']
        elif 'seat' in kind or g.get('pose')=='seat':
            headers=['状態','下腹前面 Z u','胴幅 u','胴背面 Z u','胴下端−腿上端 u']
        elif 'belly' in kind:
            headers=['状態','下腹前面 Z u','胴幅 u','胴背面 Z u','腰奥行き u']
        elif 'posture' in kind:
            headers=['状態','頭の回転 XYZ°','右足底 Y u','左足底 Y u']
        elif g.get('id','').endswith('-ratio'):
            headers=['状態','全高 u','腰上端 u','股下基準 u','座高 u']
        else:
            headers=['状態','肩取付幅 u','胸郭幅 u','胸郭厚 u','骨盤幅 u']
        return headers,rows

    def additional_review(self):
        plan=self.data.get('comparison-plan',{})
        for group in plan.get('groups',[]):self.comparison_page(group)

    def comparison_page(self,g):
        jobs=self.comparison_jobs(g);views=g.get('views',['front','side'])
        if not jobs:raise ValueError('comparison group has no model: '+g.get('id','unknown'))
        if len(jobs)>4:
            for i in range(0,len(jobs),3):
                gg=dict(g);gg['job_ids']=jobs[i:i+3]
                gg['case_ids']=list(g.get('case_ids',[])) if g.get('kind')=='posture' else g.get('case_ids',[])[i:i+3]
                gg['title']=g['title']+' '+str(i//3+1);self.comparison_page(gg)
            return
        self.new(g['title'],g.get('subtitle','各図は同じカメラ・縮尺・照明。状態と変更箇所を図の右で確認する。'),g.get('section','BODY-R4 追加比較'))
        self.current['comparison_group_id']=g.get('id')
        if g.get('status')=='REJECTED' or g.get('accepted') is False:
            self.current['footer_status']='不許容の比較・正式採否待ち'
        pose_rows={r['id']:r for r in self.data.get('postures',{}).get('poses',[])}
        rejected=[job for job in jobs if job in pose_rows and pose_rows[job].get('allowed') is False]
        if rejected:
            self.current['footer_status']='不許容の姿勢を明示・正式採否待ち'
            self.current['rejected_posture_ids']=rejected
        self.current['comparison_case_ids']=g.get('case_ids',[])
        labels={}
        for i,job in enumerate(jobs):
            cid=g.get('case_ids',[])[i] if i<len(g.get('case_ids',[])) else job
            labels[job]=g.get('labels',{}).get(job,g.get('labels',{}).get(cid,self.short_label(job)))
        items=[(job,view) for view in views for job in jobs]
        plate=self.plate('r4-'+g.get('id',str(len(self.doc)))+'-'+str(len(self.doc)),items,cols=len(jobs),cell_h=420,label_overrides=labels)
        # Common scale is applied to the complete plate, never to individual bodies.
        iw=min(548.,770.*plate[1]/plate[2]);iy=145
        end=self.image(plate,M,iy,iw)
        tx=M+iw+21;tw=CONTENT-iw-21
        self.text('状態',tx,iy,tw,11,bold=True,color=ACCENT)
        yy=self.text(g.get('state','同じ入力条件の比較。'),tx,iy+22,tw,10.2,leading=1.46)
        for heading,key,default in [('変えたもの','changed','指定した入力だけ。'),('揃えたもの','held','指定していない入力・姿勢・表示条件。'),('見るところ','look','輪郭と部位のつながり。')]:
            yy+=22;self.text(heading,tx,yy,tw,11,bold=True,color=ACCENT)
            yy=self.text(g.get(key,default),tx,yy+22,tw,10.2,leading=1.46)
        notes=g.get('note')
        if notes:yy=self.text(notes,tx,yy+22,tw,9.4,color=MUTED,leading=1.4)
        kind=g.get('kind',g.get('id',''))
        if 'fit' in kind:
            yy=self.text('下側の余白を詰めた分、上側の余白は広がる。どちらのつながりを好むかはレビュー待ち。',tx,yy+20,tw,9.3,color=MUTED,leading=1.4)
        if 'tilt' in kind or 'angle' in kind:
            yy=self.text('局所の幅・高さが同じでも、傾きで見える前面の高さは変わる。形の大きさと見え方を分けて読む。',tx,yy+20,tw,9.3,color=MUTED,leading=1.4)
        if g.get('kind') in ('belly','seat') and g.get('case_ids') and not g.get('job_ids'):
            pose=g.get('pose','measurement');suffix='' if pose=='measurement' else '-'+pose
            prefix='seatdetail-' if pose=='seat' else 'bellydetail-'
            inset_jobs=[prefix+cid+suffix for cid in g['case_ids']]
            self.text('同じ原本・腕を非表示にした接合確認',M,end+13,iw,9.6,bold=True,color=ACCENT)
            end=self.image(self.plate('r4-'+g['id']+'-inset',[(jid,'side') for jid in inset_jobs],cols=len(inset_jobs),cell_h=300,labels=False),M,end+36,iw)
        headers,rows=self.comparison_metric_rows(g,jobs)
        y=max(end,yy)+20
        widths=[158]+[(CONTENT-158)/(len(headers)-1)]*(len(headers)-1)
        y=self.table(headers,rows,M,y,CONTENT,widths,8.5)
        text=g.get('metric_note','寸法は保存した原本の実頂点・局所辺から測定。1u＝0.0625m。外見の設計値として扱う。')
        if y+55<H-49:self.text(text,M,y+15,CONTENT,9.2,leading=1.4)

    def focused_review(self):
        for g in self.plan['bust_groups']:self.bust_close_page(g);self.bust_section_page(g)
        for sex in ['M','F']:self.mass_near_page(sex,self.plan['matrix'][sex])
        for sex in ['M','F']:
            for view in ['play4','play4side']:self.mass_distance_page(sex,self.plan['matrix'][sex],view)
        for sex in ['M','F']:self.mass_reverse_page(sex,self.plan['matrix'][sex])
        for sex in ['M','F']:self.knee_page(sex,self.plan['knees'][sex])
        for sex in ['M','F']:self.posture_overview(sex)
        for sex in ['M','F']:
            for key in self.POSES:self.posture_detail(sex,key)
        self.acceptance_page(self.plan['matrix']);self.checks_page()

    def bust_close_page(self,g):
        ids=g['ids'];self.new('女性｜小さめと胸郭のつながり：'+g['title'],'同じ胸郭・身長・筋肉量・体脂肪・測定直立。小さめだけ取り付けを見直し、左右の回転箱を保つ。','小さめバストの比較')
        y=self.image(self.plate(f'p{len(self.doc):02d}-bust-close',[('bustdetail-'+cid,v) for v in ['front','side','oblique'] for cid in ids],cols=3,cell_h=400),M,143,690)
        rows=[]
        for cid,label in zip(ids,['小さめ','標準','大きめ']):
            b=self.breast_metrics(cid);e=self.model_elements(cid)
            rows.append([label,n(b['width']),n(b['height']),n(e['breast_R']['rotation'][0])+'°',n(b['front_projection']),n(b['clearance'])])
        yy=self.table(['状態','片側幅u','局所高さu','回転X','前出量u','背面余裕u'],rows,M,y+17,CONTENT,[140,112,130,110,125,CONTENT-617],9)
        self.text('変更：小さめだけ中央の余白と胸郭への取り付けを見直す。BODY-R3の幅を保ち、標準・大きめは保存版の形状を継承する。傾きの独立比較は冒頭。',M,yy+14,CONTENT,9.8)
        self.text('見るところ：正面で左右の余白、真横で付け根、斜めで胸郭との連続を見る。同じカメラ・縮尺で、サイズと取り付けの差を区別する。',M,yy+58,CONTENT,9.8)

    def bust_section_page(self,g):
        ids=g['ids'];small=ids[0];self.new('女性｜小さめの接合：'+g['title'],'上段は保存R3の小さめ／今回の取り付け案。下段は今回版3段階の実断面。保存R3は上段左の比較対象。','胸郭への接合と背面余裕')
        y=self.image(self.plate(f'p{len(self.doc):02d}-small-before-after',[(j,v) for v in ['front','side'] for j in ['oldsmall-'+small,'bustdetail-'+small]],cols=2,cell_h=310),M,145,450)
        a,b=self.breast_metrics('oldsmall-'+small),self.breast_metrics(small);e=self.model_elements(small);gap=e['breast_R']['from'][0]-e['breast_L']['to'][0]
        self.text('状態：同じ条件の小さめバスト。\n\n変更：中央の余白と胸郭への取り付け。\n\n固定：BODY-R3の片側幅、骨格・筋肉・脂肪、身長、姿勢。左右の回転箱を維持。\n\n見るところ：左右を接着せず、付け根の空きが減ること。実断面で接合と背面余裕を見る。\n\n片側幅 '+n(a['width'])+' → '+n(b['width'])+'u\n中央の隙間 '+n(gap)+'u',M+474,160,CONTENT-474,10.4,leading=1.5)
        yy=self.image(self.plate(f'p{len(self.doc):02d}-bust-sections',[('bustdetail-'+cid,'section') for cid in ids],cols=3,cell_h=390),M,max(y+25,650),CONTENT)
        self.text('青は胸郭、橙は右の回転箱。3段階で同じ切断位置と座標範囲。重なる色は胸郭内部の接合部分。前面から離れず、胸の後端が胸郭の背面より内側へ収まることを見る。',M,yy+15,CONTENT,9.8)

    def mass_near_page(self,sex,ids):
        self.new(('男性' if sex=='M' else '女性')+'｜筋肉量×体脂肪の4通り：近景','身長・骨格入力・測定直立・無地・照明は4体で同じ。'+('バストの見える形と寸法を固定。' if sex=='F' else ''),'筋肉量と体脂肪を分離')
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-matrix-near',[(cid,v) for v in ['front','side'] for cid in ids],cols=4),M,145,CONTENT)
        cw=(CONTENT-30)/4
        for i,(cid,(txt,m,f)) in enumerate(zip(ids,self.mass_notes())):
            self.text(txt+'。\n変更：筋肉'+m+'／脂肪'+f+'。\n固定：身長・骨格・姿勢。\n注目：胸幅と上腕、脇腹・腰、太腿の厚み。',M+i*(cw+10),y+12,cw,8.8,leading=1.34)
        rows=[]
        for cid in ids:
            e=self.model_elements(cid);sz=lambda name,a:e[name]['to'][a]-e[name]['from'][a]
            rows.append([cid,n(sz('chest',0)),n(sz('arm_R_upper',0)),n(sz('abdomen',0))+' / '+n(sz('abdomen',2)),n(sz('leg_R_thigh',2))])
        yy=self.table(['ケース','胸郭幅u','上腕幅u','胴 幅／厚u','太腿厚u'],rows,M,y+117,CONTENT,[190,124,124,180,CONTENT-618],8.8)
        self.text('低筋量＋高脂肪では腹・脇腹・腰に量感があり、肩と上腕の張りは控えめ。両方多い体格には同じ脂肪の量感と広い胸郭・上腕の張りがある。入力の合計だけでは拒否しない。',M,yy+16,CONTENT,9.7)

    def mass_reverse_page(self,sex,ids):
        self.new(('男性' if sex=='M' else '女性')+'｜脇腹・背中・太腿も比較する','近景と同じ4体。背面と斜めも同じ原本・同じ縮尺・無地。','脂肪の分布と筋肉の張り')
        y=self.image(self.plate(f'p{len(self.doc):02d}-{sex}-matrix-reverse',[(cid,v) for v in ['back','oblique'] for cid in ids],cols=4),M,145,CONTENT)
        cw=(CONTENT-30)/4
        for i,(cid,(txt,m,f)) in enumerate(zip(ids,self.mass_notes())):
            self.text(txt+'。\n変更：筋肉'+m+'／脂肪'+f+'。\n固定：身長・骨格・姿勢。\n見るところ：胸の横幅、背中から腰、脇腹、太腿の後ろ。',M+i*(cw+10),y+17,cw,9.2,leading=1.4)
        rows=[]
        for cid in ids:
            e=self.model_elements(cid);rows.append([cid,n(e['abdomen']['from'][2]),n(e['abdomen']['to'][2]),n(e['pelvis']['to'][0]-e['pelvis']['from'][0]),n(e['leg_R_thigh']['to'][2]-e['leg_R_thigh']['from'][2])])
        yy=self.table(['ケース','下腹側Z u','背中側Z u','腰幅u','太腿厚u'],rows,M,y+159,CONTENT,[190,145,145,140,CONTENT-620],9.1)
        self.text('正面の腰まわりの幅と、真横・斜めの下腹・背中側の厚みを別々に見る。脂肪による外形の変化は骨格入力の変更ではない。筋肉量から腰やバストを自動で広げない。',M,yy+20,CONTENT,10.3)

    def pose_id(self,sex,body,key):
        return next(r['id'] for r in self.data['postures']['poses'] if r['sex']==sex and r['body_case']==body and r['posture_key']==key)

    def annotate_posture(self,src,job,view,rec):
        rows={r['id']:r for r in self.data['postures']['poses']}
        if job not in rows or view not in ['front','side']:return src
        r=rows[job];lm=r['landmarks'];out=Image.new('RGBA',(src.width,src.height+40),(0,0,0,0));out.paste(src,(0,0));d=ImageDraw.Draw(out);s=rec['height']/rec['span'];c=rec['center'];cx=rec['width']/2;cy=rec['height']/2
        def pt(p):return (cx+(-p[0]+c[0])*s if view=='front' else cx+(-p[2]+c[2])*s,cy-(p[1]-c[1])*s)
        font=ImageFont.truetype(JP_REG,24,index=0)
        for key,color in [('head_center_u','#c05743'),('shoulder_midpoint_u','#218987'),('pelvis_center_u','#6357b2')]:
            x,y=pt(lm[key]);d.ellipse((x-4,y-4,x+4,y+4),fill=color,outline='white',width=1)
        x,y=pt(lm['eye_origin_u']);color='#bb4e38'
        if view=='side':
            end=min(x+72,rec['width']-8);d.line((x,y,end,y),fill=color,width=3);d.polygon([(end,y),(end-11,y-6),(end-11,y+6)],fill=color)
            d.text((max(4,x-5),y-32),'視線は水平',font=font,fill=color,stroke_width=1,stroke_fill='white')
        else:
            d.ellipse((x-8,y-8,x+8,y+8),outline=color,width=2);d.ellipse((x-2,y-2,x+2,y+2),fill=color)
            d.text((max(4,x-49),y-40),'視線は正面へ',font=font,fill=color,stroke_width=1,stroke_fill='white')
        floor=cy+c[1]*s;d.line((30,floor,rec['width']-30,floor),fill='#426d65',width=3)
        for side,sole in r['audit']['sole_contacts'].items():
            corners=sole['corners_u'];center=[sum(p[k] for p in corners)/len(corners) for k in range(3)];xx,yy=pt(center)
            d.ellipse((xx-5,yy-5,xx+5,yy+5),fill='#26836b',outline='white',width=1)
            if view=='front':d.text((xx-18,yy+5),'右足' if side=='R' else '左足',font=font,fill='#28665e')
        support_text=r['support_label_ja']+'・接地';support_font=font;support_fs=24
        while d.textlength(support_text,font=support_font)>rec['width']-36:
            support_fs-=1;support_font=ImageFont.truetype(JP_REG,support_fs,index=0)
        d.text((18,floor+42),support_text,font=support_font,fill='#28665e')
        if r.get('allowed') is False:
            d.rectangle((0,0,src.width,39),fill='#a63037')
            d.text((16,3),'不許容：この体格との組み合わせ',font=font,fill='white')
        return out

    def posture_overview(self,sex):
        self.new(('男性' if sex=='M' else '女性')+'｜同じ標準体格で6種類の立ち方','全て水平な正面視線。上段3種／下段3種。それぞれ正面・真横の対。各箱の寸法とバストは同一。','姿勢の違いを読む')
        poses={r['id']:r for r in self.data['postures']['poses']}
        for block in range(2):
            keys=self.POSES[block*3:block*3+3];ids=[self.pose_id(sex,'standard',k) for k in keys];y=145+block*445
            self.image(self.plate(f'p{len(self.doc):02d}-{sex}-posture-overview-{block}',[(j,v) for j in ids for v in ['front','side']],cols=6,cell_h=430),M,y,CONTENT)
            for i,k in enumerate(keys):
                self.text(self.POSE_JA[k],M+i*CONTENT/3,y+304,CONTENT/3-12,11,bold=True)
                self.text(poses[ids[i]]['explanation_ja']['見るところ'],M+i*CONTENT/3,y+349,CONTENT/3-12,9.4,leading=1.4)
        self.text('赤い印は目線。真横の矢印は水平な正面方向、正面の丸印は紙面の手前方向。緑線は床。赤点＝頭、緑点＝肩中央、紫点＝骨盤。支持脚は静止画の見え方で、物理重心や荷重率の検証ではない。',M,1068,CONTENT,9.4)

    def posture_detail(self,sex,key):
        self.new(('男性' if sex=='M' else '女性')+'｜'+self.POSE_JA[key],'標準・細身・体脂肪多めへ同じ姿勢の規則を適用。体格ごとの元の箱寸法を保持する。','視線・接地・支持脚')
        poses={r['id']:r for r in self.data['postures']['poses']}
        for i,body in enumerate(['standard','lean','flesh-high']):
            pid=self.pose_id(sex,body,key);r=poses[pid];y=145+i*312
            self.image(self.plate(f'p{len(self.doc):02d}-{pid}',[(pid,v) for v in ['front','side']],cols=2,cell_h=490),M,y,384)
            ex=dict(r['explanation_ja']);ex['見るところ']={'upright':'頭・胸・骨盤の揃い方、威圧姿勢との差を見る。','braced':'腰の低さと足の前後差、威圧姿勢との違いを見る。'}.get(key,ex['見るところ']);self.text({'standard':'標準','lean':'細身','flesh-high':'体脂肪が多い'}[body],M+407,y+3,CONTENT-407,14,bold=True)
            self.text('状態：'+ex['状態']+'\n変更：'+ex['変えたもの']+'\n固定：この体格の箱寸法・筋肉・脂肪・バスト。\n見るところ：'+ex['見るところ'],M+407,y+34,CONTENT-407,10,leading=1.45)
            self.text(pid+'\n骨盤中心 XYZ u：'+' / '.join(n(x) for x in r['landmarks']['pelvis_center_u'])+'\n'+r['support_label_ja'],M+407,y+222,CONTENT-407,8.2,color=MUTED)
        self.text('全て正面−Z・水平の目線。頭を胴と一緒に傾けず、首と頭を別に調整。箱の辺長は姿勢前と同一。測定直立・T、関節可動、動作への接続と姿勢の切替条件は別に扱う。',M,1097,CONTENT,9.4)

    def acceptance_page(self,matrix):
        self.new('入力の合計ではなく、保存した形状を確かめる','筋肉と体脂肪は独立した造形入力。身体能力や実測体脂肪率へ換算しない。','設計判断と確認範囲')
        y=self.image(self.plate(f'p{len(self.doc):02d}-high-high',[(matrix[s][-1],v) for s in ['M','F'] for v in ['front','side']],cols=4),M,145,CONTENT)
        rows=[['標準','B-M2 v16・B-F2 v17を変更せず、標準は胴が腰より細い。派生に同じ幅比を強制しない。'],['筋肉','骨格入力を保ち、胸郭の横幅と肩から上腕の張りを増減。腰と女性バストを筋肉量で拡大しない。'],['体脂肪','脇腹・腰の幅、下腹と背中側の厚み、太腿の厚みへ分布。低筋量＋高脂肪と両方多い体格を分ける。'],['胸','小さめの中央余白と取り付けを見直す。傾きは量と別入力。左右の回転箱と標準・大きめを保持。'],['接合','保存原本の部位接合、腕と胴、胸の後端、膝とすね、足裏、面別UVを記録して確認。'],['姿勢','保存36姿勢を保持。変更した6体格へ既存6姿勢を適用し、追加36件を再確認。33件は許容、3件は交差の増加を理由に不許容として別記。'],['範囲','保存した代表・端点の静止比較。連続入力全域、物理重心、可動域・動作・MODの実機合格を意味しない。']]
        yy=self.table(['項目','今回の規則と図で確認すること'],rows,M,y+22,CONTENT,[130,CONTENT-130],10)
        self.text('図は男女とも筋肉＋1・体脂肪＋1、骨格・身長は標準入力。同じ性別の4通りと同一原本で、描画のための形状補正は行わない。',M,yy+20,CONTENT,10)

    def checks_page(self):
        self.new('接合と交差を、部位ごとの実形状で確認する','図は低筋量＋高脂肪／高筋量＋高脂肪の男女。実モデルと検査値をハッシュで結ぶ。','再確認と後工程の境界')
        y=self.image(self.plate(f'p{len(self.doc):02d}-geometry-cases',[(c,'oblique') for c in ['M-mass-lh','M-mass-hh','F-mass-lh','F-mass-hh']],cols=4),M,145,CONTENT)
        rows=[['腕と胴','肩の接合、胸郭と上腕の境界、腹と前腕の輪郭を確認。離れた部位の深い交差を合格扱いにしない。'],['胸','前面で接続し、回転後の頂点が背面へ出ない。女性のバスト箱の幅・高さ・回転を筋肉量で変えない。'],['膝','太腿がすねの内外を包む。膝の高さや足裏を動かして幅の不整合を隠さない。'],['複合入力','筋肉＋脂肪の合計だけによる拒否なし。部位ごとの補正量・接触と座標を記録。'],['姿勢','体格の測定直立と静止姿勢を区別。姿勢で体の厚みやバスト寸法を変えない。'],['不成立','入力範囲内でも接合・交差・UVの条件に反すれば不成立。検査範囲外の連続組合せを保証しない。']]
        yy=self.table(['確認箇所','判定の読み方'],rows,M,y+25,CONTENT,[150,CONTENT-150],10.4)
        self.text('数値と接触：proof/revision-geometry-audit.json、proof/posture-recheck-audit.json。保存36姿勢はR3の検査記録を参照。図の見え方：全頁の目視検版記録。数値検査、目視、ユーザーによる正式採否は別の状態で記録する。',M,yy+25,CONTENT,10.5)
        self.current['footer_status']='有限試験と不許容例を記録・正式採否待ち'
        self.text('掲載36件とは別の、補足組み合わせ試験',M,yy+96,CONTENT,12,bold=True,color=ACCENT)
        self.text('男性の筋肉1・体脂肪1・肩幅1・胸郭幅−1では、前かがみと片足へ重さを預ける姿勢に胴と太腿の交差があり、2姿勢を不許容とした。旧肩寸法を使った同じ入力でも交差を確認した。掲載36件の33許容・3不許容とは別の有限試験であり、連続入力全域を許容する結論ではない。',M,yy+125,CONTENT,10.5)
        self.text('詳細：posture-recheck-notes.md、proof/shoulder-cap-pilot-audit.json。入力・部位対・交差量・再現条件を記録。',M,yy+198,CONTENT,9.7,color=MUTED)

    def atlas_page(self):
        self.new('変更面の実寸に合わせてUV予約容量を更新する','変更のない原本は元のアトラスを保持。顔正面8×8、整数UV、画素の余白を維持。','形状とUVを分けて管理')
        ids=['M-standard','M-mass-hh','F-bust-small'];y=self.image(self.plate(f'p{len(self.doc):02d}-uv-context',[(cid,'oblique') for cid in ids],cols=3,label_overrides={'M-standard':'男性 標準','M-mass-hh':'男性 高筋量・高脂肪','F-bust-small':'女性 小さめバスト'}),M,145,CONTENT)
        rows=[]
        for cid in ids:
            j=load(ROOT/self.cases[cid]['models']['T']);e={x['name']:x for x in j['elements']};uv=e['head']['faces']['north']['uv']
            rows.append([cid,str(j['resolution']['width'])+'×'+str(j['resolution']['height'])+'px',str(abs(uv[2]-uv[0]))+'×'+str(abs(uv[3]-uv[1]))+'px'])
        yy=self.table(['原本','埋め込みアトラス','顔正面'],rows,M,y+20,CONTENT,[310,240,CONTENT-550],10)
        self.text('状態：左は継承標準、中央はR3の量感派生、右は今回の小さめ取り付け案。変更面の実寸から画素数を決め、容量が足りない予約枠だけ追加帯へ移す。',M,yy+22,CONTENT,11)
        self.text('固定：面名・箱ID・UUID、顔8×8。見るところ：次のチェック柄と1px線の図で、小さい面と大きい面の枠と原本の形状を確認。身体寸法をUVのために整数へ丸めない。',M,yy+103,CONTENT,10.7)
        self.text('再現用：data/atlas-layout.json、data/uv-faces.csv。モデル自身に埋め込まれた画像を使い、別版のテクスチャを混ぜない。',M,yy+187,CONTENT,10.7)

    def rules_page(self):
        self.new('身体の入力と静止姿勢を独立に記録する','保存72体格・36姿勢を保持。追加比較と姿勢の再確認は別台帳で追跡する。','再現するための規則')
        rows=[['身長・骨格','保存済みの連動入力を保持し、新規派生では肩取付幅・胸郭幅／奥行き・骨盤幅・胴脚配分を別に記録する。'],['筋肉量','R3の胸郭の横幅と上腕の張りを継承。骨格入力と分け、女性バスト寸法を固定する。'],['体脂肪と下腹','既存の脂肪分布を保持。下腹前出は別入力で、横幅・背面・他部位を固定して前方だけを変える。'],['小さめバスト','取り付け入力0はR3、傾き入力0は現行角度。幅を保って中央余白と付け根を調整。前出量と背面余裕を測る。'],['姿勢','頭・首・肩・体幹・骨盤・膝・足首を連動。頭は世界座標で正面水平。局所辺長を変えない。'],['合成後','必要接合・背面余裕・膝の輪郭・非隣接交差・UVを検査。筋肉と脂肪の和だけで拒否しない。'],['継承','変更する派生だけR4へ出力。R3の保存72体格・36姿勢と標準4原本を保持し、未変更原本は実パスで参照。']]
        y=self.table(['項目','規則と保持するもの'],rows,M,145,CONTENT,[155,CONTENT-155],11)
        self.text('寸法係数・外側幅・前後増分は composition-design.md と data/revision-edits.json。保存姿勢の定義は ../body-r3/posture-design.md、今回の再確認は posture-recheck-notes.md と data/posture-rechecks.json。全箱の実寸は data/box-dimensions.csv。',M,y+24,CONTENT,11)
        yy=self.image(self.plate('r4-input-boundary',[(c,'front') for c in ['M-mixed-edge','F-mixed-edge']],cols=2,cell_h=280,cell_w=260),M,y+105,365)
        self.text('同じ複合入力を男女に適用した保存ケース。骨格・筋肉・脂肪を別に記録し、同じ入力へ同じ規則を適用する。',M+390,yy-160,CONTENT-390,10.2)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--renders',type=Path,required=True);ap.add_argument('--draft',action='store_true')
    args=ap.parse_args();Review(args).build()
