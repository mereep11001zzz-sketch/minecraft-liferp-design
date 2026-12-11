#!/usr/bin/env python3
"""Render every saved PDF page; visual acceptance is recorded separately."""
import argparse
import hashlib
import json
from pathlib import Path
import fitz

STUDY = Path(__file__).resolve().parent.parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pdf', type=Path, default=STUDY / 'review.pdf')
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    target = args.output / 'render-audit.json'
    previous = json.loads(target.read_text()) if target.exists() else None
    doc = fitz.open(args.pdf)
    assert len(doc) == 24, len(doc)
    rows = []
    for n, page in enumerate(doc):
        assert abs(page.rect.width - 1190.551) < .1
        assert abs(page.rect.height - 841.890) < .1
        pix = page.get_pixmap(matrix=fitz.Matrix(1.1, 1.1), alpha=False)
        path = args.output / f'p{n + 1:02}.png'
        pix.save(path)
        assert len(page.get_images()) == 1
        rows.append({'page': n + 1, 'width': pix.width, 'height': pix.height,
                     'render_sha256': sha(path), 'image_count': len(page.get_images()),
                     'render_file': str(path)})
    changed = [a['page'] for a, b in zip(rows, previous['pages'])
               if a['render_sha256'] != b['render_sha256']] if previous else None
    result = {'pdf_sha256': sha(args.pdf), 'page_count': len(doc),
              'renderer': fitz.VersionBind, 'scale': 1.1, 'pages': rows,
              'changed_pages_from_prior_proof': changed,
              'scope': 'PDF decoding and rasterization only; no visual-design acceptance.'}
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'pdf_sha256': result['pdf_sha256'], 'pages': len(doc),
                      'changed_pages': changed, 'audit': str(target)}))


if __name__ == '__main__':
    main()
