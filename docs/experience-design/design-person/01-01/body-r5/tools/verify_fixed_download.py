"""Retrieve a fixed publication into a new directory and compare reviewed bytes.

This does not regenerate a model or compose a PDF. It downloads the committed
files and rasterizes that PDF using the same recorded review renderer.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse, hashlib, json, time, urllib.request
import fitz

E = Path(__file__).resolve().parents[1]
REPO = next(p for p in E.parents if (p / '.git').exists())
REL = E.relative_to(REPO).as_posix()
OWNER_REPO = 'mereep11001zzz-sketch/minecraft-liferp-design'

def sha(data): return hashlib.sha256(data).hexdigest()
def blob(data): return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def stamp(): return datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(timespec='seconds')
def props(path):
    data=path.read_bytes()
    return {'sha256':sha(data),'bytes':len(data),'git_blob_sha1':blob(data)}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('commit')
    ap.add_argument('--tree', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args=ap.parse_args()
    assert len(args.commit)==40 and all(c in '0123456789abcdef' for c in args.commit)
    tree=json.loads(args.tree.read_text())
    assert not tree.get('truncated'), 'Incomplete Git tree'
    bypath={x['path']:x for x in tree['tree'] if x['type']=='blob'}
    args.output.mkdir(parents=True,exist_ok=False)
    destination=args.output/'repository'
    destination.mkdir()
    began=stamp()
    base=f'https://raw.githubusercontent.com/{OWNER_REPO}/{args.commit}/'

    def get(path,expected):
        url=base+path;errors=[]
        for attempt in range(1,4):
            try:
                request=urllib.request.Request(url,headers={'User-Agent':'LifeRP-publication-verification','Accept':'application/octet-stream'})
                with urllib.request.urlopen(request,timeout=40) as response:
                    raw=response.read();status=response.status;final_url=response.url
                assert status==200
                assert sha(raw)==expected['sha256'], 'SHA-256 mismatch'
                assert len(raw)==expected['bytes'], 'size mismatch'
                assert blob(raw)==bypath[path]['sha']==expected['git_blob_sha1'], 'Git blob mismatch'
                assert len(raw)==bypath[path]['size'], 'Git tree size mismatch'
                target=destination/path
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(raw)
                disk=target.read_bytes()
                assert disk==raw
                parsed=False
                if path.endswith('.bbmodel'):
                    model=json.loads(disk)
                    assert isinstance(model.get('elements'),list) and isinstance(model.get('meta'),dict)
                    for element in model['elements']:
                        if element.get('type')=='mesh':
                            assert element.get('vertices') and element.get('faces')
                    parsed=True
                return {'path':path,'bytes':len(disk),'sha256':sha(disk),'git_blob_sha1':blob(disk),
                        'http_status':status,'attempts':attempt,'prior_errors':errors,'url':url,
                        'response_url':final_url,'json_model_read':parsed,'status':'PASS'}
            except Exception as error:
                errors.append(type(error).__name__+': '+str(error))
                if attempt<3:time.sleep(.3*attempt)
        return {'path':path,'status':'FAIL','errors':errors,'url':url}

    manifest_path=REL+'/proof/publication-artifacts.json'
    first=get(manifest_path,props(REPO/manifest_path))
    assert first['status']=='PASS',first
    manifest=json.loads((destination/manifest_path).read_text())
    expected={r['path']:r for r in manifest['models']+manifest['artifacts']}
    expected[manifest['pdf']['path']]=manifest['pdf']
    audit_path=REL+'/publication-audit.md'
    expected[audit_path]={'path':audit_path,**props(REPO/audit_path)}
    rows=[];started=time.monotonic()
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures=[pool.submit(get,path,row) for path,row in expected.items()]
        for count,future in enumerate(as_completed(futures),1):
            row=future.result();rows.append(row)
            if row['status']!='PASS' or count%50==0:
                print(json.dumps({'downloaded':count,'total':len(expected),'status':row['status'],
                                  'elapsed_s':round(time.monotonic()-started,1)}),flush=True)
    failures=[r for r in rows if r['status']!='PASS']
    result={'version':'P01-01-BODY-R5','artifact_commit':args.commit,'tree_sha':tree['sha'],
            'retrieval_started_jst':began,'retrieval_finished_jst':stamp(),
            'retrieval_method':'HTTPS GET of each fixed-commit URL into a new directory, then disk read-back.',
            'retrieval_directory':str(destination),'manifest':first,
            'retrieved_files_including_manifest':len(rows)+1,'model_count':manifest['model_file_count'],
            'model_groups':{k:len(v) for k,v in manifest['model_groups'].items()},
            'files':sorted(rows,key=lambda r:r['path']),'failures':failures,
            'regenerated_models':False,'regenerated_pdf':False}
    if failures:
        (args.output/'failed-download.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        raise RuntimeError(f'{len(failures)} downloads failed')

    pdfpath=destination/manifest['pdf']['path']
    raster=json.loads((destination/REL/'proof/pdf-raster-manifest.json').read_text())
    visual=json.loads((destination/REL/'proof/pdf-visual-review.json').read_text())
    assert sha(pdfpath.read_bytes())==raster['pdf_sha256']==visual['pdf_sha256']==manifest['pdf']['sha256']
    assert fitz.VersionBind==raster['pymupdf_version'] and fitz.VersionFitz==raster['mupdf_version']
    doc=fitz.open(pdfpath)
    assert len(doc)==raster['page_count']==visual['page_count']==119
    visualrows={r['page']:r for r in visual['pages']}
    imgdir=args.output/'rendered-pages';imgdir.mkdir()
    page_rows=[]
    for page,exp in zip(doc,raster['pages']):
        pix=page.get_pixmap(matrix=fitz.Matrix(120/72,120/72),colorspace=fitz.csRGB,alpha=False)
        path=imgdir/f'page-{page.number+1:03d}.png';pix.save(path)
        pixel=sha(pix.samples);png=sha(path.read_bytes());number=page.number+1
        reviewed=visualrows[number]
        ok=(pixel==exp['pixel_sha256']==reviewed['pixel_sha256'] and
            png==exp['png_sha256']==reviewed['png_sha256'] and
            [pix.width,pix.height]==[exp['width'],exp['height']] and reviewed['status']=='PASS')
        page_rows.append({'page':number,'width':pix.width,'height':pix.height,
                          'pixel_sha256':pixel,'png_sha256':png,'status':'PASS' if ok else 'FAIL'})
    result['pdf']={'path':manifest['pdf']['path'],**props(pdfpath),'pages':len(doc)}
    result['raster']={'dpi':120,'renderer':'PyMuPDF '+fitz.VersionBind,'mupdf':fitz.VersionFitz,
                      'colorspace':'RGB','alpha':False,'page_count':len(page_rows),
                      'page_matches':sum(r['status']=='PASS' for r in page_rows),'pages':page_rows,
                      'scope':'Downloaded PDF rerendered; every pixel/PNG compared to the individually visually reviewed final edition. Not a second all-page visual review.'}
    result['status']='PASS' if all(r['status']=='PASS' for r in page_rows) else 'FAIL'
    (E/'proof/fixed-redownload.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    assert result['status']=='PASS'
    print(json.dumps({'status':result['status'],'models':result['model_count'],
                      'files':result['retrieved_files_including_manifest'],'page_matches':result['raster']['page_matches'],
                      'pdf_sha256':result['pdf']['sha256']}),flush=True)

if __name__=='__main__':main()
