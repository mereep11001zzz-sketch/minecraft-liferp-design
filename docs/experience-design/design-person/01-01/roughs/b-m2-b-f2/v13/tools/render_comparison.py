"""Render exact v12/v13 cuboids and explicit per-face UVs for review.

Run with Blender: blender -b --python tools/render_comparison.py -- --output DIR
The model PNG texture is sampled with nearest filtering; checker marks are not
procedural geometry, painted overlays, or world-space texture coordinates.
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
EDITION = ROOT / 'v13'
parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, default=Path(tempfile.gettempdir())/'liferp-v13-render')
parser.add_argument('--samples', type=int, default=12)
parser.add_argument('--code', choices=('B-M2', 'B-F2'))
parser.add_argument('--variant', choices=('v12_plain', 'v13_plain', 'v13_checker'))
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
OUT = args.output.resolve()
OUT.mkdir(parents=True, exist_ok=True)
UP = Vector((0, 1, 0))
FACES = {
    'north': (0, 3, 2, 1), 'south': (4, 5, 6, 7),
    'west': (0, 4, 7, 3), 'east': (1, 2, 6, 5),
    'down': (0, 1, 5, 4), 'up': (3, 7, 6, 2),
}
# UV corner assignment follows the Blockbench cube renderer / THREE.BoxGeometry.
# 0=top-left, 1=top-right, 2=bottom-right, 3=bottom-left.
UV_CORNERS = {
    'north': (2, 1, 0, 3), 'south': (3, 2, 1, 0),
    'west': (3, 2, 1, 0), 'east': (2, 1, 0, 3),
    'down': (3, 2, 1, 0), 'up': (0, 3, 2, 1),
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rotation(values):
    x, y, z = map(math.radians, values)
    rx = Matrix(((1,0,0),(0,math.cos(x),-math.sin(x)),(0,math.sin(x),math.cos(x))))
    ry = Matrix(((math.cos(y),0,math.sin(y)),(0,1,0),(-math.sin(y),0,math.cos(y))))
    rz = Matrix(((math.cos(z),-math.sin(z),0),(math.sin(z),math.cos(z),0),(0,0,1)))
    return rz @ ry @ rx


def vertices(e):
    a,b,c = e['from']; d,f,g = e['to']
    origin = Vector(e['origin'])
    rot = rotation(e.get('rotation', [0,0,0]))
    return [origin+rot@(Vector(p)-origin) for p in
            [(a,b,c),(d,b,c),(d,f,c),(a,f,c),(a,b,g),(d,b,g),(d,f,g),(a,f,g)]]


def basis(direction):
    normal = Vector(direction).normalized()
    right = UP.cross(normal).normalized()
    up = normal.cross(right).normalized()
    return right, up, normal


def aim(obj, target):
    right, up, normal = basis(obj.location-Vector(target))
    obj.rotation_euler = Matrix((right,up,normal)).transposed().to_euler()


def scene_for(row):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = args.samples
    scene.cycles.seed = 0
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 3
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 8
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (1,1,1,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value = .25
    data = row['data']
    materials = []
    for i, texture in enumerate(data['textures']):
        source = texture['source']
        assert source.startswith('data:image/png;base64,')
        file = OUT/f"_texture_{row['code']}_{row['variant']}_{i}.png"
        file.write_bytes(base64.b64decode(source.split(',',1)[1]))
        image = bpy.data.images.load(str(file), check_existing=False)
        image.colorspace_settings.name = 'sRGB'
        material = bpy.data.materials.new(f'Submitted texture {i}')
        material.use_nodes = True
        nodes = material.node_tree.nodes
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = image
        tex.interpolation = 'Closest'
        tex.extension = 'EXTEND'
        bsdf = nodes['Principled BSDF']
        bsdf.inputs['Roughness'].default_value = 1
        bsdf.inputs['Specular IOR Level'].default_value = 0
        material.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        materials.append(material)
    objects = {}
    for e in data['elements']:
        assert e.get('type','cube') == 'cube'
        assert not e.get('box_uv', False)
        assert e.get('inflate',0) == 0 and e.get('stretch',[1,1,1]) == [1,1,1]
        mesh = bpy.data.meshes.new(e['name'])
        mesh.from_pydata(vertices(e), [], list(FACES.values()))
        mesh.update()
        obj = bpy.data.objects.new(e['name'], mesh)
        bpy.context.collection.objects.link(obj)
        for material in materials:
            mesh.materials.append(material)
        uv = mesh.uv_layers.new(name='Exact submitted per-face UV')
        for poly, (name, v_indices) in zip(mesh.polygons, FACES.items()):
            face = e['faces'][name]
            assert face.get('rotation',0) == 0
            tid = face['texture']
            assert isinstance(tid, int) and 0 <= tid < len(materials)
            texture = data['textures'][tid]
            tw = texture.get('uv_width', data['resolution']['width'])
            th = texture.get('uv_height', data['resolution']['height'])
            u0,v0,u1,v1 = face['uv']
            coords = ((u0/tw,1-v0/th),(u1/tw,1-v0/th),(u1/tw,1-v1/th),(u0/tw,1-v1/th))
            for loop_i, corner in zip(poly.loop_indices, UV_CORNERS[name]):
                uv.data[loop_i].uv = coords[corner]
            poly.material_index = tid
            poly.use_smooth = False
        objects[e['name']] = obj
    for name, location, power, size in (
        ('Key',(-35,58,-45),22000,30),
        ('Fill',(45,26,-15),1800,32),
        ('Rim',(10,45,42),6500,28)):
        light = bpy.data.lights.new(name,'AREA')
        light.energy = power; light.shape = 'DISK'; light.size = size
        ob = bpy.data.objects.new(name,light)
        bpy.context.collection.objects.link(ob)
        ob.location = location; aim(ob,(0,15,0))
    cd = bpy.data.cameras.new('Common orthographic inspection camera')
    cd.type='ORTHO'; cd.clip_start=.01; cd.clip_end=1000
    camera = bpy.data.objects.new('Camera',cd)
    bpy.context.collection.objects.link(camera)
    scene.camera = camera
    return scene, camera, objects


manifest_path = OUT/'manifest.json'
old_manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {'models':[]}
old_rows = {(r['code'],r['variant'],r['pose']):r for r in old_manifest['models']}
manifest = {
    'edition':'v13 width and UV review; adoption pending',
    'source_commit':'68b182958adf3c4fba3b974786761c19cfea1fc6',
    'coordinate_system':{ 'up':'+Y','front':'-Z','body_right':'+X','euler_order':'Rz @ Ry @ Rx'},
    'geometry':'Exact saved cuboid vertices, rotation origins, and static poses; no geometry changes while rendering.',
    'texture':'Embedded PNG sampled through submitted explicit per-face UVs, nearest filtering, identical native px and UV resolution.',
    'uv_corner_indices':UV_CORNERS,
    'uv_source':'Blockbench CubeFace.UVToLocal, fixed source a9603c8f144de07ef2fad03102fe0ef648ff014e/js/outliner/types/cube.js; signed UV rectangles retained.',
    'renderer':{'application':'Blender','version':bpy.app.version_string,'engine':'Cycles CPU','samples':args.samples,'seed':0},
    'lighting':{'world_strength':.25,'key':{'location':[-35,58,-45],'power':22000,'size':30},'fill':{'location':[45,26,-15],'power':1800,'size':32},'rim':{'location':[10,45,42],'power':6500,'size':28},'view_transform':'Standard'},
    'models':[],
}
for code in ('B-M2','B-F2'):
    if args.code and args.code != code: continue
    for variant in ('v12_plain','v13_plain','v13_checker'):
        if args.variant and args.variant != variant: continue
        for pose in (('relaxed_down',) if variant=='v12_plain' else ('relaxed_down','open')):
            if variant == 'v12_plain':
                path = ROOT/'v12'/'models'/f'LifeRP_{code}_{pose}_v12.bbmodel'
            else:
                mode = variant.split('_',1)[1]
                path = EDITION/'models'/f'LifeRP_{code}_{pose}_{mode}_v13.bbmodel'
            raw = path.read_bytes(); data = json.loads(raw)
            assert not data.get('groups') and all(isinstance(x,str) for x in data['outliner'])
            row = {'code':code,'variant':variant,'pose':pose,'model':str(path.relative_to(ROOT)),
                   'sha256':hashlib.sha256(raw).hexdigest(),'data':data,'views':{}}
            old = old_rows.get((code,variant,pose),{})
            scene,camera,objects = scene_for(row)
            elements = {e['name']:e for e in data['elements']}
            def render(key, direction, center, span, width, height, names):
                file = f'{code}_{variant}_{pose}_{key}.png'
                expected = {'image':file,'width':width,'height':height,'span':span,
                            'direction':list(direction),'center':list(center),'selected_names':names,
                            'source_sha256':row['sha256'],'samples':args.samples,'uv_renderer_version':1}
                previous = old.get('views',{}).get(key,{})
                if (OUT/file).exists() and all(previous.get(k)==v for k,v in expected.items()) and sha256(OUT/file)==previous.get('image_sha256'):
                    row['views'][key]=previous; print('VIEW_REUSED',file,flush=True); return
                for name,obj in objects.items(): obj.hide_render = name not in names
                right,up,normal = basis(direction)
                scene.render.resolution_x=width; scene.render.resolution_y=height
                camera.data.ortho_scale=span*max(width/height,1)
                camera.location=Vector(center)+normal*100; aim(camera,center)
                scene.render.filepath=str(OUT/file)
                bpy.ops.render.render(write_still=True)
                row['views'][key] = {**expected,'right':list(right),'up':list(up),
                    'floor_line_y_px':height/2-(Vector((0,0,0))-Vector(center)).dot(up)*height/span,
                    'image_sha256':sha256(OUT/file)}
                print('VIEW_COMPLETE',file,flush=True)
            if pose == 'relaxed_down':
                if variant != 'v12_plain':
                    for suffix,direction in (('front',(0,0,-1)),('side',(1,0,0)),('oblique',(.65,.12,-1))):
                        render('full_'+suffix,direction,(0,14.8,0),33.5,800,1100,list(objects))
                names=[n for n in objects if n in ('chest','abdomen','pelvis','breast_R','breast_L')]
                for suffix,direction in (('front',(0,0,-1)),('side',(1,0,0))):
                    render('torso_'+suffix,direction,(0,18.2,-.2),11,1000,1000,names)
            else:
                for side,sign in (('R',1),('L',-1)):
                    wrist=elements[f'hand_{side}_palm']['origin']
                    center=(wrist[0]+sign*1.65,wrist[1]+.4,0)
                    names=[n for n in objects if n.startswith(f'hand_{side}_')]
                    render(f'hand_{side}_front',(0,0,-1),center,4.8,1000,800,names)
                    if side=='R': render(f'hand_{side}_oblique',(sign*.65,.18,-1),center,4.8,1000,800,names)
            old_rows[(code,variant,pose)] = {k:v for k,v in row.items() if k!='data'}
            manifest['models']=[old_rows[k] for k in sorted(old_rows)]
            manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
            print('MODEL_COMPLETE',code,variant,pose,flush=True)
EDITION.joinpath('render-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('RENDER_FINISHED',OUT,flush=True)
