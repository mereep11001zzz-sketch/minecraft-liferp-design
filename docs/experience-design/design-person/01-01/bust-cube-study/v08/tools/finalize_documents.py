#!/usr/bin/env python3
"""Build the Japanese design records from the audited saved-model registers."""
from pathlib import Path
import hashlib,json,zipfile

HERE=Path(__file__).resolve().parents[1]
REPO=next(p for p in HERE.parents if (p/'.git').exists())
BASE='c6eb61d0e71bc047fe9f49db1ccd5a4564ae36d7'
FROZEN='02c1a698b8fe58d67ee79fdfc08a5811d5a0f416'
URL='https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/'
def read(p):return json.loads(Path(p).read_text())
def put(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s.strip()+'\n')
def mdtable(header,rows):
    return '| '+' | '.join(header)+' |\n|'+'|'.join(['---']*len(header))+'|\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)+'\n'
def fmt(x,n=6):return 'N/A' if x is None else f'{x:.{n}f}'

def main():
    data=read(HERE/'data/cases.json');cases=data['cases']
    reports={r['id']:r for r in read(HERE/'data/independent-geometry.json')['cases']}
    appearance={r['id']:r for r in read(HERE/'data/appearance-review.json')['cases']}
    source=read(HERE/'data/source-register.json')
    mainids=['D-standard-v06','D-small','D-large','D-inner','D-outer','D-higher-tip','D-lower-heavy']
    combo=['D-large-outer','D-small-low']
    byid={c['id']:c for c in cases}
    inputs=mdtable(['原本名','S [u]','開きa [°]','面角b [°]','右AのΔX [u]','ΔY [u]','ΔZ [u]'],
       [[c['id'],fmt(c['edge_u'],2),fmt(c['yaw_deg'],0),fmt(c['pitch_deg'],0),*[fmt(x) for x in c['anchor_delta_u']]] for c in cases])
    resultrows=[]
    for ident in mainids+combo:
        r,a=reports[ident],appearance[ident];m=r['measurements']
        resultrows.append([byid[ident]['label_ja'],ident,'成立' if r['static_geometry_pass'] else '不成立',a['appearance_label_ja'],fmt(m['projection_u']),fmt(m['visible_center_gap_u'])])
    resulttable=mdtable(['代表点','原本名','静止幾何','外観','出幅 [u]','中央露出幅 [u]'],resultrows)
    design=f'''# v08｜v06 Dを基準にした2立方体の共通配置

**比較設計・正式採用なし。** 7代表点と複合2点、追加の不合格診断2点を同じ剛体配置式で作成した。11原本のうち静止幾何は8例成立・3例不成立。外観は指定基準の保持1例、今回の比較条件への合格3例、不合格7例。数値成立と外観合格は分ける。

依頼日2026-12-12。継続先は `work/bust-deformation-v05`。着手時最新は `{BASE}`、mainは `7d661358c497f54c7fb5433826ce6929d6701178`。後続版はv07までで、今回の角基準・7代表点は未保存だった。v06・v07の保存原本、既存描画・凸幾何処理を回収し、新規比較をv08へ保存する。

## 1. 今回の基準と結論

見た目の基準は [v06 D-standard（修正前）]({URL}{FROZEN}/docs/experience-design/design-person/01-01/bust-cube-study/v06/models/D-standard.bbmodel)。v08の `D-standard-v06.bbmodel` はこの原本とバイト一致。v07の前方移動DとUは履歴とし、今回の新しい形には使わない。旧文書の外観判定は当時の履歴で、今回の基準選択へ転記しない。

{resulttable}

小ぶり・外寄り・小ぶり＋低めの合格は、今回の静止比較の条件に対する作業判定である。ユーザーによる正式採用を意味しない。大きめ・高めでは下側の角が目立ち、低め77°では重みより浅さが強い。中央寄りと大きめ＋外寄りは幾何条件も不成立のまま保存した。

## 2. IMG_0135の白丸はどこか

白丸はローカル **up面とsouth面の共有辺**を、側面の切断平面が横切った点Pである。立方体の頂点そのもの、north先端面の四隅ではない。右箱ではローカル `y=to.y, z=to.z`、`x=from.x..to.x` の辺。内側端Aを配置の基準にする。

| v06右箱の点 | X [u] | Y [u] | Z [u] |
|---|---:|---:|---:|
| A・内側端 | 0.262561544299 | 21.780000000000 | -1.485417550264 |
| B・外側端 | 3.035312136775 | 21.780000000000 | -1.095732867575 |
| P・共通側面断面との交点 | 1.554693640945 | 21.780000000000 | -1.303820226855 |

左右は鏡対称。v06の辺全体の最小余裕は前0.114582u、上0.020000u、外側0.064688u。Pだけの前余裕は0.296180uで、辺全体の最小余裕と混ぜない。胸郭は直方体で凸なのでA・Bの両端が内側なら辺全体が内側である。

v07では同じ辺が胸郭前面より0.761150〜1.150835u前に出る。断面Pでの突出は0.969238u。今回はこの前方移動と全面露出条件を撤回し、v06の辺と形を保つ。[白丸の対応図](figures/diagnostics/source-correspondence.png) と [辺の立体図](figures/diagnostics/anchor-edge-identification.png) に印を付けた。

## 3. 単位・固定支持体・対象

1ブロック=1m=16u、1u=0.0625m。+Yが上、-Zが前。原本名の `breast_R` はモデルの+X側、`breast_L` は-X側。左右とも一辺Sの立方体1個、合計2個。north面が先端側、south面が付け根側。

| 部位 | from [u] | to [u] |
|---|---|---|
| chest | (-3.10,18.20,-1.60) | (3.10,21.80,1.60) |
| abdomen | (-2.45,15.20,-1.00) | (2.45,18.20,1.00) |

全身29要素を保持し、変更は左右バストの2要素だけ。残る27要素、アウトライナー、グループ、テクスチャをv06から継承した。B-F2 v17とBODY-R5の胸郭・胴の形状とも一致する。UVには既存版ごとの違いがあるため、v17と全JSONが同じとは記載しない。

## 4. ひとつの配置式

入力は一辺 `S`、基準点 `A=(Ax,Ay,Az)`、面の向き `a,b`。7種類の箱型は作らず、全点をこの式で配置する。

右をs=+1、左をs=-1とし、`A_s=(s Ax, Ay, Az)`。回転行列を `R_s = Ry(-s a) Rx(-b)` とする。Z回転は0。この版の頂点は、`ξ ∈ {{0,S}}`、`η ∈ {{-S,0}}`、`ζ ∈ {{-S,0}}` を用いて

`V_s = A_s + R_s · (s ξ, η, ζ)`

で求める。先端面の法線は `n_s = R_s · (0,0,-1)`。白丸対応辺は `A_s → A_s+R_s·(s S,0,0)`。すべての頂点を同じ剛体変換で動かすため、各辺長S、直角、6面を保持する。角の個別変形、ベベル、追加箱、メッシュ、非等方拡大は使わない。

新規原本は `origin=A_s` とし、右の保存座標を `from=A_s+(0,-S,-S)`、`to=A_s+(S,0,0)`、左を `from=A_s+(-S,-S,-S)`、`to=A_s+(0,0,0)` とする。保存Euler角は `[-b,-s a,0]`、`rescale=false`、`inflate=0`、`stretch=[1,1,1]`。標準はバイト保持を優先し旧内部支点を残すが、この基準点式と世界座標の8頂点が一致することを検査した。

## 5. 比較入力と補正を隠さない

下表のΔはv06の右Aに加える値。左のΔXは鏡対称に反転する。-Zは前、-Yは下。補正後の値を入力の履歴に残し、生成処理はクランプも自動的な角度変更もしない。

{inputs}

小ぶりの外補正は `(2.8-2.4)·(cos8° + sin8° cos65°)=0.4196340651u`。この比較では前外端X=±3.20uを維持し、付け根の空きを解消する。その代わり中央の見える幅は0.557330→1.396598uへ広がる。「一辺だけを変えた」とは扱わない。

大きめの比較入力はS=3.00uで、基準点を内0.19u・前0.08uへ動かす。S=2.40→2.80→3.00uは今回の試験点であり、許容サイズ範囲の確定ではない。入力Aを直接使う式は連続だが、試験点間をすべて合格と宣言しない。

外寄りは一辺を保ち、Aを外0.10u、開き8→14°、前補正0.10uとする。前・背面余裕が小さいため、さらに外へ動かせる保証はない。先端高めはb=55°のみを変更。低め77°はAを下0.20u・前0.04uへ動かし、先端位置を下げる。

複合2点は単独補正の加算を明記する。大きめ＋外寄りは `(-0.19,0,-0.08)+(+0.10,0,-0.10)=(-0.09,0,-0.18)` で不成立。小ぶり＋低めは小ぶりを基準にして先端が下がる。標準との絶対高さだけで「小ぶりより低い」操作を説明しない。

## 6. 測定契約

出幅は `chest.front - min(V.z)`、すなわち `-1.60-min(V.z)`。最大の世界Z外接幅や、一辺Sそのものとは異なる。中央露出幅は胸郭・胴の遮蔽を取り除いた右可視領域の最小Xから左可視領域の最大Xを引く。負なら露出輪郭が重なる。中央の視線が胸郭前面へ届くことも別に検査する。

先端高さは、この角度域では前側に最も出る `up/north` 辺のYを記録する。north面の中央Yも補助値として残すが、その一部は埋まるため、見える先端高さへ置き換えない。高め55°は標準より0.244036u上、低め77°は0.390574u下。小ぶり＋低めは小ぶり単独より0.363349u下がる。

背面は胸郭と胴の高さ帯を別に切り、各支持体の背面Zを越えないか測る。背面カメラに側方の張り出しが見えることと、背面Zへの突き抜けを区別する。表示値は6桁、検査は丸め前の保存座標、比較許容差は1e-8u。

## 7. 接続と下側の空間

白丸対応辺は両端を含め胸郭内か確認する。さらにsouth付け根面の4隅・面全体を検査し、胸郭内から先端方向へ連続していることを確認する。凸な胸郭のため、埋没したsouth面から同じ局所柱を進むと、胸郭内の区間は連続である。

ただしsouth面が埋まっていることだけでは足りない。胸郭前面と側面の支持領域全体について、箱までの方向別空気区間の最大値を検査する。小ぶりの基準点固定例はsouth面が埋まっていても0.555815uの付け根空隙があり、不合格になる。支持領域なしはN/Aであり、数値0の合格に置き換えない。

標準には下端Y=18.059007u、胸郭底より0.140993u下の先端が存在する。胴側面方向の離隔は最大0.396826u。これはlocal down/northの末端側にあり、south面とは別の位置。胸郭下へ出るのは箱の先端寄り5.556018%（約0.155568u）に限る。[下側の診断図](figures/diagnostics/standard-lower-rim.png) に空間を残したまま示す。

この区別は下側の問題を合格へ読み替えるものではない。下の先端が外観として目立つ大きめ・高め・60°低下試行は、幾何成立でも外観不合格とした。胸郭底辺へ位置を揃える補正は行わない。「すべての下面が胴へ密着」「全方向の隙間ゼロ」とは主張しない。

## 8. 段階確認と不合格の残し方

まず標準、小ぶり、低め77°の3例を作った。白丸の辺、付け根、背面、左右の面と中央胸郭の読め方を独立幾何と同一5視点で確認してから、残り4代表点と複合2点を保存した。記録は [initial-stage-review.json](data/initial-stage-review.json)。低め77°の「重い印象」はこの時点でも未合格で、段階確認を外観完成へ拡大していない。

手順上の不足として、初期記録に真上・水平断面の画像確認が含まれていなかった。水平断面3枚は全例作成後の最終検版で追録・再照合した。中央の奥に胸郭が見えることとハの字を確認したが、依頼された全視点が後続制作の前にそろっていたとは記録しない。追録は同じ段階記録の `horizontal_final_review` に保存する。

基準点固定の小ぶりに加え、b60°・Aを0.30u下げて量を残す低下例も試した。後者は下角が0.544871u目立つため外観不合格。両方とも原本・5視点・断面を `rejected/` と図版に保存する。中央寄りと複合大きめ＋外寄りも、7代表点・複合の指定値を変えず不合格のまま残す。

値を連続に動かしたとき最初に破れる条件は [failure-boundaries.json](data/failure-boundaries.json) へ記録する。固定点での大小の結果だけから許容範囲全体を決めない。今回の3経路の境界は、その経路に対する検査であり、2立方体方式全体の不可能性の証明ではない。

## 9. 図と再現

通常図はneck/chest/abdomen/pelvis/breast_R/breast_Lの6部位を表示した不透明な無地レンダー。原本は全身29要素を含む。全例で測定直立、カメラ中心(0,18.7,-0.55)u、視野高さ10.8u、800×800px、2×2サンプル、同じ材質と照明を使う。正面、真横、斜め下、より低い斜め下、背面を保存する。比較のため画像の形を編集しない。

水平断面は全例Y=20.00u、側面断面はX=1.554693640945u、下側断面はY=18.10u。共通断面に出ない外側の空隙は、不合格位置に近い内部断面を別に追加した。透視診断と無地の見た目図を分け、透視図に埋没部が見えても外観の露出とは扱わない。

再生成はこの版を複製したチェックアウトで、`tools/build_study.py --stage complete`、`tools/verify_saved.py`、`tools/render_study.py`、`tools/draw_diagnostics.py`、`tools/check_boundaries.py`、`tools/finalize_documents.py`、`tools/compose_review.py` の順。初回3例の順序は保存された段階記録を参照する。Python依存はnumpy/scipy/Pillow/PyMuPDF/fonttools。日本語図版はNoto Sans CJKを使う。

Blockbench用原本はGeneric Model（free）の29要素と6面を保つ静止モデル。専用スライダーや自動補正リグは入っていない。通常の原本編集ができる保存構造と静止幾何を確認したが、Blockbench GUIで開いて保存し直す往復確認は未実施。図の無地材質は原本の保存テクスチャ表示とは別。

## 10. 今回の到達点

基準の角・辺を特定し、同じ2立方体を一辺・基準点・面方向で扱う共通式、7代表点、複合2点、不合格原本をレビューできる状態にした。全7形の完成合格や自由な入力全域の成立には至っていない。今回の不成立は座標・断面・外観から再現できる。

正式採用、01-01全体の完了、MOD実装、01-02、衣服・アニメーション・実機の検証へは進めない。
'''
    put(HERE/'design.md',design)
    sources='''# v08｜原本と参考の出所

寸法・位置補正・角度はLifeRPの比較用設計値。参考画像を人体寸法の測定資料として使っていない。

## 保存点の照合

'''
    sources+=f'見た目の指定原本は `{FROZEN}`、着手時の同じ作業ブランチ最新は `{BASE}`。v06ツリーは指定保存点と同一で、v07以後の保存はなかった。旧作業環境の既存原本・図・生成処理を回収し、remote最新へ合わせた別チェックアウトから継続した。\n\n'
    sources+=mdtable(['原本','SHA-256','用途'],[[f'[{Path(s["path"]).name}]({URL}{FROZEN}/{s["path"]})',s['sha256'],'見た目の基準' if i==0 else '胸郭・胴の保持照合'] for i,s in enumerate(source['sources'])])
    sources+='''
4原本を指定コミットのGitオブジェクトとバイト比較。v08の全11原本はv06の残る27要素を保持する。v17・R5との照合は胸郭・胴の形状・位置・回転を対象とし、既存UVの差は形状差へ数えない。

## 添付画像

今回添付のIMG_0135相当画像は、v07断面の上側の角を白丸で指定する資料。IMG_0132相当画像は、上から見た左右の開きと中央奥の胸郭を示す資料。両画像を実際に開いて照合した。資料の図は保存原本の頂点から再描画し、元写真の画素は公開物へ取り込まない。

'''
    sources+=mdtable(['ユーザー参照名','添付名','bytes','SHA-256'],[[r['user_reference_name'],r['attachment_filename'],r['bytes'],r['sha256']] for r in source['references'] if 'user_reference_name' in r])
    sources+='''
白丸は「up/south共有辺と断面の交点」と同定した。画像の斜め撮影を寸法測定には使わず、同じ切断平面で保存原本を切った図にPを示す。IMG_0132からは開きの関係を継承し、角度値そのものは比較設計値として8°・14°を明記する。

## 保存形式と描画の継承

保存形式の一次資料は [v06の出所第3節](../v06/sources.md#3-blockbenchの保存形式と回転の一次資料) にあるBlockbench公式実装の固定参照を引き継ぐ。Generic Model/free、ZYX回転、north=-Z、rescale=falseの契約を用い、今回も保存JSONから回転行列と8頂点を読み直した。公式アプリの最新版の仕様全体を確認したという意味ではない。

比較レンダーはv04の保存済み厳密な立方体レイ描画、独立幾何はv06の凸半空間処理を継承し、使用ファイルのSHA-256を記録する。新規生成処理はv08独立監査へ取り込まない。生成画像AIや見た目だけのラフを寸法の根拠にはしていない。

数値の根拠は [独立幾何](data/independent-geometry.json)、[測定CSV](data/measurements.csv)、[断面座標](data/section-records.json)、[最初に崩れる境界](data/failure-boundaries.json)。外観の根拠は [画像ハッシュ付き目視記録](data/appearance-review.json)。正式採用・MOD実装は含まない。
'''
    put(HERE/'sources.md',sources)
    modelrows=[]
    for c in cases:
        f='../rejected/'+c['id']+'.bbmodel' if c.get('diagnostic_failure') else c['id']+'.bbmodel'
        modelrows.append([f'[{c["id"]}.bbmodel]({f})',c['label_ja'],'成立' if reports[c['id']]['static_geometry_pass'] else '不成立',appearance[c['id']]['appearance_label_ja']])
    modeltext='''# v08｜編集可能な原本11点

7代表点＋複合2点＋追加不合格診断2点。すべて比較用で、正式採用なし。基準Dはv06とバイト一致。各ファイルは全身29要素のGeneric Model/freeで、左右のバスト2要素以外を保持する。

'''+mdtable(['編集原本','比較点','静止幾何','外観'],modelrows)+'''
## 編集手順

1. BlockbenchのGeneric Modelとして `.bbmodel` を開く。箱は `breast_R` と `breast_L`。Rはモデル+X側、Lは-X側。
2. 一辺は各軸の `to-from`。新規派生の `origin` はup/south共有辺の内側端A。保存角は右 `[-b,-a,0]`、左 `[-b,+a,0]`。
3. 基準 `D-standard-v06` は旧内部支点を残した保存原本そのもの。基準Aの世界座標と式は [設計書](../design.md) を使う。原本を直接上書きせず複製で編集する。
4. 入力は [plan.json](../data/plan.json)、全座標とSHA-256は [cases.json](../data/cases.json)、測定結果は [measurements.csv](../data/measurements.csv)。位置の自動補正や7種類の選択式リグは組み込んでいない。
5. 図と同じ表示はneck/chest/abdomen/pelvis/breast_R/breast_Lのみ。保存原本から残る部位を削除しない。無地図は別の共通材質で表示している。

6面・等辺・左右鏡像・27要素保持は保存データから照合した。GUIで開いて保存し直す往復、衣服・アニメーション・MOD実機は今回の検証に含まない。見た目の不合格ファイルも、失敗を再現するため残す。
'''
    put(HERE/'models/README.md',modeltext)
    put(HERE/'rejected/README.md','''# v08｜追加の不合格診断

`D-small-fixed-anchor-fail.bbmodel` はSだけを縮めたときの付け根空隙。`D-lower-fuller-trial.bbmodel` は60°・下0.30uで量を残したときの下角の外観不合格。どちらも原本・通常5視点・断面を保持する。指定7代表点内の中央寄りと複合大きめ＋外寄りも不合格だが、比較の対応を保つためmodelsに残す。
''')
    intro=f'''# LifeRP 01-01｜v08：v06 Dから同じ2立方体で形の差を出す

**比較設計まで完了。正式採用なし。** 見た目の基準はv06 D-standard（修正前）。上側の白丸はup/south共有辺と側面断面の交点で、v06では辺全体が胸郭内だった。標準はバイト保持し、一辺・基準点・面方向の共通式で7代表点＋複合2点を比較した。

[日本語レビューPDF・A3横24頁](review.pdf) ／ [編集原本11点](models/README.md) ／ [編集原本ZIP](editable-models.zip) ／ [設計と式](design.md) ／ [入力値](data/plan.json) ／ [測定CSV](data/measurements.csv) ／ [刊行・検版記録](publication-audit.md)

## 最初に見る頁

**2頁 → 4・5頁 → 6頁 → 8頁**。2頁で白丸を特定し、4・5頁で最初の3例、6頁で付け根と先端下の空間、8頁で低めの見た目の限界を確認する。残りは9〜16頁、失敗位置は17・18・22頁、入力と合否一覧は20・21頁。

## 今回の結果

{resulttable}

11点全体では静止幾何8成立・3不成立。外観は指定基準保持1、比較条件合格3、不合格7。低め77°は先端が下がるが浅い形にもなり、「重い形の完成」とは扱わない。大きめ・高めの下角、中央寄りの付け根空隙、大きめ＋外寄りの上側辺・背面突出も図に残す。

## 保存内容

- 7代表点・2複合点と追加不合格2点の編集原本11点。標準はv06原本とバイト一致。
- 同じ照明・カメラの通常5視点を各例に用意。正面、真横、斜め下、より低い斜め下、背面。
- 全例の共通水平・側面・下側断面、白丸の対応、角・付け根・背面の不合格拡大図。
- 生成・描画・独立監査・組版のスクリプト、入力、測定、原本ハッシュ、全頁検版と固定保存点の再取得記録。

## 扱いの更新

v07の前方移動D、U、先端面の全面露出条件は今回の基準ではない。旧原本・旧文書は当時の記録として保持。下端を胸郭底辺へ揃えず、下側の空間も隠さない。今回の基準と限界は [request.md](request.md)、[design.md](design.md)、[sources.md](sources.md) を参照する。

継続ブランチは `work/bust-deformation-v05`、継続元 `{BASE}`。B-F2 v17、BODY-R5、v06以前、v07を変更しない。MOD実装、正式採用、01-02へ進めない。
'''
    put(HERE/'README.md',intro)
    # Portable original bundle: keeps directory names and all comparison statuses.
    paths=[HERE/'design.md',HERE/'models/README.md',HERE/'rejected/README.md',HERE/'data/plan.json',HERE/'data/cases.json',HERE/'data/measurements.csv']
    paths += [REPO/c['path'] for c in cases]
    with zipfile.ZipFile(HERE/'editable-models.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in paths:
            info=zipfile.ZipInfo(str(p.relative_to(HERE)),date_time=(2026,12,12,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    print(json.dumps({'case_count':len(cases),'documents':5,'zip_bytes':(HERE/'editable-models.zip').stat().st_size},ensure_ascii=False))

if __name__=='__main__':main()
