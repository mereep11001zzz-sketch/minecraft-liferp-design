#!/usr/bin/env python3
"""BODY-R2: six static posture examples from the unchanged standard bodies.

This is design-authoring tooling, not a skeleton, animation or motion limit.
The upper body moves rigidly around the rear edge of the abdomen/pelvis seam.
Every local cube dimension, UUID, face UV and embedded texture is preserved.
Pelvis, legs and feet stay byte-identical at element level. No new boxes.

Run this file to write models/posture-{M,F}-{natural,upright,forward}.bbmodel
and data/postures.json. The latter also serves as a render-jobs manifest.
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

EDITION = Path(__file__).resolve().parents[1]
BASE = EDITION.parent / "body-r1"
REPO = next(p for p in EDITION.parents if (p / ".git").exists())
sys.path.insert(0, str(BASE / "tools"))
from verify_geometry import contact_dimension, required_joints, sat_overlap

VERSION = "P01-01-BODY-R2"
POSES = {
    "natural": {"label": "自然に立つ", "forward_degrees": 2.0},
    "upright": {"label": "背筋を伸ばす", "forward_degrees": 0.0},
    "forward": {"label": "少し前かがみ", "forward_degrees": 8.0},
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def clean(value):
    return np.asarray(value).round(12).tolist()


def elements(model):
    return {part["name"]: part for part in model["elements"]}


def matrix(part):
    return Rotation.from_euler("xyz", part.get("rotation", [0, 0, 0]), degrees=True).as_matrix()


def corners(part):
    origin = np.asarray(part["origin"], dtype=float)
    vertices = np.array(list(itertools.product(*zip(part["from"], part["to"]))))
    return (vertices - origin) @ matrix(part).T + origin


def center(part):
    pivot = np.asarray(part["origin"], dtype=float)
    return pivot + matrix(part) @ ((np.asarray(part["from"]) + part["to"]) / 2 - pivot)


def rigid_upper(part):
    return part["name"] != "pelvis" and not part["name"].startswith("leg_")


def build_posture(source_model, sex, key):
    """Return (flat bbmodel, measurements/audit) for one selected static pose.

    Input is the unmodified M/F standard M10 measurement body. Choosing posture
    never reads age, muscle, body-fat or temperament. The six recorded examples
    are adult standard figures; they do not establish joint limits for others.
    """
    if sex not in ("M", "F") or key not in POSES:
        raise ValueError("Unknown sex or posture example")
    source = elements(source_model)
    if any(source[n].get("rotation", [0, 0, 0]) != [0, 0, 0]
           for n in ("abdomen", "pelvis", "leg_R_foot", "leg_L_foot")):
        raise ValueError("This static comparison starts from the straight M10 body")
    result = copy.deepcopy(source_model)
    forward = POSES[key]["forward_degrees"]
    angle = -forward
    transform = Rotation.from_euler("x", angle, degrees=True).as_matrix()
    # +Z is rear. A forward turn about the rear bottom edge places the entire
    # abdomen bottom face on/inside the pelvis instead of opening a front gap.
    pivot = np.array([0.0, source["pelvis"]["to"][1], source["abdomen"]["to"][2]])
    transformed = []
    if forward != 0:
        for part in result["elements"]:
            if not rigid_upper(part):
                continue
            old_origin = np.asarray(part["origin"], dtype=float)
            new_origin = pivot + transform @ (old_origin - pivot)
            for field in ("from", "to"):
                part[field] = clean(np.asarray(part[field]) - old_origin + new_origin)
            part["origin"] = clean(new_origin)
            # The editor stores Rz @ Ry @ Rx. Equivalent Euler angles may differ
            # at gimbal lock; world vertices are checked, not Euler spelling.
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                part["rotation"] = clean(Rotation.from_matrix(transform @ matrix(source[part["name"]])).as_euler("xyz", degrees=True))
            transformed.append(part["name"])
    result["name"] = f"LifeRP {sex} BODY-R2 static posture {key}"
    result["model_identifier"] = f"liferp_{sex.lower()}_body_r2_posture_{key}"
    actual = elements(result)

    max_size_error = max(float(np.max(np.abs(
        np.asarray(p["to"]) - p["from"] -
        (np.asarray(source[p["name"]]["to"]) - source[p["name"]]["from"]))))
        for p in result["elements"])
    max_vertex_error = 0.0
    for name, part in actual.items():
        expected = corners(source[name])
        if rigid_upper(part):
            expected = (expected - pivot) @ transform.T + pivot
        distance = np.linalg.norm(corners(part)[:, None, :] - expected[None, :, :], axis=2)
        max_vertex_error = max(max_vertex_error, float(max(distance.min(0).max(), distance.min(1).max())))
    fixed_names = [name for name, part in actual.items() if not rigid_upper(part)]
    fixed_equal = all(actual[name] == source[name] for name in fixed_names)
    identities_equal = all(part["uuid"] == source[name]["uuid"] and
                           part["faces"] == source[name]["faces"] for name, part in actual.items())
    texture_equal = result["textures"] == source_model["textures"] and result["resolution"] == source_model["resolution"]
    sole_rows = {}
    for side in ("R", "L"):
        foot = actual[f"leg_{side}_foot"]
        sole = corners(foot)
        sole = sole[np.isclose(sole[:, 1], sole[:, 1].min(), atol=1e-8)]
        sole_rows[side] = {"corners_u": clean(sole), "min_y_u": float(sole[:, 1].min()),
                           "max_y_u": float(sole[:, 1].max()), "flat_on_floor": bool(np.allclose(sole[:, 1], 0, atol=1e-8))}

    abdomen = actual["abdomen"]
    old_abdomen = source["abdomen"]
    local_bottom = np.array([[x, old_abdomen["from"][1], z]
                             for x, z in itertools.product(
                                 (old_abdomen["from"][0], old_abdomen["to"][0]),
                                 (old_abdomen["from"][2], old_abdomen["to"][2]))])
    bottom = (local_bottom - pivot) @ transform.T + pivot
    pelvis_min = np.asarray(source["pelvis"]["from"])
    pelvis_max = np.asarray(source["pelvis"]["to"])
    bottom_contained = bool(np.all(bottom >= pelvis_min - 1e-8) and np.all(bottom <= pelvis_max + 1e-8))

    joints = []
    for first, second in required_joints(actual):
        overlap = sat_overlap(actual[first], actual[second])
        dimension = contact_dimension(actual[first], actual[second])
        joints.append({"parts": [first, second], "sat_overlap_u": round(overlap, 12),
                       "contact_dimension": dimension, "connected": overlap >= -1e-7 and dimension >= 2})
    changed_cross_group_contacts = []
    for first, second in itertools.combinations(actual, 2):
        if rigid_upper(actual[first]) == rigid_upper(actual[second]):
            continue
        old_overlap = sat_overlap(source[first], source[second])
        new_overlap = sat_overlap(actual[first], actual[second])
        if new_overlap > 1e-7 and (old_overlap <= 1e-7 or abs(new_overlap - old_overlap) > 1e-7):
            changed_cross_group_contacts.append({"parts": [first, second],
                                                "before_sat_u": round(old_overlap, 12),
                                                "after_sat_u": round(new_overlap, 12)})
    no_unexpected_contacts = all(set(row["parts"]) == {"abdomen", "pelvis"}
                                for row in changed_cross_group_contacts)
    shoulder_mid = (np.asarray(actual["arm_R_upper"]["origin"]) + actual["arm_L_upper"]["origin"]) / 2
    head_center = center(actual["head"])
    pelvis_center = center(actual["pelvis"])
    landmark = {"head_center_u": clean(head_center), "shoulder_midpoint_u": clean(shoulder_mid),
                "pelvis_center_u": clean(pelvis_center),
                "R_shoulder_u": actual["arm_R_upper"]["origin"], "L_shoulder_u": actual["arm_L_upper"]["origin"],
                "head_forward_of_pelvis_u": round(float(pelvis_center[2] - head_center[2]), 12),
                "shoulder_forward_of_pelvis_u": round(float(pelvis_center[2] - shoulder_mid[2]), 12)}
    world = np.concatenate([corners(p) for p in result["elements"]])
    audit = {"max_local_size_change_u": max_size_error, "max_rigid_transform_vertex_error_u": max_vertex_error,
             "fixed_pelvis_legs_feet_equal": fixed_equal, "UUIDs_and_UV_equal": identities_equal,
             "embedded_texture_equal": texture_equal, "sole_contacts": sole_rows,
             "abdomen_bottom_face_u": clean(bottom), "abdomen_bottom_contained_in_pelvis": bottom_contained,
             "abdomen_pelvis_max_bottom_inset_u": round(float(pelvis_max[1] - bottom[:, 1].min()), 12),
             "required_joints": joints, "cross_group_changed_contacts": changed_cross_group_contacts,
             "no_unexpected_new_intersections": no_unexpected_contacts,
             "world_height_max_y_u": float(world[:, 1].max()),
             "world_ground_min_y_u": float(world[:, 1].min())}
    passed = (max_size_error < 1e-9 and max_vertex_error < 1e-9 and fixed_equal and identities_equal and texture_equal
              and bottom_contained and no_unexpected_contacts and all(row["connected"] for row in joints)
              and all(row["flat_on_floor"] for row in sole_rows.values()))
    audit["status"] = "PASS" if passed else "FAIL"
    if not passed:
        raise AssertionError((sex, key, audit))
    return result, {"id": f"posture-{sex}-{key}", "sex": sex, "posture_key": key,
                    "label_ja": POSES[key]["label"], "forward_degrees": forward,
                    "upper_rotation_xyz_degrees": [angle, 0, 0], "pivot_u": clean(pivot),
                    "transform_matrix": clean(transform), "transformed_elements": transformed,
                    "fixed_elements": fixed_names, "landmarks": landmark, "audit": audit}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    entries = []
    jobs = []
    for sex in ("M", "F"):
        source_path = BASE / "models" / f"{sex}-standard__measurement.bbmodel"
        source_digest = sha256(source_path)
        source = json.loads(source_path.read_text(encoding="utf-8"))
        for key in POSES:
            model, entry = build_posture(source, sex, key)
            path = EDITION / "models" / (entry["id"] + ".bbmodel")
            write_json(path, model)
            entry.update({"source_model": str(source_path.relative_to(EDITION.parent)),
                          "source_sha256": source_digest, "model_path": str(path.relative_to(EDITION)),
                          "model_sha256": sha256(path),
                          "explanation_ja": {
                              "状態": "同じ体格で" + POSES[key]["label"],
                              "変えたもの": f"上体の静止角度だけ（前傾 {POSES[key]['forward_degrees']:g}°）",
                              "揃えたもの": "標準素体・箱寸法・筋肉量・体脂肪・腕の開き・骨盤と足裏の位置",
                              "見るところ": "正面で左右の対称と足裏、真横で頭・肩・骨盤の前後関係を見る。足裏は床についたまま。"}})
            entries.append(entry)
            jobs.append({"id": entry["id"], "model_path": str(path.relative_to(REPO)),
                         "pose": "static_posture", "views": ["front", "side"]})
        assert sha256(source_path) == source_digest, "Canonical source changed"
    manifest = {"version": VERSION, "type": "static_posture_comparison", "pose_model_count": len(entries),
                "body_case_count_added": 0, "unit": "1 block = 1 m = 16 u", "coordinates": "+Y up; -Z front; Y=0 floor",
                "scope": "Six adult standard static examples only; no motion, range-of-motion or automatic posture inference.",
                "comparison_controls": "Source standard geometry, dimensions, age, frame, muscle, body fat, breast size, arm arrangement, pelvis and foot positions fixed within each sex.",
                "measurement_contract": "Original M10 upright and T measurement files remain unchanged. Posture bounding-box height is not stature.",
                "poses": entries, "jobs": jobs}
    write_json(EDITION / "data" / "postures.json", manifest)
    print(json.dumps({"models": len(entries), "status": "PASS", "all_standard_sources_unchanged": True,
                      "max_vertex_error_u": max(x["audit"]["max_rigid_transform_vertex_error_u"] for x in entries)}))


if __name__ == "__main__":
    main()
