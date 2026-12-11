#!/usr/bin/env python3
"""Build the v15 static design comparison directly from the published v14 models.

Only male palm cross-sections and female chest/abdomen widths plus the required
breast cubes change. Existing per-face integer UV rectangles are retained because
all nearest-integer pixel budgets remain unchanged. This does not implement a MOD.
"""
from __future__ import annotations

import base64
import copy
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import uuid

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / "v14"
SOURCE_COMMIT = "68ebafc97b6d4024465fd3047a0ca74aae231025"
REPO = "https://github.com/mereep11001zzz-sketch/minecraft-liferp-design"
REPO_PREFIX = "docs/experience-design/design-person/01-01/roughs/b-m2-b-f2"
CODES = ("B-M2", "B-F2")
POSES = ("open", "relaxed_down")
VARIANTS = ("plain", "checker", "lines")
FACES = ("north", "east", "south", "west", "up", "down")
ATLAS = (48, 96)
PLAIN = (160, 160, 160, 255)
CHECK_LIGHT = (224, 224, 224, 255)
CHECK_DARK = (80, 80, 80, 255)
LINE_BASE = (216, 216, 216, 255)
LINE = (20, 160, 190, 255)
GEOMETRY_KEYS = ("from", "to", "origin", "rotation")


def r(v):
    return round(float(v), 10)


def dims(e):
    return [r(b - a) for a, b in zip(e["from"], e["to"])]


def face_size(size, face):
    w, h, d = size
    return {"north": [w, h], "south": [w, h], "east": [d, h],
            "west": [d, h], "up": [w, d], "down": [w, d]}[face]


def budget(value):
    return max(1, math.floor(float(value) + .5 + 1e-8))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def png_bytes(image):
    stream = io.BytesIO()
    image.save(stream, format="PNG", optimize=True)
    return stream.getvalue()


def write_png(path, image):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png_bytes(image))


def set_geometry(source, code):
    model = copy.deepcopy(source)
    elements = {e["name"]: e for e in model["elements"]}
    if code == "B-M2":
        for side in ("R", "L"):
            palm = elements[f"hand_{side}_palm"]
            lower = elements[f"arm_{side}_lower"]
            # Forearm local X/Z define its end-face width/thickness. Palm local
            # Y/Z define the corresponding cross-section in both saved poses.
            width, thickness = dims(lower)[0], dims(lower)[2]
            palm["from"][1] = r(palm["origin"][1] - width / 2)
            palm["to"][1] = r(palm["origin"][1] + width / 2)
            palm["from"][2] = r(palm["origin"][2] - thickness / 2)
            palm["to"][2] = r(palm["origin"][2] + thickness / 2)
    else:
        # 6.2u keeps the original open-pose shoulder contact plane at X=+/-3.1.
        for name, width in (("chest", 6.2), ("abdomen", 4.9)):
            elements[name]["from"][0] = -width / 2
            elements[name]["to"][0] = width / 2
        edge = dims(elements["chest"])[0] / 2
        for side, sign in (("R", 1), ("L", -1)):
            breast = elements[f"breast_{side}"]
            # Retain the 0.2u centre gap and 0.1u side overhang. The X pivot
            # moves +/-0.05u; Y/Z pivot and -35 degree downward rotation stay.
            breast["origin"][0] = r(sign * (.1 + edge / 2))
            breast["from"][0] = r(breast["origin"][0] - edge / 2)
            breast["to"][0] = r(breast["origin"][0] + edge / 2)
            breast["from"][1] = r(breast["origin"][1] - edge / 2)
            breast["to"][1] = r(breast["origin"][1] + edge / 2)
            breast["from"][2] = r(breast["origin"][2] - edge)
            breast["to"][2] = breast["origin"][2]
    return model


def make_rows(code, source, candidate, old_rows):
    old_elements = {e["name"]: e for e in source["elements"]}
    rows = []
    for number, e in enumerate(candidate["elements"], 1):
        size = dims(e)
        previous_size = dims(old_elements[e["name"]])
        assert list(map(budget, size)) == list(map(budget, previous_size))
        for face in FACES:
            old_row = old_rows[(code, e["name"], face)]
            row = copy.deepcopy(old_row)
            actual = face_size(size, face)
            original = face_size(previous_size, face)
            uv = e["faces"][face]["uv"]
            pixels = [abs(uv[2] - uv[0]), abs(uv[3] - uv[1])]
            expected = [8, 8] if e["name"] == "head" and face == "north" else face_size(list(map(budget, size)), face)
            assert pixels == expected
            units = [r(actual[i] / pixels[i]) for i in (0, 1)]
            density = [r(pixels[i] / actual[i]) for i in (0, 1)]
            exception = ("face_front_8x8_blank" if e["name"] == "head" and face == "north" else
                         "subunit_dimension" if min(actual) < 1 else
                         "integer_frame_resampling" if actual != pixels else "none")
            row.update({"number": number, "width_u": actual[0], "height_u": actual[1],
                        "width_px": pixels[0], "height_px": pixels[1], "uv": uv,
                        "px_per_u": density, "u_per_px": units, "cm_per_px": [r(u * 6.25) for u in units],
                        "stretch_ratio": units, "scale_change_pct": [r((u - 1) * 100) for u in units],
                        "anisotropy": r(max(density) / min(density)), "exception": exception,
                        "source_width_u": original[0], "source_height_u": original[1],
                        "physical_dimensions_changed": actual != original,
                        "belongs_to_changed_element": size != previous_size,
                        "uv_preserved_from_v14": uv == old_row["uv"]})
            assert row["uv_preserved_from_v14"]
            rows.append(row)
    return rows


def paste_patch(target, patch, row):
    u0, v0, u1, v1 = row["uv"]
    if u1 < u0:
        patch = patch.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if v1 < v0:
        patch = patch.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    target.paste(patch, (min(u0, u1), min(v0, v1)))


def make_textures(rows):
    images = {variant: Image.new("RGBA", ATLAS) for variant in VARIANTS}
    by_name = {}
    for row in rows:
        by_name.setdefault(row["element"], {})[row["face"]] = row
    for row in rows:
        width, height = row["width_px"], row["height_px"]
        shape = (width, height)
        paste_patch(images["plain"], Image.new("RGBA", shape, PLAIN), row)
        b = by_name[row["element"]]
        depth = b["east"]["width_px"]
        front_width = b["north"]["width_px"]
        offset = {"east": 0, "north": depth, "west": depth + front_width,
                  "south": depth + front_width + b["west"]["width_px"],
                  "up": depth, "down": depth + front_width}[row["face"]]
        checker = Image.new("RGBA", shape)
        for y in range(height):
            for x in range(width):
                checker.putpixel((x, y), CHECK_LIGHT if (x + y + offset) % 2 == 0 else CHECK_DARK)
        paste_patch(images["checker"], checker, row)
        diagnostic = Image.new("RGBA", shape, LINE_BASE)
        # Every side face has one source-pixel-wide band at the same local
        # height index. Cap faces remain neutral to distinguish cuts from leaks.
        if row["face"] in ("north", "east", "south", "west"):
            y = (height - 1) // 2
            ImageDraw.Draw(diagnostic).line((0, y, width - 1, y), fill=LINE, width=1)
        paste_patch(images["lines"], diagnostic, row)
    return images


def texture_record(code, variant, index, image):
    data = png_bytes(image)
    return {"name": f"{code}-{variant}-48x96.png",
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_URL, f"LifeRP-v15-{code}-{variant}")),
            "id": str(index), "width": 48, "height": 96, "uv_width": 48, "uv_height": 96,
            "internal": True, "mode": "bitmap", "render_mode": "default",
            "render_sides": "auto", "visible": True, "saved": False,
            "layers_enabled": False,
            "source": "data:image/png;base64," + base64.b64encode(data).decode("ascii")}


def geometry_metrics(code, pose, source, candidate, source_path):
    old_elements = {e["name"]: e for e in source["elements"]}
    changed = []
    unchanged = []
    for e in candidate["elements"]:
        old = old_elements[e["name"]]
        fields = [key for key in GEOMETRY_KEYS if e[key] != old[key]]
        if fields:
            changed.append({"element": e["name"], "uuid": e["uuid"], "changed_fields": fields,
                            "before": {k: old[k] for k in GEOMETRY_KEYS},
                            "after": {k: e[k] for k in GEOMETRY_KEYS},
                            "before_dimensions_u": dims(old), "after_dimensions_u": dims(e),
                            "dimension_delta_u": [r(a - b) for a, b in zip(dims(e), dims(old))],
                            "pivot_delta_u": [r(a - b) for a, b in zip(e["origin"], old["origin"])]})
        else:
            unchanged.append(e["name"])
    return {"code": code, "pose": pose, "source": str(source_path.relative_to(ROOT.parent)),
            "source_sha256": sha256(source_path.read_bytes()), "changed_elements": changed,
            "geometry_unchanged_elements": unchanged,
            "element_count": len(candidate["elements"]),
            "description": "Generated geometry deltas; independent verification is recorded separately."}


def write_csv(path, rows):
    headers = ["code", "number", "element", "uuid", "face", "slot_id", "width_u", "height_u", "width_px", "height_px",
               "u0", "v0", "u1", "v1", "px_per_u_x", "px_per_u_y", "u_per_px_x", "u_per_px_y",
               "cm_per_px_x", "cm_per_px_y", "scale_change_pct_x", "scale_change_pct_y", "anisotropy", "exception",
               "source_width_u", "source_height_u", "physical_dimensions_changed", "belongs_to_changed_element", "uv_preserved_from_v14"]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            out = {key: row[key] for key in headers if key in row}
            out.update(dict(zip(("u0", "v0", "u1", "v1"), row["uv"])))
            for key in ("px_per_u", "u_per_px", "cm_per_px", "scale_change_pct"):
                out[key + "_x"], out[key + "_y"] = row[key]
            writer.writerow(out)


def main():
    for directory in ("models", "textures"):
        (ROOT / directory).mkdir(parents=True, exist_ok=True)
    old_rows = {(row["code"], row["element"], row["face"]): row
                for row in json.loads((BASE / "uv-faces.json").read_text())}
    all_rows, sources, metric_rows, outputs = [], [], [], []
    for code in CODES:
        source_open = json.loads((BASE / "models" / f"LifeRP_{code}_open_plain_v14.bbmodel").read_text())
        candidate_open = set_geometry(source_open, code)
        rows = make_rows(code, source_open, candidate_open, old_rows)
        all_rows.extend(rows)
        images = make_textures(rows)
        textures = [texture_record(code, variant, i, images[variant]) for i, variant in enumerate(VARIANTS)]
        for variant in VARIANTS:
            write_png(ROOT / "textures" / f"{code}-{variant}-48x96.png", images[variant])
        for pose in POSES:
            source_path = BASE / "models" / f"LifeRP_{code}_{pose}_plain_v14.bbmodel"
            raw = source_path.read_bytes()
            source = json.loads(raw)
            candidate = set_geometry(source, code)
            assert source["resolution"] == {"width": 48, "height": 96}
            sources.append({"code": code, "pose": pose, "source": str(source_path.relative_to(ROOT.parent)),
                            "source_commit": SOURCE_COMMIT, "sha256": sha256(raw), "git_blob": git_blob(raw),
                            "url": f"{REPO}/blob/{SOURCE_COMMIT}/{REPO_PREFIX}/v14/models/{source_path.name}"})
            metric_rows.append(geometry_metrics(code, pose, source, candidate, source_path))
            for texture_index, variant in enumerate(VARIANTS):
                output = copy.deepcopy(candidate)
                output["name"] = f"LifeRP {code} v15 {pose} {variant} - static unadopted comparison"
                output["model_identifier"] = f"liferp_{code.lower().replace('-', '_')}_v15_{pose}_{variant}"
                output["textures"] = copy.deepcopy(textures)
                for element in output["elements"]:
                    for face in element["faces"].values():
                        face["texture"] = texture_index
                path = ROOT / "models" / f"LifeRP_{code}_{pose}_{variant}_v15.bbmodel"
                write_json(path, output)
                data = path.read_bytes()
                outputs.append({"code": code, "pose": pose, "variant": variant,
                                "path": str(path.relative_to(ROOT)), "sha256": sha256(data), "git_blob": git_blob(data),
                                "active_texture_index": texture_index, "embedded_textures": list(VARIANTS)})
    write_json(ROOT / "uv-faces.json", all_rows)
    write_csv(ROOT / "uv-faces.csv", all_rows)
    write_json(ROOT / "uv-changed-faces.json", [row for row in all_rows if row["belongs_to_changed_element"]])
    write_csv(ROOT / "uv-changed-faces.csv", [row for row in all_rows if row["belongs_to_changed_element"]])
    write_json(ROOT / "source-register.json", sources)
    write_json(ROOT / "geometry-metrics.json", {"edition": "v15", "source_commit": SOURCE_COMMIT,
               "unit": "1u = 1/16 m = 6.25 cm; 1 block = 1 m", "models": metric_rows,
               "male_palm": {"before_length_width_thickness_u": [1.25, 1.8, 1.7],
                             "after_length_width_thickness_u": [1.25, 2.0, 1.9],
                             "forearm_end_width_thickness_u": [2.0, 1.9]},
               "female_torso": {"chest_width_u": [6.4, 6.2], "abdomen_width_u": [5.1, 4.9],
                                 "pelvis_width_u": [5.3, 5.3], "breast_cube_edge_u": [3.2, 3.1],
                                 "breast_pivot_abs_x_u": [1.7, 1.65], "breast_center_gap_u": .2,
                                 "breast_lateral_overhang_u": .1, "breast_rotation_x_deg": -35.0,
                                 "abdomen_height_depth_u": [3.0, 2.6],
                                 "chest_width_change_percent": -3.125,
                                 "abdomen_width_change_percent": r((4.9 / 5.1 - 1) * 100)}})
    layout = json.loads((BASE / "uv-layout.json").read_text())
    layout.update({"edition": "v15", "source_commit": SOURCE_COMMIT,
                   "unchanged_layout_source": "../v14/uv-layout.json",
                   "allocation_policy": "Preserve every v14 UV endpoint; recalculate geometry-derived pixel density.",
                   "physical_dimensions_changed_face_count": sum(row["physical_dimensions_changed"] for row in all_rows),
                   "faces_on_changed_elements": sum(row["belongs_to_changed_element"] for row in all_rows)})
    layout.pop("material_commit", None)
    for code in CODES:
        layout["models"][code]["face_rows"] = [row for row in all_rows if row["code"] == code]
    write_json(ROOT / "uv-layout.json", layout)
    write_json(ROOT / "model-generation.json", {"edition": "v15", "source_commit": SOURCE_COMMIT,
               "state": "static design comparison; adoption pending", "atlas_px": list(ATLAS),
               "face_front_uv": [8, 8, 16, 16], "plain_face": "Unmarked neutral gray; no feature layers or additional boxes.",
               "neutral_plain_rgba": list(PLAIN), "variants": list(VARIANTS), "model_count": len(outputs),
               "unique_geometry_pose_count": 4, "outputs": outputs,
               "unique_face_count": len(all_rows),
               "changed_element_face_count": sum(row["belongs_to_changed_element"] for row in all_rows),
               "physical_dimensions_changed_face_count": sum(row["physical_dimensions_changed"] for row in all_rows),
               "all_uv_rectangles_preserved": all(row["uv_preserved_from_v14"] for row in all_rows),
               "uv_note": "Integer coordinates do not imply uniform 1px/u. The ledger gives actual u/px and cm/px.",
               "lines_note": "One source-pixel band on each lateral face; caps stay neutral. Checker phase may change at UV cuts and head 8:6 density boundaries.",
               "excluded": ["painted texture", "facial features", "hair", "clothes", "skin shading", "extra geometry", "MOD implementation"]})
    print(json.dumps({"models": len(outputs), "faces": len(all_rows),
                      "faces_on_changed_boxes": sum(row["belongs_to_changed_element"] for row in all_rows),
                      "physical_dimension_changed_faces": sum(row["physical_dimensions_changed"] for row in all_rows)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
