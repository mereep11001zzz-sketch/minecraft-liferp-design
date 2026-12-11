#!/usr/bin/env python3
"""Exact chest cross-sections from saved BODY-R1/BODY-R2 bbmodel cuboids.

Each polygon is the convex hull of the real oriented cube's edges intersected
with X=right-breast center. No outline is inferred, rounded or hand corrected.
The Z axis is reversed on paper: rear (+Z) is left, front (-Z) is right.

Default: the three requested before/after comparisons and data/sections.json.
An explicit pair can be rendered with --before, --after, --output and --title.
Functions render_section(...) and render_comparison(...) return provenance.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon, Patch
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation

EDITION = Path(__file__).resolve().parents[1]
BASE = EDITION.parent / "body-r1"
REPO = next(p for p in EDITION.parents if (p / ".git").exists())
FONT_PATH = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
if not FONT_PATH.exists():
    raise FileNotFoundError("Noto CJK font required for Japanese section labels")
JP = font_manager.FontProperties(fname=str(FONT_PATH))
plt.rcParams.update({"font.family": JP.get_name(), "axes.unicode_minus": False,
                     "font.size": 11, "axes.linewidth": .6, "savefig.facecolor": "white"})
PARTS = ("abdomen", "chest", "neck", "breast_R")
STYLE = {
    "chest": {"label": "胸郭", "face": "#74BDCF", "edge": "#287387", "alpha": .45},
    "abdomen": {"label": "胴", "face": "#B6BEC5", "edge": "#657785", "alpha": .40},
    "neck": {"label": "首", "face": "#9DB5AE", "edge": "#496D63", "alpha": .40},
    "breast_R": {"label": "胸（右の回転箱）", "face": "#F1AB70", "edge": "#B66625", "alpha": .62},
}
EPS = 1e-9


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def clean(value):
    return np.asarray(value).round(12).tolist()


def vertices(part):
    origin = np.asarray(part["origin"], dtype=float)
    points = np.array(list(itertools.product(*zip(part["from"], part["to"]))))
    rotation = Rotation.from_euler("xyz", part.get("rotation", [0, 0, 0]), degrees=True).as_matrix()
    return (points - origin) @ rotation.T + origin


def world_center(part):
    origin = np.asarray(part["origin"], dtype=float)
    center = (np.asarray(part["from"]) + part["to"]) / 2
    rotation = Rotation.from_euler("xyz", part.get("rotation", [0, 0, 0]), degrees=True).as_matrix()
    return origin + rotation @ (center - origin)


def intersect_x(part, plane_x):
    """Return exact section vertices as [Y,Z] in convex boundary order."""
    points = vertices(part)
    hits = []
    for left in range(8):
        if abs(points[left, 0] - plane_x) <= EPS:
            hits.append(points[left])
        for bit in (1, 2, 4):
            right = left ^ bit
            if right < left:
                continue
            a, b = points[left], points[right]
            da, db = a[0] - plane_x, b[0] - plane_x
            if da * db < -EPS * EPS:
                t = -da / (db - da)
                hits.append(a + t * (b - a))
            elif abs(da) <= EPS and abs(db) <= EPS:
                hits += [a, b]
    if not hits:
        return []
    yz = np.unique(np.asarray(hits)[:, 1:3].round(12), axis=0)
    if len(yz) < 3 or np.linalg.matrix_rank(yz - yz.mean(axis=0), tol=EPS) < 2:
        return []
    hull = ConvexHull(yz)
    return clean(yz[hull.vertices])


def section_data(model_path, plane_x=None):
    path = Path(model_path).resolve()
    model = json.loads(path.read_text(encoding="utf-8"))
    if model.get("groups"):
        raise ValueError("This renderer expects flat cube transforms")
    parts = {part["name"]: part for part in model["elements"]}
    if "breast_R" not in parts or "chest" not in parts:
        raise ValueError("Chest and breast_R are required for this section")
    if plane_x is None:
        plane_x = float(world_center(parts["breast_R"])[0])
    polygons = {name: intersect_x(parts[name], plane_x) for name in PARTS if name in parts}
    if not polygons.get("chest") or not polygons.get("breast_R"):
        raise ValueError("The selected X plane must cut both chest and right breast")
    chest = np.asarray(polygons["chest"])
    breast = np.asarray(polygons["breast_R"])
    rear_z = float(chest[:, 1].max())
    front_z = float(chest[:, 1].min())
    breast_rear = float(breast[:, 1].max())
    clearance = rear_z - breast_rear
    return {"model_path": str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path),
            "source_sha256": sha256(path), "model_name": model.get("name"),
            "plane": {"axis": "X", "x_u": round(plane_x, 12),
                      "selection": "world center X of breast_R"},
            "polygon_coordinates": "Y,Z in u; convex boundary order",
            "polygons_yz_u": polygons,
            "chest_front_z_u": round(front_z, 12), "chest_rear_z_u": round(rear_z, 12),
            "breast_rear_z_u": round(breast_rear, 12),
            "rear_clearance_u": round(clearance, 12),
            "rear_breach_u": round(max(0.0, -clearance), 12),
            "global_breast_rear_z_u": round(float(vertices(parts["breast_R"])[:, 2].max()), 12),
            "global_chest_rear_z_u": round(float(vertices(parts["chest"])[:, 2].max()), 12),
            "cut_parts": [name for name, polygon in polygons.items() if polygon],
            "not_intersected_parts": [name for name, polygon in polygons.items() if not polygon]}


def common_limits(records):
    points = np.concatenate([np.asarray(poly) for record in records
                             for poly in record["polygons_yz_u"].values() if poly])
    y0 = float(np.floor((points[:, 0].min() - .55) * 2) / 2)
    y1 = float(np.ceil((points[:, 0].max() + 1.65) * 2) / 2)
    z0 = float(np.floor((points[:, 1].min() - .70) * 2) / 2)
    z1 = float(np.ceil((points[:, 1].max() + .70) * 2) / 2)
    return {"y_u": [y0, y1], "z_u": [z0, z1]}


def draw_section(ax, record, limits, title, stage):
    ax.set_facecolor("#FAFCFD")
    for name in PARTS:
        yz = record["polygons_yz_u"].get(name)
        if not yz:
            continue
        points = np.asarray(yz)
        style = STYLE[name]
        ax.add_patch(Polygon(points[:, ::-1], closed=True,
                             facecolor=style["face"], edgecolor=style["edge"],
                             alpha=style["alpha"], linewidth=1.4, zorder=3 if name == "breast_R" else 2))
        # A fully opaque contour avoids mistaking transparent overlap for a gap.
        closed = np.vstack((points, points[0]))
        ax.plot(closed[:, 1], closed[:, 0], color=style["edge"], linewidth=1.05, zorder=4)
    ax.set_ylim(*limits["y_u"])
    ax.set_xlim(limits["z_u"][1], limits["z_u"][0])
    ax.set_aspect("equal", adjustable="box")
    ax.set_axisbelow(True)
    ax.grid(axis="both", color="#DCE4E9", linewidth=.55)
    ax.set_yticks(np.arange(np.ceil(limits["y_u"][0]), np.floor(limits["y_u"][1]) + 1, 1))
    ax.tick_params(axis="both", labelsize=9, length=3, color="#8E9BA5")
    ax.set_ylabel("高さ Y（u）", fontsize=10, fontproperties=JP)
    ax.set_xlabel("前後座標 Z（u）", fontsize=10, fontproperties=JP)
    ax.set_title(title, fontsize=13, fontproperties=JP, pad=20)
    ax.text(0.0, 1.015, "← 背面（＋Z）", transform=ax.transAxes,
            fontsize=10, color="#405464", fontproperties=JP, va="bottom", ha="left")
    ax.text(1.0, 1.015, "前面（−Z） →", transform=ax.transAxes,
            fontsize=10, color="#405464", fontproperties=JP, va="bottom", ha="right")
    back, front = record["chest_rear_z_u"], record["chest_front_z_u"]
    for z in (back, front):
        ax.axvline(z, color="#287387", linewidth=.85, linestyle=(0, (5, 4)), alpha=.9, zorder=1)
    low = limits["y_u"][0] + .16
    for z, label, ha in ((back, "胸郭の背面", "right"), (front, "胸郭の前面", "left")):
        ax.text(z + (.10 if ha == "right" else -.10), low, label,
                color="#287387", fontsize=8.4, rotation=90,
                va="bottom", ha=ha, fontproperties=JP,
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": .82, "pad": 1})
    breast = np.asarray(record["polygons_yz_u"]["breast_R"])
    index = int(np.argmax(breast[:, 1]))
    rear_y, rear_z = breast[index]
    dimension_y = limits["y_u"][1] - .82
    color = "#B42B34" if record["rear_breach_u"] > 1e-8 else "#21734A"
    ax.plot([rear_z, rear_z], [rear_y, dimension_y], color=color,
            linestyle=(0, (3, 3)), linewidth=.9, zorder=5)
    ax.plot([rear_z], [rear_y], "o", color=color, markersize=4, zorder=6)
    ax.annotate("", xy=(back, dimension_y), xytext=(rear_z, dimension_y),
                arrowprops={"arrowstyle": "|-|", "color": color, "lw": 1.2}, zorder=6)
    clearance_text = (f"背面突出 {record['rear_breach_u']:.3f}u" if record["rear_breach_u"] > 1e-8
                      else f"背面まで {record['rear_clearance_u']:.3f}u")
    ax.text(.50, .963, clearance_text, transform=ax.transAxes,
            ha="center", va="top", color=color, fontsize=11.5, fontproperties=JP,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": .90, "pad": 2})
    ax.text(.5, -.15, f"{stage}  ｜  切断位置 X = {record['plane']['x_u']:.3f}u",
            transform=ax.transAxes, ha="center", va="top", fontsize=9.5, fontproperties=JP, color="#405464")


def finish_figure(fig, output, title, subtitle, paired=True):
    fig.suptitle(title, fontsize=18, x=.5, y=.97, fontproperties=JP, color="#173A50")
    fig.text(.5, .918, subtitle, ha="center", fontsize=11, fontproperties=JP, color="#405464")
    legend = [Patch(facecolor=STYLE[name]["face"], edgecolor=STYLE[name]["edge"],
                    alpha=STYLE[name]["alpha"], label=STYLE[name]["label"])
              for name in ("chest", "abdomen", "breast_R")]
    fig.legend(handles=legend, loc="lower center", bbox_to_anchor=(.5, .035), ncol=3,
               frameon=False, prop=font_manager.FontProperties(fname=str(FONT_PATH), size=10))
    fig.text(.5, .015, "保存原本の箱と切断面の交線。塗りの重なりは内部接合。1u = 6.25cm。",
             ha="center", fontsize=9, fontproperties=JP, color="#657785")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180, metadata={"Software": "LifeRP exact saved-cuboid section renderer",
                                          "Description": title})
    plt.close(fig)


def render_section(model_path, output, title, plane_x=None, limits=None, stage="保存原本"):
    record = section_data(model_path, plane_x)
    limits = limits or common_limits([record])
    fig, ax = plt.subplots(figsize=(6.2, 7.6), dpi=180)
    fig.subplots_adjust(left=.12, right=.96, bottom=.20, top=.82)
    draw_section(ax, record, limits, "右胸を通る真横の断面", stage)
    finish_figure(fig, output, title, "回転後の胸の後端と、胸郭の背面を比べる。", False)
    return {"id": Path(output).stem, "type": "single_section", "sections": [record],
            "common_limits": limits, "image": str(Path(output)), "image_sha256": sha256(output)}


def render_compact_section(model_path, output, limits, render_id):
    """Square section for the six-column PDF comparison; full detail stays in pairs.

    Match the root side/back camera's 8u square bounds, so cropped lower abdomen
    is explicit and consistent. Larger Japanese labels are used at page scale.
    """
    record = section_data(model_path)
    fig, ax = plt.subplots(figsize=(4, 4), dpi=180)
    fig.subplots_adjust(left=.16, right=.97, bottom=.245, top=.88)
    ax.set_facecolor("#FAFCFD")
    for name in PARTS:
        yz = record["polygons_yz_u"].get(name)
        if not yz:
            continue
        points = np.asarray(yz)
        style = STYLE[name]
        ax.add_patch(Polygon(points[:, ::-1], closed=True,
                             facecolor=style["face"], edgecolor=style["edge"],
                             alpha=style["alpha"], linewidth=1.4, zorder=3 if name == "breast_R" else 2))
        closed = np.vstack((points, points[0]))
        ax.plot(closed[:, 1], closed[:, 0], color=style["edge"], linewidth=1.4, zorder=4)
    ax.set_ylim(*limits["y_u"])
    ax.set_xlim(limits["z_u"][1], limits["z_u"][0])
    ax.set_aspect("equal", adjustable="box")
    ax.set_axisbelow(True)
    ax.grid(color="#DCE4E9", linewidth=.6)
    ax.set_yticks(np.arange(np.ceil(limits["y_u"][0] / 2) * 2, limits["y_u"][1], 2))
    ax.set_xticks([2, 0, -2])
    ax.tick_params(axis="both", labelsize=13, length=2, color="#8E9BA5")
    ax.set_ylabel("Y(u)", fontsize=14, labelpad=0)
    ax.set_xlabel("Z(u)", fontsize=14, labelpad=-1)
    ax.text(0, 1.03, "背面", transform=ax.transAxes, ha="left", va="bottom", fontsize=15,
            fontproperties=JP, color="#405464")
    ax.text(1, 1.03, "前面", transform=ax.transAxes, ha="right", va="bottom", fontsize=15,
            fontproperties=JP, color="#405464")
    back, front = record["chest_rear_z_u"], record["chest_front_z_u"]
    for z in (back, front):
        ax.axvline(z, color="#287387", linewidth=1.0, linestyle=(0, (4, 3)), zorder=1)
    breast = np.asarray(record["polygons_yz_u"]["breast_R"])
    rear_y, rear_z = breast[int(np.argmax(breast[:, 1]))]
    dimension_y = limits["y_u"][1] - .90
    color = "#B42B34" if record["rear_breach_u"] > 1e-8 else "#21734A"
    ax.plot([rear_z, rear_z], [rear_y, dimension_y], color=color,
            linestyle=(0, (3, 3)), linewidth=1.2, zorder=5)
    ax.plot([rear_z], [rear_y], "o", color=color, markersize=4, zorder=6)
    ax.annotate("", xy=(back, dimension_y), xytext=(rear_z, dimension_y),
                arrowprops={"arrowstyle": "|-|", "color": color, "lw": 1.2}, zorder=6)
    text = (f"突出 {record['rear_breach_u']:.3f}u" if record["rear_breach_u"] > 1e-8
            else f"余裕 {record['rear_clearance_u']:.3f}u")
    ax.text(.5, .98, text, transform=ax.transAxes, ha="center", va="top", color=color,
            fontsize=14, fontproperties=JP,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": .9, "pad": 1})
    fig.text(.5, .067, f"青：胸郭　橙：胸\nX={record['plane']['x_u']:.3f}uで切断", ha="center", va="center",
             fontsize=12.5, fontproperties=JP, linespacing=1.25, color="#405464")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180, metadata={"Software": "LifeRP exact saved-cuboid section renderer",
                                          "Description": render_id})
    # These coordinates include plot margins. The floor is outside this detail
    # frame and must not be drawn across the technical labels by the compositor.
    fig.canvas.draw()
    width, height = fig.canvas.get_width_height()
    px = ax.transData.transform((0, 0))
    bbox = ax.get_window_extent()
    pixel_span = (bbox.height / (limits["y_u"][1] - limits["y_u"][0]))
    plt.close(fig)
    return {"id": render_id, "model_path": record["model_path"], "source_sha256": record["source_sha256"],
            "views": {"section": {"image": output.name, "image_sha256": sha256(output),
                                    "width": width, "height": height,
                                    "projection": "orthographic", "direction": [1, 0, 0],
                                    "center": [record["plane"]["x_u"], sum(limits["y_u"])/2, sum(limits["z_u"])/2],
                                    "span": limits["y_u"][1]-limits["y_u"][0],
                                    "common_bounds": limits, "floor_origin_px": [float(px[0]), float(height-px[1])],
                                    "pixels_per_u_vertical": pixel_span,
                                    "plot_box_px": [float(bbox.x0),float(height-bbox.y1),float(bbox.x1),float(height-bbox.y0)],
                                    "selected_names": record["cut_parts"], "section_x_u": record["plane"]["x_u"],
                                    "slice_method": "Exact saved OBB edge / X plane intersections; no inference",
                                    "section_data": record}}}


def render_comparison(before_path, after_path, output, case_id, title, limits=None):
    before = section_data(before_path)
    after = section_data(after_path)
    limits = limits or common_limits([before, after])
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 7.7), dpi=180)
    fig.subplots_adjust(left=.075, right=.98, bottom=.20, top=.82, wspace=.26)
    draw_section(axes[0], before, limits, "修正前", "BODY-R1")
    draw_section(axes[1], after, limits, "修正後", "BODY-R2")
    finish_figure(fig, output, title, "同じケースを同じ縮尺で比較。胸郭を揃え、胸の取り付け位置を見る。")
    return {"id": case_id, "type": "before_after_section", "sections": [before, after],
            "common_limits": limits, "same_unit_scale": True,
            "horizontal_direction": "+Z/back left; -Z/front right", "image": str(Path(output)),
            "image_sha256": sha256(output)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", type=Path)
    parser.add_argument("--after", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--title", default="女性の胸｜取り付け位置の断面")
    parser.add_argument("--id", default="custom")
    parser.add_argument("--render-output", type=Path,
                        help="Also write eight compact single sections and data/section-render-records.json")
    args = parser.parse_args()
    if args.before or args.after or args.output:
        if not all((args.before, args.after, args.output)):
            parser.error("--before, --after and --output must be supplied together")
        records = [render_comparison(args.before, args.after, args.output, args.id, args.title)]
    else:
        records = []
        for cid, title in (("F-lean", "女性・細身｜胸の取り付け断面"),
                           ("F-thorax-low", "女性・薄い胸郭｜胸の取り付け断面"),
                           ("F-muscle-low", "女性・低筋量｜胸の取り付け断面"),
                           ("F-tall-lean", "女性・高身長で細身｜胸の取り付け断面")):
            old = BASE / "models" / (cid + "__measurement.bbmodel")
            new = EDITION / "models" / (cid + "__measurement.bbmodel")
            if not old.exists() or not new.exists():
                raise FileNotFoundError(f"Saved source or revised model missing: {cid}; no model is generated here")
            output = EDITION / "figures" / ("section-" + cid + "-before-after.png")
            records.append(render_comparison(old, new, output, cid, title))
        if args.render_output:
            jobs = {job["id"]: job for job in json.loads((EDITION/"data/render-jobs.json").read_text())["jobs"]}
            compact = []
            for record in records:
                cid = record["id"]
                view = next(v for v in jobs["before-"+cid]["views"] if v["name"] == "side")
                yc, zc = view["center"][1:]
                span = view["span"]
                bounds = {"y_u": [yc-span/2,yc+span/2], "z_u": [zc-span/2,zc+span/2]}
                for index, prefix in ((0,"before-"),(1,"detail-")):
                    rid = prefix+cid
                    src = REPO/record["sections"][index]["model_path"]
                    compact.append(render_compact_section(src,args.render_output/(rid+"__section.png"),bounds,rid))
            compact_path = EDITION/"data/section-render-records.json"
            compact_path.write_text(json.dumps({"version":"P01-01-BODY-R2", "merge_policy":"Merge only views.section into matching id; preserve side/back records", "models":compact},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    for record in records:
        path = Path(record["image"]).resolve()
        record["image"] = str(path.relative_to(EDITION)) if path.is_relative_to(EDITION) else str(path)
    manifest = {"version": "P01-01-BODY-R2", "generator": str(Path(__file__).relative_to(REPO)),
                "generator_sha256": sha256(__file__),
                "method": "Intersect all 12 edges of each saved OBB with constant X; retain convex hull in YZ. No inferred geometry.",
                "japanese_labels": True, "unit": "1m = 16u", "figures": records}
    destination = EDITION / "data" / "sections.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"sections": len(records), "manifest": str(destination)}))


if __name__ == "__main__":
    main()
