"""Render v14 saved cuboids and explicit integer per-face UVs for review.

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
EDITION = ROOT / 'v14'
parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, default=Path(tempfile.gettempdir())/'liferp-v14-render')
parser.add_argument('--samples', type=int, default=12)
parser.add_argument('--code', choices=('B-M2', 'B-F2'))
parser.add_argument('--variant', choices=('plain', 'checker', 'painted'))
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
manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {'models':[]}
old_rows = {(r['code'],r['variant'],r['pose']):r for r in manifest['models']}
manifest.update({
    'edition':'v14 face8 and integer UV design comparison; adoption pending',
    'source_commit':'538d232454dfb7b5f6742d596ea104a00684c9c2',
    'coordinate_system':{'up':'+Y','front':'-Z','body_right':'+X','unit':'1m = 16u'},
    'geometry':'Vertices, pivots, rotations and static poses read directly from saved v14 bbmodels.',
    'texture':'Nearest sampling of the active embedded PNG, with actual saved UV coordinates. No decorative pixel overlay.',
    'renderer':{'application':'Blender','version':bpy.app.version_string,'engine':'Cycles CPU','samples':args.samples,'seed':0},
    'uv_corner_indices':UV_CORNERS,
    'uv_source':'Blockbench CubeFace.UVToLocal at a9603c8f144de07ef2fad03102fe0ef648ff014e',
    'lighting':'Same scene/lights/camera per comparison; Standard color transform; no denoise.',
    'distance_views':'Design projection only, not a Minecraft screenshot. 1920x1080, vertical FOV70deg, camera eye1.62m, distance measured to front face.',
})

for code in ('B-M2','B-F2'):
    if args.code and args.code != code: continue
    for variant in ('plain','checker','painted'):
        if args.variant and args.variant != variant: continue
        for pose in ('relaxed_down','open'):
            path = EDITION/'models'/f'LifeRP_{code}_{pose}_{variant}_v14.bbmodel'
            raw = path.read_bytes(); data=json.loads(raw)
            assert not data.get('groups') and all(isinstance(x,str) for x in data['outliner'])
            row={'code':code,'variant':variant,'pose':pose,'model':str(path.relative_to(EDITION)),
                 'sha256':sha256(path),'data':data,'views':{}}
            old=old_rows.get((code,variant,pose),{})
            scene,camera,objects=scene_for(row)
            elements={e['name']:e for e in data['elements']}

            def render(key,direction,center,span,width,height,names,perspective_m=None):
                file=f'{code}_{variant}_{pose}_{key}.png'
                expected={'image':file,'width':width,'height':height,'span':span,
                          'direction':list(direction),'center':list(center),'selected_names':names,
                          'source_sha256':row['sha256'],'samples':args.samples,
                          'perspective_m':perspective_m,'uv_renderer_version':2}
                prev=old.get('views',{}).get(key,{})
                if (OUT/file).exists() and all(prev.get(k)==v for k,v in expected.items()) and sha256(OUT/file)==prev.get('image_sha256'):
                    row['views'][key]=prev; print('VIEW_REUSED',file,flush=True); return
                for name,obj in objects.items(): obj.hide_render=name not in names
                right,up,normal=basis(direction)
                scene.render.resolution_x=width;scene.render.resolution_y=height
                if perspective_m is None:
                    camera.data.type='ORTHO'
                    camera.data.ortho_scale=span*max(width/height,1)
                    camera.location=Vector(center)+normal*100;aim(camera,center)
                else:
                    camera.data.type='PERSP';camera.data.sensor_fit='VERTICAL'
                    camera.data.sensor_height=32
                    camera.data.lens=32/(2*math.tan(math.radians(35)))
                    front_z=elements['head']['from'][2]
                    camera.location=Vector((0,1.62*16,front_z-perspective_m*16))
                    aim(camera,camera.location+Vector((0,0,1)))
                scene.render.filepath=str(OUT/file)
                bpy.ops.render.render(write_still=True)
                row['views'][key]={**expected,'right':list(right),'up':list(up),'image_sha256':sha256(OUT/file)}
                if perspective_m is not None:
                    row['views'][key].update({'fov_vertical_degrees':70,'camera_eye_m':1.62,
                        'screen_face_height_px':(elements['head']['to'][1]-elements['head']['from'][1])*height/(2*perspective_m*16*math.tan(math.radians(35)))})
                print('VIEW_COMPLETE',file,flush=True)

            if pose=='relaxed_down':
                for suffix,direction in [('front',(0,0,-1)),('side',(1,0,0)),('oblique',(.65,.12,-1))]:
                    render('full_'+suffix,direction,(0,14.8,0),33.5,640,900,list(objects))
                head=elements['head']; hc=[(a+b)/2 for a,b in zip(head['from'],head['to'])]
                for suffix,direction in [('front',(0,0,-1)),('side',(1,0,0)),('oblique',(.65,.10,-1))]:
                    render('face_'+suffix,direction,hc,8.8,720,720,['head','neck'])
                if variant in ('checker','painted'):
                    names=[n for n in objects if n in ('chest','abdomen','pelvis','neck','breast_R','breast_L')]
                    render('torso_oblique',(.65,.10,-1),(0,18.5,0),13.5,840,900,names)
                if variant=='painted':
                    for dist in (2,4,8):
                        render(f'distance_{dist}m',(0,0,-1),(0,1.62*16,0),None,1920,1080,list(objects),dist)
            else:
                hand=elements['hand_R_palm']['origin']
                center=(hand[0]+1.65,hand[1]+.4,0)
                names=[n for n in objects if n.startswith('hand_R_') or n=='arm_R_lower']
                render('hand_front',(0,0,-1),center,5.2,900,720,names)
                if variant=='painted':
                    render('full_front',(0,0,-1),(0,14.8,0),33.5,850,1000,list(objects))
            old_rows[(code,variant,pose)]={k:v for k,v in row.items() if k!='data'}
            manifest['models']=[old_rows[k] for k in sorted(old_rows)]
            manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
            EDITION.joinpath('render-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
            print('MODEL_COMPLETE',code,variant,pose,flush=True)
print('RENDER_FINISHED',OUT,flush=True)


