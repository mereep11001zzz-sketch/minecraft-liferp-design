"""Independently audit saved v07 cuboids; never import the model generator.

Reads the delivered .bbmodel files.  scipy's Euler implementation, convex
half-spaces and a separating-axis test provide a second geometry calculation.
Run with --help for filename patterns.  No model or comparison is modified.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.distance import cdist
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parents[1]
TOL = 2e-7
FINGERS = ("thumb", "index", "middle", "ring", "little")
FOUR = FINGERS[1:]


def clean(value):
    if isinstance(value, np.ndarray):
        return np.round(value, 9).tolist()
    if isinstance(value, np.floating):
        return round(float(value), 9)
    if isinstance(value, np.integer):
        return int(value)
    return value


def matrix(element):
    # Lower-case xyz is the extrinsic sequence, equal to Rz @ Ry @ Rx.
    return Rotation.from_euler("xyz", element.get("rotation", [0, 0, 0]), degrees=True).as_matrix()


def size(element):
    return np.asarray(element["to"], float) - np.asarray(element["from"], float)


def box(element):
    low, high = np.asarray(element["from"], float), np.asarray(element["to"], float)
    pivot = np.asarray(element.get("origin", [0, 0, 0]), float)
    axes = matrix(element)
    center = pivot + axes @ ((low + high) / 2 - pivot)
    local = np.asarray(list(itertools.product(*zip(low, high))))
    vertices = (local - pivot) @ axes.T + pivot
    half = (high - low) / 2
    normals = np.concatenate((axes.T, -axes.T))
    offsets = normals @ center + np.concatenate((half, half))
    return {"center": center, "axes": axes, "half": half, "vertices": vertices,
            "normals": normals, "offsets": offsets}


def vertices(element):
    return box(element)["vertices"]


def inside(points, target, tolerance=TOL):
    b = box(target) if isinstance(target, dict) and "from" in target else target
    return np.all(np.asarray(points) @ b["normals"].T <= b["offsets"] + tolerance, axis=-1)


def cap(element, near):
    """Nearest end face of a finger's longest local dimension and its far end."""
    low, high = np.asarray(element["from"], float), np.asarray(element["to"], float)
    pivot = np.asarray(element.get("origin", [0, 0, 0]), float)
    axes = matrix(element)
    axis = int(np.argmax(high - low))
    center = (low + high) / 2
    a, b = center.copy(), center.copy()
    a[axis], b[axis] = low[axis], high[axis]
    ends = np.asarray([pivot + axes @ (p - pivot) for p in (a, b)])
    root_index = int(np.argmin(np.linalg.norm(ends - np.asarray(near), axis=1)))
    root, tip = ends[root_index], ends[1 - root_index]
    others = [i for i in range(3) if i != axis]
    face = []
    for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
        p = center.copy()
        p[axis] = (low, high)[root_index][axis]
        p[others[0]] = (low, high)[i][others[0]]
        p[others[1]] = (low, high)[j][others[1]]
        face.append(pivot + axes @ (p - pivot))
    return root, tip, np.asarray(face)


def clipped_face_area(face, target):
    b = box(target)
    polygon = list(np.asarray(face))
    for n, offset in zip(b["normals"], b["offsets"]):
        if not polygon:
            return 0.0
        clipped = []
        for start, end in zip(polygon, polygon[1:] + polygon[:1]):
            ds, de = float(n @ start - offset), float(n @ end - offset)
            s_in, e_in = ds <= TOL, de <= TOL
            if s_in:
                clipped.append(start)
            if s_in != e_in:
                clipped.append(start + (end - start) * ds / (ds - de))
        polygon = clipped
    if len(polygon) < 3:
        return 0.0
    origin = polygon[0]
    area = sum(np.linalg.norm(np.cross(polygon[i] - origin, polygon[i + 1] - origin)) / 2
               for i in range(1, len(polygon) - 1))
    return float(area)


def sat_gap(a, b):
    """Largest separating-axis interval gap; positive means disjoint OBBs."""
    aa, bb = box(a), box(b)
    axes = list(aa["axes"].T) + list(bb["axes"].T)
    axes += [np.cross(x, y) for x in aa["axes"].T for y in bb["axes"].T]
    gaps = []
    for axis in axes:
        norm = np.linalg.norm(axis)
        if norm < 1e-9:
            continue
        axis = axis / norm
        va, vb = aa["vertices"] @ axis, bb["vertices"] @ axis
        gaps.append(max(float(va.min() - vb.max()), float(vb.min() - va.max())))
    return max(gaps)


def intersection_volume(a, b):
    """Intersection volume from candidate vertices of the 12 supporting planes."""
    aa, bb = box(a), box(b)
    normals = np.concatenate((aa["normals"], bb["normals"]))
    offsets = np.concatenate((aa["offsets"], bb["offsets"]))
    candidates = [p for p in np.concatenate((aa["vertices"], bb["vertices"]))
                  if np.all(normals @ p <= offsets + TOL)]
    for triple in itertools.combinations(range(12), 3):
        eq = normals[list(triple)]
        if abs(np.linalg.det(eq)) < 1e-10:
            continue
        point = np.linalg.solve(eq, offsets[list(triple)])
        if np.all(normals @ point <= offsets + TOL):
            candidates.append(point)
    if len(candidates) < 4:
        return 0.0
    pts = np.unique(np.round(candidates, 9), axis=0)
    if len(pts) < 4 or np.linalg.matrix_rank(pts - pts[0], tol=1e-8) < 3:
        return 0.0
    return float(ConvexHull(pts).volume)


def vertex_error(a, b):
    distances = cdist(np.asarray(a), np.asarray(b))
    return float(max(distances.min(axis=0).max(), distances.min(axis=1).max()))


def fit_rigid(source, target):
    """Corresponding saved cuboid vertices determine a proper rigid transform."""
    source, target = np.asarray(source), np.asarray(target)
    s, t = source.mean(axis=0), target.mean(axis=0)
    u, _, vh = np.linalg.svd((source - s).T @ (target - t))
    correction = np.eye(3)
    correction[-1, -1] = np.linalg.det(vh.T @ u.T)
    rotation = vh.T @ correction @ u.T
    shift = t - rotation @ s
    return rotation, shift


class Audit:
    def __init__(self):
        self.checks = []
        self.measurements = {}

    def check(self, scope, name, passed, **detail):
        self.checks.append({"scope": scope, "check": name, "pass": bool(passed),
                            **{k: clean(v) for k, v in detail.items()}})

    def structure(self, code, variant, baseline, model):
        scope = code + "/" + variant
        old = baseline["elements"]
        new = model["elements"]
        self.check(scope, "same named elements and UUIDs in the same order",
                   [(e["name"], e["uuid"]) for e in old] == [(e["name"], e["uuid"]) for e in new])
        self.check(scope, "cube-only unchanged element count", len(old) == len(new)
                   and all(e.get("type", "cube") == "cube" for e in new), count=len(new))
        self.check(scope, "no animation or groups added", not model.get("animations")
                   and not model.get("groups") and model.get("outliner") == baseline.get("outliner"))
        self.check(scope, "saved materials and resolution preserved",
                   all(model.get(key) == baseline.get(key) for key in ("textures", "resolution")))
        self.check(scope, "finite cuboid values and positive dimensions",
                   all(np.all(np.isfinite(np.concatenate((e["from"], e["to"], e["origin"], e.get("rotation", [0,0,0])))))
                       and np.all(size(e) > 0) for e in new))
        self.check(scope, "sharp uninflated unit-stretch boxes", all(not e.get("inflate", 0)
                   and e.get("stretch", [1,1,1]) == [1,1,1] and not e.get("rescale", False) for e in new))
        names = {e["name"]: e for e in new}
        for side in ("R", "L"):
            self.check(scope + "/" + side, "one palm plus exactly five finger boxes",
                       sorted(n for n in names if n.startswith("hand_" + side + "_"))
                       == sorted("hand_" + side + "_" + p for p in ("palm", *FINGERS)))
        for part in ("palm", *FINGERS):
            mirrored = vertices(names["hand_R_" + part]) * [-1, 1, 1]
            error = vertex_error(mirrored, vertices(names["hand_L_" + part]))
            self.check(scope, "mirrored hand geometry " + part, error < TOL, max_vertex_error_u=error)

    def hand_connections(self, code, variant, model):
        elements = {e["name"]: e for e in model["elements"]}
        measurements = {}
        for side in ("R", "L"):
            scope = code + "/" + variant + "/" + side
            palm = elements["hand_" + side + "_palm"]
            p = box(palm)
            wrist_gap = sat_gap(palm, elements["arm_" + side + "_lower"])
            self.check(scope, "palm touches or overlaps unchanged wrist geometry", wrist_gap <= TOL,
                       separating_axis_gap_u=wrist_gap)
            measures = {}
            for finger in FINGERS:
                e = elements["hand_" + side + "_" + finger]
                root, tip, face = cap(e, p["center"])
                area = clipped_face_area(face, palm)
                volume = intersection_volume(e, palm)
                self.check(scope, finger + " root center remains in palm", bool(inside(root, palm)), root=root)
                self.check(scope, finger + " root face has palm contact area", area > 1e-5,
                           clipped_area_u2=area, overlap_volume_u3=volume)
                self.check(scope, finger + " tip projects beyond palm", not bool(inside(tip, palm)), tip=tip)
                measures[finger] = {"root": clean(root), "tip": clean(tip), "length_u": clean(np.max(size(e))),
                                    "root_contact_area_u2": clean(np.float64(area)),
                                    "palm_intersection_volume_u3": clean(np.float64(volume))}
            for first, second in itertools.combinations(FINGERS, 2):
                ea, eb = (elements["hand_" + side + "_" + f] for f in (first, second))
                gap = sat_gap(ea, eb)
                self.check(scope, first + "/" + second + " have no overlapping interiors", gap >= -TOL,
                           separating_axis_gap_u=gap)
            measurements[side] = measures
        self.measurements[code + "/" + variant] = measurements

    def open_pose(self, code, baseline, model):
        scope = code + "/open"
        old = {e["name"]: e for e in baseline["elements"]}
        new = {e["name"]: e for e in model["elements"]}
        changed_nonhands = [n for n in old if not n.startswith("hand_") and old[n] != new[n]]
        self.check(scope, "all non-hand dictionaries exactly preserve v06", not changed_nonhands,
                   changed_names=changed_nonhands)
        changed_hands = [n for n in old if n.startswith("hand_") and old[n] != new[n]]
        self.check(scope, "hand revision is present", bool(changed_hands), changed_names=changed_hands)
        for side, sign in (("R", 1), ("L", -1)):
            ps = scope + "/" + side
            palm = new["hand_" + side + "_palm"]
            pv = vertices(palm)
            arm = new["arm_" + side + "_lower"]
            av = vertices(arm)
            width, wrist_width = np.ptp(pv[:, 1]), np.ptp(av[:, 1])
            self.check(ps, "palm slightly wider than wrist in frontal plane",
                       width > wrist_width + TOL and width <= 1.4 * wrist_width + TOL,
                       palm_width_u=width, wrist_width_u=wrist_width, ratio=width / wrist_width)
            broad_normal = matrix(palm)[:, int(np.argmin(size(palm)))]
            self.check(ps, "palm broad face points front/back", abs(broad_normal[2]) > 1 - TOL,
                       broad_face_normal=broad_normal)
            lengths = [np.max(size(new["hand_" + side + "_" + f])) for f in FINGERS]
            self.check(ps, "five equal finger-box lengths", max(lengths) - min(lengths) < TOL,
                       lengths_u=np.array(lengths))
            self.check(ps, "finger lengths retained from v06", all(abs(np.max(size(old["hand_" + side + "_" + f]))
                       - np.max(size(new["hand_" + side + "_" + f]))) < TOL for f in FINGERS))
            roots, tips, angles = {}, {}, {}
            for f in FINGERS:
                root, tip, _ = cap(new["hand_" + side + "_" + f], box(palm)["center"])
                roots[f], tips[f] = root, tip
                d = (tip - root) / np.linalg.norm(tip - root)
                angles[f] = float(np.degrees(np.arctan2(d[1], sign * d[0])))
            self.check(ps, "thumb/index/middle/ring/little roots are ordered top to bottom",
                       all(roots[a][1] > roots[b][1] + TOL for a, b in zip(FINGERS, FINGERS[1:])),
                       root_Y_u=np.array([roots[f][1] for f in FINGERS]))
            self.check(ps, "thumb/index/middle/ring/little tips are ordered top to bottom",
                       all(tips[a][1] > tips[b][1] + TOL for a, b in zip(FINGERS, FINGERS[1:])),
                       tip_Y_u=np.array([tips[f][1] for f in FINGERS]))
            self.check(ps, "four fingers fan in a strictly ordered gentle angular range",
                       all(angles[a] > angles[b] + 1 for a, b in zip(FOUR, FOUR[1:]))
                       and max(abs(angles[f]) for f in FOUR) <= 25,
                       angles_degrees={f: round(angles[f], 9) for f in FOUR})
            self.check(ps, "thumb opens upward in a distinct direction",
                       angles["thumb"] > max(angles[f] for f in FOUR) + 15
                       and angles["thumb"] <= 100, angle_degrees=angles["thumb"])
            proximal_x = np.min(pv[:, 0] * sign)
            length = np.ptp(pv[:, 0])
            thumb_distance = roots["thumb"][0] * sign - proximal_x
            self.check(ps, "thumb attaches on wrist-side half of palm", -TOL <= thumb_distance <= length * 0.5 + TOL,
                       root_distance_from_wrist_u=thumb_distance, palm_length_u=length)

    def relaxed_pose(self, code, opened, relaxed):
        scope = code + "/relaxed"
        old = {e["name"]: e for e in opened["elements"]}
        new = {e["name"]: e for e in relaxed["elements"]}
        self.check(scope, "relaxing fingers preserves all box dimensions",
                   all(np.allclose(size(old[n]), size(new[n]), atol=TOL, rtol=0) for n in old))
        changed_fixed = [n for n in old if (not n.startswith("hand_") or n.endswith("_palm")) and old[n] != new[n]]
        self.check(scope, "relaxed T-local changes only fingers", not changed_fixed, changed_names=changed_fixed)
        for side, sign in (("R", 1), ("L", -1)):
            palm = new["hand_" + side + "_palm"]
            for f in FOUR:
                root, tip, _ = cap(new["hand_" + side + "_" + f], box(palm)["center"])
                direction = (tip - root) / np.linalg.norm(tip - root)
                inward = float(np.degrees(np.arcsin(-direction[2])))
                self.check(scope + "/" + side, f + " inclines gently toward palm side",
                           5 <= inward <= 40 and sign * direction[0] > 0.5,
                           inward_angle_degrees=inward)

    def lowered_pose(self, code, relaxed, lowered):
        scope = code + "/lowered"
        old = {e["name"]: e for e in relaxed["elements"]}
        new = {e["name"]: e for e in lowered["elements"]}
        fixed = [n for n in old if not n.startswith(("hand_", "arm_"))]
        self.check(scope, "body outside posed arms exactly preserves v06", all(old[n] == new[n] for n in fixed))
        self.check(scope, "lowering arms preserves all box dimensions",
                   all(np.allclose(size(old[n]), size(new[n]), atol=TOL, rtol=0) for n in old))
        for side in ("R", "L"):
            source_arm = vertices(old["arm_" + side + "_lower"])
            target_arm = vertices(new["arm_" + side + "_lower"])
            rot, translation = fit_rigid(source_arm, target_arm)
            moving = [n for n in old if n.startswith(("hand_" + side + "_", "arm_" + side + "_"))]
            errors = {n: vertex_error(vertices(old[n]) @ rot.T + translation, vertices(new[n])) for n in moving}
            self.check(scope + "/" + side, "single rigid placement lowers complete arm and relaxed hand",
                       max(errors.values()) < TOL, max_vertex_error_u=max(errors.values()),
                       rotation_matrix=rot, translation_u=translation)
            wrist = box(new["hand_" + side + "_palm"])["center"]
            shoulder = np.asarray(new["arm_" + side + "_upper"]["origin"])
            self.check(scope + "/" + side, "hand is below shoulder", wrist[1] < shoulder[1] - 3,
                       palm_center_Y_u=wrist[1], shoulder_Y_u=shoulder[1])

    def length_trial(self, code, baseline, opened, trial):
        """The optional comparison changes only four distal end coordinates."""
        scope = code + "/length_trial"
        base = {e["name"]: e for e in baseline["elements"]}
        old = {e["name"]: e for e in opened["elements"]}
        new = {e["name"]: e for e in trial["elements"]}
        allowed = {"hand_" + side + "_" + finger for side in ("R", "L") for finger in ("middle", "little")}
        changed = {name for name in old if old[name] != new[name]}
        self.check(scope, "only middle and little on both hands differ from equal-length open",
                   changed == allowed, changed_names=sorted(changed))
        self.check(scope, "all non-hand dictionaries exactly preserve v06",
                   all(new[n] == base[n] for n in base if not n.startswith("hand_")))
        deltas = {"middle": 0.10 if code == "B-M2" else 0.09,
                  "little": -0.14 if code == "B-M2" else -0.13}
        for side in ("R", "L"):
            ps = scope + "/" + side
            palm_old = old["hand_" + side + "_palm"]
            palm_new = new["hand_" + side + "_palm"]
            roots, tips = {}, {}
            for finger in FINGERS:
                name = "hand_" + side + "_" + finger
                a, b = old[name], new[name]
                root, tip, face = cap(b, box(palm_new)["center"])
                roots[finger], tips[finger] = root, tip
                if finger not in deltas:
                    continue
                key = "to" if side == "R" else "from"
                normalized = copy.deepcopy(b)
                normalized[key][0] = a[key][0]
                self.check(ps, finger + " changes only the distal local-X endpoint",
                           normalized == a)
                delta = float(np.max(size(b)) - np.max(size(a)))
                self.check(ps, finger + " length delta equals the comparison-only amount",
                           abs(delta - deltas[finger]) < TOL,
                           delta_u=delta, expected_delta_u=deltas[finger])
                old_root, old_tip, old_face = cap(a, box(palm_old)["center"])
                face_error = vertex_error(face, old_face)
                self.check(ps, finger + " root face and root center stay fixed",
                           face_error < TOL and np.linalg.norm(root - old_root) < TOL,
                           max_root_face_error_u=face_error)
                direction = (tip - root) / np.linalg.norm(tip - root)
                old_direction = (old_tip - old_root) / np.linalg.norm(old_tip - old_root)
                error = float(np.linalg.norm(direction - old_direction))
                self.check(ps, finger + " world direction is unchanged", error < TOL,
                           unit_direction_error=error)
            self.check(ps, "semantic root order is retained",
                       all(roots[a][1] > roots[b][1] + TOL for a, b in zip(FINGERS, FINGERS[1:])))
            self.check(ps, "semantic fingertip order is retained",
                       all(tips[a][1] > tips[b][1] + TOL for a, b in zip(FINGERS, FINGERS[1:])))


def load(path):
    raw = path.read_bytes()
    return json.loads(raw), {"path": str(path.relative_to(HERE.parent)),
                            "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--open-pattern", default="LifeRP_{code}_open_v07.bbmodel")
    parser.add_argument("--relaxed-pattern", default="LifeRP_{code}_relaxed_local_v07.bbmodel")
    parser.add_argument("--down-pattern", default="LifeRP_{code}_relaxed_down_v07.bbmodel")
    parser.add_argument("--trial-pattern", default="LifeRP_{code}_open_length_trial_v07.bbmodel")
    parser.add_argument("--output", type=Path, default=HERE / "numeric-audit.json")
    args = parser.parse_args()
    audit = Audit()
    sources = []
    for code in ("B-M2", "B-F2"):
        baseline, info = load(HERE.parent / "v06/models" / f"LifeRP_{code}_plain_base_v06.bbmodel")
        sources.append(info)
        variants = {}
        for key, pattern in (("open", args.open_pattern), ("relaxed", args.relaxed_pattern), ("lowered", args.down_pattern)):
            variants[key], info = load(HERE / "models" / pattern.format(code=code))
            sources.append(info)
            audit.structure(code, key, baseline, variants[key])
            audit.hand_connections(code, key, variants[key])
        audit.open_pose(code, baseline, variants["open"])
        audit.relaxed_pose(code, variants["open"], variants["relaxed"])
        audit.lowered_pose(code, variants["relaxed"], variants["lowered"])
        trial, info = load(HERE / "models" / args.trial_pattern.format(code=code))
        sources.append(info)
        audit.structure(code, "length_trial", baseline, trial)
        audit.hand_connections(code, "length_trial", trial)
        audit.length_trial(code, baseline, variants["open"], trial)
    failures = [x for x in audit.checks if not x["pass"]]
    report = {"edition": "B-base v07 pre-adoption hands", "baseline_commit": "234c8776ef31e0df3b2d117d066f7d119993c57f",
              "method": "Saved JSON only; independent scipy extrinsic Euler transforms, world vertices, OBB separating axes, root-face clipping, convex intersection and proper rigid fitting. No generator or measurements are imported.",
              "limitations": "Numerical static cuboid inspection. Visual preference, Blockbench application opening, animation and adoption are separate.",
              "pass": not failures, "total_checks": len(audit.checks), "total_failures": len(failures),
              "sources": sources, "measurements": audit.measurements, "failures": failures, "checks": audit.checks}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"pass": not failures, "total_checks": len(audit.checks), "total_failures": len(failures),
                      "failures": failures, "output": str(args.output)}, ensure_ascii=False))
    raise SystemExit(0 if not failures else 1)


if __name__ == "__main__":
    main()
