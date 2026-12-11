#!/usr/bin/env python3
"""Japanese review of the saved v05 continuous cube placement law.

No model or rendering module is imported. All measurements come from the
independent saved-JSON audit; all figures are embedded from saved PNGs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import fitz
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
TMP = REPO / 'tmp/pdfs/bust-v05'
W, H = 1190.5511811023623, 841.8897637795276
M = 36.
CW = W - 2*M
INK = (.10, .17, .21)
MUTED = (.32, .40, .44)
TEAL = (.03, .42, .47)
RED = (.64, .20, .18)
GREEN = (.12, .42, .33)
PALE = (.95, .97, .98)
REDPALE = (.99, .95, .94)
LINE = (.81, .86, .88)
EDITION = 'P01-01-BUST-DEFORMATION-v05'
BASE = 'f037350fad0d687cdefddcbc3e91003799f75673'
BASE_URL = 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/' + BASE
STATUS = '外観不合格・正式採用なし'
FONTFILES = {}
FONTS = {}
TEXT = []
PLACEMENTS = []
PAGE_MAP = []
IMAGE_DOCS = {}
CASE_MAP = {}
REPORT_MAP = {}
ALL_TEXT = []


def read_json(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fonts():
    # Source strings and all input/report text are included. Retaining GIDs is
    # essential for the CFF CID mapping in the embedded Japanese OTF faces.
    text = Path(__file__).read_text()
    for p in (HERE/'data').glob('*.json'):
        text += p.read_text()
    for p in HERE.glob('*.md'):
        text += p.read_text()
    for weight, name in [('Regular', 'nr'), ('Bold', 'nb')]:
        face = TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-' + weight + '.ttc', fontNumber=0)
        sub = subset.Subsetter(options=subset.Options(retain_gids=True))
        sub.populate(text=text)
        sub.subset(face)
        file = TMP / ('NotoSansCJKjp-' + weight + '-v05.otf')
        face.save(file)
        FONTFILES[name] = file
        FONTS[name] = fitz.Font(fontfile=str(file))


def txt(p, x, y, s, fs=12, bold=False, color=INK, width=None):
    s = str(s)
    key = 'nb' if bold else 'nr'
    tw = FONTS[key].text_length(s, fontsize=fs)
    if width is not None:
        assert tw <= width+1e-5, ('text too wide', s, tw, width)
    assert x >= M-1 and x+tw <= W-M+1 and y >= 0 and y+1.35*fs < H-17, (s,x,y,tw)
    p.insert_text((x, y+fs), s, fontname=key, fontsize=fs, color=color)
    TEXT.append({'page': p.number+1, 'text': s, 'bbox_pt': [x,y,x+tw,y+1.35*fs]})
    return y+1.55*fs


def wrap(s, width, fs=12, bold=False):
    key = 'nb' if bold else 'nr'
    result = []
    line = ''
    for c in str(s)+'\n':
        if c == '\n' or FONTS[key].text_length(line+c, fontsize=fs) > width:
            result.append(line)
            line = '' if c == '\n' else c
        else:
            line += c
    return result


def paragraph(p, x, y, s, width, fs=12, leading=None, bold=False, color=INK):
    leading = leading or 1.65*fs
    for line in wrap(s, width, fs, bold):
        if line:
            txt(p,x,y,line,fs,bold,color,width)
        y += leading
    return y


def box(p, x, y, width, height, title, body, color=TEAL, fs=13):
    p.draw_rect(fitz.Rect(x,y,x+width,y+height), color=LINE, fill=PALE, width=.6)
    txt(p,x+14,y+13,title,15,True,color,width-28)
    end = paragraph(p,x+14,y+42,body,width-28,fs,20)
    assert end <= y+height-9,(title,end,y+height)


def page(doc, title, subtitle, section, case_ids=None):
    p = doc.new_page(width=W,height=H)
    for name, path in FONTFILES.items():
        p.insert_font(fontname=name,fontfile=str(path))
    txt(p,M,15,'LifeRP 01-01 / BUST DEFORMATION v05 / REVIEW',10,True,TEAL)
    txt(p,M,40,title,24,True,INK,850)
    sw = FONTS['nb'].text_length(STATUS,fontsize=12)
    p.draw_rect(fitz.Rect(W-M-sw-24,38,W-M,66),color=None,fill=REDPALE)
    txt(p,W-M-sw-12,43,STATUS,12,True,RED)
    paragraph(p,M,79,subtitle,CW,11.5,17,color=MUTED)
    PAGE_MAP.append({'page':p.number+1,'title':title,'section':section,'case_ids':case_ids or []})
    return p


def footer(p,total):
    p.draw_line((M,H-40),(W-M,H-40),color=LINE,width=.6)
    txt(p,M,H-34,STATUS,10,True,RED)
    txt(p,M+238,H-34,'静止形状の比較検証 / 1ブロック＝1m＝16u / 2026-12-12',9,color=MUTED)
    txt(p,W-M-50,H-34,f'{p.number+1} / {total}',10,True,TEAL)


def figure(p,path,dest,clip=None):
    path = Path(path)
    assert path.is_file(),path
    if path not in IMAGE_DOCS:
        with Image.open(path) as image:
            iw, ih = image.size
        d=fitz.open();q=d.new_page(width=iw,height=ih)
        q.insert_image(q.rect,filename=str(path));IMAGE_DOCS[path]=d
    d=IMAGE_DOCS[path]
    source=fitz.Rect(clip) if clip else d[0].rect
    dest=fitz.Rect(dest)
    assert dest.x0>=M-1 and dest.x1<=W-M+1 and dest.y1<=H-43,(path,dest)
    p.show_pdf_page(dest,d,0,clip=source,keep_proportion=True)
    PLACEMENTS.append({'page':p.number+1,'source':str(path.relative_to(HERE)),
                       'source_sha256':sha(path),'source_clip_px':list(source),
                       'destination_pt':list(dest),'operation':'Saved PNG embedded; PDF viewport only'})


def image_fit(p,path,x,y,width,height,clip=None):
    figure(p,path,[x,y,x+width,y+height],clip)


def table(p,x,y,colwidths,rows,fs=11,rowheight=29,headerheight=None,colors=None):
    total=sum(colwidths)
    headerheight=headerheight or rowheight
    bottom=y
    for ri,row in enumerate(rows):
        hh=headerheight if ri==0 else rowheight
        p.draw_rect(fitz.Rect(x,bottom,x+total,bottom+hh),color=LINE,width=.5,fill=PALE if ri==0 else (1,1,1))
        xx=x
        for ci,(cell,width) in enumerate(zip(row,colwidths)):
            if ci:
                p.draw_line((xx,bottom),(xx,bottom+hh),color=LINE,width=.5)
            lines=str(cell).split('\n')
            sy=bottom+(hh-len(lines)*fs*1.25)/2-1
            color=TEAL if ri==0 else (colors[ri-1] if colors else INK)
            for line in lines:
                txt(p,xx+7,sy,line,fs,ri==0,color,width-14)
                sy+=fs*1.25
            xx+=width
        bottom+=hh
    assert bottom<=H-43,('table overflow',bottom)
    return bottom


def f(value,n=3):
    if value is None:
        return 'なし'
    if abs(float(value))<.5*10**-n:
        value=0
    return f'{value:.{n}f}'


def series_cases(series):
    return [c for c in CASE_MAP.values() if c['series']==series]


def series_figure(series,kind):
    # Renderer may append the fixed projection to mixed series filenames.
    matches=sorted((HERE/'figures').glob(series+'*'+'-'+kind+'.png'))
    assert len(matches)==1,(series,kind,matches)
    return matches[0]


SERIES_TITLES={
 'outward':'外向き8°を固定：小さい出幅から大きい出幅へ',
 'downward':'下向き15°を固定：小さい出幅から大きい出幅へ',
 'mixed-1':'外向き8°＋下向き15°：出幅0.32uで間隔を変える',
 'mixed-2':'外向き8°＋下向き15°：出幅0.64uで間隔を変える',
 'mixed-3':'外向き8°＋下向き15°：出幅0.96uで間隔を変える',
}


def intro(doc,reports,appearance):
    count=len(reports['cases'])
    passed=reports['summary']['geometric_pass_count']
    p=page(doc,'バストの大きさと形を、ひとつの連続配置式で扱う',
           'サイズ・左右間隔・面の向きを独立入力にする。v04の外観不合格は維持し、B・Cは検証点として参照する。','overview')
    box(p,M,123,534,133,'今回、設計したもの',
        '左右各1個の立方体を、出幅 p、中心間隔 D、外向き α、下向き β から配置する式。大きさを変えても、面の向きや箱の辺長を自動で変えない。')
    box(p,606,123,CW-570,133,'今回の結論',
        f'{count}点中、静止接続の数値条件が成立したのは{passed}点。外観合格・正式採用はなし。比較原本とPDFを残し、採用する体格への派生制作は止める。',color=RED)
    table(p,M,283,[180,270,CW-450],[
      ['入力','意味','変更するときに保持するもの'],
      ['サイズ p [u]','胸郭前面から最前部までの出幅','立方体の一辺2.80u、左右間隔、外向き、下向き'],
      ['開き D [u]','左右の箱の中心のX方向距離','出幅、外向き、下向き'],
      ['トップ面の向き α / β [°]','外向きの方位角 / 下向きの仰角','出幅、中心間隔。トップ面はローカル north 面'],
    ],fs=12,rowheight=38)
    txt(p,M,465,'このPDFの読み方',16,True,TEAL)
    paragraph(p,M,494,
      '3-4頁：外向きを固定した大小。5-6頁：下向きを固定した大小。7-12頁：外向きと下向きを混ぜ、出幅と間隔を組み合わせる。13頁以降：成立範囲、Lean・薄い胸郭への数値適用、外観不合格の理由。',CW,14,23)
    paragraph(p,M,582,
      '0.32、0.48、0.64、0.96、1.28uは比較点。0.64uは標準値にも上限にもしていない。入力を許容値へ丸めず、成立しない入力はそのままの形と破れた条件を記録した。',CW,14,23)
    paragraph(p,M,657,
      '標準B-F2 v17・BODY-R5・v03・v04は保持。女性の今回の試作だけ胸郭の総幅を0.40u縮め、胴は元の身体ごとに固定。胸郭とバストの下端は揃えていない。',CW,14,23)
    txt(p,M,754,'起点：v04の後続保存 f037350 / 編集原本25点は本PDFと同じ保存版にまとめる。',11,True,TEAL)


def rule_page(doc):
    p=page(doc,'配置の式と、見えている間隔の測り分け',
      '+Yが上、−Zが前。sは右+1・左−1。h＝2.80/2、胸郭前面を zf とする。','law')
    box(p,M,122,535,259,'1｜位置と面の向きを別々に決める',
      'R＝Ry(−sα) Rx(−β)\n'
      'Ez＝h × Σ|RのZ行の成分|\n'
      'C＝(sD/2, 胸郭の高さの中央, zf−p＋Ez)\n'
      '面法線 n＝(s sinα cosβ, −sinβ, −cosα cosβ)\n'
      'したがって、実際の面の外向きはα、下向きはβ。pやDを変えてもこの法線は変わらない。',fs=13)
    box(p,607,122,CW-571,259,'2｜付け根を重なりの内側に置く',
      'Cを通るZ方向の直線で、立方体と胸郭が重なる区間 [L,U] を求める。付け根 P はその中点。保存する箱の回転前中心は P＋Rの逆回転(C−P)。\n'
      '区間が空なら付け根不成立。別の姿形へ置換しない。箱の位置と埋め込みを変え、左右各1個・6面の立方体を維持する。',fs=13)
    txt(p,M,408,'同じ「間隔」でも、測る対象を分ける',17,True,TEAL)
    table(p,M,440,[215,430,CW-645],[
      ['記号・測定値','測る対象','判定での扱い'],
      ['D：中心間隔','左右の箱中心のX座標の差','入力値と実測値を照合'],
      ['面間隔','左右の north 面の正面投影の内側端','面の向きによる見かけの変化'],
      ['露出間隔','胸郭前面より前に出た部分だけの輪郭','中央の空きと、奥の胸郭の見え方'],
      ['正面外端の張出','正面から見える箱の外端−胸郭の外端','胸郭X外の側面は、前面より奥でも可視'],
      ['背面余裕 / 下空き / 脇空き','胸郭背面までの余裕 / 支持面との空隙','背面余裕<0、空隙>0は不成立'],
    ],fs=12,rowheight=37)
    paragraph(p,M,691,
      '面中央の出幅も別記する。最前部の出幅pが同じでも、回転した面の中央が出る量は異なる。胸郭前面より前だけの外端は補助値としてJSONに残す。正面で見える脇の側面まで除外しない。',CW,13,21)
    paragraph(p,M,748,
      '胸郭の上下に箱が収まる範囲は今回の配置式の検証条件。下端一致を要求する条件ではない。底面の段差と、根元に空気が挟まる空洞を分けて調べる。',CW,11.5,18)


def appearance_page(doc,series):
    cases=series_cases(series)
    p=page(doc,SERIES_TITLES[series],
      '同一の無地材質・照明・カメラ。上から正面、真横、斜め下。図は入力を変更せず保存した立方体を描いている。','appearance-comparison',[c['id'] for c in cases])
    col=CW/5
    for i,c in enumerate(cases):
        x=M+col*i+42
        inp=c['input']
        txt(p,x,109,c['id'],10.5,True,TEAL,col-45)
        txt(p,x,124,f"p {f(inp['projection_u'])} / D {f(inp['center_spacing_u'])}u",10,False,INK,col-45)
        txt(p,x,139,f"α {f(inp['outward_deg'],1)}° / β {f(inp['downward_deg'],1)}°",10,False,INK,col-45)
    # The title/measurement footer of the saved board is repeated as vector
    # text in this PDF. Only the complete three-view drawing area is shown.
    image_fit(p,series_figure(series,'views'),M,155,CW,622,clip=[0,270,2992,2024])
    txt(p,M,783,'入力値は各列上、実際の出幅・間隔・面角度と接続判定は次頁。外観の合格を数値条件だけで決めない。',9.5,color=MUTED)


def measurements_page(doc,series):
    cases=series_cases(series)
    p=page(doc,SERIES_TITLES[series].split('：')[0]+'：断面と実測',
      '上段：右箱の中心Xを通る真横断面。下段：Y=20uの水平断面。青は胸郭、灰は胴、黄はバスト。保存した実形状から切る。','section-and-measurement',[c['id'] for c in cases])
    col=CW/5
    for i,c in enumerate(cases):
        txt(p,M+col*i+42,109,c['id'],11,True,TEAL,col-45)
    image_fit(p,series_figure(series,'sections'),M,130,CW,404,clip=[0,270,2992,1350])
    rows=[['ID','出幅p [u]\n入力 / 実測','間隔D [u]\n入力 / 実測','面角度α / β [°]\n入力 → 実測',
           '面中央\n出幅 [u]','面間隔\n[u]','露出間隔\n[u]','正面張出\n[u]','背面余裕\n[u]','下空き\n[u]','脇空き\n[u]','静止接続']]
    for c in cases:
        r=REPORT_MAP[c['id']];i=c['input'];m=r['measurements']
        rows.append([c['id'],f"{f(i['projection_u'])} / {f(m['projection_u'])}",
          f"{f(i['center_spacing_u'])} / {f(m['center_spacing_u'])}",
          f"{f(i['outward_deg'],1)} / {f(i['downward_deg'],1)}\n→ {f(m['outward_deg'],1)} / {f(m['downward_deg'],1)}",
          f(m['front_face_center_projection_u']),f(m['front_face_gap_u']),f(m['exposed_gap_u']),
          f(m['visible_outboard_u']),f(m['back_clearance_u']),f(m['anterior_root_gap_u']),f(m['lateral_root_gap_u']),
          '成立' if r['geometric_pass'] else '不成立'])
    widths=[97,102,102,142,81,78,82,82,82,78,78,CW-1004]
    table(p,M,552,widths,rows,fs=9.5,rowheight=31,headerheight=35,
          colors=[GREEN if REPORT_MAP[c['id']]['geometric_pass'] else RED for c in cases])
    paragraph(p,M,752,
      '全長はu。左右対称につき、張出は左右の小さい方、余裕は最小値、空隙は最大値。丸め表示0.000でも、判定は元の計算値と1e−8uの許容誤差を使う。',CW,10.5,16)
    txt(p,M,785,'成立＝この静止接続の数値条件のみ。板・棚に見える形は、成立していても外観不合格。',10,True,RED)


def make_analysis_data(reports,appearance):
    ranges=read_json(HERE/'data/ranges.json')
    assert ranges['independent_saved_audit_sha256']==sha(HERE/'data/independent-geometry.json'), 'ranges are stale'
    slices={s['id']:s for s in ranges['slices']}
    labels={
      'no_back_breakout':'背面へ突き抜け',
      'no_front_or_lower_root_air_gap':'前・下の付け根に空隙',
      'no_lateral_root_air_gap':'脇の付け根に空隙',
      'visible_outline_outside_chest':'正面外端が胸郭より内側',
      'visible_central_slot_positive':'中央の露出間隔が消える',
      'central_ray_chest_visible':'中央の奥の胸郭が見えない',
    }
    def failure_label(probe):
        if probe is None:return '探索端。境界は未確定'
        return '・'.join(dict.fromkeys(labels.get(x,x) for x in probe['failures']))
    def interval_label(s):
        if not s['intervals']:return '成立区間なし'
        i=s['intervals'][0]
        return '約'+f(i['lower_u'],6)+('＊' if i['lower_is_search_limit'] else '')+'〜'+f(i['upper_u'],6)+('＊' if i['upper_is_search_limit'] else '')
    projection_rows=[['固定条件（標準胸郭）','pの数値成立区間 [u]','小さい側で先に破れる条件','大きい側で先に破れる条件']]
    for sid,label in [('standard-outward-projection','α8° / β0° / D3.20u'),
                      ('standard-downward-projection','α0° / β15° / D3.20u'),
                      ('standard-mixed-projection','α8° / β15° / D2.70u')]:
        ss=slices[sid];ii=ss['intervals'][0]
        projection_rows.append([label,interval_label(ss),failure_label(ii['below']),failure_label(ii['above'])])
    opening_rows=[['α8° / β15°を固定','Dの数値成立区間 [u]','狭い側で先に破れる条件','広い側で先に破れる条件']]
    for value in [.32,.64,.96]:
        ss=slices[f'standard-mixed-opening-p{value:.2f}']
        if ss['intervals']:
            ii=ss['intervals'][0]
            opening_rows.append([f'p={value:.2f}u',interval_label(ss),failure_label(ii['below']),failure_label(ii['above'])])
        else:
            reason='背面突き抜けが全探索点に残る' if value==.32 else '前・下の空隙が全探索点に残る'
            opening_rows.append([f'p={value:.2f}u','今回の探索ではなし',reason,'全域を別の形に置き換えない'])
    p13={'title':'数値が成立する範囲と、先に破れる条件',
      'subtitle':'同じ式を連続的に調べた1変数の切片。各区間は静止接続だけの結果で、外観の採用範囲ではない。',
      'section':'validity-ranges','blocks':[
        {'kind':'heading','text':'出幅 p を動かす'},
        {'kind':'table','widths':[265,285,280,CW-830],'rows':projection_rows,'fontsize':11,'rowheight':38,'headerheight':34},
        {'kind':'heading','text':'混合方向のまま、中心間隔 D を動かす'},
        {'kind':'table','widths':[220,285,305,CW-810],'rows':opening_rows,'fontsize':11,'rowheight':38,'headerheight':34},
        {'kind':'paragraph','text':'＊0.010000uは探索の下端。最小値や標準値ではない。境界は二分探索で絞った近似値で、表示された端点そのものの採用を保証しない。外観に合格した範囲は、今回の25点では得られていない。','fontsize':12,'leading':20,'gap':13},
        {'kind':'paragraph','text':'探索：外向きのpは0.01〜3.60u、下向き・混合のpは0.02〜2.00u、混合のDは2.20〜3.50u。粗い刻みは0.02u、境界の区間幅は1e−7u以下。細い未検出区間や全入力空間の合格を証明する検査ではない。','fontsize':12,'leading':20,'gap':13},
        {'kind':'paragraph','text':'角度の中間も30点で数値確認。αだけ、βだけ、両方を指定して動かし、p・Dは一定にした。入力と実測の最大誤差は長さ8e−16u未満、角度4e−15°未満。途中で接続が破れても入力を補正していない。','fontsize':12,'leading':20,'gap':0},
    ]}
    transfers=ranges['transfers']
    by_case={}
    for tr in transfers:by_case.setdefault(tr['source_case_id'],{})[tr['body']]=tr
    transfer_rows=[['標準で数値成立した入力','p / D [u]','α / β [°]','薄い胸郭：判定・背面余裕','Lean：判定・背面余裕']]
    for ident,pair in by_case.items():
        inp=pair['thin']['input']
        cells=[]
        for body in ['thin','lean']:
            tr=pair[body];mm=tr['measurements']
            result=('成立' if tr['geometric_pass'] else '不成立')+' / '+f(mm['back_clearance_u'])+'u'
            if mm['lateral_root_gap_u']>1e-8:result+=' / 脇空き '+f(mm['lateral_root_gap_u'])+'u'
            cells.append(result)
        transfer_rows.append([ident,f(inp['projection_u'])+' / '+f(inp['center_spacing_u']),
                              f(inp['outward_deg'],1)+' / '+f(inp['downward_deg'],1),*cells])
    source_rows=[['身体','胸郭幅：原本→今回 [u]','胸郭奥行き [u]','胴の扱い'],
      ['標準','6.20 → 5.80','3.20','元の胴を固定'],
      ['薄い胸郭','6.20 → 5.80','2.70','薄い胸郭の原本の胴を固定'],
      ['Lean','6.06 → 5.66','2.62','Lean原本の胴を固定']]
    p14={'title':'Lean・薄い胸郭：同じ入力を数値だけ転用する',
      'subtitle':'標準で外観合格がないため、体格への派生モデル制作は停止。以下は同じ式と保存済みの身体寸法による条件付きの数値確認。',
      'section':'body-transfer','blocks':[
        {'kind':'table','widths':[150,340,220,CW-710],'rows':source_rows,'fontsize':11.5,'rowheight':30,'headerheight':30,'gap':17},
        {'kind':'table','widths':[215,155,120,285,CW-775],'rows':transfer_rows,'fontsize':10.5,'rowheight':29,'headerheight':33,'gap':16},
        {'kind':'paragraph','text':f"標準で数値成立した{len(by_case)}入力を、薄い胸郭とLeanの計{len(transfers)}条件へ適用。数値成立は{sum(t['geometric_pass'] for t in transfers)}条件。背面余裕が負なら、その量だけ背面へ突き抜ける。薄い胸郭・Leanの外観合格は判定していない。",'fontsize':12,'leading':19,'gap':12},
        {'kind':'paragraph','text':'下向き15°では、下側空隙をなくす条件は p≤0.724693u。背面へ出ない条件は薄い胸郭 p≥0.729286u、Lean p≥0.809286u。この配置では両条件を同時に満たせず、サイズや角度を勝手に変えて成立させない。','fontsize':12,'leading':19,'gap':0},
    ]}
    rows=[['対象','外観不合格の理由'],
      ['外向き：5点','大きい四角い2枚の板が残る。斜め下では、胸郭の下の横段が左右をつなぐ棚に見える。'],
      ['下向き：5点','小さい出幅は横長の帯、大きい出幅は傾いたパネル。真横の四角い側面が強く残る。'],
      ['混合・p0.32：5点','前に出る部分が三角形の折れ板に見える。間隔を広げると脇の四角い側面が目立つ。'],
      ['混合・p0.64：5点','中央の奥行きは読めるが、折った装甲板に見える。数値成立のD2.70でも共通の横帯が残る。'],
      ['混合・p0.96：5点','前面と下縁が厚いパネルに見える。間隔を変えても、傾いた四角い側面と共通の棚が残る。']]
    p15={'title':'接続が成立しても、板・棚に見えるものは外観不合格',
      'subtitle':'全25点の正面・真横・斜め下を確認。面方向が入力どおりであることと、胸郭から自然に続く外観であることを分ける。',
      'section':'appearance-verdict','blocks':[
        {'kind':'pair_images','height':236,'items':[
          {'path':'renders/outward-03__under.png','caption':'outward-03：p0.64 / D3.20 / 外8°・下0°'},
          {'path':'renders/mixed-2-03__under.png','caption':'mixed-2-03：p0.64 / D2.70 / 外8°・下15°'}],'gap':15},
        {'kind':'table','widths':[230,CW-230],'rows':rows,'fontsize':11.5,'rowheight':37,'headerheight':31,'gap':17},
        {'kind':'paragraph','text':'底面の段差だけで不合格にはしていない。段差が左右をつなぐ共通の棚として目立つこと、大きい平面が別の板を取り付けたように見えることを外観不合格の理由とした。','fontsize':12.5,'leading':20,'gap':12},
        {'kind':'paragraph','text':'全案不採用・正式採用なし。今回の一辺2.80u・高さ中央固定・25点に対する結果であり、左右2立方体方式そのものが不可能という結論ではない。','fontsize':12.5,'leading':20,'bold':True,'warning':True,'gap':0},
    ]}
    payload={'edition':EDITION,'independent_geometry_sha256':sha(HERE/'data/independent-geometry.json'),
             'ranges_sha256':sha(HERE/'data/ranges.json'),'appearance_sha256':sha(HERE/'data/appearance-review.json'),
             'pages':[p13,p14,p15]}
    (HERE/'data/publication-analysis.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    return payload


def append_analysis_pages(doc,reports,appearance):
    """Compose the numeric range/transfer results and reviewed appearance."""
    data=make_analysis_data(reports,appearance)
    for record in data['pages']:
        p=page(doc,record['title'],record.get('subtitle',''),record.get('section','analysis'))
        y=122
        for part in record['blocks']:
            kind=part['kind']
            if kind=='heading':
                txt(p,M,y,part['text'],17,True,TEAL);y+=33
            elif kind=='paragraph':
                y=paragraph(p,M,y,part['text'],CW,part.get('fontsize',13),part.get('leading',21),
                            bold=part.get('bold',False),color=RED if part.get('warning') else INK)+part.get('gap',15)
            elif kind=='table':
                widths=part['widths'];assert abs(sum(widths)-CW)<.02,(widths,CW)
                y=table(p,M,y,widths,part['rows'],fs=part.get('fontsize',11),rowheight=part.get('rowheight',32),
                        headerheight=part.get('headerheight'))+part.get('gap',20)
            elif kind=='figure':
                height=part['height'];clip=part.get('clip')
                image_fit(p,HERE/part['path'],M,y,CW,height,clip);y+=height+part.get('gap',15)
            elif kind=='pair_images':
                height=part['height'];gap=28;ww=(CW-gap)/2
                for i,item in enumerate(part['items']):
                    xx=M+i*(ww+gap)
                    image_fit(p,HERE/item['path'],xx,y,ww,height)
                    txt(p,xx+16,y+height+5,item['caption'],11,True,TEAL,ww-32)
                y+=height+26+part.get('gap',15)
            elif kind=='columns':
                gap=28;ww=(CW-gap)/2
                heights=[]
                for i,c in enumerate(part['columns']):
                    xx=M+i*(ww+gap);yy=y
                    txt(p,xx,yy,c['title'],16,True,TEAL);yy+=32
                    yy=paragraph(p,xx,yy,c['text'],ww,part.get('fontsize',13),part.get('leading',21))
                    heights.append(yy)
                y=max(heights)+part.get('gap',20)
            else:
                raise ValueError(kind)
        assert y < H-43,(record['title'],'body too tall',y)


def final_page(doc,reports):
    p=page(doc,'保存物・出典・確認できた範囲',
      '合否にかかわらず、比較図・断面・原本・数値・PDFを同じ版からたどれるようにする。','publication')
    table(p,M,125,[260,CW-260],[
      ['保存物','相対パス / 内容'],
      ['本PDF','review.pdf / 日本語の比較と判定'],
      ['編集原本25点','models/*.bbmodel / 入力そのままの比較モデル。採用原本ではない'],
      ['入力と独立実測','data/cases.json / data/independent-geometry.json'],
      ['図版と外観確認','figures/ / data/appearance-review.json'],
      ['連続範囲と転用確認','design.md / data/ranges.json / Lean・薄い胸郭への数値適用を含む'],
      ['組版元と検版','tools/compose_review.py / data/pdf-layout-audit.json / data/pdf-visual-audit.json'],
    ],fs=12,rowheight=37)
    txt(p,M,414,'引き継いだ資料',17,True,TEAL)
    y=paragraph(p,M,446,
      '起点はv04の既存比較と、その後続の4頁PDF保存 f037350。v04の全案不採用・正式採用なしは維持。標準の身体はv03の比較元、Lean・薄い胸郭はBODY-R5の保存モデルから寸法を読む。',CW,13,21)
    txt(p,M,y+9,'GitHub固定版：v04比較・4頁PDFの索引',12,True,TEAL)
    p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(M,y+7,M+520,y+34),
                  'uri':BASE_URL+'/docs/experience-design/design-person/01-01/bust-cube-study/v04/README.md'})
    txt(p,M,575,'今回の確認範囲',17,True,TEAL)
    paragraph(p,M,608,
      '保存JSONから入力一致、立方体・6面、固定部位、左右対称、付け根、前・脇の空隙、中央の胸郭、背面の突き抜けを独立に再計算。外観は同じ3方向の無地図で別に判定。断面は保存した箱と平面の交点から作る。',CW,13,21)
    paragraph(p,M,691,
      '静止形状の設計比較まで。BlockbenchのGUI実開き、関節運動、衣服、MOD実機の確認は含まない。成立範囲は記録した条件の範囲であり、全入力の組み合わせの合格を意味しない。',CW,13,21)
    txt(p,M,763,'全頁を描画して日本語・図抜け・表・余白・見出し・判定文言を検版し、保存後に固定版を再取得する。',11,True,TEAL)


def main():
    global CASE_MAP,REPORT_MAP,STATUS
    parser=argparse.ArgumentParser();parser.add_argument('--skip-render',action='store_true');args=parser.parse_args()
    TMP.mkdir(parents=True,exist_ok=True)
    cases=read_json(HERE/'data/cases.json')
    reports=read_json(HERE/'data/independent-geometry.json')
    appearance=read_json(HERE/'data/appearance-review.json')
    STATUS=appearance.get('status_ja',STATUS)
    assert appearance['case_count']==25 and appearance['pass_count']==0 and appearance['fail_count']==25, 'Review wording requires the recorded all-rejected decision'
    CASE_MAP={c['id']:c for c in cases['cases']}
    REPORT_MAP={c['id']:c for c in reports['cases']}
    assert len(CASE_MAP)==25 and set(CASE_MAP)==set(REPORT_MAP)
    input_hashes={str(p.relative_to(HERE)):sha(p) for p in (HERE/'models').glob('*.bbmodel')}
    fonts();doc=fitz.open()
    intro(doc,reports,appearance);rule_page(doc)
    for series in ['outward','downward','mixed-1','mixed-2','mixed-3']:
        appearance_page(doc,series);measurements_page(doc,series)
    append_analysis_pages(doc,reports,appearance);final_page(doc,reports)
    for p in doc:
        footer(p,len(doc))
    doc.set_metadata({'title':'LifeRP 01-01 v05 バストの連続変形ルールと不採用レビュー',
      'author':'LifeRP design review','subject':'独立入力・静止接続・外観を分けた比較検証。正式採用なし。',
      'keywords':'LifeRP,01-01,bust,v05,continuous-rule,review','creator':'Saved-model review composition'})
    output=HERE/'review.pdf';doc.save(output,garbage=4,deflate=True);doc.close()
    doc=fitz.open(output)
    audit={'edition':EDITION,'source_commit':BASE,'status_ja':STATUS,
      'page_count':len(doc),'page_size':'A3 landscape','pdf':{'path':'review.pdf','bytes':output.stat().st_size,'sha256':sha(output)},
      'model_hashes_before_and_after':input_hashes,'font_hashes':{k:sha(v) for k,v in FONTFILES.items()},
      'page_map':PAGE_MAP,'text_boxes':TEXT,'figure_placements':PLACEMENTS,'page_checks':[]}
    for p in doc:
        text=p.get_text();assert STATUS in text,(p.number,'missing status')
        assert '\ufffd' not in text,(p.number,'replacement character')
        rendered=None
        if not args.skip_render:
            rendered=TMP/f'page-{p.number+1:02d}-mupdf.png'
            p.get_pixmap(matrix=fitz.Matrix(1.1,1.1),alpha=False).save(rendered)
        audit['page_checks'].append({'page':p.number+1,'status_present':True,'replacement_character':False,
                                    'text':text,'mupdf_render':str(rendered) if rendered else None})
    assert input_hashes=={str(p.relative_to(HERE)):sha(p) for p in (HERE/'models').glob('*.bbmodel')}
    (HERE/'data/pdf-layout-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    (HERE/'data/page-map.json').write_text(json.dumps(PAGE_MAP,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pdf':str(output),'pages':len(doc),'bytes':output.stat().st_size,'sha256':sha(output)},ensure_ascii=False))


if __name__=='__main__':
    main()
