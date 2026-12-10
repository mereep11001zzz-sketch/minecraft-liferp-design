"""Render the submitted v03/v04 cuboids without presentation pose transforms.

Run from any directory:
  blender -b --python v04/tools/render_revision.py -- --output /tmp/liferp-v04-render
  python v04/tools/compose_figures.py --input /tmp/liferp-v04-render

The two saved T-poses are used verbatim. Cuboid vertices use the submitted
from/to/origin/rotation and Rz @ Ry @ Rx, with flat faces and no modifiers.
All closeups select the same model objects as the full-body views. World +Y
remains upward in every view, including both hands; forearms are never twisted.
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
parser.add_argument('--output', type=Path, default=Path(tempfile.gettempdir())/'liferp-v04-render')
parser.add_argument('--samples', type=int, default=64)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
OUT = args.output.resolve()
OUT.mkdir(parents=True, exist_ok=True)
UP = Vector((0, 1, 0))


def rotation(values):
    x, y, z = map(math.radians, values)
    rx = Matrix(((1, 0, 0), (0, math.cos(x), -math.sin(x)), (0, math.sin(x), math.cos(x))))
    ry = Matrix(((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))))
    rz = Matrix(((math.cos(z), -math.sin(z), 0), (math.sin(z), math.cos(z), 0), (0, 0, 1)))
    return rz @ ry @ rx


def vertices(e):
    a, b, c = e['from']
    d, f, g = e['to']
    o = Vector(e['origin'])
    r = rotation(e.get('rotation', [0, 0, 0]))
    return [o+r@(Vector(p)-o) for p in
            [(a,b,c),(d,b,c),(d,f,c),(a,f,c),(a,b,g),(d,b,g),(d,f,g),(a,f,g)]]


def bounds(row, names=None):
    points = [p for e in row['data']['elements']
              if names is None or e['name'] in names for p in vertices(e)]
    return [[min(p[i] for p in points) for i in range(3)],
            [max(p[i] for p in points) for i in range(3)]]


def basis(direction):
    w = Vector(direction).normalized()
    right = UP.cross(w).normalized()
    up = w.cross(right).normalized()
    return right, up, w


def aim(obj, target):
    right, up, normal = basis(obj.location-Vector(target))
    obj.rotation_euler = Matrix((right, up, normal)).transposed().to_euler()


def srgb(v):
    return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4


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
    source = row['data']['textures'][0]['source']
    assert source.startswith('data:image/png;base64,')
    texture = OUT/'_constant_texture.png'
    texture.write_bytes(base64.b64decode(source.split(',',1)[1]))
    image = bpy.data.images.load(str(texture), check_existing=False)
    rgb = list(image.pixels[:3])
    bpy.data.images.remove(image)
    material = bpy.data.materials.new('Submitted uniform material')
    material.use_nodes = True
    bsdf = material.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*[srgb(c) for c in rgb], 1)
    bsdf.inputs['Roughness'].default_value = 1
    bsdf.inputs['Specular IOR Level'].default_value = 0
    objects = {}
    faces = ((0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2))
    for e in row['data']['elements']:
        assert e.get('type','cube') == 'cube'
        mesh = bpy.data.meshes.new(e['name'])
        mesh.from_pydata(vertices(e), [], faces)
        mesh.update()
        obj = bpy.data.objects.new(e['name'], mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(material)
        for polygon in mesh.polygons:
            polygon.use_smooth = False
        objects[e['name']] = obj
    for name, loc, power, size in [
        ('Key',(-35,58,-45),22000,30),
        ('Fill',(45,26,-15),1800,32),
        ('Rim',(10,45,42),6500,28),
    ]:
        light_data = bpy.data.lights.new(name, 'AREA')
        light_data.energy = power
        light_data.shape = 'DISK'
        light_data.size = size
        light = bpy.data.objects.new(name, light_data)
        bpy.context.collection.objects.link(light)
        light.location = loc
        aim(light, (0,15,0))
    camera_data = bpy.data.cameras.new('Common orthographic inspection camera')
    camera_data.type = 'ORTHO'
    camera_data.clip_start = .01
    camera_data.clip_end = 1000
    camera = bpy.data.objects.new('Camera', camera_data)
    bpy.context.collection.objects.link(camera)
    scene.camera = camera
    return scene, camera, objects, rgb


models = []
for code in ('B-M2','B-F2'):
    for version in ('v03','v04'):
        path = ROOT/version/'models'/f'LifeRP_{code}_plain_base_{version}.bbmodel'
        raw = path.read_bytes()
        data = json.loads(raw)
        es = {e['name']:e for e in data['elements']}
        assert es['arm_R_upper']['rotation'] == [0.0,0.0,90.0]
        assert es['arm_L_upper']['rotation'] == [0.0,0.0,-90.0]
        row = {'code':code,'version':version,'model':str(path.relative_to(ROOT)),
               'sha256':hashlib.sha256(raw).hexdigest(),'data':data,'views':{}}
        row['bounds'] = bounds(row)
        models.append(row)

max_height = max(row['bounds'][1][1] for row in models)
full_span = max_height+3.2
full_center = [0,max_height/2,0]


def torso_part(name):
    return name in ('neck','chest','abdomen','pelvis') or name.startswith('breast_') or name.endswith('_thigh')


torso_bounds = [bounds(row,[e['name'] for e in row['data']['elements'] if torso_part(e['name'])]) for row in models]
torso_lo = min(x[0][1] for x in torso_bounds)
torso_hi = max(x[1][1] for x in torso_bounds)
manifest = {
    'coordinate_system':{'up':'+Y','front':'-Z','body_right':'+X','euler_order':'ZYX'},
    'material':'One submitted embedded constant colour, with lighting only.',
    'display_pose':'Both v03 and v04 use their saved T-pose without geometry or pose transforms.',
    'geometry':'Exact submitted from/to/origin/rotation; Rz @ Ry @ Rx; no bevels, smoothing, modifiers, added model parts, or substitutions.',
    'hand_camera':'The same model hands and forearm ends; world +Y stays upward for both anatomical sides. No forearm or hand rotation is applied.',
    'renderer':{'application':'Blender','version':bpy.app.version_string,'engine':'Cycles CPU','samples':args.samples},
    'full_span':full_span,'full_center':full_center,'models':[],
}

for row in models:
    scene, camera, objects, rgb = scene_for(row)
    es = {e['name']:e for e in row['data']['elements']}
    row['base_rgb'] = rgb

    def render(key, direction, center, span, width, height, names):
        right, up, normal = basis(direction)
        for name, obj in objects.items():
            obj.hide_render = name not in names
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        camera.data.ortho_scale = span*max(width/height,1)
        camera.location = Vector(center)+normal*100
        aim(camera,center)
        filename = f'{row["code"]}_{row["version"]}_{key}.png'
        scene.render.filepath = str(OUT/filename)
        bpy.ops.render.render(write_still=True)
        row['views'][key] = {
            'image':filename,'width':width,'height':height,'center':list(center),'span':span,
            'direction':list(direction),'right':list(right),'up':list(up),
            'selected_names':list(names),'geometry_transform':'identity',
        }

    names = list(objects)
    render('front',(0,0,-1),full_center,full_span,1440,1000,names)
    render('right',(1,0,0),full_center,full_span,1440,1000,names)
    render('three_quarter',(math.sqrt(.5),0,-math.sqrt(.5)),full_center,full_span,1440,1000,names)
    torso = [n for n in names if torso_part(n)]
    render('torso',(1,0,0),(0,(torso_lo+torso_hi)/2,0),torso_hi-torso_lo+1.6,720,1150,torso)
    for side, sign in [('R',1),('L',-1)]:
        wrist = Vector(es[f'hand_{side}_palm']['origin'])
        center = wrist+Vector((sign*1.0,0,0))
        selected = [n for n in names if n.startswith(f'hand_{side}_')]+[f'arm_{side}_lower']
        render(f'hand_{side}_front',(0,0,-1),center,4.0,1440,650,selected)
        render(f'hand_{side}_oblique',(sign*.55,.30,-1),center,4.0,1440,650,selected)
    manifest['models'].append({k:v for k,v in row.items() if k!='data'})
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')

print('Rendered v04 comparison source views:',OUT)
