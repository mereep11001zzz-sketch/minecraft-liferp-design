#!/usr/bin/env python3
"""Build female forearm cross-section candidates directly from saved v16 files.

The unchanged male v16 models supply width/depth ratios and remain references.
Only female lower-arm X/Z endpoints, eight depth UV rectangles, and their 24
newly active texels per atlas change. All existing texture pixels are retained.
"""
from __future__ import annotations

import base64
import copy
import csv
from fractions import Fraction
import hashlib
import io
import json
import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / "v16"
SOURCE_COMMIT = "b42f7be1ed75e7387c18abb28658470c83c97e14"
REPO = "https://github.com/mereep11001zzz-sketch/minecraft-liferp-design"
REPO_PREFIX = "docs/experience-design/design-person/01-01/roughs/b-m2-b-f2"
CODES = ("B-M2", "B-F2")
POSES = ("open", "relaxed_down")
VARIANTS = ("plain", "checker", "lines")
FACES = ("north", "east", "south", "west", "up", "down")
DEPTH_FACES = ("east", "west", "up", "down")
TARGET_NAMES = ("arm_R_lower", "arm_L_lower")
GEOMETRY_KEYS = ("from", "to", "origin", "rotation")
CHECK_LIGHT, CHECK_DARK = (224, 224, 224, 255), (80, 80, 80, 255)


def number(value):
    return round(float(value), 12)


def fraction(value):
    return Fraction(str(value))


def dimension_fraction(element, axis):
    return fraction(element["to"][axis]) - fraction(element["from"][axis])


def dimensions(element):
    return [number(dimension_fraction(element, axis)) for axis in (0, 1, 2)]


def centers(element):
    return [number((fraction(element["to"][axis]) + fraction(element["from"][axis])) / 2)
            for axis in (0, 1, 2)]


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
    width, length, depth = size
    return {"north": [width, length], "south": [width, length],
            "east": [depth, length], "west": [depth, length],
            "up": [width, depth], "down": [width, depth]}[face]


def uv_bounds(uv):
    return [min(uv[0],uv[2]), min(uv[1],uv[3]), max(uv[0],uv[2]), max(uv[1],uv[3])]


def expand_uv(old, axis, pixels):
    """Preserve existing minimum-corner placement and both UV directions."""
    uv=list(old); lower=min(old[axis],old[axis+2])
    if old[axis]<old[axis+2]:
        uv[axis],uv[axis+2]=lower,lower+pixels
    else:
        uv[axis],uv[axis+2]=lower+pixels,lower
    return uv


def get_ratios(male):
    elements={e["name"]:e for e in male["elements"]}
    out={}
    for side in ("R","L"):
        upper,lower=elements[f"arm_{side}_upper"],elements[f"arm_{side}_lower"]
        out[side]={axis:dimension_fraction(lower,axis)/dimension_fraction(upper,axis) for axis in (0,2)}
    return out


def change_geometry(source, ratios):
    candidate=copy.deepcopy(source)
    elements={e["name"]:e for e in candidate["elements"]}
    for side in ("R","L"):
        upper,lower=elements[f"arm_{side}_upper"],elements[f"arm_{side}_lower"]
        for axis in (0,2):
            center=(fraction(lower["from"][axis])+fraction(lower["to"][axis]))/2
            size=dimension_fraction(upper,axis)*ratios[side][axis]
            lower["from"][axis]=number(center-size/2)
            lower["to"][axis]=number(center+size/2)
        for face in DEPTH_FACES:
            axis=0 if face in ("east","west") else 1
            lower["faces"][face]["uv"]=expand_uv(lower["faces"][face]["uv"],axis,budget(dimensions(lower)[2]))
    candidate["name"]=candidate["name"].replace("v16","v17")
    candidate["model_identifier"]=candidate["model_identifier"].replace("v16","v17")
    return candidate


def make_textures(before, after):
    old={e["name"]:e for e in before["elements"]}
    new={e["name"]:e for e in after["elements"]}
    result, records={},[]
    for variant in VARIANTS:
        filename=f"B-F2-{variant}-48x96.png"
        old_bytes=(BASE/"textures"/filename).read_bytes()
        previous=Image.open(io.BytesIO(old_bytes)).convert("RGBA")
        image=previous.copy(); changed=[]
        for name in TARGET_NAMES:
            for face in DEPTH_FACES:
                a=uv_bounds(old[name]["faces"][face]["uv"])
                b=uv_bounds(new[name]["faces"][face]["uv"])
                for y in range(b[1],b[3]):
                    for x in range(b[0],b[2]):
                        if a[0]<=x<a[2] and a[1]<=y<a[3]:
                            continue
                        assert previous.getpixel((x,y))==(0,0,0,0)
                        neighbor=(min(max(x,a[0]),a[2]-1),min(max(y,a[1]),a[3]-1))
                        adjacent=previous.getpixel(neighbor)
                        if variant=="plain":
                            color=(160,160,160,255)
                        elif variant=="lines":
                            color=adjacent if face in ("east","west") else (216,216,216,255)
                        else:
                            assert adjacent in (CHECK_LIGHT,CHECK_DARK)
                            color=CHECK_DARK if adjacent==CHECK_LIGHT else CHECK_LIGHT
                        image.putpixel((x,y),color)
                        changed.append({"element":name,"face":face,"xy":[x,y],"before":[0,0,0,0],
                                        "after":list(color),"continued_from_xy":list(neighbor)})
        assert len(changed)==24
        assert len({tuple(p["xy"]) for p in changed})==24
        stream=io.BytesIO();image.save(stream,format="PNG",optimize=True);data=stream.getvalue()
        (ROOT/"textures"/filename).write_bytes(data);result[variant]=data
        records.append({"path":"textures/"+filename,"source":"v16/textures/"+filename,
                        "source_sha256":sha256(old_bytes),"sha256":sha256(data),"size_px":list(image.size),
                        "changed_pixel_count":24,"changed_pixels":changed,
                        "all_previously_active_pixels_preserved":True,
                        "all_pixels_outside_new_uv_texels_preserved":True})
    return result,records


def ledger_rows(code, source, candidate, old_rows):
    old_elements={element["name"]:element for element in source["elements"]}
    rows=[]
    for index,element in enumerate(candidate["elements"],1):
        old_element=old_elements[element["name"]]
        for face in FACES:
            old_row=old_rows[(code,element["name"],face)]
            row=copy.deepcopy(old_row)
            row.pop("uv_preserved_from_v15",None)
            actual=face_dimensions(dimensions(element),face)
            previous=face_dimensions(dimensions(old_element),face)
            uv=element["faces"][face]["uv"];old_uv=old_element["faces"][face]["uv"]
            pixels=[abs(uv[2]-uv[0]),abs(uv[3]-uv[1])]
            units=[number(actual[i]/pixels[i]) for i in (0,1)]
            density=[number(pixels[i]/actual[i]) for i in (0,1)]
            exception=("face_front_8x8_blank" if element["name"]=="head" and face=="north" else
                       "subunit_dimension" if min(actual)<1 else
                       "integer_frame_resampling" if actual!=pixels else "none")
            row.update({"number":index,"width_u":actual[0],"height_u":actual[1],
                "width_px":pixels[0],"height_px":pixels[1],"uv":uv,"uv_range":uv_bounds(uv),
                "source_uv":old_uv,"source_width_u":previous[0],"source_height_u":previous[1],
                "source_width_px":abs(old_uv[2]-old_uv[0]),"source_height_px":abs(old_uv[3]-old_uv[1]),
                "px_per_u":density,"u_per_px":units,"cm_per_px":[number(u*6.25) for u in units],
                "stretch_ratio":units,"scale_change_pct":[number((u-1)*100) for u in units],
                "anisotropy":number(max(density)/min(density)),"exception":exception,
                "physical_dimensions_changed":actual!=previous,
                "belongs_to_changed_element":code=="B-F2" and element["name"] in TARGET_NAMES,
                "uv_preserved_from_v16":uv==old_uv,
                "slot_anchor_preserved":uv_bounds(uv)[:2]==uv_bounds(old_uv)[:2],
                "slot_note":"slot retains the v16 reserved allocation; uv_range is the current active rectangle",
                "model_role":"unchanged_male_v16_reference" if code=="B-M2" else "female_v17_candidate"})
            rows.append(row)
    return rows


def write_csv(path, rows):
    headers=["code","number","element","uuid","face","slot_id","width_u","height_u","width_px","height_px",
             "u0","v0","u1","v1","source_u0","source_v0","source_u1","source_v1",
             "source_width_u","source_height_u","source_width_px","source_height_px",
             "px_per_u_x","px_per_u_y","u_per_px_x","u_per_px_y","cm_per_px_x","cm_per_px_y",
             "scale_change_pct_x","scale_change_pct_y","anisotropy","exception",
             "physical_dimensions_changed","belongs_to_changed_element","uv_preserved_from_v16",
             "slot_anchor_preserved","model_role"]
    with path.open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=headers);writer.writeheader()
        for row in rows:
            output={key:row[key] for key in headers if key in row}
            output.update(dict(zip(("u0","v0","u1","v1"),row["uv"])))
            output.update(dict(zip(("source_u0","source_v0","source_u1","source_v1"),row["source_uv"])))
            for key in ("px_per_u","u_per_px","cm_per_px","scale_change_pct"):
                output[key+"_x"],output[key+"_y"]=row[key]
            writer.writerow(output)


def geometry_metrics(pose, source, candidate, male, ratios):
    old={e["name"]:e for e in source["elements"]}
    new={e["name"]:e for e in candidate["elements"]}
    reference={e["name"]:e for e in male["elements"]}
    changed=[]
    for side in ("R","L"):
        name=f"arm_{side}_lower";upper=new[f"arm_{side}_upper"]
        before,after=old[name],new[name]
        target=[dimension_fraction(upper,i)*ratios[side][i] for i in (0,2)]
        actual=dimensions(after)
        changed.append({"element":name,"uuid":after["uuid"],
            "changed_fields":["from[0]","to[0]","from[2]","to[2]"],
            "before":{k:before[k] for k in GEOMETRY_KEYS},"after":{k:after[k] for k in GEOMETRY_KEYS},
            "before_dimensions_u":dimensions(before),"after_dimensions_u":actual,
            "dimension_delta_u":[number(a-b) for a,b in zip(actual,dimensions(before))],
            "center_before_u":centers(before),"center_after_u":centers(after),
            "pivot_delta_u":[0.0,0.0,0.0],"female_upper_dimensions_u":dimensions(upper),
            "male_upper_dimensions_u":dimensions(reference[f"arm_{side}_upper"]),
            "male_lower_dimensions_u":dimensions(reference[name]),
            "male_width_ratio_exact":str(ratios[side][0]),"male_depth_ratio_exact":str(ratios[side][2]),
            "target_width_exact_u":str(target[0]),"target_depth_exact_u":str(target[1]),
            "actual_width_error_u":float(dimension_fraction(after,0)-target[0]),
            "actual_depth_error_u":float(dimension_fraction(after,2)-target[1]),
            "actual_width_ratio":number(dimension_fraction(after,0)/dimension_fraction(upper,0)),
            "actual_depth_ratio":number(dimension_fraction(after,2)/dimension_fraction(upper,2)),
            "palm_root_width_depth_u":[dimensions(new[f"hand_{side}_palm"])[i] for i in (1,2)],
            "wrist_step_each_side_width_depth_u":[number((actual[i]-dimensions(new[f"hand_{side}_palm"])[j])/2)
                                                    for i,j in ((0,1),(2,2))]})
    return {"code":"B-F2","pose":pose,"changed_elements":changed,
            "geometry_unchanged_elements":[name for name in new if name not in TARGET_NAMES],
            "element_count":len(new),"description":"Generator measurements; independent verification is recorded separately."}


def main():
    for directory in ("models","textures"):
        (ROOT/directory).mkdir(parents=True,exist_ok=True)
    old_rows={(r["code"],r["element"],r["face"]):r for r in json.loads((BASE/"uv-faces.json").read_text(encoding="utf-8"))}
    sources, source_models={},{}
    source_records=[]
    for code in CODES:
        for pose in POSES:
            for variant in VARIANTS:
                source_path=BASE/"models"/f"LifeRP_{code}_{pose}_{variant}_v16.bbmodel"
                data=source_path.read_bytes();source_models[(code,pose,variant)]=json.loads(data)
                sources[(code,pose,variant)]=source_path
                source_records.append({"code":code,"pose":pose,"variant":variant,
                    "role":"male_reference" if code=="B-M2" else "female_source",
                    "source":str(source_path.relative_to(ROOT.parent)),"source_commit":SOURCE_COMMIT,
                    "sha256":sha256(data),"git_blob":git_blob(data),
                    "url":f"{REPO}/blob/{SOURCE_COMMIT}/{REPO_PREFIX}/v16/models/{source_path.name}"})
    male_open=source_models[("B-M2","open","plain")]
    female_open=source_models[("B-F2","open","plain")]
    ratios=get_ratios(male_open)
    candidate_open=change_geometry(female_open,ratios)
    texture_bytes,texture_records=make_textures(female_open,candidate_open)
    outputs,metrics=[],[]
    rows=ledger_rows("B-M2",male_open,male_open,old_rows)
    rows.extend(ledger_rows("B-F2",female_open,candidate_open,old_rows))
    for pose in POSES:
        male=source_models[("B-M2",pose,"plain")]
        pose_ratios=get_ratios(male)
        assert pose_ratios==ratios
        for variant in VARIANTS:
            source=source_models[("B-F2",pose,variant)]
            candidate=change_geometry(source,pose_ratios)
            for index,name in enumerate(VARIANTS):
                candidate["textures"][index]["source"]="data:image/png;base64,"+base64.b64encode(texture_bytes[name]).decode("ascii")
            path=ROOT/"models"/f"LifeRP_B-F2_{pose}_{variant}_v17.bbmodel"
            write_json(path,candidate);data=path.read_bytes()
            outputs.append({"code":"B-F2","pose":pose,"variant":variant,"path":str(path.relative_to(ROOT)),
                "source":str(sources[("B-F2",pose,variant)].relative_to(ROOT.parent)),
                "sha256":sha256(data),"git_blob":git_blob(data),"active_texture_index":VARIANTS.index(variant),
                "embedded_textures":list(VARIANTS),"texture_metadata_preserved":True})
            if variant=="plain":metrics.append(geometry_metrics(pose,source,candidate,male,ratios))
    changed=[row for row in rows if not row["uv_preserved_from_v16"]]
    physical=[row for row in rows if row["physical_dimensions_changed"]]
    assert len(outputs)==6 and len(rows)==336 and len(changed)==8 and len(physical)==12
    write_json(ROOT/"source-register.json",source_records)
    write_json(ROOT/"geometry-metrics.json",{"edition":"v17","source_commit":SOURCE_COMMIT,
        "dimension_order":["local_x_width","local_y_length","local_z_depth"],
        "precision":{"endpoint_decimal_places":12,"ratio_method":"exact Fraction from decimal source coordinates",
                     "width_ratio_exact":"20/21","depth_ratio_exact":"19/21",
                     "female_width_exact_u":"40/21","female_depth_exact_u":"38/21",
                     "saved_width_u":1.904761904762,"saved_depth_u":1.809523809524},
        "models":metrics,
        "summary":{"female_upper_dimensions_u":[2.0,4.3,2.0],
                   "female_lower_before_dimensions_u":[1.55,4.0,1.45],
                   "female_lower_after_dimensions_u":[1.904761904762,4.0,1.809523809524],
                   "male_upper_dimensions_u":[2.1,4.55,2.1],"male_lower_dimensions_u":[2.0,4.25,1.9],
                   "female_palm_root_width_depth_u":[1.55,1.45],
                   "wrist_step_each_side_width_depth_u":[0.177380952381,0.179761904762]},
        "scope":"Female forearm cross-section only; male v16 is an unchanged reference."})
    for stem,table in (("uv-faces",rows),("uv-changed-faces",changed),("uv-physical-changed-faces",physical)):
        write_json(ROOT/(stem+".json"),table);write_csv(ROOT/(stem+".csv"),table)
    generation={"edition":"v17","source_commit":SOURCE_COMMIT,"state":"static design comparison; adoption pending",
        "atlas_px":[48,96],"face_front_uv":[8,8,16,16],"neutral_plain_rgba":[160,160,160,255],
        "variants":list(VARIANTS),"poses":list(POSES),"model_count":6,"unique_geometry_pose_count":2,
        "male_reference_model_count":6,"male_reference_edition":"v16","male_files_written":0,
        "outputs":outputs,"textures":texture_records,
        "unique_face_count":336,"female_candidate_face_count":174,"male_reference_face_count":162,
        "changed_element_face_count":12,"physical_dimensions_changed_face_count":12,"changed_uv_face_count":8,
        "geometry_changed_elements_per_model":list(TARGET_NAMES),
        "geometry_changed_fields":["from[0]","to[0]","from[2]","to[2]"],
        "metadata_changed_fields":["name","model_identifier"],
        "texture_record_changed_fields":["source"],"uv_changed_faces_per_forearm":list(DEPTH_FACES),
        "all_other_model_content_preserved":True,"all_previously_active_texture_pixels_preserved":True,
        "all_pixels_outside_new_uv_texels_preserved":True,
        "newly_active_pixels_per_texture":24,"endpoint_decimal_places":12,
        "uv_note":"Only female forearm E/W/up/down rectangles expand from 1px to 2px depth inside existing reserved slots; no repack.",
        "pixels_note":"Only 24 transparent texels per female atlas become active. Every pixel outside those newly active coordinates remains unchanged.",
        "lines_note":"Extend the old horizontal one-pixel stripe on side faces. New cap pixels remain neutral.",
        "checker_note":"New texels alternate the adjacent existing texel. Cross-island checker continuity is not claimed.",
        "scope_note":"Both upper arms, forearm axial lengths and elbow/wrist end-face centers, pivots/rotations, palms/fingers, torso/chest/legs/head8x8 and all male assets are retained."}
    write_json(ROOT/"model-generation.json",generation)
    print(json.dumps({"female_models":6,"female_textures":3,"male_files_written":0,"uv_faces":336,
                      "uv_changed_faces":8,"physical_changed_faces":12,"new_pixels_per_texture":24,
                      "source_commit":SOURCE_COMMIT},ensure_ascii=False))


if __name__=="__main__":
    main()
