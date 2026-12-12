#!/usr/bin/env python3
"""Create navigable indices, explicit input CSV and a verified model bundle."""
from pathlib import Path
import argparse,csv,hashlib,json,os,zipfile

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def flatten(d,prefix=''):
 out={}
 for k,v in d.items():
  key=prefix+k
  if isinstance(v,dict):out.update(flatten(v,key+'.'))
  else:out[key]=json.dumps(v,ensure_ascii=False) if isinstance(v,(list,tuple)) else v
 return out
def mdlink(path,parent,label=None):
 p=Path(path);return '['+(label or p.name)+']('+os.path.relpath(p,parent)+')'

def indices():
 cases=read(HERE/'data/cases.json')['cases'];poses=read(HERE/'data/postures.json')
 if isinstance(poses,dict):poses=poses.get('poses',poses.get('postures',[]))
 rows=[]
 for c in cases:
  row={'id':c['id'],'sex':c.get('sex'),'age':c.get('age'),'label':c.get('label'),'group':c.get('group')}
  row.update(flatten(c.get('body_parameters',{}),'body.'))
  row.update(flatten(c.get('parameters',{}),'input.'))
  rows.append(row)
 fields=['id','sex','age','label','group']+sorted(set().union(*(set(x) for x in rows))-{'id','sex','age','label','group'})
 with (HERE/'data/input-parameters.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 parent=HERE/'models';parent.mkdir(exist_ok=True)
 s=['# 最終レビューの編集原本','',
 '対象は候補の92ケースと静止38姿勢。保存済み原本は参照し、変更した原本だけをこの版へ追加した。胸の旧メッシュや不許容診断を候補の入力へ混ぜない。',
 '', '[レビュー索引](../README.md) ／ [入力CSV](../data/input-parameters.csv) ／ [完全な原本・ハッシュ台帳](../data/cases.json) ／ [編集原本ZIP](../editable-models.zip)','',
 '## 体格・年齢・身長の92ケース','', '| ID | 内容 | 測定 | T | 座位／仰臥 |','|---|---|---|---|---|']
 for c in cases:
  mods=c['models']
  links={k:mdlink((HERE/v).resolve(),parent,k) for k,v in mods.items()}
  s.append('| '+c['id']+' | '+str(c.get('label',''))+' | '+links.get('measurement','—')+' | '+links.get('T','—')+' | '+links.get('seat',links.get('supine','—'))+' |')
 s+=['','## 静止38姿勢','','姿勢は[原本・測定・監査の台帳](../data/postures.json)と[姿勢設計](../posture-design.md)に結ぶ。標準女性の身構えだけ、追加の腕開き2°を明示した候補である。','', '| ID | 原本 | 判定 |','|---|---|---|']
 for c in poses:
  path=c.get('model') or c.get('path') or c.get('model_path')
  if isinstance(path,dict):path=path.get('path')
  if not path:continue
  p=REPO/path if str(path).startswith('docs/') else (HERE/path).resolve()
  s.append('| '+str(c.get('id',c.get('case_id','')))+' | '+mdlink(p,parent)+' | 静止数値PASS・外観レビュー待ち |')
 s+=['','## UV診断と不許容例','','[UVの8診断原本](../data/uv-diagnostics.json)はチェック柄と1px線の検査表示。肌の描き込み原本ではない。', '',
 '不許容の入力は [胸の3例](../data/bust-rejected-inputs.json)、[低身長の1例](../data/age-rejected-example.json)、[標準身構えの修正前](../data/posture-first-failure.json)で理由と原本を確認する。候補の一覧と配布用270原本へは含めない。', '',
 '## 形式','','`.bbmodel` はGeneric Modelの保存JSON。画像を内蔵し、面ごとのUVを保存。Blockbench実アプリでの開閉・再保存を実施したという意味ではなく、保存JSONの独立再読込と全頂点・面UV・画像・ハッシュを照合した。','']
 (parent/'README.md').write_text('\n'.join(s))

def bundle():
 uv=read(HERE/'data/uv-audit.json');entries=[]
 for row in uv['models']:
  p=REPO/row['path'];assert sha(p)==row['sha256']
  entries.append({'path':row['path'],'sha256':sha(p),'git_blob_sha1':hashlib.sha1(b'blob '+str(p.stat().st_size).encode()+b'\0'+p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'roles':row.get('roles',[]),'diagnostic':row.get('diagnostic',False)})
 manifest={'edition':'P01-01-FINAL-REVIEW-R1','model_count':len(entries),'candidate_or_static_models':sum(not x['diagnostic'] for x in entries),'uv_diagnostic_models':sum(x['diagnostic'] for x in entries),'unapproved_failed_inputs_included':False,'models':entries}
 (HERE/'data/model-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 files={REPO/x['path'] for x in entries}
 names=['README.md','design.md','deformation-design.md','age-design.md','posture-design.md','measurement-contract.md','uv-design.md','decision-register.md','models/README.md']
 names+=['data/'+x for x in ['model-manifest.json','input-parameters.csv','cases.json','postures.json','measurements.csv','measurements.json','part-dimensions.csv','age-parameters.csv','age-parameters.json','age-bust-limits.csv','uv-audit.csv','uv-audit.json','uv-model-index.csv','uv-face-layouts.json']]
 files.update(HERE/n for n in names)
 out=HERE/'editable-models.zip'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for p in sorted(files):
   assert p.exists(),p
   info=zipfile.ZipInfo(str(p.relative_to(REPO)),date_time=(2026,12,13,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16
   z.writestr(info,p.read_bytes())
  z.writestr('OPEN_FIRST.txt','LifeRP 01-01 final-review-r1\nOpen docs/experience-design/design-person/01-01/final-review-r1/models/README.md\n270 serialized models: 262 candidate/static originals + 8 UV diagnostic displays.\nAll historical repository paths are retained so relative model references resolve.\nThe review PDF, render sources and full audit records are published alongside this ZIP in GitHub.\nUnapproved failed inputs remain separate diagnostics in the repository.\nFormal adoption: false.\n')
 with zipfile.ZipFile(out) as z:
  for e in entries:assert hashlib.sha256(z.read(e['path'])).hexdigest()==e['sha256'],e['path']
 record={'zip':'editable-models.zip','sha256':sha(out),'bytes':out.stat().st_size,'model_count':len(entries),'model_hash_readback':'all match','entry_count':len(files)+1}
 (HERE/'data/bundle-audit.json').write_text(json.dumps(record,indent=2)+'\n')
 print(json.dumps(record))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--bundle',action='store_true');args=ap.parse_args()
 indices()
 if args.bundle:bundle()
