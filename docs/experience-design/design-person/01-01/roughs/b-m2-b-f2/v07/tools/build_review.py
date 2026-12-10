#!/usr/bin/env python3
"""Build the twelve-page A3 v07 comparison from exact saved models and figures.

Requires the independent numerical audit to pass against the delivered model
bytes. Numerical correctness, image preference, page proof, application opening
and adoption remain separate statuses. v06 is never written by this script.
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
V07, FIG = ROOT / "v07", ROOT / "v07/figures"
SOURCE_COMMIT = "234c8776ef31e0df3b2d117d066f7d119993c57f"
REPO_URL = "https://github.com/mereep11001zzz-sketch/minecraft-liferp-design"
BASE_PATH = "docs/experience-design/design-person/01-01/roughs/b-m2-b-f2"
SOURCE_URL = f"{REPO_URL}/blob/{SOURCE_COMMIT}/{BASE_PATH}/v06/design.md"
PAGE_W, PAGE_H, PAGE_COUNT, MARGIN = 841.89, 1190.551, 12, 34
INK, SECOND, ACCENT = (.12, .19, .24), (.31, .38, .43), (.12, .39, .47)
LINE, PALE, BG = (.80, .84, .87), (.91, .95, .97), (.98, .985, .99)
REGULAR = Path(os.environ.get("LIFERP_FONT_REGULAR", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"))
BOLD = Path(os.environ.get("LIFERP_FONT_BOLD", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"))
FIGURE_NAMES = ("v07-overview.png", "B-M2-hand-R-comparison.png", "B-M2-hand-L-comparison.png",
                "B-F2-hand-R-comparison.png", "B-F2-hand-L-comparison.png", "B-M2-relaxed-down.png",
                "B-F2-relaxed-down.png", "full-body-comparison.png", "B-M2-length-trial.png", "B-F2-length-trial.png")
FINGERS = ("thumb", "index", "middle", "ring", "little")
FINGER_JA = {"thumb": "親指", "index": "人差し指", "middle": "中指", "ring": "薬指", "little": "小指"}
VARIANTS = ("v06", "open", "relaxed_local", "relaxed_down", "open_length_trial")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def num(value, digits=3):
    return f"{float(value):.{digits}f}".rstrip("0").rstrip(".")


def signed(value, digits=2):
    return ("+" if float(value) > 1e-8 else "") + num(value, digits)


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


def finger_vector(e, palm):
    axis = int(np.argmax(dim(e)))
    center = (np.array(e["from"], float) + np.array(e["to"], float)) / 2
    a, b = center.copy(), center.copy()
    a[axis], b[axis] = e["from"][axis], e["to"][axis]
    pivot = np.array(e["origin"], float)
    ends = pivot + (rotation(e) @ (np.array([a, b]) - pivot).T).T
    near = np.linalg.norm(ends - vertices(palm).mean(axis=0), axis=1).argmin()
    vec = ends[1 - near] - ends[near]
    return vec / np.linalg.norm(vec)


def load_sources(manifest_path, composition_path):
    audit = json.loads((V07 / "numeric-audit.json").read_text())
    assert audit.get("pass") is True, "Independent numerical audit must pass before publication"
    for source in audit["sources"]:
        assert sha256(ROOT / source["path"]) == source["sha256"], "Model changed after independent audit"
    manifest = json.loads(manifest_path.read_text())
    models = {}
    for entry in manifest["models"]:
        key = (entry["code"], entry.get("variant", entry.get("version")))
        path = ROOT / entry["model"]
        assert sha256(path) == entry["sha256"], "Delivered and rendered model bytes differ"
        data = json.loads(path.read_bytes())
        assert all(isinstance(x, str) for x in data.get("outliner", [])), "Nested transforms need explicit handling"
        models[key] = {"path": str(path.relative_to(ROOT)), "sha256": entry["sha256"],
                       "elements": {e["name"]: e for e in data["elements"]}}
    assert set(models) == {(c, v) for c in ("B-M2", "B-F2") for v in VARIANTS}
    composition = json.loads(composition_path.read_text())
    assert {Path(f["file"]).name for f in composition["figures"]} == set(FIGURE_NAMES)
    for figure in composition["figures"]:
        assert sha256(ROOT / figure["file"]) == figure["sha256"]
    # This table uses only dimensions actually read from the delivered models.
    for code in ("B-M2", "B-F2"):
        b, o, r = (models[(code, v)]["elements"] for v in ("v06", "open", "relaxed_local"))
        assert all(b[n] == o[n] for n in b if not n.startswith("hand_"))
        for side in ("R", "L"):
            for part in ("palm", *FINGERS):
                name = f"hand_{side}_{part}"
                assert np.allclose(dim(o[name]), dim(r[name]))
            lengths = [float(dim(o[f"hand_{side}_{f}"]).max()) for f in FINGERS]
            assert max(lengths) - min(lengths) < 1e-8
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
        self.text(MARGIN, 1170, "LifeRP 01-01 / B-base v07 / 採用前ラフ・手の形と静止姿勢を比較", 9.5, color=SECOND)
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
    span = composition["hand_panel_scale"]["vertical_span_u"]
    d.start("B-M2 / B-F2｜開き手と自然手 v07", "01  v06から手を調整 / 等長の扇状案・同じ箱構成の自然手")
    d.text(MARGIN, 114, "掌・4指・親指のつながりを、男女左右で比較", 21, True, max_width=width)
    d.wrap(MARGIN, 153, "掌を手首よりわずかに広くし、等長の4指を軽く扇状に開く。親指は手首寄りの側面から上へ開く。自然手は同じ箱を使い、指を軽く掌側へ向けた静止案として比較する。", width, 15.2)
    d.image(FIG / "v07-overview.png", (MARGIN, 235, PAGE_W - MARGIN, 708))
    d.cards(735, [
        ("開き手", "掌を正面にしたTポーズ。掌の幅、4指の扇、親指の方向と指順を見る。"),
        ("自然手・局所比較", "腕はTポーズのまま。開き手と同じ向きで、指の傾きを比べる。"),
        ("腕を下ろした姿勢", "自然手と同じ箱を静止配置。下ろした時の輪郭と手首・根元を見る。"),
    ], 157)
    d.text(MARGIN, 920, "最初は2頁の男性右手。次に3-5頁で左右・男女を照合。", 18, True, max_width=width)
    nav = [(2, "男性右"), (3, "男性左"), (4, "女性右"), (5, "女性左"), (6, "下ろし手"), (8, "全身")]
    for i, (page, label) in enumerate(nav):
        x = MARGIN + i * width / 6
        d.rect((x, 963, x + width / 6 - 8, 1039), PALE)
        d.text(x + 12, 973, f"{page:02d}", 23, True, ACCENT)
        d.text(x + 12, 1010, label, 12.5, True)
        d.link((x, 963, x + width / 6 - 8, 1039), page=page - 1)
    d.wrap(MARGIN, 1070, "体格と前腕の寸法はv06を基準とする。11-12頁は、等長案を先に見た後の長さ差の追加比較。今回の原本は採用前の静止比較。リグ・アニメーション・MOD実装は含まない。", width, 14, color=SECOND)

    for code, side in (("B-M2", "R"), ("B-M2", "L"), ("B-F2", "R"), ("B-F2", "L")):
        sex = "成人男性" if code == "B-M2" else "成人女性"
        side_ja = "右手" if side == "R" else "左手"
        d.start(f"{code} {sex}｜{side_ja}の開き手と自然手", "02-05  手首を含む正面・斜め前 / v06・開き手・自然手を同倍率で比較")
        d.image(FIG / f"{code}-hand-{side}-comparison.png", (24, 104, PAGE_W - 24, 824))
        d.cards(850, [
            ("v06 修正前", "平行に並ぶ指と掌の幅を比較の基準にする。手首まで含む同じ範囲で見る。"),
            ("v07 開き手", "掌から生える等長4指、指間の隙間、手首側から独立して開く親指を確認。"),
            ("v07 自然手", "同じ箱を根元から掌側へ軽く向け、開き手と同じTポーズで比べる。"),
        ], 170)
        d.wrap(MARGIN, 1050, f"{side_ja}は身体側の名称。正面では親指→人差し指→中指→薬指→小指の順序を見る。全手の撮影倍率は縦{num(span)}uで共通。腕を下ろした実際の姿勢は6-7頁。", width, 14, color=SECOND)

    for code, sex in (("B-M2", "成人男性"), ("B-F2", "成人女性")):
        d.start(f"{code} {sex}｜腕を下ろした自然手", "06-07  保存した下ろし姿勢 / 男女左右の手首・指根元・輪郭を確認")
        d.image(FIG / f"{code}-relaxed-down.png", (24, 104, PAGE_W - 24, 824))
        d.cards(850, [
            ("身体正面からの輪郭", "掌は体側を向く。正面で重なる4指は、斜め前で曲がりと隙間を確認する。"),
            ("手首と指の根元", "掌と手首、掌と各指がつながる。斜め前で浮きや過度な重なりを確認。"),
            ("局所比較との対応", "2-5頁の自然手と同じ箱構成。腕の下ろし配置と手の形の変更を区別。"),
        ], 170)
        d.wrap(MARGIN, 1050, "同じ編集原本の腕と手を静止配置した比較。画像だけで手を回転していない。前腕の長さ・太さと体格は保持し、指節や可動リグを追加していない。", width, 14, color=SECOND)

    d.start("男女の全身｜手の形と腕の姿勢を照合", "08  全身を同一縮尺・共通の床線で比較 / 体格はv06を引き継ぐ")
    d.image(FIG / "full-body-comparison.png", (MARGIN, 106, PAGE_W - MARGIN, 1032))
    d.wrap(MARGIN, 1051, "左：v06。中央：v07開き手のTポーズ。右：自然手で腕を下ろした静止姿勢。腰1.5u、太ももの奥行き、女性胸の下向き調整など、v06の体格を引き継ぐ。", width, 14, color=SECOND)

    d.start("寸法と根元｜原本で測る比較条件", "09  16u = 1m / 数値は採用前の試案 / 男女左右は保存原本から測定")
    d.text(MARGIN, 112, "掌と指の寸法（v06 → v07 開き手）", 19, True)
    def dims_row(code, kind):
        vals = []
        for variant in ("v06", "open"):
            es = models[(code, variant)]["elements"]
            palm = es["hand_R_palm"]
            if kind == "palm_width":
                val = float(np.ptp(vertices(palm)[:, 1]))
            elif kind == "wrist_width":
                val = float(np.ptp(vertices(es["arm_R_lower"])[:, 1]))
            elif kind == "palm_thickness":
                val = float(np.ptp(vertices(palm)[:, 2]))
            elif kind == "finger_length":
                val = float(dim(es["hand_R_index"]).max())
            else:
                raise ValueError(kind)
            vals.append(val)
        return " → ".join(num(v) for v in vals)
    rows = [("測定箇所（u）", "男性 B-M2", "女性 B-F2")]
    for label, kind in (("掌の横幅（T正面の上下方向）", "palm_width"), ("手首の幅（T正面）", "wrist_width"),
                        ("掌の厚み（前後方向）", "palm_thickness"), ("指の箱の長さ（等長）", "finger_length")):
        rows.append((label, dims_row("B-M2", kind), dims_row("B-F2", kind)))
    d.table(153, [334, 220, width - 554], rows, 42, 14)
    d.wrap(MARGIN, 383, "開き手と自然手は掌1箱・5指各1箱。各指の長さと太さを保ち、根元から向きを変える。長さに差をつける追加案は今回の等長比較と混同しない。", width, 14, color=SECOND)
    d.text(MARGIN, 472, "開き方向と掌側への傾き（右手の長軸から測定）", 18, True, max_width=width)
    angle_rows = [("指", "男性 開き / 自然", "女性 開き / 自然")]
    for finger in FINGERS:
        cells = [FINGER_JA[finger]]
        for code in ("B-M2", "B-F2"):
            es_o, es_r = (models[(code, v)]["elements"] for v in ("open", "relaxed_local"))
            vo = finger_vector(es_o[f"hand_R_{finger}"], es_o["hand_R_palm"])
            vr = finger_vector(es_r[f"hand_R_{finger}"], es_r["hand_R_palm"])
            fan = math.degrees(math.atan2(vo[1], vo[0]))
            curl = math.degrees(math.atan2(-vr[2], math.hypot(vr[0], vr[1])))
            cells.append(f"扇 {signed(fan)}° / 掌側 {signed(curl)}°")
        angle_rows.append(tuple(cells))
    d.table(514, [170, 302, width - 472], angle_rows, 40, 13.5)
    d.wrap(MARGIN, 772, "扇角はTポーズの指の外向き軸を0°、親指側を正として表示。掌側角は前方(-Z)を正とする。左手は右手の鏡像。局所比較は腕の位置をそろえ、手の形だけを見比べる。", width, 13.6, color=SECOND)
    d.text(MARGIN, 872, "接続と保持の独立検査", 18, True)
    d.table(911, [334, width - 334], [
        ("確認内容", "保存原本の検査状態"),
        ("掌と手首・5指の根元", "接触 / 指根元の掌との面接続を確認"),
        ("左右・等長・箱構成", "鏡像 / 等長 / 名前・UUID・箱数を照合"),
        ("手以外の体格と前腕寸法", "開き手はv06と一致 / 下ろし姿勢は剛体配置"),
    ], 40, 13.6)
    d.text(MARGIN, 1092, f"独立検査 {audit['total_checks']}項目・不合格 {audit['total_failures']}。見た目の採用判断は別。", 14, True, ACCENT, max_width=width)

    d.start("確認範囲・編集原本・修正元", "10  数値検査・画像レビュー・アプリ実開き・採用判断を区別する")
    d.text(MARGIN, 113, "今回の確認範囲", 19, True)
    d.table(155, [230, width - 230], [
        ("項目", "状態 / 記録"),
        ("原本の静止形状", f"独立検査 {audit['total_checks']}項目合格。numeric-audit.json参照"),
        ("比較画像と原本の一致", "描画原本・10図のSHA-256を照合"),
        ("画像の見た目・PDF全頁", "全頁描画で確認。目視結果は刊行・検版記録に別記"),
        ("固定版からの開き直し", "保存後の取得確認は刊行記録に別記"),
        ("Blockbenchアプリ", "実開き未確認"),
        ("採用・リグ・アニメ・MOD", "未実施。今回は見た目と原本の比較まで"),
    ], 43, 13.5)
    d.text(MARGIN, 491, "編集原本（基準3姿勢＋長さ差1案・男女計8点）", 19, True, max_width=width)
    model_rows = [("ファイル", "役割")]
    for code in ("B-M2", "B-F2"):
        for variant, label in (("open", "基準の開き手 / Tポーズ"), ("relaxed_local", "自然手 / Tポーズの局所比較"), ("relaxed_down", "自然手 / 腕を下ろした静止姿勢"), ("open_length_trial", "長さ差 / 等長基準との追加比較")):
            model_rows.append((Path(models[(code, variant)]["path"]).name, label))
    d.table(534, [430, width - 430], model_rows, 32, 12.5)
    d.text(MARGIN, 844, "直接の修正元", 19, True)
    d.text(MARGIN, 879, f"v06 固定コミット {SOURCE_COMMIT}", 13, True, max_width=width)
    d.wrap(MARGIN, 911, "v06男女の編集原本、体格と前腕寸法、腰1.5u・太ももの前後面・女性胸の調整を引き継ぐ。既存のv06資料を保持し、今回の手は採用前の比較案とする。", width, 13.8, color=SECOND)
    d.rect((MARGIN, 984, PAGE_W - MARGIN, 1034), PALE)
    d.text(MARGIN + 14, 998, "GitHubで修正元v06の設計書を開く", 16, True, ACCENT)
    d.link((MARGIN, 984, PAGE_W - MARGIN, 1034), uri=SOURCE_URL)
    d.wrap(MARGIN, 1070, "等長の扇状案を先に確認し、指先がそろう印象を比べるため、11-12頁に中指と小指の長さだけを変えた案を追加した。等長を主案に保ち、長さ差を標準仕様に置き換えない。", width, 14, color=SECOND)
    for code, sex in (("B-M2", "成人男性"), ("B-F2", "成人女性")):
        d.start(f"{code} {sex}｜等長と長さ差を比較", "11-12  追加比較 / 中指をわずかに長く・小指を短く / 等長の主案は保持")
        # Hand pixel scale exactly matches the full-width figures on pages 2-7.
        common_scale = (PAGE_W - 48) / Image.open(FIG / "B-M2-hand-R-comparison.png").width
        with Image.open(FIG / f"{code}-length-trial.png") as trial_image:
            w, h = trial_image.width * common_scale, trial_image.height * common_scale
        assert h <= 1050, h
        x = (PAGE_W - w) / 2
        d.image(FIG / f"{code}-length-trial.png", (x, 103, x + w, 103 + h))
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
    with tempfile.TemporaryDirectory(prefix="liferp-v07-fonts-") as tmp:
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
        doc.set_metadata({"title": "LifeRP 01-01 | 男女の開き手と自然手 v07 比較", "author": "LifeRP design",
                          "subject": "v06を引き継ぐ手の採用前ラフ。等長の扇状案と同じ箱構成の自然手を男女左右で比較。",
                          "keywords": "LifeRP,B-M2,B-F2,v07,hand,Blockbench,pre-adoption"})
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
        for required in ("開き手", "自然手", "実開き未確認", "人差し指", "採用前", "同じ箱", "掌側"):
            assert required in extracted, required
    assert not bounds_failures, bounds_failures
    assert sum(page["images"] for page in pages) == 10
    sheet = Image.new("RGB", (842, 3576), "#dfe6eb")
    for i in range(PAGE_COUNT):
        im = Image.open(proof_dir / f"page-{i + 1:02d}.png").convert("RGB")
        im.thumbnail((421, 596), Image.Resampling.LANCZOS)
        sheet.paste(im, ((i % 2) * 421, (i // 2) * 596))
    sheet.save(proof_dir / "all-pages.png")
    report = {"pdf": str(output.relative_to(ROOT)), "pages": PAGE_COUNT, "size_bytes": output.stat().st_size,
              "sha256": sha256(output), "page_format": "A3 portrait", "page_points": [PAGE_W, PAGE_H],
              "fonts": "NotoSansCJKjp Regular/Bold with retained glyph IDs", "rendered_pages": PAGE_COUNT,
              "model_sha256": {f"{c}/{v}": model["sha256"] for (c, v), model in models.items()},
              "figure_sha256": {name: sha256(FIG / name) for name in FIGURE_NAMES},
              "numeric_audit_sha256": sha256(V07 / "numeric-audit.json"), "numeric_audit_check_count": audit["total_checks"],
              "render_manifest_sha256": sha256(manifest_path), "composition_report_sha256": sha256(composition_path),
              "page_coverage": pages, "text_bounds_failures": bounds_failures,
              "visual_review": "required after generation", "first_review_pages": [2, 3, 4, 5, 6, 7],
              "blockbench_application": "実開き未確認", "github_fixed_commit_retrieval": "保存後に刊行記録で検証"}
    (proof_dir / "pdf-generation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("pdf", "pages", "size_bytes", "sha256", "numeric_audit_check_count")}, ensure_ascii=False, indent=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--proof-dir", type=Path, default=V07 / "proof/pdf")
    p.add_argument("--render-manifest", type=Path, default=V07 / "render-manifest.json")
    p.add_argument("--composition-report", type=Path, default=V07 / "proof/figure-composition.json")
    args = p.parse_args()
    models, audit, composition = load_sources(args.render_manifest, args.composition_report)
    layout = build_layout(models, audit, composition)
    render_pdf(layout, models, audit, V07 / "review.pdf", args.proof_dir.resolve(), args.render_manifest, args.composition_report)


if __name__ == "__main__":
    main()
