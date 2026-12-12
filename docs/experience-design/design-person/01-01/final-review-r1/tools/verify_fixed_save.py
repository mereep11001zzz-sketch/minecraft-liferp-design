#!/usr/bin/env python3
"""Reacquire a fixed publication in an independent Git checkout and verify it.

Downloads only publication PDF, model ZIP and manifests; original model blobs
are checked against the fixed remote tree and the independently downloaded ZIP.
Every PDF page is rendered and every one of the 270 models is parsed anew.
"""
from pathlib import Path
import argparse,csv,hashlib,io,json,subprocess,zipfile
import fitz
from PIL import Image

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
PREFIX=str(HERE.relative_to(REPO))

def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('commit');ap.add_argument('destination');args=ap.parse_args()
 assert len(args.commit)==40 and all(c in '0123456789abcdef' for c in args.commit)
 dest=Path(args.destination).resolve();dest.mkdir(parents=True,exist_ok=True)
 checkout=dest/'independent-git';retrieved=dest/'retrieved';retrieved.mkdir(exist_ok=True)
 remote=subprocess.check_output(['git','remote','get-url','origin'],cwd=REPO,text=True).strip()
 if not checkout.exists():
  r=subprocess.run(['git','clone','--no-checkout','--filter=blob:none','--single-branch','--depth','1','--branch','work/bust-deformation-v05',remote,str(checkout)],capture_output=True,text=True)
  assert r.returncode==0,r.stderr.replace(remote,'<repository remote>')
 print('Independent repository opened',flush=True)
 have=subprocess.run(['git','cat-file','-e',args.commit+'^{commit}'],cwd=checkout,capture_output=True).returncode==0
 if not have:
  subprocess.run(['git','fetch','--depth','1','origin',args.commit],cwd=checkout,check=True,stdout=subprocess.DEVNULL)
 def obtain(name):
  data=subprocess.check_output(['git','show',args.commit+':'+PREFIX+'/'+name],cwd=checkout)
  out=retrieved/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
  print('Retrieved',name,len(data),flush=True);return data
 pdf=obtain('review.pdf');archive=obtain('editable-models.zip')
 model_manifest=json.loads(obtain('data/model-manifest.json'))
 artifact_manifest=json.loads(obtain('data/artifact-manifest.json'))
 tree_raw=subprocess.check_output(['git','ls-tree','-r','-z',args.commit],cwd=checkout)
 tree={}
 for line in tree_raw.split(b'\0'):
  if not line:continue
  meta,path=line.split(b'\t',1);mode,kind,gitsha=meta.decode().split()
  if kind=='blob':tree[path.decode()]=gitsha
 artifact_results=[]
 for a in artifact_manifest['artifacts']:
  assert tree.get(a['path'])==a['git_blob_sha1'],a['path']
  artifact_results.append({'path':a['path'],'git_blob_sha1':tree[a['path']]})
 expected=artifact_manifest['publication']
 assert sha_bytes(pdf)==expected['pdf_sha256'];assert sha_bytes(archive)==expected['zip_sha256']
 proof=json.loads(obtain('data/pdf-proof.json'));assert sha_bytes(pdf)==proof['pdf_sha256']
 doc=fitz.open(retrieved/'review.pdf');assert len(doc)==proof['page_count']==57
 pages=[]
 for i,p in enumerate(doc):
  pix=p.get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False)
  value=sha_bytes(pix.tobytes('png'));assert value==proof['page_records'][i]['proof_sha256'],i+1
  pages.append({'page':i+1,'raster_sha256':value,'same_as_visually_reviewed_page':True})
 print('All 57 PDF pages match visual proofs',flush=True)
 models=[];models_root=dest/'reopened-models';models_root.mkdir(exist_ok=True);zip_entries=[]
 with zipfile.ZipFile(retrieved/'editable-models.zip') as z:
  for name in z.namelist():
   if name=='OPEN_FIRST.txt':continue
   data=z.read(name);assert blob(data)==tree[name],name
   zip_entries.append({'path':name,'sha256':sha_bytes(data),'same_as_fixed_tree':True})
  for m in model_manifest['models']:
   data=z.read(m['path']);assert sha_bytes(data)==m['sha256'];assert blob(data)==tree[m['path']]==m['git_blob_sha1']
   parsed=json.loads(data);assert parsed.get('elements') and isinstance(parsed['elements'],list)
   out=(models_root/m['path']).resolve();assert out.is_relative_to(models_root)
   out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
   models.append({'path':m['path'],'sha256':sha_bytes(data),'git_blob_sha1':blob(data),'element_count':len(parsed['elements']),'json_reopened':True,'same_as_fixed_tree':True})
 assert len(models)==270
 print('All 270 models reopened and matched to fixed Git tree',flush=True)
 csv_results=[]
 for name in ['data/input-parameters.csv','data/measurements.csv','data/part-dimensions.csv','data/age-measurements.csv','data/uv-audit.csv']:
  data=obtain(name);assert blob(data)==tree[PREFIX+'/'+name]
  with zipfile.ZipFile(retrieved/'editable-models.zip') as z:
   if PREFIX+'/'+name in z.namelist():assert data==z.read(PREFIX+'/'+name),name
  rows=list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))));assert rows,name
  csv_results.append({'path':PREFIX+'/'+name,'sha256':sha_bytes(data),'rows':len(rows),'same_as_fixed_tree':True})
 image_entries=[a for a in artifact_manifest['artifacts'] if a['path'].endswith('.png')]
 subprocess.run(['git','checkout',args.commit,'--',*[a['path'] for a in image_entries]],cwd=checkout,check=True,stdout=subprocess.DEVNULL)
 figures=[]
 for a in image_entries:
  path=checkout/a['path'];data=path.read_bytes();assert sha_bytes(data)==a['sha256'];assert blob(data)==tree[a['path']]
  with Image.open(path) as img:
   size=list(img.size);img.verify()
  figures.append({'path':a['path'],'sha256':sha_bytes(data),'pixels':size,'decoded':True,'same_as_fixed_tree':True})
 print(f'All {len(image_entries)} PNGs decoded; all 5 CSV tables reopened',flush=True)
 record={'edition':'P01-01-FINAL-REVIEW-R1','verified_commit':args.commit,'branch':'work/bust-deformation-v05','method':'Independent shallow Git repository; fixed-commit PDF and ZIP downloads; every PDF page raster compared; every model extracted and JSON parsed; model and artifact blob SHA matched to fixed Git tree','same_checkout_as_authoring':False,'pdf':{'path':PREFIX+'/review.pdf','sha256':sha_bytes(pdf),'bytes':len(pdf),'page_count':57,'all_page_rasters_match':True},'model_zip':{'path':PREFIX+'/editable-models.zip','sha256':sha_bytes(archive),'bytes':len(archive),'model_count':len(models),'all_model_hashes_and_git_tree_match':True},'artifact_count_verified_in_fixed_tree':len(artifact_results),'all_artifact_blobs_match':True,'pages':pages,'models':models,'artifacts':artifact_results,'formal_adoption':False,'main_merged':False,'blockbench_gui_opened':False,'minecraft_runtime_tested':False,'result':'PASS'}
 record.update({'zip_entries_matching_fixed_tree':len(zip_entries),'csv_tables':csv_results,'figure_count':len(figures),'all_figures_decoded_and_hashes_match':True,'figures':figures})
 (HERE/'data/fixed-save-verification.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
 (dest/'verification-result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:record[k] for k in ['verified_commit','result','artifact_count_verified_in_fixed_tree','pdf','model_zip']},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
