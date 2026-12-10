#!/usr/bin/env python3
"""Build the thirteen-page v10 review from verified submitted cuboid originals.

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
V10 = ROOT/'v10'
FIG = V10/'figures'
SOURCE_COMMIT = '02b3a24b02d5978a0372fe6106a66d7391708e2e'
REPO_URL = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design'
BASE_PATH = 'docs/experience-design/design-person/01-01/roughs/b-m2-b-f2'
SOURCE_URL = f'{REPO_URL}/blob/{SOURCE_COMMIT}/{BASE_PATH}/v09/review.pdf'
PAGE_W, PAGE_H, PAGE_COUNT, MARGIN = 841.89, 1190.551, 13, 34
INK, SECOND, ACCENT = (.12,.19,.24),(.31,.38,.43),(.12,.39,.47)
LINE, PALE, BG = (.80,.84,.87),(.91,.95,.97),(.98,.985,.99)
REGULAR = Path(os.environ.get('LIFERP_FONT_REGULAR','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'))
BOLD = Path(os.environ.get('LIFERP_FONT_BOLD','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
FIGURE_NAMES = ('v10-overview.png','B-M2-full-body-comparison.png','B-F2-full-body-comparison.png',
                'B-M2-silhouette-comparison.png','B-F2-silhouette-comparison.png',
                'B-M2-open-hands-comparison.png','B-F2-open-hands-comparison.png',
                'B-F2-torso-comparison.png','B-M2-arms-comparison.png','pelvis-roots-comparison.png')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def num(value, digits=4):
    return f'{float(value):.{digits}f}'.rstrip('0').rstrip('.')


def load_sources(manifest_path, composition_path):
    audit = json.loads((V10/'numeric-audit.json').read_text())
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
        for version in ('v09','v10'):
            for pose in ('open','relaxed_down'):
                path = ROOT/version/'models'/f'LifeRP_{code}_{pose}_{version}.bbmodel'
                data = json.loads(path.read_text())
                assert all(isinstance(x,str) for x in data['outliner'])
                models[(code,version,pose)] = {'path':str(path.relative_to(ROOT)), 'sha256':sha256(path),
                    'elements':{e['name']:e for e in data['elements']}}
    # Printed dimensions are identical in the two saved poses; do not infer this
    # from the generator's parameter table.
    for code in ('B-M2','B-F2'):
        for version in ('v09','v10'):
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
        self.text(MARGIN,1170,'LifeRP 01-01 / B-base v10 / 直前のv09原本からの採用前比較',9.5,color=SECOND)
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


def build_layout(models,audit,composition):
    d=Layout(); width=PAGE_W-2*MARGIN
    measures={(c,v):measure(models,c,v) for c in ('B-M2','B-F2') for v in ('v09','v10')}
    def single(code,key):
        assert np.isclose(measures[(code,'v09')][key],measures[(code,'v10')][key],atol=1e-8)
        return num(measures[(code,'v10')][key])
    def box_rows(code,groups):
        return [('箱（左右は同寸法）','v09：X × Y × Z（u）','v10：X × Y × Z（u）')]+[
            (label,dimensions(models,code,'v09',name),dimensions(models,code,'v10',name)) for label,name in groups]

    d.start('B-M2 / B-F2｜腰・手・腕のシルエット v10','01  直前のレビュー版v09を修正元とした採用前の次版')
    d.text(MARGIN,112,'腰を絞り、指の断面と腕の量感を整える',21,True,max_width=width)
    d.wrap(MARGIN,153,'肩位置と腕・脚の48：52を引き継ぎ、指定された箱の幅を調整。女性は胸を小さくし、胴幅を少し広げてくびれを弱める。男性は上腕を絞り、前腕の太さを増す。',width,15.4)
    d.image(FIG/'v10-overview.png',(MARGIN,238,PAGE_W-MARGIN,690))
    d.cards(710,[('直接の修正元','GitHub 02b3a24 のv09。保存された4原本を読み、差分を作る。'),
                 ('全身で確認','男女とも腕を下ろした正面・真横・斜め。同じ縮尺・床線・照明。'),
                 ('必要な接続調整','腰に合わせて太ももの外側面だけを内側へ。脚の長さと支点は維持。')],142)
    nav=[(2,'男性全身'),(3,'女性全身'),(4,'黒い輪郭'),(6,'開き手'),(8,'部分拡大'),(11,'変更寸法')]
    for i,(page,label) in enumerate(nav):
        x=MARGIN+i*width/6
        d.rect((x,882,x+width/6-8,960),PALE)
        d.text(x+12,892,f'{page:02d}',23,True,ACCENT)
        d.text(x+12,930,label,12.6,True)
        d.link((x,882,x+width/6-8,960),page=page-1)
    d.wrap(MARGIN,997,'最初は2頁（男性）→3頁（女性）。4-5頁の黒輪郭でくびれと腕のつながりを比べ、6-7頁の開き手で5本の分離と親指の付け根を確認する。',width,15.1,color=SECOND)
    d.text(MARGIN,1111,'比較PDF・図版・編集原本の次版。採用判断は未確定。',16,True,ACCENT,max_width=width)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜腕を下ろした3方向','02-03  列：正面・真横・斜め前 / 上段：修正前v09 / 下段：修正後v10')
        d.image(FIG/f'{code}-full-body-comparison.png',(24,103,PAGE_W-24,1005))
        if code=='B-M2':
            cards=[('腰','横幅6.4→5.9u。位置・高さ・奥行きは同じ。'),
                   ('腕の量感','上腕を絞り、前腕を太くする。肘での幅差も小さく。'),
                   ('維持した形','肩位置、腕と脚の長さ比、首・頭・足はv09のまま。')]
        else:
            cards=[('胸とくびれ','胸2箱を縮小。胴4.6→5.0u、腰6.2→5.7u。'),
                   ('上腕','断面2.2×2.2→2.0×2.0u。肩支点と腕の長さは維持。'),
                   ('全身の確認','腰を細くした後も、胸・胴・腰の差が強まっていないか。')]
        d.cards(1026,cards,108)
    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜黒一色の輪郭','04-05  全身図と同じ投影 / 色・陰影・内部境界を外して比較')
        d.image(FIG/f'{code}-silhouette-comparison.png',(24,103,PAGE_W-24,1005))
        if code=='B-M2':
            cards=[('肩と首','上腕を細くして、肩まわりの量感がもたつかないか。'),
                   ('肘から手首','前腕だけが膨らまず、上腕から手へつながるか。'),
                   ('腰から脚','太もも付け根が腰の外へ出ず、上下に隙間がないか。')]
        else:
            cards=[('くびれ','胸・胴・腰の幅差が小さくなり、曲線が強まっていないか。'),
                   ('胸の量感','側面と斜めで小さくした胸の突出量を確認。'),
                   ('腕と胴','上腕を絞った後も、肩のつながりと腕胴間の余白を見る。')]
        d.cards(1026,cards,108)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜開き手の5本を確認','06-07  左右の手を同倍率で拡大 / 指の長さ・向き・付け根はv09と同じ')
        d.image(FIG/f'{code}-open-hands-comparison.png',(24,103,PAGE_W-24,640))
        d.text(MARGIN,665,'指の断面だけを少し太くする（u）',20,True)
        rows=[('箱（左右共通）','長さX：v09 → v10','幅Y × 厚みZ：v09 → v10')]
        for label,name in (('人差し・中・薬・小指','hand_R_index'),('親指','hand_R_thumb')):
            a=box_size(es(models,code,'v09')[name]); b=box_size(es(models,code,'v10')[name])
            rows.append((label,f'{num(a[0])} → {num(b[0])}',f'{num(a[1])} × {num(a[2])} → {num(b[1])} × {num(b[2])}'))
        d.table(711,[220,185,width-405],rows,46,14.5)
        d.cards(875,[('5本の分離','指の間に背景が残り、親指を含めて5本を見分けられるか。'),
                    ('親指の接続','親指の支点は固定。掌から浮かずにつながる形を確認。'),
                    ('自然手も照合','下ろした手も同じ寸法に変更し、新しい指同士の交差を検査。')],144)
        note=('男性の4指は幅0.38→0.42u、厚み0.54→0.60u。掌の箱は変えず、5指の中心線と扇状の向きを保持。' if code=='B-M2' else
              '女性の4指は幅0.36→0.38u、厚み0.50→0.55u。自然手の親指と人差し指が触れ合わない範囲で、親指幅を0.45uに調整。')
        d.wrap(MARGIN,1055,note,width,14.5,color=SECOND)

    d.start('B-F2｜胸を小さくし、くびれを弱める','08  同じ付け根と下向き回転 / 胴をさらに絞らず、横幅の差を抑える')
    d.image(FIG/'B-F2-torso-comparison.png',(24,103,PAGE_W-24,820))
    rows=[('幅・形（u）','v09','v10'),('胸郭／胴／腰の横幅','6.4 / 4.6 / 6.2','6.4 / 5.0 / 5.7'),
          ('胸郭−胴／腰−胴の幅差','1.8 / 1.6','1.4 / 0.7'),('左右の胸箱','2.4 × 2.4 × 2.4','2.1 × 2.1 × 2.1')]
    d.table(838,[300,237,width-537],rows,39,14)
    d.wrap(MARGIN,1016,'胸の左右2箱は背面の付け根を固定して縮小。X回転-35°を保ち、正面から手前の辺と二面、真横から下向き、斜めから胸郭への接続を確認する。',width,14.6,color=SECOND)
    d.text(MARGIN,1119,'胸郭の箱は維持。胴幅を0.4u広げ、腰幅を0.5u狭めた比較。',14.6,True,ACCENT,max_width=width)

    d.start('B-M2｜前腕を太くし、肘の段差を抑える','09  肩・肘・手首の支点を維持 / 腕の長さはv09から維持')
    d.image(FIG/'B-M2-arms-comparison.png',(24,103,PAGE_W-24,790))
    rows=[('断面の比較（u）','v09','v10'),('上腕：幅X × 奥行Z','2.4 × 2.4','2.1 × 2.1'),
          ('前腕：幅X × 奥行Z','1.8 × 1.7','2.0 × 1.9'),('肘での全幅差／奥行差','0.6 / 0.7','0.1 / 0.2')]
    d.table(810,[300,237,width-537],rows,40,14.2)
    d.wrap(MARGIN,997,'前腕は一定の断面を持つ箱のまま。上腕より幅・奥行きをわずかに小さくし、肘に大きな出っ張りを作らない。手首で掌へ移る片側の段差は0.1u。',width,14.6,color=SECOND)
    d.text(MARGIN,1100,'腕軸4.08：4.42u＝48：52。肩位置・肘位置・手首位置はv09と一致。',14.5,True,ACCENT,max_width=width)

    d.start('男女共通｜腰と太ももの付け根を合わせる','10  腰は横幅だけ縮小 / 太ももの外側面を最小限連動させる')
    d.image(FIG/'pelvis-roots-comparison.png',(24,103,PAGE_W-24,645))
    rows=[('寸法・位置（u）','男性 B-M2：v09 → v10','女性 B-F2：v09 → v10'),
          ('腰の横幅','6.4 → 5.9','6.2 → 5.7'),('太もも1本の横幅','3.0 → 2.75','2.9 → 2.65'),
          ('腰／太ももの外端X','±3.2 → ±2.95','±3.1 → ±2.85'),
          ('腰の下端／上端Y','13.3 / 14.8（同じ）','12.7 / 14.2（同じ）')]
    d.table(669,[260,257,width-517],rows,43,14.2)
    d.cards(914,[('外端を一致','左右の太ももの外側面を各0.25uだけ内側へ。腰から張り出さない。'),
                 ('脚の支点は固定','太ももの内側面と支点、上下端、奥行きはv09のまま。'),
                 ('脚長比も固定','太もも：すね＝48：52。膝の高さ、すねと足の箱は維持。')],154)
    d.text(MARGIN,1105,'腰下端と太もも上端は同じY座標。接続のために箱や面を追加しない。',14.5,True,ACCENT,max_width=width)

    d.start('変更した箱の寸法｜男性 B-M2','11  保存原本から再測定 / 単位u・16u = 1m / 左右の寸法は同じ')
    d.text(MARGIN,113,'全17箱の変更を6組で記録',21,True)
    groups=[('腰（1箱）','pelvis'),('太もも（左右2箱）','leg_R_thigh'),('上腕（左右2箱）','arm_R_upper'),
            ('前腕（左右2箱）','arm_R_lower'),('人差し・中・薬・小（左右8箱）','hand_R_index'),('親指（左右2箱）','hand_R_thumb')]
    d.table(158,[265,254,width-519],box_rows('B-M2',groups),50,14)
    d.wrap(MARGIN,532,'X・Y・Zは各箱の回転前の寸法。腕の長軸はY、指の長軸はX。開き手と腕を下ろした自然手で同じ寸法を適用している。全箱の座標差分はchanged-boxes.csvとmetrics.jsonに記録。',width,14.6,color=SECOND)
    d.text(MARGIN,646,'維持した位置・長さ（v09＝v10）',20,True)
    rows=[('項目','男性 B-M2の値（u）')]
    for label,key in [('肩支点Y','shoulder'),('上腕軸／前腕軸',None),('上腕箱長／前腕箱長',None),('太もも長／すね長',None),('膝境界Y','knee'),('全高','height')]:
        if key: value=single('B-M2',key)
        elif label.startswith('上腕軸'): value=single('B-M2','upper')+' / '+single('B-M2','forearm')+'（48：52）'
        elif label.startswith('上腕箱'): value=single('B-M2','upper_box')+' / '+single('B-M2','forearm_box')
        else: value=single('B-M2','thigh')+' / '+single('B-M2','shin')+'（48：52）'
        rows.append((label,value))
    d.table(692,[360,width-360],rows,43,14.7)
    d.wrap(MARGIN,1035,'頭・首・胸郭・胴・掌・すね・足は箱データを維持。すべての箱のUUID、支点、回転、素材、UV、並びを引き継ぐ。上腕と前腕の軸長比は肩→肘→手首の支点間で測る。',width,14.5,color=SECOND)

    d.start('変更した箱の寸法｜女性 B-F2','12  保存原本から再測定 / 単位u・16u = 1m / 左右の寸法は同じ')
    d.text(MARGIN,113,'全18箱の変更を7組で記録',21,True)
    groups=[('腰（1箱）','pelvis'),('胴（1箱）','abdomen'),('胸の左右2箱','breast_R'),('太もも（左右2箱）','leg_R_thigh'),
            ('上腕（左右2箱）','arm_R_upper'),('人差し・中・薬・小（左右8箱）','hand_R_index'),('親指（左右2箱）','hand_R_thumb')]
    d.table(158,[265,254,width-519],box_rows('B-F2',groups),47,14)
    d.wrap(MARGIN,557,'胸の2箱は付け根を支点として2.4→2.1uに縮小。支点はX=±1.4、Y=20.318801985、Z=-0.9u、回転はX=-35°のまま。胴は横幅だけ4.6→5.0uとする。',width,14.6,color=SECOND)
    d.text(MARGIN,668,'維持した位置・長さ（v09＝v10）',20,True)
    rows=[('項目','女性 B-F2の値（u）'),('肩支点Y',single('B-F2','shoulder')),
          ('上腕軸／前腕軸',single('B-F2','upper')+' / '+single('B-F2','forearm')+'（48：52）'),
          ('上腕箱長／前腕箱長',single('B-F2','upper_box')+' / '+single('B-F2','forearm_box')),
          ('太もも長／すね長',single('B-F2','thigh')+' / '+single('B-F2','shin')+'（48：52）'),
          ('膝境界Y',single('B-F2','knee')),('全高',single('B-F2','height'))]
    d.table(710,[360,width-360],rows,41,14.7)
    d.wrap(MARGIN,1035,'頭・首・胸郭・前腕・掌・すね・足は箱データを維持。全身の箱数は29箱のまま。男性27箱とともに、箱の分割や形の置き換えは行っていない。',width,14.5,color=SECOND)

    d.start('修正元・編集原本・確認範囲','13  男女性別 × 開き手／腕を下ろした自然手 = 編集可能な原本4点')
    d.text(MARGIN,112,'今回使った修正元',20,True)
    d.text(MARGIN,154,'v09 / GitHub main照合時点',16,True,ACCENT)
    d.text(MARGIN,188,SOURCE_COMMIT,14,True,max_width=width)
    d.wrap(MARGIN,227,'直前のレビュー原本はv09。肩位置と腕・脚の48：52は反映済みのため、そのまま引き継いだ。v09の原本・図版・比較冊子を保持し、v10を別版として追加する。',width,14.6,color=SECOND)
    d.rect((MARGIN,323,PAGE_W-MARGIN,379),PALE)
    d.text(MARGIN+14,340,'GitHubの固定コミットから修正元v09の比較PDFを開く',16,True,ACCENT)
    d.link((MARGIN,323,PAGE_W-MARGIN,379),uri=SOURCE_URL)
    d.text(MARGIN,418,'編集可能なBlockbench原本',20,True)
    rows=[('ファイル','用途')]
    for code in ('B-M2','B-F2'):
        for pose,label in (('open','開き手・Tポーズ'),('relaxed_down','腕を下ろした全身比較')):
            rows.append((Path(models[(code,'v10',pose)]['path']).name,label))
    d.table(461,[470,width-470],rows,40,13.7)
    d.text(MARGIN,702,'確認状態を分けて記録',20,True)
    rows=[('項目','状態／記録'),('原本の静止形状','独立数値検査合格。numeric-audit.json'),
          ('原本・画像・PDFの対応','原本と図版のハッシュを照合。描画・組版台帳に記録'),
          ('PDF全13頁','全頁を描画。最終の目視検版は刊行記録に記載'),
          ('GitHub固定版の再取得','保存後の結果を刊行記録へ記載'),
          ('Blockbenchアプリ','実開き未確認'),('採用・リグ・アニメ・MOD','未実施。今回の静止比較とは別の確認')]
    d.table(745,[230,width-230],rows,42,13.8)
    d.text(MARGIN,1080,'最初に見る順：2頁（男性）→3頁（女性）→4-5頁（黒輪郭）。',15.2,True,ACCENT,max_width=width)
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
    with tempfile.TemporaryDirectory(prefix='liferp-v10-fonts-') as tmp:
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
        doc.set_metadata({'title':'LifeRP 01-01 | 腰・手・腕のシルエット v10 比較','author':'LifeRP design',
                          'subject':'直前のv09原本からの差分。腕を下ろした3方向、黒輪郭、開き手、部分接合、変更箱の寸法。',
                          'keywords':'LifeRP,B-M2,B-F2,v10,Blockbench,pre-adoption'})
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
        for phrase in ('全身','黒一色','くびれ','実開き未確認','採用前','48：52','5.9','2.65'):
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
            'numeric_audit_sha256':sha256(V10/'numeric-audit.json'),'numeric_audit_pass':audit['pass'],
            'render_manifest_sha256':sha256(manifest_path),'composition_report_sha256':sha256(composition_path),
            'page_coverage':pages,'text_bounds_failures':failures,'visual_review':'required after generation',
            'first_review_pages':[2,3],'source_commit':SOURCE_COMMIT,'blockbench_application':'実開き未確認',
            'github_fixed_commit_retrieval':'保存後に刊行記録で検証'}
    (V10/'proof').mkdir(exist_ok=True)
    (V10/'proof/pdf-generation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('pdf','pages','size_bytes','sha256','numeric_audit_pass')},ensure_ascii=False,indent=2))


def main():
    p=argparse.ArgumentParser(); p.add_argument('--proof-dir',type=Path,required=True)
    p.add_argument('--render-manifest',type=Path,default=V10/'render-manifest.json')
    p.add_argument('--composition-report',type=Path,default=V10/'proof/figure-composition.json')
    p.add_argument('--image-max-dpi',type=int,default=300); args=p.parse_args()
    models,audit,composition=load_sources(args.render_manifest,args.composition_report)
    layout=build_layout(models,audit,composition)
    render_pdf(layout,models,audit,V10/'review.pdf',args.proof_dir.resolve(),args.render_manifest,args.composition_report,args.image_max_dpi)


if __name__=='__main__':
    main()
