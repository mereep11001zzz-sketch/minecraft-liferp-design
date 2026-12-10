#!/usr/bin/env python3
"""Build the fifteen-page v12 review from verified submitted cuboid originals.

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
V12 = ROOT/'v12'
FIG = V12/'figures'
SOURCE_COMMIT = 'a975d880d90d763bf01179d1d96b00afae0843ad'
REPO_URL = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design'
BASE_PATH = 'docs/experience-design/design-person/01-01/roughs/b-m2-b-f2'
SOURCE_URL = f'{REPO_URL}/blob/{SOURCE_COMMIT}/{BASE_PATH}/v11/review.pdf'
PAGE_W, PAGE_H, PAGE_COUNT, MARGIN = 841.89, 1190.551, 15, 34
INK, SECOND, ACCENT = (.12,.19,.24),(.31,.38,.43),(.12,.39,.47)
LINE, PALE, BG = (.80,.84,.87),(.91,.95,.97),(.98,.985,.99)
REGULAR = Path(os.environ.get('LIFERP_FONT_REGULAR','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'))
BOLD = Path(os.environ.get('LIFERP_FONT_BOLD','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
FIGURE_NAMES = ('v12-overview.png','B-M2-full-body-comparison.png','B-F2-full-body-comparison.png',
                'B-M2-silhouette-comparison.png','B-F2-silhouette-comparison.png',
                'B-M2-open-hands-comparison.png','B-F2-open-hands-comparison.png',
                'B-F2-torso-comparison.png','B-M2-arms-comparison.png','B-F2-arms-comparison.png',
                'B-M2-pelvis-comparison.png','B-F2-pelvis-comparison.png')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def num(value, digits=4):
    return f'{float(value):.{digits}f}'.rstrip('0').rstrip('.')


def load_sources(manifest_path, composition_path):
    audit = json.loads((V12/'numeric-audit.json').read_text())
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
        for version in ('v11','v12'):
            for pose in ('open','relaxed_down'):
                path = ROOT/version/'models'/f'LifeRP_{code}_{pose}_{version}.bbmodel'
                data = json.loads(path.read_text())
                assert all(isinstance(x,str) for x in data['outliner'])
                models[(code,version,pose)] = {'path':str(path.relative_to(ROOT)), 'sha256':sha256(path),
                    'elements':{e['name']:e for e in data['elements']}}
    # Printed dimensions are identical in the two saved poses; do not infer this
    # from the generator's parameter table.
    for code in ('B-M2','B-F2'):
        for version in ('v11','v12'):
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
        self.text(MARGIN,1170,'LifeRP 01-01 / B-base v12 / 直前のv11原本からの採用前比較',9.5,color=SECOND)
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
    measures={(c,v):measure(models,c,v) for c in ('B-M2','B-F2') for v in ('v11','v12')}
    def dims(code,version,name):return dimensions(models,code,version,name)
    def section(code,version,name):
        e=box_size(es(models,code,version)[name]);return num(e[0])+' × '+num(e[2])
    def val(code,version,name,axis):return float(box_size(es(models,code,version)[name])[axis])
    def change(a,b):return num(a)+' → '+num(b)
    def changed_count(code,pose='open'):
        old,new=(es(models,code,v,pose) for v in ('v11','v12'))
        return sum(old[k]!=new[k] for k in old)
    def changed_pair(code,key):return change(measures[(code,'v11')][key],measures[(code,'v12')][key])
    def fixed(code,key):
        a,b=(measures[(code,v)][key] for v in ('v11','v12'))
        assert np.isclose(a,b,atol=1e-8)
        return num(b)
    def width_depth(code,v,n):return num(val(code,v,n,0))+' / '+num(val(code,v,n,2))
    projection={v:chest_projection(models,v) for v in ('v11','v12')}
    breast=es(models,'B-F2','v12')['breast_R']

    d.start('B-M2 / B-F2｜最終レビュー反映 v12','01  直前のv11編集原本を引き継ぐ、採用前の次版')
    d.text(MARGIN,112,'胴と太ももを再配分し、胸・腰・腕を統合する',21,True,max_width=width)
    d.wrap(MARGIN,153,'今回の統合指示を反映。全高・膝・足元を保ち、胴の短縮分を太ももの付け根側へ移す。胴と腰の境目、女性の胸の立方体、男女共通の腕の長さ比を同じ原本で比べる。',width,15.0)
    d.image(FIG/'v12-overview.png',(MARGIN,250,PAGE_W-MARGIN,690))
    d.cards(710,[('胴 −1.0u / 腿 ＋1.0u','腰は高さ1.5uのまま上へ。膝とすね、足裏、全高は固定。'),
                 ('胸郭幅6.4u × 0.5','女性は左右1個ずつ、一辺3.2uの立方体。薄くしない。'),
                 ('腕の関節間50：50','肩と手首を固定し、上腕を延長。男女の断面差は保持。')],142)
    nav=[(2,'男性全身'),(3,'女性全身'),(6,'胴・腰・腿'),(8,'女性の胸'),(9,'男女の腕'),(11,'開き手')]
    for i,(page,label) in enumerate(nav):
        x=MARGIN+i*width/6
        d.rect((x,882,x+width/6-8,960),PALE)
        d.text(x+12,892,f'{page:02d}',23,True,ACCENT)
        d.text(x+12,930,label,12.6,True)
        d.link((x,882,x+width/6-8,960),page=page-1)
    d.wrap(MARGIN,997,'最初は2頁（男性）→3頁（女性）。4-5頁で黒い輪郭を比較し、6-10頁の拡大で寸法と接続を確認する。全体と部分図は同じ編集原本から描画。',width,15.1,color=SECOND)
    d.text(MARGIN,1111,'修正元：a975d88 のv11。採用前の比較。Codex起動・MOD実装は行わない。',15,True,ACCENT,max_width=width)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜腕を下ろした3方向','02-03  列：正面・真横・斜め前 / 上段：修正前v11 / 下段：修正後v12')
        d.image(FIG/f'{code}-full-body-comparison.png',(24,103,PAGE_W-24,1005))
        if code=='B-M2':
            cards=[('胴から太ももへ','胴−1.0u、太もも＋1.0u。腰の高さは1.5u。'),
                   ('胴と腰の境目','幅と奥行きに差をつけ、前と横で別の箱に見せる。'),
                   ('上腕を少し延長','関節軸4.25：4.25u。男性の前腕の太さは保持。')]
        else:
            cards=[('胸は3.2u立方体','胸郭幅6.4uの半分。取り付け位置と回転で納める。'),
                   ('胴は短く、広めに','胴幅5.7uへ。腰との境目を出し、くびれを控えめに。'),
                   ('上腕を少し延長','関節軸4：4u。女性の腕断面と開き手は保持。')]
        d.cards(1026,cards,108)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜黒一色の輪郭','04-05  全身図と同じ原本・投影 / 同じalphaを黒に置換し、輪郭を比較')
        d.image(FIG/f'{code}-silhouette-comparison.png',(24,103,PAGE_W-24,1005))
        cards=[('胴と腰','正面と真横で幅・奥行きの段差が読めるか。'),
               ('腰と太もも','腰は小さいまま上方へ移動。付け根の隙間は0u。'),
               ('首・腕・脚','肩と首の位置、胴腕間の余白、膝と全高を確認。')]
        d.cards(1026,cards,108)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜胴 −1.0u ＝ 太もも ＋1.0u','06-07  腰の高さ1.5u、膝・すね・足裏を保ち、上下の配分と胴・腰の境目を調整')
        d.image(FIG/f'{code}-pelvis-comparison.png',(24,103,PAGE_W-24,833))
        old,new=(es(models,code,v) for v in ('v11','v12'))
        rows=[('実測寸法（u）','v11','v12'),
              ('胴の高さ / 太ももの長さ',num(box_size(old['abdomen'])[1])+' / '+num(box_size(old['leg_R_thigh'])[1]),num(box_size(new['abdomen'])[1])+' / '+num(box_size(new['leg_R_thigh'])[1])),
              ('胴の幅 / 奥行き',width_depth(code,'v11','abdomen'),width_depth(code,'v12','abdomen')),
              ('腰の幅 / 奥行き',width_depth(code,'v11','pelvis'),width_depth(code,'v12','pelvis')),
              ('腰下面Y / 膝Y',num(old['pelvis']['from'][1])+' / '+num(old['leg_R_shin']['to'][1]),num(new['pelvis']['from'][1])+' / '+num(new['leg_R_shin']['to'][1]))]
        d.table(850,[314,230,width-544],rows,39,13.6)
        d.wrap(MARGIN,1064,'胴の上端と胸郭を固定し、下端を1.0u上げる。腰の箱全体と太ももの上端も同量だけ上へ。胴と腰は前後・左右に各0.2uの段差、腰と太ももの上下隙間は0u。',width,14.1,color=SECOND)

    d.start('B-F2｜胸郭幅6.4uに対し、一辺3.2uの立方体','08  左右それぞれ1箱 / 薄くせず、取り付け位置と下向き回転で納める')
    d.image(FIG/'B-F2-torso-comparison.png',(24,103,PAGE_W-24,790))
    rows=[('実測値（u）','v11','v12'),
          ('胸郭の横幅',num(val('B-F2','v11','chest',0)),num(val('B-F2','v12','chest',0))),
          ('左右それぞれの箱 X × Y × Z',dims('B-F2','v11','breast_R'),dims('B-F2','v12','breast_R')),
          ('一辺 / 胸郭幅',num(val('B-F2','v11','breast_R',0)/val('B-F2','v11','chest',0)),num(val('B-F2','v12','breast_R',0)/val('B-F2','v12','chest',0))),
          ('回転X / 前への最大出幅',num(es(models,'B-F2','v11')['breast_R']['rotation'][0])+'° / '+num(projection['v11']),num(breast['rotation'][0])+'° / '+num(projection['v12']))]
    d.table(810,[314,230,width-544],rows,40,13.6)
    d.wrap(MARGIN,1030,'正面は手前の辺を挟んだ二面、真横・斜めは胸郭への接続を確認する。左右の箱の間隔は0.2u。箱の外側は胸郭から各0.1u張り出す。無地の面に描画だけの継ぎ目は加えていない。',width,14.5,color=SECOND)
    d.text(MARGIN,1124,'立方体の一辺は3軸とも胸郭幅の半分。支点・角度・出幅は保存原本から測定。',14.0,True,ACCENT,max_width=width)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜腕の共通比率と太さ','09-10  肩→肘と肘→手首の距離を50：50へ / 男女の断面差は保持')
        d.image(FIG/f'{code}-arms-comparison.png',(24,103,PAGE_W-24,760))
        old,new=(measures[(code,v)] for v in ('v11','v12'))
        rows=[('実測値（u）','v11','v12'),
              ('上腕軸 / 前腕軸',num(old['upper'])+' / '+num(old['forearm']),num(new['upper'])+' / '+num(new['forearm'])),
              ('関節間の長さ比',ratio(old['upper'],old['forearm']),ratio(new['upper'],new['forearm'])),
              ('上腕箱長 / 前腕箱長',num(old['upper_box'])+' / '+num(old['forearm_box']),num(new['upper_box'])+' / '+num(new['forearm_box'])),
              ('上腕断面 X × Z',section(code,'v11','arm_R_upper'),section(code,'v12','arm_R_upper')),
              ('前腕断面 X × Z',section(code,'v11','arm_R_lower'),section(code,'v12','arm_R_lower'))]
        d.table(785,[314,230,width-544],rows,37,13.8)
        d.wrap(MARGIN,1029,'50：50は保存原本の支点間距離。上腕箱は肩側へ0.3u重なるため、箱そのものの長さ比は '+ratio(new['upper_box'],new['forearm_box'])+'。箱長と関節間の長さを混同しない。',width,14.2,color=SECOND)
        d.text(MARGIN,1124,'肩と手首を固定。掌・5指・親指支点はそのまま。男性と女性の太さは揃えない。',13.9,True,ACCENT,max_width=width)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜開き手の5本と親指の支点','11-12  短めの掌・長めの指、反映済みの断面を保持 / 左右を同じ倍率で比較')
        d.image(FIG/f'{code}-open-hands-comparison.png',(24,103,PAGE_W-24,640))
        d.text(MARGIN,665,'掌と指の寸法を再測定（u）',20,True,max_width=width)
        rows=[('箱（左右共通）','長さX：v11 → v12','断面Y × Z：v11 → v12')]
        for label,name in (('掌','hand_R_palm'),('人差し・中・薬・小指','hand_R_index'),('親指','hand_R_thumb')):
            a=box_size(es(models,code,'v11')[name]);b=box_size(es(models,code,'v12')[name])
            rows.append((label,f'{num(a[0])} → {num(b[0])}',f'{num(a[1])} × {num(a[2])} → {num(b[1])} × {num(b[2])}'))
        d.table(711,[220,185,width-405],rows,45,14.0)
        d.cards(925,[('5本を見分ける','4指と親指の間に背景が残る。長さと開く向きは維持。'),
                    ('親指の支点','掌の上側・手首寄りの付け根と接続を動かさない。'),
                    ('二重に太くしない','指の断面は反映済み。掌と指は原本の値を継承。')],135)
        d.text(MARGIN,1100,'開き手と腕を下ろした手の両方で、掌・指の形状と配置を保持。',15,True,ACCENT,max_width=width)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜寸法表と保持条件','13-14  保存した4編集原本を再読込して測定 / 16u = 1m、1ブロック = 1m')
        d.text(MARGIN,113,'主な箱寸法：幅X × 高さY × 奥行きZ（u）',20,True,max_width=width)
        rows=[('部位','v11','v12')]
        for label,name in (('胸郭','chest'),('胴','abdomen'),('腰','pelvis'),('太もも（片側）','leg_R_thigh'),('すね（片側）','leg_R_shin'),('足先（片側）','leg_R_foot'),('上腕（片側）','arm_R_upper'),('前腕（片側）','arm_R_lower')):
            rows.append((label,dims(code,'v11',name),dims(code,'v12',name)))
        if code=='B-F2':rows.append(('胸の立方体（片側）',dims(code,'v11','breast_R'),dims(code,'v12','breast_R')))
        end=d.table(160,[230,272,width-502],rows,42,13.6)
        y=end+37;d.text(MARGIN,y,'保持した位置と構成',20,True)
        fixedrows=[('項目','v11 = v12'),('肩支点Y / 腕の関節間合計',fixed(code,'shoulder')+' / '+fixed(code,'arm_total')+'u'),
                   ('膝Y / 足裏Y / 全高',fixed(code,'knee')+' / 0 / '+fixed(code,'height')+'u'),
                   ('腰の箱の高さ / 首の高さ','1.5 / '+fixed(code,'neck_height')+'u'),
                   ('箱の構成','頭・首・胸郭・胴・腰、片脚3箱、掌1箱＋5指')]
        end=d.table(y+43,[330,width-330],fixedrows,39,13.5)
        d.wrap(MARGIN,end+29,'今回の差分は胴、腰の高さ位置、左右太ももの上端、腕の長さ配分'+('、女性の胸2箱' if code=='B-F2' else '')+'。変更箱は'+str(changed_count(code))+'箱。頭・首・胸郭、膝以下と全高は保持し、箱の追加や面取りは行わない。',width,14.3,color=SECOND)
        d.text(MARGIN,1124,'脚の48：52へ戻すための膝移動は行わない。採用前の寸法と形を比較する資料。',14,True,ACCENT,max_width=width)

    d.start('修正元・編集原本・確認範囲','15  男女 × 開き手／腕を下ろした自然手 = 編集可能なBlockbench原本4点')
    d.text(MARGIN,112,'直接の修正元：GitHub main のv11',20,True)
    d.text(MARGIN,154,SOURCE_COMMIT,14,True,ACCENT,max_width=width)
    d.wrap(MARGIN,195,'起点v08 Bからv09・v10・v11へ続く編集原本を引き継ぐ。今回の統合指示で置き換えられた旧条件は再適用しない。v11以前の編集原本・図版・PDFは比較履歴として保持する。',width,14.6,color=SECOND)
    d.rect((MARGIN,298,PAGE_W-MARGIN,354),PALE)
    d.text(MARGIN+14,315,'GitHubの固定コミットから修正元v11の比較PDFを開く',16,True,ACCENT)
    d.link((MARGIN,298,PAGE_W-MARGIN,354),uri=SOURCE_URL)
    d.text(MARGIN,391,'編集可能なBlockbench原本',20,True)
    rows=[('ファイル','用途')]
    for code in ('B-M2','B-F2'):
        for pose,label in (('open','開き手・Tポーズ'),('relaxed_down','腕を下ろした全身比較')):
            rows.append((Path(models[(code,'v12',pose)]['path']).name,label))
    d.table(434,[470,width-470],rows,40,13.7)
    d.text(MARGIN,681,'確認状態を分けて記録',20,True)
    rows=[('項目','状態／記録'),('原本の静止形状','独立数値検査合格。numeric-audit.json'),
          ('原本・画像・PDFの対応','ハッシュ照合。描画・組版台帳に記録'),
          ('PDF全15頁','全頁を描画。目視検版は刊行記録に記載'),
          ('GitHub固定版の再取得','保存後の結果を刊行記録へ記載'),
          ('Blockbenchアプリ','実開き未確認'),('採用・リグ・アニメ・MOD','未実施。今回の静止比較とは別の確認')]
    d.table(723,[230,width-230],rows,42,13.8)
    d.wrap(MARGIN,1043,'最初に見る順：2頁（男性）→3頁（女性）→6-10頁（胴・腰・太もも・胸・腕）。開き手は11-12頁、寸法一覧は13-14頁。',width,15.1,bold=True,color=ACCENT)
    assert len(d.pages)==PAGE_COUNT
    return d


def subset_font(path,text,destination):
    face=TTFont(path,fontNumber=0)
    sub=subset.Subsetter(options=subset.Options(retain_gids=True))
    sub.populate(text=text); sub.subset(face); face.save(destination); face.close()


def image_for_pdf(path,box,maximum_dpi=190):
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


def render_pdf(layout,models,audit,output,proof_dir,manifest_path,composition_path,maximum_dpi=190):
    embeddings=[]
    with tempfile.TemporaryDirectory(prefix='liferp-v12-fonts-') as tmp:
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
        doc.set_metadata({'title':'LifeRP 01-01 | 男女素体 最終レビュー反映 v12','author':'LifeRP design',
                          'subject':'v11から胴短縮と太もも延長、胴腰の段差、3.2u胸立方体、男女共通の腕比率を反映。同縮尺3方向と寸法比較。',
                          'keywords':'LifeRP,B-M2,B-F2,v12,Blockbench,pre-adoption'})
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
        for phrase in ('全身','黒一色','くびれ','実開き未確認','採用前','50：50','3.2','1.5','太もも'):
            assert phrase in ''.join(extracted.split()), phrase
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
            'numeric_audit_sha256':sha256(V12/'numeric-audit.json'),'numeric_audit_pass':audit['pass'],
            'render_manifest_sha256':sha256(manifest_path),'composition_report_sha256':sha256(composition_path),
            'page_coverage':pages,'text_bounds_failures':failures,'visual_review':'required after generation',
            'first_review_pages':[2,3],'source_commit':SOURCE_COMMIT,'blockbench_application':'実開き未確認',
            'github_fixed_commit_retrieval':'保存後に刊行記録で検証'}
    (V12/'proof').mkdir(exist_ok=True)
    (V12/'proof/pdf-generation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('pdf','pages','size_bytes','sha256','numeric_audit_pass')},ensure_ascii=False,indent=2))


def main():
    p=argparse.ArgumentParser(); p.add_argument('--proof-dir',type=Path,required=True)
    p.add_argument('--render-manifest',type=Path,default=V12/'render-manifest.json')
    p.add_argument('--composition-report',type=Path,default=V12/'proof/figure-composition.json')
    p.add_argument('--image-max-dpi',type=int,default=190); args=p.parse_args()
    models,audit,composition=load_sources(args.render_manifest,args.composition_report)
    layout=build_layout(models,audit,composition)
    render_pdf(layout,models,audit,V12/'review.pdf',args.proof_dir.resolve(),args.render_manifest,args.composition_report,args.image_max_dpi)


if __name__=='__main__':
    main()
