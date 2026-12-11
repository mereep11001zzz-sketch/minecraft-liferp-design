"""Refresh only the four skeleton annotation pages using reviewed figure bytes.

The main builder remains the complete reproducible layout. This recovery helper
calls its same skeleton_page() method, imports every other PDF page unchanged,
and does not write models, textures, figures, or publication proof manifests.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import fitz
from build_review import Review, E

PAGES=(17,18,26,27)

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--renders',type=Path,required=True)
    ap.add_argument('--source',type=Path,default=E/'review.pdf')
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--record',type=Path,required=True)
    args=ap.parse_args()
    before_sha=digest(args.source)
    protected={str(p.relative_to(E)):digest(p) for folder in ('models','diagnostics','figures','textures')
               for p in (E/folder).rglob('*') if p.is_file()}
    original=fitz.open(args.source)
    assert len(original)==119
    r=Review(args.renders)
    r.reuse_saved_figures=True
    cursor=0
    for number in PAGES:
        if cursor<number-1:
            r.doc.insert_pdf(original,from_page=cursor,to_page=number-2,final=0)
        r.skeleton_page('M' if number<20 else 'F',number in (18,27))
        assert len(r.doc)==number
        cursor=number
    r.doc.insert_pdf(original,from_page=cursor,to_page=118,final=1)
    assert len(r.doc)==119
    r.stamp()
    r.doc.set_metadata(original.metadata)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=args.output.with_name(args.output.name+'.tmp')
    r.doc.save(tmp,garbage=4,deflate=True)
    r.doc.close();r.prior_pdf.close();original.close()
    tmp.replace(args.output)
    assert all(digest(E/path)==expected for path,expected in protected.items())
    record={'version':'P01-01-BODY-R5','source_pdf_sha256':before_sha,
            'updated_pdf_sha256':digest(args.output),'updated_pages':list(PAGES),
            'unchanged_page_count':115,'preserved_model_figure_texture_files':len(protected),
            'protected_bytes_unchanged':True,'method':'Same skeleton_page layout; reviewed figures reused by hash; other 115 source pages imported without annotation changes.',
            'pages':r.pages,'new_text_boxes':r.text_checks,'figures':r.figures,
            'builder_sha256':digest(Path(__file__).with_name('build_review.py')),
            'visual_review_required':True}
    args.record.parent.mkdir(parents=True,exist_ok=True)
    args.record.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in record.items() if k not in ('pages','new_text_boxes','figures')},ensure_ascii=False))

if __name__=='__main__':main()
