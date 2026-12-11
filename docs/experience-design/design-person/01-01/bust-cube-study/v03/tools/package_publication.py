#!/usr/bin/env python3
"""Package the two verified editable originals and inventory this edition."""
import hashlib, json, re, zipfile
from pathlib import Path
import fitz
from PIL import Image

HERE=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

pdf=HERE/'review.pdf';pdf_hash=sha(pdf)
proof=json.loads((HERE/'data/pdf-render-proof.json').read_text())
assert proof['pdf_sha256']==pdf_hash and proof['pages']==8
assert len(fitz.open(pdf))==8
for name in ['pdf-review-geometry.json','pdf-review-docs.json']:
    data=json.loads((HERE/'data'/name).read_text())
    assert pdf_hash in json.dumps(data),name
for p in (HERE/'renders').glob('*.png'):
    with Image.open(p) as im:im.verify()
for p in (HERE/'figures').glob('*.jpg'):
    with Image.open(p) as im:im.verify()

models=sorted((HERE/'models').glob('*.bbmodel'));assert len(models)==2
package=HERE/'editable-models.zip'
entries=[(p,'models/'+p.name) for p in models]
entries += [(HERE/'data'/n,'data/'+n) for n in ['parameters.csv','design-input.json','independent-verification.json']]
readme='''LifeRP 01-01 / BUST-CONNECTION v03 / 編集原本2体

models/F-current__measurement.bbmodel は比較元v02と同一の現行原本です。
models/F-attachment-candidate__measurement.bbmodel は今回の接続候補です。
各原本は全身29箱・無地テクスチャ埋め込みのBlockbench汎用モデルJSON。
左右のバスト以外27箱を保持しています。追加箱・面加工はありません。
data/parameters.csv に寸法、data/design-input.json に再現条件を収録。
data/independent-verification.json は保存JSONを読み直した数値検証です。

候補は接続の幾何条件を満たしますが、正面が一続きの帯に見える課題があります。
Blockbench GUIでの読込・編集と実行時の共面描画は未確認です。
比較図の一時的な正確和集合は、この編集原本を合体・面加工していません。
正式採用・サイズ差・離れ型・下がり型の展開は行っていません。

比較PDF・設計・再現手順は、同版のGitHub索引から確認してください。
https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/tree/work/bust-connection-v03/docs/experience-design/design-person/01-01/bust-cube-study/v03
'''
with zipfile.ZipFile(package,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p,name in entries:
        info=zipfile.ZipInfo(name,date_time=(2026,12,12,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,p.read_bytes())
    info=zipfile.ZipInfo('README.txt',date_time=(2026,12,12,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
    z.writestr(info,readme.encode('utf-8'))
with zipfile.ZipFile(package) as z:
    assert z.testzip() is None
    for p,name in entries:assert z.read(name)==p.read_bytes()

# All Markdown links within this edition must resolve before publication.
def check_links():
    missing=[]
    for p in HERE.rglob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            target=target.split('#')[0]
            if not target or '://' in target or target.startswith('mailto:'):continue
            if not (p.parent/target).exists():missing.append([str(p.relative_to(HERE)),target])
    assert not missing,missing
save(HERE/'data/package-verification.json',{
 'edition':'P01-01-BUST-CONNECTION-v03','pdf_pages':8,'pdf_sha256':pdf_hash,
 'pdf_bytes':pdf.stat().st_size,'zip_sha256':sha(package),'zip_bytes':package.stat().st_size,
 'models':[{'path':str(p.relative_to(HERE)),'sha256':sha(p),'zip_bytes_match':True} for p in models],
 'all_local_markdown_links_resolve':True,'reference_artwork_copied':False})

excluded={'publication-audit.md','data/artifact-manifest.json','data/retrieval-audit.json'}
files=[]
for p in sorted(HERE.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:continue
    rel=str(p.relative_to(HERE))
    if rel in excluded:continue
    files.append({'path':rel,'bytes':p.stat().st_size,'sha256':sha(p)})
save(HERE/'data/artifact-manifest.json',{'edition':'P01-01-BUST-CONNECTION-v03',
 'excluded_to_avoid_self_reference':sorted(excluded),'files':files,
 'total_files':len(files),'total_bytes':sum(r['bytes'] for r in files)})
check_links()
print(json.dumps({'files':len(files),'bytes':sum(r['bytes'] for r in files),
                 'pdf_sha256':pdf_hash,'zip_sha256':sha(package),'zip_bytes':package.stat().st_size}))
