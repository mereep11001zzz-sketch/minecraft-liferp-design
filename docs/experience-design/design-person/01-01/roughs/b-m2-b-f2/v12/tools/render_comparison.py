"""Render v11 and v12 static cuboid originals with unchanged source lighting. Cuboid vertices and all static poses
come directly from submitted .bbmodel files, with no bevels or visual substitutes.
Use --preview for full-body views. Existing identical v11 views can be reused by SHA-256.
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
parser.add_argument('--output', type=Path, default=Path(tempfile.gettempdir())/'liferp-v12-render')
parser.add_argument('--samples', type=int, default=16)
parser.add_argument('--preview', action='store_true')
parser.add_argument('--baseline-cache', type=Path)
parser.add_argument('--candidate', choices=('v11','v12'))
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
old_rows = {(r['code'], r['candidate'],r['pose']): r for r in previous['models']}
baseline_rows = {}
if args.baseline_cache and (args.baseline_cache/'manifest.json').exists():
    baseline_manifest = json.loads((args.baseline_cache/'manifest.json').read_text())
    baseline_rows = {r['code']: r for r in baseline_manifest['models'] if r.get('candidate')=='v11'}
manifest = {
    'edition': 'v12 pre-adoption, directly edited from v11',
    'source_commit': 'a975d880d90d763bf01179d1d96b00afae0843ad',
    'coordinate_system': {'up': '+Y', 'front': '-Z', 'body_right': '+X', 'euler_order': 'Rz @ Ry @ Rx'},
    'geometry': 'Exact saved cuboid vertices and poses; no remeshing, bevels, added joints or substitutions.',
    'full_scale': {'vertical_span_u': 33.5, 'image_width': 800, 'image_height': 1100, 'pixels_per_u': 1100/33.5},
    'hand_scale': {'vertical_span_u': 4.8, 'image_width': 1000, 'image_height': 800, 'pixels_per_u': 800/4.8},
    'renderer': {'application': 'Blender', 'version': bpy.app.version_string, 'engine': 'Cycles CPU', 'samples': args.samples},
    'lighting': {'world_strength': .25, 'key': {'location': [-35,58,-45], 'power': 22000, 'size': 30},
                 'fill': {'location': [45,26,-15], 'power': 1800, 'size': 32},
                 'rim': {'location': [10,45,42], 'power': 6500, 'size': 28}, 'view_transform': 'Standard'},
    'floor_reference': 'Y=0u, projected by the common camera; figure composition adds the same line for each comparison pair.',
    'silhouettes': 'Same full-body rendered alpha masks, filled with pure black; no contour reshaping.',
    'pose': 'Static poses retained. Full body relaxed_down; hand enlargement open. Torso, hip, thigh and elbow coordinates are from each saved original; full-body wrist positions and hands stay fixed.',
    'models': [],
}

for code in ('B-M2','B-F2'):
    for candidate in ('v11','v12'):
        if args.candidate and args.candidate!=candidate: continue
        for pose in ('relaxed_down','open'):
            if args.preview and pose=='open': continue
            path = ROOT/candidate/'models'/f'LifeRP_{code}_{pose}_{candidate}.bbmodel'
            raw = path.read_bytes(); data=json.loads(raw)
            assert not data.get('groups') and all(isinstance(x,str) for x in data['outliner'])
            row={'code':code,'candidate':candidate,'pose':pose,'model':str(path.relative_to(ROOT)),
                 'sha256':hashlib.sha256(raw).hexdigest(),'data':data,'views':{}}
            cached=old_rows.get((code,candidate,pose),{})
            if not cached and args.baseline_cache and candidate == 'v11':
                cached = next((r for r in baseline_manifest['models'] if r['code']==code and r['candidate']=='v11' and r['pose']==pose),{})
                if cached:
                    for v in cached.get('views',{}).values():
                        image_path=args.baseline_cache/v['image']
                        if image_path.exists() and hashlib.sha256(image_path.read_bytes()).hexdigest()==v['image_sha256']:
                            (OUT/v['image']).write_bytes(image_path.read_bytes())
            row['views'].update(cached.get('views',{}))
            scene,camera,objects,rgb,plain,identities=scene_for(row)
            es={e['name']:e for e in data['elements']}
            def render(key,direction,center,span,width,height,names):
                center=list(map(float,center)); direction=list(map(float,direction))
                file=f'{code}_{candidate}_{pose}_{key}.png'
                expected={'image':file,'width':width,'height':height,'span':span,
                          'direction':direction,'center':center,'selected_names':names,
                          'source_sha256':row['sha256'],'samples':args.samples}
                old=cached.get('views',{}).get(key,{})
                if (OUT/file).exists() and all(old.get(k)==v for k,v in expected.items()) and hashlib.sha256((OUT/file).read_bytes()).hexdigest()==old.get('image_sha256'):
                    row['views'][key]=old;print('VIEW_REUSED',code,candidate,pose,key,flush=True);return
                source_view=baseline_rows.get(code,{}).get('views',{}).get(key,{})
                if candidate=='v11' and pose=='relaxed_down' and source_view and all(source_view.get(k)==v for k,v in expected.items() if k!='image'):
                    source_image=args.baseline_cache/source_view['image']
                    if source_image.exists() and hashlib.sha256(source_image.read_bytes()).hexdigest()==source_view['image_sha256']:
                        (OUT/file).write_bytes(source_image.read_bytes())
                        row['views'][key]={**source_view,**expected,'reused_v11_render':True}
                        print('BASELINE_RECOVERED',code,key,flush=True);return
                for name,obj in objects.items():obj.hide_render=name not in names
                right,up,normal=basis(direction)
                scene.render.resolution_x=width;scene.render.resolution_y=height
                camera.data.ortho_scale=span*max(width/height,1)
                camera.location=Vector(center)+normal*100;aim(camera,center)
                scene.render.filepath=str(OUT/file)
                bpy.ops.render.render(write_still=True)
                floor_y=height/2-(Vector((0,0,0))-Vector(center)).dot(up)*height/span
                row['views'][key]={**expected,'right':list(right),'up':list(up),'floor_line_y_px':floor_y,
                                  'geometry_transform':'identity; exact submitted model','material_mode':'submitted_uniform',
                                  'image_sha256':hashlib.sha256((OUT/file).read_bytes()).hexdigest()}
                print('VIEW_COMPLETE',code,candidate,pose,key,flush=True)
            if pose=='relaxed_down':
                render('full_front',(0,0,-1),(0,14.8,0),33.5,800,1100,list(objects))
                render('full_side',(1,0,0),(0,14.8,0),33.5,800,1100,list(objects))
                render('full_oblique',(.65,.12,-1),(0,14.8,0),33.5,800,1100,list(objects))
                if not args.preview:
                    pelvis_names=[n for n in objects if n in ('abdomen','pelvis') or n.startswith('leg_')]
                    for key,direction in (('pelvis_front',(0,0,-1)),('pelvis_side',(1,0,0)),('pelvis_oblique',(.65,.12,-1))):
                        render(key,direction,(0,13.5,0),14,1000,1000,pelvis_names)
                    if code=='B-F2':
                        names=[n for n in objects if n in ('neck','chest','abdomen','pelvis','breast_R','breast_L')]
                        for key,direction in (('torso_front',(0,0,-1)),('torso_side',(1,0,0)),('torso_oblique',(.65,.12,-1))):
                            render(key,direction,(0,17.4,-.5),12.2,1000,1000,names)
                    if True:
                        names=[n for n in objects if n in ('neck','chest','abdomen') or n.startswith(('arm_','hand_'))]
                        for key,direction in (('arms_front',(0,0,-1)),('arms_side',(1,0,0)),('arms_oblique',(.65,.12,-1))):
                            render(key,direction,(0,17.0,0),14,1100,1000,names)
            else:
                for side,sign in (('R',1),('L',-1)):
                    wrist=es[f'hand_{side}_palm']['origin']
                    center=(wrist[0]+sign*1.65,wrist[1]+.4,0)
                    names=[n for n in objects if n.startswith(f'hand_{side}_')]
                    render(f'hand_{side}_front',(0,0,-1),center,4.8,1000,800,names)
                    render(f'hand_{side}_oblique',(sign*.65,.18,-1),center,4.8,1000,800,names)
            old_rows[(code,candidate,pose)]={k:v for k,v in row.items() if k!='data'}
            manifest['models']=[old_rows[k] for k in sorted(old_rows)]
            manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
            print('MODEL_COMPLETE',code,candidate,pose,flush=True)
print('RENDER_FINISHED',str(OUT),flush=True)
