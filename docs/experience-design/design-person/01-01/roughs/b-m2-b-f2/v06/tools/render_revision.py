"""Render exact v05/v06 submitted cuboids for the next comparison.

  blender -b --python v06/tools/render_revision.py -- --output /tmp/liferp-v06-render

Geometry is created from saved from/to/origin/rotation, with Rz @ Ry @ Rx.
There are no pose substitutions, bevels, smoothing, or invented body parts.
The supplementary finger identity views change render materials only. Each
finger's colour is fixed by its unchanged semantic name/UUID across versions.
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
parser.add_argument('--output', type=Path, default=Path(tempfile.gettempdir())/'liferp-v06-render')
parser.add_argument('--samples', type=int, default=24)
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


models=[]
def assert_unrotated_groups(nodes):
    for node in nodes:
        if isinstance(node,dict):
            assert not any(node.get('rotation',[0,0,0])), 'Nonzero group rotation needs explicit world-transform support'
            assert_unrotated_groups(node.get('children',[]))

for code in ('B-M2','B-F2'):
    for version in ('v05','v06'):
        path=ROOT/version/'models'/f'LifeRP_{code}_plain_base_{version}.bbmodel'
        raw=path.read_bytes(); data=json.loads(raw)
        assert_unrotated_groups(data.get('outliner',[]))
        es={e['name']:e for e in data['elements']}
        assert es['arm_R_upper']['rotation']==[0,0,90]
        assert es['arm_L_upper']['rotation']==[0,0,-90]
        row={'code':code,'version':version,'model':str(path.relative_to(ROOT)),
             'sha256':hashlib.sha256(raw).hexdigest(),'data':data,'views':{}}
        row['bounds']=bounds(row); models.append(row)

max_height=max(r['bounds'][1][1] for r in models)
full_span=max_height+3.2; full_center=[0,max_height/2,0]
pelvis_names=lambda names:[n for n in names if n in ('abdomen','pelvis') or n.startswith('leg_')]
pelvis_top=max(bounds(r,pelvis_names([e['name'] for e in r['data']['elements']]))[1][1] for r in models)
pelvis_span=pelvis_top+3.8; pelvis_center=[0,pelvis_top/2,0]
chest_names=lambda names:[n for n in names if n in ('neck','chest','abdomen') or n.startswith('breast_')]
manifest={
    'coordinate_system':{'up':'+Y','front':'-Z','body_right':'+X','euler_order':'ZYX'},
    'material':'Submitted embedded uniform material. Only explicitly labelled hand_identity views use a fixed semantic colour map.',
    'display_pose':'Exact saved T-pose in v05 and v06; no pose transforms.',
    'geometry':'Saved cuboid vertices from from/to/origin/rotation, Rz @ Ry @ Rx. Flat faces, no bevels or added model parts.',
    'hand_camera':'True front -Z with world +Y upward for both hands. No wrist, palm, forearm or hand pose transform.',
    'semantic_colours':COLORS,
    'semantic_colour_policy':'Fixed by unchanged element name/UUID; colour is display-only. The submitted .bbmodel remains plain grey.',
    'lighting':{'world_strength':.25,'area_lights':[{'name':'Key','position':[-35,58,-45],'power':22000,'size':30},{'name':'Fill','position':[45,26,-15],'power':1800,'size':32},{'name':'Rim','position':[10,45,42],'power':6500,'size':28}]},
    'renderer':{'application':'Blender','version':bpy.app.version_string,'engine':'Cycles CPU','samples':args.samples},
    'full_span':full_span,'full_center':full_center,'models':[]}

for row in models:
    scene,camera,objects,rgb,plain,identities=scene_for(row)
    es={e['name']:e for e in row['data']['elements']}; row['base_rgb']=rgb
    def render(key,direction,center,span,width,height,names,semantic=False):
        right,up,normal=basis(direction)
        for name,obj in objects.items():
            obj.hide_render=name not in names
            identity=name.rsplit('_',1)[-1]
            obj.data.materials[0]=identities[identity] if semantic and identity in identities else plain
        scene.render.resolution_x=width; scene.render.resolution_y=height
        camera.data.ortho_scale=span*max(width/height,1)
        camera.location=Vector(center)+normal*100; aim(camera,center)
        filename=f'{row["code"]}_{row["version"]}_{key}.png'
        scene.render.filepath=str(OUT/filename)
        bpy.ops.render.render(write_still=True)
        row['views'][key]={'image':filename,'width':width,'height':height,'center':list(center),'span':span,
                           'direction':list(direction),'right':list(right),'up':list(up),'selected_names':list(names),
                           'geometry_transform':'identity','material_mode':'semantic_identity' if semantic else 'submitted_uniform',
                           'source_sha256':row['sha256'],
                           'image_sha256':hashlib.sha256((OUT/filename).read_bytes()).hexdigest()}
    names=list(objects)
    render('front',(0,0,-1),full_center,full_span,1440,1000,names)
    render('right',(1,0,0),full_center,full_span,1440,1000,names)
    render('three_quarter',(math.sqrt(.5),0,-math.sqrt(.5)),full_center,full_span,1440,1000,names)
    render('pelvis_front',(0,0,-1),pelvis_center,pelvis_span,720,1100,pelvis_names(names))
    render('pelvis_side',(1,0,0),pelvis_center,pelvis_span,720,1100,pelvis_names(names))
    render('pelvis_thigh_depth',(1,0,0),(0,10.1,0),12.0,720,1100,[n for n in names if n == 'pelvis' or n.endswith('_thigh')])
    for side,sign in [('R',1),('L',-1)]:
        wrist=Vector(es[f'hand_{side}_palm']['origin'])
        center=wrist+Vector((sign*1.1,0,0))
        selected=[n for n in names if n.startswith(f'hand_{side}_')]+[f'arm_{side}_lower']
        render(f'hand_{side}_front',(0,0,-1),center,4.4,1440,520,selected)
        render(f'hand_{side}_identity',(0,0,-1),center,4.4,1440,520,selected,True)
    if row['code']=='B-F2':
        render('chest_side',(1,0,0),(0,19.7,-.3),8.5,1440,900,chest_names(names))
        render('chest_oblique',(.65,0,-1),(0,19.7,-.3),8.5,1440,900,chest_names(names))
    manifest['models'].append({k:v for k,v in row.items() if k!='data'})
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print('MODEL_RENDER_COMPLETE',row['code'],row['version'],flush=True)

print('Rendered v06 comparison source views:',OUT)
