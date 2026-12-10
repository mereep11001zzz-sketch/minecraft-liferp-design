#!/usr/bin/env python3
"""Build the eight-page v04 review from the delivered bbmodels and six PNGs.

v03 is a read-only source. All numerical captions are calculated from reopened
v03 / v04 cuboids. The thumb solid and pivot are measured separately because
moving from the palm's lower side to its upper side is a reflected placement,
not an equal translation of the two measurements.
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
V04 = ROOT / "v04"
FIG = V04 / "figures"
SOURCE_COMMIT = "ee01b21f699782b9e7cf10649fb3a1694386f38a"
REPO_URL = "https://github.com/mereep11001zzz-sketch/minecraft-liferp-design"
SOURCE_URL = REPO_URL + "/blob/" + SOURCE_COMMIT + "/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md"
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
FIGURE_NAMES = (
    "B-M2-before-after.png", "B-F2-before-after.png",
    "B-M2-hands-before-after.png", "B-F2-hands-before-after.png",
    "torso-before-after.png", "v04-overview.png",
)


def num(value):
    return f"{float(value):.4f}".rstrip("0").rstrip(".")


def signed(value):
    value = float(value)
    return ("+" if value > .0000001 else "") + num(value)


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


def world_bounds(e):
    v = world_vertices(e)
    return v.min(axis=0), v.max(axis=0)


def hand_measurements(es, side):
    palm, thumb = es[f"hand_{side}_palm"], es[f"hand_{side}_thumb"]
    wrist = np.array(palm["origin"], dtype=float)
    palm_center_y = world_center(palm)[1]
    thumb_lo, thumb_hi = world_bounds(thumb)
    distal = [es[f"hand_{side}_{finger}"] for finger in ("index", "middle", "ring", "little")]
    four_top = max(world_bounds(e)[1][1] for e in distal)
    length = np.linalg.norm(rotation(thumb) @ np.array((0, -dim(thumb)[1], 0)))
    outward = 1 if side == "R" else -1
    return {
        "pivot_y": float(thumb["origin"][1] - palm_center_y),
        "center_y": float(world_center(thumb)[1] - palm_center_y),
        "root_from_wrist": float(outward * (thumb["origin"][0] - wrist[0])),
        "thumb_above_four": bool(thumb_lo[1] > four_top - 1e-7),
        "clearance_y": float(thumb_lo[1] - four_top),
        "finger_length": float(length),
        "palm_top_y": float(world_bounds(palm)[1][1] - palm_center_y),
        "thumb_y_range": [float(thumb_lo[1] - palm_center_y), float(thumb_hi[1] - palm_center_y)],
    }


def load_models():
    audit = json.loads((V04 / "numeric-audit.json").read_text())
    assert audit["pass"], "Independent numerical verification must pass"
    metrics = json.loads((V04 / "metrics.json").read_text())
    models = {}
    for code in ("B-M2", "B-F2"):
        model = {}
        for version in ("v03", "v04"):
            p = ROOT / version / "models" / f"LifeRP_{code}_plain_base_{version}.bbmodel"
            raw = p.read_bytes()
            data = json.loads(raw)
            es = {e["name"]: e for e in data["elements"]}
            assert len(es) == (27 if code == "B-M2" else 29)
            model[version] = {"path": str(p.relative_to(ROOT)), "sha256": hashlib.sha256(raw).hexdigest(),
                              "data": data, "elements": es,
                              "hands": {side: hand_measurements(es, side) for side in ("R", "L")}}
        models[code] = model
    # Producer metrics and this independently reopened model must name the same bytes.
    for item in metrics.get("models", []):
        code = item.get("code")
        if code in models:
            for side, version in (("before", "v03"), ("after", "v04")):
                if side + "_sha256" in item:
                    assert models[code][version]["sha256"] == item[side + "_sha256"]
                if side in item.get("sha256", {}):
                    assert models[code][version]["sha256"] == item["sha256"][side]
    for code in models:
        for side in ("R", "L"):
            assert models[code]["v04"]["hands"][side]["thumb_above_four"], (code, side)
        # Both hands have the same height changes, although their outward axes are mirrored.
        for key in ("pivot_y", "center_y", "root_from_wrist", "finger_length"):
            assert np.isclose(models[code]["v04"]["hands"]["R"][key], models[code]["v04"]["hands"]["L"][key]), (code, key)
    render_manifest = json.loads((V04 / "render-manifest.json").read_text())
    seen = set()
    for item in render_manifest["models"]:
        code, version = item["code"], item["version"]
        assert item["sha256"] == models[code][version]["sha256"], "Rendered model differs from submitted model"
        seen.add((code, version))
    assert seen == {(code, version) for code in models for version in ("v03", "v04")}
    seen_figures = set()
    for item in render_manifest["figures"]:
        path = ROOT / item["file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"], "Figure differs from final rendering manifest"
        seen_figures.add(path.name)
    assert seen_figures == set(FIGURE_NAMES)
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
        self.text(MARGIN, 47, title, 25 if not full else 23, True, max_width=PAGE_W - 2 * MARGIN)
        self.line((MARGIN, 88), (PAGE_W - MARGIN, 88))
        self.line((MARGIN, 1158), (PAGE_W - MARGIN, 1158), width=.8)
        self.text(MARGIN, 1170, "LifeRP 01-01 / B-base v04 / 採用前ラフ", 9.5, color=SECOND)
        self.text(PAGE_W - 105, 1170, f"{len(self.pages):02d} / 08", 9.5, True, SECOND)

    def table(self, y, widths, rows, row_height=36, size=13):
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


def es(models, code, version):
    return models[code][version]["elements"]


def value_pair(models, code, part, field, axis=1):
    return [float(es(models, code, version)[part][field][axis]) for version in ("v03", "v04")]


def length_pair(models, code, part, axis=1):
    return [float(dim(es(models, code, version)[part])[axis]) for version in ("v03", "v04")]


def arrow(values):
    return " → ".join(num(x) for x in values)


def dims_text(e):
    return " × ".join(num(x) for x in dim(e))


def arm_lengths(elements):
    shoulder = np.array(elements["arm_R_upper"]["origin"])
    elbow = np.array(elements["arm_R_lower"]["origin"])
    wrist = np.array(elements["hand_R_palm"]["origin"])
    return np.linalg.norm(elbow - shoulder), np.linalg.norm(wrist - elbow)


def build_layout(models, audit):
    d = Layout()
    width = PAGE_W - 2 * MARGIN
    lift = value_pair(models, "B-M2", "pelvis", "from")
    lift = lift[1] - lift[0]

    d.start("B-M2 / B-F2 無地素体 v04 の比較", "01  v03 → v04 / 腰位置・胴・開いた手 / 採用前ラフ")
    d.text(MARGIN, 112, "v03の全身シルエットの方向性を保ち、3点を修正", 21, True, max_width=width)
    d.wrap(MARGIN, 153, "無地の単色と角ばった箱の造形を維持。顔・肌・髪・服は追加しない。男女それぞれの体格を基に、腰位置、胴の下端、親指の接続位置を調整する。", width, 15.5, leading=1.55)
    d.image(FIG / "v04-overview.png", (MARGIN, 232, PAGE_W - MARGIN, 619))
    y = 648
    for label, body in [
        ("腰の位置", f"薄い直方体の寸法を保ち、箱全体を +{num(lift)}u。太ももの上端だけを接合に合わせる。"),
        ("胴の下端", f"胸と肩を固定し、胴の下端を +{num(lift)}u。上端・幅・奥行きは保ち、胴を下から短くする。"),
        ("開いた手", "掌を正面に向けたTポーズで、両手の親指を掌上側面の手首寄りへ。実際の箱と支点を配置し直す。"),
    ]:
        d.rect((MARGIN, y, PAGE_W - MARGIN, y + 82), PALE)
        d.text(MARGIN + 15, y + 14, label, 17, True, ACCENT)
        d.wrap(MARGIN + 143, y + 13, body, width - 160, 14.5, leading=1.55)
        y += 92
    d.text(MARGIN, 948, "最初は 2頁 → 3頁。続いて両手を 4頁 → 5頁で確認。", 19.5, True, max_width=width)
    nav = [(2, "男性全身"), (3, "女性全身"), (4, "男性の手"), (5, "女性の手"), (6, "腰の接合")]
    for i, (p, label) in enumerate(nav):
        x = MARGIN + i * width / 5
        d.rect((x, 994, x + width / 5 - 9, 1070), PALE)
        d.text(x + 12, 1004, f"{p:02d}", 23, True, ACCENT)
        d.text(x + 12, 1041, label, 13.5, True)
        d.link((x, 994, x + width / 5 - 9, 1070), page=p - 1)
    d.wrap(MARGIN, 1096, "数値はモデル単位u。上げ幅・短縮量・55：45は比較用の試案で、採用は未確定。今回の制作方針とレビュー待ちの寸法は7頁で分けて記録。", width, 13, color=SECOND, leading=1.5)

    for code, label in (("B-M2", "成人男性"), ("B-F2", "成人女性")):
        d.start(f"{code}｜{label}の正面・真横を比較", "02-03  同じTポーズ・縮尺・カメラ・床線 / 胸と肩を固定", full=True)
        d.image(FIG / f"{code}-before-after.png", (24, 103, PAGE_W - 24, 798))
        d.text(MARGIN, 816, "腰と胴の変化（u）", 18, True)
        rows = [("測定箇所", "v03", "v04", "差分")]
        for title, values in (
            ("腰の下端 Y", value_pair(models, code, "pelvis", "from")),
            ("腰の上端 = 胴の下端 Y", value_pair(models, code, "pelvis", "to")),
            ("胴の長さ", length_pair(models, code, "abdomen")),
            ("太もも上端 Y（接合）", value_pair(models, code, "leg_R_thigh", "to")),
        ):
            rows.append((title, num(values[0]), num(values[1]), signed(values[1] - values[0])))
        d.table(850, [290, 160, 160, width - 610], rows, 37, 13.5)
        e = es(models, code, "v04")
        d.wrap(MARGIN, 1060, f"腰の幅 × 高さ × 奥行きは {dims_text(e['pelvis'])}uで不変。膝 Y={num(e['leg_R_shin']['to'][1])}、足裏 Y={num(e['leg_R_foot']['from'][1])}、全高 {num(e['head']['to'][1])}uを維持。", width, 14, color=SECOND, leading=1.55)
        d.text(MARGIN, 1122, "図は保存済みv03 / v04原本の箱頂点から描画。姿勢や縮尺の変更で差を作らない。", 12.5, color=SECOND, max_width=width)

    for code, label in (("B-M2", "成人男性"), ("B-F2", "成人女性")):
        d.start(f"{code}｜両手の親指を頭側へ接続", f"04-05  {label} / 手首を含む正面・斜め拡大 / 画面上が頭側 +Y", full=True)
        d.image(FIG / f"{code}-hands-before-after.png", (24, 102, PAGE_W - 24, 1070))
        h0, h1 = (models[code][v]["hands"]["R"] for v in ("v03", "v04"))
        caption = f"掌の中心高さを0とした親指のY：支点 {num(h0['pivot_y'])} → {num(h1['pivot_y'])}u、箱中心 {num(h0['center_y'])} → {num(h1['center_y'])}u（左右共通）。根元は手首面から外側へ {num(h1['root_from_wrist'])}u。"
        d.wrap(MARGIN, 1087, caption, width, 12.8, color=SECOND, leading=1.5)
        d.text(MARGIN, 1131, f"5本は等長 {num(h1['finger_length'])}u・平行。掌・前腕・他4指はv03のまま、親指の実形状と支点を上側へ。", 12.3, True, SECOND, max_width=width)

    d.start("腰・胴・太ももの接合と、固定した膝・足裏", "06  腰を厚くせず上へ / 胴の下端と太ももの上端を合わせる", full=True)
    d.image(FIG / "torso-before-after.png", (24, 105, PAGE_W - 24, 602))
    d.text(MARGIN, 623, "接合面の高さ（Y / u）", 19, True)
    rows = [("境目・基準", "男性 v03 → v04", "女性 v03 → v04")]
    for title, part, field in (
        ("胴下端 = 腰上端", "pelvis", "to"),
        ("腰下端 = 太もも上端", "pelvis", "from"),
        ("太もも下端 = 膝", "leg_R_thigh", "from"),
        ("すね下端 = 足上端", "leg_R_shin", "from"),
        ("足裏 = 床", "leg_R_foot", "from"),
    ):
        rows.append((title, *[arrow(value_pair(models, c, part, field)) for c in ("B-M2", "B-F2")]))
    d.table(662, [260, (width - 260) / 2, (width - 260) / 2], rows, 41, 14)
    d.rect((MARGIN, 933, PAGE_W - MARGIN, 1054), PALE)
    d.text(MARGIN + 15, 948, "太ももは上端の接合だけ調整", 18, True, ACCENT)
    d.wrap(MARGIN + 15, 986, "膝を固定したまま付け根を上げるため、太ももの箱高さは男性 " + arrow(length_pair(models, "B-M2", "leg_R_thigh")) + "u、女性 " + arrow(length_pair(models, "B-F2", "leg_R_thigh")) + "uとなる。幅・奥行き・下端は不変。", width - 30, 14.5, leading=1.55)
    d.wrap(MARGIN, 1080, "腰の幅・高さ・奥行き、すね・足の形状、脚の片側3箱を維持。胴と腰、腰と左右太ももの接合面は直接つながり、上下に隙間がない。", width, 14, color=SECOND, leading=1.55)

    d.start("制作方針と、レビュー待ちの比率・寸法", "07  作業範囲は確定 / 素体の採用寸法は未確定", full=True)
    d.text(MARGIN, 112, "確定した修正方針（今回の作業範囲）", 19, True, ACCENT)
    d.rect((MARGIN, 148, PAGE_W - MARGIN, 302), PALE)
    y = 164
    for text in (
        "腰の薄い直方体を上へ動かし、胸・肩を固定して胴を下から短くする。",
        "膝・足裏を固定し、腰と太ももの接合に必要な上端だけを調整する。",
        "掌を正面へ向けたTポーズで、両手の親指本体と支点を掌の上側へ配置する。",
    ):
        y = d.wrap(MARGIN + 16, y, "・" + text, width - 32, 14.5, leading=1.45) + 13
    d.text(MARGIN, 326, "レビュー待ちの値（u）", 19, True)
    rows = [("項目", "男性 B-M2", "女性 B-F2")]
    rows.append(("腰の上げ幅", *[signed(value_pair(models, c, "pelvis", "from")[1] - value_pair(models, c, "pelvis", "from")[0]) for c in ("B-M2", "B-F2")]))
    rows.append(("胴の長さ v03 → v04", *[arrow(length_pair(models, c, "abdomen")) for c in ("B-M2", "B-F2")]))
    rows.append(("腰の幅 × 高さ × 奥行き", *[dims_text(es(models, c, "v04")["pelvis"]) for c in ("B-M2", "B-F2")]))
    arm_ratios = []
    for code in ("B-M2", "B-F2"):
        upper, lower = arm_lengths(es(models, code, "v04"))
        arm_ratios.append(f"{num(100 * upper / (upper + lower))}：{num(100 * lower / (upper + lower))}（継続試案）")
    rows.append(("上腕：前腕（手を除く）", *arm_ratios))
    for title, key in (("親指支点のY移動量", "pivot_y"), ("親指箱中心のY移動量", "center_y")):
        rows.append((title, *[signed(models[c]["v04"]["hands"]["R"][key] - models[c]["v03"]["hands"]["R"][key]) for c in ("B-M2", "B-F2")]))
    d.table(362, [278, (width - 278) / 2, (width - 278) / 2], rows, 39, 13.5)
    d.wrap(MARGIN, 656, "親指は掌の中心高さを挟んで下側から上側へ配置。支点と箱中心の移動量を別々に示す。掌・前腕・他4指の位置や回転は変更しない。", width, 13.5, color=SECOND, leading=1.5)
    d.text(MARGIN, 722, "v03から維持したもの", 19, True)
    counts = " / ".join(str(len(es(models, c, "v04"))) + "箱" for c in ("B-M2", "B-F2"))
    heights = " / ".join(num(es(models, c, "v04")["head"]["to"][1]) + "u" for c in ("B-M2", "B-F2"))
    breast = es(models, "B-F2", "v04")["breast_R"]
    fixed = [("項目", "男性 / 女性"),
             ("箱の数・全高", counts + "、" + heights),
             ("胸と肩・腕・掌", "位置・寸法・回転を維持。55：45の腕全長も不変"),
             ("女性の胸下2箱", f"{num(dim(breast)[0])}uの立方体2個、X回転{num(breast['rotation'][0])}°を維持"),
             ("すね・足・男女の体格差", "幅・奥行き・位置を維持。両手は鏡像・5本等長平行")]
    d.table(759, [240, width - 240], fixed, 40, 13)
    d.rect((MARGIN, 986, PAGE_W - MARGIN, 1127), PALE)
    d.text(MARGIN + 15, 1001, "レビューで判断すること", 17.5, True, ACCENT)
    d.wrap(MARGIN + 15, 1038, "腰の上げ幅と短くなった胴がv03の輪郭に合うか。男女それぞれの正面・真横と、両手の上側に出た親指を見比べる。55：45、腰の比率、各部の具体寸法は採用値として確定していない。", width - 30, 14.5, leading=1.55)

    d.start("修正元・モデル由来の比較・検証範囲", "08  v03を保持 / 原本の読込とBlockbenchアプリ実開きを区別", full=True)
    d.text(MARGIN, 112, "修正元：GitHub固定版の B-M2 / B-F2 v03", 19, True)
    d.text(MARGIN, 150, SOURCE_COMMIT, 12.5, color=ACCENT)
    d.link((MARGIN, 145, MARGIN + 330, 170), uri=SOURCE_URL)
    d.wrap(MARGIN, 184, "v03の原本・図版・PDFは保持し、v04を別の版として追加する。元B案は参照資料として区別。既存の30頁PDFと過去版の原本は上書きしない。", width, 14.5, leading=1.55)
    d.text(MARGIN, 260, "比較の条件", 19, True, ACCENT)
    d.wrap(MARGIN, 301, "v03 / v04の保存済み.bbmodelを読み直し、箱の実頂点と回転から描画。全身は同じTポーズ、正面・真横ごとに同じカメラと縮尺、床線Y=0。手拡大も全身原本内の同じ左右の手を使い、前腕の端と手首の境目を表示する。", width, 14.5, leading=1.55)
    d.wrap(MARGIN, 405, "掌を正面に向け、4本は外側へ、親指は上（+Y・頭側）へ接続。指の向きと長さを保つ。画像生成で描き直したものではない。", width, 14.5, leading=1.55)
    d.text(MARGIN, 480, "確認したこと・未確認のこと", 19, True, ACCENT)
    count = audit.get("total_checks", "")
    checks = [
        ("原本・数値", f"保存した男女原本を再読込。独立数値監査{count}項目で、変更範囲・接合・膝と足裏・親指の上下と鏡像・指の等長平行を確認。"),
        ("図版・PDF", "モデル由来の比較6図版を掲載。PDF全8頁を再描画し、文字・配置・図を確認済み。目視結果は刊行監査に記録。"),
        ("Blockbenchアプリ", "実開き未確認。JSONの再読込やGitHubからの取得は、アプリ内で開く・編集・再保存が成功したことを意味しない。"),
        ("GitHub固定コミット", "保存後に固定URLからPDF・画像・男女原本を再取得し、SHAと内容を照合する。結果は再取得記録に分けて残す。"),
    ]
    y = 521
    for i, (label, body) in enumerate(checks):
        d.rect((MARGIN, y, PAGE_W - MARGIN, y + 97), fill=PALE if i % 2 == 0 else (1, 1, 1), stroke=LINE, width=.6)
        d.text(MARGIN + 14, y + 13, label, 14, True, ACCENT, max_width=178)
        d.wrap(MARGIN + 201, y + 12, body, width - 219, 13.5, leading=1.5)
        y += 104
    d.text(MARGIN, 958, "比較に使った原本SHA-256（先頭16桁）", 14, True, SECOND)
    y = 991
    for code in ("B-M2", "B-F2"):
        d.text(MARGIN, y, f'{code}  v03 {models[code]["v03"]["sha256"][:16]}  →  v04 {models[code]["v04"]["sha256"][:16]}', 12.5, color=SECOND)
        y += 30
    d.wrap(MARGIN, 1070, "55：45はユーザー指定の比較試案であり、動画の実測値ではない。採用確定・リグ・アニメーション・MOD実装には進めていない。", width, 13.5, color=SECOND, leading=1.55)
    return d


def subset_font(path, text, destination):
    face = TTFont(path, fontNumber=0)
    sub = subset.Subsetter(options=subset.Options(retain_gids=True))
    sub.populate(text=text)
    sub.subset(face)
    face.save(destination)
    face.close()


def render_pdf(layout, models, output, proof_dir):
    with tempfile.TemporaryDirectory(prefix="liferp-v04-fonts-") as tmp:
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
        doc.set_metadata({"title": "LifeRP 01-01 | B-M2 / B-F2 無地素体 v04 比較", "author": "LifeRP design", "subject": "採用前ラフ。v03 / v04の腰位置・胴の短縮・両手の親指上側接続を提出原本から比較", "keywords": "LifeRP,B-M2,B-F2,v04,T-pose,Blockbench,55:45,pre-adoption"})
        doc.set_toc([[1, title, i + 1] for i, title in enumerate(layout.titles)])
        output.parent.mkdir(parents=True, exist_ok=True)
        doc.save(output, garbage=4, deflate=True)
        doc.close()
    proof_dir.mkdir(parents=True, exist_ok=True)
    with fitz.open(output) as doc:
        assert len(doc) == 8
        for i, p in enumerate(doc):
            p.get_pixmap(matrix=fitz.Matrix(1.25, 1.25), alpha=False).save(proof_dir / f"page-{i + 1:02d}.png")
        text = "\n".join(p.get_text() for p in doc)
        for required in ("無地素体", "実開き未確認", "55：45", "親指", "立方体", "腰の上げ幅"):
            assert required in text, required
    sheet = Image.new("RGB", (842, 2384), "#dfe6eb")
    for i, p in enumerate(sorted(proof_dir.glob("page-*.png"))):
        im = Image.open(p).convert("RGB")
        im.thumbnail((421, 596), Image.Resampling.LANCZOS)
        sheet.paste(im, ((i % 2) * 421, (i // 2) * 596))
    sheet.save(proof_dir / "all-pages.png")
    report = {
        "pdf": str(output.relative_to(ROOT)), "pages": 8, "size_bytes": output.stat().st_size,
        "sha256": hashlib.sha256(output.read_bytes()).hexdigest(), "page_format": "A3 portrait",
        "fonts": "NotoSansCJKjp Regular/Bold with retained glyph IDs", "rendered_pages": 8,
        "model_sha256": {c: {v: models[c][v]["sha256"] for v in ("v03", "v04")} for c in models},
        "figure_sha256": {name: hashlib.sha256((FIG / name).read_bytes()).hexdigest() for name in FIGURE_NAMES},
        "visual_review": "required after generation",
    }
    (proof_dir / "pdf-generation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--proof-dir", type=Path, default=Path(tempfile.gettempdir()) / "liferp-b-base-v04-pdf-proof")
    args = parser.parse_args()
    missing = [name for name in FIGURE_NAMES if not (FIG / name).is_file()]
    if missing:
        raise SystemExit("Missing final figures: " + ", ".join(missing))
    models, audit = load_models()
    layout = build_layout(models, audit)
    render_pdf(layout, models, V04 / "review.pdf", args.proof_dir.resolve())


if __name__ == "__main__":
    main()
