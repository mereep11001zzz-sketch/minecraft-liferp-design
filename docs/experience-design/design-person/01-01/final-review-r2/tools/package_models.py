#!/usr/bin/env python3
"""Build separated editable/rejected packages and the mandatory app checklist.

Re-running after document publication refreshes package content and hashes.
It never edits a bbmodel or promotes a JSON check into an application pass.
"""
from __future__ import annotations
import argparse,csv,gzip,hashlib,json,os,zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
R1=HERE.parent/'final-review-r1'
EDITION='P01-01-FINAL-REVIEW-R2'

def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p):return str(Path(p).resolve().relative_to(REPO))
def write(p,j):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
def link(path,base,label=None):
    p=REPO/path if str(path).startswith('docs/') else Path(path)
    return '['+(label or p.name)+']('+os.path.relpath(p,base)+')'

def checklist(manifest):
    all_rows=manifest['models']+manifest['rejected_models'];by_path={r['path']:r for r in all_rows}
    chosen={}
    def add(path,reason):
        assert path in by_path,path
        if path not in chosen:chosen[path]=[]
        if reason not in chosen[path]:chosen[path].append(reason)
    for r in all_rows:
        if str(HERE.relative_to(REPO))+'/' in r['path']:add(r['path'],'R2新規原本・必須全件')
    cases={c['id']:c for c in read(HERE/'data/cases-combined.json')['cases']}
    for sex in ('M','F'):
        for pose,path in cases[sex+'-standard']['models'].items():add(path,'男女標準・'+pose)
    for cid,reason in [
        ('AGE-M-0p5-low','乳児・低体長の既存端'),('AGE-F-0p5-high','乳児・高体長の既存端'),
        ('AGE-M-3-low','立位年齢の低身長端'),('AGE-F-3-high','立位年齢の高身長端'),
        ('AGE-M-13-low','成長期の低身長端'),('AGE-F-13-high','成長期の高身長端'),
        ('F-cube-small','R2で再利用したS2.20/80°'),('F-cube-large','R1大きめS2.60/60°'),
        ('F-lean-cube-large','Leanと胸大きめの既存端'),('F-thorax-low-cube-large','薄胸と胸大きめの既存端'),
        ('M-flesh-high','男性高脂肪の既存端'),('F-control-flesh-high','女性高脂肪の独立入力比較')]:
        add(cases[cid]['models']['measurement'],reason)
    diagnostics={r['id']:r for r in read(R1/'data/uv-diagnostics.json')['models']}
    for cid in ['M-standard-checker','F-standard-line']:
        add(diagnostics[cid]['path'],'既存UV診断の実表示・'+cid)
    previous={}
    oldfile=HERE/'data/application-checklist.json'
    if oldfile.exists():previous={r['source_path']:r for r in read(oldfile)['models']}
    audit={r['path']:r for r in read(HERE/'data/uv-audit-combined.json')['models']}
    rows=[]
    for path,reasons in sorted(chosen.items(),key=lambda x:(0 if '男女標準' in ' '.join(x[1]) else 1 if '/final-review-r2/' not in x[0] else 2,x[0])):
        r=by_path[path];actual=sha(REPO/path);assert actual==r['sha256'],path
        row={'check_id':r['model_id'],'source_path':path,'source_sha256':actual,'category':r['category'],
             'selection_reasons_ja':reasons,'new_R2_file':'/final-review-r2/' in path,
             'package':'rejected-diagnostics.zip' if r['category']=='rejected_diagnostic' else 'editable-models.zip',
             'suggested_save_as':'application-roundtrip/'+r['model_id']+'-'+Path(path).name,
             'serialized_JSON_hash_UV_check_pass':audit[path]['pass'] and r['all_declared_hashes_match'],
             'serialized_JSON_check_is_application_evidence':False,
             'open':False,'save_as':False,'reopen':False,
             'geometry_visually_checked':False,'rotations_checked':False,'UV_checked':False,'embedded_images_checked':False,
             'application_name':None,'application_version':None,'saved_as_path':None,'saved_as_sha256':None,
             'screenshot_evidence':[],'checked_at':None,'notes_ja':'未実施。実アプリで開く→別名保存→再読込を行い、原本と照合する。',
             'status':'PENDING_REQUIRED','required':True,'formal_adoption':False}
        # Packaging must not erase an explicit later application record. A hash
        # change resets it. The packager never invents or promotes completion.
        old=previous.get(path)
        if old and old.get('source_sha256')==actual:
            for k in ['open','save_as','reopen','geometry_visually_checked','rotations_checked','UV_checked','embedded_images_checked',
                      'application_name','application_version','saved_as_path','saved_as_sha256','screenshot_evidence','checked_at','notes_ja','status']:
                if k in old:row[k]=old[k]
        rows.append(row)
    j={'edition':EDITION,'required_original_count':len(rows),'new_original_count':sum(r['new_R2_file'] for r in rows),
       'existing_standard_and_boundary_count':sum(not r['new_R2_file'] for r in rows),
       'selection':'Every new R2 candidate/pose/rejected original, both standards in measurement/T/seat, plus enumerated existing boundary/UV representatives.',
       'status':'PENDING_REQUIRED','application_verified_by_this_script':False,
       'all_JSON_checks_are_separate':True,'models':rows}
    write(oldfile,j)
    with (HERE/'data/application-checklist.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
        for r in rows:w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v for k,v in r.items()})
    return j

def index(manifest,check):
    parent=HERE/'models';parent.mkdir(exist_ok=True)
    cases=read(HERE/'data/cases-combined.json')['cases'];poses=read(HERE/'data/postures-combined.json')['poses']
    s=['# R2 編集原本索引','',
       '**112測定ケース・64静止姿勢。候補/静止334原本＋UV診断8原本＝342原本。正式採用なし。**',
       '不成立9原本は別のZIPへ分ける。実アプリの開く・別名保存・再読込は未実施で、最終レビュー完成の必須ゲートを残す。','',
       '[レビュー索引](../README.md) ／ [候補・UV原本ZIP](../editable-models.zip) ／ [不成立診断ZIP](../rejected-diagnostics.zip) ／ [再現入口](../package-README.md)','',
       '[112ケースの入力](../data/input-parameters-combined.csv) ／ [測定CSV](../data/measurements-combined.csv) ／ [完全精度JSON](../data/measurements-combined.json) ／ [部位寸法CSV.gz](../data/part-dimensions-combined.csv.gz) ／ [UV面CSV.gz](../data/uv-faces-combined.csv.gz) ／ [原本ハッシュ台帳](../data/model-manifest.json)','',
       '大きな部位寸法表とUV面表の正本はgzip。値を変えず圧縮しており、候補ZIP内には同じ内容の平文CSVも添える。112ケースの測定CSVは平文のまま。','',
       '## 112ケースの原本','',
       '同じIDの入力・寸法・原本を結ぶ。継承原本は参照先を維持し、新しいモデルを作り直していない。','',
       '| ID | 入力群 | 継承/追加 | 測定 | T | 座位/仰臥 |','|---|---|---|---|---|---|']
    for c in cases:
        ls={pose:link(raw,parent,pose) for pose,raw in c['models'].items()}
        s.append('| '+c['id']+' | '+str(c.get('group') or '基準')+' | '+('R1継承' if c['inherited'] else 'R2追加')+' | '+ls.get('measurement','—')+' | '+ls.get('T','—')+' | '+ls.get('seat',ls.get('supine','—'))+' |')
    s+=['','## 64静止姿勢','','支持足と床、視線、胸と腕の静止交差は保存した有限姿勢の検査。動作中の接触へ広げない。入力と元身体のハッシュは [姿勢台帳](../data/postures-combined.json) を参照。','',
        '| ID | 元体格 | 継承/追加 | 原本 | 判定範囲 |','|---|---|---|---|---|']
    for p in poses:s.append('| '+p['id']+' | '+str(p['body_id'])+' | '+('R1継承' if p['inherited'] else 'R2追加')+' | '+link(p['model_path'],parent)+' | 静止数値成立・外観要判断・実アプリ未実施 |')
    s+=['','## UV診断8原本','','チェック柄・1px線は実UVの確認表示。肌・表情・服の案ではない。','',
        '| ID/役割 | 原本 |','|---|---|']
    for r in manifest['models']:
        if r['category']=='uv_diagnostic':s.append('| '+' / '.join(r['roles'])+' | '+link(r['path'],parent)+' |')
    s+=['','## 不成立9原本は別枠','','候補ZIPへ入れず、[不成立診断ZIP](../rejected-diagnostics.zip) で入力と失敗理由を保持する。UVが通過していても形状が成立するとは限らない。','',
        '| ID/役割 | 原本 | 判定 |','|---|---|---|']
    for r in manifest['rejected_models']:s.append('| '+' / '.join(r['roles'])+' | '+link(r['path'],parent)+' | 未成立・候補外 |')
    s+=['','## 実アプリで確認する対象','',
        f"[対象JSON](../data/application-checklist.json) ／ [記録用CSV](../data/application-checklist.csv)。新規{check['new_original_count']}原本の全件と、男女標準・主要境界・UV代表{check['existing_standard_and_boundary_count']}原本、計{check['required_original_count']}原本を指定した。",'',
        '各行のsource SHA-256を確認して原本を開き、指定した別名へ保存し、保存したファイルを閉じて再読込する。形・回転・UV・内蔵画像を確認し、実アプリ名/版、別名保存ファイルのハッシュ、証拠画像を記録する。元原本は上書きしない。','',
        '一覧の `serialized_JSON_hash_UV_check_pass` はファイル検査の結果。`open`・`save_as`・`reopen` と形/回転/UV/内蔵画像の確認フラグはすべて未実施から始まる。JSONのPASSを実アプリのPASSに置き換えない。','']
    (parent/'README.md').write_text('\n'.join(s))

def instructions(check):
    s=f'''# R2 原本パッケージの再現入口

**編集原本は候補/静止334点＋UV診断8点＝342点。不成立9点は別ZIP。正式採用なし。**

## 最初に開くもの

1. `docs/experience-design/design-person/01-01/final-review-r2/models/README.md` でケースIDを選ぶ。
2. `data/input-parameters-combined.csv` で年齢・身長・骨格・筋肉・脂肪・下腹・胸の入力を照合する。
3. 同じIDの `.bbmodel` をBlockbenchのGeneric Modelとして開く。形・回転・面UV・画像は原本内に保存されている。
4. `data/measurements-combined.json` の完全精度値と `data/part-dimensions-combined.csv.gz` の箱寸法/支点/回転/世界外接を確認する。候補ZIP内には展開済みの同一CSVもある。
5. 実アプリ対象表の原本は別名保存して閉じ、保存したファイルを再読込する。原本を上書きしない。

1ブロック＝1m＝16u、+Y上・−Z前、Y=0床。図中の丸め値より、原本と完全精度JSONを優先する。

完成条件ごとの入力・原本・図・採否は `data/criteria-evidence.json` / `.csv`、全原本の候補/不成立区分とSHA-256は `data/model-manifest.json`、統合数値検査と残るゲートは `data/combined-audit.json` を参照する。胸の入力は `data/bust-inputs.csv` と `data/bust-cases.json`、独立入力の検査は `data/bust-independent-input-audit.json`、年齢の入力と測定は `data/age-inputs-measurements.csv` へ結ぶ。

大きい部位寸法表とUV面表は `data/part-dimensions-combined.csv.gz` / `data/uv-faces-combined.csv.gz` をリポジトリの正本とする。gzipのmtimeは0で、展開後のバイト列は元CSVと完全一致する。[圧縮照合](data/csv-compression-audit.json)にSHA-256を記録。候補ZIPには同じ内容の平文CSVも添える。112ケースの測定表 `measurements-combined.csv` は平文を維持する。UV面表はcategory列で不成立の診断行も区別するが、不成立 `.bbmodel` は別ZIPに置く。

## 2つのZIP

| ZIP | `.bbmodel` の内容 | 用途 |
|---|---|---|
| `editable-models.zip` | 候補/静止334点＋UV診断8点のみ | 編集・採否レビュー・寸法引渡し |
| `rejected-diagnostics.zip` | 不成立9点のみ | 同入力の失敗理由、修正前後の比較 |

両ZIPは元のリポジトリ相対パスを保持する。同じ作業フォルダへ展開すれば索引から対応原本へ進める。共有文書には不成立の説明もあるが、候補ZIPに不成立 `.bbmodel` は含まれない。

**比較図と日本語PDFはZIP同梱対象外。** ZIPと同じ固定GitHub保存点のR2レビュー索引から画像・100頁PDFを開く。別の版の図・PDFと組み合わせない。ZIP自身のハッシュと相互参照する `package-audit`・`delivery-assets` 等の刊行記録もZIPへ同梱せず、同じ保存点のリポジトリ側で確認する。

## 実アプリの必須確認

`data/application-checklist.json` / `.csv` は、**新規{check['new_original_count']}原本全件＋男女標準/主要境界/UV代表{check['existing_standard_and_boundary_count']}原本＝{check['required_original_count']}原本**を指定済み。原本選び直しは不要。

各行の `source_sha256` と実ファイルを照らし、`open` → `save_as` → `reopen` を実施する。形の欠落、箱回転、面UV、内蔵画像、透明余白を確認し、アプリ名/版・保存先/保存ハッシュ・証拠画像を記録する。不成立例は不成立の形が保持されることを確認し、形状採用へ昇格させない。

現状は `PENDING_REQUIRED`。JSON/UV検査の成功は実アプリの成功ではない。このゲートが欠けたまま01-01最終レビュー完成とは扱わない。

接続・起動を試した環境と未実施理由は `data/application-environment.json` に記録する。この記録をモデルの実アプリ合格へ読み替えない。

## 変形規則と再計算

胸・年齢の設計文書と `tools/build_bust_r2.py`、`tools/build_age_r2.py`、`tools/build_postures_r2.py`、計測・監査ツールを同梱する。原本には生成結果の全頂点を決める箱寸法・支点・回転と、画像を含む面UVが保存されるため、原本を開く編集にはZIP内の実物を使える。

胸の追加6ケースは、`data/bust-cases.json` の `source_body` と `sources` が指定する元原本（測定・T・座位のパスとSHA-256）を基体とし、同じケースの `inputs` にある胸入力を適用して再現する。統合入力表の `body_parameters={{}}` は追加の身体入力がないことを示し、基体を標準体格へ戻す意味ではない。低身長・薄い胸郭などは指定された元原本の身体寸法を保持する。

生成スクリプトの再実行は、固定GitHub保存点のリポジトリを取得した環境で行う。スクリプトは保持された歴史原本・R1台帳・既存規則を参照するため、この原本ZIPだけをリポジトリ全体の代用とはしない。履歴や不成立を候補ZIPへ大量複製しないための区別である。依存PythonライブラリはNumPy、SciPy、Pillow。PDF生成には別途PDF用依存を使う。

## 版・採否

`data/package-candidate-manifest.json` と `data/package-rejected-manifest.json` で各ZIPの原本パス・SHA-256・役割を確認する。新規76ファイルの内訳は候補72点と不成立4点、既存参照は候補/UV270点と不成立5点。画像と日本語PDFは同じ保存点のレビュー索引を参照する。全入力組合せ・動作・実接触・MOD実装の合格は主張しない。
'''
    (HERE/'package-README.md').write_text(s)

def package(manifest,check,allow_incomplete):
    required=['README.md','bust-design.md','age-design.md','measurement-contract.md','decision-register.md','models/README.md']
    missing=[n for n in required if not (HERE/n).exists()]
    if missing and not allow_incomplete:
        raise RuntimeError('Required package documents missing: '+', '.join(missing)+'; finish documents then re-run, or use --allow-incomplete for an explicitly incomplete checkpoint.')
    common=set(p for p in HERE.glob('*.md') if p.name!='publication-audit.md')
    common.add(HERE/'models/README.md')
    common.update((HERE/'tools').glob('*.py'))
    for part in ['final-review-r1','body-r1','body-r2','body-r3']:
        common.update((HERE.parent/part/'tools').glob('*.py'))
    # Include the old deformation/measurement rules as text, without importing
    # any historical or failed model into the candidate archive.
    for n in ['design.md','deformation-design.md','age-design.md','posture-design.md','measurement-contract.md','uv-design.md']:
        if (R1/n).exists():common.add(R1/n)
    for name in ['application-checklist.json','application-checklist.csv']:
        common.add(HERE/'data'/name)
    candidate_data=['cases-combined.json','measurements-combined.json','measurements-combined.csv','input-parameters-combined.csv',
       'part-dimensions-combined.csv.gz','uv-faces-combined.csv.gz','csv-compression-audit.json','postures-combined.json','new-geometry-audit.json','age-cases.json','age-boundary-audit.json',
       'age-comparisons.json','bust-cases.json','bust-anchor-domains.json','posture-cases.json',
       'criteria-evidence.json','criteria-evidence.csv','model-manifest.json','combined-audit.json',
       'bust-inputs.csv','bust-independent-input-audit.json','age-inputs-measurements.csv','application-environment.json']
    rejected_data=['part-dimensions-rejected.csv','age-rejected-inputs.json','bust-thin-initial-placement.json',
       'posture-r1-arm-comparison.json','posture-thin-placement-trials.json',
       'criteria-evidence.json','criteria-evidence.csv','model-manifest.json','combined-audit.json',
       'input-parameters-combined.csv','bust-inputs.csv','bust-cases.json','bust-anchor-domains.json',
       'bust-independent-input-audit.json','age-inputs-measurements.csv','posture-cases.json','application-environment.json']
    outputs=[]
    for label,array,outname,names in [('candidate','models','editable-models.zip',candidate_data),
                                      ('rejected','rejected_models','rejected-diagnostics.zip',rejected_data)]:
        rows=manifest[array];paths={REPO/r['path'] for r in rows}
        for r in rows:assert sha(REPO/r['path'])==r['sha256'],r['path']
        pmanifest=HERE/'data'/('package-'+label+'-manifest.json')
        pm={'edition':EDITION,'package':outname,'category':label,'original_count':len(rows),'models':rows,
            'candidate_models_and_rejected_models_separated':True,'missing_required_documents':missing,
            'documentation_complete':not missing,'application_gate':'PENDING_REQUIRED','formal_adoption':False}
        write(pmanifest,pm);paths|=common;paths.add(pmanifest)
        paths.update(HERE/'data'/n for n in names if (HERE/'data'/n).exists())
        paths={p for p in paths if p.exists()}
        # Records containing ZIP hashes stay outside the archive they describe.
        assert not any(p.name.startswith(('package-audit','delivery-assets')) for p in paths)
        actual_models=[p for p in paths if p.suffix=='.bbmodel']
        assert len(actual_models)==len(rows)
        assert {rel(p) for p in actual_models}=={r['path'] for r in rows}
        out=HERE/outname
        expanded_tables=[]
        if label=='candidate':
            for n in ['part-dimensions-combined.csv.gz','uv-faces-combined.csv.gz']:
                source=HERE/'data'/n;payload=gzip.decompress(source.read_bytes())
                expanded_tables.append({'path':rel(source)[:-3],'payload':payload,'sha256':hashlib.sha256(payload).hexdigest(),
                                        'bytes':len(payload),'source_gzip_path':rel(source),'source_gzip_sha256':sha(source)})
        with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for p in sorted(paths):
                info=zipfile.ZipInfo(rel(p),date_time=(2026,12,13,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16
                z.writestr(info,p.read_bytes())
            z.writestr('OPEN_FIRST_ja.md',(HERE/'package-README.md').read_text())
            for table in expanded_tables:
                info=zipfile.ZipInfo(table['path'],date_time=(2026,12,13,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16
                z.writestr(info,table['payload'])
        with zipfile.ZipFile(out) as z:
            zmodels={n for n in z.namelist() if n.endswith('.bbmodel')}
            assert zmodels=={r['path'] for r in rows}
            for r in rows:assert hashlib.sha256(z.read(r['path'])).hexdigest()==r['sha256']
            for p in paths:assert hashlib.sha256(z.read(rel(p))).hexdigest()==sha(p)
            for table in expanded_tables:assert hashlib.sha256(z.read(table['path'])).hexdigest()==table['sha256']
        outputs.append({'zip':outname,'category':label,'sha256':sha(out),'bytes':out.stat().st_size,
            'original_count':len(rows),'all_model_hashes_read_back_match':True,
            'all_bundled_file_hashes_read_back_match':True,'entries':len(paths)+1+len(expanded_tables),
            'ZIP_only_plaintext_tables':[{k:v for k,v in t.items() if k!='payload'} for t in expanded_tables],
            'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(paths)]})
    result={'edition':EDITION,'packages':outputs,'missing_required_documents':missing,'documentation_complete':not missing,
            'application_checklist_count':check['required_original_count'],'application_gate':'PENDING_REQUIRED',
            'no_candidate_failure_model_mixing':True,'formal_adoption':False,'models_modified':False}
    write(HERE/'data/package-audit.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='packages'}|{'packages':[{k:v for k,v in r.items() if k!='files'} for r in outputs]},ensure_ascii=False,indent=2))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--allow-incomplete',action='store_true');args=ap.parse_args()
    manifest=read(HERE/'data/model-manifest.json');check=checklist(manifest);index(manifest,check);instructions(check)
    package(manifest,check,args.allow_incomplete)

if __name__=='__main__':main()
