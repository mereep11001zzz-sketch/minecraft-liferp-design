#!/usr/bin/env python3
"""Read legacy adult proposals and emit an inventory; never regenerate models.

Usage: python audit_adults.py --repo /path/to/repository --out /path/to/output
All dimensions are historical comparison values, not adopted body dimensions.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import pathlib
import subprocess
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo

RELATIVE_ROOT = pathlib.Path('docs/experience-design/design-person/01-01')
DIMENSION_CLASS = '最新素体で再検証する寸法差'
REFERENCE_CLASS = '参考だけ'
EXPLANATIONS = {
    'N0': {
        'classification': REFERENCE_CLASS,
        'numeric_summary': '全高28、肩中心7.2、胸6×3.6、胴4.6×3.2、腰5.6×3.8、股高13、膝高6.5uの旧比較基準。',
        'held_conditions': '全15案の差分基準。無地、共通床、カメラ、照明。',
        'transfer_condition': '旧案の差分を読む基準として残す。B-M2 v16/B-F2 v17の標準寸法や形状へ代入しない。',
        'missing': '最新標準との部位対応、採用身長、最新原本での派生検証。',
    },
    'A1': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': '肩中心間隔7.2→8.4u。肩・肘・手首Xが左右各0.6u移動。',
        'held_conditions': '全高、胸の幅/奥行、腰、四肢長、肉付き入力。',
        'transfer_condition': '肩幅軸と腕取付の従属移動を定義する。旧胴メッシュの肩リングも変わるため、最新箱接合を再検証。',
        'missing': '狭肩の単独例、最新の下限/上限、肩接合の保証。',
    },
    'A2': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': '胸郭奥行3.6→4.8u。',
        'held_conditions': '全高、幅、高さ、肩中心、腰、四肢。',
        'transfer_condition': '胸郭奥行を独立軸として残す。前後への配分と最新の胸/胴/胸パーツの接合を再定義。',
        'missing': '薄胸郭の単独例、胸パーツとの連動、上限/下限。',
    },
    'A3': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': '腰外幅5.6→6.8u。股中心間隔2.9u固定。',
        'held_conditions': '全高、肩、胸、股中心、脚取付位置、太腿寸法。',
        'transfer_condition': '腰外幅と脚中心間隔を別項目にする。最新腰箱/太腿へ同じ加算を適用する前に接合を確認。',
        'missing': '狭腰の単独例、脚接合と外張りの許容限界。',
    },
    'A4': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': '全高28u固定。股高13→14.5u、膝高6.5→7.25u。',
        'held_conditions': '全高、頭/手/足の寸法、幅/奥行、肩/腕。',
        'transfer_condition': '同身長の胴脚配分軸を残す。旧例の膝移動を最新標準の胴短縮履歴と同一操作にしない。',
        'missing': '長胴/短脚側、太腿とすねの配分、上下限。',
    },
    'E1': {
        'classification': REFERENCE_CLASS,
        'numeric_summary': '肩8.2、胸6.4×4.0、腰幅5.2uへ複合変更。',
        'held_conditions': '全高28u、姿勢、表面、基本の四肢量感、関節Y。',
        'transfer_condition': '肩優位の旧シルエット比較として保存。男性の必須骨格や新標準にしない。',
        'missing': '各軸単独での根拠、最新B-M2との対応、採否。',
    },
    'E2': {
        'classification': REFERENCE_CLASS,
        'numeric_summary': '肩6.6、胸5.8×4.2、腰幅6.4、胴幅4.3uへ複合変更。',
        'held_conditions': '全高28u、姿勢、表面、基本の四肢量感、関節Y。',
        'transfer_condition': '腰優位の旧シルエット比較として保存。女性の必須骨格や新標準にしない。',
        'missing': '各軸単独での根拠、最新B-F2の箱/胸パーツとの対応、採否。',
    },
    'E3': {
        'classification': REFERENCE_CLASS,
        'numeric_summary': '肩8.2、胸幅6.4、腰幅6.8uへ複合変更。',
        'held_conditions': '全高28u、姿勢、表面、基本の四肢量感、関節Y。',
        'transfer_condition': '肩と腰の両方が広い旧輪郭として保存。最大同時入力の合格例にしない。',
        'missing': '独立軸の対応、同時最大の上限と接合、最新原本での確認。',
    },
    'V1': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': '胸5.6×3.2、胴4.2×2.8、上腕1.8×2.0、前腕1.7×1.8、太腿2.1×2.6、すね1.8×1.9u。',
        'held_conditions': 'N0の全高、関節基準点、部位間長、頭/手/足、腰。',
        'transfer_condition': '骨長と外表面の量感を分離する考え方を残す。旧骨格固定は内部骨/胸郭容積の固定ではない。',
        'missing': '最新箱への部位別差分、細身の下限、筋肉/肉付きの入力分離。',
    },
    'V2': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': '胸6.5×4.1、上腕2.9×3.0、前腕2.2×2.3、太腿2.9×3.5、すね2.3×2.5u。胴/腰はN0。',
        'held_conditions': 'N0の全高、関節基準点、部位間長、頭/手/足、胴/腰。',
        'transfer_condition': '筋肉の張りを部位別差分で扱う。旧近位太腿は左右接触0uで、許容限界の確認が必要。',
        'missing': '筋肉軸の上下限、最新接合、筋肉と肉付きを同時に増した端。',
    },
    'V3': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': '胸6.5×4.4、胴6.3×4.6、腰6.8×4.6、上腕3×3.1、前腕2.4×2.5、太腿3.4×3.8、すね2.4×2.6u。',
        'held_conditions': 'N0の全高、関節基準点、部位間長、頭/手/足。',
        'transfer_condition': '肉付きの部位別差分を参考にする。Y=12.5uの左右太腿断面は0.5u重なるため、接触限界を必ず再設定。',
        'missing': '肉付きの上限、骨格差との入力分離、重なり許容/禁止条件。',
    },
    'X1': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': 'E2+(V2−N0)。肩6.6、胸6.3×4.7、腰6.4×3.8、胴4.3×3.2u。四肢量感はV2。',
        'held_conditions': 'E2の全高/関節基準点/骨長。',
        'transfer_condition': '骨格側の基準へ筋肉差分を加算する規則を残す。旧太腿は接触0u。最新B-F2の胸/腕/腰/UVで再検証。',
        'missing': '最新原本への対応、加算後の上限/接触、反対の骨格と筋肉の組合せ。',
    },
    'X2': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': 'E1+(V3−N0)。肩8.2、胸6.9×4.8、腰6.4×4.6、胴6.3×4.6u。四肢量感はV3。',
        'held_conditions': 'E1の全高/関節基準点/骨長。',
        'transfer_condition': '骨格側の基準へ肉付き差分を加算する規則を残す。旧太腿0.5u重なりを合格扱いしない。',
        'missing': '最新原本への対応、加算後の上限/接触、狭骨格と肉付きの組合せ。',
    },
    'H1': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': '全高26、股高12、膝6、肩高18.5、肘14.9、手首11.3u。',
        'held_conditions': 'N0の頭/手/足の寸法、全幅/奥行の入力。',
        'transfer_condition': '部位長へ配分する身長差を残す。26uは旧成人比較値で、子どもや採用下限にしない。',
        'missing': '最新原本からの配分、採用下限、年齢別範囲、低身長と体格の複合。',
    },
    'H2': {
        'classification': DIMENSION_CLASS,
        'numeric_summary': '全高30、股高14、膝7、肩高22.5、肘17.7、手首13.1u。',
        'held_conditions': 'N0の頭/手/足の寸法、全幅/奥行の入力。',
        'transfer_condition': '部位長へ配分する身長差を残す。30uは旧成人比較値で、採用上限にしない。',
        'missing': '最新原本からの配分、採用上限、年齢別範囲、高身長と体格の複合。',
    },
}

MISSING_COVERAGE = [
    {'axis': '年齢', 'existing': '成人15案のみ', 'missing': '小学生/高校生/高齢者の代表。乳幼児/中学生の独立見本要否。年齢別の範囲/成長規則。'},
    {'axis': '身長', 'existing': 'H1/N0/H2の26/28/30u', 'missing': '最新原本からの配分、採用上下限、各年齢の低め/基準/高め。'},
    {'axis': '肩幅', 'existing': 'A1の広げる側', 'missing': '狭める単独例、下限/上限、最新肩接合。'},
    {'axis': '胸郭奥行', 'existing': 'A2の厚くする側', 'missing': '薄くする単独例、胸パーツとの連動、上下限。'},
    {'axis': '胸郭幅', 'existing': 'E/V群の複合変更', 'missing': '幅だけを変える単独比較。'},
    {'axis': '腰幅', 'existing': 'A3の広げる側', 'missing': '狭める単独例、脚接合の上下限。'},
    {'axis': '腰奥行', 'existing': 'V3の肉付きとして増加', 'missing': '骨格奥行と肉付きの分離、奥行だけの比較。'},
    {'axis': '胴脚比', 'existing': 'A4の脚長/胴短側', 'missing': '胴長/脚短側、太腿とすねへの配分、上下限。'},
    {'axis': '筋肉/肉付き', 'existing': 'V1/V2/V3、X1/X2', 'missing': '独立入力と最終外寸の分離、各上下限、同時入力制限。'},
    {'axis': '複合端', 'existing': 'E2+V2、E1+V3のみ', 'missing': '高身長+細身、低身長+広骨格+筋肉、狭骨格+肉付き、筋肉+肉付き、太腿接触限界。'},
    {'axis': '共通測定', 'existing': '旧全高/目線/肩中心/股高/膝高/手先等', 'missing': '最新の肩高/腰高/股下/座高/手基準位置/最終外寸の測定定義。'},
    {'axis': 'UVと接合', 'existing': '旧メッシュの小数UVと数値監査', 'missing': '最新箱の顔8×8/整数UV/余白/変形後の接合と色漏れの検証。'},
]


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rnum(value):
    return round(float(value), 10)


def section(parts, part_name, y):
    part = next(p for p in parts if p['name'] == part_name)
    vertices = [v for v in part['vertices'] if abs(v[1] - y) < 1e-8]
    if not vertices:
        raise ValueError(f'No saved ring at {part_name} y={y}')
    return {
        'y_u': y,
        'x_min_u': rnum(min(v[0] for v in vertices)),
        'x_max_u': rnum(max(v[0] for v in vertices)),
        'z_min_u': rnum(min(v[2] for v in vertices)),
        'z_max_u': rnum(max(v[2] for v in vertices)),
        'saved_vertex_count': len(vertices),
    }


def read_inventory(repo):
    root = repo / RELATIVE_ROOT
    data = load_json(root / 'candidates.json')
    candidates = data['all_candidates']
    if set(c['id'] for c in candidates) != set(EXPLANATIONS):
        raise ValueError('Candidate IDs changed; re-audit annotations before using this script.')
    n0 = next(c for c in candidates if c['id'] == 'N0')['parameters_u']
    rows = []
    source_hashes = {'candidates.json': digest(root / 'candidates.json')}
    for c in candidates:
        cid = c['id']
        plain_path = root / c['files']['model_plain']
        texture_path = root / c['files']['model_textured']
        geometry_path = root / c['files']['geometry']
        plain = load_json(plain_path)
        texture = load_json(texture_path)
        geom = load_json(geometry_path)
        uv = [n for el in plain['elements'] for face in el['faces'].values()
              for pair in face['uv'].values() for n in pair]
        fractional = sum(abs(n - round(n)) > 1e-8 for n in uv)
        changed = {k: rnum(v - n0[k]) for k, v in c['parameters_u'].items() if abs(v - n0[k]) > 1e-8}
        if changed != c['delta_from_N0_u']:
            raise ValueError(f'{cid}: recorded delta does not match input parameters.')
        y = c['parameters_u']['hip_y'] - .5
        left = section(geom['parts'], 'thigh_L', y)
        right = section(geom['parts'], 'thigh_R', y)
        signed_gap = rnum(right['x_min_u'] - left['x_max_u'])
        row = {
            'candidate_id': cid,
            'title': c['title'],
            'legacy_group': c['group'],
            'legacy_status': c['status'],
            'inventory_status': '差分の再利用候補または比較履歴。最新素体の合格・採用を意味しない。',
            **EXPLANATIONS[cid],
            'parameters_u': c['parameters_u'],
            'delta_from_N0_u': changed,
            'unchanged_parameter_keys_from_N0': [k for k in n0 if k not in changed],
            'metrics_u': c['metrics_u'],
            'anchors_u': c['anchors_u'],
            'legacy_mesh_check': {
                'element_count': len(plain['elements']),
                'element_types': dict(Counter(el['type'] for el in plain['elements'])),
                'face_count': sum(len(el['faces']) for el in plain['elements']),
                'plain_textured_elements_equal': plain['elements'] == texture['elements'],
            },
            'legacy_uv_check': {
                'resolution': plain['resolution'],
                'scalar_count': len(uv),
                'non_integer_scalar_count': fractional,
                'integer_tolerance': 1e-8,
                'compatible_with_current_integer_uv_without_migration': False,
                'note': '旧の面内1u=1texelの条件と、現行の整数UV/顔8×8条件は異なる。',
            },
            'proximal_thigh_section': {
                'left': left, 'right': right,
                'signed_gap_u': signed_gap,
                'overlap_u': max(0., -signed_gap),
                'interpretation': '正=間隔、0=接触、負=断面重なり。見た目採否・動作判定は未実施。',
            },
            'source_paths': {
                'candidate_register': str(RELATIVE_ROOT / 'candidates.json'),
                'plain_model': str(RELATIVE_ROOT / c['files']['model_plain']),
                'texture_model': str(RELATIVE_ROOT / c['files']['model_textured']),
                'geometry': str(RELATIVE_ROOT / c['files']['geometry']),
            },
        }
        for path in [plain_path, texture_path, geometry_path]:
            source_hashes[str(path.relative_to(root))] = digest(path)
        rows.append(row)
    commit = '6aca0dd13cce3ab33e78db01f42ec98c4db11be8'
    for relative, expected_hash in source_hashes.items():
        saved = subprocess.check_output(['git', '-C', str(repo), 'show',
                                         f'{commit}:{RELATIVE_ROOT / relative}'])
        if hashlib.sha256(saved).hexdigest() != expected_hash:
            raise ValueError(f'Source differs from fixed snapshot: {relative}')
    return {
        'schema': 'liferp-01-01-adult-inventory-v1',
        'edition': 'P01-01-COMP-R1',
        'status': '棚卸し。形状/寸法の採用未決。最新標準での差分再検証は未実施。',
        'extracted_at_jst': datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(timespec='seconds'),
        'source_commit': commit,
        'unit': '1 block = 1 m = 16 u',
        'candidate_count': len(rows),
        'classification_counts': dict(Counter(r['classification'] for r in rows)),
        'classification_rule': '分類は差分規則を引き継ぐか旧複合輪郭として参考にするか。全15案の絶対寸法/原本/UVは旧比較履歴。足りない項目は別表。',
        'current_standard_candidates': {'male': 'B-M2 v16', 'female': 'B-F2 v17', 'adoption': '未確定'},
        'candidates': rows,
        'missing_coverage': MISSING_COVERAGE,
        'cautions': [
            '15案は成人だけ。26/28/30uを本編身長・上下限・年齢代表にしない。',
            '旧15メッシュ130面を現行の箱/掌/5本指/胸パーツ構成として流用しない。',
            '旧骨格固定は関節基準点と骨長が固定という意味で、内部骨/胸郭容積の固定ではない。',
            'V3/X2の近位太腿に0.5u断面重なり。視覚的な採否は未判定。',
            '旧座位目線高は床基準であり、座高とは異なる。旧接点図は家具適合/把持成立を証明しない。',
            '本抽出はファイル数値の読取。Blockbench GUI、Minecraft実機、動作、ユーザー採用は検証しない。',
        ],
        'source_sha256': source_hashes,
    }


def write_outputs(data, out):
    out.mkdir(parents=True, exist_ok=True)
    (out / 'adult-inventory.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    fields = ['candidate_id', 'title', 'classification', 'legacy_status', 'numeric_summary',
              'held_conditions', 'transfer_condition', 'missing', 'height_u', 'shoulder_y_u',
              'hip_y_u', 'knee_y_u', 'eye_height_u', 'standing_hand_tip_y_u', 'upper_arm_length_u',
              'forearm_length_u', 'delta_from_N0_u_json', 'mesh_count', 'face_count',
              'texture_width_px', 'texture_height_px', 'non_integer_uv_scalar_count',
              'uv_scalar_count', 'proximal_thigh_signed_gap_u', 'proximal_thigh_overlap_u',
              'plain_textured_elements_equal', 'plain_model_path', 'geometry_path']
    with (out / 'adult-inventory.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in data['candidates']:
            row = {k: r[k] for k in fields if k in r}
            for key in ['height', 'shoulder_y', 'hip_y', 'knee_y']:
                row[key + '_u'] = r['parameters_u'][key]
            for key in ['eye_height', 'standing_hand_tip_y', 'upper_arm_length', 'forearm_length']:
                row[key + '_u'] = rnum(r['metrics_u'][key])
            row.update({
                'delta_from_N0_u_json': json.dumps(r['delta_from_N0_u'], ensure_ascii=False, separators=(',', ':')),
                'mesh_count': r['legacy_mesh_check']['element_count'],
                'face_count': r['legacy_mesh_check']['face_count'],
                'texture_width_px': r['legacy_uv_check']['resolution']['width'],
                'texture_height_px': r['legacy_uv_check']['resolution']['height'],
                'non_integer_uv_scalar_count': r['legacy_uv_check']['non_integer_scalar_count'],
                'uv_scalar_count': r['legacy_uv_check']['scalar_count'],
                'proximal_thigh_signed_gap_u': r['proximal_thigh_section']['signed_gap_u'],
                'proximal_thigh_overlap_u': r['proximal_thigh_section']['overlap_u'],
                'plain_textured_elements_equal': r['legacy_mesh_check']['plain_textured_elements_equal'],
                'plain_model_path': r['source_paths']['plain_model'],
                'geometry_path': r['source_paths']['geometry'],
            })
            writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=pathlib.Path)
    parser.add_argument('--out', required=True, type=pathlib.Path)
    args = parser.parse_args()
    data = read_inventory(args.repo.resolve())
    write_outputs(data, args.out.resolve())
    print(json.dumps({'source_commit': data['source_commit'], 'candidate_count': data['candidate_count'],
                      'classification_counts': data['classification_counts'],
                      'outputs': [str(args.out / 'adult-inventory.csv'), str(args.out / 'adult-inventory.json')]}, ensure_ascii=False))


if __name__ == '__main__':
    main()
