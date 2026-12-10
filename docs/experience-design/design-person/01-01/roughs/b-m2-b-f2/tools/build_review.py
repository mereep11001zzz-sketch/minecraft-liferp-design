#!/usr/bin/env python3
"""Build the eight-page B-base v02 comparison supplement from saved model figures.

The prior 30-page review is never read or overwritten. All model numbers below
come from this edition's metrics.json. Noto CJK glyph IDs are retained when
subsetting the embedded fonts so Japanese remains visible in PDF renderers.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

import fitz
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
V02 = ROOT / "v02"
FIG = V02 / "figures"
PAGE_W, PAGE_H = 1190.551, 841.89  # A3 landscape, in points.
INK = (0.12, 0.19, 0.24)
SECOND = (0.31, 0.38, 0.43)
ACCENT = (0.12, 0.39, 0.47)
LINE = (0.80, 0.84, 0.87)
PALE = (0.91, 0.95, 0.97)
BG = (0.98, 0.985, 0.99)
MARGIN = 38
REGULAR = Path(os.environ.get("LIFERP_FONT_REGULAR", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"))
BOLD = Path(os.environ.get("LIFERP_FONT_BOLD", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"))


def num(value: float) -> str:
    return f"{float(value):.3f}".rstrip("0").rstrip(".")


def edge(value: float) -> str:
    s = num(value)
    return f"{s} × {s} × {s}"


class Layout:
    def __init__(self):
        self.pages: list[list[dict]] = []
        self.titles: list[str] = []
        self.fonts = {"regular": fitz.Font(fontfile=str(REGULAR)), "bold": fitz.Font(fontfile=str(BOLD))}
        self.texts: list[str] = []

    @property
    def page(self):
        return self.pages[-1]

    def rect(self, box, fill=None, stroke=None, width=1):
        self.page.append({"kind": "rect", "box": list(box), "fill": fill, "stroke": stroke, "width": width})

    def line(self, start, end, color=LINE, width=1):
        self.page.append({"kind": "line", "start": list(start), "end": list(end), "color": color, "width": width})

    def text(self, x, y, text, size=16, bold=False, color=INK, max_width=None):
        # y is a top coordinate. Descenders and line spacing are planned explicitly.
        weight = "bold" if bold else "regular"
        font = self.fonts[weight]
        actual_size = size
        if max_width is not None:
            while font.text_length(text, fontsize=actual_size) > max_width and actual_size > 9:
                actual_size -= 0.25
        width = font.text_length(text, fontsize=actual_size)
        if x + width > PAGE_W - 20 + 1e-5:
            raise ValueError(f"Text would overflow page: {text}")
        self.texts.append(text)
        self.page.append({"kind": "text", "x": x, "y": y, "text": text,
                          "size": actual_size, "font": weight, "color": color})
        return width

    def wrap(self, x, y, text, max_width, size=16, bold=False, color=INK, leading=1.62):
        font = self.fonts["bold" if bold else "regular"]
        lines = []
        for paragraph in text.split("\n"):
            line = ""
            for char in paragraph:
                if line and font.text_length(line + char, fontsize=size) > max_width:
                    lines.append(line)
                    line = char
                else:
                    line += char
            lines.append(line)
        for i, line in enumerate(lines):
            self.text(x, y + i * size * leading, line, size, bold, color)
        return y + len(lines) * size * leading

    def image(self, path, box):
        path = Path(path)
        self.page.append({"kind": "image", "path": str(path), "box": list(box)})

    def link(self, box, page=None, uri=None):
        self.page.append({"kind": "link", "box": list(box), "page": page, "uri": uri})

    def start(self, title, section, full=False):
        self.pages.append([])
        self.titles.append(title)
        self.rect((0, 0, PAGE_W, PAGE_H), fill=BG)
        if not full:
            self.text(MARGIN, 22, section, 11, True, ACCENT)
            self.text(MARGIN, 46, title, 25, True)
            self.line((MARGIN, 88), (PAGE_W-MARGIN, 88))
        else:
            self.text(MARGIN, 18, title, 19, True)
            self.text(PAGE_W-365, 23, section, 11, False, SECOND)
        pno = len(self.pages)
        self.line((MARGIN, 810), (PAGE_W-MARGIN, 810), LINE, .8)
        self.text(MARGIN, 820, "LifeRP 01-01 / B-base v02 / 採用前ラフ", 9.5, False, SECOND)
        self.text(PAGE_W-108, 820, f"{pno:02d} / 08", 9.5, True, SECOND)


def load_metrics():
    data = json.loads((V02 / "metrics.json").read_text())
    audit = json.loads((V02 / "numeric-audit.json").read_text())
    assert audit["pass"], "Numerical audit must pass before publication"
    audited = {item["model"]: item for item in audit["models"]}
    for item in data["models"]:
        for side in ("before", "after"):
            model = ROOT / item[f"{side}_path"]
            assert hashlib.sha256(model.read_bytes()).hexdigest() == item[f"{side}_sha256"]
            assert audited[item["code"]][side]["sha256"] == item[f"{side}_sha256"]
        assert item["leg_elements_identical"]
        assert item["hand_shape_and_relative_pivots_preserved"]
    return {item["code"]: item for item in data["models"]}


def build_layout(models):
    d = Layout()
    male, female = models["B-M2"], models["B-F2"]

    # 1. A concise reading route, with the submitted model overview.
    d.start("B-M2 / B-F2 無地素体の修正比較", "01  概要・読む順番")
    d.text(MARGIN, 115, "v01 → v02", 31, True, ACCENT)
    d.text(MARGIN+238, 129, "採用前のラフ案", 19, True)
    d.wrap(MARGIN, 181,
           "胸・胴・腰・脚の箱構成を保ち、胴を縦に伸ばして腰を一回り小さくする。腕は全長を保ち、肘の位置を手首側へ移す。",
           372, 18)
    d.rect((MARGIN, 318, 428, 448), fill=PALE)
    d.text(MARGIN+18, 335, "今回試す寸法", 18, True, ACCENT)
    d.text(MARGIN+18, 371, "胴長 +1.6 ／ 腰の各辺 -0.8", 18, True)
    d.text(MARGIN+18, 407, "上腕：前腕 = 55：45", 20, True)
    d.text(MARGIN, 451, "寸法単位u：16u = 1 m、1ブロック = 1 m", 12, False, SECOND)
    d.wrap(MARGIN, 477,
           "55：45と具体的な胴・腰寸法はレビュー待ち。動画の実測値や、本編標準寸法の採用を示さない。",
           372, 16, color=SECOND)
    d.image(FIG/"v02-overview.png", (458, 112, PAGE_W-MARGIN, 600))
    d.line((MARGIN, 626), (PAGE_W-MARGIN, 626))
    d.text(MARGIN, 647, "最初は 2頁 → 3頁。腕は4頁、親指は5頁、胴・腰は6頁。", 23, True)
    nav = [(2,"男性の前後"),(3,"女性の前後"),(4,"肩・肘・手首"),(5,"親指の接合"),(6,"胴と腰の寸法")]
    for i,(page,label) in enumerate(nav):
        x = MARGIN + i * 224
        d.rect((x, 697, x+208, 764), fill=PALE)
        d.text(x+15, 710, f"{page:02d}", 23, True, ACCENT)
        d.text(x+61, 719, label, 15, True)
        d.link((x,697,x+208,764), page=page-1)
    d.text(MARGIN, 782, "修正元は保存済み v01 の男女原本。既存30頁版は比較履歴として保持。", 12, False, SECOND)

    # 2-3. The complete annotated before/after sheets are deliberately large.
    for code, label in [("B-M2","成人男性"),("B-F2","成人女性")]:
        d.start(f"{code}｜{label}の真正面・真横を比較", "02-03  同じ縮尺・ポーズ・床線", full=True)
        d.image(FIG/f"{code}-before-after.png", (30, 57, PAGE_W-30, 802))

    # 4. Joint positions, not cube heights, define the arm trial.
    d.start("肩支点 → 肘 → 手首で、55：45を比較する", "04  腕の全長を維持", full=True)
    d.image(FIG/"arms-before-after.png", (30, 54, PAGE_W-30, 755))
    d.text(MARGIN, 766,
           "S：肩の支点 ／ E：肘 ／ W：手首。手は腕長に含めない。",
           13, False, SECOND)
    d.text(MARGIN, 787,
           "上腕箱の上端は肩支点より0.3u上。箱の高さではなく、S→E、E→Wの距離を比較する。",
           12.5, False, SECOND)

    # 5. Hands were already compliant; only their inherited torso translation changes.
    d.start("親指の根元と支点は、手のひらに直接接続", "05  既に正しい手の構造を維持", full=True)
    d.image(FIG/"hand-attachments.png", (30, 58, PAGE_W-30, 699))
    d.rect((MARGIN, 717, PAGE_W-MARGIN, 793), fill=PALE)
    d.text(MARGIN+18, 730, "形状・指長・手のひらに対する支点位置は v01 と同じ。全身から同じ右手を取り出して表示。", 16, True)
    d.text(MARGIN+18, 762, "片手5本は同長・平行。親指だけ根元を手首寄りにずらすため、指先の高さは揃えない。左右は鏡像。", 14, False, SECOND)

    # 6. Torso profiles and a compact numeric table.
    d.start("胴を伸ばし、腰の立方体を小さくする", "06  脚の短縮で相殺しない", full=True)
    d.image(FIG/"torso-before-after.png", (65, 53, PAGE_W-65, 693))
    xs = [MARGIN, 158, 418, 644, 876, PAGE_W-MARGIN]
    rows = [("モデル", "腰の各辺", "胴の長さ", "全身高", "脚の6箱"),
            ("B-M2", f'{num(male["before"]["pelvis"][0])} → {num(male["after"]["pelvis"][0])}',
             f'{num(male["before"]["abdomen"][1])} → {num(male["after"]["abdomen"][1])}',
             f'{num(male["before"]["height"])} → {num(male["after"]["height"])}', "寸法・位置を維持"),
            ("B-F2", f'{num(female["before"]["pelvis"][0])} → {num(female["after"]["pelvis"][0])}',
             f'{num(female["before"]["abdomen"][1])} → {num(female["after"]["abdomen"][1])}',
             f'{num(female["before"]["height"])} → {num(female["after"]["height"])}', "寸法・位置を維持")]
    for ri,row in enumerate(rows):
        y=704+ri*29
        d.rect((MARGIN,y,PAGE_W-MARGIN,y+29), fill=PALE if ri==0 else (1,1,1), stroke=LINE, width=.6)
        for ci, text in enumerate(row): d.text(xs[ci]+11,y+6,text,13,ri==0,INK)

    # 7. Directions are fixed; proportions and dimensions remain decisions for review.
    d.start("修正方針と、まだ採用していない寸法を分ける", "07  判定・検証の範囲")
    d.rect((MARGIN,111,560,444),fill=PALE)
    d.text(MARGIN+20,128,"確定した修正方針",22,True,ACCENT)
    y=173
    for text in ["胸と胴を独立した2箱として保つ。胸より細い胴を縦に伸ばす。",
                 "腰は3辺が等しい独立した立方体。女性の胸下2箱は立方体と回転を維持。",
                 "脚は片側3箱。脚の長さを削って胴の伸長を相殺しない。",
                 "腕は肩・肘・手首の支点間で測り、各モデルの肩から手首までの全長を維持。",
                 "親指は手のひら側面に接続。5本は同長・平行、左右は鏡像。"]:
        d.text(MARGIN+21,y,"・",16,True,ACCENT)
        y=d.wrap(MARGIN+43,y,text,451,15,leading=1.43)+12
    d.rect((587,111,PAGE_W-MARGIN,444),fill=(.945,.952,.957))
    d.text(607,128,"レビュー待ちの比率・寸法",22,True,ACCENT)
    y=173
    pending=["上腕：前腕＝55：45。ユーザー指定の比較試案であり、動画の実測値ではない。",
             "腰の各辺：男性5.6／女性5.4。胴長：男性4.0／女性3.8。",
             "全身高：男性30.8／女性29.6。胴の伸長と腰の縮小で、旧版より各0.8高くなる。",
             "脚を保ったため、太もも上端は腰の外側へ片側0.4張り出す。接合を保ったうえで輪郭をレビュー。",
             "男女別の肩幅・腕の太さを保った状態で、55：45がそれぞれの輪郭に合うか確認する。"]
    for text in pending:
        d.text(607,y,"・",16,True,ACCENT)
        y=d.wrap(629,y,text,478,15,leading=1.43)+12
    d.text(MARGIN,467,"確認済みのこと／別に残る確認",21,True)
    checks=[("保存原本", "男女ともJSONを開き直し。腰の3辺、胸下2箱、指長・向き・親指支点、腕の支点間距離と接合を検査。"),
            ("確認画像", "各版の .bbmodel から描画。前後の縮尺・姿勢・床線・照明を共通にし、目印だけを画像へ注記。"),
            ("Blockbenchアプリ", "実開き未確認。確認環境のWeb版でWebGL初期化エラーが発生。GitHubからの取得確認と分けて扱う。"),
            ("GitHub固定版", "PDF・図版・男女原本を保存後に固定コミットから再取得する。結果は公開・再取得の記録で別途管理。")]
    y=507
    for i,(label,content) in enumerate(checks):
        d.rect((MARGIN,y,PAGE_W-MARGIN,y+52), fill=(1,1,1) if i%2 else (.95,.965,.975), stroke=LINE,width=.5)
        d.text(MARGIN+13,y+15,label,14,True,ACCENT)
        d.wrap(245,y+9,content,860,13,leading=1.5)
        y+=55
    d.text(MARGIN,744,"原本照合（SHA-256先頭16桁）",12,True,SECOND)
    d.text(MARGIN,766,f'B-M2  v01 {male["before_sha256"][:16]} → v02 {male["after_sha256"][:16]}',11,False,SECOND)
    d.text(611,766,f'B-F2  v01 {female["before_sha256"][:16]} → v02 {female["after_sha256"][:16]}',11,False,SECOND)

    # 8. The original conceptual references are visibly separated from editable model evidence.
    d.start("元のB案は輪郭の参照資料として残す", "08  出典と原本の役割")
    d.text(MARGIN,109,"下の2枚は元B案の参照画像。今回の無地モデルや、寸法を保証する図面ではない。",18,True)
    cards=[(MARGIN,"B-M2｜元B案",ROOT/"references/B-M2-original.png"),
           (613,"B-F2｜元B案",ROOT/"references/B-F2-original.png")]
    for x,title,path in cards:
        d.rect((x,153,x+540,513),fill=(1,1,1),stroke=LINE,width=1)
        d.text(x+14,164,title,17,True,ACCENT)
        d.image(path,(x+12,200,x+528,492))
    d.wrap(MARGIN,531,
           "全体の比率と輪郭を参照する。顔・髪・肌色・服は素体へ追加しない。修正画像・構造確認図・旧B-F2試作を今回の正本にしない。修正元は v01 の編集原本、今回の形状原本は v02 の編集原本。",
           PAGE_W-2*MARGIN,16,leading=1.5)
    d.rect((MARGIN,611,PAGE_W-MARGIN,784),fill=PALE)
    d.text(MARGIN+18,627,"腕の造形参考：Linky Playz の Mae（ユーザー指定）",19,True,ACCENT)
    url="https://www.youtube.com/shorts/Q-HrmbiOkQs"
    d.text(MARGIN+18,666,url,15,False,INK)
    d.link((MARGIN+18,664,595,686),uri=url)
    d.wrap(MARGIN+18,700,
           "指定動画の映像と正式な題名は取得未確認。動画から寸法を実測していない。55：45はユーザー指定の比較試案として扱う。元B案2画像と、この動画URLを参照台帳で区別して記録する。",
           PAGE_W-2*MARGIN-36,15,leading=1.48)
    return d


def subset_font(path: Path, text: str, output: Path):
    face = TTFont(path, fontNumber=0)
    options = subset.Options(retain_gids=True)
    sub = subset.Subsetter(options=options)
    sub.populate(text=text)
    sub.subset(face)
    face.save(output)
    face.close()


def render_pdf(layout: Layout, output: Path, proof_dir: Path):
    with tempfile.TemporaryDirectory(prefix="liferp-pdf-fonts-") as tmp:
        tmp=Path(tmp)
        all_text="\n".join(layout.texts)
        font_paths={}
        for name,source in [("regular",REGULAR),("bold",BOLD)]:
            target=tmp/f"NotoSansCJKjp-{name}-subset.otf"
            subset_font(source,all_text,target)
            font_paths[name]=target
        doc=fitz.open()
        for ops in layout.pages:
            page=doc.new_page(width=PAGE_W,height=PAGE_H)
            for name,path in font_paths.items():page.insert_font(fontname="CJK"+name,fontfile=str(path))
            for op in ops:
                kind=op["kind"]
                if kind=="rect":
                    page.draw_rect(fitz.Rect(op["box"]),color=op["stroke"],fill=op["fill"],width=op["width"])
                elif kind=="line":
                    page.draw_line(op["start"],op["end"],color=op["color"],width=op["width"])
                elif kind=="text":
                    page.insert_text((op["x"],op["y"]+op["size"]*.92),op["text"],fontname="CJK"+op["font"],fontsize=op["size"],color=op["color"])
                elif kind=="image":
                    page.insert_image(fitz.Rect(op["box"]),filename=op["path"],keep_proportion=True)
            # Link insertion is deferred until every destination page exists.
        for page,ops in zip(doc,layout.pages):
            for op in ops:
                if op["kind"]=="link":
                    if op["page"] is not None:page.insert_link({"kind":fitz.LINK_GOTO,"from":fitz.Rect(op["box"]),"page":op["page"],"to":fitz.Point(0,0)})
                    else:page.insert_link({"kind":fitz.LINK_URI,"from":fitz.Rect(op["box"]),"uri":op["uri"]})
        doc.set_metadata({"title":"LifeRP 01-01 | B-M2 / B-F2 無地素体 v02 修正比較", "author":"LifeRP design", "subject":"採用前ラフ。胴・腰・腕55:45・親指接合の前後比較", "keywords":"LifeRP,B-M2,B-F2,v02,Blockbench,55:45,pre-adoption"})
        doc.set_toc([[1,t,i+1] for i,t in enumerate(layout.titles)])
        output.parent.mkdir(parents=True,exist_ok=True)
        doc.save(output,garbage=4,deflate=True)
        doc.close()
    proof_dir.mkdir(parents=True,exist_ok=True)
    with fitz.open(output) as doc:
        assert doc.page_count==8
        for i,page in enumerate(doc):
            page.get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False).save(proof_dir/f"page-{i+1:02d}.png")
        text="\n".join(page.get_text() for page in doc)
        for required in ["無地素体","実開き未確認","55：45","修正方針","輪郭"]:
            if required not in text:raise AssertionError(f"Expected PDF text missing: {required}")
    # An internal contact sheet makes every page available for visual inspection.
    thumbnails=[]
    for p in sorted(proof_dir.glob("page-*.png")):
        im=Image.open(p).convert("RGB")
        im.thumbnail((595,421),Image.Resampling.LANCZOS)
        thumbnails.append(im)
    sheet=Image.new("RGB",(1190,1684),"#dfe6eb")
    for i,im in enumerate(thumbnails):sheet.paste(im,((i%2)*595,(i//2)*421))
    sheet.save(proof_dir/"all-pages.png")
    check={"pdf":str(output.relative_to(ROOT)),"pages":8,"sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
           "size_bytes":output.stat().st_size,"fonts":"NotoSansCJKjp regular/bold, retain_gids=True",
           "rendered_pages":8,"visual_review":"required after generation","proof_dir":str(proof_dir)}
    (proof_dir/"pdf-generation.json").write_text(json.dumps(check,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(check,ensure_ascii=False,indent=2))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--proof-dir",type=Path,default=Path(tempfile.gettempdir())/"liferp-b-base-v02-pdf-proof")
    args=parser.parse_args()
    required=["B-M2-before-after.png","B-F2-before-after.png","arms-before-after.png","hand-attachments.png","torso-before-after.png","v02-overview.png"]
    missing=[str(FIG/f) for f in required if not (FIG/f).is_file()]
    if missing:raise SystemExit("Missing generated model figures: "+", ".join(missing))
    models=load_metrics()
    layout=build_layout(models)
    render_pdf(layout,V02/"review.pdf",args.proof_dir.resolve())


if __name__=="__main__":main()
