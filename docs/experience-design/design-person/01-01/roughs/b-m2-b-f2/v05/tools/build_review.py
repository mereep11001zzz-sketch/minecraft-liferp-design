#!/usr/bin/env python3
"""Build the ten-page v05 review from reopened models and verified figures.

v04 remains read-only. Every numeric caption is measured from the saved models;
the renderer manifest must identify those same model bytes and all seven PNGs.
Breast world-center rise is deliberately separate from the pivot translation.
The output is a pre-adoption comparison, never an application-opening report.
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

ROOT = Path(__file__).resolve().parents[2]
V05 = ROOT / "v05"
FIG = V05 / "figures"
SOURCE_COMMIT = "c6e87a87a633340f6b9b1424a02a8966ec51611f"
REPO_URL = "https://github.com/mereep11001zzz-sketch/minecraft-liferp-design"
SOURCE_URL = REPO_URL + "/blob/" + SOURCE_COMMIT + "/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/recovery-review.md"
PAGE_W, PAGE_H = 841.89, 1190.551
PAGE_COUNT = 10
MARGIN = 34
INK = (.12, .19, .24)
SECOND = (.31, .38, .43)
ACCENT = (.12, .39, .47)
LINE = (.80, .84, .87)
PALE = (.91, .95, .97)
BG = (.98, .985, .99)
REGULAR = Path(os.environ.get("LIFERP_FONT_REGULAR", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"))
BOLD = Path(os.environ.get("LIFERP_FONT_BOLD", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"))
FIGURE_NAMES = (
    "v05-overview.png", "B-M2-before-after.png", "B-F2-before-after.png",
    "pelvis-legs-before-after.png", "B-F2-chest-before-after.png",
    "B-M2-hands-before-after.png", "B-F2-hands-before-after.png",
)
FINGERS = ("thumb", "index", "middle", "ring", "little")
FINGER_JA = {"thumb": "親指", "index": "人差し指", "middle": "中指", "ring": "薬指", "little": "小指"}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def num(value, digits=4):
    return f"{float(value):.{digits}f}".rstrip("0").rstrip(".")


def signed(value, digits=4):
    value = float(value)
    return ("+" if value > 1e-8 else "") + num(value, digits)


def dim(e):
    return np.array(e["to"], dtype=float) - np.array(e["from"], dtype=float)


def rotation(e):
    x, y, z = np.radians(e.get("rotation", (0, 0, 0)))
    rx = np.array(((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x))))
    ry = np.array(((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))))
    rz = np.array(((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1)))
    return rz @ ry @ rx


def world_vertices(e):
    origin = np.array(e["origin"], dtype=float)
    corners = np.array(list(itertools.product(*zip(e["from"], e["to"]))), dtype=float)
    return origin + (rotation(e) @ (corners - origin).T).T


def world_center(e):
    return world_vertices(e).mean(axis=0)


def hand_order(elements, side):
    return sorted(FINGERS, key=lambda name: -world_center(elements[f"hand_{side}_{name}"])[1])


def es(models, code, version):
    return models[code][version]["elements"]


def values(models, code, part, field, axis=1):
    return [float(es(models, code, v)[part][field][axis]) for v in ("v04", "v05")]


def lengths(models, code, part, axis=1):
    return [float(dim(es(models, code, v)[part])[axis]) for v in ("v04", "v05")]


def centers(models, code, part, axis=1):
    return [float(world_center(es(models, code, v)[part])[axis]) for v in ("v04", "v05")]


def arrow(pair, digits=4):
    return " → ".join(num(x, digits) for x in pair)


def dims_text(e):
    return " × ".join(num(x) for x in dim(e))


def audit_count(audit):
    return audit.get("total_checks", audit.get("check_count", audit.get("checks_count", "記録済み")))


def load_models():
    audit_path = V05 / "numeric-audit.json"
    audit = json.loads(audit_path.read_text())
    assert audit.get("pass") is True, "The final independent v05 numerical audit must pass"
    metrics = json.loads((V05 / "metrics.json").read_text())
    models = {}
    for code in ("B-M2", "B-F2"):
        models[code] = {}
        for version in ("v04", "v05"):
            p = ROOT / version / "models" / f"LifeRP_{code}_plain_base_{version}.bbmodel"
            data = json.loads(p.read_bytes())
            assert all(isinstance(item, str) for item in data.get("outliner", [])), "Nested transforms need separate measurement"
            elements = {e["name"]: e for e in data["elements"]}
            assert len(elements) == (27 if code == "B-M2" else 29)
            models[code][version] = {"path": str(p.relative_to(ROOT)), "sha256": sha256(p), "elements": elements}
        before, after = es(models, code, "v04"), es(models, code, "v05")
        assert np.isclose(dim(after["pelvis"])[1] - dim(before["pelvis"])[1], -.8)
        assert np.isclose(after["pelvis"]["to"][1], before["pelvis"]["to"][1])
        assert before["abdomen"] == after["abdomen"]
        for side in ("R", "L"):
            assert hand_order(after, side) == list(FINGERS), (code, side, "finger order")
            for finger in FINGERS:
                assert before[f"hand_{side}_{finger}"]["uuid"] == after[f"hand_{side}_{finger}"]["uuid"]
            assert before[f"hand_{side}_thumb"] == after[f"hand_{side}_thumb"]
            assert np.isclose(after["pelvis"]["from"][1], after[f"leg_{side}_thigh"]["to"][1])
    for item in metrics["models"]:
        for label, version in (("before", "v04"), ("after", "v05")):
            assert item[label + "_sha256"] == models[item["code"]][version]["sha256"]
    for side in ("R", "L"):
        pair = centers(models, "B-F2", f"breast_{side}")
        assert np.isclose(pair[1] - pair[0], .4)
        assert np.isclose(es(models, "B-F2", "v05")[f"breast_{side}"]["rotation"][0], -10)
        assert np.allclose(dim(es(models, "B-F2", "v05")[f"breast_{side}"]), (2.4, 2.4, 2.4))
    manifest = json.loads((V05 / "render-manifest.json").read_text())
    seen = set()
    for item in manifest["models"]:
        code, version = item["code"], item["version"]
        assert item["sha256"] == models[code][version]["sha256"], "Rendered and delivered models differ"
        seen.add((code, version))
    assert seen == {(code, version) for code in models for version in ("v04", "v05")}
    figures = set()
    for item in manifest["figures"]:
        path = ROOT / item["file"]
        assert sha256(path) == item["sha256"], "Final figure changed after rendering manifest"
        figures.add(path.name)
    assert figures == set(FIGURE_NAMES)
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

    def start(self, title, section):
        self.pages.append([])
        self.titles.append(title)
        self.rect((0, 0, PAGE_W, PAGE_H), BG)
        self.text(MARGIN, 21, section, 11.5, True, ACCENT, max_width=PAGE_W - 2 * MARGIN)
        self.text(MARGIN, 47, title, 24, True, max_width=PAGE_W - 2 * MARGIN)
        self.line((MARGIN, 88), (PAGE_W - MARGIN, 88))
        self.line((MARGIN, 1158), (PAGE_W - MARGIN, 1158), width=.8)
        self.text(MARGIN, 1170, "LifeRP 01-01 / B-base v05 / 採用前ラフ・数値は比較試案", 9.5, color=SECOND)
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


def build_layout(models, audit):
    d = Layout()
    width = PAGE_W - 2 * MARGIN
    d.start("B-M2 / B-F2 無地素体 v05 の比較", "01  v04 → v05 / 腰を薄く・胸の向き・左右の指順序")
    d.text(MARGIN, 111, "全身の方向性を保ち、原本の3点を調整", 21, True, max_width=width)
    d.wrap(MARGIN, 152, "v04を修正元に、腰の縦の厚み、女性の胸2箱、左右の4指の実配置を調整する。単色の直方体を維持し、男女とも同じTポーズで比較。数値・比率・採用は未確定。", width, 15.2)
    d.image(FIG / "v05-overview.png", (MARGIN, 230, PAGE_W - MARGIN, 617))
    for y, label, body in (
        (642, "腰・脚", "腰上端と胴を固定し、腰の縦の厚みを0.8u短くする試案。腰下端に太もも上端を合わせ、膝と足裏は固定。"),
        (734, "女性の胸", "2.4uの立方体を維持。実箱中心を0.4u高くし、前面の向きを上20°から下10°へ変える試案。"),
        (826, "左右の手", "親指を上・手首寄りに保ち、4指の実箱を移動。上から親指→人差し指→中指→薬指→小指へ。"),
    ):
        d.rect((MARGIN, y, PAGE_W - MARGIN, y + 82), PALE)
        d.text(MARGIN + 14, y + 14, label, 17, True, ACCENT)
        d.wrap(MARGIN + 139, y + 13, body, width - 154, 14.2)
    d.text(MARGIN, 938, "最初は2→3頁。接合4頁、胸5頁、両手6→7頁。", 19, True, max_width=width)
    nav = [(2, "男性全身"), (3, "女性全身"), (4, "腰と脚"), (5, "女性の胸"), (6, "左右の手")]
    for i, (page, label) in enumerate(nav):
        x = MARGIN + i * width / 5
        d.rect((x, 981, x + width / 5 - 9, 1057), PALE)
        d.text(x + 12, 991, f"{page:02d}", 23, True, ACCENT)
        d.text(x + 12, 1028, label, 13.5, True)
        d.link((x, 981, x + width / 5 - 9, 1057), page=page - 1)
    d.wrap(MARGIN, 1084, "v04は指順序が不合格だった回収版として保持する。v05の図版は提出原本の実箱から描画。Blockbenchアプリ実開き・採用確定・MOD実装は未実施。", width, 13.5, color=SECOND)

    for code, label in (("B-M2", "成人男性"), ("B-F2", "成人女性")):
        d.start(f"{code}｜{label}の正面・真横を比較", "02-03  共通のTポーズ・正投影・縮尺・照明・床線 / 数値は試案")
        d.image(FIG / f"{code}-before-after.png", (24, 103, PAGE_W - 24, 793))
        d.text(MARGIN, 812, "腰の縦の厚みと脚の付け根（u・試案）", 18, True)
        rows = [("測定箇所", "v04", "v05", "差分")]
        for title, pair in (
            ("腰の縦の厚み", lengths(models, code, "pelvis")),
            ("腰上端 = 胴下端 Y", values(models, code, "pelvis", "to")),
            ("腰下端 = 太もも上端 Y", values(models, code, "pelvis", "from")),
            ("太ももの長さ", lengths(models, code, "leg_R_thigh")),
        ):
            rows.append((title, num(pair[0]), num(pair[1]), signed(pair[1] - pair[0])))
        d.table(846, [290, 160, 160, width - 610], rows, 37, 13.5)
        e = es(models, code, "v05")
        d.wrap(MARGIN, 1051, f"腰の幅×高さ×奥行きは {dims_text(e['pelvis'])}u。胴の長さ{num(dim(e['abdomen'])[1])}u、膝Y={num(e['leg_R_thigh']['from'][1])}、足裏Y=0、全高{num(e['head']['to'][1])}uはv04から不変。", width, 13.8, color=SECOND)
        d.text(MARGIN, 1121, "保存原本の実頂点から描画。腰上端を固定し、腰の下側だけを薄くする。", 12.8, color=SECOND, max_width=width)

    d.start("腰・太もも・膝・足裏の接続を比較", "04  腰上端・胴は固定 / 下端と太もも上端を0.8u上へ / 数値は試案")
    d.image(FIG / "pelvis-legs-before-after.png", (24, 104, PAGE_W - 24, 873))
    rows = [("境目・寸法（u）", "男性 v04 → v05", "女性 v04 → v05")]
    for title, part, field in (("腰上端 = 胴下端 Y", "pelvis", "to"), ("腰下端 = 太もも上端 Y", "pelvis", "from"), ("太もも下端 = 膝Y", "leg_R_thigh", "from")):
        rows.append((title, *[arrow(values(models, c, part, field)) for c in ("B-M2", "B-F2")]))
    d.table(889, [275, (width - 275) / 2, (width - 275) / 2], rows, 40, 13.5)
    d.wrap(MARGIN, 1073, "腰と左右太ももの上下の隙間は0u。膝を固定したまま太もも上端を0.8u延長する。腰の幅・奥行き、すね・足、脚3箱の構成を維持。", width, 14, color=SECOND)

    d.start("B-F2｜胸2箱の実位置と前面の向き", "05  真横・斜め / 胸の立方体は各2.4u / 実箱中心の上昇と支点を区別")
    d.image(FIG / "B-F2-chest-before-after.png", (24, 103, PAGE_W - 24, 791))
    b0, b1 = (es(models, "B-F2", v)["breast_R"] for v in ("v04", "v05"))
    cp = centers(models, "B-F2", "breast_R")
    pp = values(models, "B-F2", "breast_R", "origin")
    rows = [("左右共通（u・試案）", "v04", "v05", "変化"),
            ("回転後の実箱中心Y", num(cp[0]), num(cp[1]), signed(cp[1] - cp[0])),
            ("支点Y", num(pp[0]), num(pp[1]), signed(pp[1] - pp[0])),
            ("前面法線の仰角", "上20°", "下10°", "X回転 +20° → -10°"),
            ("立方体の1辺", num(dim(b0)[0]), num(dim(b1)[0]), "寸法は維持")]
    d.table(811, [242, 150, 150, width - 542], rows, 40, 13)
    d.wrap(MARGIN, 1037, f"前方は−Z、上は+Y。回転後の実箱中心を+0.4u（2.5cm）上げるため、支点Yの移動は{signed(pp[1] - pp[0], 9)}uとなる。支点を0.4u動かしただけの値ではない。", width, 13.8, color=SECOND)
    d.wrap(MARGIN, 1107, "胸本体・肩・胴は固定。回転箱と胸本体の交差を原本で確認し、浮きはない。高さと角度、接続と食い込みの見え方はレビュー待ち。", width, 12.5, color=SECOND)

    for code, label in (("B-M2", "成人男性"), ("B-F2", "成人女性")):
        d.start(f"{code}｜左右とも親指の隣を人差し指へ", f"06-07  {label} / 手首を含む真正面 / 画面上は+Y・頭側")
        d.image(FIG / f"{code}-hands-before-after.png", (24, 103, PAGE_W - 24, 1014))
        d.wrap(MARGIN, 1033, "v04：親指→小指→薬指→中指→人差し指。v05：親指→人差し指→中指→薬指→小指。親指・掌・前腕は固定し、名前とUUIDを保った4指の実箱を上下移動した。", width, 13.5, leading=1.5)
        d.wrap(MARGIN, 1100, "4指は等長のため無地の外周が同じでも、実箱の対応は変わる。固定色・指名は識別用の注記で、提出原本は無地。指の移動量は9頁。", width, 12.5, color=SECOND, leading=1.5)

    d.start("変更値と固定した寸法を原本で確認", "08  v04 → v05 / 16u＝1m・1ブロック＝1m / すべて採用前の比較値")
    d.text(MARGIN, 113, "腰と脚（幅・高さ・奥行きはu）", 19, True, ACCENT)
    rows = [("項目", "男性 B-M2", "女性 B-F2")]
    for title, part, kind, axis in (
        ("腰の幅", "pelvis", "length", 0), ("腰の縦の厚み", "pelvis", "length", 1),
        ("腰の奥行き", "pelvis", "length", 2), ("腰上端Y", "pelvis", "to", 1),
        ("腰下端Y", "pelvis", "from", 1), ("太ももの長さ", "leg_R_thigh", "length", 1),
        ("胴の長さ", "abdomen", "length", 1), ("膝Y", "leg_R_thigh", "from", 1),
        ("足裏Y", "leg_R_foot", "from", 1), ("全高", "head", "to", 1),
    ):
        measure = lengths if kind == "length" else values
        pairs = [measure(models, c, part, axis) if kind == "length" else measure(models, c, part, kind, axis) for c in ("B-M2", "B-F2")]
        rows.append((title, *[arrow(pair) for pair in pairs]))
    d.table(151, [286, (width - 286) / 2, (width - 286) / 2], rows, 39, 14)
    d.text(MARGIN, 611, "女性の胸の試案", 19, True, ACCENT)
    rows = [("測る対象", "v04 → v05"),
            ("2箱それぞれの実中心Y", arrow(cp, 6) + "（+0.4u＝2.5cm）"),
            ("2箱それぞれの支点Y", arrow(pp, 6) + "（回転の補正を含む）"),
            ("前面法線／X回転", "上20° → 下10° ／ +20° → -10°"),
            ("各箱の幅×高さ×奥行き", "2.4 × 2.4 × 2.4uを維持")]
    d.table(650, [286, width - 286], rows, 40, 13.5)
    d.rect((MARGIN, 884, PAGE_W - MARGIN, 1096), PALE)
    d.text(MARGIN + 15, 899, "固定したもの", 18, True, ACCENT)
    d.wrap(MARGIN + 15, 938, "頭・首・胸本体・肩、胴の箱、上腕・前腕・掌・親指、すね・足をv04から維持。左右の膝と足裏、全高、腰の幅と奥行き、男女の体格差も保つ。", width - 30, 14.5)
    d.wrap(MARGIN + 15, 1016, "箱数は男性27・女性29。上腕：前腕は支点間55：45の継続試案で、手は計測に含めない。今回の寸法・比率を標準採用値へ展開しない。", width - 30, 14.5)

    d.start("左右の指順序・検査範囲・レビュー待ち", "09  識別の差し替えではなく実箱の移動 / 数値一致と採用を区別")
    d.text(MARGIN, 113, "同じ指の名前・UUIDを保って4指を移動", 19, True, ACCENT)
    d.wrap(MARGIN, 153, "親指を上・手首寄りに保ち、その隣を人差し指にする。4指それぞれの形状と支点を上下へ同量移動し、長さ・太さ・回転は維持。前腕をねじって手の表裏を変える処理はしていない。", width, 14.5)
    rows = [("指（左右共通）", "男性のY移動（u）", "女性のY移動（u）")]
    for finger in FINGERS:
        deltas = []
        for code in ("B-M2", "B-F2"):
            a, b = centers(models, code, f"hand_R_{finger}")
            deltas.append(signed(b - a))
        rows.append((FINGER_JA[finger], *deltas))
    d.table(255, [260, (width - 260) / 2, (width - 260) / 2], rows, 40, 14)
    d.wrap(MARGIN, 517, "v04の手の並びは不合格として保持。v05では4手とも原本の名前と世界Y順を照合し、親指→人差し指→中指→薬指→小指を確認する。図中の色だけを置き換えて合格にはしない。", width, 14, color=SECOND)
    d.text(MARGIN, 610, "今回の確認と、未確認の範囲", 19, True, ACCENT)
    items = [
        ("原本の数値", f"独立監査{audit_count(audit)}項目が合格。腰・脚の接合、胸の実中心と法線・回転箱の接触、4手の指順序と実移動、固定部位を確認。"),
        ("見た目の判断", "腰の薄さと脚の長さ、女性の胸の高さ・向き・接続、左右の手を比較する。数値が一致しても見た目の採用は未確定。"),
        ("実アプリ・動作", "Blockbenchアプリ実開きは未確認。可動リグ・アニメーション・把持・着座・MOD実機は対象外。"),
        ("他の設計への反映", "標準寸法の採用、他冊全体の影響照合は未完了。服・家具・乗り物などへv05の試案寸法を確定値として適用しない。"),
    ]
    y = 651
    for i, (label, body) in enumerate(items):
        d.rect((MARGIN, y, PAGE_W - MARGIN, y + 105), PALE if i % 2 == 0 else (1, 1, 1), LINE, .6)
        d.text(MARGIN + 14, y + 13, label, 14.5, True, ACCENT, max_width=170)
        d.wrap(MARGIN + 196, y + 12, body, width - 212, 13.5)
        y += 112

    d.start("修正元・画像の根拠・保存後の確認", "10  v04を保持 / 原本解析・PDF検版・GitHub取得・実アプリを別管理")
    d.text(MARGIN, 113, "直接の修正元：固定版v04の男女原本", 19, True)
    d.text(MARGIN, 151, SOURCE_COMMIT, 12.5, color=ACCENT)
    d.link((MARGIN, 145, MARGIN + 420, 174), uri=SOURCE_URL)
    d.wrap(MARGIN, 189, "v04は手の隣接順序が不合格だった回収版として保持する。v05を別の版へ追加し、v04・v03以前の原本・画像・PDFと既存30頁版は上書きしない。", width, 14.5)
    d.text(MARGIN, 270, "比較に用いた原本SHA-256", 18, True, ACCENT)
    y = 309
    for code in ("B-M2", "B-F2"):
        for version in ("v04", "v05"):
            d.text(MARGIN, y, f"{code}  {version}", 12.8, True, SECOND)
            d.text(MARGIN + 110, y, models[code][version]["sha256"], 10.7, color=SECOND, max_width=width - 110)
            y += 34
    d.text(MARGIN, 469, "モデル由来の比較7図版", 18, True, ACCENT)
    d.wrap(MARGIN, 509, "提出.bbmodelのfrom/to/origin/rotationから実頂点を求め、v04・v05を同じTポーズ・正投影・縮尺・照明・床線で描画。全身・接合・胸・両手の7図版を掲載。画像生成による描き足しは行っていない。", width, 14.5)
    d.wrap(MARGIN, 595, "胸の前面法線と中心、手の名前別の色とラベルは確認用注記。無地図と同じ実形状を使う。原本・図版のSHAはレンダー記録と照合し、このPDFの入力を固定する。", width, 14, color=SECOND)
    items = [
        ("PDF検版", "全10頁を再描画して文字・画像・表・頁順を確認する。最終PDFのSHAと目視結果は proof/pdf-visual-review.json と刊行監査に記録。"),
        ("GitHub固定版", "公開後に固定コミットからPDF・画像・男女原本を取得し、SHAと内容を照合する。公開前の本PDFでは実施済みとは扱わない。"),
        ("Blockbench", "アプリ実開きは未確認。JSON解析・画像描画・GitHub取得は、アプリ内で開く・編集・再保存する検証とは別。"),
    ]
    y = 686
    for i, (label, body) in enumerate(items):
        d.rect((MARGIN, y, PAGE_W - MARGIN, y + 110), PALE if i % 2 == 0 else (1, 1, 1), LINE, .6)
        d.text(MARGIN + 14, y + 13, label, 14.5, True, ACCENT, max_width=164)
        d.wrap(MARGIN + 190, y + 13, body, width - 207, 13.5)
        y += 118
    d.wrap(MARGIN, 1073, "腰の短縮量・女性胸の上昇量と角度・指の移動量・55：45は比較試案。採用確定、リグ・アニメーション制作、MOD実装には進めていない。", width, 13.5, color=SECOND)
    assert len(d.pages) == PAGE_COUNT
    return d


def subset_font(path, text, destination):
    face = TTFont(path, fontNumber=0)
    sub = subset.Subsetter(options=subset.Options(retain_gids=True))
    sub.populate(text=text)
    sub.subset(face)
    face.save(destination)
    face.close()


def render_pdf(layout, models, audit, output, proof_dir):
    with tempfile.TemporaryDirectory(prefix="liferp-v05-fonts-") as tmp:
        fonts = {}
        for name, path in (("regular", REGULAR), ("bold", BOLD)):
            target = Path(tmp) / (name + ".otf")
            subset_font(path, "\n".join(layout.texts), target)
            fonts[name] = target
        doc = fitz.open()
        for ops in layout.pages:
            p = doc.new_page(width=PAGE_W, height=PAGE_H)
            for name, path in fonts.items():
                p.insert_font(fontname="CJK" + name, fontfile=str(path))
            for op in ops:
                kind = op["kind"]
                if kind == "rect":
                    p.draw_rect(fitz.Rect(op["box"]), color=op["stroke"], fill=op["fill"], width=op["width"])
                elif kind == "line":
                    p.draw_line(op["start"], op["end"], color=op["color"], width=op["width"])
                elif kind == "text":
                    p.insert_text((op["x"], op["y"] + op["size"] * .92), op["text"], fontname="CJK" + op["font"], fontsize=op["size"], color=op["color"])
                elif kind == "image":
                    p.insert_image(fitz.Rect(op["box"]), filename=op["path"], keep_proportion=True)
        for p, ops in zip(doc, layout.pages):
            for op in ops:
                if op["kind"] == "link":
                    if op["page"] is not None:
                        p.insert_link({"kind": fitz.LINK_GOTO, "from": fitz.Rect(op["box"]), "page": op["page"], "to": fitz.Point(0, 0)})
                    else:
                        p.insert_link({"kind": fitz.LINK_URI, "from": fitz.Rect(op["box"]), "uri": op["uri"]})
        doc.set_metadata({"title": "LifeRP 01-01 | B-M2 / B-F2 無地素体 v05 比較", "author": "LifeRP design", "subject": "採用前ラフ。v04/v05の腰厚・女性胸の実位置と向き・左右の指順序を提出原本から比較", "keywords": "LifeRP,B-M2,B-F2,v05,T-pose,Blockbench,pre-adoption"})
        doc.set_toc([[1, title, i + 1] for i, title in enumerate(layout.titles)])
        output.parent.mkdir(parents=True, exist_ok=True)
        doc.save(output, garbage=4, deflate=True)
        doc.close()
    proof_dir.mkdir(parents=True, exist_ok=True)
    bounds_failures = []
    pages = []
    with fitz.open(output) as doc:
        assert len(doc) == PAGE_COUNT
        for i, p in enumerate(doc):
            p.get_pixmap(matrix=fitz.Matrix(1.25, 1.25), alpha=False).save(proof_dir / f"page-{i + 1:02d}.png")
            for block in p.get_text("dict")["blocks"]:
                if "lines" not in block:
                    continue
                for line in block["lines"]:
                    for span in line["spans"]:
                        box = fitz.Rect(span["bbox"])
                        if not (0 <= box.x0 and 0 <= box.y0 and box.x1 <= PAGE_W and box.y1 <= PAGE_H):
                            bounds_failures.append({"page": i + 1, "text": span["text"], "box": list(box)})
            pages.append({"page": i + 1, "title": layout.titles[i], "images": len(p.get_images()),
                          "figure_files": [Path(op["path"]).name for op in layout.pages[i] if op["kind"] == "image"],
                          "text_characters": len(p.get_text()), "fonts": [f[3] for f in p.get_fonts()]})
        text = "\n".join(p.get_text() for p in doc)
        for required in ("無地素体", "実開きは未確認", "55：45", "人差し指", "立方体", "採用前", "実箱中心"):
            assert required in text, required
    assert not bounds_failures, bounds_failures
    assert sum(page["images"] for page in pages) == 7
    sheet = Image.new("RGB", (842, 2980), "#dfe6eb")
    for i in range(PAGE_COUNT):
        im = Image.open(proof_dir / f"page-{i + 1:02d}.png").convert("RGB")
        im.thumbnail((421, 596), Image.Resampling.LANCZOS)
        sheet.paste(im, ((i % 2) * 421, (i // 2) * 596))
    sheet.save(proof_dir / "all-pages.png")
    report = {
        "pdf": str(output.relative_to(ROOT)), "pages": PAGE_COUNT, "size_bytes": output.stat().st_size,
        "sha256": sha256(output), "page_format": "A3 portrait", "page_points": [PAGE_W, PAGE_H],
        "fonts": "NotoSansCJKjp Regular/Bold with retained glyph IDs", "rendered_pages": PAGE_COUNT,
        "model_sha256": {c: {v: models[c][v]["sha256"] for v in ("v04", "v05")} for c in models},
        "figure_sha256": {name: sha256(FIG / name) for name in FIGURE_NAMES},
        "numeric_audit_sha256": sha256(V05 / "numeric-audit.json"), "numeric_audit_check_count": audit_count(audit),
        "page_coverage": pages, "text_bounds_failures": bounds_failures,
        "visual_review": "required after generation", "first_review_pages": [2, 3, 4, 5, 6, 7],
        "blockbench_application": "実開き未確認", "github_fixed_commit_retrieval": "公開後に別記録で検証",
    }
    (proof_dir / "pdf-generation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("pdf", "pages", "size_bytes", "sha256", "numeric_audit_check_count")}, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--proof-dir", type=Path, default=Path(tempfile.gettempdir()) / "liferp-b-base-v05-pdf-proof")
    args = parser.parse_args()
    missing = [name for name in FIGURE_NAMES if not (FIG / name).is_file()]
    if missing:
        raise SystemExit("Missing final figures: " + ", ".join(missing))
    models, audit = load_models()
    layout = build_layout(models, audit)
    render_pdf(layout, models, audit, V05 / "review.pdf", args.proof_dir.resolve())


if __name__ == "__main__":
    main()
