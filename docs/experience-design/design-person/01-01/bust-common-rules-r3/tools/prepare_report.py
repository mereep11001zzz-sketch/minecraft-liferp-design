#!/usr/bin/env python3
"""Build the R3 review narrative from the edition's saved evidence manifests.

All counts and numerical measurements are read again on each run. Existing
source files, generated models, and figures are never altered. The report
distinguishes proposed numerical screens, finite verified cases, appearance
review, formal adoption, and the still unexecuted Blockbench round trip.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
DATA = HERE / 'data'
sys.path.insert(0, str(HERE / 'tools'))
import common_audit

EDITION = 'P01-01-BUST-COMMON-RULES-R3'
INPUT_HASHES = {}
PAGES = []
DECISION_JA = {
    'RETAIN_NO_EXTERNAL_CONTOUR': '外部輪郭なし・原本保持',
    'REVISED_CANDIDATE_REVIEW': '接合・付け根の修正候補',
    'RETAIN_PASSING_SHAPE': '保存姿勢で数値条件内・原本保持',
    'EXPLICIT_OPENING_ALTERNATIVE_REVIEW': '開きを明示変更した別入力候補',
    'RETAIN_ORIGINAL_DIAGNOSTIC': '既存不成立診断を保持',
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(name, required=True):
    path = DATA / name
    if not path.exists():
        if required:
            raise FileNotFoundError(path)
        return None
    INPUT_HASHES[str(path.relative_to(REPO))] = sha(path)
    return json.loads(path.read_text(encoding='utf-8'))


def file_path(name):
    return str((HERE / name).relative_to(REPO))


def fmt(value, places=4):
    return 'N/A' if value is None else f'{value:.{places}f}'


def percentage(value):
    return f'{100 * value:.1f}%'


def title_for_case(case):
    return case.get('label', case.get('label_ja', case['id']))


def text_page(title, blocks, subtitle='', links=None):
    page = {'kind': 'text', 'title': title, 'subtitle': subtitle,
            'paragraphs': blocks, 'links': links or []}
    PAGES.append(page)
    return page


def table_page(title, headers, rows, caption='', widths=None, subtitle='', links=None, font_size=9.6):
    page = {'kind': 'table', 'title': title, 'subtitle': subtitle,
            'headers': headers, 'rows': rows, 'caption': caption,
            'widths': widths, 'font_size': font_size, 'links': links or []}
    PAGES.append(page)
    return page


def figure_page(record, caption, status='数値条件と外観の採否を分ける。正式採用なし。', title=None, ledger='data/review-register.csv'):
    path = record.get('path', record.get('image'))
    if not path:
        raise ValueError(('Figure has no saved path', record))
    actual = REPO / path if path.startswith('docs/') else HERE / path
    if not actual.exists():
        raise FileNotFoundError(actual)
    if record.get('sha256') and record['sha256'] != sha(actual):
        raise ValueError(('Figure changed after its manifest', path))
    page = {'kind': 'figure', 'title': title or record.get('title', record.get('title_ja', record['id'])),
            'subtitle': record.get('subtitle', '保存原本から描画した同縮尺の比較。形状の補正・描き足しなし。'),
            'image': str(actual.relative_to(REPO)), 'caption': caption, 'status': status,
            'models': record.get('source_models', record.get('models', [])),
            'case_ids': record.get('case_ids', record.get('pose_ids', [])),
            'same_scale': record.get('same_scale', True), 'ledger': ledger}
    PAGES.append(page)
    return page


def optional_figure(name, title, caption, models=None):
    path = HERE / 'figures' / name
    if not path.exists():
        return False
    figure_page({'id': path.stem, 'title': title, 'path': str(path.relative_to(REPO)),
                 'subtitle': '保存原本から算出した設計値と、同版の比較図。',
                 'same_scale': name != 'rule-continuity.png',
                 'source_models': models or []}, caption)
    return True


def comparison_metrics(cases):
    result = {}
    for case in cases:
        path = REPO / case['path']
        if sha(path) != case['sha256']:
            raise ValueError(('Comparison source changed', case['id']))
        audit = common_audit.audit_model(json.loads(path.read_text(encoding='utf-8')), include_contacts=False)
        result[case['id']] = audit
    return result


def source_name(path):
    return Path(path).name.replace('__measurement.bbmodel', '').replace('__T.bbmodel', '').replace('__seat.bbmodel', '')


def prepare():
    PAGES.clear()
    INPUT_HASHES.clear()
    comparison = read('comparison-cases.json')
    figures = read('comparison-figures.json')['figures']
    inherited = read('inherited-audit.json')
    derivatives = read('derivative-cases.json')
    solutions = read('input-solutions.json')
    sweep = read('family-sweep-independent.json')
    atlas = read('measured-case-review.json')
    poses = read('pose-coverage.json')
    approval = read('approved-small-reference.json')
    catalog = read('review-catalog.json')
    application = read('application-status.json')
    delivery = read('delivery-figures.json', required=False) or {'figures': []}
    delivery_figures = {f['id']: f for f in delivery['figures']}
    independent = read('independent-derivative-audit.json', required=False)
    current_independent = read('approved-reference-independent-audit.json')
    pose_integration = read('approved-pose-integration-audit.json')
    if not current_independent.get('pass'):
        raise ValueError('The current approved-reference audit must pass')
    metrics = comparison_metrics(comparison['cases'])
    cm = {c['id']: c for c in comparison['cases']}
    fm = {f['id']: f for f in figures}
    summary = derivatives['summary']
    source_count = derivatives['source_count']
    new_count = derivatives['new_derivative_count']
    signatures = solutions['solutions']
    visible_count = atlas['visible_case_count']
    little = metrics['small-broad-root']['sides']['R']
    middle = metrics['middle-broad-root']['sides']['R']
    standard = metrics['current-standard']['sides']['R']
    current = metrics['standard-junction']['sides']['R']
    old1 = metrics['old-s180']['sides']['R']
    old2 = metrics['old-s220']['sides']['R']
    large = metrics['large-retained']['sides']['R']
    extension = metrics['large-extension']['sides']['R']
    root = little['root_section']
    if cm['small-broad-root']['path'] != approval['reference_model']:
        raise ValueError('The active small comparison is not the approved original')
    if cm['small-broad-root']['sha256'] != approval['reference_model_sha256']:
        raise ValueError('The approved small reference hash does not match')
    approved_inputs = approval['inputs']

    PAGES.append({'kind': 'cover', 'title': 'LifeRP 01-01\nバストの共通ルール R3',
        'subtitle': '承認基準反映版：回収した右案を小さめの見た目の基準として展開する。',
        'summary': [
            f'右案 R3-D134 を小さめの見た目の基準として承認。画像に使った編集原本をSHA-256で照合し、そのまま使う。',
            f'小さめの出幅 P={fmt(little["projection_u"],6)}uを保持。中間・大きめ・薄い胸郭・Lean・指定姿勢へ共通の付け根と突き抜け判定を適用。',
            f'既存 {source_count} 原本を同じ基準で照合。修正候補 {new_count} 原本、保持形と不成立診断を分けて記録。',
            '小さめ基準以外の外観は要判断。Blockbench再読込は別枠・未実施。全体の正式採用なし、01-02・MOD実装は未着手。'],
        'note': '承認された比較画像と完全精度の入力を先に示し、主要比較、成立範囲、静止姿勢、全測定ケースへつなぐ。',
        'source': 'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/dafd59e0ae6ac4e33a49600fdb83ed5815727683/docs/experience-design/design-person/01-01/final-review-r2/README.md'})

    figure_page({'id': 'approved-small-reference', 'title': '承認された小さめの見た目',
                 'path': approval['comparison_image'], 'sha256': approval['comparison_image_sha256'],
                 'source_models': [approval['source_model'], approval['reference_model']],
                 'case_ids': ['old-s180', 'small-broad-root'], 'same_scale': True},
        f'左がR2・31頁の旧S1.80u、右が承認されたR3-D134。両方の前への出幅は{fmt(little["projection_u"],9)}u。右案の立方体の一辺・面角・基準頂点を画像に使った原本から回収し、似た形で置き換えていない。',
        '右案：小さめの見た目の基準として承認。全体の正式採用・他入力の外観承認・実アプリ確認は別。',
        ledger='data/approved-small-reference.json')
    exact_rows = [[label, repr(approved_inputs[key]) + unit] for key,label,unit in [
        ('edge_u','一辺 S',' u'),('yaw_deg','開き α',' °'),('pitch_deg','面角 φ',' °'),
        ('anchor_x_u','基準頂点の左右距離 a',' u'),('top_clearance_u','上面からの下がり q',' u'),
        ('front_inset_u','前面から内部への入り d',' u')]]
    exact_rows += [['前への出幅 P', repr(approval['target_projection_u'])+' u'],
                   ['原本のSHA-256', approval['reference_model_sha256']],
                   ['承認範囲', approval['approval_scope_ja']]]
    table_page('承認原本と完全精度の設定値', ['入力・識別', '回収した値'], exact_rows,
        '上表は制作設定値。保存頂点からの再計測値は浮動小数の末尾差を区別してJSONに併記する。原本バイトは変更しない。胸郭は6.20×3.60×3.20u、左右各1個の真立方体。',
        [1.35,3.25],font_size=10.0,
        links=[{'label':'承認原本・入力・画像の同一性','path':'data/approved-small-reference.json'},
               {'label':'承認された編集原本','path':approval['reference_model']}])

    if 'major-size-comparison' in delivery_figures:
        figure_page(delivery_figures['major-size-comparison'],
            '承認された小さめD134、中間D011、既存大きめを同じ縮尺で比較する。前への出幅P、付け根と面の向き、左右各1個の立方体の構成を確認する。標準の脇接合候補は後続の標準比較へ。',
            '小さめD134は見た目基準承認。その他は同じ共通条件を適用した外観レビュー対象。')

    compare_notes = {
        'comparison-front': '上段は外観不採用の旧 S1.80 / S2.20。中段は承認小さめR3-D134と、旧S2.20の出幅を保つ中間R3-D011。下段は現行標準の原本と、数値条件を満たす既存大きめ。基準原本は上書きしない。',
        'comparison-side': f'承認小さめは付け根が胸郭上面から{fmt(root["start_depth_below_top_u"])}u下で始まり、胸郭底から{fmt(root["return_height_above_bottom_u"])}u上まで続く。小さめと中間のPは{fmt(little["projection_u"])}→{fmt(middle["projection_u"])}u。付け根の出始め・戻りを全サイズで同じ高さに固定する式ではない。',
        'comparison-under': '斜め下では、旧小さめの短い付け根と下側の切れ方、新候補の胸郭への戻りを比較する。現行標準は原本のまま表示し、脇の微小な突出を後の拡大図で分離して示す。',
        'section-x1p5': 'X=1.50uの実断面。色面は保存立方体と切断面の交点。承認基準と各節点の保存値を保ってつなぎ、付け根の幅・高さ・下側の戻りを共通条件で確認する。投影輪郭と固定X断面を混同しない。',
        'section-x2p75': 'X=2.75u の外側断面。旧小さめの箱がこの位置へ届くか、新候補の付け根が外側まで続くかを確認する。断面が現れない箇所は図の欠落ではなく、そこに立方体がないことを示す。',
        'section-horizontal': '胸郭上面から2.00u下の水平断面。左右各1個の立方体、中央奥の胸郭、外向きの開き、胸郭前面への接合位置を同じ高さで比較する。'}
    for key in comparison['comparison_order']:
        if key not in cm:
            raise ValueError(('Unknown comparison order case', key))
    for key in ['comparison-front', 'comparison-side', 'comparison-under', 'section-x1p5', 'section-x2p75', 'section-horizontal']:
        figure_page(fm[key], compare_notes[key], '旧S1.80 / S2.20：外観不採用。R3-D134：小さめの見た目基準として承認。その他の外観は要判断。')

    table_page('共通の合格基準案', ['確認軸', '今回の判定方法'], [
        ['形の構成', '左右各1個の立方体。D系の回転と基準頂点を維持。追加箱・非等方拡大・メッシュ化・面や角の削除なし。'],
        ['前へのふくらみ', '胸郭前面より前の意図したふくらみを許容。前への出幅 P を、立方体の一辺 S や箱体積と区別する。'],
        ['胸郭への接合', '胸郭前面より後ろの立方体片を切り出し、脇・背中・上下への突出を実頂点と交点から調べる。胸郭内の重なりは許容。'],
        ['付け根の広さ', '片側の幅が胸郭半幅の75%以上、高さが胸郭高の60%以上。小箱が上部だけに付く形を見つけるための設計案。'],
        ['出始め・戻り', '出始めは胸郭上面から高さの25%以内。下側の戻りは胸郭底から高さの30%以内。胸郭底と同じ高さには固定しない。'],
        ['左右・姿勢', '左右の鏡像と中央の露出を確認。静止姿勢では腕などとの交差が胸郭の外へ出ていないかを別に確認。'],
        ['数値と外観', '小さめR3-D134の見た目は承認済み。共通の数値条件とその他の外観判定、全体の正式採用は分ける。']],
        '75% / 60% / 30% / 25% は今回の造形判断用の提案値。解剖学的な基準でも正式採用済みの仕様でもない。',
        [1, 3.7], links=[{'label': '全351原本の判定CSV', 'path': 'data/inherited-audit.csv'}])

    rows = []
    for key in ['old-s180', 'old-s220', 'small-broad-root', 'middle-broad-root', 'current-standard', 'standard-junction', 'large-retained', 'large-extension']:
        r = metrics[key]['sides']['R']; rs = r['root_section']
        verdict = ('小さめの見た目基準承認' if key == 'small-broad-root' else
            ('付け根不足' if metrics[key]['proposed_broad_root_gate']['pass'] is False else ('脇の接合不成立' if metrics[key]['geometry_gate']['pass'] is False else '数値条件内・外観要判断')))
        rows.append([title_for_case(cm[key]), f'{fmt(r["edge_u"],3)} / {fmt(r["projection_u"],4)}',
                     f'{percentage(rs["width_over_chest_halfwidth"])} / {percentage(rs["height_over_chest_height"])}',
                     fmt(rs['return_height_above_bottom_u'],4), verdict])
    table_page('小ささは出幅で読む', ['比較入力', 'S / P [u]', '付け根 幅/高', '戻り [u]', '判定'], rows,
        '幅は胸郭半幅に対する片側付け根、高さは胸郭高に対する割合。「戻り」は胸郭底からの距離。表示値は閲覧用の丸め値。完全精度は原本とJSONを使う。',
        [1.6,1.1,1.05,.8,1.45], font_size=9.0)

    text_page('承認基準と各入力の出幅を引き継ぐ', [
        {'heading': '画像に使った小さめを端点にする', 'text': f'主比較の小さめは、承認されたR3-D134の原本そのもの。P={fmt(little["projection_u"],6)}u、S={fmt(little["edge_u"],6)}u、面角{fmt(approved_inputs["pitch_deg"],6)}°。旧草稿の別候補P=0.482278uは履歴として保持し、承認基準へ代用しない。'},
        {'heading': '中間も元の出幅を保つ', 'text': f'旧S1.80からの修正D134はP={fmt(old1["projection_u"],6)}u、旧S2.20からの中間D011はP={fmt(old2["projection_u"],6)}uを保つ。主比較の小さめと中間は、この個別修正原本を直接参照する。元の胸郭・胴・腕は変更しない。'},
        {'heading': '全体格へ適用するもの', 'text': '共通にするのは立方体の構成、前面と接合部の区別、付け根の評価、入力の不成立を記録する方法。標準胸郭で作った1本の曲線を、異なる胸郭へ無検証で適用する規則ではない。'}],
        links=[{'label': '比較入力', 'path':'data/comparison-cases.json'}, {'label':f'個別修正{len(signatures)}入力','path':'data/input-solutions.json'}])

    rule = comparison['proposed_rule']
    if rule.get('kind') != 'piecewise_smoothstep_saved_nodes':
        raise ValueError('Approved-reference five-node trajectory is required')
    node_text='、'.join(f't={n["t"]:g}でP={fmt(n["projection_u"],6)}u' for n in rule['nodes'])
    text_page('承認原本からつなぐ連続変形', [
        {'heading': '保存した5節点をそのまま使う', 'text': '承認小さめD134、中間D011、標準の脇接合候補、既存大きめとの中間、既存大きめをt=0、0.5、1、1.5、2に置く。'+node_text+'。各節点は保存原本の6入力と一致する。'},
        {'heading': '6入力を各区間で滑らかにつなぐ', 'text': '区間内のu=(t−t_i)/(t_{i+1}−t_i)、w=u²(3−2u)として、p(t)=p_i+w(p_{i+1}−p_i)。pはS・開きα・面角φ・a・q・d。付け根の出始め・戻りを固定する旧草稿の式は使わず、承認基準を変形せずに端点として保つ。'},
        {'heading': '連続性と成立範囲を別に確認する', 'text': f'区間端で値が一致し、smoothstepの端点微分が0なので入力値と一階微分が接続する。独立計算で{sweep["unique_sample_count"]:,}点を確認し、出幅の単調性、胸郭包含、付け根条件を照合する。有限の点検であり、全体格の任意入力域や動作中の合格ではない。'}],
        links=[{'label':f'独立した{sweep["unique_sample_count"]:,}点の記録','path':'data/family-sweep-independent.json'}])
    continuity_present = optional_figure('rule-continuity.png', '中間サイズの連続性',
        f'承認小さめを端点にした標準胸郭の曲線を{sweep["unique_sample_count"]:,}点で確認。出幅・一辺・基準頂点・付け根を分け、節点と区間内を照合。小さめ基準の承認と、曲線全域の外観承認は別に扱う。')
    sweep_rows = []
    for r in sweep['results']:
        sweep_rows.append([str(r['trajectory_t_interval']), f'{r["sample_count"]:,}',
            f'{fmt(r["projection_range_u"][0],5)} - {fmt(r["projection_range_u"][1],5)}',
            fmt(r['minimum_flank_clearance_u'],6), fmt(r['minimum_bottom_clearance_u'],6),
            '数値条件内' if r['all_sampled_geometric_and_proposed_screen_constraints_pass'] else '要確認'])
    table_page('連続曲線の有限検査', ['区間 t','点数','出幅 P [u]','脇余白 [u]','下余白 [u]','結果'], sweep_rows,
        f'区間を別々に数えると {sweep["sample_count_including_shared_endpoints"]:,} 点。共通端点を除く実位置は {sweep["unique_sample_count"]:,} 点。余白は保存精度での静的値であり、動作中の安全余裕を意味しない。',
        [1.0,.6,1.5,1.0,1.0,.9], font_size=9.0)

    figure_page(fm['standard-junction'],
        f'旧標準は前面より後ろの接合片が脇へ {fmt(standard["backing_overflow_u"]["flank"],9)}u 出ていた。修正候補はaだけを0.2825615443→0.25uへ変え、S・開き・面角・P={fmt(standard["projection_u"],6)}uを保持。基準原本は上書きしない。',
        '現行標準：原本保持・新しい脇判定は不成立。a変更候補：数値条件内・外観要判断。')
    flank_present = optional_figure('standard-flank-detail.png', '標準の脇 / 前面と接合片を分ける',
        f'前への意図したふくらみと、胸郭前面より後ろの脇突出を切り分ける。旧標準の {fmt(standard["backing_overflow_u"]["flank"],9)}u は接合片の突出。前面より前にある角の最大Xだけでは不成立を決めない。',
        [cm['current-standard']['path'], cm['standard-junction']['path']])
    figure_page(fm['large-extension'],
        f'既存の大きめ中間・大きめは形を保持。追加比較は一辺S={fmt(extension["edge_u"],3)}uでも、出幅P={fmt(extension["projection_u"],6)}uへ増える。大きさの上限をSだけで決めず、胸郭接合・付け根・姿勢の成立を照合する。',
        '大きめの追加比較は有限例。任意の上限や全体格での成立を保証しない。')

    current_decisions = catalog['registered_source_decisions']
    current_decision_labels = {**DECISION_JA,
        'RETAINED_REFERENCE_WITH_POSE_LIMIT':'保持・追加姿勢に制限あり'}
    table_page(f'既存原本{source_count}点の扱い', ['区分','原本数','この版での扱い'], [
        [current_decision_labels[k], str(current_decisions[k]), {
         'RETAIN_NO_EXTERNAL_CONTOUR':'外へ胸の輪郭がない原本。小さめの付け根条件を機械的に押し付けず保持する。',
         'REVISED_CANDIDATE_REVIEW':'旧出幅を保ち、接合または付け根の数値条件を満たす候補を別保存する。',
         'RETAIN_PASSING_SHAPE':'共通の数値条件を通る元の保存形状を保持。数値通過は外観採用を意味しない。',
         'EXPLICIT_OPENING_ALTERNATIVE_REVIEW':'元の開きで成立しない・成立候補が見つからない入力を明示し、開きを変えた別案を並べる。',
         'RETAINED_REFERENCE_WITH_POSE_LIMIT':'薄い胸郭・大きめの測定直立・T・座位は保持。同じ元入力の身構えは不成立。a=0.22uの位置候補は姿勢節へ。',
         'RETAIN_ORIGINAL_DIAGNOSTIC':'既存の不成立証拠を残す。候補や合格数へ含めない。'}[k]]
        for k in current_decisions],
        f'{source_count}原本の元SHA-256は全件一致。初期の保持{summary["RETAIN_PASSING_SHAPE"]}原本は、追加姿勢の確認後に保持{current_decisions["RETAIN_PASSING_SHAPE"]}点と姿勢条件付き{current_decisions["RETAINED_REFERENCE_WITH_POSE_LIMIT"]}点へ分けた。新しい個別修正は{new_count}原本、{len(signatures)}種類の入力組合せ。原本数・測定ケース数・姿勢数を合算しない。',
        [1.7,.6,3.0], links=[{'label':f'全{source_count}原本の現行判定','path':'data/review-register.csv'}, {'label':'元の監査値','path':'data/inherited-audit.csv'}])

    alt_rows = []
    for r in signatures:
        if not r.get('explicit_opening_alternative'):
            continue
        cert=r['root_width_certificate']; ni=r['solution']['inputs']; oi=r['original_inputs']
        proof='幅の必要条件で不成立' if cert.get('fixed_opening_proven_infeasible_for_proposed_width') else '有限探索で候補未発見'
        alt_rows.append([r['signature_id']+'\n'+source_name(r['source_example']), fmt(r['target_projection_u'],4),
                         f'{fmt(oi["yaw_deg"],2)} → {fmt(ni["yaw_deg"],4)}', proof])
    table_page('開きを変える必要がある入力を明示', ['入力 / 比較元','保持するP [u]','開きα [°]','元入力の扱い'], alt_rows,
        '出幅を保ち、開きの変更を別入力として保存。「探索で未発見」は不可能の証明ではない。必要条件による不成立と区別する。',
        [2.1,1,1.25,1.5], font_size=9.0, links=[{'label':'不成立理由・成立候補','path':'data/input-solutions.json'}])

    reduced_signatures = [r for r in signatures
        if r['solution']['inputs']['edge_u'] < r['original_inputs']['edge_u'] - 1e-8]
    if reduced_signatures:
        reduced_rows=[]
        reduced_file_count=sum(1 for r in derivatives['rows'] if r.get('inputs') and
            r['inputs']['edge_u'] < r['original_inputs']['edge_u'] - 1e-8)
        for r in reduced_signatures:
            before,after=r['original_inputs'],r['solution']['inputs']
            cert=r['root_width_certificate']
            reduced_rows += [
                ['対象',r['signature_id']+' / '+source_name(r['source_example'])],
                ['前への出幅Pを保持',repr(r['target_projection_u'])+' u'],
                ['一辺Sの明示変更',repr(before['edge_u'])+' → '+repr(after['edge_u'])+' u'],
                ['開きαの明示変更',fmt(before['yaw_deg'],6)+' → '+fmt(after['yaw_deg'],9)+'°'],
                ['元入力の原因',f'元のP・開きでの付け根幅の上限{fmt(cert["all_edge_lengths_root_width_upper_bound_u"],6)}uが、必要幅{fmt(cert["required_root_width_u"],6)}uに届かない。'],
                ['成立として記録する条件','変更後のS・開き・面角・a/q/dを一組の別入力として保存する。Sを元の値に固定した条件の成立とは数えない。']]
        table_page('一辺が減る別入力を明記する', ['確認点','記録'], reduced_rows,
            f'該当{reduced_file_count}原本は同じ入力の身体・姿勢出力。Pを小さくする自動補正ではないが、Sは減っているため変更を明示する。変更前のS固定原本・不成立理由を保持し、下の比較図と完全精度JSONへ対応させる。',
            [1.1,3.6],font_size=9.7,
            links=[{'label':'全変更値と元条件','path':'data/input-solutions.json'}, {'label':'対象原本の対応','path':'data/derivative-cases.json'}])

    atlas_by_id = {c['id']: c for c in atlas['cases']}
    for f in atlas['figures']:
        if not f['id'].startswith('boundary-'):
            continue
        ids=f.get('case_ids',[])
        detail=[]
        for cid in ids:
            c=atlas_by_id.get(cid)
            if c and c.get('inputs'):
                ni=c['inputs'];oi=c.get('original_inputs',{})
                detail.append(f'{title_for_case(c)}：開き {fmt(oi.get("yaw_deg"),2)}→{fmt(ni.get("yaw_deg"),4)}°。')
                if ni.get('edge_u',0) < oi.get('edge_u',0)-1e-8:
                    detail.append(f'一辺も{fmt(oi["edge_u"],4)}→{fmt(ni["edge_u"],6)}uへ明示変更。元のS固定の成立ではない。')
        figure_page(f, ''.join(detail)+'薄い胸郭・Lean・低身長に対する元の形と別入力候補。出幅を保つために何を変えたかを図と台帳で対応させる。',
            '元入力の不成立・候補未発見を保持。別入力候補の外観は要判断。')

    if 'thin-lean-size-comparison' in delivery_figures:
        figure_page(delivery_figures['thin-lean-size-comparison'],
            '薄い胸郭とLeanの小さめ・中間・大きめを同じ縮尺で比較する。各元入力の前への出幅Pを保ち、必要な開きや位置の変更を明示する。薄い胸郭の大きめは、姿勢で不成立が残る元入力とa=0.22uの別入力を混同しない。',
            '体格別候補の外観は要判断。小さめ基準の承認をこの全ケースへ転記していない。',
            ledger='data/delivery-figures.json')

    family_rows=[]
    for family in poses['families']:
        family_rows.append([family.get('label_ja',family['id']), str(len(family['pose_ids'])),
                            str(family['pass_count']), str(family['failure_count']),
                            '外観要判断' if not family['failure_count'] else '不成立を別保存'])
    table_page('同じ胸版で静止6姿勢を確認', ['胸・体格','姿勢数','数値条件内','不成立','扱い'], family_rows,
        f'登録{poses["family_count"]}系統、計{poses["posture_count"]}姿勢。既存の同版姿勢{poses["reused_posture_count"]}点を再利用し、新規は{poses["new_posture_count"]}点。胸以外の形や腕を自動で動かして通過させない。中間D011では胸以外の26部位のUV配置をD011アトラスへ引き継ぐ。非胸部の頂点・骨格は保持する。',
        [2.8,.7,.85,.7,1.5], font_size=9.3,
        links=[{'label':'全姿勢の入力・接触判定','path':'data/pose-coverage.json'}])

    failures=[p for p in poses['poses'] if not p.get('allowed',False)]
    if failures:
        failrows=[]
        for p in failures:
            contacts=p.get('pose_audit',{}).get('external_bust_intersections',[])
            maxoutside=max((x.get('outside_chest_u') or 0 for x in contacts),default=0)
            failrows.append([p.get('family_label_ja',p['family_id']),p.get('posture_label_ja',p['posture_key']),
                             fmt(maxoutside,9),'; '.join('/'.join(x.get('parts',[])) for x in contacts)])
        table_page('静止姿勢で残った不成立', ['体格・入力','姿勢','胸郭外への交差 [u]','干渉した部位'],failrows,
            '胸単体の接合が数値条件内でも、腕と近づく姿勢では交差が起きる。失敗原本を残し、別入力の修正候補と混ぜない。',
            [1.6,.9,1.25,2.3],font_size=9.4)
    position_alternative = poses.get('thin_large_position_alternative')
    if position_alternative:
        original = position_alternative['original_inputs']
        revised = position_alternative['new_inputs']
        text_page('薄い胸郭・大きめ / 位置だけの別候補', [
            {'heading': '一辺と方向を保つ', 'text': f'身構えで残った交差に対し、基準頂点の左右位置aだけを {fmt(original["anchor_x_u"],10)}→{fmt(revised["anchor_x_u"],2)}u へ変更した。S={fmt(revised["edge_u"],2)}u、開き={fmt(revised["yaw_deg"],2)}°、面角={fmt(revised["pitch_deg"],2)}°、q/dは元の値を保つ。腕の追加調整は行わない。'},
            {'heading': '全6姿勢で同じ入力を使う', 'text': 'a=0.24uでは胸郭外への交差が残り、a=0.22uの明示候補では記載した6姿勢が数値条件内となった。姿勢ごとに胸を動かす規則ではない。測定直立・T・座位の3原本も同じ入力で別保存した。'},
            {'heading': '元の成立形と失敗原本は残す', 'text': '旧入力で成立していた5姿勢を保持し、身構えの不成立1姿勢も診断として残す。新しい位置候補の6姿勢は別の系統として数える。位置変更後の見え方は外観レビューで判断する。'}],
            links=[{'label': '位置の試行・同版6姿勢', 'path':'data/pose-coverage.json'}])
    for f in poses.get('figures',[]):
        family = next((c for c in poses['families'] if c['id']==f.get('family_id')),None)
        pids=f.get('pose_ids',[]); represented=[p for p in poses['poses'] if p['id'] in pids]
        nf=sum(not p.get('allowed',False) for p in represented)
        if f.get('kind')=='explicit_position_alternative_before_after':
            caption='薄い胸郭・大きめの身構え。左はa=0.2825615443uの不成立、右はa=0.22uの明示候補。S・開き・面角・q/d・胸以外の形・腕の姿勢を保つ。赤い注記は元の交差位置、緑は修正側の対応位置。'
            status='元入力：不成立を保持。a=0.22u候補：同じ胸入力で6姿勢が数値条件内・外観要判断。'
        elif f.get('kind')=='contact_failure_detail':
            caption='胸郭外へ出た接触部分を拡大。腕の姿勢を自動変更せず、不成立原本を比較に残す。修正候補がある場合も、この失敗記録は削除しない。'
            status='不成立の証拠。候補・合格数に含めない。'
        else:
            labels='・'.join(p.get('posture_label_ja',p['posture_key']) for p in represented)
            caption=(labels+'。' if labels else '')+'同じ入力の胸を保存姿勢の胸郭へ移す。支持足・視線・胸郭外の交差を確認し、動作中の接触や物理重心とは分ける。'
            status=f'この図の{len(represented)}姿勢中、数値条件内 {len(represented)-nf} / 不成立 {nf}。外観要判断。'
        if f.get('family_id') == 'small-broad-root':
            status += ' 小さめ基準の見た目は承認済み。この姿勢ごとの外観承認は別。'
        figure_page(f,caption,status,ledger='data/pose-coverage.json')

    text_page('全測定ケースの図録へ', [
        {'heading': f'外へ輪郭を持つ{visible_count}ケース', 'text': '次ページ以降は、この版で使用する胸を正面・真横・斜め下から並べた一覧。体格、年齢、胸の大小・開き・面向きの保存済み組合せに共通の判定を適用した。保持した原本と修正候補は、図中のIDから同じ判定台帳へたどれる。'},
        {'heading':'外部輪郭がない原本', 'text': f'{summary["RETAIN_NO_EXTERNAL_CONTOUR"]}原本は、左右の胸箱が存在しないか、箱が胸郭内に収まり外部輪郭を作らないため、その状態を保持する。そこへ新しい胸の突出を追加する作業はしていない。'},
        {'heading':'「全パターン」の範囲', 'text': f'今回の全件は保存済み{source_count}原本と、明示して追加した比較・影響姿勢を指す。任意の年齢×身長×体格×サイズ×姿勢の連続した全組合せを検証済みとは扱わない。'}],
        links=[{'label':f'{visible_count}ケースの対応原本','path':'data/measured-case-review.json'}, {'label':f'{source_count}原本の全判定','path':'data/decision-register.csv'}])
    for f in atlas['figures']:
        if not f['id'].startswith('inventory-'):
            continue
        items=[atlas_by_id[c] for c in f.get('case_ids',[]) if c in atlas_by_id]
        captions=[]
        for c in items:
            a=c.get('audit',{});r=a.get('sides',{}).get('R',{});p=r.get('projection_u')
            captions.append(f'{title_for_case(c)}：P={fmt(p,4)}u、{DECISION_JA.get(c["decision"],c["decision"])}。')
            if c['id'] == 'F-thorax-low-cube-large':
                captions.append('薄胸largeは旧入力の計測比較。身構えでは不成立。位置候補a=0.22uは姿勢節を参照。')
        contains_approved=any(c.get('path',c.get('model_path',c.get('current_path')))==approval['reference_model'] or c['id']=='bust-s180-fixed-direction' for c in items)
        figure_page(f,' '.join(captions),
            '登録ケースの静止形状比較。R3-D134のみ小さめの見た目基準として承認。その他の外観は要判断。' if contains_approved else
            '登録ケースの静止形状比較。この図の各入力の外観は要判断。',ledger='data/measured-case-review.json')

    inputrows=[]
    for r in signatures:
        old=r['original_inputs'];new=r['solution']['inputs']
        inputrows.append([r['signature_id']+'\n'+source_name(r['source_example']),fmt(r['target_projection_u'],5),
            f'{fmt(old["edge_u"],3)}→{fmt(new["edge_u"],4)}',
            f'{fmt(old["pitch_deg"],2)}→{fmt(new["pitch_deg"],3)}',
            f'{fmt(old["yaw_deg"],2)}→{fmt(new["yaw_deg"],3)}',
            '開きも変更' if r.get('explicit_opening_alternative') else '開き保持'])
    table_page(f'個別修正の明示入力 / 全{len(signatures)}種類', ['入力 / 元ケース','保持P [u]','一辺S [u]','面角φ [°]','開きα [°]','扱い'],inputrows,
        '位置a/q/dを含む完全精度の入力、変更項目、元入力での不成立理由は input-solutions.json。表示値から原本を再構築せず、保存された完全精度値を用いる。',
        [2.3,1.0,1.25,1.25,1.25,.9],font_size=8.8,
        links=[{'label':f'{len(signatures)}入力の完全精度','path':'data/input-solutions.json'}])

    independent_status = ('未取得' if independent is None else
        f'{independent["new_derivative_count"]}派生を別に読み戻して数値条件を照合。元出幅の最大誤差は{independent["maximum_projection_error_u"]:.3g}u')
    text_page('確認した範囲と、未実施の確認', [
        {'heading':'同版で揃えたもの', 'text': f'比較図・原本・入力・判定・姿勢図をR3承認基準反映版で対応させた。元{source_count}原本は上書きなし。現行新規{catalog["new_model_count"]}点、履歴{catalog.get("historical_model_count",0)}点、保存総数{catalog.get("stored_model_count",catalog["new_model_count"])}点を区別する。個別派生{new_count}原本の独立照合は「{independent_status}」。承認基準に関わる{pose_integration["affected_pose_count"]}姿勢の更新も同版で再照合し、旧草稿の217原本監査を現在の件数へ流用しない。PDF検版は同じPDFの刊行記録へ対応させる。'},
        {'heading':'小さめ基準の承認と、他入力の判定', 'text': '比較画像の右案R3-D134は、小さめの見た目の基準としてユーザー承認済み。その他のサイズ・体格・姿勢の外観、共通閾値、全体の正式採用は別の状態として記録する。有限の幾何・接合・付け根・静止接触の通過を、全入力や動作中の合格へ広げない。'},
        {'heading':'Blockbenchと次工程', 'text': f'実アプリの「開く→別名保存→再読込」は別枠・未実施。R2必須{application["original_R2_required_checks"]}件と現行新規{application["new_saved_models"]}原本の台帳を残す。JSON・頂点・UVの検査を再読込合格へ読み替えない。正式採用、mainへのマージ、01-02、MOD実装には進まない。'}],
        links=[{'label':'編集原本と判定の入口','path':'README.md'},{'label':'再読込の旧環境記録','path':'https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/dafd59e0ae6ac4e33a49600fdb83ed5815727683/docs/experience-design/design-person/01-01/final-review-r2/application-validation/2026-12-13-attempt-01/README.md'}])

    report = {'edition': EDITION, 'revision':'承認基準反映版', 'title':'LifeRP 01-01 バスト全サイズの共通ルール R3 承認基準反映版',
        'date':'2026-12-13 JST', 'source_ref':os.environ.get('LIFERP_R3_SOURCE_REF','work/bust-deformation-v05'),
        'inherited_source_ref':comparison['source_ref'], 'input_manifest_sha256':INPUT_HASHES,
        'summary':{'inherited_sources':source_count,'new_derivatives':new_count,
            'decisions':current_decisions,'initial_derivative_decisions':summary,
            'input_signature_count':len(signatures),'visible_measured_cases':visible_count,
            'pose_families':poses['family_count'],'pose_count':poses['posture_count'],
            'pose_numeric_pass':poses['passed_count'],'pose_failures':poses['failure_count'],
            'new_poses':poses['new_posture_count'],'reused_poses':poses['reused_posture_count'],
            'family_sweep_unique_points':sweep['unique_sample_count'],
            'current_new_model_count':catalog['new_model_count'],
            'historical_model_count':catalog.get('historical_model_count',0),
            'stored_model_count':catalog.get('stored_model_count',catalog['new_model_count']),
            'current_review_entry_count':catalog['current_review_entry_count']},
        'composition_dependencies':{'independent_derivative_audit_present':independent is not None,
            'approved_reference_independent_audit_present':True,
            'rule_continuity_figure_present':continuity_present,'standard_flank_detail_present':flank_present,
            'major_size_summary_present':'major-size-comparison' in delivery_figures,
            'thin_lean_summary_present':'thin-lean-size-comparison' in delivery_figures},
        'formal_adoption':False,'application_roundtrip':'NOT_EXECUTED','appearance_adopted':False,
        'approved_small_visual_reference':{'model':approval['reference_model'],
            'sha256':approval['reference_model_sha256'],'status':approval['approval_status'],
            'scope_ja':approval['approval_scope_ja']},
        'pages':PAGES}
    target = DATA / 'report.json'
    target.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'path':str(target),'planned_pages_before_table_pagination':len(PAGES),
        'summary':report['summary'],'dependencies':report['composition_dependencies']},ensure_ascii=False))
    return report


if __name__ == '__main__':
    prepare()
