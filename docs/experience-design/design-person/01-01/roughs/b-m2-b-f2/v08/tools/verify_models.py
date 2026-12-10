"""Independently audit saved v08 cuboids; never import the model generator.

Reads the delivered .bbmodel files.  scipy's Euler implementation, convex
half-spaces and a separating-axis test provide a second geometry calculation.
Checks the eight A/B open/lowered models. No model or comparison is modified.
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


BASE_COMMIT = "1aade4550ca83f81d56c8ecdaf8acc9f3c0bff47"
PARAMS = {
    "B-M2": {"palm": [1.25, 1.8, 1.7], "finger": 2.25, "thumb": 1.6, "thumb_root": .28},
    "B-F2": {"palm": [1.15, 1.55, 1.45], "finger": 2.15, "thumb": 1.5, "thumb_root": .26},
}
OPEN_FAN = {"thumb": 55, "index": 10, "middle": 3, "ring": -3, "little": -10}
NATURAL_FAN = {"thumb": 31, "index": 3, "middle": 1, "ring": -1, "little": -3}
NATURAL_CURL = {"thumb": 18, "index": 15, "middle": 20, "ring": 23, "little": 26}


def index(model):
    return {e["name"]: e for e in model["elements"]}


def load(path):
    raw = path.read_bytes()
    return json.loads(raw), {"path": str(path.relative_to(HERE.parent)),
                            "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def undo_arm_pose(element, side, base_open):
    """Express a posed cuboid in the original T arm frame from its world OBB.

    This is a geometric inverse, not a call into the model generator.  The
    equivalent temporary box uses its center as pivot; saved data is untouched.
    """
    sign = 1 if side == "R" else -1
    shoulder = np.asarray(index(base_open)["arm_" + side + "_upper"]["origin"], float)
    q = (Rotation.from_euler("z", -80 * sign, degrees=True)
         * Rotation.from_euler("x", -90, degrees=True)).as_matrix()
    original = box(element)
    center = shoulder + q.T @ (original["center"] - shoulder)
    axes = q.T @ original["axes"]
    result = copy.deepcopy(element)
    result["origin"] = center.tolist()
    result["from"] = (center - size(element) / 2).tolist()
    result["to"] = (center + size(element) / 2).tolist()
    result["rotation"] = Rotation.from_matrix(axes).as_euler("xyz", degrees=True).tolist()
    return result


def canonical_elements(model, pose, base_open):
    result = index(model)
    if pose == "open":
        return result
    return {name: undo_arm_pose(e, "R" if "_R_" in name else "L", base_open)
            if name.startswith(("hand_", "arm_")) else e for name, e in result.items()}


def reach(elements, side):
    sign = 1 if side == "R" else -1
    palm = elements["hand_" + side + "_palm"]
    pv = vertices(palm)
    wrist_x = float(np.min(sign * pv[:, 0]))
    wrist = np.array([sign * wrist_x, (pv[:, 1].max() + pv[:, 1].min()) / 2,
                      (pv[:, 2].max() + pv[:, 2].min()) / 2])
    tips = [cap(elements["hand_" + side + "_" + f], box(palm)["center"])[1] for f in FINGERS]
    all_v = np.concatenate([vertices(elements["hand_" + side + "_" + f]) for f in FINGERS])
    return {"wrist": wrist, "farthest_tip_center": max(np.linalg.norm(t - wrist) for t in tips),
            "furthest_x_surface": np.max(sign * all_v[:, 0]) - wrist_x}


class Audit:
    def __init__(self):
        self.checks = []
        self.measurements = {}

    def check(self, scope, name, passed, **detail):
        self.checks.append({"scope": scope, "check": name, "pass": bool(passed),
                            **{k: clean(v) for k, v in detail.items()}})

    def structure(self, scope, baseline, model):
        old, new = baseline["elements"], model["elements"]
        self.check(scope, "same named elements and UUIDs in the same order",
                   [(e["name"], e["uuid"]) for e in old] == [(e["name"], e["uuid"]) for e in new])
        self.check(scope, "same cube count and no extra joints", len(old) == len(new)
                   and all(e.get("type", "cube") == "cube" for e in new), count=len(new))
        self.check(scope, "no groups, rig or animation", not model.get("groups")
                   and not model.get("animations") and model.get("outliner") == baseline.get("outliner"))
        self.check(scope, "material, resolution and model format preserved",
                   all(model.get(key) == baseline.get(key) for key in ("textures", "resolution", "meta")))
        self.check(scope, "finite coordinates and strictly positive dimensions",
                   all(np.all(np.isfinite(np.concatenate((e["from"], e["to"], e["origin"], e.get("rotation", [0,0,0])))))
                       and np.all(size(e) > 0) for e in new))
        self.check(scope, "sharp cuboids without stretch, inflate or rescale",
                   all(not e.get("inflate", 0) and e.get("stretch", [1,1,1]) == [1,1,1]
                       and not e.get("rescale", False) for e in new))
        names = index(model)
        for side in ("R", "L"):
            self.check(scope + "/" + side, "one palm and five one-piece fingers",
                       sorted(n for n in names if n.startswith("hand_" + side + "_"))
                       == sorted("hand_" + side + "_" + f for f in ("palm", *FINGERS)))
        for part in ("palm", *FINGERS):
            error = vertex_error(vertices(names["hand_R_" + part]) * [-1,1,1], vertices(names["hand_L_" + part]))
            self.check(scope, "mirrored hand world vertices " + part, error < TOL, max_vertex_error_u=error)
        for part in ("thigh", "shin", "foot"):
            error = vertex_error(vertices(names["leg_R_" + part]) * [-1,1,1], vertices(names["leg_L_" + part]))
            self.check(scope, "mirrored leg world vertices " + part, error < TOL, max_vertex_error_u=error)

    def preserved_scope(self, scope, variant, baseline, model):
        old, new = index(baseline), index(model)
        allowed = {n for n in old if n.startswith("hand_")}
        if variant == "B":
            allowed |= {"leg_" + s + "_" + p for s in ("R", "L") for p in ("thigh", "shin")}
        changed = {n for n in old if old[n] != new[n]}
        self.check(scope, "exact authorized element change set", changed == allowed,
                   changed_names=sorted(changed), allowed_names=sorted(allowed))
        self.check(scope, "upper arms and forearms exactly preserve matching v07 pose",
                   all(old[n] == new[n] for n in old if n.startswith("arm_")))
        self.check(scope, "head, torso, pelvis, breast and foot dictionaries preserved",
                   all(old[n] == new[n] for n in old if not n.startswith(("hand_", "arm_", "leg_")))
                   and all(old["leg_" + s + "_foot"] == new["leg_" + s + "_foot"] for s in ("R", "L")))
        old_v = np.concatenate([vertices(e) for e in baseline["elements"]])
        new_v = np.concatenate([vertices(e) for e in model["elements"]])
        self.check(scope, "whole-body top and sole height preserved",
                   abs(old_v[:,1].max() - new_v[:,1].max()) < TOL
                   and abs(old_v[:,1].min() - new_v[:,1].min()) < TOL,
                   old_height_u=float(np.ptp(old_v[:,1])), new_height_u=float(np.ptp(new_v[:,1])))

    def hands(self, code, variant, pose, base_open, baseline, model):
        scope = code + "/" + variant + "/" + pose
        raw = index(model)
        new = canonical_elements(model, pose, base_open)
        old = canonical_elements(baseline, pose, base_open)
        expected = PARAMS[code]
        result = {}
        for side, sign in (("R",1),("L",-1)):
            ss = scope + "/" + side
            palm = new["hand_" + side + "_palm"]
            arm = new["arm_" + side + "_lower"]
            pv, av = vertices(palm), vertices(arm)
            self.check(ss, "palm dimensions match prescribed short hand", np.allclose(size(palm), expected["palm"], atol=TOL, rtol=0),
                       dimensions_u=size(palm))
            self.check(ss, "palm width exactly equals forearm wrist width",
                       abs(np.ptp(pv[:,1]) - np.ptp(av[:,1])) < TOL,
                       palm_width_u=float(np.ptp(pv[:,1])), wrist_width_u=float(np.ptp(av[:,1])))
            self.check(ss, "palm depth exactly equals forearm wrist depth",
                       abs(np.ptp(pv[:,2]) - np.ptp(av[:,2])) < TOL,
                       palm_depth_u=float(np.ptp(pv[:,2])), wrist_depth_u=float(np.ptp(av[:,2])))
            p_face = pv[np.abs(sign * pv[:,0] - np.min(sign * pv[:,0])) < TOL]
            a_face = av[np.abs(sign * av[:,0] - np.max(sign * av[:,0])) < TOL]
            error = vertex_error(p_face, a_face)
            self.check(ss, "complete wrist and palm contact rectangles coincide", error < TOL,
                       max_corner_error_u=error)
            self.check(ss, "palm frontal plane unchanged in T inspection frame",
                       abs(matrix(palm)[2,2] - 1) < TOL)
            roots, tips, local_measures = {}, {}, {}
            pc = box(palm)["center"]
            for finger in FINGERS:
                name = "hand_" + side + "_" + finger
                e, old_e = new[name], old[name]
                dims = size(e)
                length = expected["thumb"] if finger == "thumb" else expected["finger"]
                self.check(ss, finger + " length matches trial specification", abs(dims[0] - length) < TOL,
                           length_u=float(dims[0]), expected_length_u=length)
                self.check(ss, finger + " width and depth are retained from v07",
                           np.allclose(dims[1:], size(old_e)[1:], atol=TOL, rtol=0), cross_section_u=dims[1:])
                root, tip, face = cap(e, pc)
                roots[finger], tips[finger] = root, tip
                self.check(ss, finger + " root stays within palm", bool(inside(root, palm)), root=root)
                area = clipped_face_area(face, palm)
                volume = intersection_volume(e, palm)
                self.check(ss, finger + " has nonzero palm root-face contact", area > 1e-5,
                           clipped_root_area_u2=area, overlap_volume_u3=volume)
                self.check(ss, finger + " tip remains outside palm", not bool(inside(tip, palm)), tip=tip)
                direction = (tip - root) / np.linalg.norm(tip - root)
                fan = float(np.degrees(np.arctan2(direction[1], sign * direction[0])))
                curl = float(np.degrees(np.arcsin(-direction[2])))
                expected_fan = (OPEN_FAN if pose == "open" else NATURAL_FAN)[finger]
                expected_curl = 0 if pose == "open" else NATURAL_CURL[finger]
                self.check(ss, finger + " fan angle matches pose", abs(fan - expected_fan) < 2e-6,
                           angle_degrees=fan, expected_degrees=expected_fan)
                self.check(ss, finger + " inward curl matches pose", abs(curl - expected_curl) < 2e-6,
                           angle_degrees=curl, expected_degrees=expected_curl)
                if finger in FOUR:
                    inset = np.max(sign * pv[:,0]) - sign * root[0]
                    self.check(ss, finger + " root retains 0.14u distal-palm inset", abs(inset - .14) < TOL,
                               inset_u=float(inset))
                else:
                    offset = sign * root[0] - np.min(sign * pv[:,0])
                    self.check(ss, "thumb root retains wrist-side placement", abs(offset - expected["thumb_root"]) < TOL,
                               distance_from_wrist_u=float(offset))
                local_measures[finger] = {"root": clean(root), "tip": clean(tip), "length_u": float(dims[0]),
                                          "fan_degrees": fan, "curl_degrees": curl,
                                          "root_contact_area_u2": area, "palm_overlap_volume_u3": volume}
            self.check(ss, "four fingers are equal in length",
                       max(size(new["hand_"+side+"_"+f])[0] for f in FOUR)
                       - min(size(new["hand_"+side+"_"+f])[0] for f in FOUR) < TOL)
            self.check(ss, "semantic root order remains thumb/index/middle/ring/little",
                       all(roots[a][1] > roots[b][1] + TOL for a,b in zip(FINGERS,FINGERS[1:])))
            self.check(ss, "semantic tip order remains thumb/index/middle/ring/little",
                       all(tips[a][1] > tips[b][1] + TOL for a,b in zip(FINGERS,FINGERS[1:])))
            pair_gaps = {}
            for a,b in itertools.combinations(FINGERS,2):
                gap = sat_gap(new["hand_"+side+"_"+a], new["hand_"+side+"_"+b])
                self.check(ss, a + "/" + b + " have a positive separating-axis gap", gap > 1e-5,
                           separating_axis_gap_u=gap)
                pair_gaps[a+"/"+b] = gap
            before, after = reach(old,side), reach(new,side)
            delta = after["farthest_tip_center"] - before["farthest_tip_center"]
            ratio = delta / before["farthest_tip_center"]
            self.check(ss, "wrist-to-tip-center reach remains similar within internal 1 percent check",
                       abs(ratio) < .01,
                       old_u=float(before["farthest_tip_center"]), new_u=float(after["farthest_tip_center"]),
                       delta_u=float(delta), relative_delta=float(ratio),
                       criterion_status="Internal interpretation of similar reach; not a user-adopted fixed acceptance threshold.")
            if pose == "open":
                old_palm_length = float(size(old["hand_"+side+"_palm"])[0])
                old_finger_length = float(size(old["hand_"+side+"_index"])[0])
                nominal_old = old_palm_length + old_finger_length - .14
                nominal_new = expected["palm"][0] + expected["finger"] - .14
                self.check(ss, "unrotated longitudinal palm-plus-finger reach preserved",
                           abs(nominal_old-nominal_new)<TOL, old_u=nominal_old,new_u=nominal_new)
            raw_gap = sat_gap(raw["hand_"+side+"_palm"], raw["arm_"+side+"_lower"])
            self.check(ss, "actual saved pose has no wrist gap", abs(raw_gap) < TOL,
                       separating_axis_gap_u=raw_gap)
            result[side] = {"fingers": local_measures, "finger_pair_separating_gaps_u": pair_gaps,
                            "reach": {"v07_tip_center_u": float(before["farthest_tip_center"]),
                                      "v08_tip_center_u": float(after["farthest_tip_center"]),
                                      "tip_center_delta_u": float(delta),
                                      "v07_x_surface_u": float(before["furthest_x_surface"]),
                                      "v08_x_surface_u": float(after["furthest_x_surface"]),
                                      "x_surface_delta_u": float(after["furthest_x_surface"]-before["furthest_x_surface"])}}
        self.measurements[scope] = result

    def legs(self, scope, variant, baseline, model):
        old, new = index(baseline), index(model)
        for side in ("R","L"):
            ss = scope + "/" + side
            thigh = new["leg_"+side+"_thigh"]
            shin = new["leg_"+side+"_shin"]
            foot = new["leg_"+side+"_foot"]
            delta = .5 if variant == "B" else 0.0
            wanted_thigh = copy.deepcopy(old["leg_"+side+"_thigh"])
            wanted_shin = copy.deepcopy(old["leg_"+side+"_shin"])
            wanted_thigh["from"][1] += delta
            wanted_shin["to"][1] += delta
            wanted_shin["origin"][1] += delta
            self.check(ss, "thigh has only authorized lower-edge change", thigh == wanted_thigh)
            self.check(ss, "shin has only authorized upper-edge and knee-pivot change", shin == wanted_shin)
            self.check(ss, "knee height changes by the requested amount",
                       abs(thigh["from"][1]-old["leg_"+side+"_thigh"]["from"][1]-delta)<TOL,
                       delta_u=thigh["from"][1]-old["leg_"+side+"_thigh"]["from"][1])
            self.check(ss, "thigh and shin meet at knee without gap",
                       abs(thigh["from"][1]-shin["to"][1])<TOL
                       and abs(sat_gap(thigh,shin))<TOL,
                       thigh_lower_Y_u=thigh["from"][1], shin_upper_Y_u=shin["to"][1])
            self.check(ss, "hip and ankle connections retain zero vertical gap",
                       abs(thigh["to"][1]-new["pelvis"]["from"][1])<TOL
                       and abs(shin["from"][1]-foot["to"][1])<TOL)
            total_before = size(old["leg_"+side+"_thigh"])[1]+size(old["leg_"+side+"_shin"])[1]
            total_after = size(thigh)[1]+size(shin)[1]
            self.check(ss, "combined thigh and shin length preserved", abs(total_before-total_after)<TOL,
                       old_u=float(total_before),new_u=float(total_after))
            self.check(ss, "leg widths depths and all leg rotations retained",
                       all(np.allclose(size(new["leg_"+side+"_"+p])[[0,2]],size(old["leg_"+side+"_"+p])[[0,2]],atol=TOL,rtol=0)
                           and new["leg_"+side+"_"+p]["rotation"]==old["leg_"+side+"_"+p]["rotation"] for p in ("thigh","shin","foot")))

    def cross_variants(self, code, models):
        for pose in ("open","relaxed_down"):
            a,b=index(models[("A",pose)]),index(models[("B",pose)])
            changed=[n for n in a if a[n]!=b[n]]
            allowed={"leg_"+s+"_"+p for s in ("R","L") for p in ("thigh","shin")}
            self.check(code+"/A_vs_B/"+pose,"B differs from A only in four knee-adjacent boxes",set(changed)==allowed,changed_names=changed)
        for variant in ("A","B"):
            a,b=index(models[(variant,"open")]),index(models[(variant,"relaxed_down")])
            self.check(code+"/"+variant+"/poses","open and lowered use identical cuboid dimensions",
                       all(np.allclose(size(a[n]),size(b[n]),atol=TOL,rtol=0) for n in a))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE/"numeric-audit.json")
    args=parser.parse_args()
    audit=Audit();sources=[]
    for code in ("B-M2","B-F2"):
        bases={}
        for pose in ("open","relaxed_down"):
            bases[pose],info=load(HERE.parent/"v07/models"/f"LifeRP_{code}_{pose}_v07.bbmodel")
            sources.append(info)
        models={}
        for variant in ("A","B"):
            for pose in ("open","relaxed_down"):
                model,info=load(HERE/"models"/f"LifeRP_{code}_{variant}_{pose}_v08.bbmodel")
                sources.append(info);models[(variant,pose)]=model
                scope=code+"/"+variant+"/"+pose
                audit.structure(scope,bases[pose],model)
                audit.preserved_scope(scope,variant,bases[pose],model)
                audit.hands(code,variant,pose,bases["open"],bases[pose],model)
                audit.legs(scope,variant,bases[pose],model)
        audit.cross_variants(code,models)
    failures=[x for x in audit.checks if not x["pass"]]
    report={"edition":"B-base v08 hand and knee comparison; pre-adoption",
            "baseline_commit":BASE_COMMIT,
            "method":"Saved JSON only. Self-contained independent scipy extrinsic Euler transforms, world OBBs, root-face clipping, convex intersection and separating axes. No generator, metrics or prior-version module is imported.",
            "scope":"A changes hands only; B adds +0.5u knee trial. Corresponding v07 open/down poses are direct preservation baselines. Four fingers stay equal; thumb is a separate 1.6/1.5u trial. Natural thumb fan31 resolves contact after palm shortening.",
            "limitations":"Static numerical checks. Similar reach uses a documented internal 1% tolerance; this does not adopt a user acceptance threshold. Visual preference, Blockbench application opening, animation and adoption remain separate.",
            "pass":not failures,"total_checks":len(audit.checks),"total_failures":len(failures),
            "sources":sources,"measurements":audit.measurements,"failures":failures,"checks":audit.checks}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"pass":not failures,"total_checks":len(audit.checks),"total_failures":len(failures),"failures":failures,"output":str(args.output)},ensure_ascii=False))
    raise SystemExit(0 if not failures else 1)


if __name__ == "__main__":
    main()
