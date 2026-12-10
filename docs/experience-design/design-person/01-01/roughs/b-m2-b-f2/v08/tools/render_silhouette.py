"""Render submitted v07 and v08 A/B static cuboid originals. Cuboid vertices and all static poses
come directly from submitted .bbmodel files, with no bevels or visual substitutes.
Use --preview for the first A right-hand and full-body check; identical cached views are reused.
"""
import argparse
import base64
import hashlib
import json
import math
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, default=Path(tempfile.gettempdir())/'liferp-v08-render')
parser.add_argument('--samples', type=int, default=16)
parser.add_argument('--preview', action='store_true')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
OUT = args.output.resolve()
OUT.mkdir(parents=True, exist_ok=True)
UP = Vector((0, 1, 0))
COLORS = {'thumb':'#4579ad','index':'#208e89','middle':'#c08a24','ring':'#8b5da6','little':'#c45b5b'}


def rotation(values):
    x, y, z = map(math.radians, values)
    rx = Matrix(((1,0,0),(0,math.cos(x),-math.sin(x)),(0,math.sin(x),math.cos(x))))
    ry = Matrix(((math.cos(y),0,math.sin(y)),(0,1,0),(-math.sin(y),0,math.cos(y))))
    rz = Matrix(((math.cos(z),-math.sin(z),0),(math.sin(z),math.cos(z),0),(0,0,1)))
    return rz @ ry @ rx


def vertices(e):
    a,b,c = e['from']; d,f,g = e['to']
    origin = Vector(e['origin'])
    rot = rotation(e.get('rotation',[0,0,0]))
    return [origin+rot@(Vector(p)-origin) for p in
            [(a,b,c),(d,b,c),(d,f,c),(a,f,c),(a,b,g),(d,b,g),(d,f,g),(a,f,g)]]


def bounds(row, names=None):
    points = [v for e in row['data']['elements'] if names is None or e['name'] in names for v in vertices(e)]
    return [[min(v[i] for v in points) for i in range(3)], [max(v[i] for v in points) for i in range(3)]]


def basis(direction):
    normal = Vector(direction).normalized()
    right = UP.cross(normal).normalized()
    up = normal.cross(right).normalized()
    return right,up,normal


def aim(obj,target):
    right,up,normal = basis(obj.location-Vector(target))
    obj.rotation_euler = Matrix((right,up,normal)).transposed().to_euler()


def srgb(v):
    return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4


def make_material(name,rgb):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    bsdf = material.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*[srgb(c) for c in rgb],1)
    bsdf.inputs['Roughness'].default_value = 1
    bsdf.inputs['Specular IOR Level'].default_value = 0
    return material


def scene_for(row):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 3
    scene.render.threads_mode = 'FIXED'; scene.render.threads = 8
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'Standard'; scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0; scene.view_settings.gamma = 1
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (1,1,1,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value = .25
    source = row['data']['textures'][0]['source']
    assert source.startswith('data:image/png;base64,')
    texture = OUT/'_constant_texture.png'
    texture.write_bytes(base64.b64decode(source.split(',',1)[1]))
    image = bpy.data.images.load(str(texture),check_existing=False)
    rgb = list(image.pixels[:3]); bpy.data.images.remove(image)
    plain = make_material('Submitted uniform material',rgb)
    identities = {name:make_material('Identity only '+name,[int(color[i:i+2],16)/255 for i in (1,3,5)]) for name,color in COLORS.items()}
    faces = ((0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2))
    objects = {}
    for e in row['data']['elements']:
        assert e.get('type','cube') == 'cube'
        mesh = bpy.data.meshes.new(e['name'])
        mesh.from_pydata(vertices(e),[],faces); mesh.update()
        obj = bpy.data.objects.new(e['name'],mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(plain)
        for face in mesh.polygons: face.use_smooth = False
        objects[e['name']] = obj
    lights = [('Key',(-35,58,-45),22000,30),('Fill',(45,26,-15),1800,32),('Rim',(10,45,42),6500,28)]
    for name,location,power,size in lights:
        ld = bpy.data.lights.new(name,'AREA'); ld.energy=power; ld.shape='DISK'; ld.size=size
        ob = bpy.data.objects.new(name,ld); bpy.context.collection.objects.link(ob)
        ob.location=location; aim(ob,(0,15,0))
    cd=bpy.data.cameras.new('Common orthographic inspection camera')
    cd.type='ORTHO'; cd.clip_start=.01; cd.clip_end=1000
    camera=bpy.data.objects.new('Camera',cd); bpy.context.collection.objects.link(camera); scene.camera=camera
    return scene,camera,objects,rgb,plain,identities


manifest_path = OUT/'manifest.json'
previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else {'models': []}
old_rows = {(r['code'], r['variant']): r for r in previous['models']}
manifest = {
    'edition': 'v08 pre-adoption silhouette comparison: v07, A hands, B A plus knee +0.5u',
    'source_commit': '1aade4550ca83f81d56c8ecdaf8acc9f3c0bff47',
    'coordinate_system': {'up': '+Y', 'front': '-Z', 'body_right': '+X', 'euler_order': 'Rz @ Ry @ Rx'},
    'geometry': 'Exact saved cuboid world vertices. No remeshing, bevels, joint additions, or pose substitutions.',
    'material': 'Uniform material from the embedded source texture; no semantic recolouring in comparison views.',
    'hand_scale': {'vertical_span_u': 6.5, 'image_width': 800, 'image_height': 700, 'pixels_per_u': 700/6.5},
    'full_scale': {'vertical_span_u': 33.5, 'image_width': 800, 'image_height': 1100, 'pixels_per_u': 1100/33.5},
    'knee_scale': {'vertical_span_u': 8.5, 'image_width': 1000, 'image_height': 750, 'pixels_per_u': 750/8.5},
    'renderer': {'application': 'Blender', 'version': bpy.app.version_string, 'engine': 'Cycles CPU', 'samples': args.samples},
    'floor_reference': 'Y=0u. Composition may draw the common reference line at floor_line_y_px; it is not model geometry.',
    'pose_notes': {'all_full_body_views': 'Submitted relaxed_down models, same v07 rigid arm pose and identical cameras across v07/A/B and sexes.',
                   'open_hands': 'Submitted open models in T pose; v07 and A. B hand dictionaries are identical to A and independently checked.',
                   'natural_hands': 'Submitted relaxed_down models; front is body front, oblique exposes inward-curling fingers.',
                   'B': 'Only thigh lower Y, shin upper Y, and shin knee pivot Y are +0.5u from A.'},
    'models': [],
}

for code in ('B-M2', 'B-F2'):
    source_open = json.loads((ROOT/'v07/models'/f'LifeRP_{code}_open_v07.bbmodel').read_text())
    source_es = {e['name']: e for e in source_open['elements']}
    for variant in ('v07_open', 'v07_relaxed_down', 'A_open', 'A_relaxed_down', 'B_open', 'B_relaxed_down'):
        if args.preview and variant not in ('A_open', 'A_relaxed_down'):
            continue
        candidate, pose = variant.split('_', 1)
        path = (ROOT/'v07/models'/f'LifeRP_{code}_{pose}_v07.bbmodel') if candidate == 'v07' else (ROOT/'v08/models'/f'LifeRP_{code}_{variant}_v08.bbmodel')
        raw = path.read_bytes()
        data = json.loads(raw)
        assert not data.get('groups')
        assert all(isinstance(x, str) for x in data['outliner'])
        row = {'code': code, 'variant': variant, 'candidate': candidate, 'pose': pose,
               'model': str(path.relative_to(ROOT)), 'sha256': hashlib.sha256(raw).hexdigest(),
               'data': data, 'views': {}}
        cached = old_rows.get((code, variant), {})
        scene, camera, objects, rgb, plain, identities = scene_for(row)

        def render(key, direction, center, span, width, height, names):
            file = f'{code}_{variant}_{key}.png'
            old = cached.get('views', {}).get(key, {})
            expected = {'image': file, 'width': width, 'height': height, 'span': span,
                        'direction': list(direction), 'center': list(center), 'selected_names': names,
                        'source_sha256': row['sha256'], 'samples': args.samples}
            if (OUT/file).exists() and all(old.get(k) == v for k, v in expected.items()) and hashlib.sha256((OUT/file).read_bytes()).hexdigest() == old.get('image_sha256'):
                row['views'][key] = old
                print('VIEW_REUSED', code, variant, key, flush=True)
                return
            for name, obj in objects.items():
                obj.hide_render = name not in names
            right, up, normal = basis(direction)
            scene.render.resolution_x = width
            scene.render.resolution_y = height
            camera.data.ortho_scale = span*max(width/height, 1)
            camera.location = Vector(center) + normal*100
            aim(camera, center)
            scene.render.filepath = str(OUT/file)
            bpy.ops.render.render(write_still=True)
            floor_y = height/2 - (Vector((0, 0, 0))-Vector(center)).dot(up)*height/span
            row['views'][key] = {**expected, 'right': list(right), 'up': list(up),
                                 'floor_line_y_px': floor_y,
                                 'geometry_transform': 'identity; exact submitted model',
                                 'material_mode': 'submitted_uniform',
                                 'image_sha256': hashlib.sha256((OUT/file).read_bytes()).hexdigest()}
            print('VIEW_COMPLETE', code, variant, key, flush=True)

        if candidate != 'B':
            for side, sign in [('R', 1), ('L', -1)]:
                if args.preview and side == 'L':
                    continue
                wrist = Vector(source_es[f'hand_{side}_palm']['origin'])
                center = wrist + Vector((sign*1.0, .25, 0))
                oblique = (sign*.65, .18, -1)
                if pose == 'relaxed_down':
                    pivot = Vector(source_es[f'arm_{side}_upper']['origin'])
                    q = rotation((0, 0, -80*sign)) @ rotation((-90, 0, 0))
                    center = pivot + q @ (wrist+Vector((sign*1.0, 0, 0))-pivot)
                    oblique = (-sign*1.25, .12, -1)
                selected = [n for n in objects if n.startswith(f'hand_{side}_')] + [f'arm_{side}_lower']
                render(f'hand_{side}_front', (0, 0, -1), center, 6.5, 800, 700, selected)
                render(f'hand_{side}_oblique', oblique, center, 6.5, 800, 700, selected)
        if pose == 'relaxed_down':
            render('full_front', (0, 0, -1), (0, 14.8, 0), 33.5, 800, 1100, list(objects))
            render('full_oblique', (.65, .12, -1), (0, 14.8, 0), 33.5, 800, 1100, list(objects))
            if not args.preview:
                selected = [n for n in objects if n.startswith('leg_')]
                render('knees_front', (0, 0, -1), (0, 5.8, 0), 8.5, 1000, 750, selected)
                render('knees_oblique', (.65, .12, -1), (0, 5.8, 0), 8.5, 1000, 750, selected)
        manifest['models'].append({k: v for k, v in row.items() if k != 'data'})
        if args.preview:
            merged = {(r['code'], r['variant']): r for r in previous['models']}
            merged.update({(r['code'], r['variant']): r for r in manifest['models']})
            saved = {**manifest, 'models': list(merged.values())}
        else:
            saved = manifest
        manifest_path.write_text(json.dumps(saved, ensure_ascii=False, indent=2)+'\n')
        print('MODEL_COMPLETE', code, variant, flush=True)

print('RENDER_FINISHED', str(OUT), flush=True)


