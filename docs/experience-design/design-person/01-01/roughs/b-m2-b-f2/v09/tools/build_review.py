#!/usr/bin/env python3
"""Build the ten-page v09 review from submitted static Blockbench originals.

All original and render hashes must agree with the independent numerical audit.
This uses the existing project PDF pipeline with retained CJK glyph IDs so that
Japanese appears correctly in both PyMuPDF and Poppler proof renderers.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import itertools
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
from compose_figures import FIGURE_NAMES, row_key
ROOT = Path(__file__).resolve().parents[2]
V09, FIG = ROOT/'v09', ROOT/'v09/figures'
SOURCE_COMMIT = '06d856dacf779cb2b1ab2909248f477d5ad7f274'
REPO_URL = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design'
BASE_PATH = 'docs/experience-design/design-person/01-01/roughs/b-m2-b-f2'
SOURCE_URL = f'{REPO_URL}/blob/{SOURCE_COMMIT}/{BASE_PATH}/v08/review.pdf'
PAGE_W, PAGE_H, PAGE_COUNT, MARGIN = 841.89, 1190.551, 10, 34
INK, SECOND, ACCENT = (.12,.19,.24),(.31,.38,.43),(.12,.39,.47)
LINE, PALE, BG = (.80,.84,.87),(.91,.95,.97),(.98,.985,.99)
REGULAR=Path(os.environ.get('LIFERP_FONT_REGULAR','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'))
BOLD=Path(os.environ.get('LIFERP_FONT_BOLD','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def num(value,digits=3):
    return f'{float(value):.{digits}f}'.rstrip('0').rstrip('.')

def load_sources(manifest_path, composition_path):
    audit=json.loads((V09/'numeric-audit.json').read_text())
    assert audit.get('pass') is True
    for source in audit.get('sources',[]):
        assert sha256(ROOT/source['path'])==source['sha256']
    manifest=json.loads(manifest_path.read_text())
    for row in manifest['models']:
        assert sha256(ROOT/row['model'])==row['sha256']
    composition=json.loads(composition_path.read_text())
    assert {Path(f['file']).name for f in composition['figures']}==set(FIGURE_NAMES)
    for row in composition['figures']:
        assert sha256(ROOT/row['file'])==row['sha256']
    models={}
    for code in ('B-M2','B-F2'):
        for version in ('v08B','v09'):
            for pose in ('open','relaxed_down'):
                path=(ROOT/'v08/models'/f'LifeRP_{code}_B_{pose}_v08.bbmodel') if version=='v08B' else (V09/'models'/f'LifeRP_{code}_{pose}_v09.bbmodel')
                data=json.loads(path.read_text())
                assert all(isinstance(x,str) for x in data['outliner'])
                models[(code,version,pose)]={'path':str(path.relative_to(ROOT)),'sha256':sha256(path),'elements':{e['name']:e for e in data['elements']}}
    return models,audit,composition

def es(models,code,version,pose='open'):
    return models[(code,version,pose)]['elements']

def measure(models,code,version):
    e=es(models,code,version)
    u,l,p=(e[x]['origin'] for x in ('arm_R_upper','arm_R_lower','hand_R_palm'))
    upper=float(np.linalg.norm(np.subtract(l,u)));fore=float(np.linalg.norm(np.subtract(p,l)))
    return {'shoulder':u[1],'upper':upper,'forearm':fore,'arm_total':upper+fore,
            'upper_box':e['arm_R_upper']['to'][1]-e['arm_R_upper']['from'][1],
            'forearm_box':e['arm_R_lower']['to'][1]-e['arm_R_lower']['from'][1],
            'thigh':e['leg_R_thigh']['to'][1]-e['leg_R_thigh']['from'][1],
            'shin':e['leg_R_shin']['to'][1]-e['leg_R_shin']['from'][1],
            'knee':e['leg_R_shin']['to'][1], 'pelvis_bottom':e['pelvis']['from'][1],
            'pelvis_top':e['pelvis']['to'][1], 'foot_top':e['leg_R_foot']['to'][1],
            'height':e['head']['to'][1]-e['leg_R_foot']['from'][1],
            'neck_height':e['neck']['to'][1]-e['neck']['from'][1]}

class Layout:
    def __init__(self):
        self.pages, self.titles, self.texts = [], [], []
        self.fonts = {"regular": fitz.Font(fontfile=str(REGULAR)), "bold": fitz.Font(fontfile=str(BOLD))}

    @property
    def page(self):
        return self.pages[-1]

    def rect(self, box, fill=None, stroke=None, width=1):
        self.page.append({"kind": "rect", "box": list(box), "fill": fill, "stroke": stroke, "width": width})

    def line(self, start, end, color=LINE, width=1):
        self.page.append({"kind": "line", "start": start, "end": end, "color": color, "width": width})

    def text(self, x, y, text, size=16, bold=False, color=INK, max_width=None):
        text = str(text)
        font = self.fonts["bold" if bold else "regular"]
        if max_width is not None:
            while font.text_length(text, fontsize=size) > max_width and size > 9:
                size -= .25
        assert x + font.text_length(text, fontsize=size) <= PAGE_W - 18, f"Text outside page: {text}"
        assert 0 <= y <= PAGE_H - 12, f"Text below page: {text}"
        self.page.append({"kind": "text", "x": x, "y": y, "text": text, "size": size,
                          "font": "bold" if bold else "regular", "color": color})
        self.texts.append(text)

    def wrap(self, x, y, text, width, size=16, bold=False, color=INK, leading=1.55):
        font = self.fonts["bold" if bold else "regular"]
        lines = []
        for para in text.split("\n"):
            line = ""
            for char in para:
                if line and char not in "。、，．！？）」』】" and font.text_length(line + char, fontsize=size) > width:
                    lines.append(line)
                    line = char
                else:
                    line += char
            lines.append(line)
        for i, line in enumerate(lines):
            self.text(x, y + i * size * leading, line, size, bold, color)
        return y + len(lines) * size * leading

    def image(self, path, box):
        self.page.append({"kind": "image", "path": str(path), "box": list(box)})

    def link(self, box, page=None, uri=None):
        self.page.append({"kind": "link", "box": list(box), "page": page, "uri": uri})

    def start(self, title, section):
        self.pages.append([])
        self.titles.append(title)
        self.rect((0, 0, PAGE_W, PAGE_H), BG)
        self.text(MARGIN, 21, section, 11.5, True, ACCENT, max_width=PAGE_W - 2 * MARGIN)
        self.text(MARGIN, 47, title, 24, True, max_width=PAGE_W - 2 * MARGIN)
        self.line((MARGIN, 88), (PAGE_W - MARGIN, 88))
        self.line((MARGIN, 1158), (PAGE_W - MARGIN, 1158), width=.8)
        self.text(MARGIN, 1170, "LifeRP 01-01 / B-base v09 / v08 Bを修正元とした採用前の次版", 9.5, color=SECOND)
        self.text(PAGE_W - 105, 1170, f"{len(self.pages):02d} / {PAGE_COUNT:02d}", 9.5, True, SECOND)

    def table(self, y, widths, rows, row_height=38, size=13):
        assert math.isclose(sum(widths), PAGE_W - 2 * MARGIN, abs_tol=.1)
        for row_i, row in enumerate(rows):
            top = y + row_i * row_height
            self.rect((MARGIN, top, PAGE_W - MARGIN, top + row_height),
                      fill=PALE if row_i == 0 else ((1, 1, 1) if row_i % 2 else (.95, .965, .975)), stroke=LINE, width=.6)
            x = MARGIN
            for column, width in zip(row, widths):
                self.text(x + 10, top + 10, column, size, row_i == 0, max_width=width - 20)
                x += width
        return y + len(rows) * row_height

    def cards(self, y, cards, height=145):
        total = PAGE_W - 2 * MARGIN
        width = (total - 24) / 3
        for i, (title, body) in enumerate(cards):
            x = MARGIN + i * (width + 12)
            self.rect((x, y, x + width, y + height), PALE)
            self.text(x + 14, y + 14, title, 17, True, ACCENT, max_width=width - 28)
            self.wrap(x + 14, y + 49, body, width - 28, 13.7)


def subset_font(path, text, destination):
    face = TTFont(path, fontNumber=0)
    sub = subset.Subsetter(options=subset.Options(retain_gids=True))
    sub.populate(text=text)
    sub.subset(face)
    face.save(destination)
    face.close()


def build_layout(models, audit, composition):
    d = Layout(); width = PAGE_W - 2 * MARGIN
    measures = {(c,v):measure(models,c,v) for c in ('B-M2','B-F2') for v in ('v08B','v09')}
    def transition(code,key,digits=3):
        return ' → '.join(num(measures[(code,v)][key],digits) for v in ('v08B','v09'))
    d.start('B-M2 / B-F2｜肩・腕・脚・胸の向き v09', '01  v08 Bを修正元とした採用前の次版 / 48：52は試作値')
    d.text(MARGIN,112,'腕を下ろした全身と、黒一色の輪郭で判断する',21,True,max_width=width)
    d.wrap(MARGIN,153,'肩の付け根を胸箱の上端側へ上げ、腕を少し延長して前腕を長くする。脚は腰と足を固定してすねを長くする。女性の胸は同じ2箱を同じ付け根で下向きに回し、正面に二面を見せる。',width,15.4)
    d.image(FIG/'v09-overview.png',(MARGIN,250,PAGE_W-MARGIN,690))
    d.cards(716,[('修正元はv08 B','手の比率と膝+0.5uを引き継ぐ。選択済みの修正元から差分を作る。'),
                 ('48：52を試作','腕は関節間の軸長、脚は足を除いた箱の高さで測る。採用値ではない。'),
                 ('形を見て決める','首・腕と胴の間・腰から脚の輪郭を比べ、拡大と実測で補う。')],138)
    nav=[(2,'男性全身'),(3,'女性全身'),(4,'黒い輪郭'),(6,'肩と脚'),(8,'女性の胸'),(9,'実測値')]
    for i,(page,label) in enumerate(nav):
        x=MARGIN+i*width/6
        d.rect((x,883,x+width/6-8,961),PALE)
        d.text(x+12,893,f'{page:02d}',23,True,ACCENT)
        d.text(x+12,931,label,12.6,True)
        d.link((x,883,x+width/6-8,961),page=page-1)
    d.wrap(MARGIN,1000,'最初は2頁（男性）→3頁（女性）。4-5頁で黒い輪郭、6-8頁で肩・脚・胸の接合を確認する。全身の見た目を優先し、Tポーズは編集原本の構造確認用として扱う。',width,15.1,color=SECOND)
    d.text(MARGIN,1112,'比較PDF・画像・静止原本まで。採用判断は未確定。',16,True,ACCENT,max_width=width)

    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜腕を下ろした3方向', '02-03  列：正面・真横・斜め前 / 上段：v08 B / 下段：v09')
        d.image(FIG/f'{code}-full-body-comparison.png',(24,103,PAGE_W-24,1005))
        d.cards(1026,[('肩と腕','肩の支点+0.6u。腕軸+0.4u、上腕より前腕を長くする。'),
                      ('腰と脚','腰・足裏・全高を固定。太ももよりすねが長い配分。'),
                      ('比較の条件','v08 Bと同じ腕姿勢・縮尺・床線・照明。手の形も保持。')],108)
    for code,sex in (('B-M2','成人男性'),('B-F2','成人女性')):
        d.start(f'{code} {sex}｜黒一色の輪郭', '04-05  同じ3方向・同じ投影 / 陰影と内部境界を外して輪郭を確認')
        d.image(FIG/f'{code}-silhouette-comparison.png',(24,103,PAGE_W-24,1005))
        d.cards(1026,[('首の見え方','肩を上げた後も、頭と胸の間に首の高さが読めるか。'),
                      ('胴と腕の分離','腕を下ろしたとき、腕と胴が一塊に見えないか。'),
                      ('腰から脚','腰の幅と短い箱、長いすねが全身にどうつながるか。')],108)

    d.start('肩と腕｜付け根を上げ、前腕を長くする', '06  男女を同倍率で比較 / 腕のポーズはv08 Bから変更しない')
    d.image(FIG/'shoulders-arms-comparison.png',(24,103,PAGE_W-24,655))
    d.text(MARGIN,680,'肩の支点と腕の軸長（u）',20,True)
    rows=[('測定箇所','男性 B-M2：v08 B → v09','女性 B-F2：v08 B → v09')]
    for label,key in (('肩支点Y','shoulder'),('肩→手首の軸長','arm_total'),('肩→肘（上腕軸）','upper'),('肘→手首（前腕軸）','forearm')):
        rows.append((label,*(transition(c,key) for c in ('B-M2','B-F2'))))
    d.table(725,[260,257,width-517],rows,42,14)
    d.wrap(MARGIN,959,'上腕：前腕＝48：52は、肩支点→肘支点と肘支点→手首支点の距離で定義。上腕箱の付け根側にある0.3uの重なりは保ち、箱全体の長さも9頁へ併記する。',width,14.8,color=SECOND)
    d.wrap(MARGIN,1056,'両手は腕延長に合わせた剛体の移動だけ。掌・5指・親指支点の相対形状と指姿勢は、各姿勢のv08 Bと同じ。',width,14.8,color=SECOND)

    d.start('腰と脚｜固定した両端の間で膝を調整', '07  腰の位置・高さ、足裏、全高を固定 / 太もも・すね・足の3箱')
    d.image(FIG/'pelvis-legs-comparison.png',(24,103,PAGE_W-24,679))
    d.text(MARGIN,699,'足の箱を除いた長さと膝の位置（u）',20,True)
    rows=[('測定箇所','男性 B-M2：v08 B → v09','女性 B-F2：v08 B → v09')]
    for label,key in (('太もも','thigh'),('すね','shin'),('膝の境界Y','knee')):
        rows.append((label,*(transition(c,key) for c in ('B-M2','B-F2'))))
    d.table(744,[260,257,width-517],rows,43,14.2)
    d.cards(941,[('膝を上げる量','v08 Bからの追加量\n男性：+1.192u\n女性：+1.132u'),
                 ('固定する両端','腰下端と太もも上端、すね下端と足上端は同じ位置。'),
                 ('奥行きのつながり','腰と太ももの前面・後面を一致させた箱構成を維持。')],132)
    d.text(MARGIN,1106,'48：52は今回の試作値。すねが長い外形を全身頁と往復して判断する。',15,True,ACCENT,max_width=width)

    d.start('B-F2の胸｜下向きと手前の辺を確認', '08  同じ寸法・同じ付け根 / X回転のみ -20° → -35°')
    d.image(FIG/'B-F2-chest-comparison.png',(24,103,PAGE_W-24,804))
    d.cards(829,[('正面：辺と二面','手前の横辺を境に上面と前面が読めるか。広い一面だけで正対しない。'),
                 ('真横：下向き','前面の向きを下へ振る。箱を下へ移動せず、付け根を支点に回す。'),
                 ('斜め：接合','胸郭に接した根元を確認。2箱のまま、面取りや追加部品は使わない。')],144)
    rows=[('固定する項目','保存原本の値'),('各箱の寸法','2.4 × 2.4 × 2.4u'),
          ('左右の回転支点','X=±1.4u / Y=20.318802u / Z=-0.9u')]
    d.table(994,[250,width-250],rows,37,13.4)
    d.text(MARGIN,1122,'拡大は胸郭・胸2箱・首・腹を表示。腕を含む全身は3頁で確認。',13.5,color=SECOND,max_width=width)

    d.start('実測値｜比率の定義と固定部位', '09  16u = 1m / 左右は同寸法 / 保存した編集原本から再測定')
    d.text(MARGIN,111,'腕：関節間の比率と箱の全長を分けて記録',20,True)
    rows=[('測定箇所（u）','男性 v08 B → v09','女性 v08 B → v09')]
    for label,key in (('上腕軸：肩支点→肘支点','upper'),('前腕軸：肘支点→手首支点','forearm'),
                      ('上腕箱：付け根側の0.3uを含む','upper_box'),('前腕箱の全長','forearm_box')):
        rows.append((label,*(transition(c,key) for c in ('B-M2','B-F2'))))
    rows.append(('上腕軸：前腕軸','55：45 → 48：52','55：45 → 48：52'))
    d.table(154,[329,223,width-552],rows,39,13.9)
    d.wrap(MARGIN,405,'上腕箱を含めても、男性4.38 < 4.42u、女性4.14 < 4.16uで前腕の方が長い。0.3uは上腕の近位側の重なりで、関節間の比率には含めない。',width,14.2,color=SECOND)
    d.text(MARGIN,491,'脚：太ももとすねの箱の高さ。足の箱は除く',20,True)
    rows=[('測定箇所（u）','男性 v08 B → v09','女性 v08 B → v09')]
    for label,key in (('太もも','thigh'),('すね','shin'),('膝の境界Y','knee')):
        rows.append((label,*(transition(c,key) for c in ('B-M2','B-F2'))))
    rows.append(('太もも：すね','57.851：42.149 → 48：52','57.759：42.241 → 48：52'))
    d.table(534,[329,223,width-552],rows,39,13.7)
    d.text(MARGIN,755,'固定した値',20,True)
    rows=[('測定箇所（u）','男性 B-M2','女性 B-F2')]
    for label,key in (('腰下端Y','pelvis_bottom'),('腰上端Y','pelvis_top'),('足上端Y','foot_top'),('全高','height'),('首の箱の高さ','neck_height')):
        assert all(abs(measures[(c,'v08B')][key]-measures[(c,'v09')][key])<1e-8 for c in ('B-M2','B-F2'))
        rows.append((label,*(num(measures[(c,'v09')][key]) for c in ('B-M2','B-F2'))))
    d.table(798,[329,223,width-552],rows,38,14)
    d.rect((MARGIN,1050,PAGE_W-MARGIN,1126),PALE)
    d.text(MARGIN+14,1061,'48：52は採用値ではない。長短関係と見た目を確認する今回の試作。',16,True,ACCENT,max_width=width-28)
    d.text(MARGIN+14,1096,f"独立検査 {audit['total_checks']}項目・不合格 {audit['total_failures']}。採用判断とは分けて扱う。",13.6,max_width=width-28)

    d.start('編集原本・確認範囲・修正元', '10  男女 × 開き手Tポーズ／腕を下ろした自然手 = 編集原本4点')
    d.text(MARGIN,112,'今回の確認範囲',20,True)
    rows=[('項目','状態／記録'),('原本の静止形状',f"独立数値検査 {audit['total_checks']}項目合格。numeric-audit.json"),
          ('手と固定部位','同姿勢のv08 Bと比較。手の相対形状・腰・足・全高を照合'),
          ('画像と提出原本の対応','保存原本・描画台帳・8図版のSHA-256を照合'),
          ('PDFの図と文字','全10頁を描画。目視検版結果は刊行記録に別記'),
          ('固定コミットの開き直し','保存後の再取得結果を刊行記録へ追記'),
          ('Blockbenchアプリ','実開き未確認'),('採用・リグ・アニメ・MOD','未実施。今回の静止比較とは別の確認')]
    d.table(154,[217,width-217],rows,41,13.6)
    d.text(MARGIN,505,'編集可能なBlockbench原本',20,True)
    rows=[('ファイル','用途')]
    for code in ('B-M2','B-F2'):
        for pose,label in (('open','開き手Tポーズ・構造確認'),('relaxed_down','自然に腕を下ろした全身比較')):
            rows.append((Path(models[(code,'v09',pose)]['path']).name,label))
    d.table(548,[450,width-450],rows,38,13.3)
    d.text(MARGIN,765,'修正元の固定版',20,True)
    d.text(MARGIN,806,SOURCE_COMMIT,13.6,True,max_width=width)
    d.wrap(MARGIN,842,'v08 Bの開き手と腕を下ろした自然手を直接引き継ぐ。v08の原本・PDF・画像は保持。v09専用ツールで差分原本、独立検査、実箱描画、図版、PDFを再現できる。',width,14.5,color=SECOND)
    d.rect((MARGIN,956,PAGE_W-MARGIN,1012),PALE)
    d.text(MARGIN+14,974,'GitHubで修正元v08の比較PDFを開く',16,True,ACCENT)
    d.link((MARGIN,956,PAGE_W-MARGIN,1012),uri=SOURCE_URL)
    d.wrap(MARGIN,1054,'最初は2頁→3頁。見た目を確認したあと、4-5頁の輪郭と6-9頁の接合・実測で判断を補う。v09は採用前の次版として保存し、確定扱いにはしない。',width,14.5,color=SECOND)
    assert len(d.pages)==PAGE_COUNT
    return d


def image_for_pdf(path, box, maximum_dpi=300):
    """Resample only the embedded copy, according to its actual printed extent."""
    path = Path(path); source = path.read_bytes(); rect = fitz.Rect(box)
    with Image.open(path) as img:
        original = img.size
        points_per_pixel = min(rect.width / img.width, rect.height / img.height)
        printed = (img.width * points_per_pixel, img.height * points_per_pixel)
        factor = min(1.0, points_per_pixel * maximum_dpi / 72.0)
        target = (max(1,math.floor(img.width * factor)), max(1,math.floor(img.height * factor)))
        if target != original:
            reduced = img.resize(target, Image.Resampling.LANCZOS)
            buffer = io.BytesIO(); reduced.save(buffer, format='PNG', optimize=True)
            embedded = buffer.getvalue()
        else:
            embedded = source
    print_left = rect.x0 + (rect.width-printed[0])/2
    print_top = rect.y0 + (rect.height-printed[1])/2
    record = {'source_file':str(path.relative_to(ROOT)), 'source_sha256':hashlib.sha256(source).hexdigest(),
              'source_dimensions_px':list(original), 'embedded_dimensions_px':list(target),
              'embedded_png_sha256':hashlib.sha256(embedded).hexdigest(),
              'printed_dimensions_points':list(printed), 'layout_box_points':list(rect),
              'printed_box_points':[print_left,print_top,print_left+printed[0],print_top+printed[1]],
              'effective_dpi':[target[i] * 72.0 / printed[i] for i in range(2)],
              'maximum_dpi':maximum_dpi, 'resampled':target != original,
              'resampling':'Pillow LANCZOS' if target != original else 'none; original PNG bytes',
              'source_file_modified':False}
    assert all(x <= maximum_dpi + 1e-8 for x in record['effective_dpi'])
    assert sha256(path) == record['source_sha256']
    return embedded, record


def render_pdf(layout, models, audit, output, proof_dir, manifest_path, composition_path, maximum_dpi=300):
    image_embeddings=[]
    with tempfile.TemporaryDirectory(prefix='liferp-v09-fonts-') as tmp:
        fonts={}
        for name,path in (('regular',REGULAR),('bold',BOLD)):
            target=Path(tmp)/(name+'.otf')
            subset_font(path,'\n'.join(layout.texts),target);fonts[name]=target
        doc=fitz.open()
        for page_number,ops in enumerate(layout.pages,1):
            page=doc.new_page(width=PAGE_W,height=PAGE_H)
            for name,path in fonts.items():page.insert_font(fontname='CJK'+name,fontfile=str(path))
            for op in ops:
                kind=op['kind']
                if kind=='rect':page.draw_rect(fitz.Rect(op['box']),color=op['stroke'],fill=op['fill'],width=op['width'])
                elif kind=='line':page.draw_line(op['start'],op['end'],color=op['color'],width=op['width'])
                elif kind=='text':page.insert_text((op['x'],op['y']+op['size']*.92),op['text'],fontname='CJK'+op['font'],fontsize=op['size'],color=op['color'])
                elif kind=='image':
                    embedded,record=image_for_pdf(op['path'],op['box'],maximum_dpi)
                    if record['resampled']:
                        # Retain the original figure's exact physical aspect and scale;
                        # integer output-pixel rounding must not alter its printed extent.
                        page.insert_image(fitz.Rect(record['printed_box_points']),stream=embedded,keep_proportion=False)
                    else:
                        page.insert_image(fitz.Rect(op['box']),stream=embedded,keep_proportion=True)
                    image_embeddings.append({'page':page_number,**record})
        for page,ops in zip(doc,layout.pages):
            for op in ops:
                if op['kind']=='link':
                    if op['page'] is not None:page.insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(op['box']),'page':op['page'],'to':fitz.Point(0,0)})
                    else:page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(op['box']),'uri':op['uri']})
        doc.set_metadata({'title':'LifeRP 01-01 | 肩・腕・脚・胸の向き v09 比較','author':'LifeRP design',
                          'subject':'v08 Bを直接引き継ぐ採用前の次版。腕を下ろした3方向と黒い輪郭、接合と実測で比較。',
                          'keywords':'LifeRP,B-M2,B-F2,v09,Blockbench,pre-adoption'})
        doc.set_toc([[1,title,i+1] for i,title in enumerate(layout.titles)])
        output.parent.mkdir(parents=True,exist_ok=True);doc.save(output,garbage=4,deflate=True);doc.close()
    proof_dir.mkdir(parents=True,exist_ok=True);bounds_failures=[];pages=[]
    with fitz.open(output) as doc:
        assert len(doc)==PAGE_COUNT
        for i,page in enumerate(doc):
            page.get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False).save(proof_dir/f'page-{i+1:02d}.png')
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    for span in line['spans']:
                        box=fitz.Rect(span['bbox'])
                        if not (0<=box.x0 and 0<=box.y0 and box.x1<=PAGE_W and box.y1<=PAGE_H):
                            bounds_failures.append({'page':i+1,'text':span['text'],'box':list(box)})
            pages.append({'page':i+1,'title':layout.titles[i],'images':len(page.get_images()),
                          'figure_files':[Path(op['path']).name for op in layout.pages[i] if op['kind']=='image'],
                          'text_characters':len(page.get_text()),'fonts':[f[3] for f in page.get_fonts()]})
        extracted='\n'.join(page.get_text() for page in doc)
        for phrase in ('全身','黒一色','膝','実開き未確認','採用前','48：52'):
            assert phrase in extracted,phrase
    assert not bounds_failures,bounds_failures
    assert sum(p['images'] for p in pages)==8
    sheet=Image.new('RGB',(842,2980),'#dfe6eb')
    for i in range(PAGE_COUNT):
        im=Image.open(proof_dir/f'page-{i+1:02d}.png').convert('RGB');im.thumbnail((421,596),Image.Resampling.LANCZOS)
        sheet.paste(im,((i%2)*421,(i//2)*596))
    sheet.save(proof_dir/'all-pages.png')
    report={'pdf':str(output.relative_to(ROOT)),'pages':PAGE_COUNT,'size_bytes':output.stat().st_size,
            'sha256':sha256(output),'page_format':'A3 portrait','page_points':[PAGE_W,PAGE_H],
            'fonts':'Noto Sans CJK JP Regular/Bold; retain_gids=True','rendered_pages':PAGE_COUNT,
            'model_sha256':{f'{c}/{v}/{p}':m['sha256'] for (c,v,p),m in models.items()},
            'figure_sha256':{name:sha256(FIG/name) for name in FIGURE_NAMES},
            'pdf_image_embedding':{'maximum_dpi':maximum_dpi,'original_figure_files_unchanged':True,
                                   'embedded_image_count':len(image_embeddings),'images':image_embeddings},
            'numeric_audit_sha256':sha256(V09/'numeric-audit.json'),'numeric_audit_check_count':audit['total_checks'],
            'render_manifest_sha256':sha256(manifest_path),'composition_report_sha256':sha256(composition_path),
            'page_coverage':pages,'text_bounds_failures':bounds_failures,'visual_review':'required after generation',
            'first_review_pages':[2,3],'blockbench_application':'実開き未確認','github_fixed_commit_retrieval':'保存後に刊行記録で検証'}
    (V09/'proof/pdf-generation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('pdf','pages','size_bytes','sha256','numeric_audit_check_count')},ensure_ascii=False,indent=2))


def main():
    p=argparse.ArgumentParser();p.add_argument('--proof-dir',type=Path,default=V09/'proof/pdf')
    p.add_argument('--render-manifest',type=Path,default=V09/'render-manifest.json')
    p.add_argument('--composition-report',type=Path,default=V09/'proof/figure-composition.json')
    p.add_argument('--image-max-dpi',type=int,default=300);args=p.parse_args()
    models,audit,composition=load_sources(args.render_manifest,args.composition_report)
    layout=build_layout(models,audit,composition)
    render_pdf(layout,models,audit,V09/'review.pdf',args.proof_dir.resolve(),args.render_manifest,args.composition_report,args.image_max_dpi)


if __name__=='__main__':main()

