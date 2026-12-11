#!/usr/bin/env python3
"""Independent audit of saved v15 files; does not import the generator.

Compare all cube fields with immutable v14, measure transformed OBB joins, and
read the real signed UV rectangles plus embedded PNGs. This is a static-file
check, not a Blockbench GUI, articulation, or Minecraft runtime test.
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

import numpy as np
from PIL import Image
from scipy.spatial import ConvexHull, QhullError

V = Path(__file__).resolve().parents[1]
SOURCE = V.parent / "v14"
SOURCE_COMMIT = "68ebafc97b6d4024465fd3047a0ca74aae231025"
# Git blob IDs retrieved from that immutable commit's recursive GitHub tree.
SOURCE_BLOBS = {
    ("B-M2", "open"): "801b47fa6af916ec865a48802ce30720bb1adb5a",
    ("B-M2", "relaxed_down"): "add269a6d01a408e6f60c8936d6050bb34fac06b",
    ("B-F2", "open"): "02901ea50e092d612a302a21693929a5ffa171c7",
    ("B-F2", "relaxed_down"): "099f8c58a3368437d5ba0a26f6ff950322f12021",
}
CODES = ("B-M2", "B-F2")
POSES = ("open", "relaxed_down")
MODES = ("plain", "checker", "lines")
FACES = ("north", "east", "south", "west", "up", "down")
SIDES = ("R", "L")
FINGERS = ("index", "middle", "ring", "little", "thumb")
EPS = 1e-7
failures = []


def require(condition, context):
    if not condition:
        failures.append(context)


def close(a, b):
    return bool(np.allclose(a, b, rtol=0, atol=EPS))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def geometry(model):
    return {"elements": [{k: v for k, v in e.items() if k != "faces"}
                         for e in model["elements"]],
            **{k: model.get(k) for k in ("groups", "outliner", "animations",
                                       "visible_box", "variable_placeholders")}}


def canonical_sha(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def rotation(e):
    x, y, z = np.radians(e.get("rotation", [0, 0, 0]))
    rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)],
                   [0, math.sin(x), math.cos(x)]])
    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0],
                   [-math.sin(y), 0, math.cos(y)]])
    rz = np.array([[math.cos(z), -math.sin(z), 0],
                   [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return rz @ ry @ rx


def local_vertices(e):
    return np.array(list(itertools.product(*zip(e["from"], e["to"]))))


def world_points(e, points):
    origin = np.array(e["origin"])
    return (np.asarray(points) - origin) @ rotation(e).T + origin


def vertices(e):
    return world_points(e, local_vertices(e))


def axis_face(e, axis, value):
    pts = local_vertices(e)
    return world_points(e, pts[np.isclose(pts[:, axis], value, atol=EPS)])


def face_match_error(a, b):
    return min(max(float(np.linalg.norm(a[i] - b[j])) for i, j in enumerate(p))
               for p in itertools.permutations(range(4)))


def obb(e):
    axes = rotation(e)
    lo, hi = np.array(e["from"]), np.array(e["to"])
    center = world_points(e, [(lo + hi) / 2])[0]
    return center, (hi - lo) / 2, axes


def sat_separation(a, b):
    """Maximum signed separation over the complete OBB SAT axes (u)."""
    ca, ha, ra = obb(a)
    cb, hb, rb = obb(b)
    axes = [ra[:, i] for i in range(3)] + [rb[:, i] for i in range(3)]
    axes += [np.cross(ra[:, i], rb[:, j]) for i in range(3) for j in range(3)]
    values = []
    for axis in axes:
        length = np.linalg.norm(axis)
        if length < 1e-10:
            continue
        axis = axis / length
        values.append(abs(np.dot(cb - ca, axis))
                      - np.dot(ha, np.abs(ra.T @ axis))
                      - np.dot(hb, np.abs(rb.T @ axis)))
    return float(max(values))


def halfspaces(e):
    center, half, axes = obb(e)
    normals, offsets = [], []
    for i in range(3):
        for sign in (-1, 1):
            normal = sign * axes[:, i]
            normals.append(normal)
            offsets.append(np.dot(normal, center) + half[i])
    return np.array(normals), np.array(offsets)


def intersection_volume(a, b):
    aa, ab = halfspaces(a)
    ba, bb = halfspaces(b)
    normals, offsets = np.concatenate((aa, ba)), np.concatenate((ab, bb))
    points = []
    for ids in itertools.combinations(range(12), 3):
        matrix = normals[list(ids)]
        if abs(np.linalg.det(matrix)) < 1e-10:
            continue
        p = np.linalg.solve(matrix, offsets[list(ids)])
        if np.all(normals @ p <= offsets + EPS):
            points.append(p)
    if len(points) < 4:
        return 0.0
    points = np.unique(np.round(points, 10), axis=0)
    try:
        return float(ConvexHull(points).volume)
    except QhullError:
        return 0.0


def point_inside(e, point):
    normals, offsets = halfspaces(e)
    return bool(np.all(normals @ np.array(point) <= offsets + EPS))


def dimensions(e, face=None):
    size = np.array(e["to"]) - np.array(e["from"])
    if face is None:
        return size
    i, j = (0, 1) if face in ("north", "south") else ((2, 1) if face in ("east", "west") else (0, 2))
    return size[[i, j]]


def rectangle(uv):
    return [min(uv[0], uv[2]), min(uv[1], uv[3]),
            max(uv[0], uv[2]), max(uv[1], uv[3])]


def image(source):
    require(source.startswith("data:image/png;base64,"), "Embedded image must be PNG")
    im = Image.open(io.BytesIO(base64.b64decode(source.split(",", 1)[1]))).convert("RGBA")
    im.load()
    return im


def expected_element(source, code):
    e = copy.deepcopy(source)
    name = e["name"]
    if code == "B-M2" and name in ("hand_R_palm", "hand_L_palm"):
        cy, cz = e["origin"][1:]
        e["from"][1:], e["to"][1:] = [cy - 1, cz - .95], [cy + 1, cz + .95]
    elif code == "B-F2" and name in ("chest", "abdomen"):
        half = 3.1 if name == "chest" else 2.45
        e["from"][0], e["to"][0] = -half, half
    elif code == "B-F2" and name in ("breast_R", "breast_L"):
        sign = 1 if name.endswith("R") else -1
        e["origin"][0] = sign * 1.65
        cy, rear_z = e["origin"][1:]
        e["from"] = [sign * 1.65 - 1.55, cy - 1.55, rear_z - 3.1]
        e["to"] = [sign * 1.65 + 1.55, cy + 1.55, rear_z]
    return e


def verify_geometry(code, pose, model, source):
    tag = f"{code}/{pose}"
    em, sm = ({e["name"]: e for e in m["elements"]} for m in (model, source))
    require(list(em) == list(sm), f"{tag}: changed cube names/order")
    changes = []
    for key in ("groups", "outliner", "animations", "visible_box", "variable_placeholders"):
        require(model.get(key) == source.get(key), f"{tag}: project field {key} changed")
    for name, original in sm.items():
        actual, expected = em[name], expected_element(original, code)
        for key in set(original) | set(actual):
            if key == "faces":
                continue
            if key in ("from", "to", "origin", "rotation"):
                require(close(actual[key], expected[key]), f"{tag}/{name}: unexpected {key}")
            else:
                require(actual.get(key) == expected.get(key), f"{tag}/{name}: changed metadata {key}")
        if any(not close(actual[k], original[k]) for k in ("from", "to", "origin", "rotation")):
            changes.append(name)
    wanted = ["hand_R_palm", "hand_L_palm"] if code == "B-M2" else ["chest", "abdomen", "breast_R", "breast_L"]
    require(set(changes) == set(wanted), f"{tag}: changed cubes {changes}, expected {wanted}")
    actual_bounds = np.concatenate([vertices(e) for e in model["elements"]])
    source_bounds = np.concatenate([vertices(e) for e in source["elements"]])
    require(close([actual_bounds[:, 1].min(), actual_bounds[:, 1].max()],
                  [source_bounds[:, 1].min(), source_bounds[:, 1].max()]), f"{tag}: changed feet/total height")
    result = {"code": code, "pose": pose, "changed_elements": changes,
              "all_other_element_geometry_and_metadata_preserved": True,
              "feet_y_u": float(actual_bounds[:, 1].min()),
              "top_y_u": float(actual_bounds[:, 1].max()), "joins": []}
    if code == "B-M2":
        for side in SIDES:
            palm, forearm = em[f"hand_{side}_palm"], em[f"arm_{side}_lower"]
            forearm_face = axis_face(forearm, 1, forearm["from"][1])
            palm_face = axis_face(palm, 0, palm["from" if side == "R" else "to"][0])
            error = face_match_error(forearm_face, palm_face)
            require(error < EPS, f"{tag}/{side}: wrist surfaces differ by {error}u")
            fingers = []
            for digit in FINGERS:
                finger = em[f"hand_{side}_{digit}"]
                separation = sat_separation(palm, finger)
                volume = intersection_volume(palm, finger)
                root_in_palm = point_inside(palm, finger["origin"])
                require(separation < -EPS and volume > EPS and root_in_palm,
                        f"{tag}/{side}/{digit}: finger root disconnected")
                fingers.append({"finger": digit, "sat_separation_u": separation,
                                "overlap_volume_u3": volume, "root_pivot_inside_palm": root_in_palm})
            result["joins"].append({"side": side, "palm_size_local_xyz_u": dimensions(palm).tolist(),
                                    "forearm_wrist_width_depth_u": dimensions(forearm)[[0, 2]].tolist(),
                                    "wrist_corner_max_error_u": error, "fingers": fingers})
    else:
        for side in SIDES:
            breast, chest, abdomen = em[f"breast_{side}"], em["chest"], em["abdomen"]
            require(close(dimensions(breast), [dimensions(chest)[0] / 2] * 3), f"{tag}/{side}: breast is not half-width cube")
            require(breast["rotation"] == [-35.0, 0.0, 0.0], f"{tag}/{side}: downward rotation changed")
            joins = {}
            for name, a, b, strict in [("shoulder_to_chest", em[f"arm_{side}_upper"], chest, False),
                                      ("breast_to_chest", breast, chest, True),
                                      ("breast_to_abdomen", breast, abdomen, True)]:
                separation = sat_separation(a, b)
                volume = intersection_volume(a, b)
                require(separation < -EPS if strict else separation <= EPS, f"{tag}/{side}/{name}: gap")
                require(not strict or volume > EPS, f"{tag}/{side}/{name}: no intersection volume")
                joins[name] = {"sat_separation_u": separation, "intersection_volume_u3": volume}
            result["joins"].append({"side": side, "breast_size_u": dimensions(breast).tolist(),
                                    "breast_origin_u": breast["origin"], **joins})
        result["torso_widths_u"] = {name: float(dimensions(em[name])[0]) for name in ("chest", "abdomen", "pelvis")}
        result["abdomen_to_pelvis_inset_each_side_u"] = float((dimensions(em["pelvis"])[0] - dimensions(em["abdomen"])[0]) / 2)
        require(result["abdomen_to_pelvis_inset_each_side_u"] <= .2 + EPS, f"{tag}: excessive waist inset")
    return result


def verify_uv_and_images(code, model, source, rowmap, csvmap):
    faces = []
    mask = np.zeros((96, 48), dtype=bool)
    plain, checker, lines = (image(t["source"]) for t in model["textures"])
    colored_plain = set()
    physical_changes = []
    for element in model["elements"]:
        source_element = next(e for e in source["elements"] if e["name"] == element["name"])
        for face in FACES:
            key = (code, element["name"], face)
            uv = element["faces"][face]["uv"]
            require(uv == source_element["faces"][face]["uv"], f"{key}: UV endpoint changed")
            require(all(isinstance(x, (int, float)) and x == round(x) for x in uv), f"{key}: fractional UV")
            rect = rectangle(uv)
            x0, y0, x1, y1 = map(int, rect)
            require(0 <= x0 < x1 <= 48 and 0 <= y0 < y1 <= 96, f"{key}: UV outside atlas")
            require(not mask[y0:y1, x0:x1].any(), f"{key}: face overlap")
            mask[y0:y1, x0:x1] = True
            faces.append((key, rect))
            row = rowmap[key]
            real = dimensions(element, face)
            px = np.array([x1 - x0, y1 - y0])
            require(close([row["width_u"], row["height_u"]], real), f"{key}: JSON real dimensions differ")
            require(close([row["width_px"], row["height_px"]], px), f"{key}: JSON px dimensions differ")
            require(close(row["px_per_u"], px / real) and close(row["u_per_px"], real / px), f"{key}: JSON pixel density differs")
            require(close(row["uv"], uv), f"{key}: ledger UV differs")
            csvrow = csvmap[key]
            for k in ("width_u", "height_u", "width_px", "height_px"):
                require(abs(float(csvrow[k]) - float(row[k])) < EPS, f"{key}: CSV {k} differs")
            if not close(real, dimensions(source_element, face)):
                physical_changes.append({"element": element["name"], "face": face,
                                         "before_u": dimensions(source_element, face).tolist(),
                                         "after_u": real.tolist(), "pixels": px.tolist(),
                                         "u_per_px": (real / px).tolist()})
            patch = np.array(plain.crop(tuple(rect)))
            colored_plain.update(tuple(c) for c in patch.reshape(-1, 4))
            require(np.all(patch[:, :, 3] == 255), f"{key}: plain face has transparency")
            checkpatch = np.array(checker.crop(tuple(rect)))
            require(np.all(checkpatch[:, :, 3] == 255), f"{key}: checker face has transparency")
            if checkpatch.shape[1] > 1:
                require(np.all(np.any(checkpatch[:, 1:] != checkpatch[:, :-1], axis=2)), f"{key}: checker not 1px across U")
            if checkpatch.shape[0] > 1:
                require(np.all(np.any(checkpatch[1:] != checkpatch[:-1], axis=2)), f"{key}: checker not 1px across V")
            if face in ("north", "east", "south", "west"):
                lp = np.array(lines.crop(tuple(rect)))
                require(all(np.all(line == line[0]) for line in lp), f"{key}: 1px line not horizontal")
                if lp.shape[0] > 1:
                    middle = (lp.shape[0] - 1) // 2
                    base = lp[-1, 0]
                    require(np.any(lp[middle, 0] != base), f"{key}: diagnostic row missing")
                    require(all(np.array_equal(lp[y, 0], base) for y in range(lp.shape[0]) if y != middle), f"{key}: diagnostic band thicker than 1px")
    require(len(colored_plain) == 1, f"{code}: plain texture contains shading/features")
    color = next(iter(colored_plain))
    require(color[0] == color[1] == color[2], f"{code}: plain texture is not neutral grayscale")
    require(np.all(np.array(plain)[:, :, 3][~mask] == 0), f"{code}: paint outside face masks")
    require(np.all(np.array(checker)[:, :, 3][~mask] == 0), f"{code}: checker outside face masks")
    require(np.all(np.array(lines)[:, :, 3][~mask] == 0), f"{code}: lines outside face masks")
    min_gap = math.inf
    for (ka, a), (kb, b) in itertools.combinations(faces, 2):
        gap = max(b[0] - a[2], a[0] - b[2], b[1] - a[3], a[1] - b[3])
        min_gap = min(min_gap, gap)
        require(gap >= 1, f"{ka}/{kb}: less than 1px gap")
    require(all(a[0] >= 1 and a[1] >= 1 and a[2] <= 47 and a[3] <= 95 for _, a in faces), f"{code}: less than 1px atlas-edge margin")
    head = next(e for e in model["elements"] if e["name"] == "head")
    require(head["faces"]["north"]["uv"] == [8, 8, 16, 16], f"{code}: face 8x8 frame moved")
    require(np.all(np.array(plain.crop((8, 8, 16, 16))) == np.array(color)), f"{code}: face frame is not blank")
    return {"code": code, "face_count": len(faces), "atlas_px": [48, 96],
            "minimum_face_gap_px": min_gap, "face_front_uv": [8, 8, 16, 16],
            "plain_rgba": [int(c) for c in color], "all_uv_endpoints_identical_to_v14": True,
            "physical_dimension_changed_faces": physical_changes,
            "changed_face_count": len(physical_changes),
            "checker_pixels": "Alternating each adjacent U/V texel on every face.",
            "line_pixels": "Exactly one horizontal texture row on each side face; caps unmarked.",
            "seam_limit": "Face-front 8x8 differs from 6x6 neighbours; cap/net cut checker phases are not an all-seams continuity claim."}


def main():
    rows = json.loads((V / "uv-faces.json").read_text())
    csvrows = list(csv.DictReader((V / "uv-faces.csv").open()))
    rowmap = {(r["code"], r["element"], r["face"]): r for r in rows}
    csvmap = {(r["code"], r["element"], r["face"]): r for r in csvrows}
    require(len(rows) == len(rowmap) == len(csvrows) == len(csvmap) == 336, "UV ledger must contain 336 distinct faces")
    model_records, geometry_records, uv_records, source_records = [], [], [], []
    require(len(list((V / "models").glob("*.bbmodel"))) == 12, "Exactly 12 comparison originals expected")
    for code, pose in itertools.product(CODES, POSES):
        sourcepath = SOURCE / "models" / f"LifeRP_{code}_{pose}_plain_v14.bbmodel"
        source_raw = sourcepath.read_bytes()
        source_blob = hashlib.sha1(b"blob " + str(len(source_raw)).encode() + b"\0" + source_raw).hexdigest()
        require(source_blob == SOURCE_BLOBS[(code, pose)], f"{code}/{pose}: source differs from immutable v14 Git blob")
        source = json.loads(source_raw)
        source_records.append({"code": code, "pose": pose, "path": sourcepath.relative_to(V.parent).as_posix(),
                               "sha256": sha(source_raw), "git_blob": source_blob,
                               "matches_immutable_git_blob": source_blob == SOURCE_BLOBS[(code, pose)]})
        reference = None
        for i, mode in enumerate(MODES):
            path = V / "models" / f"LifeRP_{code}_{pose}_{mode}_v15.bbmodel"
            model = json.loads(path.read_text())
            tag = f"{code}/{pose}/{mode}"
            require(model["resolution"] == {"width": 48, "height": 96}, f"{tag}: atlas changed")
            require(model["meta"]["model_format"] == "free" and model["meta"]["box_uv"] is False, f"{tag}: wrong model format")
            require(len(model["textures"]) == 3, f"{tag}: unexpected texture count")
            for ti, texture in enumerate(model["textures"]):
                im = image(texture["source"])
                require(im.size == (48, 96), f"{tag}/{ti}: image size")
                require((texture["width"], texture["height"], texture["uv_width"], texture["uv_height"]) == (48, 96, 48, 96), f"{tag}/{ti}: declared image size")
                require(not texture.get("layers") and not texture.get("layers_enabled"), f"{tag}/{ti}: painted or feature layers remain")
                ext = Image.open(V / "textures" / texture["name"]).convert("RGBA")
                require(im.tobytes() == ext.tobytes(), f"{tag}/{ti}: embedded texture differs from external PNG")
            for e in model["elements"]:
                require(e.get("box_uv") is False and e.get("autouv") == 0, f"{tag}/{e['name']}: automatic UV")
                require(set(e["faces"]) == set(FACES), f"{tag}/{e['name']}: face set changed")
                require(all(f["texture"] == i for f in e["faces"].values()), f"{tag}/{e['name']}: wrong display texture")
                original = next(s for s in source["elements"] if s["name"] == e["name"])
                for face in FACES:
                    actual_face = {k: v for k, v in e["faces"][face].items() if k != "texture"}
                    old_face = {k: v for k, v in original["faces"][face].items() if k != "texture"}
                    require(actual_face == old_face, f"{tag}/{e['name']}/{face}: UV or face metadata changed")
            normalized = copy.deepcopy(model)
            normalized.pop("name", None)
            normalized.pop("model_identifier", None)
            for e in normalized["elements"]:
                for f in e["faces"].values():
                    f["texture"] = 0
            if reference is None:
                reference = normalized
                geometry_records.append(verify_geometry(code, pose, model, source))
                if pose == "open":
                    uv_records.append(verify_uv_and_images(code, model, source, rowmap, csvmap))
            else:
                require(normalized == reference, f"{tag}: variants differ beyond name and selected texture")
            model_records.append({"path": path.relative_to(V).as_posix(), "sha256": sha(path.read_bytes()),
                                  "code": code, "pose": pose, "variant": mode,
                                  "cube_count": len(model["elements"]), "geometry_sha256": canonical_sha(geometry(model))})
    result = {"edition": "v15", "source_commit": SOURCE_COMMIT, "status": "FAIL" if failures else "PASS",
              "method": "Independent saved-file comparisons; exact transformed box corners, full 15-axis OBB SAT and convex-polyhedron intersection; actual embedded PNG texels and signed UV rectangles. No generator import.",
              "tolerance_u": EPS, "failures": failures, "sources": source_records,
              "models": model_records, "geometry": geometry_records, "uv": uv_records,
              "summary": {"originals": len(model_records), "independent_geometry_states": len(geometry_records),
                          "distinct_uv_faces": len(rows), "geometric_changed_cube_count_both_codes": 6,
                          "dimension_changed_face_count": sum(r["changed_face_count"] for r in uv_records)},
              "scope": "Static geometry and texture files only. Visual appearance, Blockbench GUI import, animation and MOD operation are separate checks."}
    (V / "proof").mkdir(exist_ok=True)
    (V / "proof" / "numeric-audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": result["status"], **result["summary"], "failures": failures}, ensure_ascii=False))
    raise SystemExit(bool(failures))


if __name__ == "__main__":
    main()
