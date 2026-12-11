#!/usr/bin/env python3
"""Faithful render of saved LifeRP cubes and explicit Blockbench mesh vertices. R5.

blender -b --python tools/render_models.py -- --input jobs.json --output figures
Jobs: {"jobs":[{"id":"adult-m", "model_path":"...bbmodel",
                "views":["front","side","back","oblique","play2","play4","play8"]}]}
Paths are absolute or relative to the repository root. A view can instead be a
mapping with name, direction, center, span, width, height, and selected_names.
No geometry is designed, inferred, rounded, beveled, or filled by this renderer.
"""
from __future__ import annotations
import argparse, base64, hashlib, json, math, re, sys, tempfile, time
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

REPO = next(p for p in Path(__file__).resolve().parents if (p / '.git').exists())
EDITION = Path(__file__).resolve().parents[1]
UP = Vector((0,1,0))
FACES = {'north':(0,3,2,1),'south':(4,5,6,7),'west':(0,4,7,3),
         'east':(1,2,6,5),'down':(0,1,5,4),'up':(3,7,6,2)}
UV_CORNERS = {'north':(2,1,0,3),'south':(3,2,1,0),'west':(3,2,1,0),
              'east':(2,1,0,3),'down':(3,2,1,0),'up':(0,3,2,1)}
LIGHTS = [('Key',(-35,58,-45),22000,30),('Fill',(45,26,-15),1800,32),
          ('Rim',(10,45,42),6500,28)]
DIRECTIONS = {'front':(0,0,-1),'side':(1,0,0),'back':(0,0,1),
              'oblique':(.65,.12,-1)}

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def rotation(values):
    x,y,z = map(math.radians,values)
    rx=Matrix(((1,0,0),(0,math.cos(x),-math.sin(x)),(0,math.sin(x),math.cos(x))))
    ry=Matrix(((math.cos(y),0,math.sin(y)),(0,1,0),(-math.sin(y),0,math.cos(y))))
    rz=Matrix(((math.cos(z),-math.sin(z),0),(math.sin(z),math.cos(z),0),(0,0,1)))
    return rz@ry@rx

def vertices(e):
    if e.get('type')=='mesh':
        origin=Vector(e.get('origin',[0,0,0]));rot=rotation(e.get('rotation',[0,0,0]))
        return [origin+rot@Vector(p) for p in e['vertices'].values()]
    a,b,c=e['from']; d,f,g=e['to']; origin=Vector(e['origin'])
    rot=rotation(e.get('rotation',[0,0,0]))
    return [origin+rot@(Vector(p)-origin) for p in
            [(a,b,c),(d,b,c),(d,f,c),(a,f,c),(a,b,g),(d,b,g),(d,f,g),(a,f,g)]]

def basis(direction):
    normal=Vector(direction).normalized()
    ref_up=UP if abs(normal.dot(UP))<.999 else Vector((0,0,-1))
    right=ref_up.cross(normal).normalized()
    up=normal.cross(right).normalized()
    return right,up,normal

def aim(obj,target):
    right,up,normal=basis(obj.location-Vector(target))
    obj.rotation_euler=Matrix((right,up,normal)).transposed().to_euler()

def texture_material(texture,index,cache):
    source=texture['source']
    if not source.startswith('data:image/png;base64,'):
        raise ValueError('Every texture must embed its PNG: no unresolved external files')
    png=base64.b64decode(source.split(',',1)[1])
    digest=hashlib.sha256(png).hexdigest(); path=cache/(digest+'.png')
    if not path.exists(): path.write_bytes(png)
    image=bpy.data.images.load(str(path),check_existing=True)
    image.colorspace_settings.name='sRGB'
    mat=bpy.data.materials.new('Exact embedded texture '+str(index)); mat.use_nodes=True
    nodes=mat.node_tree.nodes; tex=nodes.new('ShaderNodeTexImage')
    tex.image=image; tex.interpolation='Closest'; tex.extension='EXTEND'
    bsdf=nodes.get('Principled BSDF'); bsdf.inputs['Roughness'].default_value=1
    bsdf.inputs['Specular IOR Level'].default_value=0
    mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
    return mat,digest

def scene_for(data,args,cache):
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for collection in (bpy.data.meshes,bpy.data.cameras,bpy.data.lights,bpy.data.materials):
        for item in list(collection):
            if item.users==0: collection.remove(item)
    scene=bpy.context.scene; scene.render.engine='CYCLES'
    scene.cycles.device='CPU'; scene.cycles.samples=args.samples; scene.cycles.seed=0
    scene.cycles.use_denoising=False; scene.cycles.max_bounces=3
    scene.cycles.diffuse_bounces=2; scene.render.threads_mode='FIXED'
    scene.render.threads=args.threads; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'; scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'; scene.view_settings.look='None'
    scene.view_settings.exposure=0; scene.view_settings.gamma=1
    scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=.25
    if data.get('groups'):
        raise ValueError('Flat source required; group transforms may not be ignored')
    mats=[]; textures=[]
    for i,t in enumerate(data['textures']):
        material,digest=texture_material(t,i,cache); mats.append(material)
        textures.append({'index':i,'png_sha256':digest,
                         'uv_width':t.get('uv_width',data['resolution']['width']),
                         'uv_height':t.get('uv_height',data['resolution']['height'])})
    objects={}; all_vertices={}
    for e in data['elements']:
        assert e.get('type','cube') in ('cube','mesh'), e['name']
        assert not e.get('box_uv',False), e['name']
        assert e.get('inflate',0)==0 and e.get('stretch',[1,1,1])==[1,1,1], e['name']
        if e.get('visibility') is False: raise ValueError('Hidden source element: '+e['name'])
        points=vertices(e); all_vertices[e['name']]=[list(v) for v in points]
        mesh=bpy.data.meshes.new(e['name'])
        is_mesh=e.get('type')=='mesh'
        if is_mesh:
            vertex_keys=list(e['vertices']); index={k:i for i,k in enumerate(vertex_keys)}
            face_names=list(e['faces']); polygons=[tuple(index[k] for k in e['faces'][n]['vertices']) for n in face_names]
        else:
            face_names=list(FACES); polygons=list(FACES.values())
        mesh.from_pydata(points,[],polygons); mesh.update()
        ob=bpy.data.objects.new(e['name'],mesh); bpy.context.collection.objects.link(ob)
        for mat in mats: mesh.materials.append(mat)
        uv=mesh.uv_layers.new(name='Saved integer per-face UV')
        for poly,face_name in zip(mesh.polygons,face_names):
            face=e['faces'][face_name]; assert face.get('rotation',0)==0, (e['name'],face_name)
            tid=face['texture']; assert isinstance(tid,int) and 0<=tid<len(mats)
            texture=data['textures'][tid]
            tw=texture.get('uv_width',data['resolution']['width']); th=texture.get('uv_height',data['resolution']['height'])
            if is_mesh:
                for loop_i,key in zip(poly.loop_indices,face['vertices']):
                    uu,vv=face['uv'][key]; uv.data[loop_i].uv=(uu/tw,1-vv/th)
            else:
                u0,v0,u1,v1=face['uv']
                coords=((u0/tw,1-v0/th),(u1/tw,1-v0/th),(u1/tw,1-v1/th),(u0/tw,1-v1/th))
                for loop_i,corner in zip(poly.loop_indices,UV_CORNERS[face_name]): uv.data[loop_i].uv=coords[corner]
            poly.material_index=tid; poly.use_smooth=False
        objects[e['name']]=ob
    for name,loc,power,size in LIGHTS:
        light=bpy.data.lights.new(name,'AREA'); light.energy=power; light.shape='DISK'; light.size=size
        ob=bpy.data.objects.new(name,light); bpy.context.collection.objects.link(ob)
        ob.location=loc; aim(ob,(0,15,0))
    cd=bpy.data.cameras.new('Documented common camera'); cd.clip_start=.01; cd.clip_end=2000
    camera=bpy.data.objects.new('Camera',cd); bpy.context.collection.objects.link(camera); scene.camera=camera
    return scene,camera,objects,all_vertices,textures

def view_spec(view,job):
    config={'name':view} if isinstance(view,str) else dict(view)
    name=config['name']; wide=job.get('wide',job.get('pose') in ('open','T','tpose'))
    play=re.fullmatch(r'play([0-9]+(?:\.[0-9]+)?)',name)
    if play:
        distance=float(play.group(1))
        defaults={'name':name,'projection':'perspective','width':960,'height':540,
                  'direction':(0,0,-1),'center':(0,16,0),'distance_m':distance,
                  'distance_definition':'horizontal distance to target XZ',
                  'camera_y_u':25.6,'horizontal_fov_degrees':70,'ground':True}
    else:
        defaults={'name':name,'projection':'orthographic','width':1080 if wide else 600,
                  'height':900,'direction':DIRECTIONS.get(name,(0,0,-1)),
                  'center':(0,16,0),'span':36.0,'ground':False}
    defaults.update(config)
    return defaults

def add_ground():
    mat=bpy.data.materials.new('Reference floor Y=0'); mat.diffuse_color=(.80,.83,.85,1)
    mat.use_nodes=True; bsdf=mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=(.80,.83,.85,1); bsdf.inputs['Roughness'].default_value=1
    bsdf.inputs['Specular IOR Level'].default_value=0
    mesh=bpy.data.meshes.new('Reference floor'); extent=800
    mesh.from_pydata([(-extent,0,-extent),(-extent,0,extent),(extent,0,extent),(extent,0,-extent)],[],[(0,1,2,3)])
    mesh.update(); ob=bpy.data.objects.new('Reference floor (not part of model)',mesh)
    bpy.context.collection.objects.link(ob); mesh.materials.append(mat)
    return ob

def add_seat_helper(spec):
    """Separate reference seat; never added to body geometry or box counts."""
    y=float(spec['y']); width=float(spec['half_width'])
    z0=float(spec['z_min']); z1=float(spec['z_max'])
    assert width>0 and z1>z0
    mat=bpy.data.materials.new('Seat measurement reference'); mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=(.28,.45,.52,1)
    bsdf.inputs['Roughness'].default_value=1; bsdf.inputs['Specular IOR Level'].default_value=0
    mesh=bpy.data.meshes.new('Reference seat surface')
    mesh.from_pydata([(-width,y,z0),(-width,y,z1),(width,y,z1),(width,y,z0)],[],[(0,1,2,3)])
    mesh.update(); ob=bpy.data.objects.new('Reference seat (not a body element)',mesh)
    bpy.context.collection.objects.link(ob); mesh.materials.append(mat)
    return ob

def project_point(point,camera,spec):
    rel=Vector(point)-camera.location; right,up,normal=basis(camera.location-Vector(spec['center']))
    cx=rel.dot(right); cy=rel.dot(up); depth=-rel.dot(normal)
    width,height=spec['width'],spec['height']
    if spec['projection']=='orthographic':
        half_h=spec['span']/2; half_w=half_h*width/height
    else:
        half_w=depth*math.tan(math.radians(spec['horizontal_fov_degrees'])/2); half_h=half_w*height/width
    return [(cx/half_w+1)*width/2,(1-cy/half_h)*height/2,depth]

def render_job(job,args,out,cache,previous):
    path=Path(job['model_path']); path=path if path.is_absolute() else REPO/path
    data=json.loads(path.read_text()); digest=sha256(path)
    specs=[view_spec(v,job) for v in job.get('views',['front','side','back','oblique'])]
    config_digest=hashlib.sha256(json.dumps({'specs':specs,'samples':args.samples,
        'script_sha256':sha256(__file__),'seat_helper':job.get('seat_helper')},sort_keys=True).encode()).hexdigest()
    row={'id':job['id'],'model_path':str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path),
         'source_sha256':digest,'configuration_sha256':config_digest,'element_count':len(data['elements']),
         'views':{},'seat_helper':job.get('seat_helper'),
         'seat_helper_role':'separate measurement reference, excluded from body geometry and element count' if job.get('seat_helper') else None}
    old=previous.get(job['id'],{})
    reusable=old.get('source_sha256')==digest and old.get('configuration_sha256')==config_digest
    to_render=[]
    for spec in specs:
        name=spec['name']; existing=old.get('views',{}).get(name)
        if args.resume and reusable and existing and (out/existing['image']).exists() and sha256(out/existing['image'])==existing['image_sha256']:
            row['views'][name]=existing
        else: to_render.append(spec)
    if not to_render:
        row['textures']=old.get('textures',[]); return row
    scene,camera,objects,all_vertices,textures=scene_for(data,args,cache)
    row['textures']=textures; ground=add_ground()
    seat_reference=add_seat_helper(job['seat_helper']) if job.get('seat_helper') else None
    for spec in to_render:
        name=spec['name']; selected=spec.get('selected_names',list(objects))
        if not set(selected)<=set(objects): raise ValueError('Unknown selected_names')
        for n,ob in objects.items(): ob.hide_render=n not in selected
        ground.hide_render=not spec.get('ground',False)
        width,height=spec['width'],spec['height']; scene.render.resolution_x=width; scene.render.resolution_y=height
        direction=Vector(spec['direction']).normalized(); center=Vector(spec['center'])
        if spec['projection']=='orthographic':
            camera.data.type='ORTHO'; camera.data.ortho_scale=spec['span']*max(width/height,1)
            camera.location=center+direction*100
        else:
            camera.data.type='PERSP'; camera.data.sensor_fit='HORIZONTAL'; camera.data.sensor_width=36
            camera.data.lens=36/(2*math.tan(math.radians(spec['horizontal_fov_degrees'])/2))
            horizontal=Vector((direction.x,0,direction.z))
            if horizontal.length < 1e-8: raise ValueError('Perspective direction needs nonzero XZ')
            horizontal.normalize()
            camera.location=Vector((center.x+horizontal.x*spec['distance_m']*16,
                                    spec.get('camera_y_u',25.6),
                                    center.z+horizontal.z*spec['distance_m']*16))
        aim(camera,center); filename=job['id']+'__'+name+'.png'
        scene.render.filepath=str(out/filename); start=time.monotonic(); bpy.ops.render.render(write_still=True)
        projected=[project_point(v,camera,spec) for n in selected for v in all_vertices[n]]
        mins=[min(p[i] for p in projected) for i in range(2)]; maxs=[max(p[i] for p in projected) for i in range(2)]
        clipped=sum(p[0]<0 or p[0]>width or p[1]<0 or p[1]>height or p[2]<=0 for p in projected)
        row['views'][name]={**spec,'image':filename,'image_sha256':sha256(out/filename),
          'camera_position_u':list(camera.location),'camera_rotation_radians':list(camera.rotation_euler),
          'selected_names':selected,'projected_bbox_px':[mins[0],mins[1],maxs[0],maxs[1]],
          'clipped_vertex_count':clipped,'floor_origin_px':project_point((0,0,0),camera,spec)[:2],
          'pixels_per_u_vertical':height/spec['span'] if spec['projection']=='orthographic' else None,
          'render_seconds':round(time.monotonic()-start,3)}
        print('VIEW_COMPLETE',job['id'],name,'seconds',row['views'][name]['render_seconds'],flush=True)
    if sha256(path)!=digest: raise RuntimeError('Source changed during render: '+str(path))
    return row

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',type=Path); parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--samples',type=int,default=8); parser.add_argument('--threads',type=int,default=8)
    parser.add_argument('--pilot',action='store_true'); parser.add_argument('--only',nargs='*')
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if args.pilot:
        base='docs/experience-design/design-person/01-01/roughs/b-m2-b-f2'
        jobs=[{'id':code+'-source','model_path':base+'/'+version+'/models/LifeRP_'+code+'_relaxed_down_plain_'+version+'.bbmodel',
               'views':['front','side'],'pose':'relaxed_down'} for code,version in [('B-M2','v16'),('B-F2','v17')]]
    elif args.input:
        jobs=json.loads(args.input.read_text())['jobs']
    else: parser.error('Supply --input or --pilot')
    if args.only: jobs=[j for j in jobs if j['id'] in args.only]
    if len({j['id'] for j in jobs})!=len(jobs): raise ValueError('Duplicate job IDs')
    for j in jobs:
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',j['id']): raise ValueError('Unsafe job ID')
    out=args.output.resolve(); out.mkdir(parents=True,exist_ok=True)
    cache=Path(tempfile.gettempdir())/'liferp-body-r1-render-textures'; cache.mkdir(exist_ok=True)
    manifest_path=out/'render-manifest.json'; previous={}
    if manifest_path.exists(): previous={r['id']:r for r in json.loads(manifest_path.read_text()).get('models',[])}
    manifest={'edition':'P01-01-BODY-R5','source_geometry':'Saved bbmodel cubes and explicit MeshFace topology, using original transforms; no inferred or smoothed surfaces.',
      'coordinate_system':{'up':'+Y','front':'-Z','unit':'1 block = 1 m = 16 u','floor_y_u':0},
      'renderer':{'application':'Blender','version':bpy.app.version_string,'engine':'Cycles CPU',
                  'samples':args.samples,'seed':0,'denoising':False,'threads':args.threads,'script_sha256':sha256(__file__)},
      'light_rig':LIGHTS,'world_strength':.25,'texture_filter':'Closest / nearest',
      'display':'Uniform source textures under common lighting. Ground plane is a marked reference, never a body element.',
      'orthographic':{'vertical_span_u':36,'center_u':[0,16,0],'height_px':900,'pixels_per_u':25},
      'perspective':{'horizontal_fov_degrees':70,'frame_px':[960,540],'camera_height_m':1.6,
         'target_height_m':1.0,'range':'Horizontal distance 2, 4 and 8 m to target XZ, aiming at Y=16u from Y=25.6u. Framing stays fixed; clipping is reported, never zoomed away.'},
      'uv_corner_indices':UV_CORNERS,'models':list(previous.values())}
    records=previous.copy()
    for job in jobs:
        records[job['id']]=render_job(job,args,out,cache,previous)
        manifest['models']=list(records.values()); manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print('RENDER_FINISHED',len(jobs),'jobs',out,flush=True)

if __name__=='__main__': main()
