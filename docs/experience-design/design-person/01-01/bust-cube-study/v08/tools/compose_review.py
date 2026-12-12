#!/usr/bin/env python3
"""Compose v08 from saved originals, exact figures, and independent reports.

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
TMP = REPO / 'tmp/pdfs/bust-v08'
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
CONTINUATION = 'c6eb61d0e71bc047fe9f49db1ccd5a4564ae36d7'
GH = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/'
PREFIX = 'docs/experience-design/design-person/01-01/'
FONTS, FONTFILES, TEXT, FIGURES, PAGES = {}, {}, [], [], []
CASES, REPORTS, APPEARANCE = {}, {}, {}
NINE = ['D-standard-v06', 'D-small', 'D-large', 'D-inner', 'D-outer',
        'D-higher-tip', 'D-lower-heavy', 'D-large-outer', 'D-small-low']
REJECTS = ['D-small-fixed-anchor-fail', 'D-lower-fuller-trial']
LABELS = {
    'D-standard-v06': '標準 / v06 D原本',
    'D-small': '小ぶり', 'D-large': '大きめ', 'D-inner': '中央寄り',
    'D-outer': '外寄り', 'D-higher-tip': '先端が高め',
    'D-lower-heavy': '下に重みがある / 低め候補',
    'D-large-outer': '大きめ + 外寄り', 'D-small-low': '小ぶり + 低め',
    'D-small-fixed-anchor-fail': '小ぶり / 基準点固定・不合格',
    'D-lower-fuller-trial': '低く前へ残す / 外観不合格',
}
NOTES = {
    'D-standard-v06': '指定された見た目の基準。形状も配置も原本と同一。下面の小さな先端張り出しは残す。',
    'D-small': '正面の量と真横の出幅が減る。同じ面方向を保持し、外側への位置補正で接続を確保。中央幅も広がる。',
    'D-large': '一辺3.00uの代表点。量の増加は読めるが、中央の間隔が狭く、下側の角が目立つため外観不合格。',
    'D-inner': '中央の幅は減る。ただし前外側の付け根に0.667548uの空隙が生じる。接続不合格をそのまま保存。',
    'D-outer': '基準点を外へ移し、ハの字を14°へ。中央の胸郭は見える。前と背面の余裕は小さいため確認済み点に限る。',
    'D-higher-tip': '同じ基準点で面角55°。先端前縁が0.244036u高くなるが、下側の角が目立つため外観不合格。',
    'D-lower-heavy': '先端前縁は0.390574u低下するが、出幅が0.549151uまで減り、浅い形になる。「重み」の外観は不合格。',
    'D-large-outer': '補正を合成した値をそのまま検査。白丸対応辺が前へ0.065418u、背面が0.098508u突出。接続不合格。',
    'D-small-low': '先端前縁は小ぶりより0.363349u低い。標準との差は-0.000826u。小ぶり+低めの比較条件に合格。',
    'D-small-fixed-anchor-fail': '一辺だけ2.40uにすると前外側の付け根に0.555815uの空隙。補正前の不合格原本を保持。',
    'D-lower-fuller-trial': '面角60°・基準点を下へ0.30u。出幅は残るが下側の張り出しが増え、浮いた見え方を強めるため外観不合格。',
}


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
        path = TMP / ('NotoSansCJKjp-v08-' + weight + '.otf')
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
    text(page, M, 18, 'LifeRP / 01-01 / TWO CUBES & ANCHOR v08', 10, True, TEAL)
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


def input_line(ident):
    c = CASES[ident]
    return f"S {c['edge_u']:.2f}u / a {c['yaw_deg']:.0f}° / b {c['pitch_deg']:.0f}°"


def geom_label(ident):
    return '静止幾何：成立' if REPORTS[ident]['static_geometry_pass'] else '静止幾何：不成立'


def note(page, ident, x, y, width, fs=11.2):
    a = APPEARANCE[ident]
    bad = a['appearance_status'] == 'fail'
    label = '外観：' + a['appearance_label_ja'] + '。'
    return para(page, x, y, label + NOTES[ident], width, fs, fs * 1.58, color=RED if bad else INK)


def compare_page(doc, title, subtitle, ids, first='front', second='side', section='appearance'):
    page = new_page(doc, title, subtitle, section, ids)
    col = (CW - GAP * (len(ids) - 1)) / len(ids)
    for i, ident in enumerate(ids):
        x = M + i * (col + GAP)
        text(page, x, 122, LABELS[ident], 13, True, TEAL, col)
        text(page, x, 146, ident, 11.3, True, INK, col)
        text(page, x, 166, input_line(ident), 10.8, False, MUTED, col)
        for j, view in enumerate([first, second]):
            y = 190 + j * 226
            label = {'front': '正面', 'side': '真横', 'under': '斜め下', 'low_under': '低い斜め下', 'back': '背面', 'horizontal-section': '水平断面 Y=20u'}[view]
            text(page, x, y, label, 10.7, False, MUTED, col)
            if view.endswith('section'):
                diag(page, ident, view, x, y + 19, col, 202)
            else:
                render(page, ident, view, x, y + 19, col, 202)
        text(page, x, 646, geom_label(ident), 11.1, True, TEAL if REPORTS[ident]['static_geometry_pass'] else RED, col)
        note(page, ident, x, 669, col, 11.0)
    text(page, M, 770, '同じカメラ・縮尺・照明・表示部位。出幅と中央幅は配置後の測定値。表示部位：首・胸郭・胴・腰・左右バスト。', 10.5, False, MUTED, CW)
    return page


def overview(doc):
    p = new_page(doc, 'v06 Dを基準に、同じ2立方体で形の差を出す',
                 '2026-12-12 JST / 見た目の基準は D-standard（v06・修正前）。7代表点と2複合点、診断用不合格2点を保存。', 'overview', NINE)
    text(p, M, 126, '白丸の辺は、v06の標準ですでに胸郭内に収まっている。', 20, True, TEAL, CW)
    para(p, M, 163, '一辺S・基準の角A・面方向Rから箱全体を配置する。標準はバイト同一で残し、必要な位置補正と成立しない値を明記した。', CW, 13.2, 21)
    ids = ['D-standard-v06', 'D-small', 'D-lower-heavy']
    col = (CW - 2 * GAP) / 3
    for i, ident in enumerate(ids):
        x = M + i * (col + GAP)
        text(p, x, 218, LABELS[ident], 13, True, TEAL, col)
        render(p, ident, 'under', x, 246, col, 265)
        text(p, x, 521, ident, 11.2, True, INK, col)
        note(p, ident, x, 546, col, 11.3)
    y = table(p, M, 644, [238, CW - 238], [
        ['確認範囲', '結果の読み方'],
        ['依頼の9点', '標準は基準保持。小ぶり・外寄り・小ぶり+低めの3点が比較条件に合格。残り5点は不合格を含めて保存。'],
        ['不合格比較2点', '基準点固定の小ぶりは接続不成立。低く前へ残す60°例は幾何成立でも外観不合格。'],
    ], fs=11.2, rowmin=33)
    text(p, M, 770, '最初に見る頁：2頁（白丸の対応）→4・5頁（最初の3例）→6頁（付け根と先端下）→7・8頁（不合格比較）', 10.7, True, TEAL, CW)


def correspondence(doc):
    p = new_page(doc, '白丸の角 / 原本と同じ断面で特定する',
                 '白丸は local up/south 共有辺と側面断面の交点P。先端north面の四隅とは異なる。', 'source-correspondence', ['D-standard-v06'])
    image(p, HERE / 'figures/diagnostics/source-correspondence.png', M, 130, CW, 565,
          'IMG_0135 annotation correspondence: same section of v06 and v07 originals', bg=False)
    para(p, M, 714, 'v06 D-standardは辺全体が胸郭内。v07で前へ移したDは同じ辺が外へ出た。今回の基準はv06に戻し、v07とUは比較履歴として保持する。', CW, 12.5, 20)
    text(p, M, 769, '撤回：先端面を全面露出させるための前方移動。先端面が読めることと、付け根・背面が成立することを優先。', 11.2, True, TEAL, CW)


def anchor_rule(doc):
    p = new_page(doc, '配置のルール / 一辺S・基準角A・面方向R',
                 '頂点を個別に動かさず、立方体全体を剛体として回転・配置する。出幅・中央幅は結果として測る。', 'anchor-rule', ['D-standard-v06'])
    image(p, HERE / 'figures/diagnostics/anchor-edge-identification.png', M, 130, 720, 491,
          'Up/south edge; A inboard, B outboard, P section intersection', bg=False)
    x, w = M + 744, CW - 744
    text(p, x, 137, '入力と再構成', 16, True, TEAL, w)
    formula = [
        '右：s=+1、左：s=-1',
        'R = Ry(-s a) Rx(-b)',
        'a = ハの字、b = north面の傾き',
        '右 qA = (-S/2, +S/2, +S/2)',
        '左 qA = (+S/2, +S/2, +S/2)',
        'C = A - R qA',
        'V = A + R (q - qA)',
    ]
    yy = 174
    for row in formula:
        yy = para(p, x, yy, row, w, 12.4, 20) + 9
    yy = para(p, x, yy + 4, '右A = A0 + (dx,dy,dz)。左AはXを反転。基準角から外側のBまで、辺全体を胸郭内で検査する。', w, 12, 19)
    para(p, x, yy + 10, 'モデルを保存し直す専用スライダーやリグではない。記録した入力から同じ静止箱を再現する規則。', w, 11.7, 19, color=MUTED)
    y = table(p, M, 648, [168, 458, CW - 626], [
        ['保存値', '新しい派生原本', '標準原本の扱い'],
        ['origin / from / to', 'origin=A。from/toの立方体中心は A-qA。rotation=[-b,-s a,0]。', 'D-standard-v06は元の保存支点を保持。バイトを変更せず、ワールド形状のAを計測。'],
        ['補正', 'S・a・bは黙って変更しない。dx,dy,dzを明記。', '1ブロック=1m=16u。+Y上、-Z前。胸郭・胴は固定。'],
    ], fs=11, rowmin=35)


def root_tip(doc):
    p = new_page(doc, '付け根と先端下 / 下側の空間をゼロと書かない',
                 '胸郭内にあるsouth付け根面と、胸郭の下に出るnorth/downの自由な先端を別々に確認する。', 'root-versus-tip', ['D-standard-v06'])
    image(p, HERE / 'figures/diagnostics/standard-lower-rim.png', M, 132, 802, 524,
          'Standard root burial and lower terminal rim; nonzero undercut', bg=False)
    x, w = M + 822, CW - 822
    text(p, x, 137, '原本の低い斜め下', 13, True, TEAL, w)
    render(p, 'D-standard-v06', 'low_under', x, 165, w, 268)
    para(p, x, 450, 'south面の4隅と面全体は胸郭内。そこから胸郭を出る点まで連続する。', w, 12.1, 20)
    para(p, x, 530, '下へ出るのはnorth側の末端約0.156u。下面全体が胴へ密着しているという意味ではない。', w, 12.1, 20, color=RED)
    table(p, M, 681, [282, 186, CW - 468], [
        ['測定項目', '標準の値', '判定'],
        ['胸郭底より下へ出る量', '0.140993u', '既存の先端張り出し。胸郭底へ揃えない。'],
        ['胴側面方向の最大離隔', '0.396826u', '空間は存在する。根元面の埋没・接続と区別し、外観で確認。'],
    ], fs=11, rowmin=31)


def small_failure(doc):
    ids = ['D-small-fixed-anchor-fail', 'D-small']
    p = new_page(doc, '小ぶり / 一辺だけ変えた不合格と、明示した補正',
                 'S=2.40u、a=8°、b=65°は両方で同じ。右AのXだけ +0.419634u、左は鏡対称に外へ補正する。', 'small-failure', ids)
    col = (CW - GAP) / 2
    for i, ident in enumerate(ids):
        x = M + i * (col + GAP)
        text(p, x, 123, LABELS[ident], 14, True, RED if i == 0 else TEAL, col)
        text(p, x, 148, ident, 11.5, True, INK, col)
        render(p, ident, 'under', x, 178, 228, 230)
        diag(p, ident, 'horizontal-section', x + 244, 178, col - 244, 230)
        diag(p, ident, 'root-gap-detail' if i == 0 else 'side-section', x, 425, col, 240)
        note(p, ident, x, 682, col, 12)
    text(p, M, 770, '補正で中央の見える幅は 0.557330 → 1.396598u へ増える。接続改善の代わりに起きた見え方の変化も残す。', 11.2, True, TEAL, CW)


def lower_trial(doc):
    ids = ['D-standard-v06', 'D-lower-heavy', 'D-lower-fuller-trial']
    p = compare_page(doc, '低め / 浅くなる77°と、張り出しが増える60°',
                     '同じ一辺2.80u。77°例は低い先端位置の比較点。60°例は低さと出幅を残したが外観不合格。',
                     ids, 'side', 'under', 'lower-trial')
    return p


def failures(doc):
    ids = ['D-inner', 'D-large-outer']
    p = new_page(doc, '不合格の位置 / 中央寄りと「大きめ + 外寄り」',
                 '値を丸めたり別の位置へ置き換えず、失敗した保存原本から空隙・突出の位置を図示する。', 'geometry-failures', ids)
    col = (CW - GAP) / 2
    for i, ident in enumerate(ids):
        x = M + i * (col + GAP)
        text(p, x, 122, ident + ' / 接続不合格', 14, True, RED, col)
        diag(p, ident, 'root-gap-detail', x, 154, col, 300)
        diag(p, ident, 'side-section' if i == 0 else 'limit-projection', x, 463, col, 224)
        note(p, ident, x, 703, col, 12)
    text(p, M, 770, '中央が見えることや、south面が重なることだけで接続合格にしない。辺全体・前脇の空隙・背面を別々に検査。', 10.7, False, MUTED, CW)


def lower_corners(doc):
    ids = ['D-standard-v06', 'D-large', 'D-higher-tip']
    p = new_page(doc, '下の角 / 大きめ・高めで増える自由な先端',
                 '大きめ・高めは静止幾何が成立しても、下側の角が目立つため外観不合格。標準との違いを残す。', 'lower-corner-review', ids)
    col = (CW - 2 * GAP) / 3
    for i, ident in enumerate(ids):
        x = M + i * (col + GAP)
        text(p, x, 121, LABELS[ident], 14, True, TEAL, col)
        text(p, x, 147, ident, 11.5, True, INK, col)
        render(p, ident, 'low_under', x, 176, col, 241)
        diag(p, ident, 'lower-detail', x, 430, col, 230)
        m = REPORTS[ident]['measurements']
        text(p, x, 676, '胸郭底より下：' + f(m['lower_tip_depth_u'], 6) + 'u', 11.4, True, INK, col)
        text(p, x, 701, '胴側面離隔：' + f(m['lower_side_separation_u'], 6) + 'u', 11.4, False, MUTED, col)
        para(p, x, 728, '付け根の埋没とは別項目。下側の角が目立つため外観不合格。' if i else '指定基準に残る末端の張り出し。数値をゼロへ置き換えない。', col, 10.8, 17, color=RED if i else INK)


def backs(doc):
    p = new_page(doc, '背面 / 依頼の9点を同じ視点で並べる',
                 '背面図は見え方の確認。突出の判定は保存座標から独立計測し、前側接続の結果とは分ける。', 'backs', NINE)
    col = (CW - 2 * GAP) / 3
    row_h = 210
    for idx, ident in enumerate(NINE):
        x = M + (idx % 3) * (col + GAP)
        y = 121 + (idx // 3) * row_h
        text(p, x, y, ident, 11.2, True, RED if ident == 'D-large-outer' else TEAL, col)
        render(p, ident, 'back', x, y + 24, col - 128, 172)
        val = REPORTS[ident]['measurements']['back_clearance_u']
        xx, ww = x + col - 121, 121
        para(p, xx, y + 50, '胸郭背面余裕\n' + f(val, 6) + 'u', ww, 10.8, 18, bold=True, color=RED if val < 0 else INK)
        para(p, xx, y + 110, '負：背面へ突出。' if val < 0 else 'この原本では背面内。', ww, 10.4, 17, color=MUTED)
    text(p, M, 769, 'D-large-outerの突出 0.098508u は、同じ補正を足せば複合も成立するとは限らないことを示す。', 11.2, True, RED, CW)


def inputs(doc):
    p = new_page(doc, '入力台帳 / 何を変え、どの方向へ補正したか',
                 '右(+X)側の基準角Aの差分。+dxは外、-dxは内、+dyは上、-dyは下、-dzは前。左はXを反転。', 'input-ledger', NINE + REJECTS)
    rows = [['原本ID', 'S [u]', 'a [°]', 'b [°]', 'dx [u]', 'dy [u]', 'dz [u]', '変更の意味']]
    brief = {
        'D-standard-v06': '指定v06原本とバイト一致。', 'D-small': '一辺縮小 + 外補正。',
        'D-large': '一辺3.00 + 内・前補正。', 'D-inner': '基準角だけ内へ。失敗を保持。',
        'D-outer': '外寄り + ハの字増 + 前補正。', 'D-higher-tip': '角固定、面角だけ55°。',
        'D-lower-heavy': '面角77° + 下・前補正。', 'D-large-outer': '大と外の差分を合成。失敗。',
        'D-small-low': '小と低めの差分を合成。', 'D-small-fixed-anchor-fail': '一辺だけ縮小。補正なしの失敗。',
        'D-lower-fuller-trial': '低い60°比較。外観不合格。',
    }
    for ident in NINE + REJECTS:
        c = CASES[ident]
        rows.append([ident, f(c['edge_u'], 2), f(c['yaw_deg'], 0), f(c['pitch_deg'], 0),
                     *[f(x, 6) for x in c['anchor_delta_u']], brief[ident]])
    y = table(p, M, 125, [223, 61, 55, 55, 103, 103, 103, CW - 703], rows, fs=10.6, rowmin=35)
    para(p, M, y + 20, '大きめの比較入力は一辺3.00u、内へ0.19u・前へ0.08uの補正を明示。7例は同じ式から出す代表点であり、不成立になっても入力を自動補正しない。', CW - 275, 12, 20)
    render(p, 'D-large', 'side', W - M - 245, y + 15, 245, 185)
    para(p, M, y + 85, '基準角はA0=(0.262561544, 21.780000000, -1.485417550)u。辺の外側B、south面全体、前・脇・背面を再構成後に照合する。', CW - 275, 11.6, 19)


def metrics(doc):
    p = new_page(doc, '測定と判定 / 幾何・見た目・採用を分ける',
                 '出幅pは胸郭前面から最も前の点。中央幅は胸郭・胴に隠れない輪郭の左右間。値はu、面積はu²。', 'measurement-ledger', NINE + REJECTS)
    rows = [['原本ID', '出幅p', '中央幅', '先端前縁Y', '白丸辺\n前余裕', '前根元\n空隙', '背面余裕', '幾何', '外観の状態']]
    states = {
        'D-standard-v06': '基準保持', 'D-small': '比較条件合格', 'D-large': '外観不合格',
        'D-inner': '接続不合格', 'D-outer': '比較条件合格', 'D-higher-tip': '外観不合格',
        'D-lower-heavy': '重みは不合格', 'D-large-outer': '接続不合格', 'D-small-low': '比較条件合格',
        'D-small-fixed-anchor-fail': '接続不合格', 'D-lower-fuller-trial': '外観不合格',
    }
    for ident in NINE + REJECTS:
        m = REPORTS[ident]['measurements']
        rows.append([ident, f(m['projection_u']), f(m['visible_center_gap_u']), f(m['front_tip_edge_y_u']),
                     f(m['edge_front_clearance_u']), f(m['front_root_gap_u']), f(m['back_clearance_u']),
                     '成立' if REPORTS[ident]['static_geometry_pass'] else '不成立', states[ident]])
    y = table(p, M, 126, [222, 72, 72, 84, 86, 86, 86, 76, CW - 784], rows, fs=10.4, rowmin=34)
    para(p, M, y + 17, '幾何は8成立・3不成立。外観は基準保持1・比較合格3・不合格7。先端前縁Yはnorth面の前寄りの辺を測定し、埋没部を含む面中心とは分ける。', CW, 12.2, 20, bold=True, color=TEAL)
    para(p, M, y + 69, '基準辺の前余裕・背面余裕は負なら突出。前根元空隙は正なら不成立。側面の支持領域がない場合はN/Aと記録し、0uへ置き換えない。詳しい6面・左右の値は independent-geometry.json / measurements.csv。', CW - 280, 11.5, 19)
    render(p, 'D-inner', 'under', W - M - 250, y + 67, 250, 166)


def limits(doc):
    p = new_page(doc, '成立範囲 / 黙って補正せず、先に崩れる条件を残す',
                 '確認した点をつなげて、入力域全体が成立すると断定しない。空隙や突出が出た値は失敗として保存する。', 'limits', ['D-inner', 'D-large-outer'])
    col = (CW - GAP) / 2
    for i, ident in enumerate(['D-inner', 'D-large-outer']):
        x = M + i * (col + GAP)
        text(p, x, 121, ident, 13, True, RED, col)
        diag(p, ident, 'horizontal-section', x, 149, col, 262)
    rows = [['確認した経路', '最初に崩れる境界', '意味と限界'],
            ['標準から基準角固定で縮小', 'S=2.793877905uを下回ると、外側の胸郭前面に付け根空隙。', '角と面方向を固定した、この縮小経路だけの結果。'],
            ['標準から基準角だけ内へ', '内移動0.006182260uを超えると、中央が閉じるより先に付け根空隙。', '内へ0.10uのD-innerを成立点へ置換しない。'],
            ['外寄りから大きめ補正を加算', 't=0.182280622、S=2.836456124uで白丸辺・根元前面が境界。', '背面はその後 t=0.317158620、S=2.863431724uで境界。'],
            ['低さを角度と位置で出す', '77°は浅くなる。60°は下側の角が大きく張り出す。', 'この2例の重み表現は外観不合格。']]
    y = table(p, M, 434, [220, 377, CW - 597], rows, fs=11.2, rowmin=38)
    para(p, M, y + 17, '境界では接触し、それを越えると破れる。3番目はS=2.8+0.2t、a=14°、b=65°、A差分=(0.1-0.19t,0,-0.1-0.08t)。全入力域の証明や、自動補正の許可ではない。', CW, 11.6, 18.5, color=MUTED)


def reproduce(doc):
    p = new_page(doc, '編集原本 / 同じ立方体を再現して比較する',
                 'Generic/freeのBlockbench保存原本。全身29要素を保持し、無地比較では首・胸郭・胴・腰・左右バストを表示。', 'reproduction', ['D-standard-v06'])
    render(p, 'D-standard-v06', 'front', M, 133, 315, 314)
    image(p, HERE / 'figures/diagnostics/anchor-edge-identification.png', M, 458, 315, 214,
          'Editable source retains rigid cube parameters', bg=False)
    x, w = M + 340, CW - 340
    text(p, x, 129, '原本を開く', 17, True, TEAL, w)
    y = para(p, x, 165, '1. models/ の9点、rejected/ の診断用2点を .bbmodel として開く。基準原本へ上書きしない。', w, 12.5, 21)
    y = para(p, x, y + 12, '2. breast_R / breast_L を選び、from/toの各軸差がS、rotationが[-b,-s a,0]であることを確認する。左右各1箱・6面を保持。', w, 12.5, 21)
    y = para(p, x, y + 12, '3. 新規派生のoriginは基準角A。標準だけは元の内部支点を保持するため、同じorigin規則へ書き換えない。', w, 12.5, 21)
    y = para(p, x, y + 12, '4. 同じ入力から再現するときはbuild_study.pyの式を使い、再構成した8頂点で辺・south付け根面・背面を検査する。', w, 12.5, 21)
    y += 19
    text(p, x, y, '再現の順序 / tools/', 16, True, TEAL, w)
    y += 37
    for name, role in [
        ('build_study.py', '記録した入力から別版原本を配置'),
        ('verify_saved.py', '保存JSONから独立に構造・静止幾何を検査'),
        ('render_study.py', '共通カメラで無地比較を描画'),
        ('compose_review.py', '保存図と独立測定からこのPDFを組版'),
    ]:
        text(p, x, y, name, 11.6, True, INK, 210)
        para(p, x + 219, y, role, w - 219, 11.6, 18)
        y += 36
    para(p, M, 712, '確認範囲：保存JSON、静止した固体、比較レンダーとPDF。Blockbench GUIで開いて保存し直す往復検証、衣服、関節運動、アニメーション、MOD実装は今回の合格範囲に含めない。', CW, 12, 20, color=MUTED)
    text(p, M, 769, '原本の閲覧には再生成不要。S・a・b専用スライダーはない。01-01の比較設計までで、01-02へ進めない。', 11.2, True, TEAL, CW)


def sources(doc):
    p = new_page(doc, '出所・保持 / 次のレビューに引き継ぐもの',
                 '最新版の作業ブランチを照合してv07の後へ追加。v06 Dのバイト・標準胸郭と胴・BODY-R5を保持した。', 'sources', ['D-standard-v06'])
    source_rows = [
        ['固定資料', '版と役割'],
        ['v06 D-standard / 02c1a698', '今回の見た目基準。S2.80u・a8°・b65°。v08標準はバイト一致。'],
        ['B-F2 v17 / 同じ固定保存点', '胸郭6.20×3.60×3.20u、胴4.90×3.00×2.00uの形状基準。'],
        ['BODY-R5 / F-bust-small__measurement', '標準身体の既存原本。今回の胸郭・胴の形状と一致。'],
        ['v07 / c6eb61d0', '先端面全面露出の試行と、その失敗を記録した比較履歴。'],
        ['IMG_0135 / IMG_0132', '白丸の対応箇所と、上から見たハの字。寸法は画像から推定しない。'],
    ]
    y = table(p, M, 126, [355, CW - 355], source_rows, fs=11.6, rowmin=36)
    links = [
        ('v06 D-standard 編集原本', GH + BASE + '/' + PREFIX + 'bust-cube-study/v06/models/D-standard.bbmodel'),
        ('B-F2 v17 編集原本', GH + BASE + '/' + PREFIX + 'roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel'),
        ('BODY-R5 標準・測定直立', GH + BASE + '/' + PREFIX + 'body-r5/models/F-bust-small__measurement.bbmodel'),
        ('v07 比較と保存確認', GH + CONTINUATION + '/' + PREFIX + 'bust-cube-study/v07/README.md'),
    ]
    text(p, M, y + 20, '固定リンク / タイトルをクリック', 15, True, TEAL, CW)
    yy = y + 52
    for label, url in links:
        text(p, M, yy, label, 12.1, True, TEAL, 430)
        p.insert_link({'kind': fitz.LINK_URI, 'from': fitz.Rect(M, yy, M + 470, yy + 20), 'uri': url})
        yy += 29
    render(p, 'D-standard-v06', 'under', W - M - 290, y + 24, 290, 263)
    para(p, M, yy + 16, 'v06 D SHA-256：\ne7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d', CW - 310, 10.8, 18)
    para(p, M, yy + 72, '各入力・座標・原本ハッシュ：cases.json。独立測定：independent-geometry.json / measurements.csv。外観：appearance-review.json。失敗境界：failure-boundaries.json。', CW - 310, 11.1, 18)
    para(p, M, 738, '未成立の点：大きめ・高めの下角、低めの重み、中央寄りと複合の接続。基準と比較合格3点を残し、不合格を隠さず次の判断へ渡す。正式採用・MOD実装の決定はしない。', CW, 12.1, 20, bold=True, color=TEAL)


def finish(doc):
    count = len(doc)
    for p in doc:
        p.draw_line((M, 802), (W - M, 802), color=LINE, width=.65)
        text(p, M, 810, STATUS + ' / v08 / 2026-12-12 JST', 9.4, False, MUTED)
        text(p, W - M - 65, 810, f'{p.number + 1:02d} / {count:02d}', 9.4, True, TEAL, 65)
    doc.set_metadata({'title': 'LifeRP 01-01 v08 | v06 Dを基準とする2立方体の比較設計',
                      'author': 'LifeRP Design', 'subject': STATUS,
                      'keywords': 'LifeRP,Blockbench,v08,two cubes,anchor,comparison'})
    doc.set_toc([[1, p['title'], p['page']] for p in PAGES])
    out = HERE / 'review.pdf'
    doc.save(out, garbage=4, deflate=True)
    doc.close()
    reopened = fitz.open(out)
    checks = []
    for p in reopened:
        content = p.get_text()
        assert STATUS in content and '\ufffd' not in content, ('text corruption', p.number + 1)
        spans = [s for b in p.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans']]
        assert spans, ('empty text', p.number + 1)
        for s in spans:
            x0, y0, x1, y1 = s['bbox']
            assert x0 >= 0 and y0 >= 0 and x1 <= W + .1 and y1 <= H + .1, ('text cropped', p.number + 1, s)
        image_checks = []
        for item in p.get_image_info():
            a, b, c, d, _, _ = item['transform']
            sx, sy = math.hypot(a, b) / item['width'], math.hypot(c, d) / item['height']
            ratio = sx / sy
            assert abs(ratio - 1) < 1e-5, ('aspect', p.number + 1, ratio)
            rect = list(item['bbox'])
            assert rect[0] >= M - 1 and rect[1] >= 115 and rect[2] <= W - M + 1 and rect[3] <= 788.1
            image_checks.append({'bbox': rect, 'pixel_size': [item['width'], item['height']],
                                 'horizontal_to_vertical_scale_ratio': ratio, 'pass': True})
        assert image_checks, ('unillustrated page', p.number + 1)
        proof = TMP / f'page-{p.number + 1:02d}-mupdf.png'
        p.get_pixmap(matrix=fitz.Matrix(1.2, 1.2), alpha=False).save(proof)
        checks.append({'page': p.number + 1, 'status_present': True, 'text_chars': len(content),
                       'text_crop_pass': True, 'image_count': len(image_checks),
                       'image_aspect_checks': image_checks, 'mupdf_render': str(proof),
                       'mupdf_png_sha256': sha(proof)})
    # Contact sheets aid human review; they are proof outputs, never source art.
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 19)
    for start in range(0, count, 6):
        sheet = Image.new('RGB', (1800, 920), '#dce6e9')
        draw = ImageDraw.Draw(sheet)
        for j, num in enumerate(range(start + 1, min(start + 7, count + 1))):
            thumb = Image.open(TMP / f'page-{num:02d}-mupdf.png').convert('RGB')
            thumb.thumbnail((580, 410))
            x, y = (j % 3) * 600 + 10, (j // 3) * 460 + 36
            sheet.paste(thumb, (x, y))
            draw.text((x, y - 29), f'PAGE {num:02d}', font=font, fill='#123340')
        sheet.save(TMP / f'contact-{start + 1:02d}-{min(start + 6, count):02d}.png')
    audit = {'edition': 'P01-01-BUST-ANCHOR-v08', 'page_count': count, 'page_size': 'A3 landscape',
             'pdf': {'path': 'review.pdf', 'bytes': out.stat().st_size, 'sha256': sha(out)},
             'font_sha256': {k: sha(v) for k, v in FONTFILES.items()},
             'font_method': 'NotoSansCJK Regular/Bold CFF subset retain_gids=True; reopened with MuPDF',
             'source_data_sha256': {str(p.relative_to(HERE)): sha(p) for p in [HERE / 'data/cases.json', HERE / 'data/independent-geometry.json'] +
                                    [p for p in [HERE / 'data/appearance-review.json', HERE / 'data/failure-boundaries.json'] if p.exists()]},
             'page_map': PAGES, 'text_boxes': TEXT, 'figure_placements': FIGURES, 'page_checks': checks,
             'all_pages_illustrated': True, 'visual_review_complete': False,
             'scope': 'layout and rasterization verification only; human visual proof follows'}
    (HERE / 'data/pdf-layout.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'pdf': str(out), 'pages': count, 'bytes': out.stat().st_size,
                      'sha256': sha(out), 'proof_dir': str(TMP)}, ensure_ascii=False))


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    CASES.update({c['id']: c for c in read(HERE / 'data/cases.json')['cases']})
    REPORTS.update({c['id']: c for c in read(HERE / 'data/independent-geometry.json')['cases']})
    assert set(CASES) == set(NINE + REJECTS) == set(REPORTS)
    for ident, c in CASES.items():
        assert sha(REPO / c['path']) == c['sha256'] == REPORTS[ident]['sha256'], ('stale model', ident)
    data = read(HERE / 'data/appearance-review.json')
    APPEARANCE.update({c['id']: c for c in data['cases']})
    assert set(APPEARANCE) == set(CASES)
    for ident, a in APPEARANCE.items():
        assert a['model_sha256'] == CASES[ident]['sha256']
        for v in a['reviewed_views'].values():
            assert sha(HERE / v['path']) == v['sha256'], ('stale appearance image', ident, v['path'])
    init_fonts()
    doc = fitz.open()
    overview(doc)
    correspondence(doc)
    anchor_rule(doc)
    compare_page(doc, '最初の3例 / 正面と真横で量と先端位置を比べる',
                 '角・付け根・背面・左右分離の継続条件を確認。低め77°の「重み」は未成立として残し、比較範囲だけを広げた。',
                 ['D-standard-v06', 'D-small', 'D-lower-heavy'])
    compare_page(doc, '最初の3例 / 水平断面と斜め下で接続を確認',
                 '初期ゲート保存は5視点。水平断面は全例作成後の最終検版で追録・再照合。Y=20uでハの字・中央の胸郭・接続を読む。',
                 ['D-standard-v06', 'D-small', 'D-lower-heavy'], 'horizontal-section', 'under', 'initial-sections')
    root_tip(doc)
    small_failure(doc)
    lower_trial(doc)
    compare_page(doc, '小ぶり・標準・大きめ / 同じ開きと面角',
                 'a=8°、b=65°を保持。一辺S=2.40 / 2.80 / 3.00u。サイズによる位置補正を別入力として記録。',
                 ['D-small', 'D-standard-v06', 'D-large'])
    compare_page(doc, 'サイズの断面 / 中央幅と先端面の量',
                 '出幅と中央幅は結果。大きめの中央幅0.154844u、下側の突出0.406778uを見た目と併記する。',
                 ['D-small', 'D-standard-v06', 'D-large'], 'horizontal-section', 'under', 'size-sections')
    compare_page(doc, '中央寄り・標準・外寄り / 同じ一辺2.80u',
                 '中央寄りはAを内へ0.10u。外寄りはAを外へ0.10u、開きを14°へ、前へ0.10u補正。',
                 ['D-inner', 'D-standard-v06', 'D-outer'])
    compare_page(doc, '内外の断面 / 中央が見えても接続は別判定',
                 'D-innerの中央幅は残るが、外側の付け根に空隙。D-outerは前面・背面の余裕が小さい。',
                 ['D-inner', 'D-standard-v06', 'D-outer'], 'horizontal-section', 'under', 'opening-sections')
    compare_page(doc, '高め・標準・低め / 専用の上向き形状を増やさない',
                 '先端前縁は標準に対し高め+0.244036u、低め-0.390574u。角度以外に動かした位置も記録。',
                 ['D-higher-tip', 'D-standard-v06', 'D-lower-heavy'])
    compare_page(doc, '高さの断面 / 先端の位置と見える面積',
                 '面角を変えると前への出幅も変わる。低い先端位置の成立と、下へ重みがある印象を分ける。',
                 ['D-higher-tip', 'D-standard-v06', 'D-lower-heavy'], 'horizontal-section', 'under', 'pitch-sections')
    compare_page(doc, '複合2点 / 補正を合成して、そのまま確認する',
                 '大きめ+外寄りと、小ぶり+低め。別のプリセットや箱構成を足さず、同じ式へ差分を合成。',
                 ['D-large-outer', 'D-small-low'])
    compare_page(doc, '複合の断面 / 片方が成立しても、両方とは限らない',
                 '小ぶり+低めの先端前縁は小ぶりより0.363349u低く、標準とは-0.000826u差。重い形の合格とはしない。',
                 ['D-large-outer', 'D-small-low'], 'horizontal-section', 'under', 'combined-sections')
    failures(doc)
    lower_corners(doc)
    backs(doc)
    inputs(doc)
    metrics(doc)
    limits(doc)
    reproduce(doc)
    sources(doc)
    assert len(doc) == 24
    finish(doc)


if __name__ == '__main__':
    main()
