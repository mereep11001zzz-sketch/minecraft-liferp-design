#!/usr/bin/env python3
"""Audit the saved PDF images, export review cards, and package editable sources."""
from pathlib import Path
import hashlib, io, json, math, shutil, zipfile
import fitz
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = next(p for p in HERE.parents if (p / '.git').exists())
TMP = REPO / 'tmp/pdfs/bust-v06'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read(path):
    return json.loads(Path(path).read_text())

def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def audit_pdf():
    audit = read(HERE / 'data/pdf-layout-audit.json')
    assert sha(HERE / 'review.pdf') == audit['pdf']['sha256']
    records = []
    doc = fitz.open(HERE / 'review.pdf')
    for page in doc:
        expected = [x for x in audit['figure_placements'] if x['page'] == page.number + 1]
        actual = page.get_image_info(xrefs=True)
        assert len(expected) == len(actual)
        masks = {x[0]: x[1] for x in page.get_images(full=True)}
        for planned, placed in zip(expected, actual):
            path = HERE / planned['path']
            assert sha(path) == planned['sha256']
            source = np.asarray(Image.open(path).convert('RGBA'))
            h, w = source.shape[:2]
            assert (w, h) == (placed['width'], placed['height'])
            assert max(abs(a-b) for a,b in zip(planned['rect'],placed['bbox'])) < 0.001
            a,b,c,d,_,_ = placed['transform']
            ratio = (math.hypot(a,b)/w) / (math.hypot(c,d)/h)
            assert abs(ratio - 1) < 1e-5
            raw = doc.extract_image(placed['xref'])['image']
            rgb = np.asarray(Image.open(io.BytesIO(raw)).convert('RGB'))
            if masks[placed['xref']]:
                raw_mask = doc.extract_image(masks[placed['xref']])['image']
                alpha = np.asarray(Image.open(io.BytesIO(raw_mask)).convert('L'))
            else:
                alpha = np.full((h,w),255,np.uint8)
            assert np.array_equal(alpha, source[:,:,3])
            opaque = alpha == 255
            assert np.array_equal(rgb[opaque],source[:,:,:3][opaque])
            error = np.abs(rgb.astype(float)-source[:,:,:3])*(alpha[:,:,None]/255.)
            error_max = float(error.max())
            assert error_max <= 1.01, (planned['path'],error_max)
            records.append({'page':page.number+1,'source':planned['path'],
                'source_sha256':planned['sha256'],'pdf_xref':placed['xref'],
                'aspect_ratio_scale_ratio':ratio,'alpha_exact':True,
                'opaque_rgb_exact':True,'max_premultiplied_rgb_error_8bit':error_max,
                'pass':True})
        text=page.get_text()
        assert '全12例外観不合格・正式採用なし' in text and '\ufffd' not in text
    write(HERE/'data/pdf-image-audit.json',{
        'pdf_sha256':sha(HERE/'review.pdf'),'pages':len(doc),
        'image_placements':len(records),'all_pass':True,
        'method':'Exact alpha and opaque RGB; alpha-weighted RGB tolerance <=1.01/255 at antialiased edges. Final PDF transforms checked for uniform scale.',
        'records':records})
    return doc

def export_cards(doc):
    dest=HERE/'figures/comparisons';dest.mkdir(parents=True,exist_ok=True)
    pages=read(HERE/'data/page-map.json');records=[]
    for row in pages:
        if not 3 <= row['page'] <= 15: continue
        name=f"page-{row['page']:02d}-{row['section']}.png"
        source=TMP/f"page-{row['page']:02d}-mupdf.png"
        assert source.exists()
        target=dest/name;shutil.copyfile(source,target)
        records.append({'page':row['page'],'title':row['title'],
            'path':str(target.relative_to(HERE)),'sha256':sha(target),
            'pdf_sha256':sha(HERE/'review.pdf'),'export_scale':1.2})
    write(HERE/'data/comparison-card-manifest.json',{'records':records})
    lines=['# 比較図の入口','',
        '元の無地図は `../renders/`、正確な断面26図は `sections/`。以下は最終レビューPDFの3〜15頁を、形状や文字を変えず画像として書き出した13枚です。各図に状態・変更点・合否と理由を含めます。','',
        '**全12例外観不合格・正式採用なし。**','',
        '| PDF頁 | 比較図 |','|---|---|']
    lines += [f"| {r['page']} | [{r['title']}](comparisons/{Path(r['path']).name}) |" for r in records]
    (HERE/'figures/README.md').write_text('\n'.join(lines)+'\n')

def pack_models():
    paths=[Path('models')/p.name for p in sorted((HERE/'models').glob('*')) if p.is_file()]
    paths += [Path(p) for p in ['README.md','request.md','design.md','sources.md',
        'data/cases.json','data/independent-geometry.json','data/measurements.csv',
        'data/stage-gate.json','data/appearance-independent.json']]
    paths += [Path('tools')/p.name for p in sorted((HERE/'tools').glob('*.py'))]
    # The editable models are self-contained. Scripts are also recorded in git;
    # generation and verification need the original repository checkout.
    note=('LifeRP 01-01 BUST-SIZE-SHAPE v06 / 全12例外観不合格・正式採用なし\n\n'
          'models/ の12点は全身を含む編集可能なBlockbench Generic Model（free）です。\n'
          '開き方と検査範囲はmodels/README.md、設計式はdesign.mdを参照してください。\n'
          '3入力の専用GUIやMOD実装は含みません。\n\n'
          'tools/ は同じGitHubリポジトリ内のv06/tools/として使用します。原本保護のため、\n'
          'B-F2 v17・BODY-R5・v03・v04と.gitを持つチェックアウトが必要です。\n'
          'このZIP単体では生成/検証スクリプトを実行せず、編集原本を開いて確認してください。\n'
          'レビューPDF・レンダー・検版記録はZIPに重複収録せず、同じv06に保存しています。\n')
    payload={str(p):(HERE/p).read_bytes() for p in paths}
    payload['OPEN-FIRST.txt']=note.encode()
    manifest=[{'path':p,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()} for p,b in sorted(payload.items())]
    payload['ZIP-CONTENTS.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
    out=HERE/'editable-models.zip'
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,data in sorted(payload.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,12,12,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644 << 16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for row in manifest:
            assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    write(HERE/'data/zip-audit.json',{'path':'editable-models.zip','bytes':out.stat().st_size,
        'sha256':sha(out),'entries':len(payload),'editable_models':12,
        'entry_hashes_match':True,'testzip_bad_entry':None,'contents':manifest})

def main():
    doc=audit_pdf();export_cards(doc);pack_models()
    print(json.dumps({'pdf':sha(HERE/'review.pdf'),'pdf_pages':len(doc),
        'comparison_cards':13,'zip_bytes':(HERE/'editable-models.zip').stat().st_size},ensure_ascii=False))

if __name__=='__main__':main()
