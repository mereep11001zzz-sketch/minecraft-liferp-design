#!/usr/bin/env python3
"""Build the fourteen-page v11 review from verified submitted cuboid originals.

The revised model files are measured again for the printed tables. Figure and
model hashes are checked before layout; embedded CJK font subsets retain glyph
IDs for matching PyMuPDF and Poppler rendering.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import math
import os
import tempfile
from pathlib import Path

import fitz
import numpy as np
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
V11 = ROOT/'v11'
FIG = V11/'figures'
SOURCE_COMMIT = '61f2b4157f65b115e97ca88641de1cfca6c350f1'
REPO_URL = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design'
BASE_PATH = 'docs/experience-design/design-person/01-01/roughs/b-m2-b-f2'
SOURCE_URL = f'{REPO_URL}/blob/{SOURCE_COMMIT}/{BASE_PATH}/v10/review.pdf'
PAGE_W, PAGE_H, PAGE_COUNT, MARGIN = 841.89, 1190.551, 14, 34
INK, SECOND, ACCENT = (.12,.19,.24),(.31,.38,.43),(.12,.39,.47)
LINE, PALE, BG = (.80,.84,.87),(.91,.95,.97),(.98,.985,.99)
REGULAR = Path(os.environ.get('LIFERP_FONT_REGULAR','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'))
BOLD = Path(os.environ.get('LIFERP_FONT_BOLD','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
FIGURE_NAMES = ('v11-overview.png','B-M2-full-body-comparison.png','B-F2-full-body-comparison.png',
                'B-M2-silhouette-comparison.png','B-F2-silhouette-comparison.png',
                'B-M2-open-hands-comparison.png','B-F2-open-hands-comparison.png',
                'B-F2-torso-comparison.png','B-M2-arms-comparison.png',
                'B-M2-pelvis-comparison.png','B-F2-pelvis-comparison.png')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def num(value, digits=4):
    return f'{float(value):.{digits}f}'.rstrip('0').rstrip('.')


def load_sources(manifest_path, composition_path):
    audit = json.loads((V11/'numeric-audit.json').read_text())
    assert audit.get('pass') is True, 'Independent geometry audit must pass before publication'
    manifest = json.loads(manifest_path.read_text())
    for row in manifest['models']:
        assert sha256(ROOT/row['model']) == row['sha256'], row['model']
    composition = json.loads(composition_path.read_text())
    assert {Path(f['file']).name for f in composition['figures']} == set(FIGURE_NAMES)
    for row in composition['figures']:
        assert sha256(ROOT/row['file']) == row['sha256'], row['file']
    models = {}
    for code in ('B-M2','B-F2'):
        for version in ('v10','v11'):
            for pose in ('open','relaxed_down'):
                path = ROOT/version/'models'/f'LifeRP_{code}_{pose}_{version}.bbmodel'
                data = json.loads(path.read_text())
                assert all(isinstance(x,str) for x in data['outliner'])
                models[(code,version,pose)] = {'path':str(path.relative_to(ROOT)), 'sha256':sha256(path),
                    'elements':{e['name']:e for e in data['elements']}}
    # Printed dimensions are identical in the two saved poses; do not infer this
    # from the generator's parameter table.
    for code in ('B-M2','B-F2'):
        for version in ('v10','v11'):
            for name,e in models[(code,version,'open')]['elements'].items():
                other = models[(code,version,'relaxed_down')]['elements'][name]
                assert np.allclose(box_size(e),box_size(other),atol=1e-8), (code,version,name)
    return models,audit,composition


def es(models,code,version,pose='open'):
    return models[(code,version,pose)]['elements']


def box_size(e):
    return np.subtract(e['to'],e['from'])


def dimensions(models,code,version,name):
    return ' × '.join(num(v) for v in box_size(es(models,code,version)[name]))


def measure(models,code,version):
    e = es(models,code,version)
    u,l,p = (e[x]['origin'] for x in ('arm_R_upper','arm_R_lower','hand_R_palm'))
    upper = float(np.linalg.norm(np.subtract(l,u)))
    fore = float(np.linalg.norm(np.subtract(p,l)))
    return {'shoulder':u[1], 'upper':upper, 'forearm':fore, 'arm_total':upper+fore,
        'upper_box':box_size(e['arm_R_upper'])[1], 'forearm_box':box_size(e['arm_R_lower'])[1],
        'thigh':box_size(e['leg_R_thigh'])[1], 'shin':box_size(e['leg_R_shin'])[1],
        'knee':e['leg_R_shin']['to'][1], 'pelvis_bottom':e['pelvis']['from'][1],
        'pelvis_top':e['pelvis']['to'][1], 'height':e['head']['to'][1]-e['leg_R_foot']['from'][1],
        'neck_height':box_size(e['neck'])[1]}


class Layout:
    def __init__(self):
        self.pages, self.titles, self.texts = [], [], []
        self.fonts = {'regular':fitz.Font(fontfile=str(REGULAR)), 'bold':fitz.Font(fontfile=str(BOLD))}

    @property
    def page(self):
        return self.pages[-1]

    def rect(self,box,fill=None,stroke=None,width=1):
        self.page.append({'kind':'rect','box':list(box),'fill':fill,'stroke':stroke,'width':width})

    def line(self,start,end,color=LINE,width=1):
        self.page.append({'kind':'line','start':start,'end':end,'color':color,'width':width})

    def text(self,x,y,text,size=16,bold=False,color=INK,max_width=None):
        text = str(text)
        font = self.fonts['bold' if bold else 'regular']
        if max_width is not None:
            while font.text_length(text,fontsize=size) > max_width and size > 9:
                size -= .25
        assert x+font.text_length(text,fontsize=size) <= PAGE_W-18, f'Text outside page: {text}'
        assert 0 <= y <= PAGE_H-12, f'Text below page: {text}'
        self.page.append({'kind':'text','x':x,'y':y,'text':text,'size':size,
                          'font':'bold' if bold else 'regular','color':color})
        self.texts.append(text)

    def wrap(self,x,y,text,width,size=16,bold=False,color=INK,leading=1.55):
        font = self.fonts['bold' if bold else 'regular']
        lines = []
        for para in text.split('\n'):
            line = ''
            for char in para:
                if line and char not in '。、，．！？）」』】' and font.text_length(line+char,fontsize=size) > width:
                    lines.append(line); line=char
                else:
                    line += char
            lines.append(line)
        for i,line in enumerate(lines):
            self.text(x,y+i*size*leading,line,size,bold,color)
        return y+len(lines)*size*leading

    def image(self,path,box):
        self.page.append({'kind':'image','path':str(path),'box':list(box)})

    def link(self,box,page=None,uri=None):
        self.page.append({'kind':'link','box':list(box),'page':page,'uri':uri})

    def start(self,title,section):
        self.pages.append([]); self.titles.append(title)
        self.rect((0,0,PAGE_W,PAGE_H),BG)
        self.text(MARGIN,21,section,11.5,True,ACCENT,max_width=PAGE_W-2*MARGIN)
        self.text(MARGIN,47,title,24,True,max_width=PAGE_W-2*MARGIN)
        self.line((MARGIN,88),(PAGE_W-MARGIN,88))
        self.line((MARGIN,1158),(PAGE_W-MARGIN,1158),width=.8)
        self.text(MARGIN,1170,'LifeRP 01-01 / B-base v11 / 直前のv10原本からの採用前比較',9.5,color=SECOND)
        self.text(PAGE_W-105,1170,f'{len(self.pages):02d} / {PAGE_COUNT:02d}',9.5,True,SECOND)

    def table(self,y,widths,rows,row_height=38,size=13):
        assert math.isclose(sum(widths),PAGE_W-2*MARGIN,abs_tol=.1)
        for row_i,row in enumerate(rows):
            top=y+row_i*row_height
            self.rect((MARGIN,top,PAGE_W-MARGIN,top+row_height),
                      fill=PALE if row_i==0 else ((1,1,1) if row_i%2 else (.95,.965,.975)),stroke=LINE,width=.6)
            x=MARGIN
            for column,width in zip(row,widths):
                self.text(x+10,top+10,column,size,row_i==0,max_width=width-20)
                x+=width
        return y+len(rows)*row_height

    def cards(self,y,cards,height=145):
        width=(PAGE_W-2*MARGIN-24)/3
        for i,(title,body) in enumerate(cards):
            x=MARGIN+i*(width+12)
            self.rect((x,y,x+width,y+height),PALE)
            self.text(x+14,y+14,title,17,True,ACCENT,max_width=width-28)
            end=self.wrap(x+14,y+49,body,width-28,13.7)
            assert end <= y+height+3, (title,end,y+height)


def transformed_vertices(e):
    """Measure saved cuboid geometry, independently of revision parameters."""
    x,y,z=np.radians(e.get('rotation',[0,0,0]))
    rx=np.array([[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]])
    ry=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]])
    rz=np.array([[np.cos(z),-np.sin(z),0],[np.sin(z),np.cos(z),0],[0,0,1]])
    a,b=np.array(e['from']),np.array(e['to'])
    points=np.array([[u,v,w] for u in (a[0],b[0]) for v in (a[1],b[1]) for w in (a[2],b[2])])
    origin=np.array(e['origin'])
    return (points-origin)@(rz@ry@rx).T+origin


def chest_projection(models,version):
    elements=es(models,'B-F2',version)
    front=min(transformed_vertices(elements[n])[:,2].min() for n in ('breast_R','breast_L'))
    return float(elements['chest']['from'][2]-front)


def ratio(a,b):
    return num(100*a/(a+b),2)+'：'+num(100*b/(a+b),2)


def build_layout(models,audit,composition):
    d=Layout(); width=PAGE_W-2*MARGIN
    measures={(c,v):measure(models,c,v) for c in ('B-M2','B-F2') for v in ('v10','v11')}
    def single(code,key):
        assert np.isclose(measures[(code,'v10')][key],measures[(code,'v11')][key],atol=1e-8)
        return num(measures[(code,'v11')][key])
    def dims(code,version,name):
        return dimensions(models,code,version,name)
    def section(code,version,name):
        e=box_size(es(models,code,version)[name]); return num(e[0])+' × '+num(e[2])
    def value(code,version,name,axis):
        return float(box_size(es(models,code,version)[name])[axis])
    def change(a,b):
        return num(a)+' → '+num(b)
    def changed_count(code):
        old,new=(es(models,code,v) for v in ('v10','v11'))
        return sum(old[k]!=new[k] for k in old)
    def fixed_rows(code):
        m=measures[(code,'v11')]
        return [('項目','v10＝v11（u）'),('肩支点Y',single(code,'shoulder')),
                ('上腕軸／前腕軸',single(code,'upper')+' / '+single(code,'forearm')+'（'+ratio(m['upper'],m['forearm'])+'）'),
                ('上腕箱長／前腕箱長',single(code,'upper_box')+' / '+single(code,'forearm_box')),
                ('太もも長／すね長',single(code,'thigh')+' / '+single(code,'shin')+'（'+ratio(m['thigh'],m['shin'])+'）'),
                ('膝境界Y',single(code,'knee')),('足裏Y／全高','0 / '+single(code,'height'))]
    assert changed_count('B-M2')==1 and changed_count('B-F2')==3
    projections={v:chest_projection(models,v) for v in ('v10','v11')}
    breast_shift=np.array(es(models,'B-F2','v11')['breast_R']['origin'])-np.array(es(models,'B-F2','v10')['breast_R']['origin'])

    d.start('B-M2 / B-F2｜男女素体の修正・統合版 v11','01  最新レビュー版v10を修正元とする、採用前の次版')
    d.text(MARGIN,112,'腰だけを小さくし、女性胸の前への出幅を抑える',21,True,max_width=width)
    d.wrap(MARGIN,153,'肩・腕脚の長さ比、上腕の細化、男性前腕と指の太化は反映済み。v11ではその形を引き継ぎ、腰の段差と女性胸の納まりを調整する。',width,15.4)
    d.image(FIG/'v11-overview.png',(MARGIN,238,PAGE_W-MARGIN,690))
    d.cards(710,[('直接の修正元','GitHub 61f2b41 のv10。v08 Bからの後続修正を継承する。'),
                 ('腰だけを縮小','太ももの寸法を固定し、腰との外側・前後の段差を残す。'),
                 ('胸の納まり','2.1u箱と下向き角度を保ち、胸郭からの出幅を減らす。')],142)
    nav=[(2,'男性全身'),(3,'女性全身'),(6,'開き手'),(8,'女性胸'),(10,'腰と脚'),(12,'実測寸法')]
    for i,(page,label) in enumerate(nav):
        x=MARGIN+i*width/6
        d.rect((x,882,x+width/6-8,960),PALE)
        d.text(x+12,892,f'{page:02d}',23,True,ACCENT)
        d.text(x+12,930,label,12.6,True)
        d.link((x,882,x+width/6-8,960),page=page-1)
    d.wrap(MARGIN,997,'最初は2頁（男性）→3頁（女性）。4-5頁の黒輪郭で全体を比較し、8頁の胸と10-11頁の腰・太ももの接合を確認する。',width,15.1,color=SECOND)
    d.text(MARGIN,1111,'48：52は試作の目安を継承。寸法・形の採用は未確定。',16,True,ACCENT,max_width=width)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜腕を下ろした3方向','02-03  列：正面・真横・斜め前 / 上段：修正前v10 / 下段：修正後v11')
        d.image(FIG/f'{code}-full-body-comparison.png',(24,103,PAGE_W-24,1005))
        if code=='B-M2':
            cards=[('男性にも腰を反映','腰の幅・奥行きを縮小。高さ1.5uと位置は固定。'),
                   ('太ももはそのまま','外側と前後に段差を残す。腰との上下隙間は0u。'),
                   ('反映済みを維持','肩・腕・指・脚長はv10の値。二重に変更しない。')]
        else:
            cards=[('胸の出幅','胸郭側へ0.8u後退。2.1u箱と下向き角度を保持。'),
                   ('腰とくびれ','腰だけを縮小。胴幅5.0uは維持して幅差を弱める。'),
                   ('反映済みを維持','肩・上腕・指・脚長はv10の値。全高も固定。')]
        d.cards(1026,cards,108)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜黒一色の輪郭','04-05  全身図と同じ原本・投影 / 色と陰影を外して比較')
        d.image(FIG/f'{code}-silhouette-comparison.png',(24,103,PAGE_W-24,1005))
        if code=='B-M2':
            cards=[('肩・首・腕','v10の肩位置と腕断面を保持。胴腕間の余白を確認。'),
                   ('腰と太もも','外側・前後に各0.2uの段差。付け根の接触を維持。'),
                   ('脚の配分','すねは太ももより長い。腰位置・足裏・全高は固定。')]
        else:
            cards=[('くびれ','胴幅は維持。腰と胴の横幅差を0.7→0.3uへ。'),
                   ('胸の量感','真横・斜めで胸の前への出幅が小さくなったか。'),
                   ('腰から脚','太ももの太さは同じ。段差と上下の接続を確認。')]
        d.cards(1026,cards,108)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜開き手の5本を確認','06-07  v10で反映済みの指太化を維持 / 左右を同じ倍率で比較')
        d.image(FIG/f'{code}-open-hands-comparison.png',(24,103,PAGE_W-24,640))
        d.text(MARGIN,665,'太化済みの断面を保持し、再度は太くしない（u）',20,True,max_width=width)
        rows=[('箱（左右共通）','長さX：v10 → v11','断面Y × Z：v10 → v11')]
        for label,name in (('人差し・中・薬・小指','hand_R_index'),('親指','hand_R_thumb')):
            a=box_size(es(models,code,'v10')[name]); b=box_size(es(models,code,'v11')[name])
            rows.append((label,f'{num(a[0])} → {num(b[0])}',f'{num(a[1])} × {num(a[2])} → {num(b[1])} × {num(b[2])}'))
        d.table(711,[220,185,width-405],rows,46,14.5)
        d.cards(875,[('5本の分離','4指と親指の間に背景が残り、それぞれを判別できるか。'),
                    ('付け根を固定','指の長さ・向き・根元、親指の支点と掌への接続を維持。'),
                    ('同じ原本を継承','開き手と腕を下ろした手の両方で、指の箱はv10と同一。')],144)
        d.wrap(MARGIN,1055,'短めの掌と長めの指による開き手を保持。親指は掌の上側・手首寄りに接続したまま。v10で断面変更済みのため、今回の原本差分に指は含めない。',width,14.5,color=SECOND)

    d.start('B-F2｜胸を胸郭に沿わせ、出幅を抑える','08  小型化済みの胸箱を保持 / 胴をさらに絞らず、くびれを弱める')
    d.image(FIG/'B-F2-torso-comparison.png',(24,103,PAGE_W-24,790))
    width_triplet=lambda v:' / '.join(num(value('B-F2',v,n,0)) for n in ('chest','abdomen','pelvis'))
    differences=lambda v:' / '.join(num(value('B-F2',v,n,0)-value('B-F2',v,'abdomen',0)) for n in ('chest','pelvis'))
    rows=[('実測値（u）','v10','v11'),
          ('胸郭から前への最大出幅',num(projections['v10']),num(projections['v11'])),
          ('左右の胸箱 X × Y × Z',dims('B-F2','v10','breast_R'),dims('B-F2','v11','breast_R')),
          ('胸郭／胴／腰の横幅',width_triplet('v10'),width_triplet('v11')),
          ('胸郭−胴／腰−胴の幅差',differences('v10'),differences('v11'))]
    d.table(810,[300,237,width-537],rows,39,14)
    d.wrap(MARGIN,1027,f'胸の箱と支点をともにZ+{num(breast_shift[2])}uだけ胸郭側へ移す。X回転-35°と2.1uの大きさは保持。正面の手前の辺と二面、真横・斜めの連続した輪郭を確認する。',width,14.6,color=SECOND)
    d.text(MARGIN,1124,'出幅は回転後の最前点から胸郭前面までを、原本の座標で測定。',14.4,True,ACCENT,max_width=width)

    d.start('B-M2｜反映済みの腕の量感を引き継ぐ','09  上腕細化・前腕太化はv10で反映済み / 支点・長さ・断面を保持')
    d.image(FIG/'B-M2-arms-comparison.png',(24,103,PAGE_W-24,790))
    arm_diff=lambda v:' / '.join(num(value('B-M2',v,'arm_R_upper',a)-value('B-M2',v,'arm_R_lower',a)) for a in (0,2))
    rows=[('断面の比較（u）','v10','v11'),
          ('上腕：幅X × 奥行Z',section('B-M2','v10','arm_R_upper'),section('B-M2','v11','arm_R_upper')),
          ('前腕：幅X × 奥行Z',section('B-M2','v10','arm_R_lower'),section('B-M2','v11','arm_R_lower')),
          ('肘での全幅差／奥行差',arm_diff('v10'),arm_diff('v11'))]
    d.table(810,[300,237,width-537],rows,40,14.2)
    d.wrap(MARGIN,997,'前腕を中心に太さを増したv10の形を保持する。一定断面の箱を用い、上腕との片側段差は幅0.05u・奥行き0.10u。肘から前腕だけが急に膨らまないことを確認する。',width,14.6,color=SECOND)
    d.text(MARGIN,1105,'腕軸4.08：4.42u＝48：52。実箱長も上腕4.38u＜前腕4.42u。',14.5,True,ACCENT,max_width=width)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜腰だけを小さくする','10-11  正面・真横・斜め前 / 太ももの太さは固定 / 外側・前後の段差を残す')
        d.image(FIG/f'{code}-pelvis-comparison.png',(24,103,PAGE_W-24,790))
        old,new=(es(models,code,v) for v in ('v10','v11'))
        def outside(e): return e['leg_R_thigh']['to'][0]-e['pelvis']['to'][0]
        def depth_step(e): return (box_size(e['leg_R_thigh'])[2]-box_size(e['pelvis'])[2])/2
        def gap(e): return e['pelvis']['from'][1]-e['leg_R_thigh']['to'][1]
        rows=[('寸法・接続（u）','v10','v11'),
              ('腰：幅 × 高さ × 奥行き',dims(code,'v10','pelvis'),dims(code,'v11','pelvis')),
              ('太もも1本：幅 × 長さ × 奥行き',dims(code,'v10','leg_R_thigh'),dims(code,'v11','leg_R_thigh')),
              ('外側の段差／前後の段差（各片側）',num(outside(old))+' / '+num(depth_step(old)),num(outside(new))+' / '+num(depth_step(new))),
              ('腰下面と太もも上面の上下隙間',num(gap(old)),num(gap(new)))]
        d.table(810,[330,222,width-552],rows,40,13.7)
        d.wrap(MARGIN,1030,'太ももの幅・奥行き・長さと支点を維持し、腰のX/Z寸法だけを中央から縮める。腰高1.5uと位置は同じ。腰と太ももの外端・前後面を揃えず、接触部分を残す。',width,14.5,color=SECOND)
        d.text(MARGIN,1124,'腰Y範囲 '+single(code,'pelvis_bottom')+'〜'+single(code,'pelvis_top')+'u。足を除く脚の48：52もそのまま。',14.3,True,ACCENT,max_width=width)

    d.start('実変更と保持した寸法｜男性 B-M2','12  保存原本から再測定 / 単位u・16u = 1m / 左右は同寸法')
    d.text(MARGIN,113,f'今回変えたのは腰の{changed_count("B-M2")}箱',21,True)
    rows=[('変更箱','v10：X × Y × Z（u）','v11：X × Y × Z（u）'),
          ('腰',dims('B-M2','v10','pelvis'),dims('B-M2','v11','pelvis'))]
    d.table(158,[265,254,width-519],rows,54,15)
    d.wrap(MARGIN,303,'腰の幅と奥行きを変更。Y上下端・中心位置・支点は同じ。太もも、腕、指はv10から完全に引き継ぎ、重ねて細化・太化・延長を行わない。',width,15,color=SECOND)
    d.text(MARGIN,416,'保持した位置・長さ',20,True)
    d.table(460,[360,width-360],fixed_rows('B-M2'),46,14.7)
    d.text(MARGIN,866,'48：52の測り方',20,True)
    d.wrap(MARGIN,909,'腕の比率は肩→肘、肘→手首の支点間距離で測る。上腕箱には肩側の接続用0.3uが含まれるため、軸長比と箱の実長比は同一ではない。箱の実長でも上腕＜前腕。脚の比率は太もも箱とすね箱の長さで、足箱を除く。',width,15,color=SECOND)
    d.text(MARGIN,1064,'頭1箱・細い首・胸郭／胴／腰3箱・片脚3箱、全27箱を保持。',15,True,ACCENT,max_width=width)
    d.text(MARGIN,1111,'48：52は採用前の試作値。確定比率にはしていない。',15,True,ACCENT,max_width=width)

    d.start('実変更と保持した寸法｜女性 B-F2','13  保存原本から再測定 / 胸の小型化・胴幅調整はv10の反映済み値を保持')
    d.text(MARGIN,113,f'今回変えたのは腰1箱＋胸2箱＝{changed_count("B-F2")}箱',21,True)
    old,new=(es(models,'B-F2',v) for v in ('v10','v11'))
    pivot=lambda e:' / '.join(num(v,6) for v in e['breast_R']['origin'])
    rows=[('変更項目（u）','v10','v11'),
          ('腰：X × Y × Z',dims('B-F2','v10','pelvis'),dims('B-F2','v11','pelvis')),
          ('胸の箱：X × Y × Z',dims('B-F2','v10','breast_R'),dims('B-F2','v11','breast_R')),
          ('右胸支点：X / Y / Z',pivot(old),pivot(new)),
          ('胸郭から前への最大出幅',num(projections['v10'],6),num(projections['v11'],6))]
    d.table(158,[265,254,width-519],rows,46,13.6)
    d.wrap(MARGIN,416,'胸の両箱と支点を同じ0.8uだけ後退させる。左胸の支点Xは右の鏡像。胸の回転X=-35°、胴幅5.0u、肩・手・太ももを維持する。全29箱の構成は同じ。',width,14.6,color=SECOND)
    d.text(MARGIN,538,'保持した位置・長さ',20,True)
    d.table(580,[360,width-360],fixed_rows('B-F2'),43,14.5)
    d.wrap(MARGIN,971,'上腕軸3.84u＜前腕軸4.16u、実箱長4.14u＜4.16u。足を除く脚は太もも5.568u＜すね6.032u。肩と膝を再移動せず、腰・足裏・全高も固定する。',width,14.7,color=SECOND)
    d.text(MARGIN,1083,'胸郭6.4u・胴5.0uを維持。腰5.3uにして幅差を抑える。',15,True,ACCENT,max_width=width)
    d.text(MARGIN,1123,'胸箱の追加縮小はせず、胸郭への納まりを調整した比較。',14.5,True,ACCENT,max_width=width)

    d.start('修正元・編集原本・確認範囲','14  男女性別 × 開き手／腕を下ろした自然手 = 編集可能な原本4点')
    d.text(MARGIN,112,'今回使った修正元',20,True)
    d.text(MARGIN,154,'v10 / GitHub main照合時点',16,True,ACCENT)
    d.text(MARGIN,188,SOURCE_COMMIT,14,True,max_width=width)
    d.wrap(MARGIN,227,'起点v08 Bからのv09・v10を継承。v10の編集原本4点を直接修正し、反映済みの肩・腕脚・指の変更を二重にかけない。v10以前は比較履歴として保持する。',width,14.6,color=SECOND)
    d.rect((MARGIN,323,PAGE_W-MARGIN,379),PALE)
    d.text(MARGIN+14,340,'GitHubの固定コミットから修正元v10の比較PDFを開く',16,True,ACCENT)
    d.link((MARGIN,323,PAGE_W-MARGIN,379),uri=SOURCE_URL)
    d.text(MARGIN,418,'編集可能なBlockbench原本',20,True)
    rows=[('ファイル','用途')]
    for code in ('B-M2','B-F2'):
        for pose,label in (('open','開き手・Tポーズ'),('relaxed_down','腕を下ろした全身比較')):
            rows.append((Path(models[(code,'v11',pose)]['path']).name,label))
    d.table(461,[470,width-470],rows,40,13.7)
    d.text(MARGIN,702,'確認状態を分けて記録',20,True)
    rows=[('項目','状態／記録'),('原本の静止形状','独立数値検査合格。numeric-audit.json'),
          ('原本・画像・PDFの対応','ハッシュ照合。描画・組版台帳に記録'),
          ('PDF全14頁','全頁を描画。最終の目視検版は刊行記録に記載'),
          ('GitHub固定版の再取得','保存後の結果を刊行記録へ記載'),
          ('Blockbenchアプリ','実開き未確認'),('採用・リグ・アニメ・MOD','未実施。今回の静止比較とは別の確認')]
    d.table(745,[230,width-230],rows,42,13.8)
    d.text(MARGIN,1080,'最初に見る順：2頁（男性）→3頁（女性）→8・10・11頁（接続）。',15.2,True,ACCENT,max_width=width)
    assert len(d.pages)==PAGE_COUNT
    return d


def subset_font(path,text,destination):
    face=TTFont(path,fontNumber=0)
    sub=subset.Subsetter(options=subset.Options(retain_gids=True))
    sub.populate(text=text); sub.subset(face); face.save(destination); face.close()


def image_for_pdf(path,box,maximum_dpi=300):
    path=Path(path); source=path.read_bytes(); rect=fitz.Rect(box)
    with Image.open(path) as img:
        original=img.size
        points_per_pixel=min(rect.width/img.width,rect.height/img.height)
        printed=(img.width*points_per_pixel,img.height*points_per_pixel)
        factor=min(1.0,points_per_pixel*maximum_dpi/72.0)
        target=tuple(max(1,math.floor(v*factor)) for v in original)
        if target!=original:
            reduced=img.resize(target,Image.Resampling.LANCZOS)
            buffer=io.BytesIO(); reduced.save(buffer,format='PNG',optimize=True); embedded=buffer.getvalue()
        else:
            embedded=source
    left=rect.x0+(rect.width-printed[0])/2; top=rect.y0+(rect.height-printed[1])/2
    record={'source_file':str(path.relative_to(ROOT)),'source_sha256':hashlib.sha256(source).hexdigest(),
            'source_dimensions_px':list(original),'embedded_dimensions_px':list(target),
            'embedded_png_sha256':hashlib.sha256(embedded).hexdigest(),'layout_box_points':list(rect),
            'printed_box_points':[left,top,left+printed[0],top+printed[1]],
            'printed_dimensions_points':list(printed),'effective_dpi':[target[i]*72/printed[i] for i in range(2)],
            'maximum_dpi':maximum_dpi,'resampled':target!=original,'source_file_modified':False}
    assert sha256(path)==record['source_sha256']
    return embedded,record


def render_pdf(layout,models,audit,output,proof_dir,manifest_path,composition_path,maximum_dpi=300):
    embeddings=[]
    with tempfile.TemporaryDirectory(prefix='liferp-v11-fonts-') as tmp:
        fonts={}
        for name,path in (('regular',REGULAR),('bold',BOLD)):
            target=Path(tmp)/(name+'.otf'); subset_font(path,'\n'.join(layout.texts),target); fonts[name]=target
        doc=fitz.open()
        for number,ops in enumerate(layout.pages,1):
            page=doc.new_page(width=PAGE_W,height=PAGE_H)
            for name,path in fonts.items(): page.insert_font(fontname='CJK'+name,fontfile=str(path))
            for op in ops:
                kind=op['kind']
                if kind=='rect': page.draw_rect(fitz.Rect(op['box']),color=op['stroke'],fill=op['fill'],width=op['width'])
                elif kind=='line': page.draw_line(op['start'],op['end'],color=op['color'],width=op['width'])
                elif kind=='text': page.insert_text((op['x'],op['y']+op['size']*.92),op['text'],fontname='CJK'+op['font'],fontsize=op['size'],color=op['color'])
                elif kind=='image':
                    embedded,record=image_for_pdf(op['path'],op['box'],maximum_dpi)
                    page.insert_image(fitz.Rect(record['printed_box_points']),stream=embedded,keep_proportion=False)
                    embeddings.append({'page':number,**record})
        for page,ops in zip(doc,layout.pages):
            for op in ops:
                if op['kind']=='link':
                    if op['page'] is not None: page.insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(op['box']),'page':op['page'],'to':fitz.Point(0,0)})
                    else: page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(op['box']),'uri':op['uri']})
        doc.set_metadata({'title':'LifeRP 01-01 | 男女素体の修正・統合版 v11','author':'LifeRP design',
                          'subject':'v10から腰のみ縮小、女性胸の出幅を調整。反映済みの肩・腕脚比率・指太化を保持。同縮尺3方向と接合拡大。',
                          'keywords':'LifeRP,B-M2,B-F2,v11,Blockbench,pre-adoption'})
        doc.set_toc([[1,title,i+1] for i,title in enumerate(layout.titles)])
        output.parent.mkdir(parents=True,exist_ok=True); doc.save(output,garbage=4,deflate=True); doc.close()
    proof_dir.mkdir(parents=True,exist_ok=True); failures=[]; pages=[]
    with fitz.open(output) as doc:
        assert len(doc)==PAGE_COUNT
        for i,page in enumerate(doc):
            page.get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False).save(proof_dir/f'page-{i+1:02d}.png')
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    for span in line['spans']:
                        box=fitz.Rect(span['bbox'])
                        if not (0<=box.x0 and 0<=box.y0 and box.x1<=PAGE_W and box.y1<=PAGE_H):
                            failures.append({'page':i+1,'text':span['text'],'bbox':list(box)})
            pages.append({'page':i+1,'title':layout.titles[i],'images':len(page.get_images()),
                          'figure_files':[Path(op['path']).name for op in layout.pages[i] if op['kind']=='image'],
                          'text_characters':len(page.get_text()),'fonts':[f[3] for f in page.get_fonts()]})
        extracted='\n'.join(page.get_text() for page in doc)
        for phrase in ('全身','黒一色','くびれ','実開き未確認','採用前','48：52','5.5','2.65','0.8225'):
            assert phrase in extracted, phrase
    assert not failures,failures
    assert sum(p['images'] for p in pages)==len(FIGURE_NAMES)
    sheet=Image.new('RGB',(1263,5*596),'#dfe6eb')
    for i in range(PAGE_COUNT):
        im=Image.open(proof_dir/f'page-{i+1:02d}.png').convert('RGB'); im.thumbnail((421,596),Image.Resampling.LANCZOS)
        sheet.paste(im,((i%3)*421,(i//3)*596))
    sheet.save(proof_dir/'all-pages.png')
    report={'pdf':str(output.relative_to(ROOT)),'pages':PAGE_COUNT,'size_bytes':output.stat().st_size,
            'sha256':sha256(output),'page_format':'A3 portrait','page_points':[PAGE_W,PAGE_H],
            'fonts':'Noto Sans CJK JP Regular/Bold; retain_gids=True','rendered_pages':PAGE_COUNT,
            'model_sha256':{f'{c}/{v}/{p}':m['sha256'] for (c,v,p),m in models.items()},
            'figure_sha256':{name:sha256(FIG/name) for name in FIGURE_NAMES},
            'pdf_image_embedding':{'maximum_dpi':maximum_dpi,'original_figure_files_unchanged':True,
                                   'embedded_image_count':len(embeddings),'images':embeddings},
            'numeric_audit_sha256':sha256(V11/'numeric-audit.json'),'numeric_audit_pass':audit['pass'],
            'render_manifest_sha256':sha256(manifest_path),'composition_report_sha256':sha256(composition_path),
            'page_coverage':pages,'text_bounds_failures':failures,'visual_review':'required after generation',
            'first_review_pages':[2,3],'source_commit':SOURCE_COMMIT,'blockbench_application':'実開き未確認',
            'github_fixed_commit_retrieval':'保存後に刊行記録で検証'}
    (V11/'proof').mkdir(exist_ok=True)
    (V11/'proof/pdf-generation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('pdf','pages','size_bytes','sha256','numeric_audit_pass')},ensure_ascii=False,indent=2))


def main():
    p=argparse.ArgumentParser(); p.add_argument('--proof-dir',type=Path,required=True)
    p.add_argument('--render-manifest',type=Path,default=V11/'render-manifest.json')
    p.add_argument('--composition-report',type=Path,default=V11/'proof/figure-composition.json')
    p.add_argument('--image-max-dpi',type=int,default=300); args=p.parse_args()
    models,audit,composition=load_sources(args.render_manifest,args.composition_report)
    layout=build_layout(models,audit,composition)
    render_pdf(layout,models,audit,V11/'review.pdf',args.proof_dir.resolve(),args.render_manifest,args.composition_report,args.image_max_dpi)


if __name__=='__main__':
    main()
