#!/usr/bin/env python3
"""Build the eleven-page A3 v08 review with full-body comparison first.

Requires matching saved model, render, composition and numerical-audit hashes.
The v07 baseline remains read-only. Page proofs are produced for actual visual
inspection; those proofs do not imply aesthetic adoption or application opening.
"""
from __future__ import annotations

import argparse
import hashlib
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

from compose_figures import row_key

ROOT = Path(__file__).resolve().parents[2]
V08, FIG = ROOT / "v08", ROOT / "v08/figures"
SOURCE_COMMIT = "1aade4550ca83f81d56c8ecdaf8acc9f3c0bff47"
REPO_URL = "https://github.com/mereep11001zzz-sketch/minecraft-liferp-design"
BASE_PATH = "docs/experience-design/design-person/01-01/roughs/b-m2-b-f2"
SOURCE_URL = f"{REPO_URL}/blob/{SOURCE_COMMIT}/{BASE_PATH}/v07/design.md"
PAGE_W, PAGE_H, PAGE_COUNT, MARGIN = 841.89, 1190.551, 11, 34
INK, SECOND, ACCENT = (.12, .19, .24), (.31, .38, .43), (.12, .39, .47)
LINE, PALE, BG = (.80, .84, .87), (.91, .95, .97), (.98, .985, .99)
REGULAR = Path(os.environ.get("LIFERP_FONT_REGULAR", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"))
BOLD = Path(os.environ.get("LIFERP_FONT_BOLD", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"))
FIGURE_NAMES = ("v08-overview.png", "B-M2-full-body-comparison.png", "B-F2-full-body-comparison.png",
                "B-M2-knees-comparison.png", "B-F2-knees-comparison.png", "B-M2-open-hands.png",
                "B-F2-open-hands.png", "B-M2-relaxed-hands.png", "B-F2-relaxed-hands.png")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def num(value, digits=3):
    return f"{float(value):.{digits}f}".rstrip("0").rstrip(".")


def dim(e):
    return np.array(e["to"], float) - np.array(e["from"], float)


def rotation(e):
    x, y, z = np.radians(e.get("rotation", (0, 0, 0)))
    rx = np.array(((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x))))
    ry = np.array(((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))))
    rz = np.array(((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1)))
    return rz @ ry @ rx


def vertices(e):
    pivot = np.array(e["origin"], float)
    points = np.array(list(itertools.product(*zip(e["from"], e["to"]))), float)
    return pivot + (rotation(e) @ (points - pivot).T).T


def es(models, code, candidate, pose="open"):
    return models[(code, candidate, pose)]["elements"]


def load_sources(manifest_path, composition_path):
    audit = json.loads((V08 / "numeric-audit.json").read_text())
    assert audit.get("pass") is True, "Independent numerical audit must pass before PDF publication"
    for source in audit["sources"]:
        assert sha256(ROOT / source["path"]) == source["sha256"], "Model changed after independent audit"
    manifest = json.loads(manifest_path.read_text())
    models = {}
    for entry in manifest["models"]:
        key = row_key(entry)
        path = ROOT / entry["model"]
        assert sha256(path) == entry["sha256"], "Delivered and rendered model bytes differ"
        data = json.loads(path.read_bytes())
        assert all(isinstance(x, str) for x in data.get("outliner", [])), "Nested transforms need explicit handling"
        models[key] = {"path": str(path.relative_to(ROOT)), "sha256": entry["sha256"],
                       "elements": {e["name"]: e for e in data["elements"]}}
    expected = {(c, v, p) for c in ("B-M2", "B-F2") for v in ("v07", "A", "B") for p in ("open", "relaxed_down")}
    assert set(models) == expected
    composition = json.loads(composition_path.read_text())
    assert {Path(f["file"]).name for f in composition["figures"]} == set(FIGURE_NAMES)
    assert composition["hand_A_B_equality"] is True
    for figure in composition["figures"]:
        assert sha256(ROOT / figure["file"]) == figure["sha256"]
    for code in ("B-M2", "B-F2"):
        old, a, b = (es(models, code, c) for c in ("v07", "A", "B"))
        assert all(old[n] == a[n] for n in old if not n.startswith("hand_"))
        assert {n:e for n,e in a.items() if n.startswith("hand_")} == {n:e for n,e in b.items() if n.startswith("hand_")}
        assert abs(b["leg_R_thigh"]["from"][1] - a["leg_R_thigh"]["from"][1] - .5) < 1e-8
    return models, audit, composition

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
        self.text(MARGIN, 1170, "LifeRP 01-01 / B-base v08 / 採用前ラフ・全身シルエットから比較", 9.5, color=SECOND)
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



def build_layout(models, audit, composition):
    d = Layout()
    width = PAGE_W - 2 * MARGIN
    d.start("B-M2 / B-F2｜全身シルエットと手 v08", "01  v07 → A：掌と指の配分 / A → B：膝の位置 / 採用前の比較")
    d.text(MARGIN, 111, "自然に腕を下ろした全身から、見え方を比べる", 21, True, max_width=width)
    d.wrap(MARGIN, 151, "Aは掌を短くして4指を長くし、掌の断面を手首へそろえる。BはAと同じ手のまま、膝だけを0.5u上げた比較案。体格の方向性、頭・胸・腰・全高と腕の姿勢をそろえて見る。", width, 15.1)
    d.image(FIG / "v08-overview.png", (MARGIN, 235, PAGE_W - MARGIN, 795))
    d.cards(815, [
        ("まず全身", "正面と斜め前で、掌・指の割合と膝の位置を全体から比べる。"),
        ("AとBの違い", "手は完全同一。Bは膝を上げ、太ももとすねの長さ配分を変える。"),
        ("拡大で確認", "膝の接合、手首の断面、指の根元を見る。Tポーズは手の確認用。"),
    ], 125)
    nav = [(2, "男性全身"), (3, "女性全身"), (4, "膝"), (6, "開き手"), (8, "自然手"), (10, "寸法")]
    for i, (page, label) in enumerate(nav):
        x = MARGIN + i * width / 6
        d.rect((x, 972, x + width / 6 - 8, 1048), PALE)
        d.text(x + 12, 982, f"{page:02d}", 23, True, ACCENT)
        d.text(x + 12, 1019, label, 12.5, True)
        d.link((x, 972, x + width / 6 - 8, 1048), page=page - 1)
    d.wrap(MARGIN, 1080, "最初は2頁→3頁。v07を修正前として保持し、A/Bとも採用未確定。静止原本と比較資料までを扱い、リグ・アニメーション・MOD実装は含めない。", width, 14, color=SECOND)

    for code, sex in (("B-M2", "成人男性"), ("B-F2", "成人女性")):
        d.start(f"{code} {sex}｜自然姿勢の全身を比較", "02-03  同じ立ち姿・正面と斜め前 / 全身の形と比率を優先して見る")
        d.image(FIG / f"{code}-full-body-comparison.png", (24, 102, PAGE_W - 24, 959))
        d.cards(981, [
            ("手の見え方", "長い掌と短い指の配分が、全身でどう変わるかを見る。"),
            ("膝の見え方", "Aはv07の膝位置。Bは0.5u上げた脚の配分を比較する。"),
            ("共通の条件", "腰・足裏・全高と腕姿勢は共通。頭や胸も変更しない。"),
        ], 139)

    for code, sex in (("B-M2", "成人男性"), ("B-F2", "成人女性")):
        d.start(f"{code} {sex}｜膝と脚の配分を比較", "04-05  v07とAは同じ膝 / Bは膝だけ0.5u上へ / 腰と足裏は固定")
        d.image(FIG / f"{code}-knees-comparison.png", (24, 104, PAGE_W - 24, 650))
        d.text(MARGIN, 682, "膝の接合面と上下の長さ（u）", 19, True)
        rows = [("測定箇所", "v07", "A", "B")]
        for label, part, mode in (("膝の接合面 Y", "leg_R_thigh", "from"), ("太ももの長さ", "leg_R_thigh", "length"),
                                   ("すねの長さ", "leg_R_shin", "length"), ("太もも上端 Y", "leg_R_thigh", "to")):
            values = []
            for c in ("v07", "A", "B"):
                e = es(models, code, c)[part]
                values.append(float(dim(e)[1]) if mode == "length" else e[mode][1])
            rows.append((label, *(num(v) for v in values)))
        d.table(724, [314, 153, 153, width - 620], rows, 42, 14)
        d.wrap(MARGIN, 962, "Bでは太ももを0.5u短くし、すねを0.5u長くする。腰と脚の付け根、脚の横幅・奥行き、足の箱は保つ。膝のための新しい箱や細かい面は追加しない。", width, 15, color=SECOND)
        d.text(MARGIN, 1080, "拡大の比較後は、2-3頁の全身に戻って膝の位置を判断する。", 16, True, ACCENT, max_width=width)

    # Four rows of hand panels at one physical scale on every hand detail page.
    hand_display_scale = min((PAGE_W - 2 * MARGIN) / Image.open(FIG / "B-M2-open-hands.png").width,
                             1046 / Image.open(FIG / "B-M2-open-hands.png").height)
    for pose, label, filenames, section in (
        ("open", "開き手の掌と指", ("B-M2-open-hands.png", "B-F2-open-hands.png"), "06-07  Tポーズは手の構造確認用 / 右・左の正面と斜め前"),
        ("relaxed_down", "自然に下ろした手", ("B-M2-relaxed-hands.png", "B-F2-relaxed-hands.png"), "08-09  全身と同じ下ろし姿勢 / 身体正面と斜め前 / AとBの手は同一"),
    ):
        for code, sex, filename in zip(("B-M2", "B-F2"), ("成人男性", "成人女性"), filenames):
            d.start(f"{code} {sex}｜{label}を比較", section)
            with Image.open(FIG / filename) as img:
                w, h = img.width * hand_display_scale, img.height * hand_display_scale
            x = (PAGE_W - w) / 2
            d.image(FIG / filename, (x, 103, x + w, 103 + h))

    d.start("寸法と差分｜AとBで変える範囲", "10  16u = 1m / 掌と指はA・B共通 / 数値は保存原本から測定")
    d.text(MARGIN, 112, "手の比率（v07 → v08 A・B共通）", 19, True)
    def hand_measure(code, candidate, kind):
        elements = es(models, code, candidate)
        palm = elements["hand_R_palm"]
        if kind == "length":
            return float(np.ptp(vertices(palm)[:, 0]))
        if kind == "width":
            return float(np.ptp(vertices(palm)[:, 1]))
        if kind == "depth":
            return float(np.ptp(vertices(palm)[:, 2]))
        if kind == "finger":
            return float(dim(elements["hand_R_index"]).max())
        if kind == "thumb":
            return float(dim(elements["hand_R_thumb"]).max())
        if kind == "reach":
            wrist = np.array(palm["origin"], float)
            distances = []
            for name in ("thumb", "index", "middle", "ring", "little"):
                element = elements[f"hand_R_{name}"]
                axis = int(np.argmax(dim(element)))
                midpoint = (np.array(element["from"], float) + np.array(element["to"], float)) / 2
                pivot = np.array(element["origin"], float)
                for value in (element["from"][axis], element["to"][axis]):
                    cap_center = midpoint.copy()
                    cap_center[axis] = value
                    distances.append(float(np.linalg.norm(pivot + rotation(element) @ (cap_center - pivot) - wrist)))
            return max(distances)
        raise ValueError(kind)
    hand_rows = [("測定箇所（u）", "男性 B-M2", "女性 B-F2")]
    for label, kind in (("掌の長さ（手首→4指）", "length"), ("4指の長さ（等長）", "finger"),
                        ("親指の長さ", "thumb"), ("掌の横幅", "width"), ("掌の厚み", "depth"), ("手首→最遠指先の面中心", "reach")):
        hand_rows.append((label, *(" → ".join(num(hand_measure(code, c, kind)) for c in ("v07", "A")) for code in ("B-M2", "B-F2"))))
    d.table(154, [334, 220, width - 554], hand_rows, 38, 14)
    d.wrap(MARGIN, 448, "掌-0.85u／4指+0.85u。手首から最遠指先の面中心までの距離も併記し、配分を変えた後の手全長を確認する。掌の幅・厚みは手首の断面と一致。", width, 14.5, color=SECOND)
    d.text(MARGIN, 526, "AとBの違い", 19, True)
    diff_rows = [("比較する要素", "A", "B")]
    diff_rows.append(("掌・5指と腕の姿勢", "新しい手の比率", "Aと完全同一"))
    for code, sex in (("B-M2", "男性の膝Y"), ("B-F2", "女性の膝Y")):
        diff_rows.append((sex, num(es(models, code, "A")["leg_R_thigh"]["from"][1]), num(es(models, code, "B")["leg_R_thigh"]["from"][1])))
    diff_rows.extend([("頭・胸・腰・足裏・全高", "v07を保持", "Aと共通"), ("脚の箱構成・横幅・奥行き", "v07を保持", "Aと共通")])
    d.table(568, [334, 220, width - 554], diff_rows, 42, 13.8)
    d.text(MARGIN, 845, "接続と見た目の確認", 19, True)
    d.wrap(MARGIN, 884, "掌と手首は同断面・同色で境界線が消えるため、6-7頁に掌範囲の寸法線を添える。自然手の身体正面は指が重なるので、分離は斜め前で見る。等長の指先には反復感が残り、見た目は採用判断を待つ。自然親指は人差し指との交差を避ける向きへ補正。", width, 14.5, color=SECOND)
    d.rect((MARGIN, 1001, PAGE_W - MARGIN, 1097), PALE)
    d.text(MARGIN + 16, 1016, f"独立検査 {audit['total_checks']}項目・不合格 {audit['total_failures']}", 18, True, ACCENT, max_width=width - 32)
    d.wrap(MARGIN + 16, 1054, "数値の整合、全頁の見た目、アプリ実開き、採用判断は別に扱う。", width - 32, 14)

    d.start("編集原本・再現・確認範囲", "11  v07を保持 / v08専用の原本と描画・組版ツール / 採用未確定")
    d.text(MARGIN, 112, "今回の確認範囲", 19, True)
    d.table(153, [230, width - 230], [
        ("項目", "状態 / 記録"),
        ("原本の静止形状", f"独立検査 {audit['total_checks']}項目合格。numeric-audit.json参照"),
        ("画像と提出原本の一致", "保存JSON・描画原本・9図のSHA-256を照合"),
        ("PDFの図と文字", "全11頁を描画。目視結果は検版記録に別記"),
        ("固定版からの開き直し", "保存後の取得結果は刊行記録に別記"),
        ("Blockbenchアプリ", "実開き未確認"),
        ("採用・リグ・アニメ・MOD", "未実施。見た目と静止原本の比較まで"),
    ], 41, 13.4)
    d.text(MARGIN, 464, "編集原本（男女 × A/B × 開き手/自然手：8点）", 19, True, max_width=width)
    model_rows = [("ファイル", "役割")]
    for code in ("B-M2", "B-F2"):
        for candidate in ("A", "B"):
            for pose, label in (("open", "Tポーズ・手構造の確認"), ("relaxed_down", "自然姿勢・全身と手の比較")):
                model_rows.append((Path(models[(code, candidate, pose)]["path"]).name, candidate + " / " + label))
    d.table(504, [430, width - 430], model_rows, 32, 12.2)
    d.text(MARGIN, 814, "修正元と再現", 19, True)
    d.text(MARGIN, 852, f"v07 保存版 {SOURCE_COMMIT}", 12.8, True, max_width=width)
    d.wrap(MARGIN, 886, "v07の等長開き手と腕を下ろした自然手を修正元とする。再現はv08専用ツールで、原本生成→独立監査→実箱描画→図版合成→PDF組版→全頁検版の順に行う。旧版の原本・図版・PDFは更新しない。", width, 14, color=SECOND)
    d.rect((MARGIN, 992, PAGE_W - MARGIN, 1042), PALE)
    d.text(MARGIN + 14, 1006, "GitHubで修正元v07の設計書を開く", 16, True, ACCENT)
    d.link((MARGIN, 992, PAGE_W - MARGIN, 1042), uri=SOURCE_URL)
    d.wrap(MARGIN, 1074, "AとBは採用前の比較案。先に2-3頁で全身を見て、必要な時に膝・手の拡大へ戻る。Tポーズの見え方だけで全身の良否を決めない。", width, 14, color=SECOND)
    assert len(d.pages) == PAGE_COUNT
    return d

def subset_font(path, text, destination):
    face = TTFont(path, fontNumber=0)
    sub = subset.Subsetter(options=subset.Options(retain_gids=True))
    sub.populate(text=text)
    sub.subset(face)
    face.save(destination)
    face.close()


def render_pdf(layout, models, audit, output, proof_dir, manifest_path, composition_path):
    with tempfile.TemporaryDirectory(prefix="liferp-v08-fonts-") as tmp:
        fonts = {}
        for name, path in (("regular", REGULAR), ("bold", BOLD)):
            target = Path(tmp) / (name + ".otf")
            subset_font(path, "\n".join(layout.texts), target)
            fonts[name] = target
        doc = fitz.open()
        for ops in layout.pages:
            page = doc.new_page(width=PAGE_W, height=PAGE_H)
            for name, path in fonts.items():
                page.insert_font(fontname="CJK" + name, fontfile=str(path))
            for op in ops:
                kind = op["kind"]
                if kind == "rect":
                    page.draw_rect(fitz.Rect(op["box"]), color=op["stroke"], fill=op["fill"], width=op["width"])
                elif kind == "line":
                    page.draw_line(op["start"], op["end"], color=op["color"], width=op["width"])
                elif kind == "text":
                    page.insert_text((op["x"], op["y"] + op["size"] * .92), op["text"],
                                     fontname="CJK" + op["font"], fontsize=op["size"], color=op["color"])
                elif kind == "image":
                    page.insert_image(fitz.Rect(op["box"]), filename=op["path"], keep_proportion=True)
        for page, ops in zip(doc, layout.pages):
            for op in ops:
                if op["kind"] == "link":
                    if op["page"] is not None:
                        page.insert_link({"kind": fitz.LINK_GOTO, "from": fitz.Rect(op["box"]), "page": op["page"], "to": fitz.Point(0, 0)})
                    else:
                        page.insert_link({"kind": fitz.LINK_URI, "from": fitz.Rect(op["box"]), "uri": op["uri"]})
        doc.set_metadata({"title": "LifeRP 01-01 | 全身シルエットと手 v08 比較", "author": "LifeRP design",
                          "subject": "v07を引き継ぐ採用前ラフ。掌と指の比率A、Aに膝位置を加えたBを、自然に腕を下ろした全身から比較。",
                          "keywords": "LifeRP,B-M2,B-F2,v08,hand,Blockbench,pre-adoption"})
        doc.set_toc([[1, title, i + 1] for i, title in enumerate(layout.titles)])
        output.parent.mkdir(parents=True, exist_ok=True)
        doc.save(output, garbage=4, deflate=True)
        doc.close()
    proof_dir.mkdir(parents=True, exist_ok=True)
    bounds_failures, pages = [], []
    with fitz.open(output) as doc:
        assert len(doc) == PAGE_COUNT
        for i, page in enumerate(doc):
            page.get_pixmap(matrix=fitz.Matrix(1.25, 1.25), alpha=False).save(proof_dir / f"page-{i + 1:02d}.png")
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line["spans"]:
                        box = fitz.Rect(span["bbox"])
                        if not (0 <= box.x0 and 0 <= box.y0 and box.x1 <= PAGE_W and box.y1 <= PAGE_H):
                            bounds_failures.append({"page": i + 1, "text": span["text"], "box": list(box)})
            pages.append({"page": i + 1, "title": layout.titles[i], "images": len(page.get_images()),
                          "figure_files": [Path(op["path"]).name for op in layout.pages[i] if op["kind"] == "image"],
                          "text_characters": len(page.get_text()), "fonts": [f[3] for f in page.get_fonts()]})
        extracted = "\n".join(page.get_text() for page in doc)
        for required in ("全身", "開き手", "実開き未確認", "膝", "採用前", "掌"):
            assert required in extracted, required
    assert not bounds_failures, bounds_failures
    assert sum(page["images"] for page in pages) == 9
    sheet = Image.new("RGB", (842, 3576), "#dfe6eb")
    for i in range(PAGE_COUNT):
        im = Image.open(proof_dir / f"page-{i + 1:02d}.png").convert("RGB")
        im.thumbnail((421, 596), Image.Resampling.LANCZOS)
        sheet.paste(im, ((i % 2) * 421, (i // 2) * 596))
    sheet.save(proof_dir / "all-pages.png")
    report = {"pdf": str(output.relative_to(ROOT)), "pages": PAGE_COUNT, "size_bytes": output.stat().st_size,
              "sha256": sha256(output), "page_format": "A3 portrait", "page_points": [PAGE_W, PAGE_H],
              "fonts": "NotoSansCJKjp Regular/Bold with retained glyph IDs", "rendered_pages": PAGE_COUNT,
              "model_sha256": {f"{c}/{v}/{p}": model["sha256"] for (c, v, p), model in models.items()},
              "figure_sha256": {name: sha256(FIG / name) for name in FIGURE_NAMES},
              "numeric_audit_sha256": sha256(V08 / "numeric-audit.json"), "numeric_audit_check_count": audit["total_checks"],
              "render_manifest_sha256": sha256(manifest_path), "composition_report_sha256": sha256(composition_path),
              "page_coverage": pages, "text_bounds_failures": bounds_failures,
              "visual_review": "required after generation", "first_review_pages": [2, 3, 4, 5],
              "blockbench_application": "実開き未確認", "github_fixed_commit_retrieval": "保存後に刊行記録で検証"}
    (proof_dir / "pdf-generation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("pdf", "pages", "size_bytes", "sha256", "numeric_audit_check_count")}, ensure_ascii=False, indent=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--proof-dir", type=Path, default=V08 / "proof/pdf")
    p.add_argument("--render-manifest", type=Path, default=V08 / "render-manifest.json")
    p.add_argument("--composition-report", type=Path, default=V08 / "proof/figure-composition.json")
    args = p.parse_args()
    models, audit, composition = load_sources(args.render_manifest, args.composition_report)
    layout = build_layout(models, audit, composition)
    render_pdf(layout, models, audit, V08 / "review.pdf", args.proof_dir.resolve(), args.render_manifest, args.composition_report)


if __name__ == "__main__":
    main()
