#!/usr/bin/env python3
"""Rasterize every final-review page and compare its source ledger.

Numerical layout checks supplement, and do not replace, recorded visual review.
Raster proofs are deliberately kept in repo/tmp rather than the publication.
"""
from pathlib import Path
import hashlib,json,math
import fitz
from PIL import Image,ImageDraw

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
OUT=REPO/'tmp/final-review/proof'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
 OUT.mkdir(parents=True,exist_ok=True)
 pdf=HERE/'review.pdf';doc=fitz.open(pdf)
 ledger=json.loads((HERE/'data/pdf-layout.json').read_text())
 assert ledger['pdf_sha256']==sha(pdf)
 sources=[]
 for row in ledger['figures']:
  assert sha(HERE/row['path'])==row['sha256'],row['path']
  if row.get('model'):assert sha(REPO/row['model'])==row['model_sha256'],row['model']
  sources.append({'page':row['page'],'image':row['path'],'sha256':row['sha256']})
 pages=[]
 for i,p in enumerate(doc):
  im=p.get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False)
  out=OUT/f'page-{i+1:02d}.png';im.save(out)
  txt=p.get_text()
  assert len(txt.strip())>80,(i,'empty text')
  errors=[]
  for block in p.get_text('dict')['blocks']:
   for ln in block.get('lines',[]):
    for span in ln['spans']:
     r=fitz.Rect(span['bbox'])
     if not p.rect.contains(r):errors.append({'text':span['text'],'bbox':list(r)})
  assert not errors,errors
  images=p.get_images(full=True)
  pages.append({'page':i+1,'text_characters':len(txt),'image_references':len(images),'proof_sha256':sha(out),'text_out_of_page':errors,'raster_size':[im.width,im.height],'visual_review':'pending'})
  print('PROOF',i+1,flush=True)
 for first in range(0,len(pages),6):
  sheet=Image.new('RGB',(1200,3*435),'#e7edef');d=ImageDraw.Draw(sheet)
  for j in range(min(6,len(pages)-first)):
   n=first+j+1;im=Image.open(OUT/f'page-{n:02d}.png');im.thumbnail((590,415))
   x=(j%2)*600+5;y=(j//2)*435+18;sheet.paste(im,(x,y));d.text((x,y-15),f'PAGE {n:02d}',fill='black')
  sheet.save(OUT/f'contact-{first+1:02d}-{min(first+6,len(pages)):02d}.jpg',quality=90)
 record={'pdf_sha256':sha(pdf),'page_count':len(doc),'renderer':'PyMuPDF, 1.2x = 86.4 dpi, RGB','pages':pages,'source_image_count':len(sources),'all_source_hashes_match':True,'source_images':sources,'visual_review':'pending; see reviewer records'}
 (HERE/'data/pdf-preflight.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'pages':len(doc),'proof_directory':str(OUT),'source_figures':len(sources)}))

if __name__=='__main__':main()
