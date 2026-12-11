#!/usr/bin/env python3
"""Read a separately fetched immutable publication; never regenerate geometry/PDF."""
from __future__ import annotations
import argparse, hashlib, json, re, subprocess
from pathlib import Path
import fitz

ROOT=Path(__file__).resolve().parents[1]
REPO=next(p for p in ROOT.parents if (p/'.git').exists())
def load(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--retrieved-repo',type=Path,required=True)
    ap.add_argument('--commit',required=True)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--page-images',type=Path)
    args=ap.parse_args()
    assert re.fullmatch('[0-9a-f]{40}',args.commit), 'full immutable commit required'
    fresh=args.retrieved_repo.resolve();assert fresh!=REPO.resolve(), 'separate retrieval required'
    head=subprocess.check_output(['git','-C',str(fresh),'rev-parse','HEAD'],text=True).strip()
    assert head==args.commit, (head,args.commit)
    relative=ROOT.relative_to(REPO);remote=fresh/relative
    generation=load(ROOT/'proof/pdf-generation.json')
    raster=load(ROOT/'proof/pdf-raster-manifest.json')
    assert generation['sha256']==raster['pdf_sha256']==sha(remote/'review.pdf')==sha(ROOT/'review.pdf')
    metadata=[]
    for name in ['data/cases.json','data/postures.json','data/measurements.json','data/measurements.csv','data/box-dimensions.csv','data/case-parameters.json','data/uv-faces.csv','data/atlas-layout.json','data/uv-diagnostics.json','proof/source-preservation.json','page-map.json','models/README.md','README.md','design.md','composition-design.md','posture-design.md','measurement-contract.md']:
        actual=sha(remote/name);assert actual==sha(ROOT/name),name
        metadata.append({'path':str(relative/name),'sha256':actual,'matches_reviewed_copy':True})
    stable=load(remote/'proof/publication-artifacts.json')
    assert sha(remote/'proof/publication-artifacts.json')==sha(ROOT/'proof/publication-artifacts.json')
    for entry in stable['files']:
        assert sha(fresh/entry['path'])==entry['sha256']==sha(REPO/entry['path']),entry['path']
    models=[]
    def check(path,expected,role,case_id=None,pose=None):
        local=(ROOT/path).resolve() if not str(path).startswith('docs/') else (REPO/path).resolve()
        rel=local.relative_to(REPO);p=fresh/rel;digest=sha(p)
        assert digest==expected==sha(local),str(rel)
        data=load(p);assert data['elements'] and data['textures']
        models.append({'path':str(rel),'sha256':digest,'role':role,'case_id':case_id,'pose':pose,'element_count':len(data['elements']),'json_reopened':True,'matches_reviewed_copy':True})
    for case in load(remote/'data/cases.json')['cases']:
        for pose,entry in case['model_files'].items():check(entry['path'],entry['sha256'],'current_body',case['id'],pose)
    body_count=len(models);assert body_count==216
    for pose in load(remote/'data/postures.json')['poses']:
        check(pose['model_path'],pose['model_sha256'],'static_posture',pose['id'])
    posture_count=len(models)-body_count;assert posture_count==36
    for diag in load(remote/'data/uv-diagnostics.json')['models']:
        check(diag['model_path'],diag['sha256'],'updated_uv_diagnostic',diag['case_id'],diag['variant'])
    uv_count=len(models)-body_count-posture_count;assert uv_count==4
    for path,digest in load(remote/'proof/source-preservation.json')['frozen_source_sha256'].items():check(path,digest,'frozen_standard')
    assert len(models)==260
    doc=fitz.open(remote/'review.pdf');assert len(doc)==raster['pages']==76
    if args.page_images:args.page_images.mkdir(parents=True,exist_ok=True)
    page_checks=[]
    for page,expected in zip(doc,raster['page_images']):
        pix=page.get_pixmap(matrix=fitz.Matrix(raster['dpi']/72,raster['dpi']/72),alpha=False)
        digest=hashlib.sha256(pix.samples).hexdigest();assert digest==expected['pixel_sha256'],page.number+1
        if args.page_images:pix.save(args.page_images/f'page-{page.number+1:02d}.png')
        page_checks.append({'page':page.number+1,'pixel_sha256':digest,'size':[pix.width,pix.height],'matches_visually_reviewed_page':True})
    result={'version':'P01-01-BODY-R3','status':'PASS','repository':'mereep11001zzz-sketch/minecraft-liferp-design','fixed_commit':args.commit,'retrieval':'Separate sparse Git checkout fetched from remote; full immutable commit and bytes reopened. No model, figure or PDF generation.','pdf':{'path':str(relative/'review.pdf'),'sha256':generation['sha256'],'pages':len(doc),'all_pages_rendered':True,'all_page_pixels_match_reviewed_copy':True,'dpi':raster['dpi'],'renderer':'PyMuPDF '+fitz.VersionBind},'counts':{'current_body_models':body_count,'static_postures':posture_count,'updated_uv_diagnostics':uv_count,'frozen_standards':4,'total_model_files_reopened':len(models),'stable_publication_files_matched':len(stable['files'])},'metadata':metadata,'models':models,'pages':page_checks,'scope':'File reopening, hashes, JSON parsing and PDF rendering. Blockbench GUI editing, physical COM, joint motion and formal adoption are separate.'}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'fixed_commit':args.commit,'pdf_sha256':generation['sha256'],'pages':len(doc),'models_reopened':len(models)},ensure_ascii=False))
if __name__=='__main__':main()
