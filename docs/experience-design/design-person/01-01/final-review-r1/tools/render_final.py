#!/usr/bin/env python3
"""Final-review orthographic renderer of saved BBModel cubes and their real UVs.

Geometry and visibility use inverse-transform ray/slab intersections. Texture
orientation matches the previously saved R5 Blender UV_CORNERS contract. Lights
are deterministic and identical for every final-review comparison. Nothing is
rounded, filled, smoothed, bevelled or moved by the renderer.

Python API: render_model(path, output, view, variant='plain', supersample=1)
CLI: python render_final.py --input data/render-jobs.json --output renders
Job: {id, model_path, views:["front", {name,direction,center,span,width,height,
selected_names}], variant:"plain"}. Paths are repository-relative or absolute.
"""
from __future__ import annotations
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
import argparse, base64, hashlib, io, json, math, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
EPSILON=1e-5
CLAY_LINEAR=np.array([.57,.59,.60])
AMBIENT=.38
FACES={'north':(0,3,2,1),'south':(4,5,6,7),'west':(0,4,7,3),
       'east':(1,2,6,5),'down':(0,1,5,4),'up':(3,7,6,2)}
UV_CORNERS={'north':(2,1,0,3),'south':(3,2,1,0),'west':(3,2,1,0),
            'east':(2,1,0,3),'down':(3,2,1,0),'up':(0,3,2,1)}
DIRECTIONS={'front':[0,0,-1],'side':[1,0,0],'back':[0,0,1],
            'oblique':[.65,.12,-1],'under':[.70,-.50,-1],
            'top':[0,1,0]}

def disk_samples(count,radius):
    angle=math.pi*(3-math.sqrt(5))
    return [[radius*math.sqrt((i+.5)/count)*math.cos(i*angle),
             radius*math.sqrt((i+.5)/count)*math.sin(i*angle)] for i in range(count)]

LIGHTS=[{'name':'Key','direction':[-35,39.8,-44.9],'strength':.57,'samples_disk':disk_samples(8,.16)},
        {'name':'Fill','direction':[45,7.8,-14.9],'strength':.20,'samples_disk':disk_samples(2,.18)},
        {'name':'Rim','direction':[10,26.8,42.1],'strength':.23,'samples_disk':disk_samples(2,.18)}]

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def normalize(x):
    x=np.asarray(x,dtype=float);return x/np.linalg.norm(x)
def rotation(values):
    x,y,z=np.radians(values);sx,cx=np.sin(x),np.cos(x);sy,cy=np.sin(y),np.cos(y);sz,cz=np.sin(z),np.cos(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def local_vertices(e):
    a,b,c=e['from'];d,f,g=e['to']
    return np.array([(a,b,c),(d,b,c),(d,f,c),(a,f,c),(a,b,g),(d,b,g),(d,f,g),(a,f,g)],float)
def points(e):
    p=np.array(e.get('origin',[0,0,0]));return (local_vertices(e)-p)@rotation(e.get('rotation',[0,0,0])).T+p
def camera_basis(direction):
    n=normalize(direction);up=np.array([0.,1.,0.]) if abs(n[1])<.999 else np.array([0.,0.,-1.])
    r=normalize(np.cross(up,n));return r,np.cross(n,r),n

def cubes_for(model,selected=None):
    if model.get('groups'):raise ValueError('Non-flat hierarchy: group transforms must be evaluated explicitly')
    selected=set(selected) if selected is not None else {e['name'] for e in model['elements']}
    result=[]
    for e in model['elements']:
        if e['name'] not in selected:continue
        if e.get('type','cube')!='cube':raise ValueError('Exact cube renderer received mesh: '+e['name'])
        if e.get('inflate',0)!=0 or e.get('stretch',[1,1,1])!=[1,1,1] or e.get('rescale',False):raise ValueError('Unsupported shape transform')
        if not e.get('visibility',True):raise ValueError('Hidden comparison geometry')
        if len(e['faces'])!=6:raise ValueError('Cube must have six saved faces')
        c={'name':e['name'],'low':np.array(e['from'],float),'high':np.array(e['to'],float),
           'pivot':np.array(e['origin'],float),'rotation':rotation(e.get('rotation',[0,0,0])),
           'element':e,'vertices':points(e)}
        result.append(c)
    if len(result)!=len(selected):raise ValueError('Unknown selected_names')
    return result

def slab(origins,direction,cube,primary=False):
    mat=cube['rotation'];orig=(origins-cube['pivot'])@mat+cube['pivot'];dire=direction@mat
    near=np.full(len(orig),-np.inf);far=np.full(len(orig),np.inf);axis=np.zeros(len(orig),np.int8);valid=np.ones(len(orig),bool)
    for k in range(3):
        if abs(dire[k])<1e-13:
            valid&=(orig[:,k]>=cube['low'][k]-1e-12)&(orig[:,k]<=cube['high'][k]+1e-12);continue
        a=(cube['low'][k]-orig[:,k])/dire[k];b=(cube['high'][k]-orig[:,k])/dire[k]
        lo=np.minimum(a,b);hi=np.maximum(a,b);axis[lo>near]=k
        near=np.maximum(near,lo);far=np.minimum(far,hi)
    valid&=(far>=np.maximum(near,0))&(far>EPSILON/10)
    if not primary:return valid
    valid&=near>=0;norm=np.zeros((len(orig),3));norm[np.arange(len(orig)),axis]=-np.sign(dire[axis])
    return np.where(valid,near,np.inf),norm@mat.T

def light_samples(light):
    n=normalize(light['direction']);r=normalize(np.cross([0.,1.,0.] if abs(n[1])<.99 else [1.,0.,0.],n));u=np.cross(n,r)
    return [normalize(n+x*r+y*u) for x,y in light['samples_disk']]

def brightness_at(p,n,cubes):
    brightness=np.full(len(p),AMBIENT);origin=p+n*EPSILON
    for light in LIGHTS:
        samples=light_samples(light)
        for direction in samples:
            cosine=np.maximum(n@direction,0);eligible=cosine>0
            if not eligible.any():continue
            sub=origin[eligible];blocked=np.zeros(len(sub),bool)
            for cube in cubes:blocked|=slab(sub,direction,cube)
            add=np.zeros(len(p));add[eligible]=cosine[eligible]*(~blocked)
            brightness+=add*light['strength']/len(samples)
    return brightness

def textures_for(model):
    textures=[]
    for t in model['textures']:
        source=t['source']
        if not source.startswith('data:image/png;base64,'):raise ValueError('Embedded PNG required')
        data=base64.b64decode(source.split(',',1)[1]);im=Image.open(io.BytesIO(data)).convert('RGBA')
        uvw=t.get('uv_width',model['resolution']['width']);uvh=t.get('uv_height',model['resolution']['height'])
        if im.size!=(uvw,uvh):raise ValueError('Texture pixels and UV extent must agree in this review')
        textures.append({'pixels':np.asarray(im),'sha256':hashlib.sha256(data).hexdigest(),'size':[uvw,uvh]})
    return textures

def uv_pixels(cube,positions,normal,textures,variant):
    """Sample real, possibly flipped, face UVs with the saved per-face winding."""
    e=cube['element'];p=(positions-cube['pivot'])@cube['rotation']+cube['pivot']
    ln=normal@cube['rotation'];axis=np.argmax(np.abs(ln),axis=1);sign=ln[np.arange(len(p)),axis]>0
    rgba=np.zeros((len(p),4));verts=local_vertices(e)
    for face,fi in FACES.items():
        ax,sg={'west':(0,False),'east':(0,True),'down':(1,False),'up':(1,True),'north':(2,False),'south':(2,True)}[face]
        ix=(axis==ax)&(sign==sg)
        if not ix.any():continue
        f=e['faces'][face];rot=f.get('rotation',0)
        if rot not in (0,90,180,270):raise ValueError('Unsupported UV rotation')
        corners=verts[list(fi)];u=corners[1]-corners[0];v=corners[3]-corners[0]
        rel=p[ix]-corners[0];a=np.clip(rel@u/np.dot(u,u),0,1);b=np.clip(rel@v/np.dot(v,v),0,1)
        u0,v0,u1,v1=f['uv'];rect=np.array([[u0,v0],[u1,v0],[u1,v1],[u0,v1]],float)
        order=np.roll(np.asarray(UV_CORNERS[face]),-rot//90);uv=rect[order]
        q=uv[0]+a[:,None]*(uv[1]-uv[0])+b[:,None]*(uv[3]-uv[0])
        # Values on a face edge belong to the last texel of that face, not padding.
        lo=np.minimum([u0,v0],[u1,v1]);hi=np.maximum([u0,v0],[u1,v1])
        q=np.minimum(np.maximum(q,lo+1e-9),hi-1e-9);xy=np.floor(q).astype(int)
        tex=textures[f['texture']];W,H=tex['size']
        if (xy[:,0]<0).any() or (xy[:,0]>=W).any() or (xy[:,1]<0).any() or (xy[:,1]>=H).any():raise ValueError('Actual UV outside texture')
        col=tex['pixels'][xy[:,1],xy[:,0]].astype(float)/255
        if variant in ('checker','line'):
            if variant=='checker':value=np.where((xy[:,0]+xy[:,1])%2,.86,.20)
            else:value=np.where((xy[:,0]==int(lo[0]))|(xy[:,1]==int(lo[1])),.20,.86)
            col[:,:3]=value[:,None]
        rgba[ix]=col
    rgb=rgba[:,:3];linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    return linear,rgba[:,3]

def view_spec(view,model=None):
    v={'name':view} if isinstance(view,str) else dict(view)
    name=v['name'];defaults={'name':name,'direction':DIRECTIONS.get(name,DIRECTIONS['front']),
        'center':[0,16,0],'span':36.,'width':600,'height':900}
    # Aliases make the fixed camera explicit to callers.
    if 'camera_center' in v:v['center']=v.pop('camera_center')
    if 'ortho_height' in v:v['span']=v.pop('ortho_height')
    defaults.update(v)
    if model is not None:defaults.setdefault('selected_names',[e['name'] for e in model['elements']])
    return defaults

def render_model(model_path,output_path,view,variant='plain',supersample=1):
    path=Path(model_path);path=path if path.is_absolute() else REPO/path
    output=Path(output_path);output.parent.mkdir(parents=True,exist_ok=True)
    model=read(path);digest=sha(path);v=view_spec(view,model)
    inputs={'model_sha256':digest,'renderer_sha256':sha(__file__),'view':v,'variant':variant,'supersample':supersample}
    record_path=output.with_suffix('.json')
    if output.exists() and record_path.exists():
        old=read(record_path)
        if old.get('inputs')==inputs and old['image_sha256']==sha(output):return old
    if variant not in ('plain','texture','checker','line'):raise ValueError('Unknown variant')
    cubes=cubes_for(model,v['selected_names']);textures=textures_for(model)
    width,height=int(v['width']),int(v['height']);rw,rh=width*supersample,height*supersample
    right,up,n=camera_basis(v['direction']);center=np.array(v['center'],float);camera=center+100*n;ray=-n
    span=float(v['span']);frame=np.zeros((rw*rh,4),np.uint8);visible_total=0;start=time.monotonic()
    for first in range(0,rw*rh,80000):
        index=np.arange(first,min(first+80000,rw*rh));sx=((index%rw+.5)/rw-.5)*span*width/height;sy=(.5-(index//rw+.5)/rh)*span
        origins=camera+sx[:,None]*right+sy[:,None]*up;distance=np.full(len(index),np.inf);normals=np.zeros((len(index),3));ids=np.full(len(index),-1,int)
        for ci,cube in enumerate(cubes):
            # Screen bounding box is a conservative primary-ray accelerator.
            pp=cube['vertices']-center;px=pp@right;py=pp@up
            selected=(sx>=px.min()-1e-9)&(sx<=px.max()+1e-9)&(sy>=py.min()-1e-9)&(sy<=py.max()+1e-9)
            if not selected.any():continue
            ix=np.flatnonzero(selected);dist,norm=slab(origins[ix],ray,cube,True);near=dist<distance[ix]-1e-10;ii=ix[near]
            distance[ii]=dist[near];normals[ii]=norm[near];ids[ii]=ci
        visible=np.isfinite(distance)
        if not visible.any():continue
        pos=origins[visible]+distance[visible,None]*ray;norm=normals[visible];brightness=brightness_at(pos,norm,cubes)
        if variant=='plain':base=np.tile(CLAY_LINEAR,(len(pos),1));alpha=np.ones(len(pos))
        else:
            base=np.zeros((len(pos),3));alpha=np.zeros(len(pos));visible_ids=ids[visible]
            for ci,cube in enumerate(cubes):
                ix=visible_ids==ci
                if ix.any():base[ix],alpha[ix]=uv_pixels(cube,pos[ix],norm[ix],textures,variant)
        linear=np.clip(base*brightness[:,None],0,1);rgb=np.where(linear<=.0031308,linear*12.92,1.055*linear**(1/2.4)-.055)
        frame[index[visible],:3]=np.round(rgb*255).astype(np.uint8);frame[index[visible],3]=np.round(alpha*255).astype(np.uint8);visible_total+=int(visible.sum())
    im=Image.fromarray(frame.reshape((rh,rw,4)),'RGBA')
    if supersample!=1:im=im.resize((width,height),Image.Resampling.BOX)
    im.save(output,optimize=True)
    allp=np.concatenate([c['vertices'] for c in cubes])-center
    px=(allp@right/(span*width/height)+.5)*width;py=(.5-allp@up/span)*height
    floor=np.array([0.,0.,0.])-center
    record={'inputs':inputs,'image':output.name,'image_sha256':sha(output),'model_path':str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path),
      'projection':'orthographic','camera_position_u':camera.tolist(),'pixels_per_u_vertical':height/span,'selected_names':v['selected_names'],
      'projected_bbox_px':[float(px.min()),float(py.min()),float(px.max()),float(py.max())],
      'clipped_vertex_count':int(((px<0)|(px>width)|(py<0)|(py>height)).sum()),
      'floor_origin_px':[(float(floor@right)/(span*width/height)+.5)*width,(.5-float(floor@up)/span)*height],
      'visible_subpixels':visible_total,'textures':[{'sha256':t['sha256'],'size':t['size']} for t in textures],
      'render_seconds':round(time.monotonic()-start,3),'exact_saved_cube_geometry':True,'image_retouching':False,
      'texture_filter':'nearest; actual saved per-face UV winding','light_rig':LIGHTS,'ambient':AMBIENT,'variant':variant}
    if sha(path)!=digest:raise RuntimeError('Source changed during rendering')
    record_path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    return record

def work(task):
    job,view,out,ss=task;name=view if isinstance(view,str) else view['name'];dest=Path(out)/(job['id']+'__'+name+'.png')
    result=render_model(job['model_path'],dest,view,job.get('variant','plain'),ss)
    print(json.dumps({'image':dest.name,'seconds':result['render_seconds']}),flush=True)
    return {'id':job['id'],'view':name,**result}

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,default=HERE/'renders');p.add_argument('--workers',type=int,default=3);p.add_argument('--supersample',type=int,default=1);p.add_argument('--ids',default='')
    a=p.parse_args();jobs=read(a.input)['jobs'];jobs=[j for j in jobs if not a.ids or j['id'] in a.ids.split(',')];a.output.mkdir(parents=True,exist_ok=True)
    tasks=[(j,v,str(a.output),a.supersample) for j in jobs for v in j.get('views',['front','side','back','oblique'])]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:records=list(pool.map(work,tasks))
    manifest={'edition':'P01-01-FINAL-REVIEW-R1','renderer_sha256':sha(__file__),'source_geometry':'Exact original saved cuboids; no geometry change',
      'light_rig':LIGHTS,'ambient':AMBIENT,'unit':'1 block = 1 m = 16 u','records':records}
    (a.output/'render-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print('RENDER_FINISHED',len(records),flush=True)

if __name__=='__main__':main()
