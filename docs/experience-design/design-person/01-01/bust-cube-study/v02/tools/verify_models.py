#!/usr/bin/env python3
"""Independently inspect saved v02 specimens; never builds or rewrites a model.

The verifier uses scalar successive rotations, actual cube edge/plane crossings,
polygon clipping, and direct comparisons with fixed Git source bytes.  It does
not import build_models.py.  Expected diagnostic geometry failures are reported
as EXPECTED_FAIL, never converted to geometry passes or visual acceptance.
"""
from __future__ import annotations
import base64
import csv
import hashlib
import io
import json
import math
import subprocess
from pathlib import Path
from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
P01 = STUDY.parent.parent
REPO = next(p for p in STUDY.parents if (p / '.git').exists())
BASE = '744a28c4ea47c4e8d810d9d87fa2bb280452db1f'
R5_BASE = '7d661358c497f54c7fb5433826ce6929d6701178'
TOL = 1e-8
EDITION = 'P01-01-BUST-PIVOT-v02'
SOURCES = {'standard': 'F-bust-small', 'lean': 'F-lean-bust-small',
           'thin': 'F-thin-bust-small', 'thinlean': 'F-thinlean-edge-zero'}
EXPECTED_FAILURES = {
    'lower60-rejected': ['top_margin_u'],
    'lean-lower40': ['back_margin_u'],
    'lean-outward10': ['back_margin_u'],
    'thin-lower40': ['back_margin_u'],
}
EDGES = [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),
         (0,4),(1,5),(2,6),(3,7)]
X_EDGES = [(0,1),(3,2),(4,5),(7,6)]
FACE_NAMES = {'north','south','east','west','up','down'}


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def element_map(model):
    return {e['name']: e for e in model['elements']}


def add(a,b):
    return [x+y for x,y in zip(a,b)]


def sub(a,b):
    return [x-y for x,y in zip(a,b)]


def rotate_axis(v, axis, degrees):
    x,y,z = v
    t=math.radians(degrees); c=math.cos(t); s=math.sin(t)
    if axis == 0: return [x,c*y-s*z,s*y+c*z]
    if axis == 1: return [c*x+s*z,y,-s*x+c*z]
    return [c*x-s*y,s*x+c*y,z]


def rotate(v, angles, inverse=False):
    axes = (2,1,0) if inverse else (0,1,2)
    result=list(v)
    for axis in axes:
        result=rotate_axis(result,axis,-angles[axis] if inverse else angles[axis])
    return result


def raw_vertices(e):
    x0,y0,z0=e['from']; x1,y1,z1=e['to']
    return [[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],
            [x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]]


def world_vertices(e):
    origin=e.get('origin',[0,0,0]); angles=e.get('rotation',[0,0,0])
    return [add(origin,rotate(sub(v,origin),angles)) for v in raw_vertices(e)]


def maximum_difference(a,b):
    if len(a)!=len(b): return float('inf')
    return max((abs(x-y) for p,q in zip(a,b) for x,y in zip(p,q)),default=0.)


def point_in_cube(point,e):
    local=add(e['origin'],rotate(sub(point,e['origin']),e.get('rotation',[0,0,0]),True))
    return all(lo-TOL <= x <= hi+TOL for x,lo,hi in zip(local,e['from'],e['to']))


def unique(points):
    out=[]
    for p in points:
        if not any(max(abs(a-b) for a,b in zip(p,q)) < 1e-9 for q in out): out.append(p)
    return out


def plane_polygon(points,axis,value):
    """True intersections of all twelve saved cube edges with one plane."""
    hits=[]
    for i,j in EDGES:
        a,b=points[i],points[j]; da=a[axis]-value; db=b[axis]-value
        if abs(da)<TOL: hits.append(a[:])
        if abs(db)<TOL: hits.append(b[:])
        if da*db < 0:
            t=-da/(db-da)
            hits.append([x+t*(y-x) for x,y in zip(a,b)])
    hits=unique(hits)
    remain=[i for i in range(3) if i!=axis]
    if len(hits)<3: return []
    center=[sum(p[k] for p in hits)/len(hits) for k in range(3)]
    hits.sort(key=lambda p:math.atan2(p[remain[1]]-center[remain[1]],p[remain[0]]-center[remain[0]]))
    return [[p[k] for k in remain] for p in hits]


def clip_axis(poly,axis,bound,keep_greater):
    if not poly:return []
    out=[]
    def inside(p): return p[axis]>=bound-TOL if keep_greater else p[axis]<=bound+TOL
    previous=poly[-1]; prev_ok=inside(previous)
    for current in poly:
        current_ok=inside(current)
        if current_ok != prev_ok:
            t=(bound-previous[axis])/(current[axis]-previous[axis])
            out.append([a+t*(b-a) for a,b in zip(previous,current)])
        if current_ok: out.append(current[:])
        previous=current;prev_ok=current_ok
    return unique(out)


def polygon_area(poly):
    if len(poly)<3:return 0.
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1])))/2


def contact_metrics(points,chest,pivot_x):
    front=chest['from'][2]
    raw=plane_polygon(points,2,front)
    clipped=raw
    for axis in (0,1):
        clipped=clip_axis(clipped,axis,chest['from'][axis],True)
        clipped=clip_axis(clipped,axis,chest['to'][axis],False)
    side_section=plane_polygon(points,0,pivot_x)
    center_hits=[]
    for a,b in zip(clipped,clipped[1:]+clipped[:1]):
        if abs(a[0]-pivot_x)<TOL:center_hits.append(a[1])
        if (a[0]-pivot_x)*(b[0]-pivot_x)<0:
            center_hits.append(a[1]+(b[1]-a[1])*(pivot_x-a[0])/(b[0]-a[0]))
    center_hits=sorted(set(round(y,12) for y in center_hits))
    return {'plane_z_u':front,'unclipped_contact_polygon_xy_u':raw,
            'actual_chest_contact_polygon_xy_u':clipped,
            'contact_area_u2':polygon_area(clipped),
            'root_width_u':max((p[0] for p in clipped),default=0)-min((p[0] for p in clipped),default=0),
            'contact_lower_y_u':min((p[1] for p in clipped),default=None),
            'contact_upper_y_u':max((p[1] for p in clipped),default=None),
            'centerline_x_u':pivot_x,'centerline_contact_y_u':center_hits,
            'actual_side_section_yz_u':side_section,
            'method':'十二辺の実交差点から胸郭前面の断面を作り、胸郭の前面長方形でクリップ。幅はその接触多角形のX範囲。'}


def breast_metrics(e,chest):
    vertices=world_vertices(e)
    low=[min(p[i] for p in vertices) for i in range(3)]
    high=[max(p[i] for p in vertices) for i in range(3)]
    edge_indices=min(X_EDGES,key=lambda ij:(vertices[ij[0]][2]+vertices[ij[1]][2])/2)
    edge=[vertices[i] for i in edge_indices]
    margins={'left_margin_u':low[0]-chest['from'][0],
             'right_margin_u':chest['to'][0]-high[0],
             'bottom_margin_u':low[1]-chest['from'][1],
             'top_margin_u':chest['to'][1]-high[1],
             'back_margin_u':chest['to'][2]-high[2]}
    contact=contact_metrics(vertices,chest,e['origin'][0])
    checks={'two_point_foremost_ridge_horizontal':abs(edge[0][1]-edge[1][1])<TOL,
            'pivot_inside_chest':point_in_cube(e['origin'],chest),
            'pivot_inside_cube':point_in_cube(e['origin'],e),
            'all_nonfront_bounds_inside_chest':min(margins.values())>=-TOL,
            'positive_projection':chest['from'][2]-low[2]>TOL,
            'positive_actual_chest_contact_area':contact['contact_area_u2']>TOL}
    return {'world_vertices_u':vertices,'world_min_u':low,'world_max_u':high,
            'pivot_u':e['origin'],'rotation_degrees':e['rotation'],
            'projection_u':chest['from'][2]-low[2],
            'front_edge_endpoints_u':edge,
            'front_edge_height_u':sum(p[1] for p in edge)/2,
            'front_edge_delta_y_u':edge[1][1]-edge[0][1],
            'front_edge_delta_z_u':edge[1][2]-edge[0][2],
            'margins':margins,'contact':contact,'geometry_checks':checks,
            'geometry_pass':all(checks.values())}


def expected_world_points(seed,case,side,chest,seed_chest):
    """Rotate baseline WORLD vertices around the requested support point.

    This route never creates new from/to bounds.  It is independent of the
    builder's local-coordinate repivot correction.
    """
    sign=1 if side=='R' else -1
    pars={**case,**case.get('sides',{}).get(side,{})}
    p=[sign*1.4,case.get('pivot_y',20.20),case.get('pivot_z',-1.35)]
    target_angles=[pars.get('pitch',-15.),-sign*pars.get('yaw',0.),0.]
    registration=[sign*pars.get('spacing_delta',0.),0.,chest['from'][2]-seed_chest['from'][2]]
    transformed=[]
    for original in world_vertices(seed):
        local_about_new=rotate(sub(original,p),seed['rotation'],True)
        transformed.append(add(add(p,rotate(local_about_new,target_angles)),registration))
    raw_projection=chest['from'][2]-min(v[2] for v in transformed)
    dz=(raw_projection-pars.get('projection',.64)) if pars.get('equal_projection',True) else 0.
    final=[add(v,[0,0,dz]) for v in transformed]
    return {'vertices':final,'origin':add(add(p,registration),[0,0,dz]),
            'angles':target_angles,'raw_projection_u':raw_projection,
            'z_compensation_u':dz,'thorax_registration_z_u':registration[2]}


def fixed_git_bytes(ref,path):
    relative=str(path.relative_to(REPO))
    return subprocess.check_output(['git','show',ref+':'+relative],cwd=REPO)


def texture_samples(model,breasts):
    images={}
    colors=set(); opaque=True; bounds=True
    for e in breasts:
        for face in e['faces'].values():
            tid=face.get('texture')
            if not isinstance(tid,int) or not 0<=tid<len(model['textures']):return {'ok':False,'reason':'texture index'}
            if tid not in images:
                value=model['textures'][tid]['source']
                if not value.startswith('data:image/png;base64,'):return {'ok':False,'reason':'external texture'}
                images[tid]=Image.open(io.BytesIO(base64.b64decode(value.split(',',1)[1]))).convert('RGBA')
            im=images[tid]; rectangle=face.get('uv',[])
            if len(rectangle)!=4:return {'ok':False,'reason':'UV rectangle'}
            x0,y0,x1,y1=rectangle
            valid=0<=x0<x1<=im.width and 0<=y0<y1<=im.height
            bounds &= valid
            if not valid:continue
            pixels=list(im.crop(tuple(rectangle)).getdata())
            colors.update(pixels);opaque &= all(c[3]==255 for c in pixels)
    return {'ok':bounds and opaque and colors=={(160,160,160,255)},
            'all_faces_within_texture':bounds,'all_samples_opaque':opaque,
            'colors_rgba':[list(v) for v in sorted(colors)]}


def main():
    plan=read(STUDY/'data/case-plan.json')
    checkpoint=read(STUDY/'data/pivot-checkpoint.json')
    recorded=read(STUDY/'data/case-metrics.json')
    cases=[{'id':'pivot-preserved','body':'standard','pitch':-15.,'projection':.64}]+plan['cases']
    records={c['id']:c for c in checkpoint['cases']+recorded['cases']}
    seed_path=P01/'bust-cube-study/v01/models/F-small-cube__measurement.bbmodel'
    seed=read(seed_path);seed_elements=element_map(seed)
    source_hashes=[]; source_models={}
    for body in sorted({c.get('body','standard') for c in cases}):
        p=P01/('body-r5/models/'+SOURCES[body]+'__measurement.bbmodel')
        local=p.read_bytes(); fixed=fixed_git_bytes(R5_BASE,p)
        source_hashes.append({'body':body,'path':str(p.relative_to(REPO)),
                              'fixed_commit':R5_BASE,'sha256':sha_bytes(local),
                              'fixed_sha256':sha_bytes(fixed),'matches_fixed_commit':local==fixed})
        source_models[body]=json.loads(local)
    seed_bytes=seed_path.read_bytes();seed_fixed=fixed_git_bytes(BASE,seed_path)
    protected_paths=[P01/'body-r1',P01/'body-r2',P01/'body-r3',P01/'body-r4',P01/'body-r5',
                     P01/'roughs/b-m2-b-f2/v16',P01/'roughs/b-m2-b-f2/v17',P01/'bust-cube-study/v01']
    diff=subprocess.check_output(['git','diff','--name-only',BASE,'--']+[str(p.relative_to(REPO)) for p in protected_paths],cwd=REPO,text=True)
    global_checks={'fixed_r5_sources_identical':all(x['matches_fixed_commit'] for x in source_hashes),
                   'fixed_v01_seed_identical':seed_bytes==seed_fixed,
                   'protected_source_editions_have_no_git_diff':not diff.strip(),
                   'case_ids_unique':len({c['id'] for c in cases})==len(cases),
                   'exactly_27_saved_models':len(list((STUDY/'models').glob('*.bbmodel')))==len(cases)==27,
                   'all_cases_have_recorded_metrics':set(records)=={c['id'] for c in cases}}
    results=[]; table=[]; total_checks=len(global_checks); unexpected=[]
    for case in cases:
        case_id=case['id'];body=case.get('body','standard'); source=source_models[body]
        original=element_map(source);file=STUDY/'models'/('F-'+case_id+'__measurement.bbmodel')
        data=read(file); saved=element_map(data); chest=saved['chest']
        content=data.copy(); previous=source.copy()
        for key in ('name','model_identifier','elements'):
            content.pop(key,None);previous.pop(key,None)
        nonbreast=[e for e in data['elements'] if not e['name'].startswith('breast_')]
        source_nonbreast=[e for e in source['elements'] if not e['name'].startswith('breast_')]
        checks={'whole_model_has_29_elements':len(data['elements'])==29,
                'all_29_are_cubes':all(e.get('type','cube')=='cube' for e in data['elements']),
                'exactly_27_nonbreast_elements_unchanged':len(nonbreast)==27 and nonbreast==source_nonbreast,
                'non_geometry_metadata_unchanged':content==previous,
                'outliner_unchanged':data['outliner']==source['outliner'],
                'embedded_textures_unchanged':data['textures']==source['textures'],
                'element_order_unchanged':[e['name'] for e in data['elements']]==[e['name'] for e in source['elements']],
                'no_ignored_group_transforms':not data.get('groups'),
                'chest_has_zero_rotation':all(abs(a)<TOL for a in chest.get('rotation',[0,0,0])),
                'recorded_file_hash_matches':sha_bytes(file.read_bytes())==records[case_id]['model_sha256']}
        texture=texture_samples(data,[saved['breast_R'],saved['breast_L']])
        checks['both_cube_textures_opaque_same_neutral_gray']=texture['ok']
        breasts={}
        for side in ('R','L'):
            name='breast_'+side;e=saved[name];origin=original[name];pars={**case,**case.get('sides',{}).get(side,{})}
            actual=breast_metrics(e,chest);expected=expected_world_points(seed_elements[name],case,side,chest,seed_elements['chest'])
            difference=maximum_difference(actual['world_vertices_u'],expected['vertices'])
            dimensions=[b-a for a,b in zip(e['from'],e['to'])]
            face_sizes=[(f['uv'][2]-f['uv'][0],f['uv'][3]-f['uv'][1]) for f in e['faces'].values()]
            side_checks={'exact_cube_2_40u':all(abs(n-2.4)<TOL for n in dimensions),
                         'six_unmodified_planar_cube_faces':set(e['faces'])==FACE_NAMES and all(size==(2,2) for size in face_sizes),
                         'no_inflate_stretch_rescale':e.get('inflate',0)==0 and e.get('stretch',[1,1,1])==[1,1,1] and not e.get('rescale',False),
                         'visible_and_exported':e.get('visibility',True) and e.get('export',True),
                         'uuid_preserved':e['uuid']==origin['uuid'],
                         'saved_world_matches_independent_rotation':difference<TOL,
                         'saved_pivot_matches_rotation_and_z_translation':maximum_difference([e['origin']],[expected['origin']])<TOL,
                         'specified_angles_match':maximum_difference([e['rotation']],[expected['angles']])<TOL,
                         'front_edge_horizontal':abs(actual['front_edge_delta_y_u'])<TOL,
                         'projection_target_matches_when_enabled':not pars.get('equal_projection',True) or abs(actual['projection_u']-pars.get('projection',.64))<TOL,
                         'recorded_z_compensation_matches':abs(records[case_id]['breasts'][name]['world_z_compensation_u']-expected['z_compensation_u'])<TOL,
                         'recorded_projection_matches':abs(records[case_id]['breasts'][name]['projection_u']-actual['projection_u'])<TOL,
                         'recorded_raw_projection_matches':abs(records[case_id]['breasts'][name]['uncompensated_projection_u']-expected['raw_projection_u'])<TOL,
                         'no_world_y_translation_used':records[case_id]['breasts'][name]['world_y_translation_u']==0 and difference<TOL,
                         'actual_positive_area_attachment':actual['contact']['contact_area_u2']>TOL}
            if pars.get('yaw',0):
                side_checks['outward_yaw_has_depth_varying_horizontal_ridge']=abs(actual['front_edge_delta_z_u'])>TOL and abs(actual['front_edge_delta_y_u'])<TOL
                side_checks['outward_yaw_side_sign_correct']=e['rotation'][1]<0 if side=='R' else e['rotation'][1]>0
            else:side_checks['zero_yaw_ridge_depth_constant']=abs(actual['front_edge_delta_z_u'])<TOL
            if case_id=='pivot-preserved':
                unchanged=maximum_difference(actual['world_vertices_u'],world_vertices(seed_elements[name]))
                side_checks['checkpoint_world_shape_identical_to_v01']=unchanged<TOL
                actual['checkpoint_max_vertex_displacement_u']=unchanged
            actual.update({'checks':side_checks,'max_world_vertex_error_u':difference,
                           'world_z_compensation_u':expected['z_compensation_u'],
                           'uncompensated_projection_u':expected['raw_projection_u'],
                           'world_y_translation_u':0.,'cube_sides_u':dimensions})
            breasts[name]=actual
            total_checks+=len(side_checks)
            table.append({'case_id':case_id,'label_ja':case.get('label_ja','基準・支点だけ移設'),
                          'body':body,'side':side,'pitch_degrees':e['rotation'][0],
                          'yaw_degrees':e['rotation'][1],'pivot_y_u':e['origin'][1],'pivot_z_u':e['origin'][2],
                          'projection_u':actual['projection_u'],'front_edge_y_u':actual['front_edge_height_u'],
                          'contact_lower_y_u':actual['contact']['contact_lower_y_u'],
                          'contact_upper_y_u':actual['contact']['contact_upper_y_u'],
                          'root_width_u':actual['contact']['root_width_u'],
                          'contact_area_u2':actual['contact']['contact_area_u2'],
                          'back_margin_u':actual['margins']['back_margin_u'],
                          'top_margin_u':actual['margins']['top_margin_u'],
                          'bottom_margin_u':actual['margins']['bottom_margin_u']})
        geometry_pass=all(r['geometry_pass'] for r in breasts.values())
        negative_margins=sorted({n for r in breasts.values() for n,v in r['margins'].items() if v<-TOL})
        expected_failure=case_id in EXPECTED_FAILURES
        checks['geometry_result_matches_saved_metrics']=geometry_pass==records[case_id]['geometry_pass']
        if expected_failure:
            checks['documented_failure_boundary_reproduced']=not geometry_pass and negative_margins==EXPECTED_FAILURES[case_id]
            status='EXPECTED_FAIL' if checks['documented_failure_boundary_reproduced'] else 'UNEXPECTED_RESULT'
        else:
            checks['no_unexpected_geometry_failure']=geometry_pass
            status='PASS' if geometry_pass else 'UNEXPECTED_FAIL'
        passed=all(checks.values()) and all(all(b['checks'].values()) for b in breasts.values())
        if not passed:unexpected.append(case_id)
        total_checks+=len(checks)
        results.append({'id':case_id,'body':body,'file':str(file.relative_to(REPO)),
                        'sha256':sha_bytes(file.read_bytes()),'checks':checks,
                        'file_audit_status':'PASS' if passed else 'FAIL',
                        'geometry_status':status,'geometry_pass':geometry_pass,
                        'negative_margins':negative_margins,'breasts':breasts,'texture_sampling':texture,
                        'visual_acceptance':'NOT_ASSESSED_BY_THIS_NUMERIC_VERIFIER'})
    summary={'saved_models':len(results),'breasts':2*len(results),
             'file_audit_pass':sum(r['file_audit_status']=='PASS' for r in results),
             'geometry_pass_models':sum(r['geometry_pass'] for r in results),
             'expected_geometry_fail_models':sum(r['geometry_status']=='EXPECTED_FAIL' for r in results),
             'unexpected_results':unexpected,'individual_checks':total_checks,
             'overall_numerical_audit':'PASS' if all(global_checks.values()) and not unexpected else 'FAIL',
             'visual_acceptance':'NOT_ASSESSED'}
    audit={'edition':EDITION,'verifier':'tools/verify_models.py','verifier_sha256':sha_bytes(Path(__file__).read_bytes()),
           'independence':'保存原本を読み直し、スカラー回転・実辺と平面の交差・Git固定原本のバイト比較で検証。build_models.pyはimportも実行もしない。',
           'tolerance_u':TOL,'summary':summary,'global_checks':global_checks,
           'fixed_sources':source_hashes,'seed':{'path':str(seed_path.relative_to(REPO)),'fixed_commit':BASE,
            'sha256':sha_bytes(seed_bytes),'fixed_sha256':sha_bytes(seed_fixed)},
           'protected_paths_without_diff':[str(p.relative_to(REPO)) for p in protected_paths],
           'protected_changed_paths':diff.splitlines(),'expected_geometry_failures':EXPECTED_FAILURES,
           'limitations_ja':['幾何合格は胸郭との連続と境界内への収まりを意味する。装甲感や自然さの目視合格ではない。',
                             '外向きでは最前稜線の両端Yは一致するがZは異なる。最小Zを持つ点と水平稜線を区別する。',
                             '下がりピッチの低い最前辺は、自然な下垂輪郭の成立を意味しない。',
                             'Blockbench GUIへの読み込み操作・MOD実機検証はこの検査には含まない。'],
           'cases':results}
    (STUDY/'data/independent-verification.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    csv_text=io.StringIO();writer=csv.DictWriter(csv_text,fieldnames=list(table[0]));writer.writeheader();writer.writerows(table)
    boundaries={'edition':EDITION,'source':'independent-verification.json','rows':table,
                'csv_for_pdf':csv_text.getvalue(),
                'formula_yaw_zero':'D=2.40*(abs(cos(pitch))+abs(sin(pitch))); back_margin=thorax_depth+projection-D',
                'boundary_pitch_magnitude_0_to_45_degrees_at_projection_0_64':{
                    'standard':45.0,'lean':math.degrees(math.asin((2.62+.64)/2.4/math.sqrt(2)))-45,
                    'thin':math.degrees(math.asin((2.7+.64)/2.4/math.sqrt(2)))-45},
                'boundary_note_ja':'上記角度は背面余裕0の数学的境界。Y上端・下端や見た目の許容を保証する採用角度ではない。'}
    (STUDY/'data/numeric-boundaries.json').write_text(json.dumps(boundaries,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False))
    if summary['overall_numerical_audit']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
