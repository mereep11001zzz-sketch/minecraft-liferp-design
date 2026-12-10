#!/usr/bin/env python3
"""Independently verify the saved v01/v02 .bbmodel JSON and cuboid geometry.

Run: python3 tools/verify_models.py
Dependencies: numpy, Pillow. Paths are relative to this script, not the shell.
This verifier does not import or inspect the model-generation script and never
modifies a model. It writes v02/numeric-audit.json and exits nonzero on failure.
It verifies JSON/geometry only, not opening the models in Blockbench or renders.
"""
import base64
import hashlib
import io
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
EPS = 1e-7
SHIFT = np.array([0.0, 0.8, 0.0])
FINGERS = ("index", "middle", "ring", "little", "thumb")
EXPECTED = {
    "B-M2": {
        "elements": 27, "head_edge": 6.0, "old_pelvis": 6.4,
        "new_pelvis": 5.6, "old_abdomen": 2.4, "new_abdomen": 4.0,
        "arm_total": 8.1, "upper_segment": 4.455, "lower_segment": 3.645,
        "finger_length": 1.4,
        "v01_sha256": "da014cfbaaeb6dbd791b8d4e50afc43cfe2663d0b1d4090a84f77ee70bb1a283",
    },
    "B-F2": {
        "elements": 29, "head_edge": 5.8, "old_pelvis": 6.2,
        "new_pelvis": 5.4, "old_abdomen": 2.2, "new_abdomen": 3.8,
        "arm_total": 7.6, "upper_segment": 4.18, "lower_segment": 3.42,
        "finger_length": 1.3,
        "v01_sha256": "6ce716d609ca81f9c472c4bd53f808923cdbff81383ef109424240f14ac09d54",
    },
}


def close(a, b):
    return bool(np.allclose(a, b, atol=EPS, rtol=0))


def dimensions(element):
    return np.asarray(element["to"], float) - np.asarray(element["from"], float)


def rotation(element):
    """Blockbench Generic Model default Euler order: ZYX."""
    x, y, z = np.radians(element.get("rotation", [0, 0, 0]))
    rx = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    rz = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return rz @ ry @ rx


def world_point(element, point):
    origin = np.asarray(element["origin"], float)
    return origin + rotation(element) @ (np.asarray(point, float) - origin)


def local_point(element, point):
    origin = np.asarray(element["origin"], float)
    return origin + rotation(element).T @ (np.asarray(point, float) - origin)


def vertices(element):
    return np.array([world_point(element, p) for p in itertools.product(*zip(element["from"], element["to"]))])


def obb(element):
    low, high = np.asarray(element["from"], float), np.asarray(element["to"], float)
    return world_point(element, (low + high) / 2), rotation(element), (high - low) / 2


def sat(a, b):
    """15-axis separating-axis test for two oriented cuboids, in world units."""
    ca, ra, ha = obb(a)
    cb, rb, hb = obb(b)
    axes = [ra[:, i] for i in range(3)] + [rb[:, i] for i in range(3)]
    axes += [np.cross(ra[:, i], rb[:, j]) for i in range(3) for j in range(3)]
    gaps = []
    for axis in axes:
        norm = np.linalg.norm(axis)
        if norm < 1e-10:
            continue
        axis = axis / norm
        radius_a = np.dot(ha, np.abs(ra.T @ axis))
        radius_b = np.dot(hb, np.abs(rb.T @ axis))
        gaps.append(float(abs(np.dot(cb - ca, axis)) - radius_a - radius_b))
    gap = max(gaps)
    return {"connected": gap <= EPS, "max_separating_axis_gap_u": gap, "minimum_penetration_u": max(0.0, -gap)}


def point_distance(element, point):
    local = local_point(element, point)
    outside = np.maximum(np.maximum(np.asarray(element["from"]) - local, local - np.asarray(element["to"])), 0)
    return float(np.linalg.norm(outside))


def read_model(relative_path):
    data = (BASE / relative_path).read_bytes()
    model = json.loads(data)
    return model, {e["name"]: e for e in model["elements"]}, hashlib.sha256(data).hexdigest()


def translation_only(old, new, shift):
    # Check non-coordinate data exactly and all three coordinate fields numerically.
    old_other = {k: v for k, v in old.items() if k not in ("from", "to", "origin")}
    new_other = {k: v for k, v in new.items() if k not in ("from", "to", "origin")}
    return old_other == new_other and all(close(np.asarray(new[k]) - np.asarray(old[k]), shift) for k in ("from", "to", "origin"))


def intended_pairs(by_name):
    pairs = [("head", "neck"), ("neck", "chest"), ("chest", "abdomen"), ("abdomen", "pelvis")]
    for side in ("R", "L"):
        upper, lower, palm = f"arm_{side}_upper", f"arm_{side}_lower", f"hand_{side}_palm"
        thigh, shin, foot = (f"leg_{side}_{p}" for p in ("thigh", "shin", "foot"))
        pairs.extend([("chest", upper), (upper, lower), (lower, palm)])
        pairs.extend((palm, f"hand_{side}_{finger}") for finger in FINGERS)
        pairs.extend([("pelvis", thigh), (thigh, shin), (shin, foot)])
    pairs.extend(("chest", name) for name in by_name if name.startswith("breast_"))
    return pairs


def verify(sex):
    expected = EXPECTED[sex]
    old_path = f"v01/models/LifeRP_{sex}_plain_base.bbmodel"
    new_path = f"v02/models/LifeRP_{sex}_plain_base_v02.bbmodel"
    old, before, old_hash = read_model(old_path)
    new, after, new_hash = read_model(new_path)
    checks = []

    def check(label, passed, **details):
        checks.append({"check": label, "pass": bool(passed), **details})

    check("v01_matches_original_bytes", old_hash == expected["v01_sha256"])
    check("cube_counts_and_names_preserved", len(old["elements"]) == len(new["elements"]) == expected["elements"] and set(before) == set(after), cube_count=len(new["elements"]))
    check("all_cubes_unique_named_and_editable", len(after) == len(new["elements"]) and len({e["uuid"] for e in new["elements"]}) == len(after) and all(e.get("type") == "cube" and e.get("visibility", True) and not e.get("locked", False) for e in after.values()))
    check("uuid_identity_preserved", all(before[n]["uuid"] == after[n]["uuid"] for n in before))
    check("generic_format_no_rig_no_animation", new["meta"] == old["meta"] == {"format_version": "5.0", "model_format": "free", "box_uv": False} and not new.get("groups") and not new.get("animations") and not new.get("animation_controllers"))
    check("flat_outliner_complete", len(new["outliner"]) == len(after) and set(new["outliner"]) == {e["uuid"] for e in after.values()})
    check("pure_finite_unscaled_cuboids", all(np.isfinite(np.array([e["from"], e["to"], e["origin"], e.get("rotation", [0, 0, 0])])).all() and np.all(dimensions(e) > 0) and e.get("inflate", 0) == 0 and not e.get("rescale", False) and close(e.get("stretch", [1, 1, 1]), [1, 1, 1]) for e in after.values()))
    texture = new["textures"][0]
    material = Image.open(io.BytesIO(base64.b64decode(texture["source"].split(",", 1)[1]))).convert("RGBA")
    colors = material.getcolors(material.width * material.height)
    check("single_uniform_embedded_material_preserved", old["textures"] == new["textures"] and len(new["textures"]) == 1 and len(colors) == 1 and colors[0][1] == (152, 165, 178, 255), rgba=list(colors[0][1]), pixels=list(material.size))
    directions = {"north", "south", "east", "west", "up", "down"}
    check("every_face_uses_uniform_material", all(set(e["faces"]) == directions and all(f.get("texture") == 0 for f in e["faces"].values()) for e in after.values()))

    for part in ("head", "neck", "chest"):
        check(part + "_translated_up_only", translation_only(before[part], after[part], SHIFT), translation_u=SHIFT.tolist(), dimensions_before_u=dimensions(before[part]).tolist(), dimensions_after_u=dimensions(after[part]).tolist())
    check("head_remains_cube", close(dimensions(after["head"]), [expected["head_edge"]] * 3))
    check("abdomen_length_increased", close(dimensions(before["abdomen"])[1], expected["old_abdomen"]) and close(dimensions(after["abdomen"])[1], expected["new_abdomen"]), before_u=float(dimensions(before["abdomen"])[1]), after_u=float(dimensions(after["abdomen"])[1]))
    check("abdomen_width_depth_origin_retained", close(dimensions(before["abdomen"])[[0, 2]], dimensions(after["abdomen"])[[0, 2]]) and close(before["abdomen"]["origin"], after["abdomen"]["origin"]))
    check("abdomen_narrower_than_chest", dimensions(after["abdomen"])[0] < dimensions(after["chest"])[0])
    check("pelvis_reduced_equal_edges", close(dimensions(before["pelvis"]), [expected["old_pelvis"]] * 3) and close(dimensions(after["pelvis"]), [expected["new_pelvis"]] * 3), before_edges_u=dimensions(before["pelvis"]).tolist(), after_edges_u=dimensions(after["pelvis"]).tolist())
    check("pelvis_bottom_retained", close(before["pelvis"]["from"][1], after["pelvis"]["from"][1]), floor_y_u=after["pelvis"]["from"][1])
    breast_names = sorted(n for n in after if n.startswith("breast_"))
    check("sex_specific_breast_count", len(breast_names) == (2 if sex == "B-F2" else 0))
    for name in breast_names:
        check(name + "_same_cube_and_rotation_translated_up", translation_only(before[name], after[name], SHIFT) and close(dimensions(after[name]), [2.4, 2.4, 2.4]) and close(after[name]["rotation"], [20, 0, 0]), edges_u=dimensions(after[name]).tolist(), rotation_degrees=after[name]["rotation"])

    arm_measurements = []
    hand_measurements = []
    leg_contacts = []
    for side in ("R", "L"):
        upper_name, lower_name, palm_name = f"arm_{side}_upper", f"arm_{side}_lower", f"hand_{side}_palm"
        upper, lower, palm = after[upper_name], after[lower_name], after[palm_name]
        measurements = {"side": side}
        for version, collection in (("before", before), ("after", after)):
            shoulder, elbow, wrist = [np.array(collection[n]["origin"]) for n in (upper_name, lower_name, palm_name)]
            lengths = [float(np.linalg.norm(elbow - shoulder)), float(np.linalg.norm(wrist - elbow))]
            total = sum(lengths)
            measurements[version] = {"shoulder_world_u": shoulder.tolist(), "elbow_world_u": elbow.tolist(), "wrist_world_u": wrist.tolist(), "segment_lengths_u": lengths, "total_u": total, "upper_fraction": lengths[0] / total, "cube_y_lengths_u": [float(dimensions(collection[upper_name])[1]), float(dimensions(collection[lower_name])[1])]}
        arm_measurements.append(measurements)
        measured = measurements["after"]
        check(side + "_arm_total_retained_and_split_55_45", close(measurements["before"]["total_u"], expected["arm_total"]) and close(measured["total_u"], expected["arm_total"]) and close(measured["segment_lengths_u"], [expected["upper_segment"], expected["lower_segment"]]) and close(measured["upper_fraction"], 0.55), **measurements)
        check(side + "_shoulder_wrist_shift_up_only", close(np.asarray(upper["origin"]) - np.asarray(before[upper_name]["origin"]), SHIFT) and close(np.asarray(palm["origin"]) - np.asarray(before[palm_name]["origin"]), SHIFT))
        check(side + "_arm_cross_sections_rotation_retained", all(close(dimensions(before[n])[[0, 2]], dimensions(after[n])[[0, 2]]) and close(before[n]["rotation"], after[n]["rotation"]) for n in (upper_name, lower_name)))
        upper_bottom = [upper["origin"][0], upper["from"][1], upper["origin"][2]]
        lower_bottom = [lower["origin"][0], lower["from"][1], lower["origin"][2]]
        check(side + "_joint_pivots_on_end_faces", close(world_point(upper, upper_bottom), lower["origin"]) and close(world_point(lower, lower_bottom), palm["origin"]))
        hand_parts = [palm_name] + [f"hand_{side}_{f}" for f in FINGERS]
        check(side + "_hand_geometry_and_pivots_shift_only", all(translation_only(before[n], after[n], SHIFT) for n in hand_parts))
        fingers = [after[f"hand_{side}_{f}"] for f in FINGERS]
        lengths = [float(dimensions(e)[1]) for e in fingers]
        world_directions = [rotation(e) @ np.array([0, -1, 0]) for e in fingers]
        check(side + "_five_equal_length_parallel_fingers", len(fingers) == 5 and close(lengths, [expected["finger_length"]] * 5) and all(close(direction, world_directions[0]) for direction in world_directions))
        thumb = fingers[-1]
        pivot = np.asarray(thumb["origin"])
        palm_local = local_point(palm, pivot)
        inner_x = palm["from"][0] if side == "R" else palm["to"][0]
        check(side + "_thumb_pivot_on_proximal_palm_side", close(palm_local[0], inner_x) and (palm["from"][1] + palm["to"][1]) / 2 < palm_local[1] < palm["to"][1] and palm["from"][2] <= palm_local[2] <= palm["to"][2])
        forearm_distance = point_distance(lower, pivot)
        check(side + "_thumb_pivot_outside_forearm", forearm_distance > EPS)
        check(side + "_thumb_palm_overlap_and_no_forearm_overlap", sat(palm, thumb)["connected"] and not sat(lower, thumb)["connected"])
        finger_roots = [local_point(palm, e["origin"]) for e in fingers[:-1]]
        check(side + "_four_fingers_on_distal_palm_face", all(close(p[1], palm["from"][1]) and palm["from"][0] <= p[0] <= palm["to"][0] and palm["from"][2] <= p[2] <= palm["to"][2] for p in finger_roots))
        hand_measurements.append({"side": side, "lengths_u": lengths, "world_direction": world_directions[0].tolist(), "thumb_pivot_world_u": pivot.tolist(), "thumb_pivot_palm_local_u": palm_local.tolist(), "palm_local_bounds_u": [palm["from"], palm["to"]], "thumb_pivot_distance_from_forearm_u": forearm_distance, "thumb_palm_contact": sat(palm, thumb)})
        legs = [f"leg_{side}_{p}" for p in ("thigh", "shin", "foot")]
        check(side + "_three_leg_cubes_exactly_unchanged", len([n for n in after if n.startswith(f"leg_{side}_")]) == 3 and all(before[n] == after[n] for n in legs))
        check(side + "_foot_on_original_floor", close(after[legs[-1]]["from"][1], 0))
        thigh, pelvis = after[legs[0]], after["pelvis"]
        overlap_xz = [max(0.0, min(pelvis["to"][i], thigh["to"][i]) - max(pelvis["from"][i], thigh["from"][i])) for i in (0, 2)]
        contact_area = overlap_xz[0] * overlap_xz[1]
        thigh_area = float(dimensions(thigh)[0] * dimensions(thigh)[2])
        overhang = (thigh["to"][0] - pelvis["to"][0]) if side == "R" else (pelvis["from"][0] - thigh["from"][0])
        vertical_gap = thigh["to"][1] - pelvis["from"][1]
        check(side + "_thigh_contact_despite_outer_overhang", close(overhang, 0.4) and contact_area > 0 and close(vertical_gap, 0), outer_overhang_u=float(overhang), overlap_xz_u=overlap_xz, contact_area_u2=contact_area, thigh_top_area_u2=thigh_area, covered_fraction=contact_area / thigh_area, vertical_gap_u=vertical_gap)
        leg_contacts.append({"side": side, "outer_overhang_u": float(overhang), "overlap_xz_u": overlap_xz, "contact_area_u2": contact_area, "thigh_top_area_u2": thigh_area, "covered_fraction": contact_area / thigh_area, "vertical_gap_u": vertical_gap})

    shoulder_width_old = before["arm_R_upper"]["origin"][0] - before["arm_L_upper"]["origin"][0]
    shoulder_width_new = after["arm_R_upper"]["origin"][0] - after["arm_L_upper"]["origin"][0]
    check("shoulder_pivot_width_retained", close(shoulder_width_old, shoulder_width_new), before_u=shoulder_width_old, after_u=shoulder_width_new)
    for part in ("palm",) + FINGERS:
        right, left = after[f"hand_R_{part}"], after[f"hand_L_{part}"]
        reflected = vertices(right) * np.array([-1, 1, 1])
        left_vertices = vertices(left)
        error = max(min(np.linalg.norm(v - p) for p in left_vertices) for v in reflected)
        pivot_error = float(np.linalg.norm(np.asarray(right["origin"]) * np.array([-1, 1, 1]) - np.asarray(left["origin"])))
        check("mirror_hand_" + part, error < EPS and pivot_error < EPS, max_vertex_error_u=float(error), pivot_error_u=pivot_error)

    pairs = intended_pairs(after)
    required = []
    for a, b in pairs:
        result = sat(after[a], after[b])
        required.append({"parts": [a, b], **result})
        check("contact_" + a + "_" + b, result["connected"], **result)
    approved = {frozenset(pair) for pair in pairs}
    additional = []
    for a, b in itertools.combinations(after, 2):
        if frozenset((a, b)) in approved:
            continue
        result = sat(after[a], after[b])
        if result["connected"]:
            old_result = sat(before[a], before[b])
            new_penetration = not old_result["connected"] or result["minimum_penetration_u"] > old_result["minimum_penetration_u"] + EPS
            additional.append({"parts": [a, b], "before": old_result, "after": result, "new_or_increased_penetration": new_penetration})
    check("no_new_unrelated_intersections", not any(x["new_or_increased_penetration"] for x in additional), additional_contacts=additional)
    max_roundoff_gap = max(0.0, max(r["max_separating_axis_gap_u"] for r in required))
    failures = [c for c in checks if not c["pass"]]
    return {
        "model": sex, "pass": not failures, "check_count": len(checks),
        "before": {"file": old_path, "sha256": old_hash},
        "after": {"file": new_path, "sha256": new_hash},
        "checks": checks, "failures": failures,
        "arm_measurements": arm_measurements, "hand_measurements": hand_measurements,
        "pelvis_thigh_contacts": leg_contacts, "required_contacts": required,
        "maximum_positive_contact_roundoff_u": max_roundoff_gap,
        "additional_contacts": additional,
    }


def main():
    reports = [verify(sex) for sex in ("B-M2", "B-F2")]
    passed = all(r["pass"] for r in reports)
    audit = {
        "audit_version": 1,
        "scope": "Independent re-read of saved v01/v02 JSON; numerical dimensions, world-space pivots and OBB contacts. No generator import; no Blockbench launch or image inspection in this script.",
        "unit": "1 u = 1/16 m; 16 u = 1 block = 1 m",
        "coordinate_convention": "+Y up, -Z forward, Generic Model Euler ZYX; every cube is at root level",
        "tolerance_u": EPS,
        "arm_length_definition": "Euclidean world distance shoulder pivot -> elbow pivot plus elbow pivot -> wrist (palm) pivot. Upper-arm cube height includes a 0.3 u shoulder cap and is not the shoulder-to-elbow length.",
        "pass": passed, "total_checks": sum(r["check_count"] for r in reports), "models": reports,
    }
    output = BASE / "v02/numeric-audit.json"
    output.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pass": passed, "total_checks": audit["total_checks"], "output": "v02/numeric-audit.json", "models": [{"model": r["model"], "pass": r["pass"], "checks": r["check_count"], "failures": r["failures"], "max_contact_roundoff_u": r["maximum_positive_contact_roundoff_u"], "sha256_before": r["before"]["sha256"], "sha256_after": r["after"]["sha256"], "pelvis_thigh_contacts": r["pelvis_thigh_contacts"]} for r in reports]}, ensure_ascii=False, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
