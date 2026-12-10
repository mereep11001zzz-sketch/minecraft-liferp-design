#!/usr/bin/env python3
"""Independent v14 file audit: exact v13 geometry, texels, layers and seams.

This verifier reads saved artifacts and immutable source Git objects. It does not
import the generator. Its seam samples use the explicit signed UV mapping of
Blockbench cube faces, rather than a world-space replacement texture. It is not
an assertion that Blockbench's GUI or Minecraft was executed.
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
import subprocess

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=HERE, text=True).strip())
SOURCE_COMMIT = "538d232454dfb7b5f6742d596ea104a00684c9c2"
SOURCE = HERE.parent / "v13"
CODES = ("B-M2", "B-F2")
POSES = ("open", "relaxed_down")
MODES = ("plain", "checker", "painted")
FACE_NAMES = ("north", "east", "south", "west", "up", "down")
PRESERVED_PROJECT_FIELDS = ("groups", "outliner", "animations", "visible_box", "variable_placeholders")
EPS = 1e-7

# Box vertex numbers and corner mapping from Blockbench's explicit face-UV
# convention. Corner indices: TL=0, TR=1, BR=2, BL=3.
FACE_VERTICES = {
    "north": (0, 3, 2, 1), "south": (4, 5, 6, 7),
    "west": (0, 4, 7, 3), "east": (1, 2, 6, 5),
    "down": (0, 1, 5, 4), "up": (3, 7, 6, 2),
}
UV_CORNERS = {
    "north": (2, 1, 0, 3), "south": (3, 2, 1, 0),
    "west": (3, 2, 1, 0), "east": (2, 1, 0, 3),
    "down": (3, 2, 1, 0), "up": (0, 3, 2, 1),
}

failures: list[str] = []
checks = 0


def check(condition, description):
    global checks
    checks += 1
    if not condition:
        failures.append(description)


def near(a, b):
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(near(x, y) for x, y in zip(a, b))
    return abs(float(a) - float(b)) <= EPS


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical_hash(data):
    return digest(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def geometry(model):
    return {
        "elements": [{k: v for k, v in e.items() if k != "faces"} for e in model["elements"]],
        **{k: model.get(k) for k in PRESERVED_PROJECT_FIELDS},
    }


def png(data_url):
    assert data_url.startswith("data:image/png;base64,"), "Expected embedded PNG data URL"
    return Image.open(io.BytesIO(base64.b64decode(data_url.split(",", 1)[1]))).convert("RGBA")


def bounds(uv):
    return (min(uv[0], uv[2]), min(uv[1], uv[3]), max(uv[0], uv[2]), max(uv[1], uv[3]))


def face_dimensions(element, face):
    w, h, d = (b - a for a, b in zip(element["from"], element["to"]))
    return [w, h] if face in ("north", "south") else ([d, h] if face in ("east", "west") else [w, d])


def uv_corners(uv):
    u0, v0, u1, v1 = uv
    return ((u0, v0), (u1, v0), (u1, v1), (u0, v1))


def face_vertex_uv(element, face):
    cs = uv_corners(element["faces"][face]["uv"])
    return dict(zip(FACE_VERTICES[face], (cs[i] for i in UV_CORNERS[face])))


def sampled_edge_texel(element, face, edge, t):
    mapping = face_vertex_uv(element, face)
    a, b = (mapping[i] for i in edge)
    u = a[0] + (b[0] - a[0]) * t
    v = a[1] + (b[1] - a[1]) * t
    rect = bounds(element["faces"][face]["uv"])
    # Move just inside this face; never sample an adjoining gutter pixel.
    u += ((rect[0] + rect[2]) / 2 - u) * 1e-6
    v += ((rect[1] + rect[3]) / 2 - v) * 1e-6
    return (math.floor(u), math.floor(v))


def sampled_edge(element, face, edge, t, image):
    return image.getpixel(sampled_edge_texel(element, face, edge, t))


def edge_count(element, face, edge):
    mapping = face_vertex_uv(element, face)
    a, b = (mapping[i] for i in edge)
    return int(round(abs(a[0] - b[0]) + abs(a[1] - b[1])))


def geometric_edges():
    result = {}
    for face, vertices in FACE_VERTICES.items():
        for a, b in zip(vertices, vertices[1:] + vertices[:1]):
            result.setdefault(tuple(sorted((a, b))), []).append(face)
    assert len(result) == 12 and all(len(v) == 2 for v in result.values())
    return result


def write_result(result):
    (HERE / "proof").mkdir(exist_ok=True)
    (HERE / "proof" / "numeric-audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


def main():
    rows = json.loads((HERE / "uv-faces.json").read_text())
    csv_rows = list(csv.DictReader((HERE / "uv-faces.csv").open()))
    layer_manifest = json.loads((HERE / "layers" / "manifest.json").read_text())
    layer_map = {(r["code"],r["layer_name"]):r for r in layer_manifest["entries"]}
    generated = json.loads((HERE / "model-generation.json").read_text())
    generated_map = {(r["code"],r["pose"],r["mode"]):r for r in generated["models"]}
    layout = json.loads((HERE / "uv-layout.json").read_text())
    row_map = {(r["code"], r["element"], r["face"]): r for r in rows}
    csv_map = {(r["code"], r["element"], r["face"]): r for r in csv_rows}
    check(len(rows) == len(row_map) == 336, "336 distinct JSON face records required")
    check(len(csv_rows) == len(csv_map) == 336, "336 distinct CSV face records required")
    check(set(row_map) == set(csv_map), "CSV and JSON face identifiers differ")
    check(len(layer_map) == len(layer_manifest["entries"]) == 12, "Expected 12 distinct external layer originals")
    check(layer_manifest["native_layer_order"] == "bottom_to_top", "Wrong native layer stack convention")
    check(len(generated_map) == len(generated["models"]) == 12, "Expected 12 model-generation records")
    check(generated["source_commit"] == SOURCE_COMMIT, "Model generation source commit mismatch")
    check(layout["source_commit"] == SOURCE_COMMIT, "UV layout source commit mismatch")
    common_size = tuple(layout["atlas"])
    common_mask = Image.open(HERE / "templates" / "common-slot-mask.png").convert("RGBA")
    common_guide = Image.open(HERE / "templates" / "common-slot-guide.png").convert("RGBA")
    common_blank = Image.open(HERE / "templates" / "common-blank.png").convert("RGBA")
    check(common_mask.size == common_guide.size == common_blank.size == common_size, "Shared template atlas dimensions differ")
    expected_common = Image.new("L",common_size,0)
    for slots in layout["common_slots"].values():
        for x,y,w,h in slots["faces"].values():
            for u,v in itertools.product(range(x,x+w),range(y,y+h)):
                check(expected_common.getpixel((u,v)) == 0, f"Shared semantic slots overlap at {u},{v}")
                expected_common.putpixel((u,v),255)
    check(common_mask.getchannel("A").tobytes() == common_guide.getchannel("A").tobytes() == expected_common.tobytes(), "Shared template mask/guide differs from semantic slots")
    check(not any(common_blank.getchannel("A").tobytes()), "Common blank contains painted content")

    sources = {}
    source_results = []
    for code, pose in itertools.product(CODES, POSES):
        path = SOURCE / "models" / f"LifeRP_{code}_{pose}_plain_v13.bbmodel"
        relative = path.relative_to(REPO).as_posix()
        raw = subprocess.check_output(["git", "show", f"{SOURCE_COMMIT}:{relative}"], cwd=REPO)
        check(raw == path.read_bytes(), f"{code}/{pose}: local v13 differs from immutable source")
        source = json.loads(raw)
        sources[(code, pose)] = source
        source_results.append({"code": code, "pose": pose, "path": relative,
                               "sha256": digest(raw), "geometry_sha256": canonical_hash(geometry(source))})

    model_results = []
    models = {}
    texture_images = {}
    texture_results = []
    layer_results = []
    files = list((HERE / "models").glob("*.bbmodel"))
    check(len(files) == 12, f"Expected 12 Blockbench originals, got {len(files)}")
    for code, pose, mode in itertools.product(CODES, POSES, MODES):
        path = HERE / "models" / f"LifeRP_{code}_{pose}_{mode}_v14.bbmodel"
        raw = path.read_bytes()
        model = json.loads(raw)
        source = sources[(code, pose)]
        tag = f"{code}/{pose}/{mode}"
        generation = generated_map[(code,pose,mode)]
        check(generation["sha256"] == digest(raw), f"{tag}: model-generation hash differs")
        check(generation["path"] == path.relative_to(HERE).as_posix(), f"{tag}: generated model path differs")
        check(generation["source_sha256"] == next(r["sha256"] for r in source_results if r["code"] == code and r["pose"] == pose), f"{tag}: source model hash differs")
        models[(code, pose, mode)] = model
        check(geometry(model) == geometry(source), f"{tag}: geometry, pivots, order or preserved project fields changed")
        check(model["meta"].get("model_format") == "free", f"{tag}: not Generic model format")
        check(model["meta"].get("box_uv") is False, f"{tag}: automatic Box UV enabled")
        count = 27 if code == "B-M2" else 29
        check(len(model["elements"]) == count, f"{tag}: cube count changed")
        atlas = (model["resolution"]["width"], model["resolution"]["height"])
        check(atlas == common_size, f"{tag}: model atlas differs from shared layout")
        check(all(isinstance(v, int) and v > 0 for v in atlas), f"{tag}: invalid atlas dimensions")
        check(len(model["textures"]) == 4, f"{tag}: expected plain/checker/painted/seam textures")
        for ti, texture in enumerate(model["textures"]):
            im = png(texture["source"])
            check(im.size == atlas, f"{tag}/{ti}: embedded PNG size differs from model")
            check((texture["width"], texture["height"]) == atlas, f"{tag}/{ti}: declared bitmap size mismatch")
            check((texture["uv_width"], texture["uv_height"]) == atlas, f"{tag}/{ti}: logical UV size mismatch")
            external_path = HERE / "textures" / texture["name"]
            check(external_path.exists(), f"{tag}/{ti}: external PNG missing: {external_path.name}")
            if external_path.exists():
                external = Image.open(external_path).convert("RGBA")
                check(im.size == external.size and im.tobytes() == external.tobytes(), f"{tag}/{ti}: embedded/external pixels differ")
            if pose == "open" and mode == "plain":
                texture_images[(code, ti)] = im
                texture_results.append({"code": code, "texture": ti, "name": texture["name"], "size": list(im.size),
                                        "rgba_sha256": digest(im.tobytes())})
            if ti == 2:
                check(texture.get("layers_enabled") is True, f"{tag}: painted texture layers disabled")
                layers = texture.get("layers", [])
                check(len(layers) == 6, f"{tag}: expected skin/clothes/face base/eyes/brows/mouth layers")
                composite = Image.new("RGBA", atlas, (0, 0, 0, 0))
                for li, layer in enumerate(layers):
                    lname = layer.get("name", str(li))
                    ltag = f"{tag}/layer/{lname}"
                    check(layer.get("type") == "pixel_layer", f"{ltag}: unsupported layer type")
                    check(layer.get("visible") is True, f"{ltag}: required layer hidden")
                    check(layer.get("opacity") == 100 and layer.get("blend_mode") == "default", f"{ltag}: unsupported layer blending")
                    check(layer.get("scale") == [1, 1], f"{ltag}: layer pixels scaled")
                    lim = png(layer["data_url"])
                    check(lim.size == (layer["width"], layer["height"]), f"{ltag}: layer size metadata mismatch")
                    offset = layer["offset"]
                    check(len(offset) == 2 and all(isinstance(x, int) for x in offset), f"{ltag}: layer offset not integer")
                    check(0 <= offset[0] <= atlas[0]-lim.width and 0 <= offset[1] <= atlas[1]-lim.height, f"{ltag}: layer outside atlas")
                    if li >= 2:
                        check(lim.size == (8, 8), f"{ltag}: facial source is not native 8×8")
                        rect = row_map[(code, "head", "north")]["uv_range"]
                        check(offset == rect[:2], f"{ltag}: face layer offset differs from face UV origin")
                    if li >= 3:
                        check(0 in lim.getchannel("A").tobytes(), f"{ltag}: feature layer lacks transparency")
                        border = [lim.getpixel((x,y))[3] for y in range(8) for x in range(8) if x in (0,7) or y in (0,7)]
                        check(not any(border), f"{ltag}: feature reaches the outer skin border")
                    composite.alpha_composite(lim, dest=tuple(offset))
                    if pose == "open" and mode == "plain":
                        original = layer_map[(code,lname)]
                        original_path = HERE / original["path"]
                        original_raw = original_path.read_bytes()
                        original_im = Image.open(io.BytesIO(original_raw)).convert("RGBA")
                        check(original["sha256"] == digest(original_raw), f"{ltag}: external layer manifest hash differs")
                        check(original["size"] == list(lim.size) == list(original_im.size), f"{ltag}: external layer dimensions differ")
                        check(original["offset"] == offset, f"{ltag}: external layer offset differs")
                        check(original_im.tobytes() == lim.tobytes(), f"{ltag}: embedded and external layer pixels differ")
                        layer_results.append({"code": code, "index": li, "name": lname, "size": list(lim.size),
                                              "offset": offset, "rgba_sha256": digest(lim.tobytes()),
                                              "external_path":original["path"], "external_sha256":digest(original_raw)})
                check(composite.tobytes() == im.tobytes(), f"{tag}: native layer composition differs from embedded painted PNG")
            else:
                check(not texture.get("layers_enabled", False), f"{tag}/{ti}: unneeded layered texture")
        for e in model["elements"]:
            check(e.get("box_uv") is False and e.get("autouv") == 0, f"{tag}/{e['name']}: automatic UV enabled")
            check(set(e["faces"]) == set(FACE_NAMES), f"{tag}/{e['name']}: missing or extra face")
            for face, f in e["faces"].items():
                key = (code, e["name"], face)
                uv = f["uv"]
                check(all(isinstance(v, (int,float)) and abs(v-round(v)) < EPS for v in uv), f"{tag}/{key}: fractional UV endpoint")
                r = bounds(uv)
                check(0 <= r[0] < r[2] <= atlas[0] and 0 <= r[1] < r[3] <= atlas[1], f"{tag}/{key}: empty or out-of-bounds face")
                check(f.get("texture") == MODES.index(mode), f"{tag}/{key}: wrong displayed texture")
                check(f.get("rotation", 0) == 0, f"{tag}/{key}: unexpected face UV rotation")
                check(near(uv, row_map[key]["uv"]), f"{tag}/{key}: saved UV differs from ledger")
        model_results.append({"path": path.relative_to(HERE).as_posix(), "sha256": digest(raw),
                              "code": code, "pose": pose, "mode": mode, "cube_count": len(model["elements"]),
                              "geometry_sha256": canonical_hash(geometry(model)), "geometry_identical_to_v13": geometry(model) == geometry(source),
                              "atlas": list(atlas)})

    for code, pose in itertools.product(CODES, POSES):
        variants = []
        for mode in MODES:
            m = copy.deepcopy(models[(code, pose, mode)])
            m.pop("name", None)
            m.pop("model_identifier", None)
            for e in m["elements"]:
                for face in e["faces"].values():
                    face["texture"] = 0
            variants.append(m)
        check(variants[0] == variants[1] == variants[2], f"{code}/{pose}: variants differ beyond name and texture selection")

    uv_results = []
    seams = []
    sampling = []
    cap_seams = []
    collar_seams = []
    template_results = []
    edge_map = geometric_edges()
    for code in CODES:
        model = models[(code, "open", "plain")]
        atlas = (model["resolution"]["width"], model["resolution"]["height"])
        owners = Image.new("I", atlas, -1)
        owner_px = owners.load()
        rectangles = []
        occupied = 0
        interior_samples = 0
        for index, (e, face) in enumerate(itertools.product(model["elements"], FACE_NAMES)):
            key = (code, e["name"], face)
            row = row_map[key]
            uv = e["faces"][face]["uv"]
            r = tuple(int(round(x)) for x in bounds(uv))
            width, height = r[2]-r[0], r[3]-r[1]
            dims = face_dimensions(e, face)
            px_per_u = [width/dims[0], height/dims[1]]
            u_per_px = [dims[0]/width, dims[1]/height]
            check(near(row["width_u"], dims[0]) and near(row["height_u"], dims[1]), f"{key}: physical ledger dimensions wrong")
            check(row["width_px"] == width and row["height_px"] == height, f"{key}: integer budget wrong")
            check(near(row["uv_range"], r), f"{key}: normalized UV range wrong")
            check(near(row["px_per_u"], px_per_u), f"{key}: px/u density wrong")
            check(near(row["u_per_px"], u_per_px), f"{key}: u/px scale wrong")
            check(near(row["stretch_ratio"], u_per_px), f"{key}: stretch convention inconsistent")
            check(near(row["scale_change_pct"], [(value-1)*100 for value in u_per_px]), f"{key}: scale-change percent wrong")
            check(near(row["anisotropy"], max(px_per_u)/min(px_per_u)), f"{key}: anisotropy wrong")
            check(row["uuid"] == e["uuid"], f"{key}: cube UUID ledger mismatch")
            if e["name"] == "head" and face == "north":
                check((width,height) == (8,8), f"{key}: front not exactly 8×8")
                check(bool(row.get("exception")), f"{key}: intentional facial density exception not recorded")
            else:
                budget = [max(1,math.floor(value+.5+EPS)) for value in dims]
                check((width,height) == tuple(budget), f"{key}: integer budget not nearest physical size; potential fit-driven rescale")
            sx,sy,sw,sh = layout["common_slots"][e['name']]["faces"][face]
            check(r[0] == sx and r[1] == sy and width <= sw and height <= sh, f"{key}: assigned face lies outside shared semantic slot")
            cr = csv_map[key]
            for field in ("width_u","height_u","width_px","height_px"):
                check(near(cr[field], row[field]), f"{key}: CSV {field} differs from JSON")
            for field,value in zip(("u0","v0","u1","v1"),uv):
                check(near(cr[field], value), f"{key}: CSV {field} differs from saved UV")
            for prefix,values in (("px_per_u",px_per_u),("u_per_px",u_per_px),("scale_change_pct",row["scale_change_pct"])):
                for axis,value in zip(("x","y"),values):
                    check(near(cr[f"{prefix}_{axis}"],value), f"{key}: CSV {prefix}_{axis} differs")
            check(near(cr["anisotropy"],row["anisotropy"]), f"{key}: CSV anisotropy differs")
            check(cr["uuid"] == row["uuid"] and cr["exception"] == row["exception"], f"{key}: CSV identity/exception differs")
            for x in range(r[0],r[2]):
                for y in range(r[1],r[3]):
                    check(owner_px[x,y] == -1, f"{key}: pixel occupied by another face at {x},{y}")
                    owner_px[x,y] = index
                    occupied += 1
            rectangles.append((key,r))
        min_gap = None
        overlap_pairs = []
        short_gaps = []
        for (ka,a),(kb,b) in itertools.combinations(rectangles,2):
            dx = max(a[0]-b[2], b[0]-a[2], 0)
            dy = max(a[1]-b[3], b[1]-a[3], 0)
            gap = max(dx,dy)
            min_gap = gap if min_gap is None else min(min_gap,gap)
            if min(a[2],b[2]) > max(a[0],b[0]) and min(a[3],b[3]) > max(a[1],b[1]):
                overlap_pairs.append([ka,kb])
            if gap < 1:
                short_gaps.append([ka,kb,gap])
        check(not overlap_pairs, f"{code}: overlapping face rectangles: {overlap_pairs[:3]}")
        check(not short_gaps, f"{code}: face gap below 1px: {short_gaps[:3]}")
        mask = Image.open(HERE / "templates" / f"{code}-face-mask.png").convert("RGBA")
        paintable = Image.open(HERE / "templates" / f"{code}-paintable.png").convert("RGBA")
        guide = Image.open(HERE / "templates" / f"{code}-uv-guide.png").convert("RGBA")
        check(mask.size == paintable.size == guide.size == atlas, f"{code}: template dimensions differ from saved atlas")
        for x,y in itertools.product(range(atlas[0]),range(atlas[1])):
            expected_alpha = 255 if owner_px[x,y] >= 0 else 0
            check(mask.getpixel((x,y))[3] == paintable.getpixel((x,y))[3] == guide.getpixel((x,y))[3] == expected_alpha,
                  f"{code}: paintable template/guide mask differs from saved UV at {x},{y}")
            if expected_alpha:
                check(paintable.getpixel((x,y)) == (255,255,255,255), f"{code}: paintable template contains baked guide color")
            for ti in range(4):
                check(texture_images[(code,ti)].getpixel((x,y))[3] == expected_alpha,
                      f"{code}/texture{ti}: paint crosses a face boundary or leaves a face hole at {x},{y}")
        template_results.append({"code":code,"atlas":list(atlas),"active_face_pixels":occupied,
                                 "template_and_guide_alpha_match_saved_uv":True,"gutter_texture_alpha_zero":True})
        for index,(e,face) in enumerate(itertools.product(model["elements"], FACE_NAMES)):
            u0,v0,u1,v1 = e["faces"][face]["uv"]
            for a,b in itertools.product((1e-6,.25,.5,.75,1-1e-6),repeat=2):
                x,y = math.floor(u0+(u1-u0)*a), math.floor(v0+(v1-v0)*b)
                check(owner_px[x,y] == index, f"{code}/{e['name']}/{face}: nearest sample leaks to another face or gutter")
                interior_samples += 1
        for e in model["elements"]:
            for edge,faces in edge_map.items():
                fa,fb = faces
                n = math.lcm(edge_count(e,fa,edge),edge_count(e,fb,edge))
                if n < 1:
                    continue
                is_side_edge = fa not in ("up","down") and fb not in ("up","down")
                is_face_transition = e["name"] == "head" and "north" in faces
                is_collar_edge = e["name"] == "chest" and "up" in faces and ("north" in faces or "south" in faces)
                seam_im = texture_images[(code,3)]
                checker_im = texture_images[(code,1)]
                paint_im = texture_images[(code,2)]
                pairs = [(sampled_edge(e,fa,edge,(i+.5)/n,seam_im), sampled_edge(e,fb,edge,(i+.5)/n,seam_im)) for i in range(n)]
                seam_mismatch = sum(a != b for a,b in pairs)
                checker_pairs = [(sampled_edge(e,fa,edge,(i+.5)/n,checker_im), sampled_edge(e,fb,edge,(i+.5)/n,checker_im)) for i in range(n)]
                checker_equal = sum(a == b for a,b in checker_pairs)
                paint_pairs = [(sampled_edge(e,fa,edge,(i+.5)/n,paint_im), sampled_edge(e,fb,edge,(i+.5)/n,paint_im)) for i in range(n)]
                paint_mismatch = sum(a != b for a,b in paint_pairs)
                if is_side_edge and not is_face_transition:
                    check(seam_mismatch == 0, f"{code}/{e['name']}/{fa}-{fb}: diagnostic 1px wrap line breaks")
                    check(checker_equal == 0, f"{code}/{e['name']}/{fa}-{fb}: checker side-strip continuation parity wrong")
                if is_side_edge and e['name'] in ('pelvis','arm_R_lower','arm_L_lower','leg_R_thigh','leg_L_thigh'):
                    check(paint_mismatch == 0, f"{code}/{e['name']}/{fa}-{fb}: garment cuff/hem wrap discontinuity")
                if e['name'] == 'head' and 'north' in faces:
                    check(paint_mismatch == 0, f"{code}/head/{fa}-{fb}: facial outer skin border differs from adjoining face")
                if is_collar_edge:
                    check(paint_mismatch == 0, f"{code}/chest/{fa}-{fb}: collar stripe terminates or shifts at upper edge")
                    side_uv = e["faces"]["east"]["uv"]
                    shirt_color = paint_im.getpixel((math.floor((side_uv[0]+side_uv[2])/2),math.floor((side_uv[1]+side_uv[3])/2)))
                    accent_indices = [i for i,(a,b) in enumerate(paint_pairs) if a != shirt_color]
                    check(0 < len(accent_indices) < n, f"{code}/chest/{fa}-{fb}: collar comparison is trivial/unpainted")
                    check(accent_indices == list(range(min(accent_indices),max(accent_indices)+1)) if accent_indices else False,
                          f"{code}/chest/{fa}-{fb}: collar stripe is not contiguous")
                    collar_seams.append({"code":code,"faces":faces,"edge_vertices":list(edge),"samples":n,
                                         "mismatch_count":paint_mismatch,"accent_sample_indices":accent_indices,
                                         "sampled_texels":[{"index":i,
                                            "first":{"face":fa,"atlas_xy":list(sampled_edge_texel(e,fa,edge,(i+.5)/n)),"rgba":list(a)},
                                            "second":{"face":fb,"atlas_xy":list(sampled_edge_texel(e,fb,edge,(i+.5)/n)),"rgba":list(b)}}
                                            for i,(a,b) in enumerate(paint_pairs)],
                                         "method":"Actual corresponding physical chest edge, signed UV and nearest sampling; nontrivial contiguous collar pigment required on both sides."})
                if is_side_edge or is_face_transition:
                    seams.append({"code":code,"element":e['name'],"faces":faces,"edge_vertices":list(edge),"samples":n,
                                  "diagnostic_line_mismatches":seam_mismatch,"checker_adjacent_equal_samples":checker_equal,
                                  "paint_border_mismatches":paint_mismatch,"intentional_front_density_transition":is_face_transition,
                                  "scope":"All four side joins tested; head front 8:6 exempted from checker parity/stripe position matching, never from paint-border checks."})
                if not is_side_edge:
                    cap_seams.append({"code":code,"element":e['name'],"faces":faces,"samples":n,
                                      "checker_adjacent_equal_samples":checker_equal,"paint_border_mismatches":paint_mismatch,
                                      "intentional_front_density_transition":is_face_transition,
                                      "classification":"Collar feature; paint seam equality enforced, checker phase recorded separately." if is_collar_edge else "Net cut; checker phase recorded, not a garment feature or UV bleed test."})
        sampling.append({"code":code,"saved_uv_interior_samples":interior_samples,"method":"Unique integer face occupancy; nearest samples at 25 normalized interior/near-boundary points per face, retaining signed UV."})
        uv_results.append({"code":code,"faces":len(rectangles),"atlas":list(atlas),"occupied_pixels":occupied,
                           "minimum_pairwise_chebyshev_gap_px":min_gap,"overlap_pairs":overlap_pairs,"subpixel_gap_pairs":short_gaps})

    result = {
        "edition":"v14", "source_commit":SOURCE_COMMIT, "checked_at_client_date":"2026-12-11",
        "status":"PASS" if not failures else "FAIL", "checks":checks, "failures":failures,
        "method":"Independent artifact verifier; immutable git geometry; explicit signed UV; exhaustive occupied pixels; native PNG-layer alpha composition; physical-edge texel samples. No generator import.",
        "scope":"Saved-file and exact-UV texture audit; not a Blockbench GUI or Minecraft runtime test.",
        "sources":source_results,"models":model_results,"textures":texture_results,"layers":layer_results,
        "uv":uv_results,"paintable_templates":template_results,"nearest_sampling_isolation":sampling,"side_seams":seams,
        "cap_checker_net_cuts":cap_seams,
        "collar_edge_tests":collar_seams,
        "intentional_exceptions":[
            "Head front 8×8 versus approximately 6×6 head sides has unequal edge subdivision; checker alignment is intentionally not asserted there.",
            "Integer texel rectangles do not imply 1u=1px. All physical dimensions and pivots remain exact v13 values; per-face density/stretch are recorded.",
            "Continuous paint is explicitly checked across chest north/up and south/up collar edges, side garment bands and facial borders. Other cube top/bottom checker phases are recorded as net cuts."
        ],
    }
    write_result(result)
    print(json.dumps({"status":result['status'],"checks":checks,"failure_count":len(failures),"failures":failures[:60],"uv":uv_results},ensure_ascii=False,indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
