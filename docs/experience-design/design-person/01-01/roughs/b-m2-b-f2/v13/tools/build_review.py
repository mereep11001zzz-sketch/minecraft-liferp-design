#!/usr/bin/env python3
"""Build the v13 review from the submitted .bbmodel geometry and exact UV data.

All 336 cube faces are remeasured here, independently of the UV generation
script. Complete texels, touched texels and fractional UV footprints are kept
separate. Embedded CJK subsets retain glyph IDs for reliable PDF rendering.
"""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import math
import os
import shutil
import struct
import tempfile
import zlib
from pathlib import Path

import fitz
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
V13 = ROOT / 'v13'
FIG = V13 / 'figures'
SOURCE_COMMIT = '68b182958adf3c4fba3b974786761c19cfea1fc6'
BB_COMMIT = 'a9603c8f144de07ef2fad03102fe0ef648ff014e'
REPO = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design'
BASE = 'docs/experience-design/design-person/01-01/roughs/b-m2-b-f2'
PAGE_W, PAGE_H, MARGIN = 841.89, 1190.551, 34
INK, SECOND, ACCENT = (.12,.19,.24), (.31,.38,.43), (.12,.39,.47)
LINE, PALE, BG = (.80,.84,.87), (.91,.95,.97), (.98,.985,.99)
WARM = (1,.951,.881)
REGULAR = Path(os.environ.get('LIFERP_FONT_REGULAR','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'))
BOLD = Path(os.environ.get('LIFERP_FONT_BOLD','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
CODES = ('B-M2','B-F2')
FACES = ('north','east','south','west','up','down')
FIGURES = [f'{c}-{suffix}.png' for suffix in
           ('width-comparison','full-body-plain-checker','torso-plain-checker','hands-plain-checker') for c in CODES]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def num(x, digits=6):
    return f'{float(x):.{digits}f}'.rstrip('0').rstrip('.')


def pair(values):
    return ' × '.join(num(v) for v in values)


def counts(a,b):
    lo,hi=sorted((float(a),float(b)))
    return max(0,math.floor(hi+1e-8)-math.ceil(lo-1e-8)), max(0,math.ceil(hi-1e-8)-math.floor(lo+1e-8))


def dimensions(e):
    return [b-a for a,b in zip(e['from'],e['to'])]


def face_dimensions(e,face):
    w,h,d=dimensions(e)
    return (w,h) if face in ('north','south') else ((d,h) if face in ('east','west') else (w,d))


def load_models():
    models,rows,checks={},{},[]
    geometry_keys=('name','uuid','type','from','to','origin','rotation','inflate','stretch','rescale')
    for code in CODES:
        rows[code]=[]
        for pose in ('open','relaxed_down'):
            old_path=ROOT/'v12/models'/f'LifeRP_{code}_{pose}_v12.bbmodel'
            old=json.loads(old_path.read_text())
            for look in ('plain','checker'):
                path=V13/'models'/f'LifeRP_{code}_{pose}_{look}_v13.bbmodel'
                data=json.loads(path.read_text())
                assert len(old['elements'])==len(data['elements'])
                assert old['outliner']==data['outliner']
                assert data['meta']['model_format']=='free' and data['meta']['box_uv'] is False
                for before,after in zip(old['elements'],data['elements']):
                    for key in geometry_keys:
                        if before['name']=='abdomen' and key in ('from','to'):
                            assert before[key][1:]==after[key][1:]
                        else:
                            assert before.get(key)==after.get(key),(code,pose,look,before['name'],key)
                    assert after.get('box_uv') is False and after.get('autouv')==0
                    if after['name']=='abdomen':
                        assert math.isclose(dimensions(after)[0],5.3 if code=='B-M2' else 5.1,abs_tol=1e-8)
                        assert math.isclose(after['from'][0]+after['to'][0],before['from'][0]+before['to'][0],abs_tol=1e-8)
                models[(code,pose,look)]={'path':path,'data':data,'sha256':digest(path),'source_path':old_path,'source_sha256':digest(old_path)}
        current=models[(code,'open','plain')]['data']
        for e in current['elements']:
            for face in FACES:
                uv=e['faces'][face]['uv']
                size=face_dimensions(e,face)
                footprint=(abs(uv[2]-uv[0]),abs(uv[3]-uv[1]))
                assert all(math.isclose(a,b,abs_tol=1e-8) for a,b in zip(size,footprint)),(code,e['name'],face,size,uv)
                a,b=counts(uv[0],uv[2]),counts(uv[1],uv[3])
                row={'code':code,'element':e['name'],'face':face,'size_u':size,'footprint_px':footprint,
                     'uv':uv,'complete_cells':[a[0],b[0]],'touched_cells':[a[1],b[1]],'uuid':e['uuid']}
                rows[code].append(row)
                for pose in ('open','relaxed_down'):
                    for look in ('plain','checker'):
                        other=next(x for x in models[(code,pose,look)]['data']['elements'] if x['uuid']==e['uuid'])
                        assert other['faces'][face]['uv']==uv
                        assert all(math.isclose(a,b,abs_tol=1e-8) for a,b in zip(dimensions(e),dimensions(other)))
        for pose in ('open','relaxed_down'):
            p,c=(models[(code,pose,x)]['data'] for x in ('plain','checker'))
            for pe,ce in zip(p['elements'],c['elements']):
                assert {k:v for k,v in pe.items() if k!='faces'}=={k:v for k,v in ce.items() if k!='faces'}
                assert all(pe['faces'][f]['uv']==ce['faces'][f]['uv'] for f in FACES)
        for _,m in ((k,v) for k,v in models.items() if k[0]==code):
            for t in m['data']['textures']:
                im=Image.open(io.BytesIO(base64.b64decode(t['source'].split(',',1)[1])))
                assert im.size==(t['uv_width'],t['uv_height'])
        checks.append({'code':code,'cube_count':len(current['elements']),'face_count':len(rows[code]),
                       'density_1u_1px':True,'material_pose_uv_identity':True,'non_abdomen_geometry_retained':True})
    assert sum(len(x) for x in rows.values())==336
    return models,rows,checks


class Layout:
    def __init__(self):
        self.pages,self.titles,self.texts=[],[],[]
        self.fonts={'regular':fitz.Font(fontfile=str(REGULAR)),'bold':fitz.Font(fontfile=str(BOLD))}

    @property
    def page(self):return self.pages[-1]

    def rect(self,box,fill=None,stroke=None,width=1):
        self.page.append({'kind':'rect','box':list(box),'fill':fill,'stroke':stroke,'width':width})

    def line(self,start,end,color=LINE,width=1):
        self.page.append({'kind':'line','start':start,'end':end,'color':color,'width':width})

    def text(self,x,y,text,size=15,bold=False,color=INK,max_width=None):
        text=str(text); font=self.fonts['bold' if bold else 'regular']
        if max_width is not None:
            while font.text_length(text,fontsize=size)>max_width and size>8.5:size-=.25
        assert x+font.text_length(text,fontsize=size)<=PAGE_W-15,(text,x,size)
        assert 0<=y<=PAGE_H-12,(text,y)
        self.page.append({'kind':'text','x':x,'y':y,'text':text,'size':size,'font':'bold' if bold else 'regular','color':color})
        self.texts.append(text)

    def wrap(self,x,y,text,width,size=15,bold=False,color=INK,leading=1.55):
        font=self.fonts['bold' if bold else 'regular'];lines=[]
        for para in text.split('\n'):
            line=''
            for char in para:
                if line and char not in '。、，．！？）」』】' and font.text_length(line+char,fontsize=size)>width:
                    lines.append(line);line=char
                else:line+=char
            lines.append(line)
        for i,line in enumerate(lines):self.text(x,y+i*size*leading,line,size,bold,color)
        return y+len(lines)*size*leading

    def image(self,path,box):self.page.append({'kind':'image','path':str(path),'box':list(box)})

    def link(self,box,page=None,uri=None):self.page.append({'kind':'link','box':list(box),'page':page,'uri':uri})

    def start(self,title,section):
        self.pages.append([]);self.titles.append(title)
        self.rect((0,0,PAGE_W,PAGE_H),BG)
        self.text(MARGIN,21,section,11.3,True,ACCENT,max_width=PAGE_W-2*MARGIN)
        self.text(MARGIN,47,title,24,True,max_width=PAGE_W-2*MARGIN)
        self.line((MARGIN,88),(PAGE_W-MARGIN,88))

    def table(self,y,widths,rows,row_height=38,size=13):
        assert math.isclose(sum(widths),PAGE_W-2*MARGIN,abs_tol=.1)
        for row_i,row in enumerate(rows):
            top=y+row_i*row_height
            self.rect((MARGIN,top,PAGE_W-MARGIN,top+row_height),PALE if row_i==0 else ((1,1,1) if row_i%2 else (.95,.965,.975)),LINE,.6)
            x=MARGIN
            for col,w in zip(row,widths):
                self.text(x+9,top+10,col,size,row_i==0,max_width=w-18);x+=w
        return y+len(rows)*row_height


def select_row(rows,code,element,face='north'):
    return next(x for x in rows[code] if x['element']==element and x['face']==face)


def sample(d,row,x,y,w,h):
    """Draw clipped texel cells from exact face intervals; no higher density."""
    u0,v0,u1,v1=row['uv'];lo_u,hi_u=sorted((u0,u1));lo_v,hi_v=sorted((v0,v1))
    scale=min(w/(hi_u-lo_u),h/(hi_v-lo_v));rw=(hi_u-lo_u)*scale;rh=(hi_v-lo_v)*scale
    for u in range(math.floor(lo_u),math.ceil(hi_u)):
        for v in range(math.floor(lo_v),math.ceil(hi_v)):
            a,b=max(u,lo_u),min(u+1,hi_u);c,e=max(v,lo_v),min(v+1,hi_v)
            if b<=a or e<=c:continue
            fill=(.31,.40,.45) if (u+v)%2 else (.82,.88,.90)
            d.rect((x+(a-lo_u)*scale,y+(c-lo_v)*scale,x+(b-lo_u)*scale,y+(e-lo_v)*scale),fill)
    d.rect((x,y,x+rw,y+rh),None,ACCENT,1.5)
    d.text(x,y+rh+10,f"占有 {pair(row['footprint_px'])} px",12,True)
    d.text(x,y+rh+31,f"完全 {pair(row['complete_cells'])} / 交差 {pair(row['touched_cells'])} セル",11.7,color=SECOND)
    return y+rh+54


def build_layout(models,rows,assets):
    d=Layout();width=PAGE_W-2*MARGIN
    d.start('B-M2 / B-F2｜胴幅とUVの仕上げ v13','01  v12保存点68b1829から、残っている2点だけを反映')
    d.text(MARGIN,117,'胴を腰より少し細くし、全336面の密度を確かめる',21,True,max_width=width)
    d.wrap(MARGIN,164,'変更する形は胴の横幅だけ。男女の腰・太もも・胸・腕・手を引き継ぎ、同じ編集原本の無地と1pxチェック柄を比較する。顔や服は描き込まない。',width,15.8)
    d.table(265,[250,262,width-512],[('部位・単位u','男性 B-M2','女性 B-F2'),('胴幅 v12 → v13','5.9 → 5.3','5.7 → 5.1'),('腰幅（維持）','5.5','5.3'),('胴に対する腰の張り出し','左右各0.1','左右各0.1'),('胴の高さ × 奥行き（維持）','3.2 × 2.8','3.0 × 2.6'),('腰の高さ（維持）','1.5','1.5')],44,15)
    d.text(MARGIN,604,'1m = 16u / 1u = 1px',27,True,ACCENT)
    d.wrap(MARGIN,650,'全6面に、実寸と同じ小数のUV範囲を保存する。面の端で切れる1pxと、完全に入る1pxセルは別に数える。1u未満の指は形を保ち、局所的な高解像度化をしない。',width,16)
    nav=[(2,'男性の胴幅'),(3,'女性の胴幅'),(4,'無地とチェック'),(10,'端数の読み方'),(11,'Box配置'),(15,'全336面の表')]
    for i,(page,label) in enumerate(nav):
        x=MARGIN+(i%3)*(width+15)/3;y=782+(i//3)*108;cw=(width-30)/3
        d.rect((x,y,x+cw,y+88),PALE);d.text(x+15,y+12,f'{page:02d}',25,True,ACCENT)
        d.text(x+65,y+25,label,13.8,True,max_width=cw-80);d.link((x,y,x+cw,y+88),page=page-1)
    d.wrap(MARGIN,1024,'最初に見るのは2頁（男性）→3頁（女性）。4-9頁でチェック柄と無地を照合し、10頁で端数の制約、11-14頁で展開、15-22頁で全ての面の実数値を見る。',width,15.5,color=SECOND)
    d.text(MARGIN,1124,'修正元：68b1829 のv12原本4点。今回も採用前の比較。',14.5,True,ACCENT)

    figure_pages=[('width-comparison','胴幅の前後比較','v12 → v13 / 正面・真横 / 胴の横幅だけを変更'),
                  ('full-body-plain-checker','全身：無地と1pxチェック','同じv13の形・UV / 変えるのはテクスチャのみ'),
                  ('torso-plain-checker','胴・腰：1.5uを丸めず確認','同じ原本の拡大 / 1u間隔の画素と端の部分セルを読む'),
                  ('hands-plain-checker','左右の手：1u未満の面','v12の手を保持 / 開き手の正面と斜め / 指の太さを変更しない')]
    for suffix,title,section in figure_pages:
        for code in CODES:
            sex='成人男性' if code=='B-M2' else '成人女性'
            d.start(f'{code} {sex}｜{title}',section)
            d.image(FIG/f'{code}-{suffix}.png',(MARGIN,105,PAGE_W-MARGIN,1009))
            if suffix=='width-comparison':
                b,a,p=('5.9','5.3','5.5') if code=='B-M2' else ('5.7','5.1','5.3')
                text=f'胴幅 {b} → {a}u、腰幅 {p}u。腰が左右各0.1uだけ外へ出る。真横の奥行きと上下の接合はv12を保つ。'
            elif suffix=='full-body-plain-checker':
                text='全高・膝・すね・足先・胸郭・胸・腕・手の形を保持。チェックの1マスはテクスチャの1px。斜め方向での見かけの縮みとUV伸縮は区別する。'
            elif suffix=='torso-plain-checker':
                r=select_row(rows,code,'pelvis');text=f"腰の正面は {pair(r['size_u'])}u = {pair(r['footprint_px'])}px。完全セル {pair(r['complete_cells'])}、一部でも交差するセル {pair(r['touched_cells'])}。高さを2uに丸めない。"
            else:
                r=select_row(rows,code,'hand_R_index');text=f"人差し指の正面は {pair(r['size_u'])}u。短辺は1px未満のため、完全な1px行を持たない。断面・付け根・向き・親指支点はv12を保持する。"
            d.rect((MARGIN,1030,PAGE_W-MARGIN,1138),PALE)
            d.wrap(MARGIN+15,1047,text,width-30,15.0)

    d.start('1pxを数える｜占有範囲と、完全な画素','10  小数の面を整数化しない / 部分セルは追加の高密度画素ではない')
    d.wrap(MARGIN,113,'面の実寸uとUV占有pxを1対1にする。整数の画像画素は面の境界で切れることがある。「交差セル数」は一部だけ見える画素も含み、「完全セル数」は1px四方が全て入る画素だけを数える。',width,15.3)
    d.table(236,[200,180,190,width-570],[('確認する面','占有px = 実寸u','完全セル 幅×高','交差セル 幅×高')]+[(f'{c} {n}',pair(r['footprint_px']),pair(r['complete_cells']),pair(r['touched_cells'])) for c,n,r in [(c,label,select_row(rows,c,name)) for c in CODES for label,name in [('腰 正面','pelvis'),('人差し指 正面','hand_R_index')]]],43,13)
    d.text(MARGIN,478,'保存されたUV範囲を、そのまま拡大',18,True)
    for i,code in enumerate(CODES):
        x=MARGIN+i*(width+24)/2;cw=(width-24)/2
        d.text(x,522,code+' 腰の正面',15,True,ACCENT)
        sample(d,select_row(rows,code,'pelvis'),x,556,cw-10,126)
        d.text(x,757,code+' 人差し指の正面',15,True,ACCENT)
        sample(d,select_row(rows,code,'hand_R_index'),x,791,cw-10,70)
    d.wrap(MARGIN,957,'例：幅や高さが1.5pxでも、開始位置が小数なら完全な1pxセルが0個になる場合がある。色のサンプリングは可能でも、独立した1px模様をその短辺に描けるわけではない。',width,15.1)
    d.wrap(MARGIN,1058,'首0.8uや指などの1u未満の造形は、Style Guideでいうmixelsの明記済み例外。今回は形を保持する指示を優先し、丸めず、密度も増やさない。',width,14.5,bold=True,color=ACCENT)

    for code in CODES:
        d.start(code+'｜全箱のBox配置UV','11-12  形状の小数寸法を保つ面別UV / 全箱を同じ1u=1pxで配置')
        d.image(assets[code]['atlas'],(MARGIN,108,PAGE_W-MARGIN,1000))
        d.wrap(MARGIN,1023,'展開図は保存原本の6面UVから作成。アトラスの外枠や空き領域の整数サイズは、各面の密度を増やさない。面別UVの小数座標と向きは15-22頁に全件を記載する。',width,15.2)
        d.text(MARGIN,1117,'Box配置の面別UV：box_uv=false / autouv=0',15.5,True,ACCENT)

    for code in CODES:
        d.start(code+'｜腰・指などの展開を拡大','13-14  小数の辺を保持 / 完全な1pxと、端で切れる1pxを区別')
        d.image(assets[code]['nets'],(MARGIN,108,PAGE_W-MARGIN,1015))
        d.wrap(MARGIN,1043,'拡大は印刷上の表示倍率。原本テクスチャの密度は1u=1pxのまま。腰の高さ1.5u、指の1u未満の短辺を切り上げたり、短辺だけ高解像度にしたりしない。',width,15.1)

    for code in CODES:
        cube_count=len(rows[code])//6;q,r=divmod(cube_count,4);batches=[];cursor=0
        for i in range(4):
            count=(q+(i<r))*6;batches.append(rows[code][cursor:cursor+count]);cursor+=count
        for batch_number,batch in enumerate(batches,1):
            d.start(f'{code}｜全6面の寸法・UV {batch_number} / {len(batches)}','15-22  単位uと占有px / 保存値[u0,v0,u1,v1] / 完全セルと交差セル')
            d.wrap(MARGIN,108,'元の箱の軸方向の寸法を使用。回転後の画面投影寸法ではない。上下の面はUVの反転方向も保存値どおり示す。',width,12.3)
            widths=[144,44,90,90,width-528,80,80]
            headers=['箱名','面','実寸u','占有px','保存UV [u0,v0,u1,v1]','完全 幅×高','交差 幅×高']
            top=164;row_h=18 if len(batch)>42 else 20
            d.rect((MARGIN,top,PAGE_W-MARGIN,top+29),PALE,LINE,.6)
            x=MARGIN
            for h,w in zip(headers,widths):d.text(x+6,top+9,h,10.3,True,max_width=w-12);x+=w
            top+=29
            for row_i,r in enumerate(batch):
                is_zero=0 in r['complete_cells'];fill=WARM if is_zero else ((1,1,1) if (row_i//6)%2 else (.948,.965,.975))
                d.rect((MARGIN,top,PAGE_W-MARGIN,top+row_h),fill,None)
                if row_i%6==0:d.line((MARGIN,top),(PAGE_W-MARGIN,top),LINE,.7)
                values=[r['element'],r['face'],pair(r['size_u']),pair(r['footprint_px']),'['+','.join(num(v) for v in r['uv'])+']',pair(r['complete_cells']),pair(r['touched_cells'])]
                x=MARGIN
                for s,w in zip(values,widths):d.text(x+6,top+4,s,10.3,max_width=w-12);x+=w
                top+=row_h
            d.line((MARGIN,top),(PAGE_W-MARGIN,top),LINE,.7)
            d.wrap(MARGIN,1078,'薄い橙色：一軸以上の完全セル数が0。UV占有が0という意味ではない。完全・交差の数は面ごとの値で、隣接面が同じ画像画素に触れる場合がある。全行の和を独立した画素総数とは扱わない。',width,11.5,color=SECOND,leading=1.35)
            d.text(MARGIN,1134,f"本頁 {len(batch)}面 / {code}全{len(rows[code])}面 / 男女合計336面",10.5,True,ACCENT)

    d.start('編集原本・出典・確認範囲','23  同じv13の形とUVを保存 / 採用・実装は別の工程')
    d.text(MARGIN,113,'編集可能な原本は8点',20,True)
    d.wrap(MARGIN,150,'男性・女性それぞれ、開き手と腕を下ろした姿勢を保存。各姿勢には無地とチェック柄の2版がある。同じ姿勢の2版は形とUVが一致し、テクスチャだけが異なる。',width,15.3)
    d.table(245,[220,275,width-495],[('対象','姿勢','表示'),('B-M2 成人男性','open / relaxed_down','plain / checker'),('B-F2 成人女性','open / relaxed_down','plain / checker')],43,14)
    d.text(MARGIN,405,'小数寸法を保つ保存方式',19,True)
    d.wrap(MARGIN,444,'Genericの自動Box UVは、現在の実装では小数辺長を切り捨てて展開する。そのままでは腰1.5uが1px、指の短辺が0pxになる。v13はBoxと同じ配置を各面に明示保存し、box_uv=false・autouv=0で意図しない自動変更を防ぐ。',width,15.0)
    d.wrap(MARGIN,568,'PNGの実ピクセル寸法と、UVの論理寸法を一致させる。面のUV縦横の実長を対応する形状寸法と全件照合し、無地・チェック・2姿勢で同じUVを保持する。',width,14.7)
    sources=[('修正元：GitHub保存点68b1829のv12原本4点',f'{REPO}/tree/{SOURCE_COMMIT}/{BASE}/v12/models'),
             ('Blockbench公式 Minecraft Style Guide', 'https://blockbench.net/wiki/guides/minecraft-style-guide/'),
             ('公式実装：Cube.size / updateUV（固定コミットa9603c8）',f'https://github.com/JannisX11/blockbench/blob/{BB_COMMIT}/js/outliner/types/cube.js'),
             ('公式実装：Generic形式（同じ固定コミット）',f'https://github.com/JannisX11/blockbench/blob/{BB_COMMIT}/js/formats/generic.ts')]
    d.text(MARGIN,671,'出典・修正元',19,True)
    for i,(label,uri) in enumerate(sources):
        y=716+i*38;d.text(MARGIN,y,label,13.5,True,ACCENT,max_width=width);d.link((MARGIN,y,PAGE_W-MARGIN,y+26),uri=uri)
    d.rect((MARGIN,891,PAGE_W-MARGIN,1135),PALE)
    d.text(MARGIN+15,906,'今回の確認と、未実施の項目',17,True,ACCENT)
    d.wrap(MARGIN+15,948,'保存原本の数値・UV・テクスチャ密度、原本由来の静止レンダー、全頁の出力を確認する。目視検版とGitHub固定版の再取得結果は刊行監査に記録する。',width-30,14.6)
    d.wrap(MARGIN+15,1037,'Blockbenchアプリ実開き未確認。採用確定、可動リグ、アニメーション、Codex起動、MOD実装、顔や服の仕上げは今回行わない。',width-30,14.2)
    assert len(d.pages)==23,len(d.pages)
    for i,ops in enumerate(d.pages,1):
        d.pages[-1],saved=ops,d.pages[-1]
        d.line((MARGIN,1158),(PAGE_W-MARGIN,1158),width=.8)
        d.text(MARGIN,1170,'LifeRP 01-01 / B-base v13 / v12から胴幅とUVだけを修正',9.5,color=SECOND)
        d.text(PAGE_W-105,1170,f'{i:02d} / {len(d.pages):02d}',9.5,True,SECOND)
        d.pages[-1]=saved
    return d


def subset_font(path,text,destination):
    face=TTFont(path,fontNumber=0);sub=subset.Subsetter(options=subset.Options(retain_gids=True))
    sub.populate(text=text);sub.subset(face);face.save(destination);face.close()


def image_for_pdf(path,box,max_dpi):
    source=Path(path).read_bytes();rect=fitz.Rect(box)
    with Image.open(io.BytesIO(source)) as im:
        scale=min(rect.width/im.width,rect.height/im.height)
        printed=(im.width*scale,im.height*scale)
        factor=min(1.0,scale*max_dpi/72)
        target=tuple(max(1,round(v*factor)) for v in im.size)
        if target!=im.size:
            buffer=io.BytesIO();im.resize(target,Image.Resampling.LANCZOS).save(buffer,format='PNG',optimize=True);embedded=buffer.getvalue()
        else:embedded=source
        record={'file':str(Path(path).relative_to(ROOT)),'sha256':hashlib.sha256(source).hexdigest(),
                'source_size':list(im.size),'embedded_size':list(target),'max_dpi':max_dpi}
    left=rect.x0+(rect.width-printed[0])/2;top=rect.y0+(rect.height-printed[1])/2
    return embedded,(left,top,left+printed[0],top+printed[1]),record


def png_idat(rgb, width, height):
    """Encode exactly the supplied RGB pixels using lossless PNG row filters."""
    buffer=io.BytesIO()
    Image.frombytes('RGB',(width,height),rgb).save(buffer,format='PNG',optimize=True,compress_level=9)
    png=buffer.getvalue();assert png[:8]==b'\x89PNG\r\n\x1a\n'
    offset=8;parts=[];header=None
    while offset<len(png):
        length=struct.unpack('>I',png[offset:offset+4])[0]
        kind=png[offset+4:offset+8];data=png[offset+8:offset+8+length]
        if kind==b'IHDR':header=struct.unpack('>IIBBBBB',data)
        if kind==b'IDAT':parts.append(data)
        offset+=length+12
    assert header==(width,height,8,2,0,0,0),header
    assert parts
    return b''.join(parts)


def document_pixel_state(doc):
    """Hash decoded image samples and rendered 108dpi pages, not encoded bytes."""
    xrefs=sorted({im[0] for p in doc for im in p.get_images(full=True)})
    images=[]
    for xref in xrefs:
        width=int(doc.xref_get_key(xref,'Width')[1]);height=int(doc.xref_get_key(xref,'Height')[1])
        raw=doc.xref_stream(xref)
        assert int(doc.xref_get_key(xref,'BitsPerComponent')[1])==8
        assert len(raw)==width*height*3,(xref,width,height,len(raw))
        images.append({'xref':xref,'width':width,'height':height,'decoded_rgb_sha256':hashlib.sha256(raw).hexdigest()})
    pages=[]
    for i,p in enumerate(doc):
        pix=p.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False)
        pages.append({'page':i+1,'size':[pix.width,pix.height],'channels':pix.n,
                      'rendered_rgb_sha256':hashlib.sha256(pix.samples).hexdigest(),
                      'text_sha256':hashlib.sha256(p.get_text().encode()).hexdigest()})
    return images,pages


def compress_rgb_candidate(entry):
    """Choose lossless raw/PNG-filtered Deflate, then optimize its Deflate bits."""
    raw,width,height=entry['raw'],entry['width'],entry['height']
    candidates=[('raw_rgb',zlib.compress(raw,9)),('png_predictor_15',png_idat(raw,width,height))]
    kind,encoded=min(candidates,key=lambda x:len(x[1]))
    try:
        import zopfli.zlib as zopfli_zlib
    except ImportError:
        zopfli_zlib=None
    if zopfli_zlib:
        optimized=zopfli_zlib.compress(zlib.decompress(encoded),numiterations=2)
        if len(optimized)<len(encoded):encoded=optimized
    return {'kind':kind,'encoded':encoded,'zopfli_available':bool(zopfli_zlib)}


def lossless_optimize_pdf(output,proof_dir):
    """Optimize lossless Deflate only; prove image samples and page pixels equal.

    The review figures and their already embedded dimensions are never changed.
    This optimization is about the PDF's lossless encoding, not image resolution.
    """
    proof_dir.mkdir(parents=True,exist_ok=True)
    snapshot=proof_dir/'review-before-lossless.pdf';shutil.copy2(output,snapshot)
    source_sha=digest(snapshot);source_size=snapshot.stat().st_size
    doc=fitz.open(snapshot);before_images,before_pages=document_pixel_state(doc)
    assert len(before_pages)==23
    metadata=doc.metadata.copy();toc=doc.get_toc();image_records=[]
    inputs=[{**e,'raw':doc.xref_stream(e['xref'])} for e in before_images]
    with ThreadPoolExecutor(max_workers=4) as pool:
        compressed=list(pool.map(compress_rgb_candidate,inputs))
    for entry,result in zip(before_images,compressed):
        xref=entry['xref'];raw=doc.xref_stream(xref)
        old_encoded=len(doc.xref_stream_raw(xref));encoded=result['encoded']
        if len(encoded)<old_encoded:
            # update_stream(...,compress=False) sets a raw stream; the filter
            # dictionary below tells the PDF reader how to decode these bytes.
            doc.update_stream(xref,encoded,compress=False)
            doc.xref_set_key(xref,'Filter','/FlateDecode')
            parms=f'<< /Predictor 15 /Colors 3 /BitsPerComponent 8 /Columns {entry["width"]} >>' if result['kind']=='png_predictor_15' else '<< >>'
            doc.xref_set_key(xref,'DecodeParms',parms)
            assert doc.xref_stream(xref)==raw,xref
            changed=True
        else:changed=False
        image_records.append({**entry,'source_encoded_bytes':old_encoded,
                              'optimized_encoded_bytes':len(encoded) if changed else old_encoded,
                              'png_predictor_applied':changed and result['kind']=='png_predictor_15',
                              'zopfli_available':result['zopfli_available'],'decoded_samples_equal':True})
    temporary=output.with_name(output.stem+'.lossless.tmp.pdf')
    doc.save(temporary,garbage=4,deflate=False,use_objstms=1,compression_effort=100,no_new_id=True)
    doc.close()
    with fitz.open(temporary) as candidate:
        after_images,after_pages=document_pixel_state(candidate)
        def identity(rows):return sorted((x['width'],x['height'],x['decoded_rgb_sha256']) for x in rows)
        assert identity(before_images)==identity(after_images),'Decoded image pixels changed'
        assert before_pages==after_pages,'Full-page rendering or extracted text changed'
        assert candidate.metadata==metadata,'PDF metadata changed'
        assert candidate.get_toc()==toc,'Bookmarks changed'
    assert temporary.stat().st_size<source_size,'Lossless optimization did not reduce size'
    assert temporary.stat().st_size<12_500_000,'PDF exceeds the publication budget; install zopfli==0.4.3 if unavailable'
    temporary.replace(output)
    report={'method':'Lossless raw/PNG adaptive row predictors for RGB image XObjects; Zopfli Deflate 2 iterations; PDF object streams',
            'source_pdf_sha256':source_sha,'optimized_pdf_sha256':digest(output),
            'source_size_bytes':source_size,'optimized_size_bytes':output.stat().st_size,
            'saved_bytes':source_size-output.stat().st_size,'source_pdf_snapshot':str(snapshot),
            'source_pngs_modified':False,'image_dimensions_changed':False,'image_samples_unchanged':True,
            'all_page_pixels_unchanged':True,'page_render_dpi':108,'pages':before_pages,
            'images':image_records,'text_unchanged':True,'metadata_unchanged':True,'bookmarks_unchanged':True,
            'status':'PASS'}
    (V13/'proof').mkdir(exist_ok=True)
    (V13/'proof/pdf-lossless-optimization.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    return report


def render_pdf(layout,models,rows,checks,proof_dir,max_dpi):
    output=V13/'review.pdf';embeddings=[]
    with tempfile.TemporaryDirectory(prefix='liferp-v13-fonts-') as tmp:
        fonts={}
        for name,path in (('regular',REGULAR),('bold',BOLD)):
            target=Path(tmp)/(name+'.otf');subset_font(path,'\n'.join(layout.texts),target);fonts[name]=target
        doc=fitz.open()
        for number,ops in enumerate(layout.pages,1):
            p=doc.new_page(width=PAGE_W,height=PAGE_H)
            for name,path in fonts.items():p.insert_font(fontname='CJK'+name,fontfile=str(path))
            for op in ops:
                kind=op['kind']
                if kind=='rect':p.draw_rect(fitz.Rect(op['box']),color=op['stroke'],fill=op['fill'],width=op['width'])
                elif kind=='line':p.draw_line(op['start'],op['end'],color=op['color'],width=op['width'])
                elif kind=='text':p.insert_text((op['x'],op['y']+op['size']*.92),op['text'],fontname='CJK'+op['font'],fontsize=op['size'],color=op['color'])
                elif kind=='image':
                    data,box,record=image_for_pdf(op['path'],op['box'],max_dpi)
                    p.insert_image(fitz.Rect(box),stream=data,keep_proportion=False);embeddings.append({'page':number,**record})
        for p,ops in zip(doc,layout.pages):
            for op in ops:
                if op['kind']=='link':
                    if op['page'] is not None:p.insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(op['box']),'page':op['page'],'to':fitz.Point(0,0)})
                    else:p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(op['box']),'uri':op['uri']})
        doc.set_metadata({'title':'LifeRP 01-01 | 胴幅とUV v13','author':'LifeRP design',
                          'subject':'v12から胴の横幅だけを修正。無地と1pxチェック、全336面の寸法・UV・完全セルを比較。',
                          'keywords':'LifeRP,B-M2,B-F2,v13,Blockbench,UV,1u1px,pre-adoption'})
        doc.set_toc([[1,title,i+1] for i,title in enumerate(layout.titles)])
        output.parent.mkdir(parents=True,exist_ok=True);doc.save(output,garbage=4,deflate=True);doc.close()
    lossless_report=lossless_optimize_pdf(output,proof_dir)
    proof_dir.mkdir(parents=True,exist_ok=True);failures=[];page_rows=[]
    with fitz.open(output) as doc:
        assert len(doc)==23
        for i,p in enumerate(doc):
            p.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(proof_dir/f'page-{i+1:02d}.png')
            for block in p.get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    for span in line['spans']:
                        b=fitz.Rect(span['bbox'])
                        if not (0<=b.x0 and 0<=b.y0 and b.x1<=PAGE_W and b.y1<=PAGE_H):failures.append({'page':i+1,'text':span['text'],'bbox':list(b)})
            page_rows.append({'page':i+1,'title':layout.titles[i],'images':len(p.get_images()),'text_characters':len(p.get_text())})
        text=''.join(''.join(p.get_text().split()) for p in doc)
        for phrase in ('全336面','実開き未確認','box_uv=false','1.5','5.3','5.1','完全セル','交差セル'):
            assert phrase in text,phrase
    assert not failures,failures
    for start in range(0,23,6):
        n=min(6,23-start);sheet=Image.new('RGB',(3*421,math.ceil(n/3)*596),'#e1e7eb')
        for j in range(n):
            im=Image.open(proof_dir/f'page-{start+j+1:02d}.png').convert('RGB');im.thumbnail((421,596),Image.Resampling.LANCZOS)
            sheet.paste(im,((j%3)*421,(j//3)*596))
        sheet.save(proof_dir/f'contact-{start+1:02d}-{start+n:02d}.png')
    report={'pdf':str(output.relative_to(ROOT)),'pages':23,'page_format':'A3 portrait','page_points':[PAGE_W,PAGE_H],
            'sha256':digest(output),'size_bytes':output.stat().st_size,'font_subset':'Noto Sans CJK; retain_gids=True',
            'source_commit':SOURCE_COMMIT,'model_sha256':{'/'.join(k):v['sha256'] for k,v in models.items()},
            'model_checks':checks,'uv_table_faces':sum(len(x) for x in rows.values()),'uv_table_page_range':[15,22],
            'images':embeddings,'page_coverage':page_rows,'text_bounds_failures':failures,
            'rendered_pages':23,'first_review_pages':[2,3],'visual_review':'required after generation',
            'lossless_optimization':{'report':'proof/pdf-lossless-optimization.json','status':lossless_report['status'],
                                     'source_size_bytes':lossless_report['source_size_bytes'],
                                     'saved_bytes':lossless_report['saved_bytes'],'all_page_pixels_unchanged':True},
            'blockbench_application':'実開き未確認','fixed_commit_retrieval':'保存後に刊行監査で記録'}
    (V13/'proof').mkdir(exist_ok=True);(V13/'proof/pdf-generation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('pages','sha256','size_bytes','uv_table_faces')},ensure_ascii=False))


def main():
    p=argparse.ArgumentParser();p.add_argument('--proof-dir',type=Path,required=True)
    p.add_argument('--assets-json',type=Path);p.add_argument('--image-max-dpi',type=int,default=190)
    a=p.parse_args();assets=json.loads(a.assets_json.read_text()) if a.assets_json else {c:{'atlas':f'uv/{c}-atlas.png','nets':f'uv/{c}-special-nets.png'} for c in CODES}
    assets={code:{k:(V13/v).resolve() for k,v in row.items()} for code,row in assets.items()}
    models,rows,checks=load_models();layout=build_layout(models,rows,assets)
    render_pdf(layout,models,rows,checks,a.proof_dir.resolve(),a.image_max_dpi)


if __name__=='__main__':main()
