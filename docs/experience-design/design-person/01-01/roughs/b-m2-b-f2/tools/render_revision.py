"""Render v01/v02 comparison views directly from the archived .bbmodel files.

Example: blender -b --python tools/render_revision.py -- --output /tmp/liferp-render
No anatomical replacement, bevel, smoothing, or image generation is used.
"""
import argparse
import base64
import hashlib
import json
import math
import os
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, default=Path(tempfile.gettempdir()) / 'liferp-b-base-render-v02')
parser.add_argument('--samples', type=int, default=96)
args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
OUT = args.output.resolve()
OUT.mkdir(parents=True, exist_ok=True)
UP = Vector((0, 1, 0))

def rotation(values):
    x,y,z = map(math.radians, values)
    rx = Matrix(((1,0,0),(0,math.cos(x),-math.sin(x)),(0,math.sin(x),math.cos(x))))
    ry = Matrix(((math.cos(y),0,math.sin(y)),(0,1,0),(-math.sin(y),0,math.cos(y))))
    rz = Matrix(((math.cos(z),-math.sin(z),0),(math.sin(z),math.cos(z),0),(0,0,1)))
    return rz @ ry @ rx

def vertices(e):
    a,b,c = e['from']; d,f,g = e['to']
    points = [(a,b,c),(d,b,c),(d,f,c),(a,f,c),(a,b,g),(d,b,g),(d,f,g),(a,f,g)]
    o = Vector(e['origin']); r = rotation(e.get('rotation',[0,0,0]))
    return [o + r @ (Vector(p)-o) for p in points]

def bounds(elements):
    p = [v for e in elements for v in vertices(e)]
    return [min(v[i] for v in p) for i in range(3)], [max(v[i] for v in p) for i in range(3)]

def basis(direction, up=UP):
    w = Vector(direction).normalized()
    r = Vector(up).cross(w).normalized()
    u = w.cross(r).normalized()
    return r,u,w

def aim(obj, target, up=UP):
    r,u,w = basis(obj.location-Vector(target),up)
    obj.rotation_euler = Matrix((r,u,w)).transposed().to_euler()

def srgb(v):
    return v / 12.92 if v <= .04045 else ((v+.055)/1.055)**2.4

def scene_for(data):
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
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (1,1,1,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value = .25
    source = data['textures'][0]['source']
    assert source.startswith('data:image/png;base64,')
    texture = OUT / '_constant_texture.png'
    texture.write_bytes(base64.b64decode(source.split(',',1)[1]))
    image = bpy.data.images.load(str(texture),check_existing=False)
    rgb = list(image.pixels[:3])
    bpy.data.images.remove(image)
    material = bpy.data.materials.new('Submitted constant colour')
    material.use_nodes = True
    bsdf = material.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*[srgb(c) for c in rgb],1)
    bsdf.inputs['Roughness'].default_value = 1
    bsdf.inputs['Specular IOR Level'].default_value = 0
    objects = {}
    faces = ((0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2))
    for e in data['elements']:
        assert e.get('type','cube') == 'cube'
        mesh = bpy.data.meshes.new(e['name'])
        mesh.from_pydata(vertices(e), [], faces); mesh.update()
        obj = bpy.data.objects.new(e['name'], mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(material)
        for polygon in mesh.polygons: polygon.use_smooth = False
        objects[e['name']] = obj
    for name,location,power,size in [('Key',(-35,58,-45),22000,30),('Fill',(45,26,-15),1800,32),('Rim',(10,45,42),6500,28)]:
        light_data = bpy.data.lights.new(name,'AREA')
        light_data.energy = power; light_data.shape='DISK'; light_data.size=size
        light = bpy.data.objects.new(name,light_data)
        bpy.context.collection.objects.link(light)
        light.location = location; aim(light,(0,15,0))
    camera_data = bpy.data.cameras.new('Orthographic inspection camera')
    camera_data.type='ORTHO';camera_data.lens=50;camera_data.clip_start=.01;camera_data.clip_end=1000
    camera=bpy.data.objects.new('Camera',camera_data)
    bpy.context.collection.objects.link(camera);scene.camera=camera
    return scene,camera,objects,rgb

models=[]
for code in ('B-M2','B-F2'):
    for version in ('v01','v02'):
        suffix = '' if version=='v01' else '_v02'
        p=ROOT/version/'models'/f'LifeRP_{code}_plain_base{suffix}.bbmodel'
        models.append((code,version,p,json.loads(p.read_text())))

max_height=max(bounds(d['elements'])[1][1] for _,_,_,d in models)
full_span=max_height+3.2
full_center=[0,max_height/2,0]
torso_names=lambda n: n in ('neck','chest','abdomen','pelvis') or n.startswith('breast_')
manifest={'coordinate_system':{'up':'+Y','front':'-Z','body_right':'+X','euler_order':'ZYX'},
          'material':'single embedded constant colour; lighting only',
          'full_span':full_span,'full_center':full_center,'models':[]}

for code,version,path,data in models:
    scene,camera,objects,rgb=scene_for(data)
    elements={e['name']:e for e in data['elements']}
    row={'code':code,'version':version,'model':str(path.relative_to(ROOT)),
         'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bounds':bounds(data['elements']),
         'base_rgb':rgb,'views':{}}
    def render(key,direction,center,span,width,height,names,up=UP):
        r,u,w=basis(direction,up)
        for n,obj in objects.items(): obj.hide_render=n not in names
        scene.render.resolution_x=width;scene.render.resolution_y=height
        camera.data.ortho_scale=span*max(width/height,1)
        camera.location=Vector(center)+Vector(direction)*100
        aim(camera,center,up)
        filename=f'{code}_{version}_{key}.png'
        scene.render.filepath=str(OUT/filename)
        bpy.ops.render.render(write_still=True)
        row['views'][key]={'image':filename,'width':width,'height':height,
                           'center':list(center),'span':span,'direction':list(direction),
                           'right':list(r),'up':list(u),'selected_names':list(names)}
    all_names=list(objects)
    render('front',(0,0,-1),full_center,full_span,720,1240,all_names)
    render('right',(1,0,0),full_center,full_span,720,1240,all_names)
    arm=[n for n in objects if n.startswith('arm_R_') or n.startswith('hand_R_')]
    shoulder=Vector(elements['arm_R_upper']['origin'])
    arm_r=rotation(elements['arm_R_upper']['rotation'])
    arm_center=shoulder+arm_r@Vector((0,-6.4,0))
    render('arm',(0,0,-1),arm_center,14.2,720,1190,arm,arm_r@UP)
    torso=[n for n in objects if torso_names(n)]
    render('torso',(1,0,0),(0,17.5,0),17.0,720,1100,torso)
    if version=='v02':
        hand=[n for n in objects if n.startswith('hand_R_')]
        hr=rotation(elements['hand_R_palm']['rotation'])
        local=[hr.transposed()@v for n in hand for v in vertices(elements[n])]
        hc=hr@Vector([(min(v[i] for v in local)+max(v[i] for v in local))/2 for i in range(3)])
        render('palm',hr@Vector((0,0,-1)),hc,4.7,720,1050,hand,hr@UP)
        render('hand_side',hr@Vector((1,0,0)),hc,4.7,720,1050,hand,hr@UP)
        render('three_quarter',(math.sqrt(.5),0,-math.sqrt(.5)),full_center,full_span,900,1280,all_names)
    manifest['models'].append(row)
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))

print('Rendered exact-model comparison views:',OUT)
