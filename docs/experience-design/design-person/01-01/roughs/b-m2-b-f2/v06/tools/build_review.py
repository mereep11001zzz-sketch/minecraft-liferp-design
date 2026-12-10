#!/usr/bin/env python3
"""Build the ten-page v06 review from reopened models and verified figures.

v05 remains read-only. Every numeric caption is measured from the saved models;
the renderer manifest must identify those same model bytes and all seven PNGs.
The fixed breast attachment and the rotated front-face descent are measured separately.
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
V06 = ROOT / "v06"
FIG = V06 / "figures"
SOURCE_COMMIT = "47e2f7b1c6579ebd168a9a75dfb5d09144f73db8"
REPO_URL = "https://github.com/mereep11001zzz-sketch/minecraft-liferp-design"
SOURCE_URL = REPO_URL + "/blob/" + SOURCE_COMMIT + "/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v05/design.md"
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
    "v06-overview.png", "B-M2-before-after.png", "B-F2-before-after.png",
    "pelvis-legs-before-after.png", "pelvis-thigh-depth-before-after.png",
    "B-F2-chest-before-after.png", "hands-preserved.png",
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


def face_center(e, front=True):
    local = (np.array(e["from"], dtype=float) + np.array(e["to"], dtype=float)) / 2
    local[2] = e["from"][2] if front else e["to"][2]
    origin = np.array(e["origin"], dtype=float)
    return origin + rotation(e) @ (local - origin)


def face_centers(models, code, part, front=True, axis=1):
    return [float(face_center(es(models, code, v)[part], front)[axis]) for v in ("v05", "v06")]


def hand_order(elements, side):
    return sorted(FINGERS, key=lambda name: -world_center(elements[f"hand_{side}_{name}"])[1])


def es(models, code, version):
    return models[code][version]["elements"]


def values(models, code, part, field, axis=1):
    return [float(es(models, code, v)[part][field][axis]) for v in ("v05", "v06")]


def lengths(models, code, part, axis=1):
    return [float(dim(es(models, code, v)[part])[axis]) for v in ("v05", "v06")]


def centers(models, code, part, axis=1):
    return [float(world_center(es(models, code, v)[part])[axis]) for v in ("v05", "v06")]


def arrow(pair, digits=4):
    return " → ".join(num(x, digits) for x in pair)


def dims_text(e):
    return " × ".join(num(x) for x in dim(e))


def audit_count(audit):
    return audit.get("total_checks", audit.get("check_count", audit.get("checks_count", "記録済み")))


def load_models():
    audit_path = V06 / "numeric-audit.json"
    audit = json.loads(audit_path.read_text())
    assert audit.get("pass") is True, "The independent v06 numerical audit must pass"
    metrics = json.loads((V06 / "metrics.json").read_text())
    models = {}
    for code in ("B-M2", "B-F2"):
        models[code] = {}
        for version in ("v05", "v06"):
            p = ROOT / version / "models" / f"LifeRP_{code}_plain_base_{version}.bbmodel"
            data = json.loads(p.read_bytes())
            assert all(isinstance(item, str) for item in data.get("outliner", [])), "Nested transforms need separate measurement"
            elements = {e["name"]: e for e in data["elements"]}
            assert len(elements) == (27 if code == "B-M2" else 29)
            models[code][version] = {"path": str(p.relative_to(ROOT)), "sha256": sha256(p), "elements": elements}
        before, after = es(models, code, "v05"), es(models, code, "v06")
        assert np.isclose(dim(after["pelvis"])[1], 1.5)
        assert np.isclose(after["pelvis"]["to"][1] - before["pelvis"]["to"][1], .4)
        assert np.isclose(after["abdomen"]["from"][1], after["pelvis"]["to"][1])
        assert after["abdomen"]["to"] == before["abdomen"]["to"]
        assert before["chest"] == after["chest"] and before["head"] == after["head"]
        for side in ("R", "L"):
            assert hand_order(before, side) == hand_order(after, side) == list(FINGERS)
            for finger in FINGERS:
                assert before[f"hand_{side}_{finger}"] == after[f"hand_{side}_{finger}"]
            t = after[f"leg_{side}_thigh"]
            assert np.isclose(after["pelvis"]["from"][1], t["to"][1])
            assert np.isclose(t["from"][1], before[f"leg_{side}_thigh"]["from"][1])
            assert t["from"][2] == after["pelvis"]["from"][2]
            assert t["to"][2] == after["pelvis"]["to"][2]
            assert np.isclose(dim(t)[0], dim(before[f"leg_{side}_thigh"])[0])
    for item in metrics["models"]:
        for label, version in (("before", "v05"), ("after", "v06")):
            assert item[label + "_sha256"] == models[item["code"]][version]["sha256"]
    for side in ("R", "L"):
        b0, b1 = (es(models, "B-F2", v)[f"breast_{side}"] for v in ("v05", "v06"))
        assert all(b0[key] == b1[key] for key in ("from", "to", "origin"))
        assert np.allclose(face_center(b0, False), face_center(b1, False))
        assert face_center(b1, True)[1] < face_center(b0, True)[1]
        assert np.isclose(b1["rotation"][0], -20)
        assert np.allclose(dim(b1), (2.4, 2.4, 2.4))
    manifest = json.loads((V06 / "render-manifest.json").read_text())
    seen = set()
    for item in manifest["models"]:
        code, version = item["code"], item["version"]
        assert item["sha256"] == models[code][version]["sha256"], "Rendered and delivered models differ"
        seen.add((code, version))
    assert seen == {(code, version) for code in models for version in ("v05", "v06")}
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
        self.text(MARGIN, 1170, "LifeRP 01-01 / B-base v06 / 採用前ラフ・数値は比較試案", 9.5, color=SECOND)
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
    d.start("B-M2 / B-F2 無地素体 v06 の比較", "01  v05 → v06 / 腰を1.5uへ・腰と腿の前後面・胸の追加回転")
    d.text(MARGIN, 111, "全体の方向性と指順を保ち、腰・脚・胸を調整", 21, True, max_width=width)
    d.wrap(MARGIN, 152, "v05を修正元に、腰の高さと位置、太ももの前後の厚み、女性胸2箱の向きを調整する。男女とも同じTポーズで比較。指定寸法を反映した採用前ラフで、採用は未確定。", width, 15.2)
    d.image(FIG / "v06-overview.png", (MARGIN, 230, PAGE_W - MARGIN, 617))
    for y, label, body in (
        (642, "腰・胴・脚", "腰は男女とも縦1.5u、上端を0.4u上げる試案。胸を固定し、胴を下から詰め、太ももを新しい腰下端まで延ばす。"),
        (734, "前後の面", "左右の太ももの奥行きと前面・背面を同じモデルの腰に合わせる。太ももの幅、膝、足裏、全高は維持。"),
        (826, "女性の胸", "v05の付け根と2.4u立方体を保ち、前面を下10°から下20°へ追加回転。胸郭も箱の局所座標も移動しない。"),
    ):
        d.rect((MARGIN, y, PAGE_W - MARGIN, y + 82), PALE)
        d.text(MARGIN + 14, y + 14, label, 17, True, ACCENT)
        d.wrap(MARGIN + 139, y + 13, body, width - 154, 14.2)
    d.text(MARGIN, 938, "最初は2→3頁。腰4頁、前後面5頁、胸6頁、指7頁。", 18, True, max_width=width)
    nav = [(2, "男性全身"), (3, "女性全身"), (4, "腰と脚"), (5, "前後の面"), (6, "女性の胸"), (7, "指順維持")]
    for i, (page, label) in enumerate(nav):
        x = MARGIN + i * width / 6
        d.rect((x, 981, x + width / 6 - 8, 1057), PALE)
        d.text(x + 12, 991, f"{page:02d}", 23, True, ACCENT)
        d.text(x + 12, 1028, label, 12.5, True)
        d.link((x, 981, x + width / 6 - 8, 1057), page=page - 1)
    d.wrap(MARGIN, 1084, "v05と過去資料を保持。v05で直した4手の指順は原本ごと維持し、再配置しない。Blockbenchアプリ実開き・採用確定・MOD実装は未実施。", width, 13.5, color=SECOND)

    for code, label in (("B-M2", "成人男性"), ("B-F2", "成人女性")):
        d.start(f"{code}｜{label}の正面・真横を比較", "02-03  共通Tポーズ・正投影・縮尺・照明・床線 / 胸郭・膝・足裏・全高を維持")
        d.image(FIG / f"{code}-before-after.png", (24, 103, PAGE_W - 24, 793))
        d.text(MARGIN, 812, "腰の上下端と脚の付け根（u・採用前）", 18, True)
        rows = [("測定箇所", "v05", "v06", "差分")]
        for title, pair in (
            ("腰の縦の厚み", lengths(models, code, "pelvis")),
            ("腰上端 = 胴下端 Y", values(models, code, "pelvis", "to")),
            ("腰下端 = 太もも上端 Y", values(models, code, "pelvis", "from")),
            ("太ももの長さ", lengths(models, code, "leg_R_thigh")),
        ):
            rows.append((title, num(pair[0]), num(pair[1]), signed(pair[1] - pair[0])))
        d.table(846, [290, 160, 160, width - 610], rows, 37, 13.5)
        e = es(models, code, "v06")
        d.wrap(MARGIN, 1051, f"腰の幅×高さ×奥行きは {dims_text(e['pelvis'])}u。胴は{arrow(lengths(models, code, 'abdomen'))}uへ短縮。膝Y={num(e['leg_R_thigh']['from'][1])}、足裏Y=0、全高{num(e['head']['to'][1])}uはv05から不変。", width, 13.8, color=SECOND)
        d.text(MARGIN, 1121, "保存原本の実頂点から描画。上端を+0.4u、腰の高さを1.5uとした比較試案。", 12.8, color=SECOND, max_width=width)

    d.start("腰・胴・太もも・膝・足裏の接続", "04  腰高1.5u・上端+0.4u / 胴は下から短縮・太もも上端を延長")
    d.image(FIG / "pelvis-legs-before-after.png", (24, 104, PAGE_W - 24, 873))
    rows = [("境目・寸法（u）", "男性 v05 → v06", "女性 v05 → v06")]
    for title, part, field in (("腰上端 = 胴下端 Y", "pelvis", "to"), ("腰下端 = 太もも上端 Y", "pelvis", "from"), ("太もも下端 = 膝Y", "leg_R_thigh", "from")):
        rows.append((title, *[arrow(values(models, c, part, field)) for c in ("B-M2", "B-F2")]))
    d.table(889, [275, (width - 275) / 2, (width - 275) / 2], rows, 40, 13.5)
    d.wrap(MARGIN, 1073, "腰と胴、腰と左右太ももの上下の隙間は0u。太もも上端の延長は男性+1.1u・女性+0.9u。胸本体、膝、すね、足、全高、片脚3箱構成を保つ。", width, 14, color=SECOND)

    d.start("真横で腰と太ももの前後面を合わせる", "05  前方−Z・後方+Z / 腰と太ももの境で前後の段差・隙間を確認")
    d.image(FIG / "pelvis-thigh-depth-before-after.png", (24, 107, PAGE_W - 24, 585))
    d.text(MARGIN, 607, "左右共通：前後面の座標と奥行き（u）", 18, True, ACCENT)
    rows = [("測定箇所", "男性 v05 → v06", "女性 v05 → v06")]
    for title, part, kind, axis in (
        ("腰の前面Z", "pelvis", "from", 2), ("太ももの前面Z", "leg_R_thigh", "from", 2),
        ("腰の背面Z", "pelvis", "to", 2), ("太ももの背面Z", "leg_R_thigh", "to", 2),
        ("腰の奥行き", "pelvis", "length", 2), ("太ももの奥行き", "leg_R_thigh", "length", 2),
        ("太ももの幅", "leg_R_thigh", "length", 0),
    ):
        pairs = [lengths(models, c, part, axis) if kind == "length" else values(models, c, part, kind, axis) for c in ("B-M2", "B-F2")]
        rows.append((title, *[arrow(pair) for pair in pairs]))
    d.table(643, [270, (width - 270) / 2, (width - 270) / 2], rows, 41, 13.5)
    d.wrap(MARGIN, 997, "v06は左右の太ももを腰と前後同寸にし、付け根の前面・背面の段差を0uにする。横幅と膝の高さは維持。腰・太ももの選択表示は、保存Tポーズの同じ箱を使う補助図。", width, 14, color=SECOND)
    d.wrap(MARGIN, 1090, "すね・足の箱は変更しない。ここで確認する前後面の一致は、腰と太ももの付け根の関係。", width, 12.5, color=SECOND)

    d.start("B-F2｜付け根を固定し、胸の前側を下げる", "06  真横・斜め前 / 胸郭と2.4u立方体を維持 / 追加10°の下向き回転")
    d.image(FIG / "B-F2-chest-before-after.png", (24, 103, PAGE_W - 24, 791))
    b0, b1 = (es(models, "B-F2", v)["breast_R"] for v in ("v05", "v06"))
    cp = centers(models, "B-F2", "breast_R")
    pp = values(models, "B-F2", "breast_R", "origin")
    fp = face_centers(models, "B-F2", "breast_R", True)
    rows = [("左右共通（u・試案）", "v05", "v06", "変化"),
            ("付け根中心 = 支点Y", num(pp[0]), num(pp[1]), "0・固定"),
            ("前面中心Y", num(fp[0]), num(fp[1]), signed(fp[1] - fp[0])),
            ("前面法線の仰角", "下10°", "下20°", "X回転 -10° → -20°"),
            ("立方体の1辺", num(dim(b0)[0]), num(dim(b1)[0]), "寸法は維持")]
    d.table(811, [242, 150, 150, width - 542], rows, 40, 13)
    d.wrap(MARGIN, 1037, f"付け根は左右ともY={num(pp[1], 9)}、Z=-0.9uで固定。from/to/originを変えず、X回転だけ変更した。前面中心は{signed(fp[1] - fp[0], 6)}u下がる。", width, 13.5, color=SECOND)
    d.wrap(MARGIN, 1103, f"実箱中心Yも回転の結果として{signed(cp[1] - cp[0], 6)}u変わる。箱全体を下へ移動した値ではない。胸郭との立体交差を原本で確認。", width, 12.3, color=SECOND)

    d.start("男女4手｜v05の指順と形状をそのまま維持", "07  親指→人差し指→中指→薬指→小指 / 掌・前腕も不変")
    d.image(FIG / "hands-preserved.png", (24, 103, PAGE_W - 24, 823))
    d.text(MARGIN, 844, "保存原本の名前と実座標を照合", 18, True, ACCENT)
    rows = [("手（本人基準）", "v05：上から", "v06：上から")]
    order_text = "親 → 人 → 中 → 薬 → 小"
    for code, label in (("B-M2", "男性"), ("B-F2", "女性")):
        for side, side_ja in (("R", "右手"), ("L", "左手")):
            assert hand_order(es(models, code, "v05"), side) == hand_order(es(models, code, "v06"), side)
            rows.append((f"{label} {side_ja}", order_text, order_text))
    d.table(879, [210, (width - 210) / 2, (width - 210) / 2], rows, 40, 13.5)
    d.wrap(MARGIN, 1100, "名前・UUID・箱の座標・支点・回転を含め、指と手・腕の要素辞書がv05と一致。識別色は確認用の図の注記で、提出原本は無地。", width, 12.5, color=SECOND)

    d.start("変更値と固定した寸法を原本で確認", "08  v05 → v06 / 16u＝1m・1ブロック＝1m / すべて採用前の比較値")
    d.text(MARGIN, 113, "腰・胴・脚（幅・高さ・奥行きはu）", 19, True, ACCENT)
    rows = [("項目", "男性 B-M2", "女性 B-F2")]
    for title, part, kind, axis in (
        ("腰の幅", "pelvis", "length", 0), ("腰の縦の厚み", "pelvis", "length", 1),
        ("腰の奥行き", "pelvis", "length", 2), ("腰上端Y", "pelvis", "to", 1),
        ("腰下端Y", "pelvis", "from", 1), ("胴の長さ", "abdomen", "length", 1),
        ("太ももの長さ", "leg_R_thigh", "length", 1), ("太ももの幅", "leg_R_thigh", "length", 0),
        ("太ももの奥行き", "leg_R_thigh", "length", 2), ("膝Y", "leg_R_thigh", "from", 1),
        ("足裏Y", "leg_R_foot", "from", 1), ("全高", "head", "to", 1),
    ):
        pairs = [lengths(models, c, part, axis) if kind == "length" else values(models, c, part, kind, axis) for c in ("B-M2", "B-F2")]
        rows.append((title, *[arrow(pair) for pair in pairs]))
    d.table(151, [286, (width - 286) / 2, (width - 286) / 2], rows, 36, 13.5)
    d.text(MARGIN, 647, "女性の胸：固定した付け根と回転の結果", 18, True, ACCENT)
    rows = [("測る対象", "v05 → v06"),
            ("付け根中心 = 支点Y", arrow(pp, 6) + "（固定）"),
            ("前面中心Y", arrow(fp, 6) + f"（{signed(fp[1]-fp[0], 6)}u）"),
            ("実箱中心Y", arrow(cp, 6) + f"（{signed(cp[1]-cp[0], 6)}u）"),
            ("前面法線 / X回転", "下10° → 下20° / -10° → -20°")]
    d.table(683, [286, width - 286], rows, 38, 12.7)
    d.rect((MARGIN, 905, PAGE_W - MARGIN, 1120), PALE)
    d.text(MARGIN + 15, 921, "固定したものと編集支点", 18, True, ACCENT)
    d.wrap(MARGIN + 15, 959, "頭・首・胸郭・肩・上腕・前腕・掌・全指・すね・足はv05と同じ。腰の幅と奥行き、太ももの幅、膝・足裏・全高、胸2立方体の寸法と付け根も維持。", width - 30, 14)
    d.wrap(MARGIN + 15, 1033, "腰の編集支点は新しい箱の中心Y（男14.05／女13.45）へ。太もも支点は新上端、胴の支点は不変。静止原本の編集用で、可動リグの採用ではない。腕55：45も継続試案。", width - 30, 13.5)

    d.start("修正範囲・独立検査・レビュー待ち", "09  静止原本の要件、目視検版、採用判断を分けて管理")
    d.text(MARGIN, 113, "変更する箱を限定し、他の形状は維持", 19, True, ACCENT)
    d.wrap(MARGIN, 153, "男性は腰・胴・左右太ももの4箱、女性はそれに左右の胸2箱を加えた6箱を修正する。名前・UUIDと箱の構成を維持し、全体を作り直さない。", width, 14.5)
    rows = [("部位", "今回の修正・維持")]
    rows += [
        ("腰・胴", "腰高1.5u・上端+0.4u。胸を固定し、胴の下端を上げる。"),
        ("左右太もも", "上端を新腰下端へ。前後面を腰に揃え、幅・膝は固定。"),
        ("女性の胸2箱", "付け根と局所座標を保ち、下向き回転だけを10°追加。"),
        ("指・掌・腕", "v05の全要素を維持。4手の指順は親→人→中→薬→小。"),
    ]
    d.table(245, [180, width - 180], rows, 46, 13.2)
    d.wrap(MARGIN, 503, "腰の上端+0.4uと女性胸の追加10°は比較用試案。腰高1.5u・前後面一致を含め、この素体の見た目や標準寸法としての採用はまだ決めていない。", width, 14, color=SECOND)
    d.text(MARGIN, 610, "今回の確認と、未確認の範囲", 19, True, ACCENT)
    items = [
        ("原本の数値", f"独立監査{audit_count(audit)}項目が合格。腰・胴・太ももの接合、前後面一致、胸付け根と前面法線・立体交差、4手の指順と不変を確認。"),
        ("見た目の判断", "腰の薄さと位置、脚の伸び、真横の腰と腿の面、女性胸の向き・接続を比較する。数値が一致しても見た目の採用は未確定。"),
        ("実アプリ・動作", "Blockbenchアプリ実開きは未確認。可動リグ・アニメーション・把持・着座・MOD実機は対象外。"),
        ("他の設計への反映", "標準寸法の採用、他冊全体の影響照合は未完了。服・家具・乗り物などへv06の試案寸法を確定値として適用しない。"),
    ]
    y = 651
    for i, (label, body) in enumerate(items):
        d.rect((MARGIN, y, PAGE_W - MARGIN, y + 105), PALE if i % 2 == 0 else (1, 1, 1), LINE, .6)
        d.text(MARGIN + 14, y + 13, label, 14.5, True, ACCENT, max_width=170)
        d.wrap(MARGIN + 196, y + 12, body, width - 212, 13.5)
        y += 112

    d.start("修正元・画像の根拠・保存後の確認", "10  v05を保持 / 原本解析・PDF検版・GitHub取得・実アプリを別管理")
    d.text(MARGIN, 113, "直接の修正元：固定版v05の男女原本", 19, True)
    d.text(MARGIN, 151, SOURCE_COMMIT, 12.5, color=ACCENT)
    d.link((MARGIN, 145, MARGIN + 420, 174), uri=SOURCE_URL)
    d.wrap(MARGIN, 189, "v06を新しい版へ追加し、v05の原本・画像・PDF・検版記録を保持する。v04以前と既存30頁版も上書きしない。指順の修正済み状態はv05から引き継ぐ。", width, 14.5)
    d.text(MARGIN, 270, "比較に用いた原本SHA-256", 18, True, ACCENT)
    y = 309
    for code in ("B-M2", "B-F2"):
        for version in ("v05", "v06"):
            d.text(MARGIN, y, f"{code}  {version}", 12.8, True, SECOND)
            d.text(MARGIN + 110, y, models[code][version]["sha256"], 10.7, color=SECOND, max_width=width - 110)
            y += 34
    d.text(MARGIN, 469, "モデル由来の比較7図版", 18, True, ACCENT)
    d.wrap(MARGIN, 509, "提出.bbmodelのfrom/to/origin/rotationから実頂点を求め、v05・v06を同じTポーズ・正投影・縮尺・照明・床線で描画。全身・接合・前後面・胸・指の7図版を掲載。画像生成による描き足しは行っていない。", width, 14.5)
    d.wrap(MARGIN, 595, "胸の付け根・前面中心・法線、腰と腿の面線、指名別の色とラベルは確認用注記。無地図と同じ実形状を使う。原本・図版のSHAはレンダー記録と照合し、PDFの入力を固定する。", width, 14, color=SECOND)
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
    d.wrap(MARGIN, 1073, "腰の高さ・上昇量・太ももの奥行き・女性胸の角度・55：45は採用前の比較値。採用確定、リグ・アニメーション制作、MOD実装には進めていない。", width, 13.5, color=SECOND)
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
    with tempfile.TemporaryDirectory(prefix="liferp-v06-fonts-") as tmp:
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
        doc.set_metadata({"title": "LifeRP 01-01 | B-M2 / B-F2 無地素体 v06 比較", "author": "LifeRP design", "subject": "採用前ラフ。v05/v06の腰高・腰と太ももの前後面・付け根固定の女性胸回転を提出原本から比較", "keywords": "LifeRP,B-M2,B-F2,v06,T-pose,Blockbench,pre-adoption"})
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
        "model_sha256": {c: {v: models[c][v]["sha256"] for v in ("v05", "v06")} for c in models},
        "figure_sha256": {name: sha256(FIG / name) for name in FIGURE_NAMES},
        "numeric_audit_sha256": sha256(V06 / "numeric-audit.json"), "numeric_audit_check_count": audit_count(audit),
        "page_coverage": pages, "text_bounds_failures": bounds_failures,
        "visual_review": "required after generation", "first_review_pages": [2, 3, 4, 5, 6, 7],
        "blockbench_application": "実開き未確認", "github_fixed_commit_retrieval": "公開後に別記録で検証",
    }
    (proof_dir / "pdf-generation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("pdf", "pages", "size_bytes", "sha256", "numeric_audit_check_count")}, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--proof-dir", type=Path, default=Path(tempfile.gettempdir()) / "liferp-b-base-v06-pdf-proof")
    args = parser.parse_args()
    missing = [name for name in FIGURE_NAMES if not (FIG / name).is_file()]
    if missing:
        raise SystemExit("Missing final figures: " + ", ".join(missing))
    models, audit = load_models()
    layout = build_layout(models, audit)
    render_pdf(layout, models, audit, V06 / "review.pdf", args.proof_dir.resolve())


if __name__ == "__main__":
    main()
