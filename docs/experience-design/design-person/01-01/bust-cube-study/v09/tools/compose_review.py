#!/usr/bin/env python3
"""Compose v09: one lower-edge correction of the unchanged v08 baseline.

Does not regenerate geometry or retouch/crop source figures.  The only persistent
outputs are review.pdf and data/pdf-layout.json; raster proofs/fonts are in tmp.
"""
from pathlib import Path
import hashlib
import json
import math

import fitz
from PIL import Image, ImageDraw, ImageFont
from fontTools import subset
from fontTools.ttLib import TTFont


HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
TMP = REPO / 'tmp/pdfs/bust-v09'
W, H = 1190.5511811023623, 841.8897637795276
M, GAP = 38.0, 20.0
CW = W - 2 * M
INK = (.12, .20, .25)
TEAL = (.03, .43, .48)
MUTED = (.31, .40, .45)
RED = (.67, .20, .17)
PALE = (.94, .96, .97)
LINE = (.82, .87, .89)
STATUS = '比較設計・正式採用なし'
BASE = '02c1a698b8fe58d67ee79fdfc08a5811d5a0f416'
CONTINUATION = '122a2436ec67d28d0c319654ed5c22a63f243fc9'
GH = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/'
PREFIX = 'docs/experience-design/design-person/01-01/'
FONTS, FONTFILES, TEXT, FIGURES, PAGES = {}, {}, [], [], []
CASES, REPORTS, APPEARANCE = {}, {}, {}
BEFORE = 'D-standard-v08'
AFTER = 'D-standard-lower-edge-fix'
IDS = [BEFORE, AFTER]

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def f(value, n=3):
    return 'N/A' if value is None else f'{float(value):.{n}f}'


def init_fonts():
    chars = Path(__file__).read_text()
    for path in list(HERE.glob('*.md')) + list((HERE / 'data').glob('*.json')):
        chars += path.read_text()
    # Retain CFF glyph IDs: MuPDF and Poppler must agree on Japanese characters.
    for weight, key in [('Regular', 'nr'), ('Bold', 'nb')]:
        face = TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-' + weight + '.ttc', fontNumber=0)
        sub = subset.Subsetter(options=subset.Options(retain_gids=True))
        sub.populate(text=chars)
        sub.subset(face)
        path = TMP / ('NotoSansCJKjp-v09-' + weight + '.otf')
        face.save(path)
        FONTFILES[key] = path
        FONTS[key] = fitz.Font(fontfile=str(path))


def text(page, x, y, s, fs=12, bold=False, color=INK, width=None):
    s = str(s)
    key = 'nb' if bold else 'nr'
    length = FONTS[key].text_length(s, fontsize=fs)
    if width is not None:
        assert length <= width + .1, ('wide text', s, length, width)
    assert x >= M - 1 and x + length <= W - M + 1 and y >= 0 and y + fs * 1.45 <= H - 16, (s, x, y, length)
    page.insert_text((x, y + fs), s, fontname=key, fontsize=fs, color=color)
    TEXT.append({'page': page.number + 1, 'text': s, 'bbox': [x, y, x + length, y + fs * 1.4]})
    return y + fs * 1.6


def lines(s, width, fs=12, bold=False):
    key, out, line = ('nb' if bold else 'nr'), [], ''
    for ch in str(s) + '\n':
        if ch == '\n':
            out.append(line)
            line = ''
        elif FONTS[key].text_length(line + ch, fontsize=fs) > width:
            if ch in '、。，．！？：；）」』】〕〉》' and line:
                out.append(line[:-1])
                line = line[-1] + ch
            elif line and line[-1] in '（「『【〔〈《':
                out.append(line[:-1])
                line = line[-1] + ch
            else:
                out.append(line)
                line = ch
        else:
            line += ch
    return out


def para(page, x, y, s, width, fs=12, leading=None, bold=False, color=INK):
    leading = leading or fs * 1.62
    for row in lines(s, width, fs, bold):
        text(page, x, y, row, fs, bold, color, width)
        y += leading
    return y


def new_page(doc, title, subtitle, section, ids=()):
    page = doc.new_page(width=W, height=H)
    for key, path in FONTFILES.items():
        page.insert_font(fontname=key, fontfile=str(path))
    text(page, M, 18, 'LifeRP / 01-01 / LOWER EDGE / ONE BASELINE v09', 10, True, TEAL)
    text(page, M, 43, title, 24, True, INK, CW)
    para(page, M, 83, subtitle, CW, 11.5, 17.5, color=MUTED)
    PAGES.append({'page': page.number + 1, 'title': title, 'section': section, 'cases': list(ids)})
    return page


def image(page, path, x, y, w, h, caption='', bg=True):
    path = Path(path)
    assert path.exists(), path
    assert x >= M - 1 and y >= 115 and x + w <= W - M + 1 and y + h <= 788, (path, x, y, w, h)
    slot = fitz.Rect(x, y, x + w, y + h)
    if bg:
        page.draw_rect(slot, color=None, fill=PALE)
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    fw, fh = iw * scale, ih * scale
    target = fitz.Rect(x + (w - fw) / 2, y + (h - fh) / 2,
                       x + (w + fw) / 2, y + (h + fh) / 2)
    page.insert_image(target, filename=str(path), keep_proportion=False)
    FIGURES.append({'page': page.number + 1, 'path': str(path.relative_to(HERE)),
                    'sha256': sha(path), 'slot_rect': list(slot), 'rect': list(target),
                    'pixel_size': [iw, ih], 'caption': caption,
                    'placement': 'uniform contain; whole saved image; no crop or retouch'})


def render(page, ident, view, x, y, w, h):
    image(page, HERE / 'renders' / f'{ident}__{view}.png', x, y, w, h,
          f'{ident} / {view} / saved model / common orthographic camera')


def diag(page, ident, name, x, y, w, h):
    image(page, HERE / 'figures/diagnostics' / f'{ident}__{name}.png', x, y, w, h,
          f'{ident} / {name} / exact saved-box intersection', bg=False)


def table(page, x, y, widths, rows, fs=10.7, rowmin=31):
    for rid, row in enumerate(rows):
        cells = [lines(s, w - 16, fs, rid == 0) for s, w in zip(row, widths)]
        h = max(rowmin, max(len(c) for c in cells) * fs * 1.5 + 13)
        assert y + h <= 788, ('table overflow', y, h, row)
        xx = x
        for cell, width in zip(cells, widths):
            fill = (.89, .94, .95) if rid == 0 else ((.975, .98, .985) if rid % 2 else (1, 1, 1))
            page.draw_rect(fitz.Rect(xx, y, xx + width, y + h), color=LINE, fill=fill, width=.5)
            for j, line in enumerate(cell):
                text(page, xx + 8, y + 5 + j * fs * 1.5, line, fs, rid == 0, TEAL if rid == 0 else INK, width - 16)
            xx += width
        y += h
    return y


def metric(ident, key):
    return REPORTS[ident]['measurements'][key]


def same_scale_note(page, y=765):
    para(page, M, y, '修正前後は同じカメラ・縮尺・照明。胸郭・胴の形と位置を固定。透視診断の埋没部を、外観の露出として数えない。', CW, 10.5, 16, color=MUTED)


def pair_labels(page, y=122):
    col = (CW - GAP) / 2
    for i, ident in enumerate(IDS):
        x = M + i * (col + GAP)
        text(page, x, y, '修正前 / v08の基準D' if ident == BEFORE else '修正後 / 基準Dの複製1体', 13.4, True, TEAL, col)
        text(page, x, y + 24, ident, 11.5, True, INK, col)
    return col


def appearance_page(doc):
    page = new_page(doc, '下側の角・辺を胸郭内へ / 基準Dの複製1体',
                    '一辺2.80u・ハの字8°を維持。面角65→71°、基準角を外0.02u・前0.08uへ。基準角のY移動は0。',
                    'before-after-appearance', IDS)
    col = pair_labels(page)
    for i, ident in enumerate(IDS):
        x = M + i * (col + GAP)
        for j, view in enumerate(['side', 'under']):
            y = 179 + j * 276
            text(page, x, y, '真横' if view == 'side' else '斜め下', 11.5, False, MUTED, col)
            render(page, ident, view, x, y + 21, col, 246)
    before = metric(BEFORE, 'lower_global_y_clearance_u')
    after = metric(AFTER, 'lower_global_y_clearance_u')
    para(page, M, 735, f'下端の胸郭底への余裕：修正前 {before:+.6f}u → 修正後 {after:+.6f}u。まず1→3・4→5→6頁を確認。出幅の変化は8頁へ。', CW, 11.5, 17, bold=True, color=TEAL)
    same_scale_note(page, 772)


def paired_diagram(doc, title, subtitle, filename, section, notes):
    page = new_page(doc, title, subtitle, section, IDS)
    image(page, HERE / 'figures/diagnostics' / filename, M, 124, CW, 610,
          filename + ' / two saved originals / identical coordinates and scale', bg=False)
    para(page, M, 744, notes, CW, 11.2, 17.1, color=INK)
    return page


def circle_page(doc):
    paired_diagram(doc, '白丸の場所 / 下側down・north共有辺を特定する',
                   '赤・緑のQは今回の下側、紫のPは前回の上側。投影図と、次頁の外側断面を分けて照合する。',
                   'lower-circle-side-projection.png', 'circle-correspondence',
                   '今回の白丸は下側の共有辺Qinner–Qouter。単にその高さを胸郭底へ合わせず、立方体全体を回転・配置した。上側の辺も胸郭内を維持する。')


def outer_section_page(doc):
    paired_diagram(doc, '外側を通る真横断面 / 胴幅の外で見える角を確認',
                   '同じX=2.75uで切断。胴の外側（|X|>2.45u）で、中央断面だけでは隠れる下側の露出を調べる。',
                   'side-section-outer.png', 'outer-side-section',
                   '修正前の下側辺は胸郭底より下で露出する。修正後はこの断面でも胸郭内に入り、浮いた角とすき間がない。全域の判定は辺両端・下面4隅・全8頂点も使う。')


def lower_section_page(doc):
    after = metric(AFTER, 'bottom_y_u')
    paired_diagram(doc, '下側の水平断面 / 胸郭の下へ箱を残さない',
                   '共通のY=18.10uは胸郭底18.20uより下。修正前の露出と、修正後にバストの断面がないことを比較する。',
                   'horizontal-section-y18_1.png', 'lower-horizontal-section',
                   f'修正後の全8頂点の最小Yは{after:.6f}u。胸郭底以下には箱がないため、当該断面の離隔はN/Aであり「隙間0」の測定値へ置き換えない。Y=18.20uの追加図も保存した。')


def lower_closeup_page(doc):
    paired_diagram(doc, '下側の拡大 / 胸郭底線との余裕を見える大きさで示す',
                   'X=2.75uの同じ断面を、前後で同じ範囲・縮尺に拡大。角を底辺へ一致させず、内側に余裕を残した状態を示す。',
                   'lower-corner-closeup.png', 'lower-corner-clearance-closeup',
                   '拡大は図の表示だけで、保存モデルの座標は変えていない。修正後の最下端は胸郭底より0.020957u上。基準角のYを保ち、面角と前後・左右配置で露出を除く。')


def containment_page(doc):
    paired_diagram(doc, '上下の辺を同時に収める / 下面全体も胸郭内',
                   '以前の上側up・south共有辺と、今回の下側down・north共有辺を左右別に検査。寸法は同じ立方体のまま。',
                   'upper-lower-edges-3d.png', 'whole-edge-and-face-containment',
                   '胸郭は凸な直方体なので、辺の両端・下面の4隅が内側なら、その辺・面全体も内側になる。角だけの個別変形、胸郭や胴の拡幅、追加箱は行っていない。')


def opening_page(doc):
    paired_diagram(doc, 'ハの字と中央の奥 / 同じ開きを保って比較する',
                   '一辺S=2.80u、開きa=8°は両方で同じ。水平断面Y=20.00uを、前後で同一の範囲・縮尺で並べる。',
                   'horizontal-section-y20_0.png', 'opening-and-center',
                   '左右の面は一枚にせず、中央の奥に胸郭が見える。角度と配置の変更で中央幅も変わるため、出幅とともに結果の値として8頁へ記録する。')


def values_page(doc):
    page = new_page(doc, '入力と判定 / 出幅の減少も明示して残す',
                    '1ブロック=1m=16u。+Yが上、-Zが前。右(+X側)の基準角の補正を示し、左はXを鏡映する。',
                    'inputs-metrics-and-back', IDS)
    col = (CW - GAP) / 2
    inputs = [['入力', '修正前', '修正後'],
              ['一辺S [u]', '2.80', '2.80'], ['開きa [°]', '8', '8'], ['面角b [°]', '65', '71'],
              ['右基準角ΔX [u]', '0', '+0.020000（外）'], ['ΔY [u]', '0', '0（上下移動なし）'],
              ['ΔZ [u]', '0', '-0.080000（前）']]
    table(page, M, 132, [col*.42, col*.22, col*.36], inputs, fs=11.4, rowmin=33)
    metrics = [('下端Y [u]', 'bottom_y_u'), ('胸郭底への余裕 [u]', 'lower_global_y_clearance_u'),
               ('上側辺の前余裕 [u]', 'edge_front_clearance_u'), ('背面余裕 [u]', 'back_clearance_u'),
               ('前付け根の空気区間 [u]', 'front_root_gap_u'), ('脇付け根の空気区間 [u]', 'side_root_gap_u'),
               ('前への出幅 [u]', 'projection_u'), ('中央の見える幅 [u]', 'visible_center_gap_u')]
    rows = [['測定', '修正前', '修正後']] + [[label, f(metric(BEFORE, key),6), f(metric(AFTER,key),6)] for label,key in metrics]
    table(page, M+col+GAP, 132, [col*.44, col*.28, col*.28], rows, fs=10.8, rowmin=31)
    before, after = metric(BEFORE,'projection_u'), metric(AFTER,'projection_u')
    diff, percent = before-after, (before-after)/before*100
    para(page, M, 383, f'出幅は{before:.6f}u → {after:.6f}u。{diff:.6f}u（{percent:.2f}%）減る。前へのふくらみは残るが、v08と同じ量ではない。', col, 11.8, 18, bold=True, color=TEAL)
    for i, ident in enumerate(IDS):
        x = M + i*(col+GAP)
        text(page,x,458,'背面 / '+('修正前' if ident==BEFORE else '修正後'),11.5,True,TEAL,col)
        render(page,ident,'back',x,480,col,218)
    para(page,M,712,'修正前は今回追加された下側露出の条件に不合格。修正後は上下の辺・下面の包含、前と脇の接続、背面、中央の胸郭を数値と図で確認。',CW,11.7,18,bold=True,color=TEAL)
    para(page,M,754,'支持領域が存在する前・脇の空気区間が0であることを検査する。下側の支持領域なし（N/A）とは区別する。',CW,10.7,16,color=MUTED)


def linked_text(page,x,y,label,url,width,fs=11.4):
    yy=para(page,x,y,label,width,fs,17.2,bold=True,color=TEAL)
    page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(x,y,x+width,yy),'uri':url})
    return yy+7


def sources_page(doc):
    page=new_page(doc,'正面・編集原本・保持 / 今回は基準Dの1体まで',
                  '左右各1個の立方体。B-F2 v17・BODY-R5・v06 D・v08を保持し、胸郭と胴を変更していない。',
                  'editable-originals-and-scope',IDS)
    col=pair_labels(page)
    for i,ident in enumerate(IDS):
        render(page,ident,'front',M+i*(col+GAP),177,col,257)
    y=453
    text(page,M,y,'編集原本と比較原本',13.5,True,TEAL,col)
    y=para(page,M,y+28,'修正後：models/D-standard-lower-edge-fix.bbmodel\n修正前：references/D-standard-v08.bbmodel',col,11.3,18.5)
    y=para(page,M,y+7,'保存形式はGeneric Model/free。各原本は全身29要素を含む。変更は左右バストの配置・回転だけで、他27要素・階層・テクスチャ・面UVを保持する。',col,11.6,18)
    y=para(page,M,y+8,'基準角Aを支点として箱全体を回す。原本は複製して編集する。専用スライダーや追加箱は含めず、大小のモデルはまだ生成していない。',col,11.6,18)
    para(page,M,y+9,'保存JSON・静止形状の照合まで。Blockbench GUIで開いて再保存する往復、衣服・アニメーション・MOD実機は今回の確認に含まない。',col,10.9,17,color=MUTED)
    x=M+col+GAP;y=453
    text(page,x,y,'固定出所 / タイトルをクリック',13.5,True,TEAL,col)
    y+=30
    root=GH+CONTINUATION+'/'+PREFIX
    for label,path in [('v08の基準D / 今回の複製元','bust-cube-study/v08/models/D-standard-v06.bbmodel'),
                       ('v08の設計記録 / 下側空間の記載','bust-cube-study/v08/design.md'),
                       ('B-F2 v17 / 胸郭・胴の保持照合','roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel'),
                       ('BODY-R5 / 胸郭・胴の保持照合','body-r5/models/F-bust-small__measurement.bbmodel')]:
        y=linked_text(page,x,y,label,root+path,col)
    y=para(page,x,y+7,'今回の添付 image(5).webp は白丸位置の指定資料。写真の画素から寸法を測らず、保存原本の頂点・面から図を作成した。',col,11.4,18)
    para(page,x,y+8,'この版は基準D1体の静止比較。上下の白丸位置の露出解消と輪郭を確認した記録として残す。\n正式採用・MOD実装・01-02には進まない。',col,11.4,18,bold=True,color=TEAL)


def finish(doc):
    count=len(doc)
    assert count==9
    for page in doc:
        page.draw_line((M,802),(W-M,802),color=LINE,width=.65)
        text(page,M,810,STATUS+' / v09 / 2026-12-12 JST',9.4,False,MUTED)
        text(page,W-M-65,810,f'{page.number+1:02d} / {count:02d}',9.4,True,TEAL,65)
    doc.set_metadata({'title':'LifeRP 01-01 v09 | 基準Dの下側露出修正1体','author':'LifeRP Design','subject':STATUS,'keywords':'LifeRP,Blockbench,v09,lower edge,two cubes,comparison'})
    doc.set_toc([[1,p['title'],p['page']] for p in PAGES])
    out=HERE/'review.pdf';doc.save(out,garbage=4,deflate=True);doc.close()
    checks=[]
    with fitz.open(out) as reopened:
        for page in reopened:
            content=page.get_text()
            assert STATUS in content and '\ufffd' not in content
            # This exact preflight also defines the fixed-commit pixel comparison.
            blocks=page.get_text('dict')['blocks']
            spans=[s for b in blocks if 'lines' in b for l in b['lines'] for s in l['spans']]
            assert spans
            for span in spans:
                x0,y0,x1,y1=span['bbox']
                assert x0>=0 and y0>=0 and x1<=W+.1 and y1<=H+.1,('crop',page.number+1,span)
            images=[]
            for item in page.get_image_info():
                a,b,c,d,_,_=item['transform'];sx=math.hypot(a,b)/item['width'];sy=math.hypot(c,d)/item['height'];ratio=sx/sy
                assert abs(ratio-1)<1e-5
                rect=list(item['bbox']);assert rect[0]>=M-1 and rect[1]>=115 and rect[2]<=W-M+1 and rect[3]<=788.1
                images.append({'bbox':rect,'pixel_size':[item['width'],item['height']],'horizontal_to_vertical_scale_ratio':ratio,'pass':True})
            assert images
            proof=TMP/f'page-{page.number+1:02d}-mupdf.png'
            page.get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False).save(proof)
            checks.append({'page':page.number+1,'status_present':True,'text_chars':len(content),'text_crop_pass':True,'image_count':len(images),'image_aspect_checks':images,'mupdf_render':str(proof),'mupdf_png_sha256':sha(proof)})
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
    for start in range(0,count,4):
        end=min(start+4,count)
        sheet=Image.new('RGB',(1440,525*math.ceil((end-start)/2)),'#dce7eb');draw=ImageDraw.Draw(sheet)
        for j,num in enumerate(range(start+1,end+1)):
            thumb=Image.open(TMP/f'page-{num:02d}-mupdf.png').convert('RGB');thumb.thumbnail((700,495))
            x,y=(j%2)*720+10,(j//2)*525+29;sheet.paste(thumb,(x,y));draw.text((x,y-25),f'PAGE {num:02d}',font=font,fill='#123340')
        sheet.save(TMP/f'contact-{start+1:02d}-{end:02d}.png')
    source_paths=[HERE/'data/cases.json',HERE/'data/independent-geometry.json',HERE/'data/section-records.json']
    source_paths += [HERE/'data'/f for f in ['appearance-review.json','source-register.json','render-manifest.json'] if (HERE/'data'/f).exists()]
    audit={'edition':'P01-01-BUST-LOWER-EDGE-v09','page_count':count,'page_size':'A3 landscape',
           'pdf':{'path':'review.pdf','bytes':out.stat().st_size,'sha256':sha(out)},
           'font_sha256':{k:sha(v) for k,v in FONTFILES.items()},'font_method':'NotoSansCJK Regular/Bold CFF subset retain_gids=True; final PDF reopened in MuPDF',
           'source_data_sha256':{str(p.relative_to(HERE)):sha(p) for p in source_paths},
           'page_map':PAGES,'text_boxes':TEXT,'figure_placements':FIGURES,'page_checks':checks,
           'proof_preflight':['get_text()',"get_text('dict')",'get_image_info()'],'proof_matrix':[1.2,1.2],'proof_alpha':False,
           'all_pages_illustrated':True,'visual_review_complete':False,'scope':'layout and rasterization checks complete; individual visual review follows'}
    (HERE/'data/pdf-layout.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pages':count,'pdf':str(out),'bytes':out.stat().st_size,'sha256':sha(out),'proof_dir':str(TMP)},ensure_ascii=False))


def main():
    global CASES,REPORTS,APPEARANCE
    TMP.mkdir(parents=True,exist_ok=True)
    cases=read(HERE/'data/cases.json');CASES={c['id']:c for c in cases['cases']}
    assert set(CASES)==set(IDS) and cases['new_models']==1 and not cases['size_expansion_performed']
    REPORTS={r['id']:r for r in read(HERE/'data/independent-geometry.json')['cases']}
    assert set(REPORTS)==set(IDS) and not REPORTS[BEFORE]['new_contract_pass'] and REPORTS[AFTER]['new_contract_pass']
    for ident in IDS:
        assert sha(REPO/CASES[ident]['path'])==CASES[ident]['sha256']==REPORTS[ident]['sha256']
    appearance_path=HERE/'data/appearance-review.json'
    assert appearance_path.exists(),'Root appearance review must be saved before the final PDF is composed.'
    appearance=read(appearance_path)
    if isinstance(appearance.get('cases'),list):APPEARANCE={a['id']:a for a in appearance['cases']}
    assert set(APPEARANCE)==set(IDS)
    assert APPEARANCE[AFTER]['appearance_pass'] and not APPEARANCE[BEFORE]['appearance_pass']
    for ident,a in APPEARANCE.items():
        assert a['model_sha256']==CASES[ident]['sha256']
        for view in a['reviewed_views'].values():
            assert sha(HERE/view['path'])==view['sha256']
    init_fonts();doc=fitz.open()
    appearance_page(doc);circle_page(doc);outer_section_page(doc);lower_closeup_page(doc);lower_section_page(doc)
    containment_page(doc);opening_page(doc);values_page(doc);sources_page(doc)
    finish(doc)


if __name__=='__main__':
    main()
