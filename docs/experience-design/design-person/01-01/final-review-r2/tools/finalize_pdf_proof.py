"""Bind actual per-page visual records to the current rendered PDF, without inference."""
from pathlib import Path
import json, hashlib

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    proof=read(HERE/'data/pdf-proof.json')
    assert proof['pdf_sha256']==sha(HERE/'review.pdf')
    assert proof['automatic_preflight_pass'] and not proof['automated_errors']
    current={p['page']:p for p in proof['pages']}
    seen={};summaries=[]
    for fn in ['pdf-visual-001-034.json','pdf-visual-035-067.json','pdf-visual-068-100.json']:
        path=HERE/'data'/fn;record=read(path);rows=record.get('records',record.get('pages',[]))
        pages=[]
        for row in rows:
            p=row['page'];assert p not in seen,(p,'duplicate visual proof')
            assert row['status'].upper()=='PASS',(p,row['status'])
            assert (row.get('actual_image_visually_reviewed') or row.get('actually_viewed')
                    or row.get('inspection') in ['actual_page_png_viewed','revised_actual_page_png_viewed']),(p,'no actual viewing flag')
            actual=row.get('page_png_sha256',row.get('image_sha256',row.get('png_sha256')))
            assert actual==current[p]['png_sha256'],(p,'viewed image does not match current PDF')
            assert sha(REPO/current[p]['path'])==actual,(p,'local page PNG mismatch')
            seen[p]=fn;pages.append(p)
            current[p]['visual_review']='PASS'
            current[p]['visual_record']='data/'+fn
            current[p]['visually_reviewed_png_sha256']=actual
        summaries.append({'path':'data/'+fn,'sha256':sha(path),'pages':pages,
                          'recorded_pdf_sha256':record.get('pdf_sha256'),
                          'current_page_png_hashes_match':True})
    assert sorted(seen)==list(range(1,proof['page_count']+1))
    proof.update({'manual_visual_review_records':summaries,'all_pages_visually_reviewed':True,
                  'visually_reviewed_page_count':len(seen),'all_pages_current_image_hash_match':True,
                  'review_date_jst':'2026-12-13','application_gate':'PENDING_REQUIRED',
                  'complete_final_review_gate':False})
    (HERE/'data/pdf-proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:proof[k] for k in ['pdf_sha256','page_count','automatic_preflight_pass',
                'all_pages_visually_reviewed','application_gate']},ensure_ascii=False))

if __name__=='__main__':main()
