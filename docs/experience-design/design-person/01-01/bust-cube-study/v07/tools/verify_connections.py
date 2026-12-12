#!/usr/bin/env python3
"""Independent v07 connection audit of saved Blockbench geometry.

Run from any cwd. Reads only the saved v07 models/references and preserved v06
geometry primitives; does not import the authoring/generation code. A positive
solid overlap does not certify a visually closed root. An empty side support
projection is reported as NOT APPLICABLE, never promoted to attachment pass.

The checks are deliberately narrower than appearance approval, Blockbench GUI
round-trip validation, animation, or Minecraft runtime validation. They do not
prove that all two-cube placements are impossible.
"""
from __future__ import annotations
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parents[1]
V06 = HERE.parent / 'v06'
REPO = next(p for p in HERE.parents if (p / '.git').exists())
FROZEN_COMMIT = '02c1a698b8fe58d67ee79fdfc08a5811d5a0f416'
EPS = 1e-8
# Frozen v06 artifact-manifest rows read from the user-specified fixed commit.
FROZEN_MODEL_SHA256 = {
    "D-large.bbmodel": "796e8875c6b1c6fb86d86b4855e2107aac32c71a2bfab621fb9c32b6a2895019",
    "D-opening-04.bbmodel": "22bac1a8937b6340a28fe134ba3cd504650d66cab238ae1df79c9280ba8ffbdf",
    "D-opening-12.bbmodel": "39f77c665ad1bb4ed205e56766490000c2736720f4520af73538f3201f7fb4aa",
    "D-small.bbmodel": "3d7b529c92cf964bb2301049bf8b84b8bbfb56d059c27db5b8d864915bd9f8ef",
    "D-standard.bbmodel": "e7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d",
    "U-large.bbmodel": "350f0f9b1bfdeb54f332d24691673e009dc0a846530488a476997007e94ff78d",
    "U-small.bbmodel": "a329302dd5513117c8cf0a2ad06435f75b87f412fa4928eddde54530a0cd65cf",
    "U-standard.bbmodel": "a556c59d8e01309c25964f5e6dcfc755c63d8d439a7856ad3702215f34f48589",
    "lean-D-large.bbmodel": "d97448869bb97531bbeb24cccb49ec71d6f79910cce6b158e892a7a50d53133b",
    "lean-U-large.bbmodel": "778d8eede97483c40b65225c92c9cc62a93e9d25aba62245d6423e0b1f93c44a",
    "thin-D-large.bbmodel": "cffca5ca6a573763a012c631ff0af42e686441a3c9a7c4ef764635ebcca0fa18",
    "thin-U-large.bbmodel": "8393856a686152c40b0fde3f1233e9707fa6ba83b481f5af0e60fe98d0ca9bdb"
}
FROZEN_PRIMITIVES_SHA256 = '411008fb9a791c89bce25dd7c2e0b2397196c9428c606a4edac3ca731eaac574'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text())


def relative(path):
    return str(Path(path).relative_to(REPO))


def near(a, b):
    return bool(np.allclose(a, b, rtol=0, atol=EPS))


PRIMITIVES = V06 / 'tools/verify_saved.py'
if sha(PRIMITIVES) != FROZEN_PRIMITIVES_SHA256:
    raise AssertionError('Preserved v06 convex-geometry primitives changed')
spec = importlib.util.spec_from_file_location('v06_independent_primitives', PRIMITIVES)
geom = importlib.util.module_from_spec(spec)
spec.loader.exec_module(geom)


def attach_gap(cube, support, axis, boundary, sign):
    result = geom.root_gap(cube, support, axis, boundary, sign)
    evaluations = result.get('evaluations', [])
    result['maximum_locations'] = [p for p in evaluations
        if abs(p['air_gap_u']-result['maximum_air_gap_u']) <= EPS]
    if not result['domain_present']:
        result['status'] = 'no_support_domain'
        result['zero_gap_in_existing_domain'] = None
        result['interpretation_ja'] = '支持領域が重ならないため、側面接続の合格とは判定しない。'
    elif result['maximum_air_gap_u'] > EPS:
        result['status'] = 'positive_directional_separation'
        result['zero_gap_in_existing_domain'] = False
        result['interpretation_ja'] = '指定方向に空隙がある。付け根か、張り出した先端下の空間かは断面と外観を併記して判断する。'
    else:
        result['status'] = 'zero_gap_in_checked_domain'
        result['zero_gap_in_existing_domain'] = True
        result['interpretation_ja'] = 'この方向の支持領域では空隙ゼロ。他方向や外観の合格を意味しない。'
    return result


def model_record(path, reference, ident, role):
    model, source = load(path), load(reference)
    els = {e['name']: e for e in model['elements']}
    original = {e['name']: e for e in source['elements']}
    chest, abdomen = geom.geometry(els['chest']), geom.geometry(els['abdomen'])
    supports = [chest, abdomen]
    checks = {
        'same_element_names_and_count': set(els) == set(original) and len(model['elements']) == len(source['elements']),
        'all_non_bust_elements_identical': all(els.get(k) == value for k, value in original.items() if k not in ('breast_R', 'breast_L')),
        'chest_identical_to_reference': els['chest'] == original['chest'],
        'abdomen_identical_to_reference': els['abdomen'] == original['abdomen'],
        'outliner_identical': model.get('outliner') == source.get('outliner'),
        'groups_identical': model.get('groups') == source.get('groups'),
        'textures_identical': model.get('textures') == source.get('textures'),
        'support_rotation_zero': all(near(els[k].get('rotation', [0,0,0]), [0,0,0]) for k in ('chest','abdomen')),
    }
    def zero_groups(nodes):
        return all(not isinstance(node,dict) or (near(node.get('rotation',[0,0,0]),[0,0,0]) and zero_groups(node.get('children',[]))) for node in nodes or [])
    checks['parent_group_rotations_zero'] = zero_groups(model.get('outliner'))
    side_records, cubes = {}, {}
    for name, sign in [('breast_R', 1), ('breast_L', -1)]:
        element = els[name]
        cube, before = geom.geometry(element), geom.geometry(original[name])
        cubes[name] = cube
        face = geom.north_face(cube)
        normal = cube['r'] @ np.array([0., 0., -1.])
        opening = math.degrees(math.atan2(sign*normal[0], -normal[2]))
        pitch = math.degrees(math.atan2(-normal[1], math.hypot(normal[0], normal[2])))
        low, high = cube['vertices'].min(0), cube['vertices'].max(0)
        plane = float(normal @ face[0])
        support = float((chest['vertices'] @ normal).max())
        chest_front = attach_gap(cube, chest, 2, chest['lo'][2], -1)
        chest_side = attach_gap(cube, chest, 0, chest['hi'][0] if sign > 0 else chest['lo'][0], sign)
        abdomen_front = attach_gap(cube, abdomen, 2, abdomen['lo'][2], -1)
        abdomen_side = attach_gap(cube, abdomen, 0, abdomen['hi'][0] if sign > 0 else abdomen['lo'][0], sign)
        band_records = {}
        for label, body in [('chest',chest), ('abdomen',abdomen)]:
            vertices = geom.clipped_vertices(cube, geom.band_constraints(body['lo'][1], body['hi'][1]))
            maximum = float(vertices[:,2].max()) if len(vertices) else None
            clearance = float(body['hi'][2]-maximum) if maximum is not None else None
            band_records[label] = {
                'band_y_u': [float(body['lo'][1]),float(body['hi'][1])],
                'domain_present': bool(len(vertices)), 'cube_max_z_u': maximum,
                'support_back_z_u': float(body['hi'][2]), 'back_clearance_u': clearance,
                'no_back_protrusion_in_existing_band': None if clearance is None else clearance >= -EPS,
            }
        visible = geom.frontal_visible_vertices(cube, supports)
        anterior = geom.clipped_vertices(cube, [([0,0,1],float(chest['lo'][2]))]+geom.band_constraints(chest['lo'][1],chest['hi'][1]))
        side_checks = {
            'equal_edge_2_80u': near(cube['hi']-cube['lo'],[2.8]*3),
            'edge_lengths_unchanged': near(cube['hi']-cube['lo'],before['hi']-before['lo']),
            'yaw_8deg_unchanged': abs(opening-8.) < EPS,
            'rotation_matrix_unchanged': near(cube['r'],before['r']),
            'saved_euler_unchanged': element.get('rotation') == original[name].get('rotation'),
            'six_named_faces_no_mesh': set(element.get('faces',{})) == {'north','south','east','west','up','down'} and 'vertices' not in element,
            'face_records_preserved': element.get('faces') == original[name].get('faces'),
            'rescale_false': element.get('rescale') is False,
            'no_inflate_or_stretch': element.get('inflate',0) == 0 and near(element.get('stretch',[1,1,1]),[1,1,1]),
            'pivot_strictly_inside_cube': bool(np.all(cube['A']@cube['origin'] < cube['b']-EPS)),
            'pivot_strictly_inside_chest': bool(np.all(chest['A']@cube['origin'] < chest['b']-EPS)),
            'positive_chest_overlap': geom.overlap_volume(cube,chest) > EPS,
            'x_center_unchanged': abs(cube['center'][0]-before['center'][0]) < EPS,
        }
        side_records[name] = {
            'checks': side_checks, 'edge_lengths_u':(cube['hi']-cube['lo']).tolist(),
            'world_center_u':cube['center'].tolist(), 'delta_from_reference_u':(cube['center']-before['center']).tolist(),
            'pivot_u':cube['origin'].tolist(), 'bounds_u':[low.tolist(),high.tolist()],
            'opening_deg':opening, 'downward_deg':pitch, 'north_normal':normal.tolist(),
            'north_corners_u':face.tolist(), 'north_plane_value':plane,
            'chest_maximal_north_support':support, 'north_plane_clearance_from_chest_u':plane-support,
            'north_all_vertices_ahead_abdomen_clearance_u':float(abdomen['lo'][2]-face[:,2].max()),
            'north_face_exposure_torso_only':geom.face_exposure(face,supports),
            'chest_overlap_volume_u3':geom.overlap_volume(cube,chest),
            'abdomen_overlap_volume_u3':geom.overlap_volume(cube,abdomen),
            'anterior_root':chest_front, 'lateral_root':chest_side,
            'abdomen_front_directional_separation':abdomen_front,
            'abdomen_side_directional_separation':abdomen_side,
            'back_checks_by_body_band':band_records,
            'whole_cube_chest_back_clearance_u':float(chest['hi'][2]-high[2]),
            'torso_unoccluded_front_bounds_u':geom.bounds_or_none(visible),
            'chest_front_exposed_bounds_u':geom.bounds_or_none(anterior),
        }
    rr,ll = side_records['breast_R'],side_records['breast_L']
    mid=(chest['lo']+chest['hi'])/2
    central_chest=geom.ray_interval(chest,2,mid[:2])
    central_cubes={k:geom.ray_interval(c,2,mid[:2])for k,c in cubes.items()}
    reflected=cubes['breast_R']['vertices']*[-1,1,1]+[2*mid[0],0,0]
    checks['left_right_mirrored'] = all(any(np.linalg.norm(p-q)<EPS for q in cubes['breast_L']['vertices'])for p in reflected)
    checks['center_ray_sees_chest_front'] = central_chest is not None and all(hit is None or hit[0]>=chest['lo'][2]-EPS for hit in central_cubes.values())
    def slot(key):
        return float(rr[key][0][0]-ll[key][1][0])if rr[key]and ll[key]else None
    measurements={
        'edge_u':2.8,'opening_deg':rr['opening_deg'],'downward_deg':rr['downward_deg'],
        'center_spacing_u':float(cubes['breast_R']['center'][0]-cubes['breast_L']['center'][0]),
        'center_y_u':rr['world_center_u'][1],'center_z_u':rr['world_center_u'][2],
        'top_y_u':rr['bounds_u'][1][1],'bottom_y_u':rr['bounds_u'][0][1],
        'torso_unoccluded_front_gap_u':slot('torso_unoccluded_front_bounds_u'),
        'chest_front_exposed_gap_u':slot('chest_front_exposed_bounds_u'),
        'tip_face_x_gap_u':float(geom.north_face(cubes['breast_R'])[:,0].min()-geom.north_face(cubes['breast_L'])[:,0].max()),
        'anterior_root_gap_u':max(s['anterior_root']['maximum_air_gap_u']for s in side_records.values()),
        'lateral_root_gap_u':max(s['lateral_root']['maximum_air_gap_u']for s in side_records.values()),
        'lateral_root_domain_present_both':all(s['lateral_root']['domain_present']for s in side_records.values()),
        'abdomen_front_directional_separation_u':max(s['abdomen_front_directional_separation']['maximum_air_gap_u']for s in side_records.values()),
        'abdomen_side_directional_separation_u':max(s['abdomen_side_directional_separation']['maximum_air_gap_u']for s in side_records.values()),
        'minimum_chest_overlap_volume_u3':min(s['chest_overlap_volume_u3']for s in side_records.values()),
        'minimum_north_plane_clearance_u':min(s['north_plane_clearance_from_chest_u']for s in side_records.values()),
        'minimum_north_abdomen_front_clearance_u':min(s['north_all_vertices_ahead_abdomen_clearance_u']for s in side_records.values()),
    }
    return {'id':ident,'role':role,'path':relative(path),'sha256':sha(path),'reference_path':relative(reference),'reference_sha256':sha(reference),
        'checks':checks,'measurements':measurements,'sides':side_records,
        'central_ray':{'xy_u':mid[:2].tolist(),'chest_z_interval_u':central_chest,'bust_z_intervals_u':central_cubes},
        'appearance_pass':None,'appearance_note_ja':'外観の正式な合格はこの数値監査では判定しない。上向きは見た目の基準として保存原本を維持する。'}


def main():
    protection=[]
    for name,expected in sorted(FROZEN_MODEL_SHA256.items()):
        path=V06/'models'/name
        actual=sha(path)
        protection.append({'path':relative(path),'expected_sha256':expected,'actual_sha256':actual,'unchanged':actual==expected,'upward_reference':name.startswith('U-')or'-U-'in name})
    dref=HERE/'references/D-standard-v06.bbmodel'
    uref=HERE/'references/U-standard-v06.bbmodel'
    rows=[model_record(dref,dref,'D-standard-v06','unchanged_downward_before'),
          model_record(HERE/'models/D-standard.bbmodel',dref,'D-standard-v07','single_downward_candidate'),
          model_record(uref,uref,'U-standard-v06','unchanged_upward_visual_reference')]
    preservation={
        'all_12_old_models_unchanged':len(protection)==12 and all(r['unchanged']for r in protection),
        'D_reference_byte_identical':sha(dref)==FROZEN_MODEL_SHA256['D-standard.bbmodel'],
        'U_reference_byte_identical':sha(uref)==FROZEN_MODEL_SHA256['U-standard.bbmodel'],
        'exactly_one_v07_candidate_model':sorted(p.name for p in (HERE/'models').glob('*.bbmodel'))==['D-standard.bbmodel'],
    }
    after=rows[1]
    structural=all(after['checks'].values()) and all(all(s['checks'].values())for s in after['sides'].values())
    back=all(b['no_back_protrusion_in_existing_band']is not False for s in after['sides'].values()for b in s['back_checks_by_body_band'].values())
    exposure=all(s['north_plane_clearance_from_chest_u']>=.02-EPS and s['north_all_vertices_ahead_abdomen_clearance_u']>=.02-EPS for s in after['sides'].values())
    # Face exposure is separately audited for whole-face view occlusion.
    connection_failed=after['measurements']['anterior_root_gap_u']>EPS
    result={
        'edition':'P01-01-BUST-DOWNWARD-v07','frozen_source_commit':FROZEN_COMMIT,
        'method':'Read saved from/to/origin/rotation; Rz@Ry@Rx, convex halfspace intersections, exact support-projection extrema; no generator import.',
        'geometry_primitives':{'path':relative(PRIMITIVES),'sha256':sha(PRIMITIVES),'frozen_hash_verified':True},
        'tolerance_u':EPS,'source_preservation':{'checks':preservation,'models':protection},'cases':rows,
        'summary':{'source_preservation_pass':all(preservation.values()),'single_candidate_structure_and_fixed_inputs_pass':structural,
            'tip_torso_separation_planes_pass':exposure,'posterior_protrusion_absent_in_checked_bands':back,
            'connection_gate_pass':False if connection_failed else None,
            'connection_gate_reason_ja':'胸郭前面の付け根外側に正の空隙が残る。下側と脇の診断図も併記し、標準の総合合格とはしない。'if connection_failed else'接続の外観確認が別途必要。',
            'appearance_pass':None,'size_and_intermediate_angle_expansion_authorized_by_gate':False,
            'new_model_count':1,'old_model_hashes_checked':len(protection)},
        'limits_ja':[
            '体積の重なりや内部支点だけで、脇・下の空隙が消えたとは扱わない。',
            '脇の支持領域が存在しないケースは、数値0を合格に変換しない。',
            '胴前面までの離隔には張り出した先端下の空間も含む。付け根の剥離と自動的に同一視せず断面を併記する。',
            '面露出の四隅・四辺と他方の箱による遮蔽は別の面監査で確認する。本監査の面積値は胸郭・胴のみを遮蔽物とする。',
            '上向きの全サイズ接続・正式採用、全入力の成立、2立方体での一般的不可能性は主張しない。',
            '静止原本の数値検査。Blockbench GUIでの保存往復、服、アニメーション、Minecraft実機は対象外。'],
    }
    target=HERE/'data/connection-audit.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=lambda value:value.item())+'\n')
    if not all(preservation.values()) or not structural or not back or not exposure:
        raise AssertionError('Preservation, fixed geometry or intended separation certificate failed; read connection-audit.json')
    print(json.dumps(result['summary'],ensure_ascii=False))


if __name__=='__main__':
    main()
