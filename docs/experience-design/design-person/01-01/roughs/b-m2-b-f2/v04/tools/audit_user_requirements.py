"""Audit recovered v04 saved BBModels against the user's publication requirements.

Independent, standard-library-only reader: never imports generators, renderers,
or the previous numeric verifier, and never changes source model bytes.
The explicit flat-outliner check prevents hidden parent transforms being ignored.

Example from the repository's b-m2-b-f2 directory:
    python v04/tools/audit_user_requirements.py --before-dir v03/models \
        --after-dir v04/models --output v04/requirements-audit.json

Exit status 1 means at least one required condition fails. A failure report is
still written when --output is provided. Blockbench application opening is not
performed or implied by this saved-JSON audit.
"""

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

TOLERANCE = 1e-7
PELVIS_LIFT = 0.8
EXPECTED_FINGER_ORDER = ["thumb", "index", "middle", "ring", "little"]
FINGERS = ["index", "middle", "ring", "little"]


def clean(value):
    if isinstance(value, float):
        return round(value, 9)
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    return value


def difference(a, b):
    return [x - y for x, y in zip(a, b)]


def close(a, b):
    return len(a) == len(b) and all(abs(x - y) <= TOLERANCE for x, y in zip(a, b))


def rotate(vector, angles):
    """Apply Rx, then Ry, then Rz to a vector (Rz @ Ry @ Rx)."""
    x, y, z = vector
    ax, ay, az = map(math.radians, angles)
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    return [x, y, z]


def vertices(element):
    origin = element["origin"]
    result = []
    for point in itertools.product(*zip(element["from"], element["to"])):
        relative = difference(point, origin)
        rotated = rotate(relative, element.get("rotation", [0, 0, 0]))
        result.append([a + b for a, b in zip(origin, rotated)])
    return result


def bounds(element):
    points = vertices(element)
    return [list(map(min, zip(*points))), list(map(max, zip(*points)))]


def center(element):
    return [sum(axis) / 8 for axis in zip(*vertices(element))]


def size(element):
    return difference(element["to"], element["from"])


def aabb_distance(a, b):
    alo, ahi = bounds(a)
    blo, bhi = bounds(b)
    return math.sqrt(sum(max(0.0, x0 - y1, y0 - x1) ** 2
                         for x0, x1, y0, y1 in zip(alo, ahi, blo, bhi)))


def load(path):
    raw = path.read_bytes()
    return json.loads(raw), {"file_name": path.name, "size_bytes": len(raw),
                             "sha256": hashlib.sha256(raw).hexdigest()}


def audit_model(code, before_dir, after_dir):
    before, before_source = load(before_dir / f"LifeRP_{code}_plain_base_v03.bbmodel")
    after, after_source = load(after_dir / f"LifeRP_{code}_plain_base_v04.bbmodel")
    old = {e["name"]: e for e in before["elements"]}
    new = {e["name"]: e for e in after["elements"]}
    checks = []

    def check(name, passed, actual=None, expected=None):
        item = {"requirement": name, "pass": bool(passed)}
        if actual is not None:
            item["actual"] = clean(actual)
        if expected is not None:
            item["expected"] = clean(expected)
        checks.append(item)

    flat = all(not model.get("groups")
               and all(isinstance(entry, str) for entry in model.get("outliner", []))
               and sorted(model.get("outliner", [])) == sorted(e["uuid"] for e in model["elements"])
               for model in (before, after))
    check("flat_outliner_has_no_hidden_parent_transforms", flat)
    if not flat:
        return {"model": code, "pass": False, "before": before_source, "after": after_source,
                "checks": checks, "failures": [checks[-1]["requirement"]],
                "limitation": "Parent transforms detected or outliner unresolved; measurements withheld."}
    check("generic_cuboids_without_animation",
          after.get("meta", {}).get("model_format") == "free"
          and not after.get("animations")
          and all(e.get("type") == "cube" and e.get("inflate", 0) == 0
                  and e.get("stretch", [1, 1, 1]) == [1, 1, 1]
                  and not e.get("rescale", False) for e in after["elements"]))
    check("element_names_order_and_uuid_preserved",
          [(e["name"], e["uuid"]) for e in before["elements"]]
          == [(e["name"], e["uuid"]) for e in after["elements"]])
    check("material_unchanged", before.get("textures") == after.get("textures"))

    pelvis_before, pelvis_after = old["pelvis"], new["pelvis"]
    abdomen_before, abdomen_after = old["abdomen"], new["abdomen"]
    check("pelvis_whole_box_raised_0_8u",
          all(close(difference(pelvis_after[key], pelvis_before[key]), [0, PELVIS_LIFT, 0])
              for key in ("from", "to", "origin")),
          {key: difference(pelvis_after[key], pelvis_before[key]) for key in ("from", "to", "origin")},
          {key: [0, PELVIS_LIFT, 0] for key in ("from", "to", "origin")})
    check("pelvis_width_height_depth_preserved", close(size(pelvis_before), size(pelvis_after)),
          size(pelvis_after), size(pelvis_before))
    check("abdomen_lower_edge_raised_0_8u_and_upper_edge_fixed",
          close(difference(abdomen_after["from"], abdomen_before["from"]), [0, PELVIS_LIFT, 0])
          and abdomen_after["to"] == abdomen_before["to"],
          {"lower_delta": difference(abdomen_after["from"], abdomen_before["from"]),
           "upper_delta": difference(abdomen_after["to"], abdomen_before["to"])})
    check("abdomen_height_shortened_0_8u",
          abs(size(abdomen_before)[1] - size(abdomen_after)[1] - PELVIS_LIFT) <= TOLERANCE,
          size(abdomen_before)[1] - size(abdomen_after)[1], PELVIS_LIFT)
    check("chest_geometry_and_height_unchanged", old["chest"] == new["chest"])
    check("head_neck_arms_shoulders_unchanged",
          all(old[name] == new[name] for name in new
              if name in ("head", "neck") or name.startswith("arm_")))
    before_y = [v[1] for element in old.values() for v in vertices(element)]
    after_y = [v[1] for element in new.values() for v in vertices(element)]
    check("overall_height_preserved",
          abs((max(before_y) - min(before_y)) - (max(after_y) - min(after_y))) <= TOLERANCE,
          max(after_y) - min(after_y), max(before_y) - min(before_y))

    leg_measures = {}
    hand_measures = {}
    for side, outward in (("R", 1), ("L", -1)):
        thigh = new[f"leg_{side}_thigh"]
        old_thigh = old[f"leg_{side}_thigh"]
        shin = new[f"leg_{side}_shin"]
        foot = new[f"leg_{side}_foot"]
        check(f"{side}_knee_height_and_shin_unchanged",
              thigh["from"] == old_thigh["from"] and shin == old[f"leg_{side}_shin"],
              {"thigh_lower_y": thigh["from"][1], "shin_upper_y": shin["to"][1]})
        check(f"{side}_foot_and_sole_height_unchanged",
              foot == old[f"leg_{side}_foot"] and abs(bounds(foot)[0][1]) <= TOLERANCE,
              bounds(foot)[0][1], 0)
        check(f"{side}_thigh_only_proximal_edge_extended_0_8u",
              close(difference(thigh["to"], old_thigh["to"]), [0, PELVIS_LIFT, 0])
              and close(difference(thigh["origin"], old_thigh["origin"]), [0, PELVIS_LIFT, 0])
              and thigh["from"] == old_thigh["from"])
        axis_aligned = all(close(e.get("rotation", [0, 0, 0]), [0, 0, 0])
                           for e in (pelvis_after, thigh))
        plo, phi = bounds(pelvis_after)
        tlo, thi = bounds(thigh)
        overlap = [min(p1, t1) - max(p0, t0) for p0, p1, t0, t1 in zip(plo, phi, tlo, thi)]
        vertical_gap = plo[1] - thi[1]
        check(f"{side}_pelvis_thigh_zero_gap_and_positive_contact_area",
              axis_aligned and abs(vertical_gap) <= TOLERANCE
              and overlap[0] > TOLERANCE and overlap[2] > TOLERANCE,
              {"vertical_gap_u": vertical_gap, "overlap_xyz_u": overlap,
               "contact_area_u2": overlap[0] * overlap[2], "unrotated_contact_boxes": axis_aligned})
        leg_measures[side] = {"knee_y_u": thigh["from"][1], "sole_y_u": bounds(foot)[0][1],
                              "pelvis_bottom_y_u": plo[1], "thigh_top_y_u": thi[1],
                              "vertical_gap_u": vertical_gap, "contact_area_u2": overlap[0] * overlap[2]}

        palm = new[f"hand_{side}_palm"]
        thumb = new[f"hand_{side}_thumb"]
        parts = {part: new[f"hand_{side}_{part}"] for part in EXPECTED_FINGER_ORDER}
        centers_y = {part: center(e)[1] for part, e in parts.items()}
        order = sorted(parts, key=lambda part: -centers_y[part])
        thumb_lo, thumb_hi = bounds(thumb)
        highest_four = max(bounds(parts[part])[1][1] for part in FINGERS)
        clearance = thumb_lo[1] - highest_four
        distances = {part: aabb_distance(thumb, parts[part]) for part in FINGERS}
        closest = min(distances, key=distances.get)
        next_below = order[order.index("thumb") + 1] if order.index("thumb") < 4 else None
        check(f"{side}_thumb_is_above_all_four_fingers", clearance > TOLERANCE,
              clearance, "positive clearance in world +Y")
        check(f"{side}_index_immediately_neighbors_thumb",
              next_below == "index" and closest == "index",
              {"immediately_below_thumb": next_below, "closest_finger_to_thumb": closest},
              {"immediately_below_thumb": "index", "closest_finger_to_thumb": "index"})
        check(f"{side}_finger_order_from_top_is_thumb_index_middle_ring_little",
              order == EXPECTED_FINGER_ORDER, order, EXPECTED_FINGER_ORDER)
        check(f"{side}_little_finger_does_not_neighbor_thumb",
              next_below != "little" and closest != "little",
              {"immediately_below_thumb": next_below, "closest_finger_to_thumb": closest})
        shoulder = new[f"arm_{side}_upper"]["origin"]
        elbow = new[f"arm_{side}_lower"]["origin"]
        wrist = palm["origin"]
        check(f"{side}_horizontal_T_arm_and_palm_preserved",
              old[f"hand_{side}_palm"] == palm
              and abs(shoulder[1] - elbow[1]) <= TOLERANCE
              and abs(elbow[1] - wrist[1]) <= TOLERANCE
              and outward * (wrist[0] - shoulder[0]) > 0
              and close(rotate([0, 0, -1], palm["rotation"]), [0, 0, -1]))
        check(f"{side}_all_fingers_point_outward_in_T_pose",
              all(close(rotate([0, -1, 0], e["rotation"]), [outward, 0, 0]) for e in parts.values()))
        hand_measures[side] = {"centers_world_y_u": centers_y, "order_top_to_bottom": order,
                               "expected_order_top_to_bottom": EXPECTED_FINGER_ORDER,
                               "immediately_below_thumb": next_below,
                               "closest_finger_to_thumb": closest,
                               "thumb_to_finger_box_distances_u": distances,
                               "thumb_world_y_range_u": [thumb_lo[1], thumb_hi[1]],
                               "four_fingers_top_y_u": highest_four,
                               "thumb_clearance_above_four_u": clearance,
                               "finger_world_bounds_u": {part: bounds(e) for part, e in parts.items()}}

    failures = [entry["requirement"] for entry in checks if not entry["pass"]]
    return clean({"model": code, "pass": not failures, "before": before_source, "after": after_source,
                  "cube_count": len(new), "changed_elements_vs_v03": [name for name in new if old[name] != new[name]],
                  "pelvis_dimensions_before_u": size(pelvis_before),
                  "pelvis_dimensions_after_u": size(pelvis_after),
                  "pelvis_y_range_before_u": [bounds(pelvis_before)[0][1], bounds(pelvis_before)[1][1]],
                  "pelvis_y_range_after_u": [bounds(pelvis_after)[0][1], bounds(pelvis_after)[1][1]],
                  "abdomen_height_before_after_u": [size(abdomen_before)[1], size(abdomen_after)[1]],
                  "chest_y_range_u": [bounds(new["chest"])[0][1], bounds(new["chest"])[1][1]],
                  "height_u": max(after_y) - min(after_y), "legs": leg_measures, "hands": hand_measures,
                  "check_count": len(checks), "failure_count": len(failures), "failures": failures,
                  "checks": checks})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before-dir", type=Path, required=True)
    parser.add_argument("--after-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    reports = [audit_model(code, args.before_dir, args.after_dir) for code in ("B-M2", "B-F2")]
    result = {"audit": "LifeRP 01-01 v04 explicit user requirements, recovered bytes",
              "source_commit_v03": "ee01b21f699782b9e7cf10649fb3a1694386f38a",
              "status": "PRE_ADOPTION_ROUGH_HAND_ORDER_FAIL" if any(not r["pass"] for r in reports) else "REQUIREMENTS_PASS_REVIEW_PENDING",
              "pass": all(r["pass"] for r in reports), "unit": "u; 16u = 1m; 0.8u = 0.05m",
              "coordinate_convention": "+Y up/head side; -Z front; element rotation Rz @ Ry @ Rx",
              "tolerance_u": TOLERANCE,
              "required_pelvis_lift_u": PELVIS_LIFT, "required_abdomen_shortening_u": PELVIS_LIFT,
              "source_files_modified": False, "blockbench_application_opened": False,
              "previous_numeric_audit_note": "Recovered numeric-audit.json is historical evidence. Its verifier tests thumb-above-four and preserves the four other fingers, but never tests index adjacency or their named order. Its pass flag does not establish the present user's hand requirements.",
              "check_count": sum(r.get("check_count", len(r["checks"])) for r in reports),
              "failure_count": sum(len(r["failures"]) for r in reports), "models": reports}
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
        print(json.dumps({"output": str(args.output), "pass": result["pass"],
                          "check_count": result["check_count"], "failure_count": result["failure_count"],
                          "models": [{"model": r["model"], "failures": r["failures"]} for r in reports]},
                         ensure_ascii=False, indent=2))
    else:
        print(text, end="")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
