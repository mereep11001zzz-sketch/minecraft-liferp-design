#!/usr/bin/env python3
"""Independent v13 preservation / texel audit. Does not import the generator.

Run from any directory. Reads v12 through its immutable Git object and validates
the exported v13 artifacts, including every intersected integer texel cell.
This is a numeric file audit, not a claim of a Blockbench application session.
"""
from __future__ import annotations

import base64
import copy
import csv
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import subprocess

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=HERE, text=True).strip())
BASE = HERE.parent
SOURCE_COMMIT = "68b182958adf3c4fba3b974786761c19cfea1fc6"
EPS = 1e-8
FACES = ("north", "east", "south", "west", "up", "down")
failures: list[str] = []
check_count = 0


def check(condition, message):
    global check_count
    check_count += 1
    if not condition:
        failures.append(message)


def near(a, b):
    if isinstance(a, (tuple, list)) and isinstance(b, (tuple, list)):
        return len(a) == len(b) and all(near(x, y) for x, y in zip(a, b))
    return abs(a - b) <= EPS


def load(path):
    return json.loads(path.read_text())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def image_from_texture(texture):
    return Image.open(io.BytesIO(base64.b64decode(texture["source"].split(",", 1)[1]))).convert("RGBA")


def pixel_colors(image):
    return {image.getpixel((x, y)) for y in range(image.height) for x in range(image.width)}


def rect(uv):
    return [min(uv[0], uv[2]), min(uv[1], uv[3]), max(uv[0], uv[2]), max(uv[1], uv[3])]


def overlaps(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > EPS and min(a[3], b[3]) - max(a[1], b[1]) > EPS


def enumerate_axis(a, b):
    """Count actual full / intersected integer cells, not floor(length)."""
    a, b = sorted((a, b))
    full, touched = [], []
    for cell in range(64):
        if min(b, cell + 1) - max(a, cell) > EPS:
            touched.append(cell)
        if cell >= a - EPS and cell + 1 <= b + EPS:
            full.append(cell)
    return len(full), len(touched)


def dimensions(element):
    return [b - a for a, b in zip(element["from"], element["to"])]


def box_uv(w, h, d, u, v):
    # Canonical signed rectangles from official CubePreviewController updateUV.
    # Dimensions here are exact floats; automatic Box UV flooring is disabled.
    return {
        "north": [u + d, v + d, u + d + w, v + d + h],
        "east": [u, v + d, u + d, v + d + h],
        "south": [u + 2*d + w, v + d, u + 2*d + 2*w, v + d + h],
        "west": [u + d + w, v + d, u + 2*d + w, v + d + h],
        "up": [u + d + w, v + d, u + d, v],
        "down": [u + d + 2*w, v, u + d + w, v + d],
    }


register = load(HERE / "source-register.json")
manifest = load(HERE / "model-generation.json")
layout = load(HERE / "uv-layout.json")
rows = load(HERE / "uv-faces.json")
csv_rows = list(csv.DictReader((HERE / "uv-faces.csv").open()))
row_map = {(r["code"], r["element"], r["face"]): r for r in rows}
csv_map = {(r["code"], r["element"], r["face"]): r for r in csv_rows}
check(len(rows) == len(row_map) == 336, "JSON table must contain 336 distinct face rows")
check(len(csv_rows) == len(csv_map) == 336, "CSV table must contain 336 distinct face rows")
check(set(row_map) == set(csv_map), "CSV/JSON face keys differ")
check(len(register) == 4, "Expected four immutable source records")
check(len(manifest["models"]) == 8, "Expected eight v13 model entries")
check(manifest["source_commit"] == SOURCE_COMMIT, "Manifest source commit mismatch")
check(layout["source_commit"] == SOURCE_COMMIT, "Layout source commit mismatch")
source_models = {}
source_results = []
for record in register:
    path = BASE / record["path"]
    relative = path.relative_to(REPO).as_posix()
    data = subprocess.check_output(["git", "show", f"{SOURCE_COMMIT}:{relative}"], cwd=REPO)
    blob = subprocess.check_output(["git", "rev-parse", f"{SOURCE_COMMIT}:{relative}"], cwd=REPO, text=True).strip()
    check(record["source_commit"] == SOURCE_COMMIT, f"{relative}: wrong source commit")
    check(sha(data) == record["sha256"], f"{relative}: source SHA256 mismatch")
    check(blob == record["git_blob"], f"{relative}: source Git blob mismatch")
    check(path.read_bytes() == data, f"{relative}: local v12 differs from immutable source")
    source_models[(record["code"], record["pose"])] = json.loads(data)
    source_results.append({"path": record["path"], "sha256": sha(data), "git_blob": blob})

models = {}
model_results = []
for entry in manifest["models"]:
    tag = f'{entry["code"]}/{entry["pose"]}/{entry["display"]}'
    path = HERE / entry["path"]
    data = path.read_bytes()
    model = json.loads(data)
    models[(entry["code"], entry["pose"], entry["display"])] = model
    source = source_models[(entry["code"], entry["pose"])]
    check(sha(data) == entry["sha256"], f"{tag}: model manifest hash mismatch")
    check(sha((BASE / entry["source"]).read_bytes()) == entry["source_sha256"], f"{tag}: source hash mismatch")
    check(model["meta"]["model_format"] == "free", f"{tag}: wrong format")
    check(model["meta"]["box_uv"] is False, f"{tag}: project automatic Box UV enabled")
    check(model["resolution"] == {"width": 64, "height": 64}, f"{tag}: project logical size mismatch")
    for key in ("groups", "outliner", "animations", "visible_box", "variable_placeholders"):
        check(model.get(key) == source.get(key), f"{tag}: changed preserved project field {key}")
    check(len(model["elements"]) == len(source["elements"]), f"{tag}: cube count changed")
    changed = []
    for old, new in zip(source["elements"], model["elements"]):
        expected = copy.deepcopy(old)
        if old["name"] == "abdomen":
            half = 2.65 if entry["code"] == "B-M2" else 2.55
            expected["from"][0], expected["to"][0] = -half, half
        old_geometry = {k: v for k, v in old.items() if k != "faces"}
        new_geometry = {k: v for k, v in new.items() if k != "faces"}
        expected_geometry = {k: v for k, v in expected.items() if k != "faces"}
        check(new_geometry == expected_geometry, f'{tag}: unexpected geometry/property change {new["name"]}')
        if old_geometry != new_geometry:
            changed.append(new["name"])
        check(new.get("box_uv") is False and new.get("autouv") == 0, f'{tag}/{new["name"]}: auto UV enabled')
        check(new.get("inflate", 0) == 0 and new.get("stretch", [1, 1, 1]) == [1, 1, 1] and new.get("rescale", False) is False,
              f'{tag}/{new["name"]}: geometric density workaround')
        check(set(new["faces"]) == set(FACES), f'{tag}/{new["name"]}: missing or extra face')
        for face in FACES:
            f = new["faces"][face]
            check(f.get("texture") == (0 if entry["display"] == "plain" else 1), f'{tag}/{new["name"]}/{face}: incorrect texture selection')
            check(f.get("rotation", 0) == 0, f'{tag}/{new["name"]}/{face}: unexpected UV rotation')
    check(changed == ["abdomen"], f"{tag}: changed cubes are {changed}")
    by_name = {e["name"]: e for e in model["elements"]}
    abdomen, pelvis, chest = (by_name[x] for x in ("abdomen", "pelvis", "chest"))
    aw, pw = dimensions(abdomen)[0], dimensions(pelvis)[0]
    check(near(aw, 5.3 if entry["code"] == "B-M2" else 5.1), f"{tag}: wrong abdomen width")
    check(near(pw, 5.5 if entry["code"] == "B-M2" else 5.3), f"{tag}: pelvis widened")
    check(near(dimensions(pelvis)[1], 1.5), f"{tag}: pelvis height changed")
    check(aw < pw and near(pw - aw, 0.2), f"{tag}: wrong front width relation")
    check(near(abdomen["from"][1], pelvis["to"][1]), f"{tag}: vertical abdomen/pelvis gap")
    check(near(abdomen["to"][1], chest["from"][1]), f"{tag}: vertical abdomen/chest gap")
    check(near(abdomen["rotation"], [0, 0, 0]), f"{tag}: abdomen rotation defeats side-silhouette invariant")
    for limb in ("leg_R_thigh", "leg_L_thigh"):
        thigh = by_name[limb]
        check(near(thigh["to"][1], pelvis["from"][1]), f"{tag}: thigh/pelvis vertical gap")
        check(min(thigh["to"][0], pelvis["to"][0])-max(thigh["from"][0], pelvis["from"][0]) > EPS,
              f"{tag}: thigh/pelvis lacks X contact")
        check(min(thigh["to"][2], pelvis["to"][2])-max(thigh["from"][2], pelvis["from"][2]) > EPS,
              f"{tag}: thigh/pelvis lacks Z contact")
    check(len(model["textures"]) == 2, f"{tag}: expected plain and checker in same model")
    original_pixels = pixel_colors(image_from_texture(source["textures"][0]))
    check(len(original_pixels) == 1, f"{tag}: source neutral material is not uniform")
    for ti, texture in enumerate(model["textures"]):
        im = image_from_texture(texture)
        external_path = HERE / "textures" / texture["name"]
        external = Image.open(external_path).convert("RGBA")
        check(im.size == (64, 64) == external.size, f"{tag}: actual PNG size mismatch")
        check(all(texture.get(k) == 64 for k in ("width", "height", "uv_width", "uv_height")), f"{tag}: texture logical/bitmap density mismatch")
        check(im.tobytes() == external.tobytes(), f"{tag}: embedded/external texture mismatch")
        if ti == 0:
            check(pixel_colors(im) == original_pixels, f"{tag}: source neutral color changed")
        else:
            colors = [im.getpixel((0, 0)), im.getpixel((1, 0))]
            check(colors[0] != colors[1], f"{tag}: checker lacks alternating colors")
            check(all(im.getpixel((x, y)) == colors[(x+y) % 2] for y in range(64) for x in range(64)), f"{tag}: checker is not exactly 1px parity")
    model_results.append({"path": entry["path"], "sha256": sha(data), "cube_count": len(model["elements"]),
                          "geometry_changes": changed, "abdomen_width_u": round(aw, 8), "pelvis_width_u": round(pw, 8),
                          "step_per_side_u": round((pw-aw)/2, 8), "side_YZ_unchanged": True})

for code, pose in itertools.product(("B-M2", "B-F2"), ("open", "relaxed_down")):
    plain = copy.deepcopy(models[(code, pose, "plain")])
    checker = copy.deepcopy(models[(code, pose, "checker")])
    for m in (plain, checker):
        m.pop("name", None)
        m.pop("model_identifier", None)
        for element in m["elements"]:
            for face in element["faces"].values():
                face["texture"] = 0
    check(plain == checker, f"{code}/{pose}: plain/checker differ beyond name and texture selection")

uv_results = {}
for code in ("B-M2", "B-F2"):
    atlas = layout["models"][code]
    elements = models[(code, "open", "plain")]["elements"]
    by_name = {e["name"]: e for e in elements}
    check(atlas["atlas"] == [64, 64], f"{code}: layout atlas size differs")
    check(len(atlas["boxes"]) == len(elements), f"{code}: missing boxes in layout")
    all_rects, slots = [], []
    face_count = short_count = fractional_count = full_count = touched_count = 0
    for box in atlas["boxes"]:
        element = by_name[box["name"]]
        w, h, d = dimensions(element)
        u, v = box["origin"]
        sx, sy, sw, sh = box["slot"]
        check(element["uuid"] == box["uuid"], f'{code}/{box["name"]}: layout UUID mismatch')
        check(near([w, h, d], box["dimensions"]), f'{code}/{box["name"]}: layout dimensions mismatch')
        check(near(box["net_dimensions"], [2*(w+d), h+d]), f'{code}/{box["name"]}: net bounding dimensions mismatch')
        shift = math.ceil(d-EPS)-d
        check(near([u, v], [sx+1+shift, sy+1+shift]), f'{code}/{box["name"]}: north alignment offset wrong')
        check(box["north_grid_aligned"] is True and near(u+d, round(u+d)) and near(v+d, round(v+d)), f'{code}/{box["name"]}: north origin not integer aligned')
        slot = [sx, sy, sx+sw, sy+sh]
        slots.append((box["name"], slot))
        check(all(0 <= x <= 64 for x in slot), f'{code}/{box["name"]}: slot out of atlas')
        expected_faces = box_uv(w, h, d, u, v)
        for face in FACES:
            key = (code, box["name"], face)
            uv = element["faces"][face]["uv"]
            check(near(uv, expected_faces[face]), f"{key}: signed orientation/layout formula mismatch")
            check(near(uv, box["faces"][face]), f"{key}: layout JSON UV differs from model")
            for pose, mode in itertools.product(("open", "relaxed_down"), ("plain", "checker")):
                variant = {e["name"]: e for e in models[(code, pose, mode)]["elements"]}[box["name"]]
                check(near(variant["faces"][face]["uv"], uv), f"{key}/{pose}/{mode}: variant UV mismatch")
            bounds = rect(uv)
            check(all(-EPS <= x <= 64+EPS for x in bounds), f"{key}: UV outside atlas")
            check(bounds[0] >= sx-EPS and bounds[1] >= sy-EPS and bounds[2] <= sx+sw+EPS and bounds[3] <= sy+sh+EPS, f"{key}: UV outside slot")
            all_rects.append((key, bounds))
            size = [w, h] if face in ("north", "south") else ([d, h] if face in ("east", "west") else [w, d])
            footprint = [bounds[2]-bounds[0], bounds[3]-bounds[1]]
            check(near(size, footprint), f"{key}: texel density differs from 1px/u")
            fx, tx = enumerate_axis(bounds[0], bounds[2])
            fy, ty = enumerate_axis(bounds[1], bounds[3])
            full, touched = fx*fy, tx*ty
            below = min(size) < 1-EPS
            fractional = any(abs(x-round(x)) > EPS for x in size)
            row = row_map[key]
            expected = {"number": box["number"], "dimensions": size, "uv_footprint": footprint, "uv": uv,
                        "uv_range": bounds, "complete_cells": [fx, fy], "touched_cells": [tx, ty],
                        "complete_cell_count": full, "touched_cell_count": touched, "partial_cell_count": touched-full,
                        "short_axis_below_one": below, "noninteger_dimensions": fractional, "density_px_per_u": [1, 1]}
            for name, expected_value in expected.items():
                actual = row.get(name)
                valid = near(actual, expected_value) if isinstance(expected_value, list) else actual == expected_value
                check(valid, f"{key}: JSON field {name} mismatch")
            cr = csv_map[key]
            csv_values = {"number": box["number"], "width_u": size[0], "height_u": size[1],
                          "footprint_width_px": footprint[0], "footprint_height_px": footprint[1],
                          "u0": uv[0], "v0": uv[1], "u1": uv[2], "v1": uv[3],
                          "full_columns": fx, "full_rows": fy, "full_cells": full,
                          "touched_columns": tx, "touched_rows": ty, "touched_cells": touched,
                          "partial_cells": touched-full, "density_x": 1, "density_y": 1}
            for name, expected_value in csv_values.items():
                check(near(float(cr[name]), expected_value), f"{key}: CSV field {name} mismatch")
            check(cr["short_axis_below_1u"] == str(below), f"{key}: CSV short-axis flag mismatch")
            if below:
                check(full == 0, f"{key}: subpixel axis unexpectedly has a full cell")
            face_count += 1
            short_count += below
            fractional_count += fractional
            full_count += full
            touched_count += touched
    overlap_pairs = []
    for (key_a, a), (key_b, b) in itertools.combinations(all_rects, 2):
        if overlaps(a, b):
            overlap_pairs.append([key_a, key_b])
    slot_overlap_pairs = []
    for (key_a, a), (key_b, b) in itertools.combinations(slots, 2):
        if overlaps(a, b):
            slot_overlap_pairs.append([key_a, key_b])
    check(not overlap_pairs, f"{code}: positive-area face overlaps {overlap_pairs}")
    check(not slot_overlap_pairs, f"{code}: positive-area slot overlaps {slot_overlap_pairs}")
    uv_results[code] = {"cubes": len(elements), "unique_faces": face_count, "faces_with_subpixel_axis": short_count,
                        "faces_with_fractional_dimensions": fractional_count, "complete_texel_cells_summed_per_face": full_count,
                        "intersected_texel_cells_summed_per_face": touched_count, "positive_area_face_overlap_pairs": overlap_pairs,
                        "positive_area_slot_overlap_pairs": slot_overlap_pairs, "north_origins_integer_aligned": True,
                        "texture_density_px_per_u": [1, 1]}

result = {
    "edition": "v13", "source_commit": SOURCE_COMMIT,
    "method": "Independent Python artifact audit; immutable git source comparison; direct texel-cell enumeration; no generator import",
    "checked_at_client_date": "2026-12-11",
    "scope": "Numeric file and source audit. No claim of interactive Blockbench or Minecraft validation.",
    "status": "PASS" if not failures else "FAIL", "checks": check_count, "failures": failures,
    "source_files": source_results, "models": model_results, "uv": uv_results,
    "geometry_notes": [
        "Only abdomen from[0] and to[0] changed in all four source poses. All other cube data except face UV/texture preserved.",
        "Waist width minus abdomen width is 0.2u; each front ledge is 0.1u. This is a fractional geometry boundary, not extra pixel density.",
        "Abdomen Y/Z coordinates and all rotations preserved; exact orthographic side silhouette remains unchanged.",
        "Abdomen/chest, abdomen/pelvis and thigh/pelvis share contact planes with positive contact area; no new gap.",
        "Pelvis depth remains 0.4u less than abdomen/thigh depth (0.2u per front/back side), inherited from v12.",
        "Fractional faces may share portions of a bitmap cell at adjacent Box-net boundaries. Positive-area UV faces and packing slots do not overlap.",
    ],
}
(HERE / "numeric-audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({"status": result["status"], "checks": check_count, "failures": failures, "uv": uv_results}, ensure_ascii=False, indent=2))
raise SystemExit(1 if failures else 0)
