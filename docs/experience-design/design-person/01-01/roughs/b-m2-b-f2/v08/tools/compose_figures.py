#!/usr/bin/env python3
"""Compose v08 silhouette-first review figures from exact-model PNGs.

Only layout, labels and projected reference lines are drawn. The same native
image pixels are used at the same scale within each camera type. v07 is read
only. Full-body views use relaxed arms; the open T-pose is a hand-structure aid.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
V08 = ROOT / "v08"
FONT = os.environ.get("LIFERP_FONT_REGULAR", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
BOLD = os.environ.get("LIFERP_FONT_BOLD", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
BG, INK, SECOND, LINE, ACCENT, PALE = "#f7f9fb", "#20313f", "#546572", "#ccd6df", "#246d83", "#e8eff4"
CANDIDATE_LABEL = {"v07": "v07｜比較元", "A": "v08 A｜手の比率を調整", "B": "v08 B｜A＋膝を0.5u上へ"}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def text(draw, xy, value, size=40, color=INK, bold=False, anchor=None):
    draw.text(xy, str(value), font=font(size, bold), fill=color, anchor=anchor)


def fit(draw, xy, value, width, size=40, color=SECOND, bold=False, anchor=None):
    while draw.textbbox((0, 0), str(value), font=font(size, bold))[2] > width and size > 21:
        size -= 1
    assert draw.textbbox((0, 0), str(value), font=font(size, bold))[2] <= width, value
    text(draw, xy, value, size, color, bold, anchor)


def wrap(draw, xy, value, width, size=34, color=SECOND, bold=False, leading=1.5):
    lines, row = [], ""
    for char in value:
        if char == "\n" or (row and char not in "。、，．！？）」』】" and draw.textlength(row + char, font=font(size, bold)) > width):
            lines.append(row)
            row = "" if char == "\n" else char
        else:
            row += char
    lines.append(row)
    for i, row in enumerate(lines):
        text(draw, (xy[0], xy[1] + i * size * leading), row, size, color, bold)
    return xy[1] + len(lines) * size * leading


def canvas(width, height, title, subtitle):
    im = Image.new("RGBA", (width, height), BG)
    d = ImageDraw.Draw(im)
    text(d, (90, 42), "LifeRP 01-01 / 全身シルエットと手 v08 / 採用前ラフ", 33, SECOND, True)
    fit(d, (90, 103), title, width - 180, 57, INK, True)
    fit(d, (90, 189), subtitle, width - 180, 31)
    d.line((90, 244, width - 90, 244), fill=LINE, width=2)
    return im


def footer(im, detail):
    d = ImageDraw.Draw(im)
    w, h = im.size
    d.line((90, h - 120, w - 90, h - 120), fill=LINE, width=2)
    fit(d, (90, h - 101), detail, w - 180, 25)
    text(d, (90, h - 49), "保存原本の箱から描画 / 16u = 1m", 25, SECOND)
    text(d, (w - 90, h - 49), "静止比較・採用未確定", 25, SECOND, True, "ra")


def row_key(entry):
    variant = entry.get("variant", entry.get("version", ""))
    candidate = entry.get("candidate")
    if candidate is None:
        if variant.startswith("A_") or variant.startswith("v08_A_"):
            candidate = "A"
        elif variant.startswith("B_") or variant.startswith("v08_B_"):
            candidate = "B"
        elif variant.startswith("v07"):
            candidate = "v07"
        else:
            raise ValueError("Unrecognised candidate: " + str(entry))
    pose = entry.get("pose")
    if pose is None:
        pose = "relaxed_down" if "relaxed" in variant or "down" in variant else "open"
    if pose in ("relaxed", "down"):
        pose = "relaxed_down"
    return entry["code"], candidate, pose


def load_sources(render):
    manifest = json.loads((render / "manifest.json").read_text())
    rows = {}
    for row in manifest["models"]:
        key = row_key(row)
        assert key not in rows, key
        path = ROOT / row["model"]
        assert sha256(path) == row["sha256"], f"Model changed after rendering: {path}"
        row["elements"] = {e["name"]: e for e in json.loads(path.read_bytes())["elements"]}
        rows[key] = row
    expected = {(c, v, p) for c in ("B-M2", "B-F2") for v in ("v07", "A", "B") for p in ("open", "relaxed_down")}
    assert set(rows) == expected, (set(rows), expected)
    for code in ("B-M2", "B-F2"):
        for pose in ("open", "relaxed_down"):
            a, b = rows[(code, "A", pose)]["elements"], rows[(code, "B", pose)]["elements"]
            assert {n: e for n, e in a.items() if n.startswith("hand_")} == {n: e for n, e in b.items() if n.startswith("hand_")}, "A/B hands must match exactly"
    return manifest, rows


def view_for(row, key):
    view = row["views"][key]
    assert view["source_sha256"] == row["sha256"]
    return view


def read_view(render, row, key):
    view = view_for(row, key)
    path = render / view["image"]
    assert sha256(path) == view["image_sha256"], path
    im = Image.open(path).convert("RGBA")
    assert im.size == (view["width"], view["height"])
    return im, view


def paste(im, render, row, key, x, y, scale=1.0):
    source, view = read_view(render, row, key)
    if scale != 1.0:
        source = source.resize((round(source.width * scale), round(source.height * scale)), Image.Resampling.LANCZOS)
    im.alpha_composite(source, (round(x), round(y)))
    return {"code": row["code"], "candidate": row_key(row)[1], "pose": row_key(row)[2], "view": key,
            "image": view["image"], "image_sha256": view["image_sha256"], "scale": scale}


def project(view, point, offset=(0, 0)):
    q = np.array(point, float) - np.array(view["center"], float)
    scale = view["height"] / view["span"]
    return np.array([offset[0] + view["width"] / 2 + np.dot(q, view["right"]) * scale,
                     offset[1] + view["height"] / 2 - np.dot(q, view["up"]) * scale])


def rotate_point(element, point):
    x, y, z = np.radians(element.get("rotation", [0, 0, 0]))
    rx = np.array(((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x))))
    ry = np.array(((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))))
    rz = np.array(((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1)))
    origin = np.array(element["origin"], float)
    return origin + rz @ ry @ rx @ (np.array(point, float) - origin)


def annotate_open_palm(im, row, view, side, offset):
    """Dimension only in the empty lower margin; never paint over a hand."""
    palm = row["elements"][f"hand_{side}_palm"]
    wrist = np.array(palm["origin"], float)
    face = (np.array(palm["from"], float) + np.array(palm["to"], float)) / 2
    face[0] = palm["to"][0] if side == "R" else palm["from"][0]
    distal = rotate_point(palm, face)
    x1 = float(project(view, wrist, offset)[0])
    x2 = float(project(view, distal, offset)[0])
    y = offset[1] + view["height"] - 102
    d = ImageDraw.Draw(im)
    d.line((x1, y, x2, y), fill=ACCENT, width=2)
    for x in (x1, x2):
        d.line((x, y - 9, x, y + 9), fill=ACCENT, width=2)
    left, right = sorted((x1, x2))
    d.polygon(((left, y), (left + 8, y - 4), (left + 8, y + 4)), fill=ACCENT)
    d.polygon(((right, y), (right - 8, y - 4), (right - 8, y + 4)), fill=ACCENT)
    text(d, (x1, y - 24), "手首面", 24, ACCENT, True, "mm")
    text(d, (x2, y - 24), "掌先端面", 24, ACCENT, True, "mm")
    palm_length = float(np.linalg.norm(distal - wrist))
    text(d, ((x1 + x2) / 2, y + 28), f"掌 {palm_length:.2f}u", 27, ACCENT, True, "mm")
    finger = row["elements"][f"hand_{side}_index"]
    finger_length = max(b - a for a, b in zip(finger["from"], finger["to"]))
    text(d, (offset[0] + view["width"] / 2, y + 71), f"4指の長さ 各{finger_length:.2f}u", 27, SECOND, True, "mm")


def save(im, name, out, records, panels):
    path = out / name
    im.convert("RGB").save(path, optimize=True)
    records.append({"file": str(path.relative_to(ROOT)), "sha256": sha256(path),
                    "width": im.width, "height": im.height, "panels": panels})


def check_camera(rows, family, keys, pose, candidates=("v07", "A", "B")):
    views = [view_for(rows[(code, c, pose)], key) for code in ("B-M2", "B-F2") for c in candidates for key in keys]
    specs = {(v["width"], v["height"], round(v["span"], 9)) for v in views}
    assert len(specs) == 1, f"Inconsistent {family} scale"
    for code in ("B-M2", "B-F2"):
        for key in keys:
            reference = view_for(rows[(code, "v07", pose)], key)
            for c in candidates[1:]:
                current = view_for(rows[(code, c, pose)], key)
                for field in ("center", "right", "up"):
                    assert np.allclose(reference[field], current[field], atol=1e-8), (family, field, code, c, key)
    return next(iter(specs))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--proof-dir", type=Path, default=V08 / "proof")
    args = p.parse_args()
    render = args.input.resolve()
    manifest, rows = load_sources(render)
    out = V08 / "figures"
    out.mkdir(parents=True, exist_ok=True)
    records = []
    full_w, full_h, full_span = check_camera(rows, "full body", ("full_front", "full_oblique"), "relaxed_down")
    knee_w, knee_h, knee_span = check_camera(rows, "knees", ("knees_front", "knees_oblique"), "relaxed_down")
    hand_specs = [check_camera(rows, "hands", tuple(f"hand_{s}_{v}" for s in ("R", "L") for v in ("front", "oblique")), pose, ("v07", "A"))
                  for pose in ("open", "relaxed_down")]
    assert hand_specs[0] == hand_specs[1]
    hand_w, hand_h, hand_span = hand_specs[0]

    for code in ("B-M2", "B-F2"):
        width = 3 * full_w + 300
        yrows = (340, 340 + full_h + 110)
        height = yrows[-1] + full_h + 250
        im = canvas(width, height, f"{code}｜自然に腕を下ろした全身を比較",
                    "同じ姿勢・正投影・縮尺・照明。v07 → A（手の比率）→ B（A＋膝位置）。全身を先に見る。")
        d = ImageDraw.Draw(im)
        panels = []
        for y, key, label in ((yrows[0], "full_front", "正面"), (yrows[1], "full_oblique", "斜め前")):
            floors = []
            for i, candidate in enumerate(("v07", "A", "B")):
                x = 100 + i * (full_w + 50)
                row = rows[(code, candidate, "relaxed_down")]
                fit(d, (x + full_w / 2, y - 53), CANDIDATE_LABEL[candidate] + " / " + label, full_w, 34, INK, True, "mm")
                panels.append(paste(im, render, row, key, x, y))
                floors.append(project(view_for(row, key), (0, 0, 0), (x, y))[1])
            assert max(floors) - min(floors) < .001
            d = ImageDraw.Draw(im)
            d.line((90, floors[0], width - 90, floors[0]), fill="#aabac5", width=2)
            text(d, (95, floors[0] + 8), "Y=0 基準", 25, SECOND)
        fit(d, (90, height - 206), "A/Bの手は同一。Bは腰と足裏を保ち、膝を0.5u上げて太ももとすねの配分だけを比較。", width - 180, 31, INK, True)
        footer(im, "頭・胸・腰・全高と腕の姿勢は共通。細部のTポーズは手の構造確認だけに使用する。")
        save(im, f"{code}-full-body-comparison.png", out, records, panels)

        width = 3 * knee_w + 300
        yrows = (340, 340 + knee_h + 120)
        height = yrows[-1] + knee_h + 310
        im = canvas(width, height, f"{code}｜膝と上下の脚のつながりを比較",
                    "v07とAの膝は同じ位置。Bだけ0.5u上へ。全版で同じカメラ・倍率・表示範囲。")
        d = ImageDraw.Draw(im)
        panels = []
        for y, key, label in ((yrows[0], "knees_front", "正面"), (yrows[1], "knees_oblique", "斜め前")):
            for i, candidate in enumerate(("v07", "A", "B")):
                x = 100 + i * (knee_w + 50)
                row = rows[(code, candidate, "relaxed_down")]
                fit(d, (x + knee_w / 2, y - 53), CANDIDATE_LABEL[candidate] + " / " + label, knee_w, 35, INK, True, "mm")
                panels.append(paste(im, render, row, key, x, y))
                knee = row["elements"]["leg_R_thigh"]["from"][1]
                text(ImageDraw.Draw(im), (x + knee_w / 2, y + knee_h + 20), f"膝の接合面 Y={knee:g}u", 32, ACCENT, True, "mm")
        fit(ImageDraw.Draw(im), (90, height - 199), "腰の位置・脚の横幅と奥行き・足裏は固定。Bでは太ももを0.5u短くし、すねを0.5u長くする。", width - 180, 32, INK, True)
        footer(im, "膝の位置差と接合を確認する拡大図。新しい膝パーツや丸める面は追加しない。")
        save(im, f"{code}-knees-comparison.png", out, records, panels)

    hand_width = 2 * hand_w + 300
    hand_ys = [300 + i * (hand_h + 60) for i in range(4)]
    hand_height = hand_ys[-1] + hand_h + 260
    for code in ("B-M2", "B-F2"):
        for pose, filename, label in (("open", "open-hands", "開き手"), ("relaxed_down", "relaxed-hands", "自然に下ろした手")):
            im = canvas(hand_width, hand_height, f"{code}｜{label}の掌と指の比率を比較",
                        "手首を含む同倍率。A/Bの手は完全同一のためAを掲載。Tポーズは開き手の構造確認用。" if pose == "open" else
                        "A/Bの手は完全同一のためAを掲載。身体正面では指が重なる。指の分離は斜め前で見る。")
            d = ImageDraw.Draw(im)
            panels = []
            for y, (side, angle, angle_label) in zip(hand_ys, (("R", "front", "右手 / 正面"), ("R", "oblique", "右手 / 斜め前"),
                                                              ("L", "front", "左手 / 正面"), ("L", "oblique", "左手 / 斜め前"))):
                for x, candidate in ((100, "v07"), (200 + hand_w, "A")):
                    row = rows[(code, candidate, pose)]
                    fit(d, (x + hand_w / 2, y - 29), angle_label + " / " + ("v07" if candidate == "v07" else "v08 A・B共通"), hand_w, 32, INK, True, "mm")
                    key = f"hand_{side}_{angle}"
                    panels.append(paste(im, render, row, key, x, y))
                    if pose == "open" and angle == "front":
                        annotate_open_palm(im, row, view_for(row, key), side, (x, y))
            note_y = hand_ys[-1] + hand_h + 15
            d = ImageDraw.Draw(im)
            fit(d, (90, note_y), "掌を0.85u短くし、4指を0.85u長くする。掌の幅・厚みは手首の断面へそろえる。", hand_width - 180, 29, INK, True)
            detail = ("掌1箱＋5指各1箱。等長4指と親指の方向を保ち、分割した指節や関節は増やさない。" if pose == "open" else
                      "掌1箱＋5指各1箱。自然親指の開きは20°→31°。曲がり18°と4指の方向を保つ。")
            fit(d, (90, note_y + 53), detail, hand_width - 180, 28)
            footer(im, "掌と手首、掌と指根元のつながりも斜め前で確認。見た目の採用判断は未確定。")
            save(im, f"{code}-{filename}.png", out, records, panels)

    # The overview also uses relaxed full-body sources; T-pose is not the hero.
    ow, oh = 2700, 1950
    im = canvas(ow, oh, "男女の全身｜手の比率A・膝位置Bを見比べる", "v07の方向性を引き継ぐ。最初は全身の正面・斜め前、その後に膝と手のつながりを見る。")
    d = ImageDraw.Draw(im)
    panels = []
    factor = min(730 / full_w, 650 / full_h)
    sw, sh = round(full_w * factor), round(full_h * factor)
    for y, code in ((330, "B-M2"), (1070, "B-F2")):
        for i, candidate in enumerate(("v07", "A", "B")):
            cx = 470 + 880 * i
            fit(d, (cx, y - 45), code + " / " + candidate, 750, 35, INK, True, "mm")
            row = rows[(code, candidate, "relaxed_down")]
            panels.append(paste(im, render, row, "full_front", cx - sw / 2, y, factor))
    footer(im, "PDF 2-3頁：全身 / 4-5頁：膝 / 6-7頁：開き手 / 8-9頁：自然手 / 10-11頁：寸法と原本")
    save(im, "v08-overview.png", out, records, panels)

    args.proof_dir.mkdir(parents=True, exist_ok=True)
    report = {"figure_count": len(records), "figures": records,
              "source_manifest_sha256": sha256(render / "manifest.json"),
              "camera_types": {"full": [full_w, full_h, full_span], "knees": [knee_w, knee_h, knee_span], "hands": [hand_w, hand_h, hand_span]},
              "hand_A_B_equality": True, "geometry_edit_in_compositor": False,
              "comparison_panels_native_pixels": True, "overview_common_scale": factor,
              "visual_review": "required after generation"}
    (args.proof_dir / "figure-composition.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"figures": len(records), "files": [r["file"] for r in records]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
