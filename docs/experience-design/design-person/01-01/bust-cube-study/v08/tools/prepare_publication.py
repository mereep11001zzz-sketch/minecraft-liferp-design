#!/usr/bin/env python3
"""Seal the visually reviewed v08 files and record the publication audit."""
from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
BASE = 'c6eb61d0e71bc047fe9f49db1ccd5a4564ae36d7'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read(rel):
    return json.loads((HERE / rel).read_text())

def write(rel, obj):
    (HERE / rel).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')

def main():
    layout = read('data/pdf-layout.json')
    assert layout['visual_review_complete'], 'Finish full-page visual proof before sealing.'
    pdf = (HERE / 'review.pdf').read_bytes()
    assert layout['page_count'] == 24 and layout['pdf']['sha256'] == sha(pdf)
    assert all(c['text_crop_pass'] and c['image_count'] > 0 for c in layout['page_checks'])
    assert all(v['pass'] for c in layout['page_checks'] for v in c['image_aspect_checks'])
    sources = read('data/source-register.json')
    for item in sources['sources']:
        actual = (REPO / item['path']).read_bytes()
        assert sha(actual) == item['sha256']
        original = subprocess.check_output(['git', 'show', sources['user_frozen_commit'] + ':' + item['path']], cwd=REPO)
        assert actual == original
    protected = [
        'docs/experience-design/design-person/01-01/bust-cube-study/v01',
        'docs/experience-design/design-person/01-01/bust-cube-study/v02',
        'docs/experience-design/design-person/01-01/bust-cube-study/v03',
        'docs/experience-design/design-person/01-01/bust-cube-study/v04',
        'docs/experience-design/design-person/01-01/bust-cube-study/v05',
        'docs/experience-design/design-person/01-01/bust-cube-study/v06',
        'docs/experience-design/design-person/01-01/bust-cube-study/v07',
        'docs/experience-design/design-person/01-01/body-r5',
        'docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17',
    ]
    assert not subprocess.check_output(['git', 'diff', '--name-only', BASE, '--', *protected], cwd=REPO)
    cases = read('data/cases.json')['cases']
    geometry = read('data/independent-geometry.json')
    assert len(cases) == 11 and len(geometry['cases']) == 11
    assert sum(c['static_geometry_pass'] for c in geometry['cases']) == 8
    assert geometry['source_preservation_pass']
    source_model = json.loads((REPO / sources['sources'][0]['path']).read_text())
    source_non_bust = [e for e in source_model['elements'] if e['name'] not in ('breast_R', 'breast_L')]
    for case in cases:
        model = json.loads((REPO / case['path']).read_text())
        assert len(model['elements']) == 29
        assert [e for e in model['elements'] if e['name'] not in ('breast_R', 'breast_L')] == source_non_bust
    assert (HERE / 'models/D-standard-v06.bbmodel').read_bytes() == (REPO / sources['sources'][0]['path']).read_bytes()
    entries = []
    with zipfile.ZipFile(HERE / 'editable-models.zip') as z:
        assert z.testzip() is None
        for info in z.infolist():
            data = z.read(info.filename)
            assert data == (HERE / info.filename).read_bytes()
            entries.append({'path': info.filename, 'bytes': len(data), 'sha256': sha(data), 'matches_loose_file': True})
    assert sum(e['path'].endswith('.bbmodel') for e in entries) == 11
    write('data/zip-audit.json', {'path': 'editable-models.zip', 'sha256': sha((HERE / 'editable-models.zip').read_bytes()), 'entries': entries, 'pass': True})
    excluded = {'publication-audit.md', 'data/artifact-manifest.json', 'data/fixed-commit-verification.json'}
    rows = []
    for path in sorted(HERE.rglob('*')):
        if not path.is_file():
            continue
        rel = path.relative_to(HERE).as_posix()
        if rel in excluded or '__pycache__' in path.parts or path.suffix == '.pyc' or (rel.startswith('renders/') and path.suffix == '.json'):
            continue
        data = path.read_bytes()
        rows.append({'path': rel, 'bytes': len(data), 'sha256': sha(data)})
    write('data/artifact-manifest.json', {'edition': 'v08', 'publication_base': BASE, 'excluded_to_avoid_self_reference': sorted(excluded), 'files': rows, 'file_count': len(rows)})
    audit = f'''# v08｜検版と保存後照合

2026-12-12 JSTの依頼に対応。**01-01の比較設計として刊行。全例の完成合格・正式採用なし。**

## 1. 着手時の照合と原本の保持

同じ作業ブランチ `work/bust-deformation-v05` の着手時最新は `{BASE}`、mainは `7d661358c497f54c7fb5433826ce6929d6701178`。後続はv07までで、今回の角基準・7代表点は未保存だった。既存の保存原本と描画・幾何処理を回収し、v08を追加した。

指定基準は `02c1a698b8fe58d67ee79fdfc08a5811d5a0f416` のv06 D-standard。v08のD-standard-v06はバイト一致。B-F2 v17・BODY-R5・v06 Dなどの4原本を固定保存点と照合。v01〜v07、B-F2 v17、BODY-R5の既存ディレクトリに変更なし。全11原本で胸郭・胴を含む27要素を保持した。詳細は[source-register.json](data/source-register.json)と[independent-geometry.json](data/independent-geometry.json)。

## 2. 刊行内容

- 編集可能な全身29要素の原本11点：7代表点＋複合2点＋追加の不合格診断2点。
- 無地の同一条件レンダー55枚、厳密な断面・接続診断54枚。
- 24頁A3横の日本語PDF、原本ZIP、入力・測定台帳、共通配置式、生成・独立検査・描画・組版スクリプト。
- v07の前方移動DとUは履歴。新しいU専用形状は作っていない。

## 3. 幾何と見た目の結果

白丸はup/south共有辺と側面断面の交点P。v06は辺全体が胸郭内で、最小余裕は前0.114582u、上0.020000u、脇0.064688u。標準を押し出していない。

11点の静止幾何は8成立・3不成立。外観は基準保持1・比較条件合格3・不合格7。小ぶり・外寄り・小ぶり＋低めが今回の比較条件への合格。中央寄りは前側付け根空隙、大きめ＋外寄りは上側辺・背面・接続が不成立。大きめ・高め・60°低下試行は下角の外観不合格、77°低めは重さより浅さが強く外観不合格。値を黙って変えず全原本と不合格図を残した。

標準の先端下には実際の空間があり、下空間ゼロとはしていない。胸郭内の付け根面と下の先端縁を分けて測定。境界経路3件は[崩れ始めの記録](data/failure-boundaries.json)へ保存した。Blockbench保存JSONの形状・構造を照合したが、GUIで開いて再保存する往復、アニメーション・実機は未検証。

## 4. 段階確認と全24頁の検版

最初の標準・小ぶり・低め77°は、白丸の辺・付け根・背面・左右の見え方を5視点と独立幾何で確認してから残りを作成した。低め77°の重みの外観は未合格のまま比較を継続した。

**手順上の不足：初期記録には真上・水平断面の画像確認が含まれていなかった。** 水平断面3枚を全例作成後の最終検版で追録・再照合し、ハの字と中央奥の胸郭を確認した。依頼の全視点が後続制作前にそろっていたとは記載しない。[初期記録と追録](data/initial-stage-review.json)、PDF5頁を参照。

全24頁をMuPDFで描画し、担当レビューで各頁を個別に目視。主担当も全頁コンタクトシートと白丸・式・接続・補正・測定表・成立境界の重要頁を拡大確認した。日本語字形、図抜け、文字切れ、ラベル、頁対応、合否、画像の縦横比を照合。最終結果・各頁ハッシュは[pdf-layout.json](data/pdf-layout.json)。図版の入力ハッシュも一致する。モデル・図・PDFの版を混在させていない。

## 5. 刊行版

| 項目 | 値 |
|---|---|
| ファイル | review.pdf |
| 頁数・判型 | 24頁・A3横 |
| bytes | {len(pdf):,} |
| SHA-256 | `{sha(pdf)}` |
| 台帳対象 | {len(rows)}点 |

[原本ZIP照合](data/zip-audit.json)、[成果台帳](data/artifact-manifest.json)。可変の本記録、保存後照合記録、台帳自身は自己参照を避けて成果台帳から除く。

## 6. GitHub保存後の照合

この節は、刊行コミットから別のGitオブジェクト保管先へ取得し直した結果を追記する。保存前の検版を保存後照合へ読み替えない。

## 7. 最初に見る頁と停止範囲

**2頁 → 4・5頁 → 6頁 → 8頁。** 小ぶり補正は7頁、残りの代表点・複合例は9〜16頁、失敗箇所は17・18・22頁、入力と判定一覧は20・21頁。正式採用、MOD実装、01-02へ進めない。
'''
    (HERE / 'publication-audit.md').write_text(audit)
    print(json.dumps({'files': len(rows), 'pdf': layout['pdf'], 'zip_entries': len(entries), 'protected_sources': len(sources['sources']), 'pass': True}, ensure_ascii=False))

if __name__ == '__main__':
    main()
