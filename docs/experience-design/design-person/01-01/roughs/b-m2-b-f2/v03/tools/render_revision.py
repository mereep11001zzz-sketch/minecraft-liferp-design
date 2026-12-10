"""Render v02/v03 cuboids with a common static T-pose and orthographic cameras.

Run: blender -b --python v03/tools/render_revision.py -- --output /tmp/liferp-v03-render
v02 is read-only. Its arms and hands undergo one rigid display transform per side.
The shoulder placement rule is shared with the native T-pose saved in v03.
No bevels, added surfaces, image generation, or replacement anatomy are used.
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

ROOT=Path(__file__).resolve().parents[2]
V03=ROOT/'v03'
parser=argparse.ArgumentParser()
parser.add_argument('--output',type=Path,default=Path(tempfile.gettempdir())/'liferp-v03-render')
parser.add_argument('--samples',type=int,default=64)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
OUT=args.output.resolve();OUT.mkdir(parents=True,exist_ok=True)
UP=Vector((0,1,0))

def rotation(values):
    x,y,z=map(math.radians,values)
    rx=Matrix(((1,0,0),(0,math.cos(x),-math.sin(x)),(0,math.sin(x),math.cos(x))))
    ry=Matrix(((math.cos(y),0,math.sin(y)),(0,1,0),(-math.sin(y),0,math.cos(y))))
    rz=Matrix(((math.cos(z),-math.sin(z),0),(math.sin(z),math.cos(z),0),(0,0,1)))
    return rz@ry@rx

def raw_vertices(e):
    a,b,c=e['from'];d,f,g=e['to'];o=Vector(e['origin']);r=rotation(e.get('rotation',[0,0,0]))
    return [o+r@(Vector(p)-o) for p in [(a,b,c),(d,b,c),(d,f,c),(a,f,c),(a,b,g),(d,b,g),(d,f,g),(a,f,g)]]

def transforms(data,version):
    elements={e['name']:e for e in data['elements']};chest=elements['chest'];output={}
    for side,sign in [('R',1),('L',-1)]:
        e=elements[f'arm_{side}_upper'];source=list(e['origin'])
        target=[sign*((chest['to'][0]-chest['from'][0])/2+.2),chest['to'][1]-(e['to'][0]-e['from'][0])/2,0]
        if version=='v02':
            angle=sign*90-e.get('rotation',[0,0,0])[2]
            output[side]={'source_shoulder':source,'target_shoulder':target,'delta_rotation_deg':[0,0,angle]}
        else:
            assert abs(e['rotation'][2]-sign*90)<1e-7
            assert max(abs(a-b) for a,b in zip(source,target))<1e-7
            output[side]={'source_shoulder':source,'target_shoulder':source,'delta_rotation_deg':[0,0,0]}
    return output

def side_of(name):
    return 'R' if name.startswith(('arm_R_','hand_R_')) else 'L' if name.startswith(('arm_L_','hand_L_')) else None

def display_point(row,name,p):
    side=side_of(name)
    if side is None:return Vector(p)
    t=row['display_transforms'][side]
    return Vector(t['target_shoulder'])+rotation(t['delta_rotation_deg'])@(Vector(p)-Vector(t['source_shoulder']))

def display_rotation(row,e):
    side=side_of(e['name']);r=rotation(e.get('rotation',[0,0,0]))
    return rotation(row['display_transforms'][side]['delta_rotation_deg'])@r if side else r

def vertices(row,e):return [display_point(row,e['name'],p) for p in raw_vertices(e)]
def bounds(row,names=None):
    points=[p for e in row['data']['elements'] if names is None or e['name'] in names for p in vertices(row,e)]
    return [[min(p[i] for p in points) for i in range(3)],[max(p[i] for p in points) for i in range(3)]]
def basis(direction,up=UP):
    w=Vector(direction).normalized();r=Vector(up).cross(w).normalized();u=w.cross(r).normalized()
    return r,u,w
def aim(obj,target,up=UP):
    r,u,w=basis(obj.location-Vector(target),up);obj.rotation_euler=Matrix((r,u,w)).transposed().to_euler()
def srgb(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4

def scene_for(row):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU'
    scene.cycles.samples=args.samples;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=3
    scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=True;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.25
    source=row['data']['textures'][0]['source'];assert source.startswith('data:image/png;base64,')
    texture=OUT/'_constant_texture.png';texture.write_bytes(base64.b64decode(source.split(',',1)[1]))
    image=bpy.data.images.load(str(texture),check_existing=False);rgb=list(image.pixels[:3]);bpy.data.images.remove(image)
    material=bpy.data.materials.new('Submitted uniform material');material.use_nodes=True
    bsdf=material.node_tree.nodes['Principled BSDF'];bsdf.inputs['Base Color'].default_value=(*[srgb(c) for c in rgb],1)
    bsdf.inputs['Roughness'].default_value=1;bsdf.inputs['Specular IOR Level'].default_value=0
    objects={};faces=((0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2))
    for e in row['data']['elements']:
        assert e.get('type','cube')=='cube'
        mesh=bpy.data.meshes.new(e['name']);mesh.from_pydata(vertices(row,e),[],faces);mesh.update()
        obj=bpy.data.objects.new(e['name'],mesh);bpy.context.collection.objects.link(obj);obj.data.materials.append(material)
        for polygon in mesh.polygons:polygon.use_smooth=False
        objects[e['name']]=obj
    for name,loc,power,size in [('Key',(-35,58,-45),22000,30),('Fill',(45,26,-15),1800,32),('Rim',(10,45,42),6500,28)]:
        ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.shape='DISK';ld.size=size
        light=bpy.data.objects.new(name,ld);bpy.context.collection.objects.link(light);light.location=loc;aim(light,(0,15,0))
    cd=bpy.data.cameras.new('Common orthographic inspection camera');cd.type='ORTHO';cd.clip_start=.01;cd.clip_end=1000
    camera=bpy.data.objects.new('Camera',cd);bpy.context.collection.objects.link(camera);scene.camera=camera
    return scene,camera,objects,rgb

models=[]
for code in ('B-M2','B-F2'):
    for version in ('v02','v03'):
        path=ROOT/version/'models'/f'LifeRP_{code}_plain_base_{version}.bbmodel'
        data=json.loads(path.read_text());row={'code':code,'version':version,'model':str(path.relative_to(ROOT)),
           'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'data':data,'display_transforms':transforms(data,version),'views':{}}
        row['bounds']=bounds(row);models.append(row)
max_height=max(row['bounds'][1][1] for row in models)
full_span=max_height+3.2;full_center=[0,max_height/2,0]
torso_names=lambda n:n in ('neck','chest','abdomen','pelvis') or n.startswith('breast_') or n.endswith('_thigh')
torso_bounds=[bounds(row,[e['name'] for e in row['data']['elements'] if torso_names(e['name'])]) for row in models]
torso_lo=min(x[0][1] for x in torso_bounds);torso_hi=max(x[1][1] for x in torso_bounds)
manifest={'coordinate_system':{'up':'+Y','front':'-Z','body_right':'+X','euler_order':'ZYX'},
 'material':'One embedded constant colour, with lighting only.',
 'display_pose':'T-pose. v02 arms and hands each undergo one rigid rotation plus translation. v03 is drawn in its saved T-pose.',
 'shoulder_rule':'S=(sign*(chest.width/2+0.2), chest.topY-upperarm.localWidth/2, 0). The 0.3 cap overlaps the chest by 0.1. Same rule for both versions.',
 'full_span':full_span,'full_center':full_center,'models':[]}

for row in models:
    scene,camera,objects,rgb=scene_for(row);es={e['name']:e for e in row['data']['elements']};row['base_rgb']=rgb
    def render(key,direction,center,span,width,height,names,up=UP):
        r,u,w=basis(direction,up)
        for n,o in objects.items():o.hide_render=n not in names
        scene.render.resolution_x=width;scene.render.resolution_y=height
        camera.data.ortho_scale=span*max(width/height,1)
        camera.location=Vector(center)+Vector(direction).normalized()*100;aim(camera,center,up)
        filename=f'{row["code"]}_{row["version"]}_{key}.png';scene.render.filepath=str(OUT/filename)
        bpy.ops.render.render(write_still=True)
        row['views'][key]={'image':filename,'width':width,'height':height,'center':list(center),'span':span,
                          'direction':list(direction),'right':list(r),'up':list(u),'selected_names':list(names)}
    names=list(objects)
    render('front',(0,0,-1),full_center,full_span,1440,1000,names)
    render('right',(1,0,0),full_center,full_span,1440,1000,names)
    render('three_quarter',(math.sqrt(.5),0,-math.sqrt(.5)),full_center,full_span,1440,1000,names)
    torso=[n for n in names if torso_names(n)]
    render('torso',(1,0,0),(0,(torso_lo+torso_hi)/2,0),torso_hi-torso_lo+1.6,720,1150,torso)
    palm=es['hand_R_palm'];hr=display_rotation(row,palm);wrist=display_point(row,palm['name'],palm['origin'])
    hand=[n for n in names if n.startswith('hand_R_')]+['arm_R_lower']
    render('hand',hr@Vector((-.7,.2,-1)),wrist+hr@Vector((0,-1.4,0)),6.2,720,1150,hand,hr@UP)
    ar=display_rotation(row,es['arm_R_upper']);shoulder=display_point(row,'arm_R_upper',es['arm_R_upper']['origin'])
    arm=[n for n in names if n.startswith(('arm_R_','hand_R_'))]
    render('arm',ar@Vector((-.35,0,-1)),shoulder+ar@Vector((0,-6.1,0)),14.0,720,1020,arm,ar@UP)
    leg=[n for n in names if n.startswith('leg_R_')]
    render('leg',(.6,0,-1),(es['leg_R_thigh']['origin'][0],5.3,-.3),12.5,720,1020,leg)
    manifest['models'].append({k:v for k,v in row.items() if k!='data'})
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')

print('Rendered v03 comparison source views:',OUT)
