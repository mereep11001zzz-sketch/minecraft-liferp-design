#!/usr/bin/env python3
"""Package preserved sources, active outputs and labelled history byte-for-byte."""
from pathlib import Path
import hashlib,json,zipfile

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    cat=read(HERE/'data/review-catalog.json');paths={}
    current={r['path']:r for r in cat['entries']}
    history={r['path']:r for r in cat['historical_models']}
    for r in cat['originals']:paths[r['path']]='preserved_R2_source'
    for p in sorted(HERE.rglob('*.bbmodel')):
        key=str(p.relative_to(REPO));paths[key]='preapproval_history' if key in history else 'current_R3_output'
    entries=[]
    for path,kind in sorted(paths.items()):
        p=REPO/path;entries.append(dict(path=path,kind=kind,bytes=p.stat().st_size,sha256=sha(p),
                                       current_decision=current.get(path,{}).get('decision')))
    notes=['approved-small-reference.json','comparison-cases.json','current-inputs.json','current-inputs.csv',
           'review-catalog.json','review-register.csv','feasibility-register.json','feasibility-register.csv',
           'pose-coverage.json','derivative-cases.json','input-solutions.json','application-status.json',
           'approved-pose-integration-audit.json','approved-reference-independent-audit.json','family-sweep-independent.json']
    package_records=list(entries)
    for name in notes:
        p=HERE/'data'/name;package_records.append(dict(path=str(p.relative_to(REPO)),kind='settings_or_evidence',bytes=p.stat().st_size,sha256=sha(p)))
    text=('LifeRP 01-01 / P01-01-BUST-COMMON-RULES-R3 / 承認基準反映版\n\n'
          '原本はリポジトリと同じ相対パス。PACKAGE-MANIFEST.jsonに分類・サイズ・SHA-256を記録。\n'
          f"旧R2原本{cat['original_source_count']}、R3現行追加{cat['new_model_count']}、承認前履歴{cat['historical_model_count']}。\n"
          f"現行レビュー索引は{cat['current_review_entry_count']}件（旧原本から派生への対応を含む）。\n"
          'D134だけが小さめの外観基準として承認済み。他の候補と履歴・不成立は各判定表を参照。\n'
          '標準素体・v09は原本維持。Blockbench再読込は別枠で未実施。正式採用・01-02・MOD実装なし。\n'
          'PDFと比較図は同じ保存版のREADMEから開く。設定値の表示丸めでモデルを再作成しない。\n')
    path=HERE/'editable-models.zip'
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for r in package_records:z.write(REPO/r['path'],r['path'])
        z.writestr('README.txt',text)
        z.writestr('PACKAGE-MANIFEST.json',json.dumps(dict(edition=cat['edition'],models=len(entries),files=package_records),ensure_ascii=False,indent=2)+'\n')
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        for r in package_records:assert hashlib.sha256(z.read(r['path'])).hexdigest()==r['sha256']
    manifest=dict(edition=cat['edition'],model_count=len(entries),original_source_count=cat['original_source_count'],
        active_r3_count=cat['new_model_count'],history_count=cat['historical_model_count'],zip_file='editable-models.zip',
        zip_bytes=path.stat().st_size,zip_sha256=sha(path),all_member_hashes_verified=True,models=entries)
    (HERE/'data/editable-package-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in manifest.items() if k!='models'},ensure_ascii=False))

if __name__=='__main__':main()
