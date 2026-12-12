from pathlib import Path
from collections import defaultdict, Counter
import csv, hashlib, json, os, re

HERE=Path(__file__).resolve().parent
# Resolve the checkout root from this saved tool, not the caller working directory.
# This also works in an extracted package without a .git directory.
_TOOL_RELATIVE=Path('docs/experience-design/design-person/01-01/final-review-r2/tools')
REPO=next((parent for parent in HERE.parents if (parent/_TOOL_RELATIVE).resolve()==HERE),None)
if REPO is None:
    raise RuntimeError('Place this tool under the preserved repository-relative final-review-r2/tools path.')
ROOT=REPO
BASE='docs/experience-design/design-person/01-01'
R1=f'{BASE}/final-review-r1'
R2=f'{BASE}/final-review-r2'
DATA=f'{R2}/data'
CACHE={}
PATHS=set()
POINTERS=set()

def load(path):
    if path not in CACHE:CACHE[path]=json.loads((ROOT/path).read_text())
    return CACHE[path]
def digest(path):return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
def locate(pointer,obj):
    for piece in pointer.lstrip('/').split('/') if pointer else []:
        k=piece.replace('~1','/').replace('~0','~')
        obj=obj[int(k)] if isinstance(obj,list) else obj[k]
    return obj

def ref(path,pointer=None):
    assert (ROOT/path).is_file(),path
    PATHS.add(path)
    out={'path':path,'relative_path':os.path.relpath(ROOT/path,ROOT/DATA)}
    if pointer is not None:
        locate(pointer,load(path)); POINTERS.add((path,pointer));out['json_pointer']=pointer
    return out

def r2(name,pointer=None):return ref(f'{DATA}/{name}',pointer)
def r1(name,pointer=None):return ref(f'{R1}/data/{name}',pointer)
def unique(items):
    out=[];seen=set()
    for x in items:
        k=json.dumps(x,ensure_ascii=False,sort_keys=True)
        if k not in seen:out.append(x);seen.add(k)
    return out

def fixed_retrieval_gate(record,current_pdf_sha256,pdf_path):
    """Recognize only the exact successful scope recorded by verify_fixed_delivery.py.

    This evaluates an existing record; it performs no retrieval and certifies
    neither this later criteria file nor the retrieval record itself.
    """
    def pending(reason):
        return {'pass':False,'status':'PENDING_FIXED_COMMIT_RETRIEVAL','reason':reason}
    if not isinstance(record,dict):return pending('record_missing_or_unreadable')
    if record.get('status')!='PASS_FIXED_RETRIEVAL':return pending('record_status_is_not_PASS_FIXED_RETRIEVAL')
    commit=record.get('fixed_commit')
    if not isinstance(commit,str) or not re.fullmatch(r'[0-9a-fA-F]{40}',commit):
        return pending('exact_fixed_commit_SHA_missing')
    environment=record.get('checkout_environment',{})
    if not isinstance(environment,dict) or environment.get('head')!=commit or environment.get('head_matches_requested_commit') is not True:
        return pending('recorded_checkout_head_does_not_match_fixed_commit')
    summary=record.get('summary',{})
    pdf=record.get('pdf',{})
    files=record.get('files',[])
    if not isinstance(summary,dict) or not isinstance(pdf,dict) or not isinstance(files,list):
        return pending('record_schema_invalid')
    if record.get('errors')!=[] or summary.get('error_count')!=0:
        return pending('retrieval_errors_recorded')
    if not files or summary.get('all_expected_file_hashes_and_sizes_match') is not True or summary.get('files_compared')!=len(files) or summary.get('expected_file_count')!=len(files):
        return pending('file_scope_is_not_fully_matched')
    if any(not isinstance(item,dict) or item.get('match') is not True for item in files):
        return pending('a_recorded_file_does_not_match')
    pdf_rows=[(i,item) for i,item in enumerate(files) if item.get('path')==pdf_path]
    if len(pdf_rows)!=1:return pending('verified_PDF_file_record_is_not_unique')
    pdf_index,pdf_file=pdf_rows[0]
    if pdf_file.get('actual_sha256')!=current_pdf_sha256 or pdf_file.get('expected_sha256')!=current_pdf_sha256:
        return pending('verified_PDF_SHA_differs_from_current_review_PDF')
    if pdf.get('path')!=pdf_path or pdf.get('expected_page_count')!=100 or pdf.get('actual_page_count')!=100:
        return pending('verified_PDF_is_not_the_current_100_page_target')
    if pdf.get('all_100_RGB_hashes_match') is not True or summary.get('all_100_PDF_RGB_hashes_match') is not True or summary.get('PDF_pages_compared')!=100:
        return pending('100_page_RGB_match_not_confirmed')
    pages=pdf.get('pages',[])
    if not isinstance(pages,list) or len(pages)!=100 or any(not isinstance(page,dict) or type(page.get('page')) is not int for page in pages):
        return pending('exactly_100_page_records_required')
    if sorted(page['page'] for page in pages)!=list(range(1,101)):
        return pending('page_numbers_missing_or_duplicated')
    for page in pages:
        expected=page.get('expected_RGB_sha256'); actual=page.get('actual_RGB_sha256')
        if page.get('match') is not True or not isinstance(expected,str) or not re.fullmatch(r'[0-9a-fA-F]{64}',expected) or actual!=expected:
            return pending('a_page_RGB_record_does_not_match')
        pixels=page.get('expected_pixels')
        if not isinstance(pixels,list) or len(pixels)!=2 or any(type(n) is not int or n<=0 for n in pixels) or page.get('actual_pixels')!=pixels:
            return pending('a_page_dimension_record_does_not_match')
    limits=record.get('scope_limits')
    if not isinstance(limits,list) or not limits or not all(isinstance(x,str) for x in limits):
        return pending('recorded_scope_limits_missing')
    return {'pass':True,'status':'PASS_FIXED_CONTENT_RETRIEVAL','fixed_commit':commit,
            'verified_pdf_sha256':current_pdf_sha256,'verified_file_count':len(files),
            'pdf_file_record_index':pdf_index,'verified_page_count':100,
            'record_scope_limits':limits,'later_record_itself_independently_retrieved':False,
            'later_criteria_file_independently_retrieved':False}

MAN=load(f'{DATA}/model-manifest.json')
CASES=load(f'{DATA}/cases-combined.json')['cases']
POSES=load(f'{DATA}/postures-combined.json')['poses']
PAGES=load(f'{DATA}/page-map.json')
APPS=load(f'{DATA}/application-checklist.json')
AUDIT=load(f'{DATA}/combined-audit.json')
CASE={x['id']:(i,x) for i,x in enumerate(CASES)}
POSE={x['id']:(i,x) for i,x in enumerate(POSES)}
BUST_SOURCE_INDEX={x['id']:i for i,x in enumerate(load(f'{DATA}/bust-cases.json')['cases'])}
MODEL={}
for kind in ['models','rejected_models']:
    for i,x in enumerate(MAN[kind]):MODEL[x['path']]=(kind,i,x)
APP={x['source_path']:(i,x) for i,x in enumerate(APPS['models'])}
FIGCAT=defaultdict(list)
FIGMODELS=defaultdict(set)
for name in ['age-figures.json','bust-figures.json','posture-figures.json','supplement-figures.json']:
    for i,f in enumerate(load(f'{DATA}/{name}')['figures']):
        path=f.get('image',f.get('path'));FIGCAT[path].append(r2(name,f'/figures/{i}'))
        for m in f.get('models',f.get('source_models',[])):
            FIGMODELS[path].add(m if isinstance(m,str) else m['path'])
for f in PAGES['figures']:
    if f.get('model'):FIGMODELS[f['path']].add(f['model'])
# Composite inherited figures require their source ledger, not a stand-in body.
for name,figfield,rowsfield,pathfield in [
 ('posture-focus-figure.json','image','records','path'),
]:
    d=load(f'{R1}/data/{name}'); fp=d[figfield];fp=fp if fp.startswith('docs/') else f'{R1}/{fp}'
    FIGCAT[fp].append(r1(name))
    FIGMODELS[fp].update(x[pathfield] for x in d[rowsfield])
for f in ['measurement-standing.png','measurement-hands.png']:
    FIGCAT[f'{R1}/figures/{f}'].append(r1('measurement-figure-audit.json'))
for x in load(f'{R1}/data/seat-figure-landmarks.json')['cases']:
    FIGMODELS[f'{R1}/figures/measurement-seated.png'].add(x['model_path'])
FIGCAT[f'{R1}/figures/measurement-seated.png'].append(r1('seat-figure-landmarks.json'))
for f in ['bust-sections.png','bust-horizontal.png']:
    FIGCAT[f'{R1}/figures/{f}'].append(r1('bust-section-figures.json'))
    FIGMODELS[f'{R1}/figures/{f}'].update(f"{R1}/{x['path']}" for x in load(f'{R1}/data/bust-section-figures.json')['source_models'])
for pg in PAGES['pages']:
    for f in pg['images']:
        if not FIGMODELS[f]:FIGMODELS[f].update(pg['models'])

CASE_AUDIT=defaultdict(list)
for i,x in enumerate(load(f'{R1}/data/independent-body-audit.json')['records']):
    CASE_AUDIT[x['case_id']].append(r1('independent-body-audit.json',f'/records/{i}'))
for prefix,name,key in [(R1,'age-cases.json','audit'),(R2,'age-cases.json','checks'),(R2,'bust-cases.json','checks')]:
    for i,x in enumerate(load(f'{prefix}/data/{name}')['cases']):
        CASE_AUDIT[x['id']].append(ref(f'{prefix}/data/{name}',f'/cases/{i}/{key}'))
POSE_AUDIT={}
for prefix in [R1,R2]:
    for i,x in enumerate(load(f'{prefix}/data/'+('postures.json' if prefix==R1 else 'posture-cases.json'))['poses']):
        name='postures.json' if prefix==R1 else 'posture-cases.json'
        POSE_AUDIT[x['id']]=ref(f'{prefix}/data/{name}',f'/poses/{i}/audit')

rows=[]
def add(eid,criteria,title,pages,case_ids=None,pose_ids=None,poses=('measurement',),paths=None,reject_suffixes=None,
        status='PASS_FINITE_SAVED_CASES',summary='',limit='',refs=None,model_sets=None,input_extra=None,appearance='REVIEW_REQUIRED',historical=None):
    case_ids=case_ids or [];pose_ids=pose_ids or [];paths=list(paths or [])
    inp=[];numeric=list(refs or [])
    for cid in case_ids:
        i,c=CASE[cid]
        inp.append({'case_id':cid,**r2('cases-combined.json',f'/cases/{i}/all_explicit_inputs')})
        if cid in BUST_SOURCE_INDEX:
            bi=BUST_SOURCE_INDEX[cid]
            inp.extend([{'case_id':cid,'input_role':'inherited_body_kind',**r2('bust-cases.json',f'/cases/{bi}/source_body')},
                        {'case_id':cid,'input_role':'exact_saved_body_sources_with_hashes',**r2('bust-cases.json',f'/cases/{bi}/sources')},
                        {'case_id':cid,'input_role':'explicit_breast_inputs',**r2('bust-cases.json',f'/cases/{bi}/inputs')}])
        paths.extend(c['models'][p] for p in poses if p in c['models'])
        numeric.extend(CASE_AUDIT[cid])
    for pid in pose_ids:
        i,p=POSE[pid];paths.append(p['model_path'])
        inp.append({'pose_id':pid,'input_fields':['parameters','chest_inputs','source_body_model','source_body_sha256'],**r2('postures-combined.json',f'/poses/{i}')})
        if pid in POSE_AUDIT:numeric.append(POSE_AUDIT[pid])
    for suffix in reject_suffixes or []:
        found=[p for p in MODEL if p.endswith(suffix)];assert len(found)==1,(eid,suffix,found);paths.extend(found)
    models=[];required=[]
    for p in dict.fromkeys(paths):
        kind,i,m=MODEL[p]
        models.append({'model_id':m['model_id'],**ref(p),'sha256':m['sha256'],'category':m['category'],'manifest_ref':r2('model-manifest.json',f'/{kind}/{i}')})
        if kind=='rejected_models':inp.append({'model_id':m['model_id'],**r2('model-manifest.json',f'/{kind}/{i}/explicit_inputs')})
        if p in APP:
            ai,a=APP[p];required.append({'model_id':m['model_id'],**r2('application-checklist.json',f'/models/{ai}'),'status':a['status']})
    figs=[]
    for fi,f in enumerate(PAGES['figures']):
        if f['page'] not in pages:continue
        pictured=[MODEL[p][2]['model_id'] for p in FIGMODELS[f['path']] if p in MODEL]
        figs.append({**ref(f['path']),'sha256':f['sha256'],'pdf_page':f['page'],'page_map_ref':r2('page-map.json',f'/figures/{fi}'),
                     'figure_catalog_refs':FIGCAT[f['path']],
                     'visualized_model_ids':sorted(pictured),'model_ids_in_this_evidence_row':sorted(set(pictured)&{x['model_id'] for x in models})})
    page_refs=[{'page':p,'title_ja':PAGES['pages'][p-1]['title'],**r2('page-map.json',f'/pages/{p-1}')} for p in pages]
    rows.append({'evidence_id':eid,'criteria':criteria,'requirement_ja':title,'scope_ja':summary,
       'case_ids':case_ids,'pose_ids':pose_ids,'model_refs':models,'model_set_refs':model_sets or [],'historical_sources':historical or [],
       'input_refs':unique(inp+list(input_extra or [])),
       'figure_refs':figs,'figure_scope_ja':'図の中の比較対象を visualized_model_ids で列挙。この行の判定対象は model_ids_in_this_evidence_row。図中の別原本へ判定を広げない。' if figs else 'この行は数表・検査記録・引渡し契約。対応PDF頁の表/本文と原本台帳を読む。比較モデル画像の代用ではない。',
       'pdf_pages':pages,'pdf_page_refs':page_refs,
       'numeric_result':{'status':status,'evidence_refs':unique(numeric),'scope_ja':summary,'not_application_roundtrip':True},
       'appearance_result':{'status':appearance,'status_ja':{'REVIEW_REQUIRED':'要判断・正式採用なし','REJECTED_GEOMETRY':'未成立・候補外','NOT_APPLICABLE':'書類/照合の行。形状採否を示さない。'}[appearance],'formal_adoption':False},
       'application_state':{'status':'PENDING_REQUIRED','required_selected_model_refs':required,'required_selected_model_count':len(required),'overall_required_originals':96,'overall_roundtrip_passed':0,
          'selection_ref':r2('application-checklist.json'),'note_ja':'実アプリは全96対象で未実施。選外の継承原本をこの行だけで新たな実アプリ必須対象に増やさず、JSON検査から合格を推定しない。'},
       'limitation_ja':limit or '列挙した保存入力・姿勢だけの証拠。未列挙の組合せや連続入力域、動作、実接触の合格へ一般化しない。',
       'complete_requirement_gate':False,'formal_adoption':False})

# 1. Frozen standard and required construction details.
add('C1-M-standard',[1],'男性B-M2 v16を保持し、測定直立/Tの四方向を照合',[3,4,5],['M-standard'],poses=('measurement','T'),refs=[r2('standard-geometry-audit.json','/frozen_original_audit')],summary='非指定部位・元箱を保持。正面/横/背面/斜めとTは同条件の保存原本比較。')
add('C1-F-standard',[1,3],'女性B-F2 v17とv09左右2箱を保持',[3,6,7],['F-standard'],poses=('measurement','T'),refs=[r2('standard-geometry-audit.json','/frozen_original_audit')],summary='女性の非胸要素はv17。胸の左右実頂点はv09と1e-8u未満で一致。',historical=[{'source_id':'B-F2-v17-base',**ref(f'{BASE}/roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel')},{'source_id':'BUST-v09-D-standard',**ref(f'{BASE}/bust-cube-study/v09/models/D-standard-lower-edge-fix.bbmodel')},{'source_id':'BUST-v06-D-lineage',**ref(f'{BASE}/bust-cube-study/v06/models/D-standard.bbmodel'),'role_ja':'発想の継承元。v06原本を現標準の代わりに使用しない。'}])
add('C1-trunk',[1],'胸郭/胴/腰の分離と、胴の幅奥行・腰高1.5u',[3,4,6],['M-standard','F-standard'],refs=[r2('standard-geometry-audit.json','/models')],summary='男女標準とも胴幅<腰幅、胴奥行<腰奥行、腰箱高1.5u。大きい箱の構成を保持。')
add('C1-hands',[1],'男女の開き手5指・掌へ接続する親指と男性手首接続面',[3,8],['M-standard','F-standard'],poses=('measurement','T'),refs=[r2('standard-geometry-audit.json','/models')],summary='各手5指の掌交差、男性の前腕端と掌手首面の対応を保存原本から照合。')
add('C1-F-arm-ratio',[1],'女性v17の上腕/前腕比率を保持',[3,6,7,8],['F-standard'],poses=('measurement','T'),refs=[r2('standard-geometry-audit.json','/models/2/arm_ratios'),r2('standard-geometry-audit.json','/models/3/arm_ratios')],summary='前腕/上腕の幅比0.952380952381、奥行比0.904761904762。箱長4.3u/4.0u、関節間4u/4uを保持。')

# 2. Age morphology, height within age, boundaries, combined saved ends.
centers=[x['id'] for x in CASES if x['id'].startswith('AGE-') and (x['id'].endswith('-center') or x['id'].endswith('-reference'))]
add('C2-age-ratios',[2],'年齢比率は部位別補間、子どもを成人一律縮小にしない',[54,55,64],centers,refs=[r1('age-parameters.json'),r1('age-interpolation-audit.json')],summary='男女の8年齢代表と女性既定胸3例を区別。頭/首/胸郭/胴/腰/四肢断面/手/足を個別の年齢入力から保持。')
for age,pg in [(0.5,56),(3,57),(6,58),(10,59),(13,60),(16,61),(25,62),(70,63)]:
    token='0p5' if age==0.5 else str(age)
    ids=[f'AGE-{sex}-{token}-{h}' for sex in 'MF' for h in ['low','center','high']]
    add(f'C2-height-{token}',[2],f'{age}歳：同年齢の低め/基準/高めを別検証',[pg,64],ids,summary='男女各3入力。頭・手・足・断面と身長差の部位配分を区別。女性16歳以降の身長比較はS2.2uを明示した比較用入力。',limit='この年齢の保存した6入力のみ。年齢既定の胸が低身長でもそのまま成立するという主張ではない。')
add('C2-boundary-probes',[2],'9制御点の54形状と96方向の直前/直後照合',[64,65],['AGE-M-13-center','AGE-F-13-center'],status='PASS_NUMERICAL_PROBES_ONLY',refs=[r2('age-boundary-audit.json')],input_extra=[r2('age-boundary-audit.json','/anchors'),r2('age-boundary-audit.json','/boundary_probes')],summary='0/.5/3/6/10/16/25/70/100歳、男女×身長-1/0/+1。0.001年と0.00001年で有限収束検査。最大小刻み座標差0.000060u。',limit='±εの重複原本は出力しない。54/96は原本数ではなく数値プローブ数。C0の有限検査であり全多軸域/勾配一致/胸の全域成立の証明ではない。')
add('C2-elder-posture',[2],'高齢者の猫背を年齢だけで強制しない',[54,55,63,65],['AGE-M-25-center','AGE-M-70-center','AGE-F-25-center','AGE-F-70-center'],refs=[r2('age-boundary-audit.json','/old_age_neutral_comparisons')],summary='全体格入力0の25/70/100歳非胸形状は一致。保存70歳の筋肉-.35/脂肪+.15は代表個体の入力であり年齢の自動姿勢ではない。',limit='100歳は数値比較。保存70歳個体との外観比較は入力差を含む。強制猫背を導入せず、任意姿勢の可動域は対象外。')
for sex,basepage in [('M',66),('F',72)]:
    for ai,age in enumerate([6,16,70]):
        ids=[f'AGE-{sex}-{age}-low',f'age-{sex}-{age}-low-lean',f'AGE-{sex}-{age}-high',f'age-{sex}-{age}-high-mass']
        add(f'C2-combined-{sex}-{age}',[2,3],f'{sex} {age}歳：年齢×身長×筋肉/脂肪の代表両端',[basepage+2*ai,basepage+2*ai+1],ids,poses=('measurement','seat'),summary='元の低/高身長原本と、同じ身長へ筋肉/脂肪±1を重ねた候補を対応づける。非指定箱・姿勢を保持。'+(' F16低身長細身は基準角d=.12uを別入力として明示。' if sex=='F' and age==16 else ''))
for cid,pg in [('age-M-16-low-lean-skeleton-end',78),('age-M-70-high-mass-skeleton-end',79)]:
    parent=cid.replace('-skeleton-end','')
    add(f'C2-{cid}',[2,3],'年齢・身長・量感へ骨格端を重ねた差分',[pg],[parent,cid],poses=('measurement','seat'),summary='肩/胸郭奥行/腰/胴脚配分を明示し、同年齢・身長・量感の親ケースと比較。任意多軸域の網羅とはしない。')
add('C2-F16-anchor-failure',[2,3],'女性16歳低身長細身：年齢既定基準角は未成立',[74,75,80,82],reject_suffixes=['/age-F-16-low-lean-default-anchor-REJECTED.bbmodel'],status='FAIL_SAVED_DIAGNOSTIC',appearance='REJECTED_GEOMETRY',refs=[r2('age-rejected-inputs.json','/cases/0/audit')],input_extra=[r2('age-rejected-inputs.json','/cases/0/parameters'),r2('age-rejected-inputs.json','/cases/0/bust_inputs')],summary='S2.2u/開き8°/面角71°、年齢既定d=.161215276277uでは背面突出0.024693176789u。候補へ混ぜない。')
add('C2-F16-anchor-candidate',[2,3],'女性16歳低身長細身：一辺と方向を保つ基準角候補',[74,75,80,82],['age-F-16-low-lean'],poses=('measurement','seat'),summary='一辺/開き/面角を保ちd=.12uを明示入力。背面余白+.016522099488u。測定/座位を同じ胸版で保存。',limit='標準や年齢既定の自動補正ではない。有限候補の数値成立と外観の採否は別。6静止姿勢や動作はこの年齢候補の検証範囲に含まない。')

# 3. Independent body inputs and breast examples.
for axis,jp,pairpages in [('muscle','筋肉',(9,10)),('flesh','脂肪',(11,12)),('belly','下腹',(14,15))]:
    for sex,pg in zip('MF',pairpages):
        ids=PAGES['pages'][pg-1]['cases']
        add(f'C3-{sex}-{axis}',[3],f'{sex}：{jp}だけを変える比較',[pg]+([13] if axis=='flesh' else []),ids,poses=('measurement','T','seat'),summary=f'{jp}を独立入力として低/基準/高または0/.5/1の保存例で比較。他入力は台帳欄で固定する。女性比較対照の胸はS2.2uで、v09標準S2.8uと取り違えない。')
for sex,pg in [('M',16),('F',17)]:
    add(f'C3-{sex}-skeleton-representatives',[3],f'{sex}：ウェーブ/ストレート/ナチュラルは骨格入力の代表例',[pg],PAGES['pages'][pg-1]['cases'],poses=('measurement','T','seat'),summary='肩幅/胸郭幅/奥行/腰幅/胴脚配分/腕長などの明示数値を持つ3代表。',limit='3つだけの固定プリセットに限定しない。名称は入力例であり体型分類の採用規則でも全骨格入力の合格でもない。')
add('C3-muscle-fat-corners',[3],'筋肉と脂肪を同時に振った保存両端',[18],PAGES['pages'][17]['cases'],poses=('measurement','T','seat'),summary='男女の筋肉/脂肪両低・両高を別ケースとして照合。未保存の交互端などへ結果を拡張しない。')
add('C3-body-special-references',[3],'既存Leanと高脂肪を別のモデルで代用しない',[19],['M-lean','F-lean','F-flesh-high'],summary='不足していた個別正面/真横図を同じ保存原本から補完。原本を作り直さず参照を固定。',refs=[r2('supplement-figures.json','/figures/0')])
add('C3-breast-small-standard-large',[3],'標準の左右各1立方体と大小・中間、付け根・指定辺・背面',[20,21,22,23,24],['F-cube-small','F-cube-small-mid','F-standard','F-cube-large-mid','F-cube-large'],poses=('measurement','T','seat'),summary='一辺、方向、基準角を保存した真の立方体2個。中央奥の胸郭、ハの字、上下指定辺と内部面は実頂点/断面で照合。')
add('C3-breast-interpolation-finite',[3],'R1の小→標準→大補間の有限点',[20,21],['F-cube-small','F-cube-small-mid','F-standard','F-cube-large-mid','F-cube-large'],status='PASS_NUMERICAL_PROBES_ONLY',refs=[r1('bust-interpolation-audit.json')],summary='一辺と面角の2区間、402数値標本は保存した中間形状と対応。',limit='この2区間の有限サンプル。胸の全独立入力空間や別胸郭での成立を証明しない。固定プリセット化の規則でもない。')
for key,pg,ids in [('lean',25,['F-lean-cube-small','F-lean-cube-middle','F-lean-cube-large']),('thin',26,['F-thorax-low-cube-small','F-thorax-low-cube-middle','F-thorax-low-cube-large'])]:
    add(f'C3-{key}-saved-sizes',[3],f'{key}胸郭：明示した大小・中間の保存例',[pg],ids,poses=('measurement','T','seat'),summary='小/中/大の一辺・面角・基準角を入力台帳で区別。元の標準S2.8uがそのまま成立するとの意味にはしない。')
add('C3-thinlean-saved',[3],'薄い細身の明示比較入力',[27],['F-thinlean'],poses=('measurement','T','seat'),summary='薄い胸郭とLeanを重ねた保存ケース。ケースの胸入力をそのまま読む。胸郭を小さくした全域に標準胸を自動適合させない。')
for k,pg,title,desc in [
 ('opening',29,'同じ一辺・面角で開きだけ変える','S2.2u・面角71°・基準角a/q/dを固定し、開き6/8/10°だけを変更。'),
 ('face',30,'同じ一辺・開きで面方向だけ変える','S2.2u・開き8°・基準角a/q/dを固定し、面角60/71/80°だけを変更。'),
 ('size',31,'同じ開き・面角で一辺だけ変える','開き8°・面角71°・基準角a/q/dを固定し、S1.8/2.2/2.5/2.8uの保存例を比較。')]:
    add(f'C3-independent-{k}',[3],title,[pg],PAGES['pages'][pg-1]['cases'],poses=('measurement','T','seat'),refs=[r2('bust-independent-input-audit.json',f'/comparisons/{["opening","face","size"].index(k)}')],summary=desc+' 非胸要素不変と変更入力キーを独立照合。',limit='列挙した独立変数の有限比較。固定プリセットにせず、その他の一辺/方向/胸郭の任意組合せへ成立を一般化しない。')
add('C3-standard-anchor-domain',[3],'S2.8標準胸の基準角を置ける範囲',[28,6,7],['F-standard'],refs=[r2('bust-anchor-domains.json','/domains/0')],summary='標準S2.8/yaw8/pitch71固定時のa/q/d包含区間を計算。さらに中央開口・左右・姿勢交差を別検査する。',limit='包含域は必要な頂点条件の交差。そこに置けば全姿勢が合格という意味ではない。標準原本は変更しない。')
for key,pg,fail,cand,di in [('low',33,'/AGE-F-25-low-default-size-REJECTED.bbmodel','bust-low-s280-explicit-face87',3),('thin',34,'/thin-standard-size.bbmodel','bust-thin-s280-explicit-opening0p5',1),('lean',35,'/lean-standard-size.bbmodel',None,2)]:
    add(f'C3-{key}-standard-failure',[3],f'{key}：標準胸入力を保つと未成立',[28,pg,38] if key!='lean' else [28,35],reject_suffixes=[fail],status='FAIL_SAVED_DIAGNOSTIC',appearance='REJECTED_GEOMETRY',refs=[r2('bust-anchor-domains.json',f'/domains/{di}'),r2('bust-cases.json','/reused_failure_cases')],summary='S2.8u/開き8°/面角71°を裏で縮めない。'+('上下包含のq区間が空で、位置だけでは修復できない。' if key=='low' else '奥行包含のd区間が空で、位置だけでは修復できない。'),limit='当該胸郭・同じ一辺と方向に対する不成立。別方向や別一辺の全候補を不可能とする意味ではない。')
    if cand:
        add(f'C3-{key}-explicit-candidate',[3],f'{key}：一辺2.8uを保った別方向/基準角候補',[pg,38]+([36,39] if key=='thin' else []),[cand],poses=('measurement','T','seat'),refs=[r2('bust-anchor-domains.json','/candidate_domains')],summary='S2.8uを保持し、'+('面角87°を明示する低身長候補。' if key=='low' else '開き0.5°、基準角a=.05u/d=.02uを明示する薄胸候補。')+' 元入力の合格へ読み替えない。')
add('C3-prominence-versus-volume',[3],'R1大きめの一辺縮小と前出幅、S2.9比較候補を並べる',[32,37],['F-standard','F-cube-large','bust-s290-volume-comparison'],poses=('measurement','T','seat'),summary='標準S2.8u→R1大きめS2.6uと、一辺を増したS2.9u候補を横/斜め下/実断面で比較。',limit='出幅・立方体一辺・体積は別指標。R1大きめを意図する輪郭として採用するかは要判断。標準や旧大きめは変更しない。')
add('C3-oversize-failure',[3],'既存の過大入力診断を候補から除外して保持',[28,99],reject_suffixes=['/oversize-standard.bbmodel'],status='FAIL_SAVED_DIAGNOSTIC',appearance='REJECTED_GEOMETRY',refs=[r2('bust-cases.json','/reused_failure_cases')],summary='S3.1u/開き8°/面角71°の既存未成立例を失敗資料として保持。',limit='この不成立原本にはR2専用比較画像を追加していない。採用候補として提示せず、失敗台帳と原本から追跡する。')

# 4. Saved static poses and only affected derivatives.
for sex in 'MF':
    for body,pg in [('standard',40 if sex=='M' else 43),('lean',41 if sex=='M' else 44),('flesh-high',42 if sex=='M' else 45)]:
        pids=PAGES['pages'][pg-1]['cases']
        add(f'C4-{sex}-{body}-six',[4],f'{sex}/{body}：自然立ち・直立・前かがみ・胸張り・片足支持・身構え',[pg],pose_ids=pids,summary='6保存姿勢を前/横の同縮尺で比較。足裏/支持足・床、前向き視線、胸郭外の腕交差を原本監査で照合。',limit='静止6例の有限幾何・視覚支持。物理重心、動作、関節可動域、実接触の合格ではない。')
add('C4-standard-braced-before',[4],'女性標準身構え：追加2°前の交差診断',[46,53],reject_suffixes=['/diagnostics/postures/posture-F-standard-braced.bbmodel'],status='FAIL_SAVED_DIAGNOSTIC',appearance='REJECTED_GEOMETRY',refs=[r2('posture-r1-arm-comparison.json','/before/audit')],input_extra=[r2('posture-r1-arm-comparison.json','/after'),r2('posture-r1-arm-comparison.json','/declared_change')],summary='胸を保持した旧腕位置で胸郭外交差。原本保存時点の診断であり候補外。',limit='姿勢基礎入力はafter/parametersと共通。beforeはdeclared_changeの追加2°がまだ適用されていない原本。')
add('C4-standard-braced-after',[4],'女性標準身構え：両腕を肩支点から追加2°開く候補',[46,53],pose_ids=['posture-F-standard-braced'],refs=[r2('posture-r1-arm-comparison.json','/after/audit'),r2('posture-r1-arm-comparison.json','/declared_change')],summary='胸を変更せず左右の腕一式を剛体として追加2°移動した保存候補。前後を同じ図で並べる。',limit='女性標準・この身構えだけの明示候補。他体格全員への自動修正にしない。')
for cid,pg in [('bust-low-s280-explicit-face87',47),('bust-thin-s280-explicit-opening0p5',48),('bust-s290-volume-comparison',49)]:
    pids=[p['id'] for p in POSES if p.get('source_body_model')==CASE[cid][1]['models']['measurement']]
    assert len(pids)==6,(cid,pids)
    add(f'C4-{cid}-six',[4],f'{cid}：変更胸の同じ版で6姿勢を再検証',[pg],case_ids=[cid],pose_ids=pids,summary='測定直立で決めた胸入力と原本SHAを6派生へ対応づける。足裏Y=0、前向き視線、胸郭外の胸/腕交差を照合。')
for cid in ['bust-s220-face60','F-cube-small','bust-s180-fixed-direction','bust-s250-fixed-direction']:
    pids=[p['id'] for p in POSES if p.get('source_body_model')==CASE[cid][1]['models']['measurement'] and not p.get('inherited')]
    assert len(pids)==2,(cid,pids)
    add(f'C4-{cid}-affected-two',[4],f'{cid}：影響する前かがみ/身構えを再検証',[50,51],case_ids=[cid],pose_ids=pids,refs=[r2('posture-cases.json','/coverage')],summary='同じ標準胸郭の小さい箱4候補は、腕が近づく2姿勢だけを追加。入力と派生原本を同版で結ぶ。',limit='自然立ち/直立/胸張り/片足支持をこの2例で検証済みにしない。台帳coverageのnot_verified_posturesを保持。')
add('C4-thin-initial-placement',[3,4],'薄胸の初期a位置：包含だけ通っても腕交差で未成立',[36,39,52],reject_suffixes=['/bust-thin-initial-placement__measurement.bbmodel','/diagnostics/posture-bust-thin-s280-explicit-opening0p5-forward.bbmodel','/diagnostics/posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel'],status='FAIL_STATIC_POSE_COMBINATION',appearance='REJECTED_GEOMETRY',refs=[r2('bust-thin-initial-placement.json'),r2('posture-cases.json','/diagnostic_poses')],summary='初期a=.282561544299uは測定直立の胸包含を通るが前かがみ/身構えで胸郭外の腕交差。3原本を候補群から除外。',limit='包含検査のPASSを姿勢合格へ読み替えない。a=.05u候補はC3-thin-explicit-candidateとC4の6姿勢行で別判定。')
add('C4-thinlean-inherited-two',[4],'既存薄い細身の前かがみ/身構え2原本を継承',[46],pose_ids=['posture-F-thinlean-v09-recheck-forward','posture-F-thinlean-v09-recheck-braced'],refs=[r1('posture-focus-figure.json')],summary='R1の38姿勢に含まれる追加2再検証を保存し、実際に描画した同原本を追跡。',limit='この薄い細身の2例だけ。全6姿勢や新しい薄胸候補の代わりに使わない。')

# 5. Measurement and downstream contracts.
add('C5-standing-landmarks',[5],'床/原点/全高/肩高/目線/腰高/設計股下を原本から読む',[83,86],['M-standard','F-standard'],refs=[r2('measurements-combined.json','/values/0'),r2('measurements-combined.json','/values/3')],summary='1 block=1m=16u、床Y=0、左右X=0、前方-Z。目線は空顔8×8の上から3.5/8行、股下は腰箱下面の設計基準。')
add('C5-hand-points',[5],'左右手首/掌中心/掌の前面の静的接点',[85,86],['M-standard','F-standard'],refs=[r1('measurement-figure-audit.json'),r2('measurements-combined.json','/values/0'),r2('measurements-combined.json','/values/3')],summary='保存した箱・支点・回転から座標を算出。服と道具へ渡す静的位置合わせの値。',limit='握り、指可動、持替え、接触/圧力/重心の検証は01-02以降。今回進めない。')
add('C5-static-seat',[5],'静的座高は太もも下面から頭頂まで測定済み',[81,84,86],['M-standard','F-standard','M-flesh-high','F-flesh-high','age-M-6-low-lean','age-F-16-low-lean','age-M-70-high-mass-skeleton-end','age-F-70-high-mass'],poses=('seat',),refs=[r1('seat-figure-landmarks.json'),r2('measurements-combined.json')],summary='保存座位を基準として106値あり。男女標準16.7/16.0u。乳児6例は座位未定義のN/Aとして区別。',limit='実際の椅子座面・圧迫・接触・座位重心とは別。座高未設定という旧文言を現在のデータに合わせて読み替える。')
add('C5-all-112-measurements',[5],'112入力の完全精度測定とPDF表示行を対応',[93,94,95,96,97,98],status='PASS_REGISTERED_NUMERIC_TABLES',refs=[r2('measurements-combined.json'),r2('pdf-visual-068-100.json','/measurement_table_summary'),r2('combined-audit.json')],model_sets=[{'selection_ja':'全112ケースの測定原本および存在する座位。全原本をこの表へ再複製しない。','case_count':112,'static_seat_values':106,'infant_seat_NA':6,**r2('cases-combined.json','/cases'),'model_fields':['models/measurement','models/seat','model_files']}],input_extra=[r2('cases-combined.json','/cases'),ref(f'{DATA}/input-parameters-combined.csv'),r2('bust-cases.json','/cases')],appearance='NOT_APPLICABLE',summary='全112 ID・672寸法セルとJSONの4桁表示が一致。完全精度・手座標・元原本SHAは測定台帳、部位9,720行は圧縮CSV。',limit='PDFの丸め値は実装入力へ転記しない。112ケースを全組合せ検証数と扱わない。')
add('C5-phase01-handoff',[5,7],'Phase 01の静的座高の現状と後工程の境界',[86,100],['M-standard','F-standard'],poses=('seat',),status='PASS_DOCUMENTED_CONTRACT',refs=[ref('docs/experience-design/phase-01-person.md'),ref(f'{R2}/measurement-contract.md'),r2('measurements-combined.json')],appearance='NOT_APPLICABLE',summary='R1測定済み座高を保持しR2追加20ケースも同基準で測定。服・家具・道具へ静的値を渡し、動作/実接触は別工程。')

# 6. UV, references and required application gate.
add('C6-UV-all-registered',[6],'空顔8×8、整数UV、余白・密度・はみ出し・重なりを全原本照合',[87,88,89,90,91,92],status='PASS_SAVED_UV_ONLY',refs=[r2('uv-audit-combined.json'),r2('combined-audit.json')],model_sets=[{'selection_ja':'候補/静止334＋UV診断8＝342。失敗9は別配列でUVだけ検査。',**r2('model-manifest.json','/models'),'count':342},{'selection_ja':'未成立9原本。UV合格でも形状合格にはしない。',**r2('model-manifest.json','/rejected_models'),'count':9}],input_extra=[r2('model-manifest.json','/models'),r2('model-manifest.json','/rejected_models')],summary='候補等58,320面＋不成立1,566面。面UV/内蔵画像/空顔/最小1px余白を保存原本から読み直す。全身64×64固定なし。',limit='JSON/画像検査だけのPASS。実アプリの開閉/再保存/再読込、形・回転・UV表示の証拠ではない。')
uvpaths=[m['path'] for m in MAN['models'] if m['category']=='uv_diagnostic']
add('C6-UV-diagnostic-originals',[6],'チェック柄/1px線の編集原本8点を参照',[87,88,89,90],paths=uvpaths,status='PASS_SAVED_UV_ONLY',refs=[r1('uv-diagnostics.json'),r1('uv-visual-review.json')],summary='元形状と面UVは変更せず診断用内蔵画像を保存。肌/顔立ち/髪/服は作らない。',limit='診断画像を肌などの完成表現に読み替えない。内包面は表示だけを切り替える。')
add('C6-current-bust-UV',[6],'新しい胸6ケースの現行UVを実際の面で比較',[91],PAGES['pages'][90]['cases'],poses=('measurement','T','seat'),status='PASS_SAVED_UV_ONLY',refs=[r2('supplement-figures.json','/figures/2'),r2('uv-audit-combined.json')],summary='同じ一辺/方向/基準角の現原本から1px診断表示を作成。別の旧原本のUV図を代用しない。')
add('C6-reference-retention',[6,7],'R1残存270原本と登録参照を一括で照合',[2,92,100],status='PASS_FILE_REFERENCE_AUDIT',refs=[r2('inherited-model-audit.json'),r2('inherited-reference-audit.json'),r2('inherited-figure-audit.json')],model_sets=[{'selection_ja':'R1の270原本。体格41/年齢51/静止38/UV診断を台帳の役割で追跡。','count':270,**r2('inherited-model-audit.json','/models')}],input_extra=[r1('cases.json'),r1('postures.json')],appearance='NOT_APPLICABLE',summary='270原本不変、8,027ハッシュ参照・履歴を含む346固有モデル、259レンダー・315図を読み直し。数に入っていることを未表現組合せの合格理由にしない。')
add('C6-application-roundtrip',[6],'新規76＋標準/主要境界20＝96原本の実アプリ必須確認',[92,99,100],status='NOT_RUN_REQUIRED_APPLICATION',refs=[r2('application-checklist.json'),r2('application-environment.json')],model_sets=[{'selection_ja':'新規候補/姿勢/失敗原本と男女標準・主要境界/UV代表を列挙した必須96。','count':96,**r2('application-checklist.json','/models')}],input_extra=[r2('model-manifest.json')],appearance='NOT_APPLICABLE',summary='96対象を特定済み。開く→別名保存→再読込、形・回転・UV・内蔵画像の実アプリ確認は全件未実施。',limit='ブラウザ接続エラーとBlockbench WebGL起動エラーを記録。JSON成功・別レンダー・PDFを実アプリ合格にしない。完成ゲートは未通過。')

# 7. Evidence, delivery, PDF proof, and conditionally verified fixed content.
add('C7-image-model-page-map',[7],'実比較画像と原本SHA・PDF100頁の同版対応',[1,2,99,100],status='PASS_ARTIFACT_CORRESPONDENCE',refs=[r2('page-map.json'),r2('pdf-proof.json'),r2('age-figures.json'),r2('bust-figures.json'),r2('posture-figures.json'),r2('supplement-figures.json')],model_sets=[{'selection_ja':'全候補台帳。図はpage-mapの298配置と個別図台帳の実原本SHAを使う。',**r2('model-manifest.json','/models'),'count':342}],input_extra=[r2('cases-combined.json'),r2('postures-combined.json'),r2('bust-cases.json','/cases')],appearance='NOT_APPLICABLE',summary='この対応表から各条件の入力・原本ID・図・PDF頁・判定へ移れる。モデル更新に伴う図は現原本のSHAで照合。',limit='参照整合は正式採用でも実アプリ再現合格でもない。固定保存点の再取得は別行。')
add('C7-pdf-all-pages-proof',[7],'日本語PDF100頁を全頁目視し、画像と表を検版',[1,2,93,94,95,96,97,98,100],status='PASS_PDF_VISUAL_PROOF',refs=[r2('pdf-proof.json'),r2('pdf-visual-001-034.json'),r2('pdf-visual-035-067.json'),r2('pdf-visual-068-100.json')],appearance='NOT_APPLICABLE',summary='分担3記録が1〜100頁を欠番なく覆い、実見PNG SHAと現PDFに一致。図298配置と測定112行672セルを照合。',limit='PDF検版の合格だけを最終完成にしない。実アプリ96件が必須残件。')
add('C7-packages-and-register',[7],'候補/UV原本と不成立原本を分け、再現台帳と配布原本を結ぶ',[100],status='PASS_PACKAGE_READBACK',refs=[r2('package-audit.json'),r2('package-candidate-manifest.json'),r2('package-rejected-manifest.json'),ref(f'{R2}/package-README.md'),ref(f'{R2}/models/README.md')],model_sets=[{'selection_ja':'候補/UV342をeditable-models.zip、不成立9をrejected-diagnostics.zipへ別梱包。','candidate_count':342,'rejected_count':9,**r2('model-manifest.json')}],input_extra=[ref(f'{DATA}/input-parameters-combined.csv')],appearance='NOT_APPLICABLE',summary='同原本のハッシュをZIP読戻しで照合。失敗例を候補のZIPへ混在させず、仕様・入力・測定の台帳と結ぶ。',limit='梱包済み原本の全件実アプリ再現済みという意味ではない。')
add('C7-common-documents',[7],'索引・採否・Phase 01・ルートREADMEの参照入口を揃える',[1,2,99,100],status='PASS_LOCAL_DOCUMENT_TARGETS',refs=[ref(f'{R2}/README.md'),ref(f'{R2}/models/README.md'),ref(f'{R2}/decision-register.md'),ref(f'{R2}/design.md'),ref('docs/experience-design/phase-01-person.md'),ref(f'{BASE}/README.md'),ref('README.md')],appearance='NOT_APPLICABLE',summary='ローカルの参照先と同じR2台帳への入口を確認。確認済み/要判断/未成立/実アプリ未実施を分離。',limit='同じ固定GitHubコミットからの取得が完了するまでは公開保存点の同版一致と断言しない。')
_retrieval_path=f'{DATA}/fixed-retrieval.json'
_retrieval_record=None
_retrieval_read_error=None
if (ROOT/_retrieval_path).is_file():
    try:
        _retrieval_record=load(_retrieval_path)
    except (OSError,ValueError,TypeError) as exc:
        _retrieval_read_error=type(exc).__name__
FIXED_RETRIEVAL=fixed_retrieval_gate(_retrieval_record,digest(f'{R2}/review.pdf'),f'{R2}/review.pdf')
if _retrieval_read_error:FIXED_RETRIEVAL['record_read_error']=_retrieval_read_error
if FIXED_RETRIEVAL['pass']:
    add('C7-fixed-commit-retrieval',[7],'固定コミットの画像/PDF/編集原本を再取得して内容を照合',[100],
        status='PASS_FIXED_CONTENT_RETRIEVAL',
        refs=[r2('fixed-retrieval.json','/fixed_commit'),r2('fixed-retrieval.json','/summary'),
              r2('fixed-retrieval.json','/files'),r2('fixed-retrieval.json',f"/files/{FIXED_RETRIEVAL['pdf_file_record_index']}"),
              r2('fixed-retrieval.json','/pdf/pages'),r2('fixed-retrieval.json','/scope_limits'),ref(f'{R2}/publication-audit.md')],
        appearance='NOT_APPLICABLE',
        summary=f"固定コミット {FIXED_RETRIEVAL['fixed_commit']} の記録対象{FIXED_RETRIEVAL['verified_file_count']}ファイルに限定して一致。再取得PDFのSHAは現review.pdfと一致し、100頁のRGBと寸法も一致。",
        limit='取得済みの固定コミットとfiles/scope_limitsに列挙した範囲だけの判定。後から作成したfixed-retrieval.json、今回更新するcriteria、後続コミット自身を再取得済みとはしない。ブラウザの表示動作や実アプリ96件の再保存確認は証明しない。')
    rows[-1]['numeric_result']['fixed_content_scope']={**FIXED_RETRIEVAL,
        'record_ref':r2('fixed-retrieval.json'),'local_record_sha256':digest(_retrieval_path),
        'local_record_hash_purpose_ja':'今回参照した証拠ファイルの同定。証拠ファイル自身が固定コミットから再取得されたという意味ではない。'}
else:
    _pending_refs=[ref(f'{R2}/publication-audit.md')]
    if (ROOT/_retrieval_path).is_file():_pending_refs.append(ref(_retrieval_path))
    add('C7-fixed-commit-retrieval',[7],'GitHub固定リンクの画像/PDF/編集原本を再取得',[100],
        status='PENDING_FIXED_COMMIT_RETRIEVAL',refs=_pending_refs,appearance='NOT_APPLICABLE',
        summary='現review.pdfと一致する有効な固定取得記録が未確認のため未完了。判定理由: '+FIXED_RETRIEVAL['reason'],
        limit='ブランチURLだけを固定リンクとして扱わない。PASS_FIXED_RETRIEVAL、正確な固定コミット、全100頁RGB一致、検証PDF SHAと現review.pdfの一致を満たす記録が揃うまでPENDINGを保つ。')
    rows[-1]['numeric_result']['fixed_content_gate']=FIXED_RETRIEVAL

# Integrity validation of every explicit target, JSON Pointer, model and figure hash.
all_errors=[]
for p in PATHS:
    if not (ROOT/p).is_file():all_errors.append({'kind':'missing_target','path':p})
for p,ptr in POINTERS:
    try:locate(ptr,load(p))
    except Exception as e:all_errors.append({'kind':'invalid_json_pointer','path':p,'pointer':ptr,'error':str(e)})
checked_model=set();checked_fig=set()
for row in rows:
    for x in row['model_refs']:
        if x['path'] not in checked_model:
            if digest(x['path'])!=x['sha256']:all_errors.append({'kind':'model_sha_mismatch','path':x['path']})
            checked_model.add(x['path'])
    for f in row['figure_refs']:
        if f['path'] not in checked_fig:
            if digest(f['path'])!=f['sha256']:all_errors.append({'kind':'figure_sha_mismatch','path':f['path']})
            checked_fig.add(f['path'])
    for p in row['pdf_pages']:
        if not (1<=p<=100):all_errors.append({'kind':'invalid_page','row':row['evidence_id'],'page':p})
    for item in row['model_refs']+row['figure_refs']:
        if (ROOT/DATA/item['relative_path']).resolve()!=(ROOT/item['path']).resolve():all_errors.append({'kind':'bad_relative_link','path':item['path']})
assert not all_errors,all_errors
assert len({x['evidence_id'] for x in rows})==len(rows)
assert {cid for row in rows for cid in row['case_ids']}==set(CASE), 'case criterion coverage'
assert {pid for row in rows for pid in row['pose_ids']}==set(POSE), 'pose criterion coverage'
assert {m['path'] for row in rows for m in row['model_refs'] if m['category']=='rejected_diagnostic'}=={m['path'] for m in MAN['rejected_models']}, 'diagnostic criterion coverage'
assert checked_fig=={f['path'] for f in PAGES['figures']}, 'PDF figure criterion coverage'
assert APPS['required_original_count']==96 and all(x['status']=='PENDING_REQUIRED' and not x['open'] and not x['save_as'] and not x['reopen'] for x in APPS['models'])
proof=load(f'{DATA}/pdf-proof.json')
assert proof['all_pages_visually_reviewed'] and proof['pdf_sha256']==digest(f'{R2}/review.pdf')
criteria_names={1:'標準素体',2:'年齢と身長',3:'体格と胸',4:'静止姿勢',5:'測定と引き渡し',6:'UVと編集再現',7:'最終レビュー一式'}
criteria=[]
for n,name in criteria_names.items():
    selected=[x for x in rows if n in x['criteria']]
    criteria.append({'criterion':n,'title_ja':name,'evidence_ids':[x['evidence_id'] for x in selected],'evidence_row_count':len(selected),
       'numeric_status_counts':dict(Counter(x['numeric_result']['status'] for x in selected)),
       'application_gate':'PENDING_REQUIRED','appearance_gate':'REVIEW_REQUIRED','formal_adoption':False,'completion_gate':False,
       'remaining_ja':('必須実アプリ96件は全未実施。保存候補の外観採否は要判断。固定内容の取得確認はC7記録のコミット/対象範囲だけであり、後続追記資料の自己検証ではない。' if FIXED_RETRIEVAL['pass'] else '必須実アプリ96件は全未実施。保存候補の外観採否と固定保存点の再取得を別に判断/実施する。')})
registry_paths=[f'{DATA}/model-manifest.json',f'{DATA}/cases-combined.json',f'{DATA}/postures-combined.json',f'{DATA}/page-map.json',f'{DATA}/combined-audit.json',f'{DATA}/application-checklist.json',f'{DATA}/measurements-combined.json',f'{DATA}/input-parameters-combined.csv',f'{DATA}/pdf-proof.json']
out={'schema':'liferp.criteria-evidence.v1','edition':'P01-01-FINAL-REVIEW-R2','unit':'1 block = 1 m = 16 u','source_R1_commit':'8e5c1b186dcb0016f8de5a17e5c9f615a20c761d','source_branch':'work/bust-deformation-v05',
 'path_convention':{'path':'repository-root relative','relative_path':'relative to this data directory','json_pointer':'RFC 6901; empty means entire JSON','pdf_pages':'1-based, current 100-page PDF'},
 'pdf':{**ref(f'{R2}/review.pdf'),'sha256':digest(f'{R2}/review.pdf'),'page_count':100,'all_pages_visually_reviewed':True},
 'source_ledgers':[dict(ref(p),sha256=digest(p)) for p in registry_paths],
 'interpretation_ja':['この表は完成条件と必要証拠の対応であり、既存の全件原本台帳を複製しない。','空の部位入力は指定された保存基体へ追加差分を加えない意味で、標準体格0を意味しない。新胸6ケースはbust-cases.jsonのsource_bodyとsources（保存原本とSHA）に胸inputsを組み合わせる。実際の基準形状・胸の一辺/方向/基準角はその組で読む。','保存した代表例のPASSは、任意の年齢/身長/骨格/筋肉/脂肪/下腹/胸の全組合せPASSではない。','数値合格、外観の正式採否、実アプリの開く→別名保存→再読込を別判定にする。','診断原本が有効なUVを持っていても形状の未成立は解除しない。','ウェーブ/ストレート/ナチュラル、胸の大小は入力例。固定プリセットへの制限ではない。'],
 'counts':{k:AUDIT[k] for k in ['inherited_case_count','new_case_count','measurement_case_count','inherited_pose_count','new_pose_count','static_pose_count','candidate_and_uv_model_count','rejected_diagnostic_model_count']},
 'criteria':criteria,'evidence_row_count':len(rows),'rows':rows,
 'application_gate':{'status':'PENDING_REQUIRED','required':96,'new':76,'existing_representatives':20,'open_completed':0,'save_as_completed':0,'reopen_completed':0,'passed':0},
 'fixed_commit_retrieval':FIXED_RETRIEVAL['status'] if FIXED_RETRIEVAL['pass'] else 'PENDING_FOLLOWUP',
 'fixed_retrieval_evaluation':FIXED_RETRIEVAL,'all_input_combinations_verified':False,'formal_adoption':False,'complete_final_review_gate':False,
 'validation':{'pass':True,'target_paths_checked':len(PATHS),'json_pointers_checked':len(POINTERS),'distinct_explicit_model_hashes_checked':len(checked_model),'distinct_figure_hashes_checked':len(checked_fig),'all_relative_paths_resolve':True,'all_pdf_pages_in_range':True,'all_required_application_rows_pending':True,'all_112_case_ids_represented':True,'all_64_pose_ids_represented':True,'all_9_rejected_originals_separately_referenced':True,'all_pdf_figure_paths_represented':True,'errors':all_errors}}
jsonpath=ROOT/DATA/'criteria-evidence.json';jsonpath.write_text(json.dumps(out,ensure_ascii=False,indent=1,separators=(',',':'))+'\n')
headers=['evidence_id','criteria','requirement_ja','case_ids','pose_ids','model_ids','model_paths','model_set_references','input_references','figure_paths','pdf_pages','numeric_status','numeric_evidence_references','appearance_status','application_status','selected_required_application_count','scope_ja','limitations_ja','complete_requirement_gate']
def compact_ref(x):return x['relative_path']+(('#'+x['json_pointer']) if 'json_pointer' in x else '')
with (ROOT/DATA/'criteria-evidence.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=headers);w.writeheader()
    for x in rows:
        w.writerow({'evidence_id':x['evidence_id'],'criteria':';'.join(map(str,x['criteria'])),'requirement_ja':x['requirement_ja'],'case_ids':';'.join(x['case_ids']),'pose_ids':';'.join(x['pose_ids']),
          'model_ids':';'.join(m['model_id'] for m in x['model_refs']),'model_paths':';'.join(m['relative_path'] for m in x['model_refs']),
          'model_set_references':';'.join(compact_ref(m) for m in x['model_set_refs']),'input_references':';'.join(compact_ref(m) for m in x['input_refs']),
          'figure_paths':';'.join(dict.fromkeys(m['relative_path'] for m in x['figure_refs'])),'pdf_pages':';'.join(map(str,x['pdf_pages'])),
          'numeric_status':x['numeric_result']['status'],'numeric_evidence_references':';'.join(compact_ref(m) for m in x['numeric_result']['evidence_refs']),
          'appearance_status':x['appearance_result']['status_ja'],'application_status':x['application_state']['status'],'selected_required_application_count':x['application_state']['required_selected_model_count'],
          'scope_ja':x['scope_ja'],'limitations_ja':x['limitation_ja'],'complete_requirement_gate':'false'})
print(json.dumps({'rows':len(rows),'criteria_counts':{x['criterion']:x['evidence_row_count'] for x in criteria},'validation':out['validation'],'pdf_sha256':out['pdf']['sha256'],'bytes_json':jsonpath.stat().st_size},ensure_ascii=False))
