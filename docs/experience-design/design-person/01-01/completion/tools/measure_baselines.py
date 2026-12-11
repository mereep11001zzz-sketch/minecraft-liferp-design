#!/usr/bin/env python3
"""Read saved LifeRP baseline candidates; never generate or modify models.

Usage: python measure_baselines.py --repo REPO --out OUTPUT_DIR
Dependencies: Python 3 standard library and Pillow (embedded PNG inspection).
Coordinates and saved Euler rotation are measured as Rz @ Ry @ Rx, matching
the existing v16/v17 review renderer. This is a static data audit, not a GUI,
animation, anthropometric, gameplay or owner-adoption verification.
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import itertools
import json
import math
import subprocess
from pathlib import Path

from PIL import Image

COMMIT = "6aca0dd13cce3ab33e78db01f42ec98c4db11be8"
ROOT = Path("docs/experience-design/design-person/01-01/roughs/b-m2-b-f2")
PAIRS = (("B-M2", 16), ("B-F2", 17))
POSES = ("open", "relaxed_down")
FACES = ("north", "east", "south", "west", "up", "down")
EPS = 1e-8


def clean(value):
    if isinstance(value, float):
        return 0.0 if abs(value) < 1e-12 else round(value, 12)
    if isinstance(value, (list, tuple)):
        return [clean(x) for x in value]
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    return value


def transform(element, point):
    x, y, z = [point[i] - element["origin"][i] for i in range(3)]
    rx, ry, rz = map(math.radians, element.get("rotation", [0, 0, 0]))
    y, z = math.cos(rx) * y - math.sin(rx) * z, math.sin(rx) * y + math.cos(rx) * z
    x, z = math.cos(ry) * x + math.sin(ry) * z, -math.sin(ry) * x + math.cos(ry) * z
    x, y = math.cos(rz) * x - math.sin(rz) * y, math.sin(rz) * x + math.cos(rz) * y
    return [x + element["origin"][0], y + element["origin"][1], z + element["origin"][2]]


def vertices(element):
    return [transform(element, p) for p in itertools.product(*zip(element["from"], element["to"]))]


def bounds(points):
    lo = [min(p[i] for p in points) for i in range(3)]
    hi = [max(p[i] for p in points) for i in range(3)]
    return {"min_xyz_u": lo, "max_xyz_u": hi,
            "extent_xyz_u": [hi[i] - lo[i] for i in range(3)]}


def dims(element):
    return [element["to"][i] - element["from"][i] for i in range(3)]


def box_row(code, version, pose, source, element):
    bbox = bounds(vertices(element))
    row = {"candidate": code, "version": f"v{version}", "pose": pose,
           "element": element["name"], "source_path": source,
           "axis_note": ("hand: local X=length, Y=width, Z=thickness; world orientation varies with pose"
                         if element["name"].startswith("hand_") else
                         "raw local X/Y/Z extents; arm long axis=Y; foot long axis=Z")}
    for key, values in (("from", element["from"]), ("to", element["to"]),
                        ("local_extent", dims(element)), ("source_origin", element["origin"]),
                        ("rotation_deg", element.get("rotation", [0, 0, 0])),
                        ("world_min", bbox["min_xyz_u"]), ("world_max", bbox["max_xyz_u"]),
                        ("world_extent", bbox["extent_xyz_u"])):
        row.update({f"{key}_{axis}": values[i] for i, axis in enumerate("xyz")})
    return clean(row)


def uv_audit(model):
    rw, rh = model["resolution"]["width"], model["resolution"]["height"]
    rects, errors = [], []
    assigned_pixels = set()
    for element in model["elements"]:
        for face_name in FACES:
            face = element["faces"][face_name]
            u0, v0, u1, v1 = face["uv"]
            rect = [min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1)]
            if not all(float(x).is_integer() for x in face["uv"]):
                errors.append([element["name"], face_name, "noninteger UV"])
            if not (0 <= rect[0] < rect[2] <= rw and 0 <= rect[1] < rect[3] <= rh):
                errors.append([element["name"], face_name, "empty/outside atlas"])
            if face.get("texture") != 0 or face.get("rotation", 0) != 0:
                errors.append([element["name"], face_name, "unexpected plain texture/rotation"])
            rects.append((element["name"], face_name, rect))
            if all(float(x).is_integer() for x in rect):
                assigned_pixels.update(itertools.product(range(int(rect[0]), int(rect[2])),
                                                         range(int(rect[1]), int(rect[3]))))
    min_gutter = math.inf
    overlap_pairs = 0
    for (an, af, a), (bn, bf, b) in itertools.combinations(rects, 2):
        xgap = max(a[0] - b[2], b[0] - a[2], 0)
        ygap = max(a[1] - b[3], b[1] - a[3], 0)
        min_gutter = min(min_gutter, max(xgap, ygap))
        if min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1]):
            overlap_pairs += 1
        if max(xgap, ygap) < 1:
            errors.append([an, af, bn, bf, "less than 1 px axis-separated gutter"])
    head = next(e for e in model["elements"] if e["name"] == "head")
    face_uv = head["faces"]["north"]["uv"]
    image_data = base64.b64decode(model["textures"][0]["source"].split(",", 1)[1])
    png = Image.open(io.BytesIO(image_data)).convert("RGBA")
    face_colors = sorted({png.getpixel((x, y)) for x in range(8, 16) for y in range(8, 16)})
    alpha_min = min(png.getpixel(xy)[3] for xy in assigned_pixels)
    return {"face_count": len(rects), "atlas_px": [rw, rh],
            "all_uv_integer_nonempty_inside": not any("UV" in str(e) or "atlas" in str(e) for e in errors),
            "face_uv": face_uv, "face_frame_is_8x8": face_uv == [8, 8, 16, 16],
            "face_frame_plain_rgba_colors": face_colors,
            "overlapping_face_pairs": overlap_pairs, "minimum_axis_separation_px": min_gutter,
            "assigned_pixel_count": len(assigned_pixels), "minimum_assigned_alpha": alpha_min,
            "embedded_plain_png_sha256": hashlib.sha256(image_data).hexdigest(), "errors": errors,
            "limits": "Atlas coordinates and existing plain pixels only; mip/filter/color-bleed behavior in Blockbench/MOD and future size variants is not verified."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    repo, out = args.repo.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    rows, results, checks = [], [], []
    loaded = {}
    for code, version in PAIRS:
        for pose in POSES:
            relative = ROOT / f"v{version}/models/LifeRP_{code}_{pose}_plain_v{version}.bbmodel"
            raw = (repo / relative).read_bytes()
            saved = subprocess.check_output(["git", "show", f"{COMMIT}:{relative.as_posix()}"], cwd=repo)
            model = json.loads(raw)
            elements = {e["name"]: e for e in model["elements"]}
            loaded[(code, pose)] = model
            if model["groups"] or any(isinstance(item, dict) for item in model["outliner"]):
                raise ValueError("Grouped transforms require explicit treatment before measurement")
            if any(e.get("type", "cube") != "cube" or e.get("inflate", 0) != 0 for e in model["elements"]):
                raise ValueError("Non-cube/inflated geometry requires explicit treatment before measurement")
            for element in model["elements"]:
                rows.append(box_row(code, version, pose, relative.as_posix(), element))
            all_points = [p for e in model["elements"] for p in vertices(e)]
            bbox = bounds(all_points)
            side_error = 0.0
            for name, element in elements.items():
                if "_R" not in name:
                    continue
                mirrored = [[-p[0], p[1], p[2]] for p in vertices(element)]
                other = vertices(elements[name.replace("_R", "_L")])
                for point in mirrored:
                    side_error = max(side_error, min(max(abs(a-b) for a, b in zip(point, q)) for q in other))
            foot_floors = {side: min(p[1] for p in vertices(elements[f"leg_{side}_foot"])) for side in ("R", "L")}
            source_origins = {name: elements[name]["origin"] for name in
                              ("arm_R_upper", "arm_L_upper", "arm_R_lower", "arm_L_lower", "hand_R_palm", "hand_L_palm")}
            uv = uv_audit(model)
            results.append({"candidate": code, "version": f"v{version}", "pose": pose,
                            "source_path": relative.as_posix(), "source_commit": COMMIT,
                            "source_sha256": hashlib.sha256(raw).hexdigest(), "matches_commit_bytes": raw == saved,
                            "box_count": len(elements), "face_count": sum(len(e["faces"]) for e in elements.values()),
                            "world_bounds": bbox, "whole_height_u": bbox["extent_xyz_u"][1],
                            "whole_height_m": bbox["extent_xyz_u"][1] / 16,
                            "foot_floor_y_u": foot_floors, "bilateral_vertex_error_u": side_error,
                            "head_top_y_u": max(p[1] for p in vertices(elements["head"])),
                            "pelvis_top_y_u": elements["pelvis"]["to"][1],
                            "pelvis_bottom_y_u": elements["pelvis"]["from"][1],
                            "source_origins_u": source_origins,
                            "palms_world_centers_u": {side: transform(elements[f"hand_{side}_palm"],
                                 [(a+b)/2 for a, b in zip(elements[f"hand_{side}_palm"]["from"],
                                                        elements[f"hand_{side}_palm"]["to"])]) for side in ("R", "L")},
                            "eye_height_u": None, "sitting_height_u": None, "waist_height_u": None,
                            "inseam_u": None, "static_mass_center_u": None,
                            "missing_landmarks_note": "No named eye/sitting/waist/inseam/mass landmark or accepted measurement pose is stored. Pelvis boundaries and arm/palm origins above are raw source geometry, not approved anatomical or joint landmarks.",
                            "uv": uv})
            checks.append({"candidate": code, "pose": pose,
                           "matches_fixed_source": raw == saved,
                           "all_local_extents_positive": all(min(dims(e)) > 0 for e in elements.values()),
                           "both_feet_y0": all(abs(v) <= EPS for v in foot_floors.values()),
                           "bilateral_geometry_matches": side_error <= EPS,
                           "empty_group_and_animation_data": model["groups"] == [] and model["animations"] == [],
                           "uv_audit_pass": not uv["errors"] and uv["face_frame_is_8x8"] and uv["minimum_assigned_alpha"] == 255})
    pose_comparisons = []
    for code, version in PAIRS:
        a = {e["name"]: e for e in loaded[(code, "open")]["elements"]}
        b = {e["name"]: e for e in loaded[(code, "relaxed_down")]["elements"]}
        differences = {name: max(abs(x-y) for x, y in zip(dims(a[name]), dims(b[name]))) for name in a}
        pose_comparisons.append({"candidate": code, "same_part_names": set(a) == set(b),
                                 "maximum_local_extent_difference_u": max(differences.values()),
                                 "local_extents_equal_with_tolerance": max(differences.values()) <= EPS,
                                 "uv_equal": all(a[name]["faces"] == b[name]["faces"] for name in a),
                                 "plain_texture_equal": loaded[(code, "open")]["textures"][0]["source"] == loaded[(code, "relaxed_down")]["textures"][0]["source"]})
    summary = {"edition": "P01-01-COMP-R1", "source_commit": COMMIT,
               "scope": "Existing adult candidates only, no geometry changes or adoption decision.",
               "units": {"u_per_m": 16, "block_per_m": 1, "axes": "+Y up, -Z front; side labels inherited from source"},
               "tolerance_u": EPS, "rotation_rule": "Rz @ Ry @ Rx about each saved element origin; groups empty",
               "measurement_policy": "Whole height/world bounds are measured; raw source anchors are labeled explicitly. Missing approved landmarks remain null. Source origins do not approve joint axes or motion ranges.",
               "models": results, "pose_consistency": pose_comparisons, "checks": checks,
               "counts": {"distinct_body_candidates": 2, "pose_files": 4,
                          "unique_boxes_without_pose_duplicates": 56, "unique_faces_without_pose_duplicates": 336,
                          "csv_box_pose_rows": len(rows)},
               "not_verified": ["adoption", "formal measurement standing pose", "eye and sitting-height reference",
                                "age/height/body-composition variants", "joint and dynamic contacts",
                                "all visible self-intersections", "Blockbench GUI", "MOD", "runtime color bleeding"]}
    (out / "baseline-measurements.json").write_text(json.dumps(clean(summary), ensure_ascii=False, indent=2) + "\n")
    with (out / "baseline-box-dimensions.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({"models": len(results), "box_rows": len(rows), "height_u": {r["candidate"]: r["whole_height_u"] for r in results},
                      "check_failures": [{k: v for k, v in row.items() if v is False} for row in checks if False in row.values()],
                      "pose_consistency": clean(pose_comparisons)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
