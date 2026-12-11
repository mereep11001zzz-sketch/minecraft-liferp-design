#!/usr/bin/env python3
"""Render the exact union surface of the six torso solids for plain comparison.

The BBModel files remain separate, unmodified cubes. Removing internal and
coincident faces from the temporary render mesh prevents coplanar self-shadow
artifacts. UNION adds no points outside the input solids and fills no real gaps.
Both current and candidate use this same operation, camera and light rig.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parents[1]
P01=HERE.parent.parent
spec=importlib.util.spec_from_file_location('saved_cube_renderer',P01/'body-r5/tools/render_models.py')
renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)
original_scene=renderer.scene_for
union_records=[]
NAMES=['chest','abdomen','pelvis','neck','breast_R','breast_L']

def scene_for(data,args,cache):
    scene,camera,objects,vertices,textures=original_scene(data,args,cache)
    source=[p for n in NAMES for p in vertices[n]]
    bounds_before=[[min(p[k] for p in source) for k in range(3)],
                   [max(p[k] for p in source) for k in range(3)]]
    target=objects['chest']
    bpy.context.view_layer.objects.active=target
    for n in NAMES[1:]:
        operand=objects[n]
        mod=target.modifiers.new('Exact union / '+n,'BOOLEAN')
        mod.operation='UNION';mod.solver='EXACT';mod.object=operand
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(operand,do_unlink=True)
    for n in NAMES:objects[n]=target
    points=[list(v.co) for v in target.data.vertices]
    bounds_after=[[min(p[k] for p in points) for k in range(3)],
                  [max(p[k] for p in points) for k in range(3)]]
    deviation=max(abs(a-b) for aa,bb in zip(bounds_before,bounds_after) for a,b in zip(aa,bb))
    if deviation>1e-5:raise ValueError('Temporary union changed source bounds')
    union_records.append({'model_name':data['name'],'input_solids':NAMES,
      'operation':'Blender Boolean UNION / EXACT / temporary rendering surface only',
      'bounds_before_u':bounds_before,'bounds_after_u':bounds_after,
      'max_bounds_deviation_u':deviation,'mesh_vertices':len(points),
      'mesh_faces':len(target.data.polygons),'editable_model_modified':False})
    return scene,camera,objects,vertices,textures

renderer.scene_for=scene_for
renderer.main()
argv=sys.argv[sys.argv.index('--')+1:]
out=Path(argv[argv.index('--output')+1]).resolve()
path=out/'render-manifest.json';manifest=json.loads(path.read_text())
manifest['renderer_source_edition']=manifest['edition']
manifest['edition']='P01-01-BUST-CONNECTION-v03'
manifest['source_geometry']='Exact union of six saved torso cube solids for visibility; remaining cubes unchanged. No source edits, added filler, bevel, smoothing, remesh or inferred geometry.'
manifest['render_surface_operation']=union_records
manifest['render_wrapper_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
manifest['unused_renderer_defaults']={k:manifest.pop(k) for k in ['orthographic','perspective']}
manifest['comparison_camera']={'vertical_span_u':10.8,'center_u':[0,18.2,-.1],
 'frame_px':[1000,1000],'note':'Same per-view camera for both bodies; neck through pelvis shown. Whole-body views keep all29 source elements.'}
path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('EXACT_UNION_SURFACE_FINISHED',len(union_records),flush=True)
