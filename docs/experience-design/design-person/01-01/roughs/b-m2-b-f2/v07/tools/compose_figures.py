#!/usr/bin/env python3
"""Compose v07 hand-review figures from the delivered-model render manifest.

No geometry, pose, silhouette or lighting is edited here. All hand panels use
one render scale and are pasted without per-panel resizing. The wrist-local
comparison and the actual lowered-arm pose are explicitly labelled separately.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
V07 = ROOT / "v07"
FONT = os.environ.get("LIFERP_FONT_REGULAR", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
BOLD = os.environ.get("LIFERP_FONT_BOLD", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
BG, INK, SECOND, LINE, ACCENT, PALE = "#f7f9fb", "#20313f", "#546572", "#ccd6df", "#246d83", "#e8eff4"
VARIANT_LABEL = {"v06": "v06｜修正前", "open": "v07｜開き手", "relaxed_local": "v07｜自然手・局所比較", "relaxed_down": "v07｜腕を下ろす", "open_length_trial": "v07｜長さ差の追加比較"}
FINGERS = ("親指", "人差し指", "中指", "薬指", "小指")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def text(draw, xy, value, size=40, color=INK, bold=False, anchor=None):
    draw.text(xy, str(value), font=font(size, bold), fill=color, anchor=anchor)


def fit(draw, xy, value, width, size=40, color=SECOND, bold=False, anchor=None):
    while draw.textbbox((0, 0), str(value), font=font(size, bold))[2] > width and size > 22:
        size -= 1
    assert draw.textbbox((0, 0), str(value), font=font(size, bold))[2] <= width, value
    text(draw, xy, value, size, color, bold, anchor)


def wrap(draw, xy, value, width, size=35, color=SECOND, bold=False, leading=1.5):
    lines, row = [], ""
    for char in value:
        if char == "\n" or (row and draw.textlength(row + char, font=font(size, bold)) > width):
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
    text(d, (90, 42), "LifeRP 01-01 / 男女の手 v07 / 採用前ラフ", 33, SECOND, True)
    fit(d, (90, 103), title, width - 180, 57, INK, True)
    fit(d, (90, 189), subtitle, width - 180, 32)
    d.line((90, 244, width - 90, 244), fill=LINE, width=2)
    return im


def footer(im, detail):
    d = ImageDraw.Draw(im)
    w, h = im.size
    d.line((90, h - 120, w - 90, h - 120), fill=LINE, width=2)
    fit(d, (90, h - 101), detail, w - 180, 26)
    text(d, (90, h - 50), "保存原本の箱を描画 / 16u = 1m", 25, SECOND)
    text(d, (w - 90, h - 50), "静止比較・採用未確定", 26, SECOND, True, "ra")


def load_sources(render):
    manifest = json.loads((render / "manifest.json").read_text())
    rows = {}
    for row in manifest["models"]:
        variant = row.get("variant", row.get("version"))
        key = (row["code"], variant)
        assert key not in rows, key
        path = ROOT / row["model"]
        assert path.is_file(), path
        assert sha256(path) == row["sha256"], f"Saved model changed after rendering: {path}"
        rows[key] = row
    expected = {(code, variant) for code in ("B-M2", "B-F2") for variant in VARIANT_LABEL}
    assert set(rows) == expected, (set(rows), expected)
    return manifest, rows


def view_for(row, key):
    view = row["views"][key]
    assert view["source_sha256"] == row["sha256"]
    return view


def read_view(render, row, key):
    view = view_for(row, key)
    path = render / view["image"]
    if view.get("image_sha256"):
        assert sha256(path) == view["image_sha256"], path
    im = Image.open(path).convert("RGBA")
    assert im.size == (view["width"], view["height"])
    return im, view


def paste_native(im, render, row, key, x, y):
    source, view = read_view(render, row, key)
    im.alpha_composite(source, (round(x), round(y)))
    return view


def save(im, name, out, records, panels):
    path = out / name
    im.convert("RGB").save(path, optimize=True)
    records.append({"file": str(path.relative_to(ROOT)), "sha256": sha256(path),
                    "width": im.width, "height": im.height, "panels": panels})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--proof-dir", type=Path, default=V07 / "proof")
    args = p.parse_args()
    render = args.input.resolve()
    manifest, rows = load_sources(render)
    out = V07 / "figures"
    out.mkdir(parents=True, exist_ok=True)
    records = []
    hand_views = [view_for(row, f"hand_{side}_{angle}") for row in rows.values()
                  for side in ("R", "L") for angle in ("front", "oblique")]
    scales = {(v["width"], v["height"], round(float(v["span"]), 9)) for v in hand_views}
    assert len(scales) == 1, "All hand cameras must use one resolution and vertical span"
    tile_w, tile_h, span = next(iter(scales))
    width, margin, gap = 3 * tile_w + 300, 100, 50
    y1, y2 = 340, 340 + tile_h + 115
    height = y2 + tile_h + 355

    for code in ("B-M2", "B-F2"):
        sex = "成人男性" if code == "B-M2" else "成人女性"
        for side in ("R", "L"):
            side_ja = "右手" if side == "R" else "左手"
            im = canvas(width, height, f"{code} {sex}｜{side_ja}の形を同じ向きで比較",
                        "手首を含む正投影。3列は同じ倍率。自然手は腕をTポーズに保った形状比較。")
            d = ImageDraw.Draw(im)
            panels = []
            for index, variant in enumerate(("v06", "open", "relaxed_local")):
                x = margin + index * (tile_w + gap)
                row = rows[(code, variant)]
                for y, angle, label in ((y1, "front", "正面"), (y2, "oblique", "斜め前")):
                    fit(d, (x + tile_w / 2, y - 59), VARIANT_LABEL[variant] + " / " + label,
                        tile_w, 34, INK, True, "mm")
                    key = f"hand_{side}_{angle}"
                    view = paste_native(im, render, row, key, x, y)
                    panels.append({"code": code, "variant": variant, "view": key, "image": view["image"],
                                   "image_sha256": sha256(render / view["image"]), "scale": 1.0})
            note_y = y2 + tile_h + 25
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((90, note_y, width - 90, note_y + 145), radius=12, fill=PALE)
            text(d, (115, note_y + 16), "見るところ", 34, ACCENT, True)
            wrap(d, (330, note_y + 15),
                 "掌と手首の幅、4指の扇状の開き、親指の向き、指間の隙間。自然手でも同じ掌1箱・指5箱を使用。",
                 width - 455, 32, INK)
            footer(im, f"{side_ja}は身体側の呼称。手の撮影範囲は縦{span:g}uで全図共通。腕を下ろした姿勢は別図で確認。")
            save(im, f"{code}-hand-{side}-comparison.png", out, records, panels)

    # Actual lowered-arm pose: four native-scale crops, never rotated in 2D.
    for code in ("B-M2", "B-F2"):
        im = canvas(width, height, f"{code}｜腕を下ろした自然手を4方向で確認",
                    "正面は身体の正面。掌は体側へ向くため指が重なる。斜め前でも確認。局所比較と同じ倍率。")
        d = ImageDraw.Draw(im)
        panels = []
        row = rows[(code, "relaxed_down")]
        for x, side in ((width / 2 - tile_w - 90, "R"), (width / 2 + 90, "L")):
            for y, angle, label in ((y1, "front", "正面"), (y2, "oblique", "斜め前")):
                fit(d, (x + tile_w / 2, y - 59), ("右手" if side == "R" else "左手") + " / " + label,
                    tile_w, 37, INK, True, "mm")
                key = f"hand_{side}_{angle}"
                view = paste_native(im, render, row, key, x, y)
                panels.append({"code": code, "variant": "relaxed_down", "view": key, "image": view["image"],
                               "image_sha256": sha256(render / view["image"]), "scale": 1.0})
        note_y = y2 + tile_h + 25
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((90, note_y, width - 90, note_y + 145), radius=12, fill=PALE)
        wrap(d, (115, note_y + 20),
             "基準の開き手と同じ箱構成。自然手の形を保ったまま腕を下ろし、常に指を開いている印象が残らないかを見る。",
             width - 230, 34, INK)
        footer(im, "腕・手の静止配置を比較。手だけ画像上で回転した図ではない。リグ・アニメーションの実装は含まない。")
        save(im, f"{code}-relaxed-down.png", out, records, panels)

    # Full bodies keep a common scale for both sexes and all three variants.
    full_rows = [rows[(code, variant)] for code in ("B-M2", "B-F2") for variant in ("v06", "open", "relaxed_down")]
    full_views = [view_for(row, "full_front") for row in full_rows]
    full_scales = {(v["width"], v["height"], round(float(v["span"]), 9)) for v in full_views}
    assert len(full_scales) == 1, "Full-body comparison must keep a common scale"
    fw, fh, fspan = next(iter(full_scales))
    factor = tile_w / fw
    target_h = round(fh * factor)
    fy1, fy2 = 355, 355 + target_h + 130
    full_height = fy2 + target_h + 275
    im = canvas(width, full_height, "男女の全身｜v06・開き手・自然手の静止比較",
                "男女とも同じ正投影・倍率・床線。開き手はTポーズ、自然手は腕を下ろした保存姿勢。")
    d = ImageDraw.Draw(im)
    panels = []
    for y, code in ((fy1, "B-M2"), (fy2, "B-F2")):
        for index, variant in enumerate(("v06", "open", "relaxed_down")):
            x = margin + index * (tile_w + gap)
            row = rows[(code, variant)]
            fit(d, (x + tile_w / 2, y - 58), code + " / " + VARIANT_LABEL[variant], tile_w, 35, INK, True, "mm")
            source, view = read_view(render, row, "full_front")
            source = source.resize((tile_w, target_h), Image.Resampling.LANCZOS)
            im.alpha_composite(source, (x, y))
            panels.append({"code": code, "variant": variant, "view": "full_front", "image": view["image"],
                           "image_sha256": sha256(render / view["image"]), "scale": factor})
    footer(im, "体格・前腕寸法・腰1.5u・太もも・女性胸の造形はv06を基準とする。下ろし姿勢の腕の位置は別条件。")
    save(im, "full-body-comparison.png", out, records, panels)

    # Navigation overview: use the exact same source images at one shared scale.
    overview_w, overview_h = 2700, 1150
    im = canvas(overview_w, overview_h, "B-M2 / B-F2｜等長の開き手と自然手 v07",
                "手の比較から確認する。体格はv06を引き継ぎ、掌と5指の形・静止姿勢を比較。")
    d = ImageDraw.Draw(im)
    panels = []
    small_w = 570
    overview_factor = min(small_w / fw, 1070 / fh)
    sw, sh = round(fw * overview_factor), round(fh * overview_factor)
    for i, (code, variant) in enumerate((c, v) for c in ("B-M2", "B-F2") for v in ("open", "relaxed_down")):
        cx = 360 + 660 * i
        fit(d, (cx, 295), code + " / " + ("開き手" if variant == "open" else "自然手"), 610, 35, INK, True, "mm")
        row = rows[(code, variant)]
        source, view = read_view(render, row, "full_front")
        source = source.resize((sw, sh), Image.Resampling.LANCZOS)
        im.alpha_composite(source, (round(cx - sw / 2), 335))
        panels.append({"code": code, "variant": variant, "view": "full_front", "image": view["image"],
                       "image_sha256": sha256(render / view["image"]), "scale": overview_factor})
    footer(im, "PDF 2-5頁：男女左右の手 / 6-7頁：下ろし姿勢 / 8頁：全身 / 9-10頁：数値 / 11-12頁：長さ差")
    save(im, "v07-overview.png", out, records, panels)

    # Optional follow-up: equal fingers remain the primary open-hand candidate.
    # Four rows fit the A3 page with the SAME physical hand scale as pages 2-7.
    trial_width = 2 * tile_w + 300
    trial_y = [300 + i * (tile_h + 60) for i in range(4)]
    trial_height = trial_y[-1] + tile_h + 260
    for code in ("B-M2", "B-F2"):
        equal_data = json.loads((ROOT / rows[(code, "open")]["model"]).read_bytes())
        trial_data = json.loads((ROOT / rows[(code, "open_length_trial")]["model"]).read_bytes())
        old_es = {e["name"]: e for e in equal_data["elements"]}
        new_es = {e["name"]: e for e in trial_data["elements"]}
        length = lambda e: max(b - a for a, b in zip(e["from"], e["to"]))
        middle_change = length(new_es["hand_R_middle"]) - length(old_es["hand_R_middle"])
        little_change = length(new_es["hand_R_little"]) - length(old_es["hand_R_little"])
        im = canvas(trial_width, trial_height, f"{code}｜等長を基準に、長さ差だけを追加比較",
                    "等長の扇状案を先に確認。中指と小指の長さだけを変えた別案。採用未確定。")
        d = ImageDraw.Draw(im)
        panels = []
        for y, (side, angle, label) in zip(trial_y, (("R", "front", "右手 / 正面"), ("R", "oblique", "右手 / 斜め前"),
                                                        ("L", "front", "左手 / 正面"), ("L", "oblique", "左手 / 斜め前"))):
            for x, variant in ((100, "open"), (100 + tile_w + 100, "open_length_trial")):
                row = rows[(code, variant)]
                name = "等長・基準案" if variant == "open" else "長さ差・追加案"
                fit(d, (x + tile_w / 2, y - 29), label + " / " + name, tile_w, 32, INK, True, "mm")
                key = f"hand_{side}_{angle}"
                view = paste_native(im, render, row, key, x, y)
                panels.append({"code": code, "variant": variant, "view": key, "image": view["image"],
                               "image_sha256": sha256(render / view["image"]), "scale": 1.0})
        note_y = trial_y[-1] + tile_h + 15
        d = ImageDraw.Draw(im)
        fit(d, (90, note_y), f"中指 {middle_change:+.2f}u / 小指 {little_change:+.2f}u。掌・根元・開く方向・他3指の長さは基準案と同じ。",
            trial_width - 180, 30, INK, True)
        fit(d, (90, note_y + 53), "指先のそろい方だけを比較する。等長案の置き換えや、標準仕様の決定ではない。",
            trial_width - 180, 30, SECOND)
        footer(im, "4段とも同じ撮影倍率・同じ画角。手首を含む。全身・自然手は基準の等長案で比較。")
        save(im, f"{code}-length-trial.png", out, records, panels)

    args.proof_dir.mkdir(parents=True, exist_ok=True)
    report = {"figure_count": len(records), "figures": records,
              "source_manifest_sha256": sha256(render / "manifest.json"),
              "hand_panel_scale": {"width_px": tile_w, "height_px": tile_h, "vertical_span_u": span, "composition_scale": 1.0},
              "full_body_scale": {"width_px": fw, "height_px": fh, "vertical_span_u": fspan, "composition_scale": factor},
              "geometry_edit_in_compositor": False, "visual_review": "required after generation"}
    (args.proof_dir / "figure-composition.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"figures": len(records), "files": [r["file"] for r in records]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
