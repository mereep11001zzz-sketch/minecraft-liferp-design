#!/usr/bin/env python3
"""Build the v03 eight-page A3-portrait comparison from the saved models and PNGs.

The v02 models, figures, PDF, and shared v02 scripts are read-only inputs.
Dimensions are read from the delivered cuboids; thumb movement is measured in
the palm's coordinate system so changing the display pose cannot count as a fix.
"""
from __future__ import annotations

import argparse
import hashlib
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
V03 = ROOT / "v03"
FIG = V03 / "figures"
PAGE_W, PAGE_H = 841.89, 1190.551
MARGIN = 34
INK = (.12, .19, .24)
SECOND = (.31, .38, .43)
ACCENT = (.12, .39, .47)
LINE = (.80, .84, .87)
PALE = (.91, .95, .97)
BG = (.98, .985, .99)
REGULAR = Path(os.environ.get("LIFERP_FONT_REGULAR", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"))
BOLD = Path(os.environ.get("LIFERP_FONT_BOLD", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"))


def num(value):
    return f"{float(value):.3f}".rstrip("0").rstrip(".")


def dim(e):
    return np.array(e["to"], dtype=float) - np.array(e["from"], dtype=float)


def rotation(e):
    x, y, z = np.radians(e.get("rotation", (0, 0, 0)))
    rx = np.array(((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x))))
    ry = np.array(((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))))
    rz = np.array(((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1)))
    return rz @ ry @ rx


def world_center(e):
    origin = np.array(e["origin"], dtype=float)
    center = (np.array(e["from"]) + np.array(e["to"])) / 2
    return origin + rotation(e) @ (center - origin)


def thumb_palm_measurements(es):
    palm, thumb = es["hand_R_palm"], es["hand_R_thumb"]
    wrist = np.array(palm["origin"], dtype=float)
    inverse = rotation(palm).T
    return {
        "pivot": inverse @ (np.array(thumb["origin"]) - wrist),
        "center": inverse @ (world_center(thumb) - wrist),
        "finger_length": dim(thumb)[1],
    }


def load_models():
    audit = json.loads((V03 / "numeric-audit.json").read_text())
    assert audit["pass"], "Independent numerical verification must pass"
    metrics = json.loads((V03 / "metrics.json").read_text())
    models = {}
    for code in ("B-M2", "B-F2"):
        model = {}
        for version in ("v02", "v03"):
            p = ROOT / version / "models" / f"LifeRP_{code}_plain_base_{version}.bbmodel"
            raw = p.read_bytes()
            data = json.loads(raw)
            es = {e["name"]: e for e in data["elements"]}
            assert len(es) == (27 if code == "B-M2" else 29)
            model[version] = {"path": str(p.relative_to(ROOT)), "sha256": hashlib.sha256(raw).hexdigest(),
                              "data": data, "elements": es, "thumb": thumb_palm_measurements(es)}
        models[code] = model
    # If the producer supplies the standard per-model SHA fields, enforce them.
    for item in metrics.get("models", []):
        code = item.get("code")
        if code in models:
            for side, version in (("before", "v02"), ("after", "v03")):
                if side + "_sha256" in item:
                    assert models[code][version]["sha256"] == item[side + "_sha256"]
                if side in item.get("sha256", {}):
                    assert models[code][version]["sha256"] == item["sha256"][side]
    return models, audit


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
            while font.text_length(text, fontsize=size) > max_width and size > 8:
                size -= .25
        width = font.text_length(text, fontsize=size)
        assert x + width <= PAGE_W - 18, f"Text outside page: {text}"
        assert 0 <= y <= PAGE_H - 12, f"Text below page: {text}"
        self.page.append({"kind": "text", "x": x, "y": y, "text": text, "size": size,
                          "font": "bold" if bold else "regular", "color": color})
        self.texts.append(text)

    def wrap(self, x, y, text, width, size=16, bold=False, color=INK, leading=1.6):
        font = self.fonts["bold" if bold else "regular"]
        lines = []
        for para in text.split("\n"):
            line = ""
            for char in para:
                if line and font.text_length(line + char, fontsize=size) > width:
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

    def start(self, title, section, full=False):
        self.pages.append([])
        self.titles.append(title)
        self.rect((0, 0, PAGE_W, PAGE_H), BG)
        self.text(MARGIN, 21, section, 11.5, True, ACCENT)
        self.text(MARGIN, 47, title, 25 if not full else 23, True, max_width=PAGE_W-2*MARGIN)
        self.line((MARGIN, 88), (PAGE_W-MARGIN, 88))
        self.line((MARGIN, 1158), (PAGE_W-MARGIN, 1158), width=.8)
        self.text(MARGIN, 1170, "LifeRP 01-01 / B-base v03 / 採用前ラフ", 9.5, color=SECOND)
        self.text(PAGE_W-105, 1170, f"{len(self.pages):02d} / 08", 9.5, True, SECOND)

    def table(self, y, widths, rows, row_height=36, size=13):
        x0 = MARGIN
        for row_i, row in enumerate(rows):
            top = y + row_i * row_height
            self.rect((MARGIN, top, PAGE_W-MARGIN, top+row_height),
                      fill=PALE if row_i == 0 else ((1,1,1) if row_i % 2 else (.95,.965,.975)), stroke=LINE, width=.6)
            x = x0
            for column, width in zip(row, widths):
                self.text(x+10, top+10, column, size, row_i == 0, max_width=width-20)
                x += width
        return y + len(rows) * row_height


def measurement_text(models, code, part, indices=(0, 1, 2)):
    return " → ".join(" × ".join(num(dim(models[code][v]["elements"][part])[i]) for i in indices) for v in ("v02", "v03"))


def build_layout(models, audit):
    d = Layout()
    width = PAGE_W - 2*MARGIN
    d.start("B-M2 / B-F2 量感を見直す無地素体", "01  v02 → v03 / 比較の入口")
    d.text(MARGIN, 112, "胸・肩・太ももを残し、部位の幅と厚みに差をつける", 21, True, max_width=width)
    d.wrap(MARGIN, 150, "箱数と角ばった造形を保つ。腰は横長で低く薄い直方体へ。胴を胸より細く薄くし、前腕・すね側の断面に差をつける。", width, 16)
    d.image(FIG/"v03-overview.png", (MARGIN, 228, PAGE_W-MARGIN, 660))
    d.text(MARGIN, 687, "v02で量感が重く見える要因を、寸法から整理", 20, True)
    depth_ratios = [dim(models[c]["v02"]["elements"]["pelvis"])[2] / dim(models[c]["v02"]["elements"]["chest"])[2] for c in ("B-M2","B-F2")]
    y = 727
    for label, body in [
        ("腰の奥行き", f"胸に対する腰の奥行きは男性約{depth_ratios[0]:.1f}倍、女性約{depth_ratios[1]:.1f}倍。真横で腰の塊が強く出る。"),
        ("腰の高さ", "腰の高さが胴の長さを上回り、くびれの下に縦長の塊が続く。"),
        ("末端の断面", "上腕と前腕、太ももとすねの幅・奥行きが近く、先端の軽さが弱い。"),
    ]:
        d.rect((MARGIN, y-6, PAGE_W-MARGIN, y+70), PALE)
        d.text(MARGIN+14, y+4, label, 17, True, ACCENT)
        d.wrap(MARGIN+155, y+4, body, width-175, 15, leading=1.5)
        y += 86
    d.text(MARGIN, 1003, "最初は 2頁 → 3頁。全身の差を同じTポーズで確認。", 20, True, max_width=width)
    nav = [(2,"男性"), (3,"女性"), (4,"胸・胴・腰"), (5,"腕・脚"), (6,"親指")]
    for i,(p,label) in enumerate(nav):
        x = MARGIN + i * (width / 5)
        d.rect((x, 1048, x + width/5-9, 1113), PALE)
        d.text(x+11, 1060, f"{p:02d}", 22, True, ACCENT)
        d.text(x+49, 1069, label, 13, True, max_width=width/5-65)
        d.link((x,1048,x+width/5-9,1113), page=p-1)
    d.text(MARGIN, 1131, "16u = 1m。55：45と具体的な寸法は比較試案・レビュー待ち。", 12, color=SECOND)

    for code,label in (("B-M2","成人男性"),("B-F2","成人女性")):
        d.start(f"{code}｜{label}のTポーズを3方向で比較", "02-03  正面・真横・斜め前 / 共通カメラ・倍率・床線", full=True)
        d.image(FIG/f"{code}-before-after.png", (24, 99, PAGE_W-24, 1145))

    d.start("胸・胴・腰の幅と前後厚みを分ける", "04  腰の立方体条件を取消 / 低く薄い直方体へ")
    d.image(FIG/"torso-before-after.png", (24, 106, PAGE_W-24, 690))
    d.text(MARGIN, 706, "腰の形：幅 × 高さ × 奥行き（u）", 19, True)
    rows = [("対象", "v02 → v03"),
            ("男性の腰",measurement_text(models,"B-M2","pelvis")),
            ("女性の腰",measurement_text(models,"B-F2","pelvis"))]
    d.table(746, [160,width-160], rows, 43, 15)
    d.text(MARGIN, 905, "胸 → 胴 → 腰の奥行き（v03）", 18, True)
    rows = [("対象", "胸", "胴", "腰")]
    for code,label in (("B-M2","男性"),("B-F2","女性")):
        es=models[code]["v03"]["elements"]
        rows.append((label,*[num(dim(es[n])[2]) for n in ("chest","abdomen","pelvis")]))
    d.table(943, [160,205,205,width-570], rows, 38, 14)
    d.wrap(MARGIN, 1078, "胸の厚みと男女の体格差を残す。腰と太ももは直接接続し、脚の3箱と長さを保つ。女性胸の左右2立方体と回転も維持。", width, 14, color=SECOND, leading=1.5)

    d.start("肩・太ももの量感と、手首・足首側の差", "05  末端の幅・奥行きを調整 / 箱の長さを維持")
    d.image(FIG/"limbs-before-after.png", (24, 103, PAGE_W-24, 833))
    d.text(MARGIN, 850, "箱の幅 × 奥行き（u）", 18, True)
    rows = [("部位", "男性 v02 → v03", "女性 v02 → v03")]
    for label,part in (("上腕","arm_R_upper"),("前腕","arm_R_lower"),("太もも","leg_R_thigh"),("すね","leg_R_shin"),("足","leg_R_foot")):
        rows.append((label, measurement_text(models,"B-M2",part,(0,2)), measurement_text(models,"B-F2",part,(0,2))))
    d.table(886,[130,(width-130)/2,(width-130)/2],rows,36,13)
    d.text(MARGIN,1125,"肩→肘、肘→手首で55：45。手を含めず、比率は採用未確定。",13,True,SECOND)

    d.start("親指の箱本体と支点を、掌の手首側へ動かす", "06  同じ右手の斜め拡大 / 手首の境目を確認")
    d.image(FIG/"hand-before-after.png", (24,106,PAGE_W-24,681))
    d.text(MARGIN,702,"掌を基準に測る移動量（u）",19,True)
    d.wrap(MARGIN,740,"手首面を0、指先側をマイナスとする掌の座標系で計測。全身姿勢や手全体の位置の差を取り除き、親指の支点と箱中心をそれぞれ比較する。",width,14.5,leading=1.5)
    rows=[("計測対象","男性 v02 → v03","女性 v02 → v03")]
    for label,key in (("親指支点の縦位置","pivot"),("親指箱中心の縦位置","center")):
        rows.append((label,*[" → ".join(num(models[c][v]["thumb"][key][1]) for v in ("v02","v03")) for c in ("B-M2","B-F2")]))
    rows.append(("支点／箱中心の移動量",*[" / ".join("+"+num(models[c]["v03"]["thumb"][k][1]-models[c]["v02"]["thumb"][k][1]) for k in ("pivot","center")) for c in ("B-M2","B-F2")]))
    d.table(812,[210,(width-210)/2,(width-210)/2],rows,46,13.5)
    d.rect((MARGIN,1023,PAGE_W-MARGIN,1127),PALE)
    d.wrap(MARGIN+16,1039,"根元は掌側面に直接接続し、前腕には付けない。各手5本の長さと方向は同じ、左右は鏡像。親指の根元位置を変えるため、指先の高さは他4本と揃えない。",width-32,15,leading=1.55)

    d.start("今回の制作方針と、レビュー待ちの寸法", "07  採用前ラフ / 部位ごとの形を判断する")
    d.rect((MARGIN,111,PAGE_W-MARGIN,228),PALE)
    d.text(MARGIN+16,129,"腰の「三辺が等しい立方体」という旧条件は取消",19,True,ACCENT,max_width=width-32)
    d.wrap(MARGIN+16,166,"独立した1箱と接合を保ち、横幅・高さ・奥行きを別々に設計する。胸・胴の2箱、脚の片側3箱、女性胸の回転2立方体は維持。",width-32,15,leading=1.5)
    d.text(MARGIN,254,"体幹の試案寸法（u）",20,True)
    rows=[("項目","男性 v02 → v03","女性 v02 → v03")]
    for label,part,axis in (("胸の幅","chest",0),("胸の奥行き","chest",2),("胴の幅","abdomen",0),("胴の長さ","abdomen",1),("胴の奥行き","abdomen",2),("腰の横幅","pelvis",0),("腰の高さ","pelvis",1),("腰の奥行き","pelvis",2)):
        rows.append((label,*[" → ".join(num(dim(models[c][v]["elements"][part])[axis]) for v in ("v02","v03")) for c in ("B-M2","B-F2")]))
    rows.append(("全高",*[" → ".join(num(models[c][v]["elements"]["head"]["to"][1]) for v in ("v02","v03")) for c in ("B-M2","B-F2")]))
    d.table(295,[200,(width-200)/2,(width-200)/2],rows,38,14)
    d.wrap(MARGIN,690,"全高は男女とも -1.2u。腰の高さ -2.6uと胴の長さ +1.4uの結果で、脚の長さを縮めたものではない。",width,13,color=SECOND,leading=1.5)
    d.text(MARGIN,752,"レビュー待ち",20,True,ACCENT)
    y=794
    for t in ["正面で、胸・胴・腰の横幅の差と男女それぞれの体格が読めるか。",
              "真横で、胸の厚みを残しながら胴と腰が軽く見えるか。",
              "肩と太ももの量感、手首・足首側の箱の差が全身に合うか。",
              "親指の手首寄りへの移動量が、接合を保った形としてよいか。",
              "55：45、腰の比率、各部の具体寸法を採用するかは別途判断する。"]:
        d.text(MARGIN+2,y,"・",15,True,ACCENT)
        y=d.wrap(MARGIN+23,y,t,width-23,15,leading=1.5)+16
    d.text(MARGIN,1119,"採用確定・リグ・アニメーション・MOD実装には進めていない。",13,True,SECOND)

    d.start("修正元・モデル由来の比較・確認範囲", "08  v02を保持 / GitHub取得とアプリ実開きを区別")
    d.text(MARGIN,112,"修正元は GitHub固定版の B-M2 / B-F2 v02",19,True)
    d.text(MARGIN,149,"58ac960ff4337e79675407417a1f4a841f899b52",12.5,color=SECOND)
    d.wrap(MARGIN,183,"v02の原本・図版・別冊PDFを保持し、新しいv03を別の版として保存する。形状の修正元はv02の編集モデル。元B案は輪郭の参照資料として区別する。",width,15,leading=1.5)
    d.text(MARGIN,265,"比較姿勢と画像",20,True,ACCENT)
    d.wrap(MARGIN,307,"提出する箱の実頂点から描画。両版とも肩を胸外縁+0.2uへ配置し、上腕上辺を胸上端に揃える。v02の腕・手を剛体変換してTポーズにし、同じカメラ・倍率・床線Y=0で比較。元v02は変更しない。",width,15,leading=1.5)
    d.wrap(MARGIN,402,"この肩配置は両版に共通の比較姿勢。手拡大も全身と同じ右手を使い、掌を基準とする親指箱中心と支点の実移動を数値と画像で確認する。",width,15,leading=1.5)
    d.text(MARGIN,484,"検証の範囲",20,True,ACCENT)
    checks=[
        ("原本・数値",f"保存した男女JSONを再読込。独立した数値検査{audit.get('total_checks','')}項目で、箱数・寸法・比率・親指移動・接合を確認。"),
        ("図版・PDF","モデル由来の比較6図版とPDF全8頁を描画し、目視確認済み。全頁の最終確認結果は刊行監査に記録。"),
        ("Blockbenchアプリ","実開き未確認。前回の確認環境ではWebGL初期化エラー。アプリ内での開く・編集・再保存の成功を示さない。"),
        ("GitHub固定版","保存後に固定コミットからPDF・画像・男女原本を再取得し、SHAと内容の読込を確認する。結果は再取得記録で管理。"),
    ]
    y=525
    for i,(label,body) in enumerate(checks):
        d.rect((MARGIN,y,PAGE_W-MARGIN,y+98),fill=PALE if i%2==0 else (1,1,1),stroke=LINE,width=.6)
        d.text(MARGIN+14,y+14,label,15,True,ACCENT)
        d.wrap(MARGIN+185,y+12,body,width-204,14,leading=1.5)
        y+=105
    d.text(MARGIN,973,"原本SHA-256（先頭16桁）",14,True,SECOND)
    y=1007
    for code in ("B-M2","B-F2"):
        d.text(MARGIN,y,f'{code}  v02 {models[code]["v02"]["sha256"][:16]}  →  v03 {models[code]["v03"]["sha256"][:16]}',12.5,color=SECOND)
        y+=32
    d.wrap(MARGIN,1090,"55：45はユーザー指定の比較試案。動画の実測値として扱わず、今回も採用値にしない。",width,13,color=SECOND,leading=1.5)
    return d


def subset_font(path, text, destination):
    face=TTFont(path,fontNumber=0)
    sub=subset.Subsetter(options=subset.Options(retain_gids=True))
    sub.populate(text=text)
    sub.subset(face)
    face.save(destination)
    face.close()


def render_pdf(layout, output, proof_dir):
    with tempfile.TemporaryDirectory(prefix="liferp-v03-fonts-") as tmp:
        fonts={}
        for name,path in (("regular",REGULAR),("bold",BOLD)):
            target=Path(tmp)/(name+".otf")
            subset_font(path,"\n".join(layout.texts),target)
            fonts[name]=target
        doc=fitz.open()
        for ops in layout.pages:
            p=doc.new_page(width=PAGE_W,height=PAGE_H)
            for name,path in fonts.items():p.insert_font(fontname="CJK"+name,fontfile=str(path))
            for op in ops:
                kind=op["kind"]
                if kind=="rect":p.draw_rect(fitz.Rect(op["box"]),color=op["stroke"],fill=op["fill"],width=op["width"])
                elif kind=="line":p.draw_line(op["start"],op["end"],color=op["color"],width=op["width"])
                elif kind=="text":p.insert_text((op["x"],op["y"]+op["size"]*.92),op["text"],fontname="CJK"+op["font"],fontsize=op["size"],color=op["color"])
                elif kind=="image":p.insert_image(fitz.Rect(op["box"]),filename=op["path"],keep_proportion=True)
        for p,ops in zip(doc,layout.pages):
            for op in ops:
                if op["kind"]=="link":
                    if op["page"] is not None:p.insert_link({"kind":fitz.LINK_GOTO,"from":fitz.Rect(op["box"]),"page":op["page"],"to":fitz.Point(0,0)})
                    else:p.insert_link({"kind":fitz.LINK_URI,"from":fitz.Rect(op["box"]),"uri":op["uri"]})
        doc.set_metadata({"title":"LifeRP 01-01 | B-M2 / B-F2 無地素体 v03 比較", "author":"LifeRP design", "subject":"採用前ラフ。Tポーズの3方向比較、腰の直方体化、末端の断面差、親指の掌相対移動", "keywords":"LifeRP,B-M2,B-F2,v03,T-pose,Blockbench,55:45,pre-adoption"})
        doc.set_toc([[1,title,i+1] for i,title in enumerate(layout.titles)])
        output.parent.mkdir(parents=True,exist_ok=True)
        doc.save(output,garbage=4,deflate=True)
        doc.close()
    proof_dir.mkdir(parents=True,exist_ok=True)
    with fitz.open(output) as doc:
        assert len(doc)==8
        for i,p in enumerate(doc):p.get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False).save(proof_dir/f"page-{i+1:02d}.png")
        txt="\n".join(p.get_text() for p in doc)
        for required in ("無地素体","実開き未確認","55：45","親指","立方体"):
            assert required in txt,required
    sheet=Image.new("RGB",(842,2384),"#dfe6eb")
    for i,p in enumerate(sorted(proof_dir.glob("page-*.png"))):
        im=Image.open(p).convert("RGB");im.thumbnail((421,596),Image.Resampling.LANCZOS)
        sheet.paste(im,((i%2)*421,(i//2)*596))
    sheet.save(proof_dir/"all-pages.png")
    report={"pdf":str(output.relative_to(ROOT)),"pages":8,"size_bytes":output.stat().st_size,
            "sha256":hashlib.sha256(output.read_bytes()).hexdigest(),"page_format":"A3 portrait",
            "fonts":"NotoSansCJKjp Regular/Bold with retained glyph IDs","rendered_pages":8,
            "visual_review":"required after generation"}
    (proof_dir/"pdf-generation.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--proof-dir",type=Path,default=Path(tempfile.gettempdir())/"liferp-b-base-v03-pdf-proof")
    args=parser.parse_args()
    required=("B-M2-before-after.png","B-F2-before-after.png","torso-before-after.png","limbs-before-after.png","hand-before-after.png","v03-overview.png")
    missing=[name for name in required if not (FIG/name).is_file()]
    if missing:raise SystemExit("Missing final figures: "+", ".join(missing))
    models,audit=load_models()
    layout=build_layout(models,audit)
    render_pdf(layout,V03/"review.pdf",args.proof_dir.resolve())


if __name__=="__main__":main()
