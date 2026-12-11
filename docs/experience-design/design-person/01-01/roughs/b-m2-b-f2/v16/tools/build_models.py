#!/usr/bin/env python3
"""Derive the v16 torso-depth candidate from the 12 corresponding v15 originals.

Only abdomen Z bounds and its four depth-dependent UV rectangles are changed.
The existing atlas allocation, PNG bytes, all texture records, and all other
model content are retained. This is static design work, not a MOD implementation.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / "v15"
SOURCE_COMMIT = "a50db0b7861843d8cea28abb2317787bfb6942ed"
REPO = "https://github.com/mereep11001zzz-sketch/minecraft-liferp-design"
REPO_PREFIX = "docs/experience-design/design-person/01-01/roughs/b-m2-b-f2"
CODES = ("B-M2", "B-F2")
POSES = ("open", "relaxed_down")
VARIANTS = ("plain", "checker", "lines")
FACES = ("north", "east", "south", "west", "up", "down")
CHANGED_FACES = ("east", "west", "up", "down")
GEOMETRY_KEYS = ("from", "to", "origin", "rotation")


def number(value):
    return round(float(value), 10)


def dimensions(element):
    return [number(b - a) for a, b in zip(element["from"], element["to"])]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def budget(value):
    return max(1, math.floor(float(value) + 0.5 + 1e-8))


def face_dimensions(size, face):
    width, height, depth = size
    return {"north": [width, height], "south": [width, height],
            "east": [depth, height], "west": [depth, height],
            "up": [width, depth], "down": [width, depth]}[face]


def shrink_uv(old, axis, pixels):
    """Retain the minimum corner of the old slot and both axis directions."""
    uv = list(old)
    lower = min(old[axis], old[axis + 2])
    if old[axis] < old[axis + 2]:
        uv[axis], uv[axis + 2] = lower, lower + pixels
    else:
        uv[axis], uv[axis + 2] = lower + pixels, lower
    assert min(uv[axis], uv[axis + 2]) == lower
    assert max(uv[axis], uv[axis + 2]) <= max(old[axis], old[axis + 2])
    return uv


def candidate_from(source):
    candidate = copy.deepcopy(source)
    elements = {element["name"]: element for element in candidate["elements"]}
    abdomen, pelvis = elements["abdomen"], elements["pelvis"]
    depth = number(dimensions(pelvis)[2] - 0.2)
    center = number((abdomen["from"][2] + abdomen["to"][2]) / 2)
    abdomen["from"][2] = number(center - depth / 2)
    abdomen["to"][2] = number(center + depth / 2)
    for face in CHANGED_FACES:
        axis = 0 if face in ("east", "west") else 1
        abdomen["faces"][face]["uv"] = shrink_uv(abdomen["faces"][face]["uv"], axis, budget(depth))
    candidate["name"] = candidate["name"].replace("v15", "v16")
    candidate["model_identifier"] = candidate["model_identifier"].replace("v15", "v16")
    return candidate


def model_metrics(code, pose, source_path, source, candidate):
    old = {element["name"]: element for element in source["elements"]}
    new = {element["name"]: element for element in candidate["elements"]}
    abdomen, pelvis, chest = new["abdomen"], new["pelvis"], new["chest"]
    before, after = old["abdomen"], new["abdomen"]
    return {"code": code, "pose": pose,
            "source": str(source_path.relative_to(ROOT.parent)),
            "source_sha256": sha256(source_path.read_bytes()),
            "changed_elements": [{"element": "abdomen", "uuid": after["uuid"],
                "changed_fields": ["from[2]", "to[2]"],
                "before": {key: before[key] for key in GEOMETRY_KEYS},
                "after": {key: after[key] for key in GEOMETRY_KEYS},
                "before_dimensions_u": dimensions(before), "after_dimensions_u": dimensions(after),
                "dimension_delta_u": [number(a-b) for a,b in zip(dimensions(after), dimensions(before))],
                "pivot_delta_u": [0.0, 0.0, 0.0]}],
            "geometry_unchanged_elements": [name for name in new if name != "abdomen"],
            "element_count": len(new),
            "chest_dimensions_u": dimensions(chest), "pelvis_dimensions_u": dimensions(pelvis),
            "abdomen_center_z_before_after_u": [number((e["from"][2]+e["to"][2])/2) for e in (before,after)],
            "pelvis_minus_abdomen_depth_u": number(dimensions(pelvis)[2]-dimensions(abdomen)[2]),
            "abdomen_inset_each_side_u": number((dimensions(pelvis)[2]-dimensions(abdomen)[2])/2),
            "chest_abdomen_joint_y_u": [chest["from"][1], abdomen["to"][1]],
            "abdomen_pelvis_joint_y_u": [abdomen["from"][1], pelvis["to"][1]],
            "chest_abdomen_y_gap_u": number(chest["from"][1]-abdomen["to"][1]),
            "abdomen_pelvis_y_gap_u": number(abdomen["from"][1]-pelvis["to"][1]),
            "full_contact_rectangle_xz_u": [dimensions(abdomen)[0],dimensions(abdomen)[2]],
            "description": "Generator measurements; independent verification is recorded separately."}


def ledger_rows(code, source, candidate, old_rows):
    old_elements = {element["name"]: element for element in source["elements"]}
    rows = []
    for index, element in enumerate(candidate["elements"], 1):
        old_element = old_elements[element["name"]]
        for face in FACES:
            old_row = old_rows[(code,element["name"],face)]
            row = copy.deepcopy(old_row)
            row.pop("uv_preserved_from_v14", None)
            actual = face_dimensions(dimensions(element),face)
            previous = face_dimensions(dimensions(old_element),face)
            uv = element["faces"][face]["uv"]
            old_uv = old_element["faces"][face]["uv"]
            pixels = [abs(uv[2]-uv[0]),abs(uv[3]-uv[1])]
            units = [number(actual[i]/pixels[i]) for i in (0,1)]
            density = [number(pixels[i]/actual[i]) for i in (0,1)]
            active_range = [min(uv[0],uv[2]),min(uv[1],uv[3]),max(uv[0],uv[2]),max(uv[1],uv[3])]
            exception = ("face_front_8x8_blank" if element["name"]=="head" and face=="north" else
                         "subunit_dimension" if min(actual)<1 else
                         "integer_frame_resampling" if actual!=pixels else "none")
            row.update({"number": index, "width_u": actual[0], "height_u": actual[1],
                        "width_px": pixels[0], "height_px": pixels[1], "uv": uv,
                        "uv_range": active_range, "source_uv": old_uv,
                        "source_width_u": previous[0], "source_height_u": previous[1],
                        "source_width_px": abs(old_uv[2]-old_uv[0]),
                        "source_height_px": abs(old_uv[3]-old_uv[1]),
                        "px_per_u": density, "u_per_px": units,
                        "cm_per_px": [number(u*6.25) for u in units], "stretch_ratio": units,
                        "scale_change_pct": [number((u-1)*100) for u in units],
                        "anisotropy": number(max(density)/min(density)), "exception": exception,
                        "physical_dimensions_changed": actual!=previous,
                        "belongs_to_changed_element": element["name"]=="abdomen",
                        "uv_preserved_from_v15": uv==old_uv,
                        "slot_anchor_preserved": active_range[:2]==[min(old_uv[0],old_uv[2]),min(old_uv[1],old_uv[3])],
                        "slot_note": "slot retains the v15 reserved allocation; uv_range is the v16 active rectangle"})
            rows.append(row)
    return rows


def write_csv(path, rows):
    headers = ["code","number","element","uuid","face","slot_id","width_u","height_u","width_px","height_px",
               "u0","v0","u1","v1","source_u0","source_v0","source_u1","source_v1",
               "source_width_u","source_height_u","source_width_px","source_height_px",
               "px_per_u_x","px_per_u_y","u_per_px_x","u_per_px_y","cm_per_px_x","cm_per_px_y",
               "scale_change_pct_x","scale_change_pct_y","anisotropy","exception",
               "physical_dimensions_changed","belongs_to_changed_element","uv_preserved_from_v15","slot_anchor_preserved"]
    with path.open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=headers);writer.writeheader()
        for row in rows:
            output={key:row[key] for key in headers if key in row}
            output.update(dict(zip(("u0","v0","u1","v1"),row["uv"])))
            output.update(dict(zip(("source_u0","source_v0","source_u1","source_v1"),row["source_uv"])))
            for key in ("px_per_u","u_per_px","cm_per_px","scale_change_pct"):
                output[key+"_x"],output[key+"_y"]=row[key]
            writer.writerow(output)


def main():
    for directory in ("models","textures"):
        (ROOT/directory).mkdir(parents=True,exist_ok=True)
    old_rows={(row["code"],row["element"],row["face"]):row
              for row in json.loads((BASE/"uv-faces.json").read_text(encoding="utf-8"))}
    sources, outputs, metrics, rows, textures = [], [], [], [], []
    for code in CODES:
        for variant in VARIANTS:
            filename=f"{code}-{variant}-48x96.png"
            data=(BASE/"textures"/filename).read_bytes()
            (ROOT/"textures"/filename).write_bytes(data)
            textures.append({"path": "textures/"+filename,"sha256":sha256(data),
                             "source":"v15/textures/"+filename,"byte_identical_to_v15":True})
        for pose in POSES:
            for variant in VARIANTS:
                source_path=BASE/"models"/f"LifeRP_{code}_{pose}_{variant}_v15.bbmodel"
                source_bytes=source_path.read_bytes()
                source=json.loads(source_bytes)
                candidate=candidate_from(source)
                path=ROOT/"models"/f"LifeRP_{code}_{pose}_{variant}_v16.bbmodel"
                write_json(path,candidate)
                data=path.read_bytes()
                sources.append({"code":code,"pose":pose,"variant":variant,
                    "source":str(source_path.relative_to(ROOT.parent)),"source_commit":SOURCE_COMMIT,
                    "sha256":sha256(source_bytes),"git_blob":git_blob(source_bytes),
                    "url":f"{REPO}/blob/{SOURCE_COMMIT}/{REPO_PREFIX}/v15/models/{source_path.name}"})
                outputs.append({"code":code,"pose":pose,"variant":variant,"path":str(path.relative_to(ROOT)),
                    "sha256":sha256(data),"git_blob":git_blob(data),"active_texture_index":VARIANTS.index(variant),
                    "embedded_textures":list(VARIANTS),"texture_records_identical_to_source":candidate["textures"]==source["textures"]})
                if variant=="plain":
                    metrics.append(model_metrics(code,pose,source_path,source,candidate))
                    if pose=="open":rows.extend(ledger_rows(code,source,candidate,old_rows))
    changed_rows=[row for row in rows if not row["uv_preserved_from_v15"]]
    assert len(outputs)==12 and len(rows)==336 and len(changed_rows)==8
    write_json(ROOT/"source-register.json",sources)
    write_json(ROOT/"geometry-metrics.json",{"edition":"v16","source_commit":SOURCE_COMMIT,
        "models":metrics,"target":"abdomen depth = unchanged pelvis depth minus 0.2u",
        "summary":[{"code":m["code"],"abdomen_before_dimensions_u":m["changed_elements"][0]["before_dimensions_u"],
                    "abdomen_after_dimensions_u":m["changed_elements"][0]["after_dimensions_u"],
                    "pelvis_dimensions_u":m["pelvis_dimensions_u"],"chest_dimensions_u":m["chest_dimensions_u"]}
                   for m in metrics if m["pose"]=="open"]})
    write_json(ROOT/"uv-faces.json",rows);write_csv(ROOT/"uv-faces.csv",rows)
    write_json(ROOT/"uv-changed-faces.json",changed_rows);write_csv(ROOT/"uv-changed-faces.csv",changed_rows)
    generation={"edition":"v16","source_commit":SOURCE_COMMIT,"state":"static design comparison; adoption pending",
        "atlas_px":[48,96],"face_front_uv":[8,8,16,16],"neutral_plain_rgba":[160,160,160,255],
        "variants":list(VARIANTS),"poses":list(POSES),"model_count":len(outputs),"unique_geometry_pose_count":4,
        "outputs":outputs,"textures":textures,"unique_face_count":len(rows),"changed_element_face_count":12,
        "physical_dimensions_changed_face_count":len(changed_rows),"changed_uv_face_count":len(changed_rows),
        "geometry_changed_elements_per_model":["abdomen"],"geometry_changed_fields":["from[2]","to[2]"],
        "metadata_changed_fields":["name","model_identifier"],"uv_changed_faces":list(CHANGED_FACES),
        "all_other_model_content_preserved":True,"all_embedded_texture_records_preserved":True,
        "uv_note":"Shrink only abdomen depth-dependent rectangles from 3px to 2px, anchored at existing slot minima; no atlas repack.",
        "pixels_note":"All external PNG bytes and embedded texture records are copied unchanged. Smaller rectangles sample existing pixels.",
        "lines_note":"Existing one-pixel horizontal line retains its height on lateral faces. Caps retain their original pixels.",
        "checker_note":"Existing per-face checker pixels are retained; cropping can alter parity at UV cuts. Cross-island checker continuity is not claimed.",
        "scope_note":"Current male palms, female chest/breasts, both pelvises, limbs, face 8x8, all other geometry and texture content retained."}
    write_json(ROOT/"model-generation.json",generation)
    print(json.dumps({"models":len(outputs),"copied_textures":len(textures),"uv_faces":len(rows),
                      "changed_uv_faces":len(changed_rows),"source_commit":SOURCE_COMMIT},ensure_ascii=False))


if __name__=="__main__":
    main()
