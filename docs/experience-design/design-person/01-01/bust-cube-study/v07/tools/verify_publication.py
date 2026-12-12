#!/usr/bin/env python3
"""Reacquire committed v07 bytes from a separately fetched Git object store."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,subprocess
import fitz
from PIL import Image,ImageChops
HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
PREFIX='docs/experience-design/design-person/01-01/bust-cube-study/v07'
APPROVED_PDF='0cf345a1e2bbb65bd10e87978416b7eceac1128b792521ce1e521c8ec7f50353'
def digest(data):return hashlib.sha256(data).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--git-dir',required=True);p.add_argument('--commit',required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    def fetch(path):return subprocess.check_output(['git','--git-dir',a.git_dir,'show',a.commit+':'+path])
    manifest_bytes=fetch(PREFIX+'/data/artifact-manifest.json')
    assert manifest_bytes==(HERE/'data/artifact-manifest.json').read_bytes()
    manifest=json.loads(manifest_bytes);rows=[]
    for entry in manifest['files']:
        rel=PurePosixPath(entry['path']);assert not rel.is_absolute() and '..' not in rel.parts
        data=fetch(PREFIX+'/'+str(rel));assert len(data)==entry['bytes'] and digest(data)==entry['sha256']
        assert data==(HERE/str(rel)).read_bytes()
        dest=a.output/str(rel);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
        rows.append({'path':str(rel),'bytes':len(data),'sha256':digest(data),'matches_reviewed_local':True})
    assert digest((a.output/'review.pdf').read_bytes())==APPROVED_PDF
    protected=[]
    for entry in json.loads((HERE/'data/source-preservation.json').read_text())['protected_models']:
        data=fetch(entry['path']);assert digest(data)==entry['sha256']
        protected.append({'path':entry['path'],'sha256':digest(data),'unchanged':True})
    d=fitz.open(a.output/'review.pdf');assert len(d)==12;pages=[]
    proof=a.output/'_verification';proof.mkdir(exist_ok=True)
    for page in d:
        dest=proof/f'page-{page.number+1:02d}-mupdf.png'
        page.get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False).save(dest)
        original=REPO/'tmp/pdfs/bust-v07'/dest.name
        aa=Image.open(dest).convert('RGB');bb=Image.open(original).convert('RGB')
        assert aa.size==bb.size and ImageChops.difference(aa,bb).getbbox() is None
        pages.append({'page':page.number+1,'pixels_equal_to_reviewed_page':True,'render_sha256':digest(dest.read_bytes())})
    result={'publication_commit':a.commit,'work_branch':'work/bust-deformation-v05',
      'retrieval':'separately fetched Git object store; immutable commit git show',
      'verified_artifacts':rows,'verified_artifact_count':len(rows),'protected_v06_models':protected,
      'pdf':{'path':'review.pdf','pages':12,'bytes':(a.output/'review.pdf').stat().st_size,'sha256':APPROVED_PDF,
             'all_pages_reopened_and_rendered':True,'all_pixels_equal_to_reviewed_pages':True,'page_checks':pages},
      'models_parsed':[],'formal_adoption':False,'overall':'PASS'}
    for rel in ['models/D-standard.bbmodel','references/D-standard-v06.bbmodel','references/U-standard-v06.bbmodel']:
        model=json.loads((a.output/rel).read_text());result['models_parsed'].append({'path':rel,'elements':len(model['elements']),'json_parsed':True})
    out=proof/'fixed-commit-verification.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'commit':a.commit,'files':len(rows),'pages':12,'protected_models':len(protected),'result':str(out),'overall':'PASS'}))
if __name__=='__main__':main()
