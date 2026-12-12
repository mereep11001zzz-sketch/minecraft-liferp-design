#!/usr/bin/env python3
"""Audit every current referenced case/pose/diagnostic, without duplicating rows."""
from pathlib import Path
import csv,hashlib,json
from uv_audit import audit_model

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
def read(p):return json.loads(p.read_text())
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def main():
    references={}
    def add(path,role,diagnostic=False):
        path=Path(path).resolve();key=str(path.relative_to(REPO));r=references.setdefault(key,{'path':key,'roles':[],'diagnostic':diagnostic})
        r['roles'].append(role);r['diagnostic']|=diagnostic
    for c in read(HERE/'data/cases.json')['cases']:
        for pose,path in c['models'].items():add(HERE/path,'case:'+c['id']+':'+pose)
    for c in read(HERE/'data/postures.json')['poses']:add(REPO/c['model_path'],'posture:'+c['id'])
    for c in read(HERE/'data/uv-diagnostics.json')['models']:add(REPO/c['path'],'uv:'+c['id'],True)
    results=[];layouts={};face_count=0;issues=[]
    fields=['model_id','element','face','texture','physical_width_u','physical_height_u','pixels_width','pixels_height','u_per_px_width','u_per_px_height','uv','integer_uv','in_bounds','pixel_budget_match','density_exception']
    with (HERE/'data/uv-audit.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for i,(path,reference) in enumerate(sorted(references.items()),1):
            r=audit_model(REPO/path,allow_diagnostic=reference['diagnostic']);identifier=f'UV{i:03d}';face_count+=len(r['rows'])
            compact=[]
            for row in r['rows']:
                compact.append([row['element'],row['face'],row['texture'],row['uv'],
                    [round(x,9) for x in row['physical_size_u']],row['pixels'],[round(x,9) for x in row['u_per_px']],row['expected_pixels'],row['density_exceptions_ja']])
                w.writerow({'model_id':identifier,'element':row['element'],'face':row['face'],'texture':row['texture'],
                  'physical_width_u':round(row['physical_size_u'][0],9),'physical_height_u':round(row['physical_size_u'][1],9),
                  'pixels_width':row['pixels'][0],'pixels_height':row['pixels'][1],
                  'u_per_px_width':round(row['u_per_px'][0],9),'u_per_px_height':round(row['u_per_px'][1],9),
                  'uv':json.dumps(row['uv']),'integer_uv':row['integer_uv'],'in_bounds':row['in_bounds'],'pixel_budget_match':row['pixel_budget_match'],
                  'density_exception':'／'.join(row['density_exceptions_ja'])})
            layout_id=hashlib.sha256(json.dumps(compact,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()[:16]
            layouts.setdefault(layout_id,{'row_count':len(compact),'columns':['element','face','texture','uv','size_u','pixels','u_per_px','expected_pixels','density_exceptions_ja'],'rows':compact})
            out={k:v for k,v in r.items() if k not in ('rows','scope_ja')};out.update(id=identifier,layout_id=layout_id,roles=reference['roles']);results.append(out)
            if not r['pass']:issues.append({'id':identifier,'path':path,'issues':r['issues']})
    report={'edition':'P01-01-FINAL-REVIEW-R1','models':results,'model_count':len(results),'pass_count':sum(r['pass'] for r in results),
      'all_pass':not issues,'face_row_count':face_count,'failed_models':issues,'distinct_layout_count':len(layouts),
      'minimum_face_gap_px':min(r['minimum_face_gap_px'] for r in results),'integer_uv_pass':all(not any('fractional_uv' in x for x in r['issues']) for r in results),
      'no_unintended_overlap':all(not r['overlaps'] for r in results),'blank_face_8x8_pass':all(r['face_front_8x8'] and not any('face_not_blank' in x for x in r['issues']) for r in results),
      'scope':'Every referenced saved model is read and audited. Identical numeric layouts share stored rows only after the independent per-file audit.',
      'table_reading_ja':'CSVのmodel_idをこのJSONのmodels.idへ結び、原本path・SHA-256・ケース/姿勢rolesを確認。面台帳の重複を減らすため、同じ数値のUV配置はlayout_idからuv-face-layouts.jsonを参照。',
      'layout_file':'uv-face-layouts.json','face_csv':'uv-audit.csv','model_csv':'uv-model-index.csv',
      'pixel_budget_rule':'max(1, floor(size_u + 0.5)); head.north=8x8','whole_body_64x64_required':False,'minimum_padding_px':1}
    write(HERE/'data/uv-audit.json',report)
    (HERE/'data/uv-face-layouts.json').write_text(json.dumps({'layouts':layouts},ensure_ascii=False,separators=(',',':'))+'\n')
    with (HERE/'data/uv-model-index.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['model_id','path','sha256','layout_id','face_count','pass','minimum_face_gap_px','roles']);w.writeheader()
        for r in results:w.writerow({'model_id':r['id'],'path':r['path'],'sha256':r['sha256'],'layout_id':r['layout_id'],'face_count':r['face_count'],'pass':r['pass'],'minimum_face_gap_px':r['minimum_face_gap_px'],'roles':' / '.join(r['roles'])})
    print(json.dumps({'model_count':len(results),'pass_count':report['pass_count'],'face_rows':face_count,'distinct_layouts':len(layouts),'issues':issues},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
