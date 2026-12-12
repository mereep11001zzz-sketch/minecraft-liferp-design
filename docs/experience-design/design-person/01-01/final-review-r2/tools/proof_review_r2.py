"""Render every final page and validate its textual and original-file bindings."""
from pathlib import Path
import json, hashlib
import fitz

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
OUT=REPO/'tmp/r2-proof/pages'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    pdf=HERE/'review.pdf';doc=fitz.open(pdf);plan=read(HERE/'data/page-plan.json')['pages'];layout=read(HERE/'data/pdf-layout.json')
    assert len(doc)==len(plan)
    figures=[]
    for f in layout['figures']:
        assert sha(REPO/f['path'])==f['sha256'],f['path']
        if f.get('model'):assert sha(REPO/f['model'])==f['model_sha256'],f['model']
        figures.append({'page':f['page'],'path':f['path'],'image_sha256_match':True,'model':f.get('model'),'model_hash_match':True if f.get('model') else None})
    records=[];errors=[]
    for i,p in enumerate(doc):
        text=p.get_text();flat=''.join(text.split())
        if '\ufffd' in text:errors.append([i+1,'replacement character'])
        if 'LifeRP / 01-01 / REVIEW R2' not in text:errors.append([i+1,'missing header'])
        if plan[i]['kind']=='table':
            for row in [plan[i]['headers']]+plan[i]['rows']:
                for cell in row:
                    if ''.join(str(cell).split()) not in flat:errors.append([i+1,'missing table cell',cell])
        pix=p.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False)
        dest=OUT/f'page-{i+1:03d}.png';pix.save(dest)
        records.append({'page':i+1,'path':str(dest.relative_to(REPO)),'png_sha256':sha(dest),'RGB_sha256':hashlib.sha256(pix.samples).hexdigest(),'pixels':[pix.width,pix.height],'text_chars':len(text),'image_instances':len(p.get_image_info()),'links':len(p.get_links()),'visual_review':'PENDING_MANUAL'})
    record={'edition':'P01-01-FINAL-REVIEW-R2','pdf_sha256':sha(pdf),'page_count':len(doc),'renderer':'PyMuPDF 1.5x RGB','figures_checked':len(figures),'all_figure_and_model_hashes_match':True,'automated_errors':errors,'automatic_preflight_pass':not errors,'pages':records,'manual_visual_review_records':[],'all_pages_visually_reviewed':False,'application_gate':'PENDING_REQUIRED'}
    (HERE/'data/pdf-proof.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'pages':len(doc),'figures':len(figures),'automated_errors':errors,'pdf_sha256':sha(pdf)},ensure_ascii=False))
    assert not errors
if __name__=='__main__':main()
