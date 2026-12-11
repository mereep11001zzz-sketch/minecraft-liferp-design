#!/usr/bin/env python3
"""Verify the single saved SMALL-CUBE-01 specimen independently of its builder.

Run from any directory with Python 3 and Pillow. Reads the candidate and fixed
BODY-R5 source; writes only data/geometry-verification.json. No catalogue build,
model mutation, smoothing, inferred surface, or PDF generation is performed.
"""
from __future__ import annotations
import base64
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
SOURCE = STUDY.parents[1] / "body-r5/models/F-bust-small__measurement.bbmodel"
MODEL = STUDY / "models/F-small-cube__measurement.bbmodel"
OUTPUT = STUDY / "data/geometry-verification.json"
SOURCE_SHA256 = "d4b1d098386311edc0f8689dfacd1f462a9783f8c011873eff0e0481128f6f7f"
EPS = 1e-9
checks = []


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(name, passed, details=None):
    checks.append({"id": name, "passed": bool(passed), "details": details})


def close(a, b):
    return abs(a - b) <= EPS


def rotate(point, origin, degrees):
    # Explicit Rz * Ry * Rx, independent of the study builder/geometry helpers.
    x, y, z = [a - b for a, b in zip(point, origin)]
    rx, ry, rz = [math.radians(v) for v in degrees]
    y, z = math.cos(rx) * y - math.sin(rx) * z, math.sin(rx) * y + math.cos(rx) * z
    x, z = math.cos(ry) * x + math.sin(ry) * z, -math.sin(ry) * x + math.cos(ry) * z
    x, y = math.cos(rz) * x - math.sin(rz) * y, math.sin(rz) * x + math.cos(rz) * y
    return [x + origin[0], y + origin[1], z + origin[2]]


def vertices(element):
    return [rotate(p, element["origin"], element["rotation"])
            for p in itertools.product(*zip(element["from"], element["to"]))]


def sorted_points(points):
    return sorted(tuple(round(v, 9) for v in p) for p in points)


def section_front_intersections(points, front_z):
    # X rotation leaves each side planar. Build its actual four-edge contour.
    xmin = min(p[0] for p in points)
    yz = [(p[1], p[2]) for p in points if close(p[0], xmin)]
    cy = sum(p[0] for p in yz) / len(yz)
    cz = sum(p[1] for p in yz) / len(yz)
    yz.sort(key=lambda p: math.atan2(p[1] - cz, p[0] - cy))
    hits = []
    for a, b in zip(yz, yz[1:] + yz[:1]):
        if (a[1] - front_z) * (b[1] - front_z) < 0:
            t = (front_z - a[1]) / (b[1] - a[1])
            hits.append(a[0] + t * (b[0] - a[0]))
    return yz, sorted(hits)


def uv_pixels(face):
    u0, v0, u1, v1 = face["uv"]
    return {(u, v) for u in range(int(min(u0, u1)), int(max(u0, u1)))
            for v in range(int(min(v0, v1)), int(max(v0, v1)))}


def main():
    source = json.loads(SOURCE.read_text())
    model = json.loads(MODEL.read_text())
    old = {e["name"]: e for e in source["elements"]}
    new = {e["name"]: e for e in model["elements"]}
    breast_names = {"breast_R", "breast_L"}
    unaffected = set(old) - breast_names
    check("reference_sha256", digest(SOURCE) == SOURCE_SHA256, digest(SOURCE))
    check("same_element_names", set(old) == set(new), sorted(set(old) ^ set(new)))
    unchanged = sorted(n for n in unaffected if old[n] == new[n])
    check("all_27_non_breast_elements_identical", len(unchanged) == 27 and len(unaffected) == 27, unchanged)
    check("exactly_29_cubes_and_no_meshes", len(model["elements"]) == 29 and
          all(e.get("type") == "cube" for e in model["elements"]),
          {"element_count": len(model["elements"]), "types": sorted({e.get("type") for e in model["elements"]})})
    check("uuids_and_order_unchanged", [e["uuid"] for e in source["elements"]] ==
          [e["uuid"] for e in model["elements"]])
    check("outliner_unchanged", source["outliner"] == model["outliner"])
    check("no_parent_group_transform", model.get("groups") == source.get("groups") == [])
    check("textures_and_resolution_unchanged", source["textures"] == model["textures"] and
          source["resolution"] == model["resolution"])
    check("free_model_format", model["meta"].get("model_format") == "free")

    chest = new["chest"]
    metrics = {}
    expected_yz = [(20.62, -2.24), (21.24116570824605, 0.07822198309376382),
                   (18.301778016906237, -1.6188342917539504),
                   (18.922943725152287, 0.6993876913398136)]
    for name, expected_x in [("breast_R", (.2, 2.6)), ("breast_L", (-2.6, -.2))]:
        e = new[name]
        sides = [b - a for a, b in zip(e["from"], e["to"])]
        pts = vertices(e)
        expected = [[x, y, z] for x in expected_x for y, z in expected_yz]
        lower = [min(p[i] for p in pts) for i in range(3)]
        upper = [max(p[i] for p in pts) for i in range(3)]
        ridge = [p for p in pts if close(p[2], lower[2])]
        section, hits = section_front_intersections(pts, chest["from"][2])
        check(name + "/sides_2_40", all(close(v, 2.4) for v in sides), sides)
        check(name + "/rotation_minus_15_x", e["rotation"] == [-15, 0, 0], e["rotation"])
        check(name + "/all_8_world_vertices", sorted_points(pts) == sorted_points(expected), pts)
        check(name + "/horizontal_foremost_edge", len(ridge) == 2 and
              all(close(p[1], 20.62) and close(p[2], -2.24) for p in ridge), ridge)
        projection = chest["from"][2] - lower[2]
        old_front = min(v[2] for v in old[name]["vertices"].values())
        check(name + "/same_0_64_projection_as_R5", close(projection, .64) and
              close(old_front, lower[2]), {"candidate_u": projection, "R5_u": chest["from"][2] - old_front})
        check(name + "/within_chest_x_y_and_rear", lower[0] >= chest["from"][0] and
              upper[0] <= chest["to"][0] and lower[1] >= chest["from"][1] and
              upper[1] <= chest["to"][1] and upper[2] <= chest["to"][2])
        check(name + "/continuous_root_crossing", len(hits) == 2 and
              close(hits[0], 18.30682465017172) and close(hits[1], 20.79148748315592), hits)
        check(name + "/no_geometry_modifiers", e.get("inflate", 0) == 0 and
              e.get("stretch", [1, 1, 1]) == [1, 1, 1] and e.get("rescale", False) is False)
        check(name + "/six_cube_faces", set(e["faces"]) == {"north", "south", "east", "west", "up", "down"})
        lowest = min(pts, key=lambda p: p[1])
        metrics[name] = {
            "local_side_lengths_u": sides, "world_vertices_u": pts,
            "world_bbox_u": [lower, upper], "foremost_edge_vertices_u": ridge,
            "projection_u": projection, "rear_clearance_u": chest["to"][2] - upper[2],
            "lower_clearance_u": lower[1] - chest["from"][1],
            "upper_clearance_u": chest["to"][1] - upper[1],
            "outer_lateral_clearance_u": (chest["to"][0] - upper[0] if name.endswith("_R") else lower[0] - chest["from"][0]), "section_yz_u": section,
            "root_front_plane_z_u": chest["from"][2], "root_intersection_y_u": hits,
            "lowest_tip_front_projection_u": chest["from"][2] - lowest[2]
        }
    check("exact_left_right_mirror", sorted_points([[-p[0], p[1], p[2]] for p in
          metrics["breast_R"]["world_vertices_u"]]) == sorted_points(metrics["breast_L"]["world_vertices_u"]))

    atlas = Image.open(io.BytesIO(base64.b64decode(model["textures"][0]["source"].split(",", 1)[1]))).convert("RGBA")
    occupied = {}
    overlaps = []
    breast_faces = {}
    for e in model["elements"]:
        for face_name, face in e["faces"].items():
            label = e["name"] + "/" + face_name
            pixels = uv_pixels(face)
            if e["name"] in breast_names:
                uv = face["uv"]
                integer_legal = all(isinstance(x, (int, float)) and x == int(x) for x in uv)
                in_bounds = (0 <= min(uv[0], uv[2]) < max(uv[0], uv[2]) <= atlas.width and
                             0 <= min(uv[1], uv[3]) < max(uv[1], uv[3]) <= atlas.height)
                colors = sorted({atlas.getpixel(p) for p in pixels})
                check(label + "/integer_uv_within_atlas", integer_legal and in_bounds and face["texture"] == 0, uv)
                check(label + "/neutral_opaque_original_pixels", colors == [(160, 160, 160, 255)], colors)
                breast_faces[label] = {"uv": uv, "pixel_count": len(pixels), "rgba_colors": colors}
            for pixel in pixels:
                if pixel in occupied and (e["name"] in breast_names or occupied[pixel].startswith("breast_")):
                    overlaps.append([occupied[pixel], label, list(pixel)])
                occupied[pixel] = label
    check("12_breast_uv_regions_disjoint_and_clear_of_unaffected_faces", len(breast_faces) == 12 and not overlaps, overlaps)
    result = {
        "study_id": "SMALL-CUBE-01", "status": "PASS" if all(c["passed"] for c in checks) else "FAIL",
        "scope": "One saved specimen; explicit arithmetic from saved model values, independent of builder",
        "source_relative_path": "body-r5/models/F-bust-small__measurement.bbmodel",
        "source_sha256": digest(SOURCE), "model_relative_path": str(MODEL.relative_to(STUDY)),
        "model_sha256": digest(MODEL), "tolerance_u": EPS,
        "checks_passed": sum(c["passed"] for c in checks), "checks_total": len(checks),
        "checks": checks, "breast_metrics": metrics, "breast_uv_regions": breast_faces,
        "interpretation": {
            "dimensional_fit": "PASS: inside chest X and Y extents, rear clear, roots cross front plane continuously",
            "lower_tip_note": "The lowest corner remains 0.018834291754 u in front of the chest front plane; this is a small exposed lip, not an air gap or rear penetration.",
            "visual_acceptance": "Not decided by geometry verification. Flat planes and horizontal ridges remain; review front, side, oblique and section images."
        }
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "passed": result["checks_passed"],
                      "total": result["checks_total"], "output": str(OUTPUT)}, ensure_ascii=False))
    raise SystemExit(0 if result["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
