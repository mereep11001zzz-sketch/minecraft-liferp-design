"""Page plan and render jobs linked to immutable saved model files."""
from pathlib import Path
import json, math, os
from final_geometry import ROOT,REPO,load,save,sha

CASES={c['id']:c for c in load(ROOT/'data/cases.json')['cases']}
METRICS={c['id']:c for c in load(ROOT/'data/measurements.json')['values']}
POSTURES={p['id']:p for p in load(ROOT/'data/postures.json')['poses']}
PAGES=[];JOBS={}
VIEWS={'front':'正面','side':'真横','back':'背面','oblique':'斜め','under':'斜め下','top':'上から','supine-side':'仰臥・側面'}
TORSO=['neck','chest','abdomen','pelvis','breast_R','breast_L']

def file_for(cid,pose='measurement'):
 if cid in CASES:return (ROOT/CASES[cid]['models'][pose]).resolve()
 if cid in POSTURES:return REPO/POSTURES[cid]['model_path']
 sex=cid[0];version='v16' if sex=='M' else 'v17';old='open' if pose=='T' else 'relaxed_down'
 if cid.endswith('-before'):return ROOT.parent/f'roughs/b-m2-b-f2/{version}/models/LifeRP_B-{sex}2_{old}_plain_{version}.bbmodel'
 if cid=='F-braced-before':return ROOT/'diagnostics/postures/posture-F-standard-braced-before-REJECTED.bbmodel'
 raise KeyError(cid)

def tile(cid,view='front',pose='measurement',crop=False,label=None,config=None):
 path=file_for(cid,pose);name=cid+'--'+pose+('--torso' if crop else '')
 spec={'name':view,'center':[0,16,0],'span':34.,'width':600,'height':900}
 if pose=='T':spec.update(width=1100,height=900)
 if crop:spec.update(center=[0,18.7,-.3],span=10.8,width=720,height=720,selected_names=TORSO)
 if config:spec.update(config)
 # The same model may have an infant, age, and whole-age comparison camera.
 tag=str(round(spec['span'],2)).replace('.','p')+'x'+str(spec['width'])+'x'+str(spec['height'])
 name+='--'+tag
 job=JOBS.setdefault(name,{'id':name,'model_path':str(path.relative_to(REPO)),'views':[],'variant':'plain'})
 if not any(v['name']==view for v in job['views']):job['views'].append(spec)
 caption=label or (CASES[cid].get('label') or CASES[cid].get('label_ja') or cid if cid in CASES else cid)
 m=METRICS.get(cid)
 detail=((('体長（軸長）' if m.get('age_years',25)<3 else '全高')+f" {m['height_or_length_m']:.4f}m") if m else '')
 if crop and m:detail=f"出幅 {m.get('bust_forward_projection_u',0):.4f}u"
 return {'case_id':cid,'label':caption,'view_ja':VIEWS.get(view,view),'detail':detail,
         'image':'renders/'+name+'__'+view+'.png','model':str(path.relative_to(REPO)),'pose':pose}

def page(kind,title,subtitle='',**kw):
 obj={'page':len(PAGES)+1,'kind':kind,'title':title,'subtitle':subtitle,**kw};PAGES.append(obj);return obj
def grid(title,subtitle,tiles,cols=3,**kw):return page('grid',title,subtitle,tiles=tiles,cols=cols,**kw)
def figure(title,subtitle,path,notes='',**kw):return page('figure',title,subtitle,image=path,notes=notes,**kw)

def main():
 page('cover','01-01 素体と体格差 / 最終設計レビュー','P01-01-FINAL-REVIEW-R1  /  2026-12-13 JST',criteria=[1,2,3,4,5,6,7])
 page('verdict','7項目の判定と、今回判断すること','数値・原本の合格と、見た目の採否を区別する。01-01全体の正式採用は保留。',criteria=[1,2,3,4,5,6,7])
 for sx,jp in [('M','男性'),('F','女性')]:
  for pose,pname in [('measurement','測定直立'),('T','Tポーズ')]:
   tiles=[]
   for ident,label in [(sx+'-before','保存原本 '+('B-M2 v16' if sx=='M' else 'B-F2 v17')),(sx+'-standard','最終レビュー定義')]:
    for v in ['front','side','back','oblique']:tiles.append(tile(ident,v,pose,label=label))
   grid(f'標準{jp} / {pname}の四方向',
        '上段：保存原本。下段：今回の定義。男性は同一原本参照、女性はv09の胸2箱だけを統合。',tiles,cols=4,criteria=[1],
        notes='同じカメラ・光・縮尺。顔・手指・胸郭・胴・腰・脚の形を保持。T姿勢の幅を収めるため、この頁内で共通の横長画角。' if pose=='T' else '同じカメラ・光・縮尺。男性27要素、女性は胸2要素以外の27要素を保存原本と照合。')
 for sx,jp in [('M','男性'),('F','女性')]:
  std=sx+'-standard' if sx=='M' else 'F-control-standard'
  ids=[sx+'-muscle-low',std,sx+'-muscle-high']
  grid(f'{jp} / 筋肉だけを変える','身長・姿勢・体脂肪・下腹・骨格入力を固定。女性は胸の一辺2.20uを全3体に明示固定。',
       [tile(cid,v,label=lab) for cid,lab in zip(ids,['筋肉 -1','筋肉 0','筋肉 +1']) for v in ['front','side']],cols=6,criteria=[3],notes='胸郭幅・腕・太ももの変化を読む。筋肉値は造形入力であり、筋力や生理学的筋肉率ではない。')
 for sx,jp in [('M','男性'),('F','女性')]:
  std=sx+'-standard' if sx=='M' else 'F-control-standard';hi=sx+'-flesh-high' if sx=='M' else 'F-control-flesh-high'
  ids=[sx+'-flesh-low',std,hi]
  grid(f'{jp} / 体脂肪だけを変える','筋肉・骨格・身長・下腹を固定。腹・腰・太ももの分布を同じ測定直立で比較。',
       [tile(cid,v,label=lab) for cid,lab in zip(ids,['脂肪 -1','脂肪 0','脂肪 +1']) for v in ['front','side']],cols=6,criteria=[3],notes='女性の胸は3体すべてS2.20u。体脂肪の入力で胸を大きくする処理は行わない。背面分布は次の比較へ。')
 grid('背面 / 体脂肪の分布','上段は男性、下段は女性。体脂肪 -1 / 0 / +1。肩と腕の位置も保存した体格定義に従う。',
      [tile(cid,'back',label=lab) for cid,lab in [('M-flesh-low','男性 -1'),('M-standard','男性 0'),('M-flesh-high','男性 +1'),('F-flesh-low','女性 -1'),('F-control-standard','女性 0'),('F-control-flesh-high','女性 +1')]],cols=3,criteria=[3])
 for sx,jp in [('M','男性'),('F','女性')]:
  ids=[sx+'-standard' if sx=='M' else 'F-control-standard',sx+'-belly-0p5',sx+'-belly-1p0']
  grid(f'{jp} / 下腹を独立して出す','体脂肪・筋肉・骨格・身長を固定。下腹0 / 0.5 / 1.0。',
       [tile(cid,v,label=lab) for cid,lab in zip(ids,['下腹 0','下腹 0.5','下腹 1.0']) for v in ['front','side']],cols=6,criteria=[3],notes='胴の前面だけ最大1.40u、腰の前面だけ最大0.35u前進。幅・背面・脚は変えず、追加箱は使わない。')
 for sx,jp in [('M','男性'),('F','女性')]:
  ids=['R5-'+sx+'-'+k for k in ['wave','straight','natural']]
  grid(f'{jp} / 骨格3代表','ウェーブ・ストレート・ナチュラルは個別骨格入力を使う見本。身長・筋肉・脂肪・下腹は同じ。',
       [tile(cid,v,label=lab) for cid,lab in zip(ids,['ウェーブ代表','ストレート代表','ナチュラル代表']) for v in ['front','side']],cols=6,criteria=[3],notes='女性は胸の局所寸法S2.20uと面角71°を固定。肩・胸郭・骨盤・胴脚配分・腕長の入力は相互に別。')
 grid('筋肉と体脂肪 / 組合せの両端','上段は男性、下段は女性。各段は左2図が筋肉 -1・脂肪 -1、右2図が +1・+1（正面／真横）。',
      [tile(cid,v) for cid in ['M-mass-ll','M-mass-hh','F-mass-ll','F-mass-hh'] for v in ['front','side']],cols=4,criteria=[3],notes='同じ性別内は全高・姿勢が同じ。女性はS2.20u固定。これらの有限代表の合格を全入力の無条件合格へ広げない。')
 for title,ids in [('小さめから標準',['F-cube-small','F-cube-small-mid','F-standard']),('標準から大きめ',['F-standard','F-cube-large-mid','F-cube-large'])]:
  grid('胸 / '+title,'左右各1立方体。一辺S、基準角A、面角を明示。胸郭・胴・全高は同じ。',
       [tile(cid,v,crop=True) for cid in ids for v in ['front','side']],cols=3,criteria=[3],notes='サイズは胸郭前面からの出幅で読む。標準より大きい出幅でも、一辺Sが大きくなるとは限らない。')
 grid('胸 / 斜め下と背面','小さめ・標準・大きめ。上下の指定辺と付け根を胸郭内に納め、背面へ出さない。',
      # The under view projects the lower pelvis beyond a 10.8u square. Keep
      # every size and both views at 12u; other torso pages retain 10.8u.
      [tile(cid,v,crop=True,config={'span':12.0}) for cid in ['F-cube-small','F-standard','F-cube-large'] for v in ['under','back']],cols=3,criteria=[3],notes='埋まった面は透視せず、不透明な外観として描く。次の断面図で内部と包含を確認する。')
 figure('胸 / 真横の実断面と指定辺','同じX平面で切った実形状。塗りで隙間を埋めず、保存8頂点・実辺から構成。','figures/bust-sections.png',criteria=[3],notes='上側A-B・下側Q辺・down面の全頂点包含を独立検査。断面が存在しない箇所はN/Aと明示する。')
 figure('胸 / ハの字と中央奥の胸郭','左右の箱は回転して開く。中央の外部空間から胸郭へ到達する。','figures/bust-horizontal.png',criteria=[3],notes='同じY=20.00u。別々に平行移動しただけの間隔ではなく、±8°の向きを持つ。中央視線の判定は保存原本から行う。')
 for source,label in [('F-lean','細身'),('F-thorax-low','薄い胸郭')]:
  ids=[source+'-cube-'+k for k in ['small','middle','large']]
  labels=[]
  for cid,lab in zip(ids,['小さめ','中間','大きめ']):
   v=CASES[cid]['parameters']['chest_cube'];labels.append(f"{lab} S{v['edge_u']:.2f}u / {v['pitch_deg']:g}°")
  grid('胸 / '+label+'の大小','一辺と面角を各候補に明示。胸郭を太らせず、同じ体格のまま大小を比較。',
       [tile(cid,v,crop=True,label=lab) for cid,lab in zip(ids,labels) for v in ['front','side']],cols=3,criteria=[3],notes='標準の2.80uを薄い胸郭へそのまま適用する組合せは背面条件を外れる。別の一辺を使った比較を自動補正として隠さない。')
 grid('胸 / 開きと薄い細身','開き6°・8°・10°の独立入力と、薄い細身のS1.80u。',
      [tile(cid,v,crop=True) for cid,v in [('F-cube-opening-6','front'),('F-control-standard','front'),('F-cube-opening-10','front'),('F-thinlean','front'),('F-thinlean','side'),('F-thinlean','back')]],cols=3,criteria=[3])
 page('bust_limits','胸の入力・補間と成立範囲','成立しない入力はモデルの中で丸めず、理由を返す。標準形の確認済みと全体採用は別。',criteria=[3])
 keys=['natural','upright','forward','imposing','weight_shift','braced']
 labs=['自然立ち','直立','前かがみ','胸張り','片足支持','身構え']
 for sx,jp in [('M','男性'),('F','女性')]:
  for body,bodyja in [('standard','標準'),('lean','細身'),('flesh-high','高脂肪')]:
   tiles=[]
   for k,lab in zip(keys,labs):
    cid='posture-'+sx+'-'+body+'-'+k
    for v in ['front','side']:tiles.append(tile(cid,v,label=lab))
   grid(f'静止6姿勢 / {jp}・{bodyja}','各姿勢を正面と真横で照合。視線は前、支持足の底面は床Y=0。',tiles,cols=6,criteria=[4],notes='静止外観・床・胸と上腕の有限配置を確認。部位質量による物理重心、動作中の接触・可動域の合格は含まない。')
 page('pose_focus','前かがみ・身構え / 旧交差の再検証','標準女性の身構えだけ、胸を保って腕の外開きを追加2°。薄い細身2姿勢は腕の修正なしで合格。',criteria=[4])
 for sx,jp in [('M','男性'),('F','女性')]:
  ids=[]
  for age in [.5,3,6,10,13,16,25,70]:
   tag=str(age).replace('.','p');cid=f'AGE-{sx}-{tag}-'+('reference' if sx=='F' and age in [16,25,70] else 'center');ids.append((cid,f'{age:g}歳'))
  grid('年齢代表 / '+jp,'全体を同じ縮尺で並べる。頭・胴・手足の比率は年齢の部位別制御点から補間。',
       [tile(cid,'front',label=lab) for cid,lab in ids],cols=4,criteria=[2],notes='乳児は軸長を測る治具配置で、自立姿勢を意味しない。高齢者を年齢だけで猫背にする処理はない。')
 for age in [.5,3,6,10,13,16,25,70]:
  tag=str(age).replace('.','p');ids=[f'AGE-{sx}-{tag}-{h}' for sx in ['M','F'] for h in ['low','center','high']]
  span=math.ceil(max(METRICS[i]['height_or_length_u'] for i in ids)+2)
  cfg={'span':span,'center':[0,span/2-1,0],'width':600,'height':900}
  tiles=[]
  for cid,lab in zip(ids,['男性・低め','男性・基準','男性・高め','女性・低め','女性・基準','女性・高め']):
   if age==.5:tiles.append(tile(cid,'supine-side','supine',label=lab,config={'direction':[1,.35,0],'span':10,'center':[0,2,5.8],'width':1000,'height':600}))
   else:tiles.append(tile(cid,'front',label=lab,config=cfg))
  grid(f'同年齢の'+('体長' if age==.5 else '身長')+f' / {age:g}歳','上段：男性、下段：女性。同じ年齢の低め・基準・高めを同じ画角・同じ縮尺で比較。',tiles,cols=3,criteria=[2],
       notes='乳児は保存した仰臥の体長測定治具。身体能力の表現ではない。' if age==.5 else ('女性16・25・70歳は全3体とも胸S2.20u固定。既定サイズの年齢代表と区別し、低めだけを自動縮小しない。' if age in [16,25,70] else '頭・首・腰の箱高と断面は固定。身長差を脚60%・胸郭20%・胴20%へ配分し、上腕・前腕を各0.225×身長差だけ延長。'))
 page('age_rules','年齢・身長の値と補間','根拠資料の観測値と、LifeRPの造形用基準値を別の列で示す。',criteria=[2])
 page('age_limits','年齢と胸サイズ / 組合せの制限','同じ身長入力でも、胸郭高さと胸の一辺を同時に確認する。値は黙って補正しない。',criteria=[2,3])
 figure('測定基準 / 床・原点・全高と接点','1ブロック＝1m＝16u。保存された測定直立の頂点と支点から読む。','figures/measurement-standing.png',criteria=[5],notes='目線は空顔8×8の上から3.5/8行。股下は骨盤箱の下端を使う設計上の基準。解剖学的測定値と同一視しない。')
 figure('静的座高 / 太もも下面から頭頂へ','男女標準と高脂肪。回転後の太もも最下点を通る水平面を、保存原本から再計算。','figures/measurement-seated.png',criteria=[5],notes='R5の実座位原本22件と定義・値が一致。実際の椅子との接触、圧力分布、姿勢安定の合格ではない。')
 figure('手の静的接点 / 道具へ渡す座標','左右の手首、掌中心、掌の局所前面の中心。箱・支点・回転から算出。','figures/measurement-hands.png',criteria=[5],notes='静的な位置合わせの基準。握りや指の可動域、道具保持中の衝突は後工程の検証対象。')
 figure('UV / 空の顔8×8と全身の密度','無地原本から作ったチェック柄と1px線。描き込み・顔立ち・髪・服は作らない。','figures/uv-body-panels.png',criteria=[6],notes='全身64×64固定なし。整数UVと形状の整数寸法は別条件。形状を画素に合わせて丸めない。')
 figure('UV / 胸の大小を実際の面で確認','小さめ2.20u、標準2.80u、大きめ2.60u。各面を正方の整数UVへ割当。','figures/uv-size-panels.png',criteria=[6],notes='小2pxは1.10u/px、標準3pxは0.9333u/px、大3pxは0.8667u/px。許容した画素密度の差を記録する。')
 figure('UV / 内包面とアトラス','胸だけを表示して、普段は胸郭内に隠れる面も検査する。','figures/uv-chest-isolated-panels.png',criteria=[6],notes='表示の切替は診断図だけ。完成原本の箱・面は削除していない。最小余白1px、意図しない重なりなし。')
 figure('UV / 画像と面の対応','元の身体画像を保ち、胸と寸法が変わった面だけを専用画像へ割り当てる。','figures/uv-atlas.png',criteria=[6],notes='標準女性6姿勢で旧UVと新画像の不一致を検出し、形を変えず面UVと画像を同じ版へ揃えた。全原本の最終検査を再実行済み。')
 for start in range(0,len(CASES),20):
  ids=list(CASES)[start:start+20]
  page('dimensions',f'引き渡し寸法表 / {start+1} - {min(start+20,len(CASES))}',
       '全て保存原本を読み直した設計寸法 [u]。16で割るとm。完全な接点座標はCSV/JSONへ。',cases=ids,criteria=[5])
 page('handoff','設計の採否・残件・編集原本','数値の確認範囲を固定し、見た目の最終判断を受ける。01-02やMOD実装へは進めない。',criteria=[7])
 save(ROOT/'data/page-plan.json',{'pages':PAGES})
 save(ROOT/'data/render-jobs.json',{'jobs':list(JOBS.values())})
 print('Pages',len(PAGES),'jobs',len(JOBS),'views',sum(len(x['views']) for x in JOBS.values()))
if __name__=='__main__':main()
