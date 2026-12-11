#!/usr/bin/env python3
"""Independently inspect the saved v03 pair; never import its generator.

Vertices, clipping, centroid and interval proofs are computed from bbmodel JSON.
Only the current/standard file paths and the requested target conditions are
fixed here.  Source design-input.json is not used as geometry evidence.
"""
from __future__ import annotations

import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys

import numpy as np


HERE = Path(__file__).resolve().parents[1]
ROOT = next(p for p in HERE.parents if (p / ".git").exists())
BASE = "ebe8e344d66fbc4ab3d2b01587f68d6b03373110"
AREA = "docs/experience-design/design-person/01-01"
SOURCE = ROOT / AREA / "bust-cube-study/v02/models/F-pivot-preserved__measurement.bbmodel"
STANDARD = ROOT / AREA / "roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_relaxed_down_plain_v17.bbmodel"
FILES = {
    "current": HERE / "models/F-current__measurement.bbmodel",
    "candidate": HERE / "models/F-attachment-candidate__measurement.bbmodel",
}
EPS = 1e-9


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(*args: str) -> str:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True)


def rotation(e: dict) -> np.ndarray:
    x, y, z = map(math.radians, e.get("rotation", [0, 0, 0]))
    rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return rz @ ry @ rx


def vertices(e: dict) -> np.ndarray:
    a = np.array(list(itertools.product(*zip(e["from"], e["to"]))), dtype=float)
    p = np.array(e["origin"], dtype=float)
    return (a - p) @ rotation(e).T + p


def yz_polygon(v: np.ndarray) -> list[list[float]]:
    pts = []
    for p in v[:, [1, 2]]:
        if not any(np.max(np.abs(p - q)) < EPS for q in pts):
            pts.append(p)
    center = np.mean(pts, axis=0)
    pts.sort(key=lambda p: math.atan2(p[1] - center[1], p[0] - center[0]))
    return [list(map(float, p)) for p in pts]


def clip(poly: list, axis: int, bound: float, sign: int) -> list:
    out = []
    if not poly:
        return out
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = sign * (a[axis] - bound), sign * (b[axis] - bound)
        if da >= -EPS:
            out.append(list(a))
        if (da > EPS and db < -EPS) or (da < -EPS and db > EPS):
            t = (bound - a[axis]) / (b[axis] - a[axis])
            out.append([a[k] + t * (b[k] - a[k]) for k in range(2)])
    return out


def rectangle_clip(poly: list, lo: list, hi: list) -> list:
    for k in range(2):
        poly = clip(poly, k, lo[k], 1)
        poly = clip(poly, k, hi[k], -1)
    return poly


def centroid(poly: list) -> tuple[float, np.ndarray]:
    cr = [a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])]
    area = sum(cr) / 2
    point = np.array([
        sum((a[k] + b[k]) * c for a, b, c in zip(poly, poly[1:] + poly[:1], cr)) / (6 * area)
        for k in range(2)
    ])
    return abs(area), point


def interval(poly: list, axis: int, value: float) -> list[float] | None:
    found = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        d = b[axis] - a[axis]
        if abs(d) < EPS:
            if abs(a[axis] - value) < EPS:
                found.extend([a[1-axis], b[1-axis]])
            continue
        t = (value - a[axis]) / d
        if -EPS <= t <= 1 + EPS:
            found.append(a[1-axis] + t * (b[1-axis] - a[1-axis]))
    return [float(min(found)), float(max(found))] if found else None


def geometry_fields(e: dict) -> dict:
    keys = ["type", "from", "to", "origin", "rotation", "inflate", "stretch", "rescale"]
    return {k: e.get(k) for k in keys}


def main() -> int:
    source = json.loads(SOURCE.read_text())
    standard = json.loads(STANDARD.read_text())
    models = {k: json.loads(p.read_text()) for k, p in FILES.items()}
    elems = {k: {e["name"]: e for e in m["elements"]} for k, m in models.items()}
    ref_elems = {e["name"]: e for e in source["elements"]}
    std_elems = {e["name"]: e for e in standard["elements"]}
    checks = []

    def check(name: str, ok: bool, evidence=None, reference_only=False):
        status = "PASS" if bool(ok) else ("REFERENCE_FAIL" if reference_only else "FAIL")
        checks.append({"condition": name, "status": status, "evidence": evidence})

    check("current_is_byte_identical_to_saved_v02", FILES["current"].read_bytes() == SOURCE.read_bytes(), {"sha256": sha(SOURCE)})
    fixed_source_bytes = subprocess.check_output(["git", "-C", str(ROOT), "show", BASE + ":" + str(SOURCE.relative_to(ROOT))])
    check("v02_source_matches_fixed_base_commit", SOURCE.read_bytes() == fixed_source_bytes)
    for case, m in models.items():
        non_bust = [e for e in m["elements"] if e["name"] not in ("breast_R", "breast_L")]
        original = [e for e in source["elements"] if e["name"] not in ("breast_R", "breast_L")]
        check(case + ": 27_non_bust_elements_unchanged", len(non_bust) == 27 and non_bust == original)
        check(case + ": textures_outliner_groups_unchanged", all(m.get(k) == source.get(k) for k in ["textures", "outliner", "groups", "animations", "resolution"]))
        check(case + ": standard_v17_chest_and_abdomen_geometry", all(geometry_fields(elems[case][n]) == geometry_fields(std_elems[n]) for n in ["chest", "abdomen"]))
        check(case + ": exactly_two_unprocessed_bust_cubes", len(m["elements"]) == 29 and all(
            elems[case][n]["type"] == "cube" and elems[case][n].get("inflate", 0) == 0
            and elems[case][n].get("stretch", [1, 1, 1]) == [1, 1, 1]
            and not elems[case][n].get("rescale", False)
            for n in ["breast_R", "breast_L"]))

    metrics = {}
    rows = []
    for case in FILES:
        chest, abdomen = elems[case]["chest"], elems[case]["abdomen"]
        chlo, chhi = np.array(chest["from"]), np.array(chest["to"])
        ablo, abhi = np.array(abdomen["from"]), np.array(abdomen["to"])
        for side in ["R", "L"]:
            e = elems[case]["breast_" + side]
            v = vertices(e)
            poly = yz_polygon(v)
            size = np.array(e["to"]) - np.array(e["from"])
            p = np.array(e["origin"])
            unrotated_p = p  # A rotation pivot has the same local/global position.
            is_inside_cube = np.all(unrotated_p >= np.array(e["from"]) - EPS) and np.all(unrotated_p <= np.array(e["to"]) + EPS)
            is_inside_chest = np.all(p >= chlo - EPS) and np.all(p <= chhi + EPS)
            cut = rectangle_clip(poly, chlo[[1, 2]].tolist(), chhi[[1, 2]].tolist())
            area, cen = centroid(cut)
            expected_pivot = np.array([(v[:, 0].min() + v[:, 0].max()) / 2, *cen])
            front = v[np.abs(v[:, 2] - v[:, 2].min()) <= EPS]
            contact = interval(poly, 1, chlo[2])
            # Exact under-chest portion. Its vertices bound the entire convex area.
            lower = clip(poly, 0, chlo[1], -1) if v[:, 1].min() < chlo[1] - EPS else []
            lower_z = [min(p[1] for p in lower), max(p[1] for p in lower)] if lower else None
            lower_contained = not lower or (
                min(p[0] for p in lower) >= ablo[1] - EPS and
                lower_z[0] >= ablo[2] - EPS and lower_z[1] <= abhi[2] + EPS)
            # Vertical upper endpoint is piecewise affine in Z. Evaluate all
            # breakpoints of the full polygon within the lower polygon's Z range.
            vertical_proof = []
            if lower:
                critical_z = sorted(set(lower_z + [float(p[1]) for p in poly if lower_z[0] <= p[1] <= lower_z[1]]))
                for z in critical_z:
                    span = interval(poly, 1, z)
                    vertical_proof.append({"z_u": z, "cube_y_interval_u": span, "overlap_above_chest_bottom_u": span[1] - chlo[1]})
            vertical_connected = all(r["overlap_above_chest_bottom_u"] >= -EPS for r in vertical_proof)
            # A center-body horizontal ray has one interval in each convex solid.
            # All changes of affine endpoint occur at polygon vertex Y or the
            # chest/abdomen boundary. Check each breakpoint on each body segment.
            horizontal_proof = []
            for body_name, lo, hi in [("chest", chlo, chhi), ("abdomen", ablo, abhi)]:
                yl, yh = max(v[:, 1].min(), lo[1]), min(v[:, 1].max(), hi[1])
                if yl > yh + EPS:
                    continue
                critical_y = sorted(set([float(yl), float(yh)] + [float(p[0]) for p in poly if yl <= p[0] <= yh]))
                for y in critical_y:
                    span = interval(poly, 0, y)
                    horizontal_proof.append({"body": body_name, "y_u": y, "cube_z_interval_u": span,
                                             "gap_behind_cube_u": max(0.0, float(lo[2] - span[1])),
                                             "rear_escape_u": max(0.0, float(span[1] - hi[2]))})
            max_gap = max([r["gap_behind_cube_u"] for r in horizontal_proof], default=0.0)
            max_escape = max([r["rear_escape_u"] for r in horizontal_proof], default=0.0)
            measure = {
                "element": e["name"], "size_u": size.tolist(), "rotation_degrees": e["rotation"],
                "pivot_u": p.tolist(), "world_vertices_u": v.tolist(), "section_yz_u": poly,
                "world_bounds_u": {"min": v.min(axis=0).tolist(), "max": v.max(axis=0).tolist()},
                "projection_u": float(chlo[2] - v[:, 2].min()),
                "true_min_z_vertices_u": front.tolist(), "front_edge_delta_y_u": float(np.ptp(front[:, 1])),
                "back_margin_u": float(chhi[2] - v[:, 2].max()),
                "chest_top_margin_u": float(chhi[1] - v[:, 1].max()),
                "chest_front_contact_y_u": contact,
                "chest_front_contact_area_u2": float(size[0] * (contact[1] - contact[0])),
                "chest_overlap_polygon_yz_u": cut, "chest_overlap_area_yz_u2": area,
                "chest_overlap_volume_u3": float(area * size[0]),
                "overlap_centroid_pivot_u": expected_pivot.tolist(),
                "pivot_centroid_max_error_u": float(np.max(np.abs(p - expected_pivot))),
                "under_chest_polygon_yz_u": lower, "under_chest_z_bounds_u": lower_z,
                "under_chest_inside_abdomen_depth": bool(lower_contained),
                "under_chest_front_depth_margin_u": float(lower_z[0] - ablo[2]) if lower_z else None,
                "under_chest_back_depth_margin_u": float(abhi[2] - lower_z[1]) if lower_z else None,
                "exact_horizontal_interval_breakpoints": horizontal_proof,
                "exact_lateral_vertical_breakpoints": vertical_proof,
                "maximum_gap_behind_bust_u": max_gap, "maximum_rear_escape_u": max_escape,
            }
            if case == "current" and max_gap > EPS:
                lo_y = float(v[:, 1].min())
                front_cut = interval(poly, 1, chlo[2])
                measure["lower_tip_slit_y_range_u"] = [lo_y, front_cut[0]]
                measure["lower_tip_slit_height_u"] = front_cut[0] - lo_y
                measure["lower_tip_slit_note"] = "A tiny exterior undercut behind the lowest corner. The existing cube still intersects the chest broadly; this local slit was not excluded by the older overlap-only test."
            metrics[case + "_" + side] = measure
            expected_size = 2.4 if case == "current" else 3.1
            check(case + side + ": equal_sided_cube_and_pitch_only", np.allclose(size, expected_size, atol=EPS, rtol=0) and abs(e["rotation"][1]) < EPS and abs(e["rotation"][2]) < EPS)
            check(case + side + ": true_frontmost_edge_is_horizontal", len(front) == 2 and np.ptp(front[:, 0]) > EPS and np.ptp(front[:, 1]) < EPS)
            check(case + side + ": projection_0.64_and_no_rear_escape", abs(measure["projection_u"] - 0.64) < EPS and measure["back_margin_u"] >= -EPS and max_escape <= EPS)
            check(case + side + ": positive_chest_contact_and_pivot_inside_both", area > EPS and contact[1] - contact[0] > EPS and is_inside_cube and is_inside_chest)
            check(case + side + ": no_interval_gap_to_body", max_gap <= EPS and lower_contained and vertical_connected,
                  "Convex polygon endpoints are piecewise affine; all breakpoints evaluated, not a sampling-only conclusion.", reference_only=(case == "current"))
            if case == "candidate":
                check(case + side + ": section_centroid_pivot_rule", measure["pivot_centroid_max_error_u"] < EPS)
                check(case + side + ": half_chest_width_without_side_margin", abs(size[0] - (chhi[0] - chlo[0]) / 2) < EPS)
            rows.append({"case": case, "side": side, "cube_size_u": float(size[0]),
                         "pitch_degrees": e["rotation"][0], "pivot_x_u": p[0], "pivot_y_u": p[1], "pivot_z_u": p[2],
                         "frontmost_edge_y_u": float(front[0, 1]), "frontmost_z_u": float(front[0, 2]),
                         "projection_u": measure["projection_u"], "min_y_u": float(v[:, 1].min()), "max_y_u": float(v[:, 1].max()),
                         "back_margin_u": measure["back_margin_u"], "chest_front_contact_area_u2": measure["chest_front_contact_area_u2"],
                         "overlap_volume_u3": measure["chest_overlap_volume_u3"], "max_gap_behind_bust_u": max_gap,
                         "model_sha256": sha(FILES[case])})

    protected = [AREA + "/body-r5", AREA + "/roughs/b-m2-b-f2/v17", AREA + "/bust-cube-study/v01", AREA + "/bust-cube-study/v02"]
    changes = git("diff", "--name-only", BASE, "--", *protected).splitlines()
    all_untracked = git("ls-files", "--others", "--exclude-standard", "--", *protected).splitlines()
    runtime_cache = [p for p in all_untracked if "__pycache__" in Path(p).parts and p.endswith(".pyc")]
    untracked = [p for p in all_untracked if p not in runtime_cache]
    check("existing_R5_v17_v01_v02_preserved_in_worktree", not changes and not untracked,
          {"modified": changes, "untracked_artifacts": untracked, "excluded_generated_runtime_cache": runtime_cache, "base_commit": BASE})
    cr, cl = metrics["candidate_R"], metrics["candidate_L"]
    check("candidate_has_no_center_gap_or_geometric_center_crease", np.allclose(cr["section_yz_u"], cl["section_yz_u"], atol=EPS, rtol=0)
          and abs(cr["world_bounds_u"]["min"][0] - cl["world_bounds_u"]["max"][0]) < EPS,
          "Two editable cubes touch at X=0; their external union is identical to one 6.2u-wide rotated prism.")

    rendering = None
    manifest_path = HERE / "renders/render-manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text())
        records = {m["id"]: m for m in manifest["models"]}
        camera_keys = ["projection", "width", "height", "direction", "center", "span", "camera_position_u", "camera_rotation_radians"]
        same_cameras = set(records["current"]["views"]) == set(records["candidate"]["views"])
        for view in records["current"]["views"]:
            a, b = records["current"]["views"][view], records["candidate"]["views"][view]
            same_cameras = same_cameras and all(a.get(k) == b.get(k) for k in camera_keys)
        check("paired_render_cameras_match_for_all_views", same_cameras)
        check("all_rendered_source_vertices_inside_frame", all(v["clipped_vertex_count"] == 0 for m in records.values() for v in m["views"].values()))
        check("render_manifest_source_models_match_saved_pair", all(records[k]["source_sha256"] == sha(FILES[k]) for k in FILES))
        check("render_images_match_manifest", all(sha(HERE / "renders" / v["image"]) == v["image_sha256"] for m in records.values() for v in m["views"].values()))
        operations = manifest.get("render_surface_operation", [])
        check("temporary_union_did_not_change_bounds_or_editable_models", len(operations) == 2 and all(
            not o["editable_model_modified"] and o["max_bounds_deviation_u"] <= EPS for o in operations))
        rendering = {"manifest_sha256": sha(manifest_path), "shared_light_rig": manifest["light_rig"],
                     "renderer": manifest["renderer"], "render_surface_operation": operations,
                     "interpretation": "Temporary exact UNION removes duplicate coplanar/interior rendering faces. Saved bbmodels retain all original cubes and coplanar faces. Unchanged bounds do not by themselves prove all surface topology; JSON sections provide the independent geometry evidence."}

    # Preserve a reviewer-authored visual record. A rerun changes numerical
    # evidence only and does not manufacture a new human/agent visual review.
    target = HERE / "data/independent-verification.json"
    old = json.loads(target.read_text()) if target.exists() else {}
    visual = old.get("visual_review", {"status": "PENDING", "reason": "Final render inspection is recorded separately after geometry checks."})
    report = {
        "edition": "P01-01-BUST-CONNECTION-v03", "method": "Independent saved-JSON calculation; build_pair.py and design-input metrics are not imported.",
        "base_commit": BASE, "epsilon_u": EPS, "status": "PASS" if not any(c["status"] == "FAIL" for c in checks) else "FAIL",
        "geometry_status_by_model": {"current": "REFERENCE_FAIL_LOCAL_LOWER_TIP_SLIT" if any(c["status"] == "REFERENCE_FAIL" for c in checks) else "PASS", "candidate": "PASS" if not any(c["status"] == "FAIL" and c["condition"].startswith("candidate") for c in checks) else "FAIL"},
        "sources": {"current_source": {"path": str(SOURCE.relative_to(ROOT)), "sha256": sha(SOURCE)},
                    "standard": {"path": str(STANDARD.relative_to(ROOT)), "sha256": sha(STANDARD)}},
        "models": {k: {"path": str(p.relative_to(ROOT)), "sha256": sha(p)} for k, p in FILES.items()},
        "conditions": checks, "measurements": metrics,
        "proof_scope": {
            "central_section": "Below the chest bottom, all vertices of the convex bust section lie within abdomen Z limits. The whole lower section is therefore contained in abdomen depth for |X|<=2.45u.",
            "lateral_section": "For 2.45<|X|<=3.1u, the exposed lower step has an uninterrupted vertical interval into the chest. It is exposed bottom geometry, not a rear slit. All piecewise-affine breakpoints are evaluated.",
            "body_rays": "For chest/abdomen Y ranges, every breakpoint of the bust's Z interval is checked against the corresponding body's front/back planes.",
            "not_required": "Bust minimum Y is not required to equal chest bottom or abdomen start. Visible bottoms and steps are allowed in the current request.",
        },
        "limitations": [
            "The candidate has no central crease in the shared plain material: its two cubes form the same outside surface as one 6.2u-wide prism.",
            "Candidate bust outer faces and chest outer faces overlap in the same X planes. The saved geometry retains these coplanar faces; this must be handled explicitly in rendering and later implementation.",
            "Back clearance is only about0.04329u for this single standard torso. Size, yaw, spacing, droop and thinner torso variants are not validated.",
            "Geometry PASS does not constitute aesthetic acceptance, Blockbench GUI import verification, deformation validation, or adoption.",
        ],
        "rendering": rendering, "visual_review": visual,
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    with (HERE / "data/parameters.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); writer.writeheader(); writer.writerows(rows)
    print(json.dumps({"status": report["status"], "failed_conditions": [c for c in checks if c["status"] == "FAIL"],
                      "reference_failures": [c for c in checks if c["status"] == "REFERENCE_FAIL"],
                      "candidate_sha256": sha(FILES["candidate"]), "report": str(target.relative_to(ROOT))}, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
