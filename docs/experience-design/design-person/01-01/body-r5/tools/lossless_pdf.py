"""Reduce storage bytes without resampling or recompressing any JPEG pixels.

Wrap unchanged JPEG bytes in Flate, recompress existing Flate streams, and
use object streams. Accept only after every page's pixels, PNG bytes, text,
text positions, and page geometry match the visually reviewed source.
"""
from pathlib import Path
from collections import Counter
import argparse, hashlib, json, zlib
import fitz

E=Path(__file__).resolve().parents[1]
def sha(data):return hashlib.sha256(data).hexdigest()

def jpegs(doc):
    rows=[]
    for ref in range(1,doc.xref_length()):
        if not doc.xref_is_stream(ref):continue
        filt=doc.xref_get_key(ref,'Filter')[1]
        if 'DCTDecode' not in filt:continue
        raw=doc.xref_stream_raw(ref)
        if 'FlateDecode' in filt:raw=zlib.decompress(raw)
        rows.append(sha(raw))
    return Counter(rows)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=Path,default=E/'review.pdf')
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--audit',type=Path,default=E/'proof/pdf-lossless-storage.json')
    args=ap.parse_args()
    assert args.source.resolve()!=args.output.resolve()
    source=fitz.open(args.source);doc=fitz.open(args.source)
    before=jpegs(source);changes=[]
    for ref in range(1,doc.xref_length()):
        if not doc.xref_is_stream(ref):continue
        raw=doc.xref_stream_raw(ref);filt=doc.xref_get_key(ref,'Filter')[1]
        parms=doc.xref_get_key(ref,'DecodeParms')[1]
        if filt=='/DCTDecode':
            encoded=zlib.compress(raw,9)
            if len(encoded)>=len(raw):continue
            newfilter='[/FlateDecode /DCTDecode]'
            newparms='[null '+parms+']' if parms!='null' else 'null'
        elif filt=='/FlateDecode':
            encoded=zlib.compress(zlib.decompress(raw),9)
            if len(encoded)>=len(raw):continue
            newfilter=filt;newparms=parms
        else:continue
        doc.update_stream(ref,encoded,compress=False)
        doc.xref_set_key(ref,'Filter',newfilter)
        if newparms!='null':doc.xref_set_key(ref,'DecodeParms',newparms)
        changes.append({'xref':ref,'filter_before':filt,'filter_after':newfilter,'before_bytes':len(raw),'after_bytes':len(encoded)})
    doc.save(args.output,garbage=4,deflate=False,use_objstms=1,compression_effort=9,no_new_id=True)
    doc.close();candidate=fitz.open(args.output)
    assert before==jpegs(candidate), 'Encoded JPEG bytes changed'
    manifest=json.loads((E/'proof/pdf-raster-manifest.json').read_text())
    assert manifest['pdf_sha256']==sha(args.source.read_bytes())
    assert len(source)==len(candidate)==manifest['page_count']==119
    print(json.dumps({'source_bytes':args.source.stat().st_size,'candidate_bytes':args.output.stat().st_size,
                      'unchanged_jpegs':sum(before.values()),'checking_all_pages':True}),flush=True)
    rows=[]
    for old,new,expected in zip(source,candidate,manifest['pages']):
        pix=new.get_pixmap(matrix=fitz.Matrix(120/72,120/72),colorspace=fitz.csRGB,alpha=False)
        oldtext=old.get_text();newtext=new.get_text()
        oldlayout=[r for r in old.get_text('rawdict')['blocks'] if r['type']==0]
        newlayout=[r for r in new.get_text('rawdict')['blocks'] if r['type']==0]
        checks={'pixel_equal':sha(pix.samples)==expected['pixel_sha256'],
                'png_equal':sha(pix.tobytes('png'))==expected['png_sha256'],
                'text_equal':oldtext==newtext,'text_layout_equal':oldlayout==newlayout,
                'page_rect_equal':list(old.rect)==list(new.rect)}
        rows.append({'page':old.number+1,**checks,'status':'PASS' if all(checks.values()) else 'FAIL',
                     'pixel_sha256':sha(pix.samples),'png_sha256':sha(pix.tobytes('png'))})
    report={'version':'P01-01-BODY-R5','method':'Unchanged JPEG data wrapped in Flate; existing Flate streams recompressed; PDF object streams. No image resampling, lossy reencoding, model change, or layout change.',
            'source_pdf_sha256':sha(args.source.read_bytes()),'candidate_pdf_sha256':sha(args.output.read_bytes()),
            'source_bytes':args.source.stat().st_size,'candidate_bytes':args.output.stat().st_size,
            'unchanged_encoded_jpeg_count':sum(before.values()),'encoded_jpeg_bytes_equal':True,
            'page_count':119,'pages':rows,'changed_streams':changes,
            'status':'PASS' if all(r['status']=='PASS' for r in rows) else 'FAIL'}
    args.audit.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    assert report['status']=='PASS'
    print(json.dumps({k:report[k] for k in ['status','candidate_pdf_sha256','candidate_bytes','page_count']}),flush=True)

if __name__=='__main__':main()
