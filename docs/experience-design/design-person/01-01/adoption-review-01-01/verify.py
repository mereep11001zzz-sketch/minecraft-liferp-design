"""Read-only integrity check for the 01-01 review. Run with ordinary Python 3."""
from pathlib import Path
import csv,hashlib,json,zipfile
O=Path(__file__).resolve().parent
base=O.parents[4]
r2=O.parent/'final-review-r2'
r3=O.parent/'bust-common-rules-r3'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(d):return hashlib.sha256(d).hexdigest()
def check(p,h):
 if sha(p.read_bytes())!=h:raise ValueError(p)
def rows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def require(ok,where):
 if not ok:raise ValueError(where)
for q in rows(r3/'data/inherited-audit.csv')+rows(r3/'data/review-register.csv'):check(base/q['path'],q['sha256'])
for q in rows(r3/'data/current-inputs.csv'):check(base/q['model'],q['sha256'])
for q in read(O/'data/source-check.json')['frozen']:
 check(base/q['frozen_path'],q['frozen_sha256'])
 if 'v09_sha256' in q:check(O.parent/q['v09_model_path'],q['v09_sha256'])
for q in read(O/'data/measurement-check.json'):
 check(base/q['compared'],q['sha256'])
 if q['seat']:check(base/q['seat'],q['seat_sha256'])
check(r2/'review.pdf','5841498df9f1f7f6bd46b5d761c4afe47c9854aeaba346bb6850bd7e8a4119ea')
check(r3/'review.pdf','5a5153190683ee96b96d154d9404fa738b869aedb3c1b7b5179ee676ecc966d3')
edition=read(O/'data/page-map.json')
check(O/'review.pdf',edition['pdf_sha256'])
proof=read(O/'data/proof.json')
require(proof['pdf_sha256']==edition['pdf_sha256'] and len(edition['pages'])==len(proof['pages'])==22,'proof')
for p,pf in zip(edition['pages'],proof['pages']):
 check(O/p['png'],pf['png'])
 for s in p['sources']:
  for f in s['models']+s['pngs']:check(base/f['path'],f['sha256'])
expected={r['source_path']:r['source_sha256'] for r in read(r2/'data/application-checklist.json')['models']}
expected.update({r['path']:r['sha256'] for r in read(r3/'data/application-status.json')['models']})
records=rows(O/'data/application.csv')
require(len(records)==len(set(expected.values()))==309 and expected=={r['path']:r['source_sha256'] for r in records},'scope')
with zipfile.ZipFile(O/'roundtrip-evidence.zip') as logs,zipfile.ZipFile(O/'viewport-evidence.zip') as views:
 require(logs.testzip()==views.testzip()==None and len(views.namelist())==628 and len(logs.namelist())==618,'ZIP')
 for r in records:
  k=r['id'];check(base/r['path'],r['source_sha256'])
  log=json.loads(logs.read('logs/'+k+'.json'))
  require(log['isApp'] and log['version']==r['version']=='5.2.4' and log['source']['project']!=log['reopen']['project'],k)
  require(sha(logs.read('saved/'+r['saved_as']))==r['saved_sha256']==log['saved_sha256'],k)
  for col,suffix in [('view1','open'),('view2','reopen')]:
   require(sha(views.read('views/'+k+'-'+suffix+'.png'))==r[col],k)
  if r['phase']=='pilot':require(views.read('views/'+k+'-saved.png').startswith(b'\x89PNG'),k)
print('OK: base sources and figure paths, 309 round trips, 628 views, PDF and 22 PNGs. Integrity only.')
