"""Rasterize every page for visual review; record file and pixel hashes."""
from pathlib import Path
import argparse, hashlib, json
import fitz

E = Path(__file__).resolve().parents[1]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pdf', type=Path, default=E / 'review.pdf')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, default=E / 'proof/pdf-raster-manifest.json')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(args.pdf)
    rows = []
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(matrix=fitz.Matrix(120/72, 120/72), colorspace=fitz.csRGB, alpha=False)
        path = args.output / f'page-{i:03d}.png'
        pix.save(path)
        rows.append({'page':i, 'file':path.name, 'width':pix.width, 'height':pix.height,
                     'png_sha256':digest(path.read_bytes()), 'pixel_sha256':digest(pix.samples)})
    report = {'pdf_sha256':digest(args.pdf.read_bytes()), 'page_count':len(doc),
              'dpi':120, 'colorspace':'RGB', 'alpha':False, 'pymupdf_version':fitz.VersionBind,
              'mupdf_version':fitz.VersionFitz, 'pages':rows}
    args.manifest.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({'pdf_sha256':report['pdf_sha256'], 'pages':len(rows), 'directory':str(args.output)}))

if __name__ == '__main__':
    main()
