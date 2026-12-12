#!/usr/bin/env python3
"""Write review records and the editable two-file before/after bundle."""
from pathlib import Path
import hashlib,json,zipfile

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
BASE='122a2436ec67d28d0c319654ed5c22a63f243fc9'
GH='https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/'

def put(rel,text):
    (HERE/rel).parent.mkdir(parents=True,exist_ok=True)
    (HERE/rel).write_text(text.strip()+'\n')

def main():
    records=json.loads((HERE/'data/cases.json').read_text())['cases']
    audit=json.loads((HERE/'data/independent-geometry.json').read_text())
    before,after=audit['cases']
    assert before['id']=='D-standard-v08' and after['id']=='D-standard-lower-edge-fix'
    assert not before['new_contract_pass'] and after['new_contract_pass']
    b,a=before['measurements'],after['measurements']
    rows=[
      ('箱全体の下端Y [u]','bottom_y_u'),
      ('胸郭底から下端への余裕 [u]','lower_global_y_clearance_u'),
      ('上側辺の前余裕 [u]','edge_front_clearance_u'),
      ('上側辺の上余裕 [u]','edge_top_clearance_u'),
      ('上側辺の脇余裕 [u]','edge_side_clearance_u'),
      ('背面余裕 [u]','back_clearance_u'),
      ('前側付け根空隙 [u]','front_root_gap_u'),
      ('脇の付け根空隙 [u]','side_root_gap_u'),
      ('前への出幅 [u]','projection_u'),
      ('中央の見える幅 [u]','visible_center_gap_u'),
      ('胸郭から胴前面の後退 [u]','chest_to_abdomen_front_retreat_u'),
      ('バスト最前端から胴前面の後退 [u]','bulge_to_abdomen_front_retreat_u')]
    table='| 項目 | 修正前 | 修正後 |\n|---|---:|---:|\n'+'\n'.join(f'| {label} | {b[key]:.6f} | {a[key]:.6f} |' for label,key in rows)
    projection_loss=b['projection_u']-a['projection_u']
    loss_pct=projection_loss/b['projection_u']*100
    source_link=GH+BASE+'/docs/experience-design/design-person/01-01/bust-cube-study/v08/models/D-standard-v06.bbmodel'
    design=f'''# v09｜基準Dの下側露出を除く1体

**基準Dの複製1体の静止比較。正式採用なし。** v08の原本を保持し、新しい下側露出禁止条件を満たす候補を別ファイルに保存した。大小・他の代表点は再生成していない。

## 1. 継続元と対象

着手時の同じ作業ブランチ `work/bust-deformation-v05` の最新は `{BASE}`。mainは `7d661358c497f54c7fb5433826ce6929d6701178`。ユーザーが参照した1896bd3以後はv08の保存後照合だけで、今回の下側修正は未保存だった。

見た目の修正元は [v08 D-standard-v06]({source_link})。これはv06 D-standard（修正前）とバイト同一。`references/D-standard-v08.bbmodel` に無変更複製し、変更対象を `models/D-standard-lower-edge-fix.bbmodel` の1体だけに限った。v07の前方移動DとUは使用しない。

元の基準Dは旧v08の幾何条件では成立していたが、今回追加された「胸郭下から角・辺を露出させない」条件では不合格になる。旧資料の判定を上書きせず、旧条件と新条件を検査データで分けた。

## 2. 今回の白丸の位置

今回の白丸は、立方体の局所 `down` 面と先端側 `north` 面が共有する下側辺。内側端を `Qinner`、外側端を `Qouter` とする。前の上側の白丸は `up/south` 共有辺のA–B。上下2本を同時に照合する。

修正前の右側下辺は、内側 `(0.074075145,18.059007063,-0.144267132)`u から外側 `(2.846825738,18.059007063,0.245417550)`u。左はXを反転する。胸郭底Y=18.20uより約0.141u低く、胴の外側で露出する。

従来の中央寄りX=1.554694uでは、この下側点が胴に重なって見える。今回の白丸を確認するため、胴幅±2.45uの外にある **X=2.75u** の実断面を追加した。右の白丸対応点は、修正前 `(2.75,18.059007063,0.231809580)`u、修正後 `(2.75,18.220957156,0.534278791)`u。修正前は胸郭・胴のどちらにも入らず、修正後は胸郭内に入る。

真横の投影図は全Xの輪郭を重ねた位置対応図、実断面は同じX平面で切った形。両者を混ぜず、埋まった部位を透視図で描いても外観の露出とは扱わない。

## 3. 変えた入力と、保持した形

| 入力 | 修正前 | 修正後 |
|---|---:|---:|
| 左右各立方体の一辺S | 2.80u | 2.80u |
| ハの字a | 8° | 8° |
| 面角b | 65° | 71° |
| 右基準角のΔX | 0 | +0.02u（外） |
| 基準角のΔY | 0 | 0 |
| 基準角のΔZ | 0 | −0.08u（前） |

左のΔXは鏡対称に−0.02u。角度と配置を箱全体へ適用し、個々の頂点は変形していない。一辺・6面・直角・左右各1箱を保持する。前0.08uはふくらみを残すための比較調整、外0.02uは付け根の接続を保つための補正として記録した。

胸郭は `from=(-3.10,18.20,-1.60)`、`to=(3.10,21.80,1.60)`。胴は `from=(-2.45,15.20,-1.00)`、`to=(2.45,18.20,1.00)`。両者を含む27要素はv08とJSON値が完全一致し、位置・形状・回転・UVを変更していない。全身29要素、階層、テクスチャも保持する。

基準の右Aは `(0.262561544299,21.780000000000,-1.485417550264)`u。修正後Aは `(0.282561544299,21.780000000000,-1.565417550264)`u。一辺S、基準点A、回転行列Rから全8頂点を同じ剛体変換で配置する。

右をs=+1、左をs=−1とし、`R_s=Ry(−s·a)Rx(−b)`、`A_s=(s·Ax,Ay,Az)`。`ξ∈{{0,S}}`、`η,ζ∈{{−S,0}}` に対して `V=A_s+R_s(sξ,η,ζ)`。新規原本の支点はA_s、保存Euler角は `[-b,-s*a,0]`、rescale=false、inflate=0、stretch=[1,1,1]。

## 4. 胸郭底へ揃えた処理ではない

基準角のYを動かさず、面角を変えた結果として、最小Yは `Ay−S(sin b+cos b)` で得られる。この値は **18.220957u**。胸郭底18.200000uとの間には **+0.020957u** の余裕があり、同じ高さに一致させていない。下端を胸郭底へ設定する式、サイズごとの自動クランプ、胸郭・胴を広げて隠す処理はない。

左右それぞれで次を確認した。

- 以前の上側A–B辺全体が胸郭内。
- 下側Qinner–Qouter辺全体が胸郭内。
- 局所down面の4隅すべてが胸郭内。胸郭は凸な直方体なので面全体も内側。
- 箱全8頂点から求めた最小Yが胸郭底より上。胸郭下にバストのどの部分もない。
- 付け根面の埋没に加え、胸郭前面と脇の支持領域全体を方向別に検査し、空気区間がない。
- 背面へ突き抜けず、中央の視線が胸郭へ到達する。

Y=18.10uと18.20uの修正後にはバスト断面が存在しないためN/Aと記録する。この断面が空なことを、付け根の隙間を0と測ったことへ置き換えない。全8頂点と辺・下面全体の包含を併せて判定する。

## 5. 何がどれだけ変わったか

{table}

出幅は **{projection_loss:.6f}u（{loss_pct:.6f}%）減少**。前のふくらみを同量維持したとはしない。無地の真横と斜め下で、前へのふくらみが残り、胸郭から奥へ引く胴の輪郭を読めることを確認した。胸郭と胴の前面差0.60uは不変。中央の見える幅も0.557330→0.574844uで、左右が一枚につながらない。

新しい下側条件は修正前が不合格、修正後が合格。今回の候補は、静止幾何と指定された見た目の比較条件を通過した。原本名・値・判定は [測定CSV](data/measurements.csv)、[独立幾何](data/independent-geometry.json)、[目視記録](data/appearance-review.json) に保存する。値の許容範囲や大小全体の成立を確定したものではない。

## 6. 比較図と再現

通常図は正面・真横・斜め下・より低い斜め下・背面の5視点。測定直立、同材質・照明、正投影、カメラ中心(0,18.7,−0.55)u、視野高さ10.8u、800×800px、2×2サンプル。neck/chest/abdomen/pelvis/breast_R/breast_Lを表示し、モデル本体には29要素を残す。

修正前5図は、原本・カメラ・レンダラーのハッシュを照合して保存済みv08画像をそのまま再利用した。修正後だけ同じ描画処理で作成する。画像の形を後から編集していない。

側面投影、X=1.554694/2.75uの実断面、下側Y=18.10/18.20uとハの字Y=20uの水平断面、上下辺と下面の3D図を用意した。微小な下余裕を判読できる同縮尺の拡大図も追加した。埋没部を描く診断図と、不透明な無地の見た目図を分ける。

再生成はこの版を複製したチェックアウトで `tools/build_study.py` → `tools/verify_saved.py` → `tools/render_study.py` → `tools/draw_diagnostics.py` → `tools/finalize_documents.py` → `tools/compose_review.py`。生成したPDFは全頁を再検版する。Python依存はnumpy/scipy/Pillow/PyMuPDF/fontTools、日本語フォントはNoto Sans CJK。

## 7. 到達点と範囲

今回新しく作ったのは、基準Dの修正1体だけ。角・辺の下側露出を除き、前の上側辺、ふくらみ、胴の後退、ハの字、背面を同時に確認できる状態にした。修正前原本と不合格の見え方も残す。

大小への展開は未制作・未検証。この1体の比較をそのまま他サイズの合格へ拡大しない。正式採用、MOD実装、01-02、衣服・アニメーション・実機には進めない。Blockbench用保存JSONの構造と静止形状は照合したが、GUIで開いて再保存する往復は未実施。
'''
    put('design.md',design)
    put('README.md',f'''# LifeRP 01-01｜v09：基準Dの下側露出を除く1体

**基準Dの修正1体を比較。正式採用なし。** v08/v06 D原本の複製から、下側の白丸の角・辺の露出を解消した。前の上側辺も胸郭内に保持。胸郭と胴を変更せず、左右各1立方体とハの字8°を保つ。

[日本語レビューPDF・9頁](review.pdf) ／ [編集原本と比較元](models/README.md) ／ [原本ZIP](editable-models.zip) ／ [設計・変更値](design.md) ／ [測定CSV](data/measurements.csv) ／ [検版・保存後照合](publication-audit.md)

## 最初に見る頁

**1頁 → 3・4頁 → 5頁 → 6頁。** 1頁は真横・斜め下の修正前後、3・4頁は胴幅の外側X=2.75uの断面と白丸位置の拡大、5頁は下側水平断面、6頁は上側辺・下側辺・下面の同時照合。ハの字は7頁、入力と測定は8頁、正面と編集・出所は9頁。

## 変更と結果

一辺2.80u・開き8°を固定。面角65→71°、左右それぞれ外0.02u・前0.08u、基準角のY移動0。下端は胸郭底より0.140993u下から、0.020957u上へ。下側辺と下面全体、前の上側辺が胸郭内に入り、付け根の空き・背面突出なし。

前への出幅は1.057233→0.868137uで約17.89%減る。前のふくらみと胴が奥へ引く輪郭は比較図で確認し、減少量も記録した。胸郭と胴の前面差0.60uは不変。胸郭底へ下端を揃える処理はしていない。

新規原本は `D-standard-lower-edge-fix.bbmodel` の1体。`D-standard-v08.bbmodel` は無変更の比較用複製。修正前は今回の下側条件で不合格として残す。大小・他の代表点は未展開。旧v08以前、B-F2 v17、BODY-R5は保持。

継続ブランチ `work/bust-deformation-v05`、起点 `{BASE}`。今回は01-01比較設計まで。正式採用・MOD実装・01-02へ進めない。
''')
    put('models/README.md','''# v09｜基準Dの修正原本1体

| 原本 | 役割 | 今回の判定 |
|---|---|---|
| [D-standard-lower-edge-fix.bbmodel](D-standard-lower-edge-fix.bbmodel) | 新規の修正1体。S2.80u、a8°、b71°、外0.02u・前0.08u | 上下辺・下面・付け根・背面と静止外観の比較条件を通過 |
| [D-standard-v08.bbmodel](../references/D-standard-v08.bbmodel) | 修正前の無変更複製。v08基準D＝v06 D-standard | 新しい下側露出条件では不合格。比較履歴として保持 |

## 編集

Generic Model/freeの `.bbmodel`。全身29要素を含む。新規原本の左右バストは `breast_R`（+X側）と `breast_L`（−X側）の2立方体だけ。残る27要素・階層・テクスチャは変更していない。

新規原本のoriginは上側up/south辺の内側A。右A=(0.282561544299,21.78,−1.565417550264)u、左はX反転。右回転[-71,−8,0]°、左[-71,+8,0]°。一辺は各軸to−from=2.80u。角だけを動かす変形、追加箱、メッシュ、伸縮はない。

比較元の支点表現は旧原本のまま保持しているため、保存originの値だけを直接比較しない。世界座標のAと配置式は [設計書](../design.md)。入力値は [plan.json](../data/plan.json)、モデルハッシュと配置は [cases.json](../data/cases.json)。

保存構造と静止形状を検査済み。Blockbench GUIで開いて保存し直す往復は未実施。専用スライダーや自動補正は組み込んでいない。正式採用・他サイズの合格は含まない。
''')
    put('references/README.md',f'''# 修正前の比較原本

`D-standard-v08.bbmodel` は [保存済みv08基準D]({source_link}) とバイト同一。v06 D-standard（修正前）とも同一で、SHA-256は `e7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d`。

旧上側辺の条件は保持しているが、胸郭底より約0.141u下へ出る下辺があるため、今回の下側露出禁止条件では不合格として比較する。原本自体を修正せず、新しいファイル1体へ変更を分けた。
''')
    sources=json.loads((HERE/'data/source-register.json').read_text())
    source_rows='\n'.join(f'| [{Path(s["path"]).name}]({GH}{BASE}/{s["path"]}) | `{s["sha256"]}` |' for s in sources['sources'])
    put('sources.md',f'''# v09｜出所と保持

寸法は保存原本から読み、今回の角度と配置は比較用設計値として明示する。撮影画像の画素を人体寸法の測定資料には使わない。

| 保護した原本 | SHA-256 |
|---|---|
{source_rows}

すべて着手時の固定コミット `{BASE}` とバイト比較。v06 Dとv08基準Dは同じ原本。B-F2 v17・BODY-R5の胸郭・胴と同じ形状を保つ。新規原本はv08の27非バスト要素をそのまま継承した。

添付 `image(5).webp` を実際に開き、下側白丸をdown/north辺に同定した。画像SHA-256は `{sources['references'][0]['sha256']}`。今回の公開図は原本座標から描き、撮影画像の画素は転載していない。

保存形式と回転の一次資料は [v06出所第3節](../v06/sources.md#3-blockbenchの保存形式と回転の一次資料) のBlockbench公式実装固定参照を継承。既存のGeneric/free・ZYX回転・north=−Z・rescale=falseの契約を用い、今回も保存座標から8頂点と面を再構成した。

通常図は保存済みv04の厳密な箱のレイ描画、独立幾何は固定ハッシュのv08・v06処理を継承。生成器は独立検査へ取り込まない。図は生成画像AIによる見た目推定ではなく、保存した立方体の正確な投影と断面である。

数値は [独立幾何](data/independent-geometry.json)、[断面記録](data/section-records.json)、[測定CSV](data/measurements.csv)。外観は [画像ハッシュ付き目視記録](data/appearance-review.json)。
''')
    package_paths=['design.md','models/README.md','references/README.md','data/plan.json','data/cases.json','data/measurements.csv']+[str((REPO/c['path']).relative_to(HERE)) for c in records]
    with zipfile.ZipFile(HERE/'editable-models.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for rel in package_paths:
            info=zipfile.ZipInfo(rel,date_time=(2026,12,12,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,(HERE/rel).read_bytes())
    print(json.dumps({'documents':5,'new_model_count':1,'reference_copies':1,'zip_bytes':(HERE/'editable-models.zip').stat().st_size},ensure_ascii=False))

if __name__=='__main__':
    main()
