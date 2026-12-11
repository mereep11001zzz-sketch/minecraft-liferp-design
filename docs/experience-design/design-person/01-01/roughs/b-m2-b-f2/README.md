# LifeRP 01-01｜B-M2・B-F2 無地素体ラフ

## 01-01全体の現在地

[P01-01-COMP-R1：完成条件と15案棚卸し](../../completion/README.md)。標準候補は男性B-M2 v16・女性B-F2 v17で採用未判定。ここは形状版の索引。01-01全体の年齢・体格範囲・測定・採否は完成条件の索引から確認する。[棚卸しPDF10頁](../../completion/review.pdf)は1頁→2頁から。既存の版別原本・PDFはそのまま参照する。


**01-01 v17：女性B-F2の左右前腕の断面だけを調整した採用前比較。** 修正元は `b42f7be` のv16。男性の「前腕÷上腕」を幅・厚みごとに測り、女性の上腕2.0×2.0uへ掛ける。女性の前腕は1.55×1.45uから**約1.904762×1.809524u**へ。上腕・腕長・前腕中心・支点・掌と指、胴の奥行きなどを引き継ぐ。男性B-M2は比率の参照のみ。

[比較PDF（A3縦7頁）](v17/review.pdf)は **2頁（女性の右腕）→3頁（女性の左腕）**から。無地グレーの正面・真横・斜めを同じ縮尺・照明で前後比較する。1頁は男性の参照と左右の実寸・比率、4頁は女性全身、5頁は肘・手首の接合、6頁はUV診断、7頁は変更UV・確認範囲・原本への案内。

女性×2姿勢×無地／チェック／1px線の6原本を追加し、男性はv16の6原本を参照する。女性の左右前腕でUV8面だけを調整し、全336面中の残る328面のUVを保持。面の実寸が変わるのは前腕の計12面。PNGは各24pxの未使用透明画素だけを補い、既存画素と顔8×8枠を保持する。

[設計書・寸法表](v17/design.md) ／ [女性6原本・男性参照](v17/models/README.md) ／ [比較図版](v17/figures/) ／ [全336面CSV](v17/uv-faces.csv) ／ [変更UV8面CSV](v17/uv-changed-faces.csv) ／ [刊行・検版記録](v17/publication-audit.md)。数値検査、全頁の目視、GitHub固定版の再取得は刊行記録で確認範囲を分ける。採用はレビュー待ち。

## v16の比較履歴・v17の直接修正元

**01-01 v16：男女とも胴の奥行きだけを調整した採用前比較。** 修正元は `a50db0b` のv15。胴は男性2.8→2.2u／女性2.6→2.0u、腰は男性2.4u／女性2.2uのまま。前後の中心を固定し、腹側・背中側を各0.3u内側へ入れる。胴の幅・高さと、v15の男性の掌・女性の胸郭などは引き継ぐ。

[比較PDF（A3縦7頁）](v16/review.pdf)は **2頁（男性の胴）→3頁（女性の胴）**から。無地グレーの真横・斜めを同じ縮尺・照明で前後比較する。4頁は男女の全身、5頁は接合断面、6頁はUV診断、7頁は変更UV・確認範囲・原本への案内。

男女×2姿勢×無地／チェック／1px線の12原本。UVは胴の東西・上下面だけ奥行きの割当を3→2pxへ縮め、残る328面・顔8×8枠・48×96px画像を保持する。全336面は男女の重複しない面数で、姿勢・表示違いを重複計上しない。

[設計書・寸法表](v16/design.md) ／ [12編集原本](v16/models/README.md) ／ [比較図版](v16/figures/) ／ [全336面CSV](v16/uv-faces.csv) ／ [変更8面CSV](v16/uv-changed-faces.csv) ／ [刊行・検版記録](v16/publication-audit.md)。数値検査、全頁の目視、GitHub固定版の再取得は刊行記録で確認範囲を分ける。採用はレビュー待ち。

## v15の比較履歴・v16の直接修正元

**01-01 v15：男性の掌、女性の胸郭・胴だけを無地で比べる採用前の次版。** 修正元は `68ebafc` のv14。男性の掌を前腕の手首面と同じ幅2.0×厚み1.9uへ、女性の胸郭幅6.2u・胴幅4.9u・左右胸各3.1uへ。等身・頭・脚・腕の長さ、指と親指の支点、腰は引き継ぐ。

[比較PDF（A3縦14頁）](v15/review.pdf)は **2頁（男性の開き手）→5頁（女性の全身）**から。3頁は腕下ろしの手首、6頁は女性の胸郭・胴の正面・真横・斜め。前後を同じ縮尺・照明の無地グレーで並べる。7〜11頁はチェック・1px線・アトラス、12〜13頁は寸法・変更面台帳、14頁は原本と検証範囲。

顔8×8は空の無地。全身は48×96pxと整数UVを引き継ぎ、変更した面の実寸と画素密度を更新する。男女×2姿勢×無地／チェック／1px線の12原本。顔・髪・服・肌の描き込みは含めない。

[設計書・寸法表](v15/design.md) ／ [12編集原本](v15/models/README.md) ／ [比較図版](v15/figures/) ／ [全336面CSV](v15/uv-faces.csv) ／ [変更6箱36面CSV](v15/uv-changed-faces.csv) ／ [刊行・検版記録](v15/publication-audit.md)。数値検査、図版・PDFの目視、固定コミット再取得の確認範囲は刊行記録で個別に扱う。採用確定・MOD実装は行わない。

## v14の比較履歴・v15の直接修正元

**01-01 v14：現在の等身・頭の大きさ・箱構成を保つ、顔8×8と全身整数UVの採用前比較。** 修正元は `538d232` のv13。男女の形状・小数寸法・関節支点を保持し、UVと塗り原本だけを更新した。

[比較PDF（A3縦24頁）](v14/review.pdf)は **2頁（顔8×8と透過レイヤー）→7・8頁（男女の全身試し塗り）**から。3・4頁は顔の3状態×3方向、5・6頁は全身の3状態×3方向、9・10頁は2/4/8m相当、11〜13頁は境界・細い面、14・15頁はテンプレートと共通ルール、16〜23頁は全336面台帳。

顔正面は8×8px、全身は必要な面と1px以上の余白を先に配置した **48×96px**。整数UVと1u＝1pxの密度は別条件として、全336面の実寸・割当px・伸縮を記録。男女×2姿勢×無地／チェック／試し塗りの12原本に、編集できる顔ベース・目・眉・口の8×8レイヤーを保存した。

[設計書](v14/design.md) ／ [共通UVルール](v14/common-uv-rules.md) ／ [12編集原本](v14/models/README.md) ／ [塗れるテンプレート](v14/templates/README.md) ／ [透過レイヤー](v14/layers/README.md) ／ [336面CSV](v14/uv-faces.csv) ／ [刊行監査](v14/publication-audit.md)。

形状保持・整数座標・画像内・非重複・最小1px余白・合成PNGを照合。公式Blockbenchのレイヤーメソッドで読込・保存・合成と1px編集を確認した。顔8:6と箱の展開切断部のチェック位相は例外として可視化し、肌色の境界と襟・袖口・裾の連続を確認。フルGUIインポート・MOD実機・採用確定は未実施。

## v13の比較履歴

**01-01 v13：v12から胴の横幅とUVだけを更新した採用前比較。** 男性の胴5.9→5.3u／腰5.5u、女性の胴5.7→5.1u／腰5.3u。腰より左右各0.1u細くする。胴の高さ・奥行き、腰・太もも・女性胸・腕・手はv12を保持。

[比較PDF（A3縦23頁）](v13/review.pdf)は **2頁（男性の胴幅）→3頁（女性の胴幅）**から。4・5頁は全身の無地/1pxチェック、6・7頁は腰、8・9頁は左右の手、10頁はピクセルの端数、11〜14頁はUV展開、15〜22頁は全336面の寸法・画素数・UV範囲、23頁は出典・原本。

1m＝16u・1u＝1px。Box配置の面別UVと64×64pxの無地・1pxチェック画像を原本に内蔵。形状・姿勢の原本4点（男女×2姿勢）を表示違いで保存した計8ファイル、比較図8枚、全56箱・重複を除く336面の台帳を回収した。指・首の短辺1u未満は128面として記録し、丸めや局所的な高解像度化は行わない。[設計書](v13/design.md) ／ [編集原本一覧](v13/models/README.md) ／ [UV図](v13/uv/README.md) ／ [全336面CSV](v13/uv-faces.csv)。

設計時の修正元はGitHub `68b182958adf3c4fba3b974786761c19cfea1fc6` のv12原本4点。[修正元](v13/source-register.md)。今回は前作業環境の検版済み23頁版を再生成せず回収し、**GitHub保存・固定コミット再取得確認済み（資料保存点 `4753a39`）**。保存対象PDFはSHA-256 `e30dd52a…`、元の目視検版PDF `1a00f52b…` と全23頁の描画・テキストが一致する既存の可逆圧縮版。[回収記録](v13/recovery-checkpoint.md) ／ [刊行・検版記録](v13/publication-audit.md)。形状保持・実UV・内蔵画像も再確認済み。採用はレビュー待ち。

| 版／区分 | 内容 | 入口 |
|---|---|---|
| v17 現在の採用前比較 | 女性の左右前腕だけを約1.904762×1.809524uへ。男性の幅・厚みの比率を参照し、上腕・長さ・中心・支点・手を保持 | [7頁PDF](v17/review.pdf)、[設計書](v17/design.md)、[女性6原本と男性参照](v17/models/README.md)、[図版](v17/figures/)、[変更UV8面](v17/uv-changed-faces.csv) |
| v16 比較履歴・v17の直接修正元 | 男女の胴の奥行きだけを男性2.2u／女性2.0uへ。腰・中心・幅・高さを保持し、無地の真横・斜めで比較 | [7頁PDF](v16/review.pdf)、[設計書](v16/design.md)、[12原本](v16/models/README.md)、[図版](v16/figures/)、[変更8面](v16/uv-changed-faces.csv) |
| v15 比較履歴・v16の直接修正元 | 男性掌を前腕断面へ、女性胸郭・胴を各0.2u絞り胸各3.1u。無地とUV診断、顔8×8は空欄 | [14頁PDF](v15/review.pdf)、[設計書](v15/design.md)、[12原本](v15/models/README.md)、[図版](v15/figures/)、[変更36面](v15/uv-changed-faces.csv) |
| v14 比較履歴・v15の直接修正元 | 造形を保持。顔正面8×8、全身48×96整数UV・最小1px余白、透過レイヤーと仮服 | [24頁PDF](v14/review.pdf)、[設計](v14/design.md)、[12原本](v14/models/README.md)、[テンプレート](v14/templates/README.md)、[共通ルール](v14/common-uv-rules.md) |
| v13 比較履歴・v14の直接修正元 | v12から胴X幅だけ縮小。全336面を1u=1pxのBox配置へ。小数の面・腰1.5u・指の制約を明記 | [PDF23頁](v13/review.pdf)、[設計書](v13/design.md)、[4原本・8表示ファイル](v13/models/README.md)、[8比較図](v13/figures/)、[UV展開](v13/uv/README.md)、[全336面CSV](v13/uv-faces.csv)、[刊行監査](v13/publication-audit.md) |
| v12 比較履歴・v13の直接修正元 | v11から胴の短縮と太ももの同量延長、胴・腰の段差、女性胸各3.2u、腕関節間50：50 | [設計書](v12/design.md)、[PDF](v12/review.pdf)、[4編集原本](v12/models/)、[全変更箱CSV](v12/changed-boxes.csv)、[刊行監査](v12/publication-audit.md) |
| v12 原本由来画像12枚 | 全身3方向・黒輪郭、胴腰と太ももの延長、女性胸、男女の腕、左右の開き手、概要 | [男性全身](v12/figures/B-M2-full-body-comparison.png)、[女性全身](v12/figures/B-F2-full-body-comparison.png)、[男性黒輪郭](v12/figures/B-M2-silhouette-comparison.png)、[女性黒輪郭](v12/figures/B-F2-silhouette-comparison.png)、[男性胴腰腿](v12/figures/B-M2-pelvis-comparison.png)、[女性胴腰腿](v12/figures/B-F2-pelvis-comparison.png)、[女性胸](v12/figures/B-F2-torso-comparison.png)、[男性腕](v12/figures/B-M2-arms-comparison.png)、[女性腕](v12/figures/B-F2-arms-comparison.png)、[男性両手](v12/figures/B-M2-open-hands-comparison.png)、[女性両手](v12/figures/B-F2-open-hands-comparison.png)、[概要](v12/figures/v12-overview.png) |
| v11 比較履歴・v12の直接修正元 | v10から腰だけの縮小と女性胸の出幅を調整。反映済みの肩・腕脚・指は維持 | [設計書](v11/design.md)、[PDF](v11/review.pdf)、[4編集原本](v11/models/)、[全変更箱CSV](v11/changed-boxes.csv)、[刊行監査](v11/publication-audit.md) |
| v11 原本由来画像11枚 | 全身3方向・黒輪郭、開き手と男性腕の保持、女性胴体、男女別の腰接合、概要 | [男性全身](v11/figures/B-M2-full-body-comparison.png)、[女性全身](v11/figures/B-F2-full-body-comparison.png)、[男性黒輪郭](v11/figures/B-M2-silhouette-comparison.png)、[女性黒輪郭](v11/figures/B-F2-silhouette-comparison.png)、[男性の両手](v11/figures/B-M2-open-hands-comparison.png)、[女性の両手](v11/figures/B-F2-open-hands-comparison.png)、[女性胴体](v11/figures/B-F2-torso-comparison.png)、[男性腕](v11/figures/B-M2-arms-comparison.png)、[男性腰接合](v11/figures/B-M2-pelvis-comparison.png)、[女性腰接合](v11/figures/B-F2-pelvis-comparison.png)、[概要](v11/figures/v11-overview.png) |
| v10 比較履歴・v11の直接修正元 | v09から腰・指・腕、女性胸とくびれを調整 | [設計書](v10/design.md)、[PDF](v10/review.pdf)、[4編集原本](v10/models/)、[全変更箱CSV](v10/changed-boxes.csv)、[刊行監査](v10/publication-audit.md) |
| v10 原本由来画像10枚 | 全身3方向・黒輪郭、男女左右の開き手、女性胴体、男性腕、腰接合、概要 | [男性全身](v10/figures/B-M2-full-body-comparison.png)、[女性全身](v10/figures/B-F2-full-body-comparison.png)、[黒輪郭男性](v10/figures/B-M2-silhouette-comparison.png)、[女性](v10/figures/B-F2-silhouette-comparison.png)、[男性の両手](v10/figures/B-M2-open-hands-comparison.png)、[女性の両手](v10/figures/B-F2-open-hands-comparison.png)、[女性胴体](v10/figures/B-F2-torso-comparison.png)、[男性腕](v10/figures/B-M2-arms-comparison.png)、[腰接合](v10/figures/pelvis-roots-comparison.png)、[概要](v10/figures/v10-overview.png) |
| v09 比較履歴・v10の直接修正元 | v08 Bから肩+0.6u、腕+0.4u、腕・脚48：52、女性胸X-35° | [設計書](v09/design.md)、[PDF](v09/review.pdf)、[4編集原本](v09/models/)、[刊行監査](v09/publication-audit.md) |
| v09 原本由来画像8枚 | 男女の全身3方向と黒輪郭、肩腕・腰脚・女性胸・概要 | [男性全身](v09/figures/B-M2-full-body-comparison.png)、[女性全身](v09/figures/B-F2-full-body-comparison.png)、[男性黒輪郭](v09/figures/B-M2-silhouette-comparison.png)、[女性黒輪郭](v09/figures/B-F2-silhouette-comparison.png)、[肩腕](v09/figures/shoulders-arms-comparison.png)、[腰脚](v09/figures/pelvis-legs-comparison.png)、[女性胸](v09/figures/B-F2-chest-comparison.png)、[概要](v09/figures/v09-overview.png) |
| v08 比較履歴・v09のB修正元 | Aは手首と掌の断面・掌指長、BはAと同じ手＋膝0.5u上げ | [設計書](v08/design.md)、[PDF](v08/review.pdf)、[8編集原本](v08/models/)、[刊行監査](v08/publication-audit.md) |
| v08 原本由来画像9枚 | 男女の全身v07／A／B、膝、開き手、自然手、概要 | [男性全身](v08/figures/B-M2-full-body-comparison.png)、[女性全身](v08/figures/B-F2-full-body-comparison.png)、[男性膝](v08/figures/B-M2-knees-comparison.png)、[女性膝](v08/figures/B-F2-knees-comparison.png)、[男性開き手](v08/figures/B-M2-open-hands.png)、[女性開き手](v08/figures/B-F2-open-hands.png)、[男性自然手](v08/figures/B-M2-relaxed-hands.png)、[女性自然手](v08/figures/B-F2-relaxed-hands.png)、[概要](v08/figures/v08-overview.png) |
| v07 比較履歴・採用前ラフ | 等長の扇状開き手、掌幅、親指の開き、同じ箱構成の自然な静止手 | [設計書](v07/design.md)、[PDF](v07/review.pdf)、[8編集原本](v07/models/)、[刊行監査](v07/publication-audit.md) |
| v07 原本由来画像10枚 | 男女左右4手のv06／開き手／自然手、下ろした手、全身、等長／長さ差 | [男性右](v07/figures/B-M2-hand-R-comparison.png)、[男性左](v07/figures/B-M2-hand-L-comparison.png)、[女性右](v07/figures/B-F2-hand-R-comparison.png)、[女性左](v07/figures/B-F2-hand-L-comparison.png)、[男性下ろし](v07/figures/B-M2-relaxed-down.png)、[女性下ろし](v07/figures/B-F2-relaxed-down.png)、[全身](v07/figures/full-body-comparison.png)、[概要](v07/figures/v07-overview.png)、[男性長さ差](v07/figures/B-M2-length-trial.png)、[女性長さ差](v07/figures/B-F2-length-trial.png) |
| v06 比較履歴・採用前ラフ | 腰1.5u、上端+0.4u、太ももの接合と前後面一致、女性胸の付け根固定回転 | [設計書](v06/design.md)、[PDF](v06/review.pdf)、[男性モデル](v06/models/LifeRP_B-M2_plain_base_v06.bbmodel)、[女性モデル](v06/models/LifeRP_B-F2_plain_base_v06.bbmodel) |
| v06 原本由来画像7枚 | 同縮尺の全身前後、腰と脚、腰腿の前後面、女性胸、指順維持 | [男性](v06/figures/B-M2-before-after.png)、[女性](v06/figures/B-F2-before-after.png)、[腰脚](v06/figures/pelvis-legs-before-after.png)、[奥行き](v06/figures/pelvis-thigh-depth-before-after.png)、[女性胸](v06/figures/B-F2-chest-before-after.png)、[4手](v06/figures/hands-preserved.png)、[全体](v06/figures/v06-overview.png) |
| v05 比較履歴 | 腰の上端を固定して高さ−0.8u。女性の胸の実中心+0.4u、正面法線を下向き10°。名前・UUIDを保つ指の実箱移動で指順を修正 | [設計書](v05/design.md)、[PDF](v05/review.pdf)、[男性モデル](v05/models/LifeRP_B-M2_plain_base_v05.bbmodel)、[女性モデル](v05/models/LifeRP_B-F2_plain_base_v05.bbmodel) |
| v05 モデル由来画像7枚（履歴） | 全身前後、腰と脚、女性の胸、左右の指名と実配置 | [男性前後](v05/figures/B-M2-before-after.png)、[女性前後](v05/figures/B-F2-before-after.png)、[腰脚](v05/figures/pelvis-legs-before-after.png)、[女性胸](v05/figures/B-F2-chest-before-after.png)、[男性両手](v05/figures/B-M2-hands-before-after.png)、[女性両手](v05/figures/B-F2-hands-before-after.png)、[全体](v05/figures/v05-overview.png) |
| v04 比較履歴・指順不一致 | 腰を0.8u上げ、胴を下から短縮。親指は上だが隣は小指で、指の並びが要求と不一致 | [回収と訂正](v04/recovery-review.md)、[設計書](v04/design.md)、[PDF](v04/review.pdf)、[男性モデル](v04/models/LifeRP_B-M2_plain_base_v04.bbmodel)、[女性モデル](v04/models/LifeRP_B-F2_plain_base_v04.bbmodel) |
| v04 モデル由来画像（履歴） | 共通Tポーズの正面・真横、左右両手の正面・斜め、腰と胴・脚の接合 | [男性前後](v04/figures/B-M2-before-after.png)、[女性前後](v04/figures/B-F2-before-after.png)、[男性両手](v04/figures/B-M2-hands-before-after.png)、[女性両手](v04/figures/B-F2-hands-before-after.png)、[腰胴接合](v04/figures/torso-before-after.png)、[全体](v04/figures/v04-overview.png) |
| v03 比較履歴 | 胴腰と末端の厚み差、親指の近位移動を比較した前回ラフ。配下のファイルは変更しない | [設計書](v03/design.md)、[PDF](v03/review.pdf)、[男性モデル](v03/models/LifeRP_B-M2_plain_base_v03.bbmodel)、[女性モデル](v03/models/LifeRP_B-F2_plain_base_v03.bbmodel)、[刊行・再取得記録](v03/publication-audit.md) |
| v03 モデル由来画像（履歴） | 共通Tポーズの正面・真横・斜め前、胴体、腕脚、手首と親指 | [男性前後](v03/figures/B-M2-before-after.png)、[女性前後](v03/figures/B-F2-before-after.png)、[胸胴腰](v03/figures/torso-before-after.png)、[腕脚](v03/figures/limbs-before-after.png)、[親指](v03/figures/hand-before-after.png)、[全体](v03/figures/v03-overview.png) |
| v02 比較履歴 | 胴延長・立方体腰縮小・腕55:45のラフ。配下のファイルは変更しない | [設計書](v02/design.md)、[PDF](v02/review.pdf)、[男性モデル](v02/models/LifeRP_B-M2_plain_base_v02.bbmodel)、[女性モデル](v02/models/LifeRP_B-F2_plain_base_v02.bbmodel)、[刊行・再取得記録](v02/publication-audit.md) |
| v01 初期履歴 | 前回提出の原本と確認画像を変更せず保持 | [v01記録](v01/README.md)、[男性モデル](v01/models/LifeRP_B-M2_plain_base.bbmodel)、[女性モデル](v01/models/LifeRP_B-F2_plain_base.bbmodel) |
| 元B案／参照資料 | 輪郭参考で、今回の編集原本や採用図ではない | [元B案台帳](references/source-register.md)、[男性](references/B-M2-original.png)、[女性](references/B-F2-original.png)、[v05修正元の区別](v05/source-register.md)、[v04の出典履歴](v04/source-register.md) |
| 従来の成人15案 | 既存30頁版と旧編集原本を維持した比較履歴 | [01-01索引](../../README.md)、[既存30頁PDF](../../review.pdf) |

## v12の編集原本と確認範囲（比較履歴）

以下はv12当時の記録。現行v17は冒頭の原本一覧・UV資料を参照する。

直接の修正元はGitHub `main` の `a975d880d90d763bf01179d1d96b00afae0843ad` にあるv11の4原本。資料保存点 `1dde281166e7c8d19a17de320b2a771f898b412f` と同じバイト列の原本を引き継ぐ。[修正元とハッシュ](v12/source-register.md) ／ [v12当時の統合指示](v12/request.md)。

| 姿勢・用途 | 男性 B-M2 | 女性 B-F2 |
|---|---|---|
| 開き手・Tポーズ | [open](v12/models/LifeRP_B-M2_open_v12.bbmodel) | [open](v12/models/LifeRP_B-F2_open_v12.bbmodel) |
| 腕を下ろした自然手 | [relaxed_down](v12/models/LifeRP_B-M2_relaxed_down_v12.bbmodel) | [relaxed_down](v12/models/LifeRP_B-F2_relaxed_down_v12.bbmodel) |

男性27箱・女性29箱。胴は男性4.2→3.2u、女性4.0→3.0u。太ももは男性5.808→6.808u、女性5.568→6.568u。腰高さ1.5u、膝・すね・足裏・全高、太ももの太さは固定する。腰の幅・奥行きはv11の縮小済み寸法を維持し、Y位置だけ1.0u上げる。胴と腰の幅・奥行きの段差は各片側0.2u。[設計書](v12/design.md) ／ [全変更箱CSV](v12/changed-boxes.csv)。

女性胸は胸郭幅6.4uに対して左右各3.2u立方体。腕は男女共通の関節間50：50とし、上腕箱の肩側0.3uを含めた実長比は別に示す。男女の腕の太さ、短い掌・長い指・太化済み断面・5本の隙間・親指支点はv11を保持する。

v12は編集原本4点・図版12枚・比較PDF15頁。4原本の静止形状・保持条件を独立確認し、図版12枚とPDF全15頁の目視検版を完了した。資料保存点 `4fa7ea3` の全47ファイルをGitHubから独立取得し、保存前とのハッシュ一致、4原本・12図版の読込、PDF全15頁の再描画一致を確認した。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [数値監査](v12/numeric-audit.json) ／ [描画台帳](v12/render-manifest.json) ／ [刊行監査](v12/publication-audit.md) ／ [他設計の扱い](v12/phase-impact.md)。

## v11の編集原本と確認範囲（比較履歴）

直接の修正元はGitHub `main` の `61f2b4157f65b115e97ca88641de1cfca6c350f1` にあるv10の4原本。資料保存点 `5ef55fee2f1766735a35f7d668ff71ba01552270` と同一の原本を引き継ぐ。[修正元とハッシュ](v11/source-register.md) ／ [統合指示](v11/request.md)。

| 姿勢・用途 | 男性 B-M2 | 女性 B-F2 |
|---|---|---|
| 開き手・Tポーズ | [open](v11/models/LifeRP_B-M2_open_v11.bbmodel) | [open](v11/models/LifeRP_B-F2_open_v11.bbmodel) |
| 腕を下ろした自然手 | [relaxed_down](v11/models/LifeRP_B-M2_relaxed_down_v11.bbmodel) | [relaxed_down](v11/models/LifeRP_B-F2_relaxed_down_v11.bbmodel) |

男性27箱・女性29箱。腰の幅×高さ×奥行きは男性5.9×1.5×2.8→5.5×1.5×2.4u、女性5.7×1.5×2.6→5.3×1.5×2.2u。腰のY位置・高さ・支点と太ももを保ち、接合に段差を残す。v10の太ももは男性各2.75u・女性各2.65u幅のままで、v09の幅へ戻さない。

女性胸は2.1u立方体・X=-35°を維持し、箱と支点をZ方向へ+0.8u移動する。胸郭からの前への出幅は1.622475→0.822475u。女性胴幅5.0uと胸郭を保持し、胴をさらに絞らない。肩、腕脚比率、指、男女の上腕と男性前腕はv09・v10の反映を維持。[設計書](v11/design.md) ／ [全変更箱CSV](v11/changed-boxes.csv)。

v11は原本4点・図版11枚・PDF14頁。独立数値確認468項目・失敗0、図版11枚とPDF全14頁の目視検版を完了。資料保存点 `1dde281` の全41ファイルをGitHubから独立取得し、全バイトとPDF全14頁の再描画結果が一致。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [数値監査](v11/numeric-audit.json) ／ [描画台帳](v11/render-manifest.json) ／ [刊行監査](v11/publication-audit.md) ／ [他設計の扱い](v11/phase-impact.md)。

## v10の編集原本と確認範囲（比較履歴）

直接の修正元はGitHub `main` の `02b3a24b02d5978a0372fe6106a66d7391708e2e` にあるv09の4原本。[修正元とハッシュ](v10/source-register.md)。

| 姿勢・用途 | 男性 B-M2 | 女性 B-F2 |
|---|---|---|
| 開き手・Tポーズ | [open](v10/models/LifeRP_B-M2_open_v10.bbmodel) | [open](v10/models/LifeRP_B-F2_open_v10.bbmodel) |
| 腕を下ろした自然手 | [relaxed_down](v10/models/LifeRP_B-M2_relaxed_down_v10.bbmodel) | [relaxed_down](v10/models/LifeRP_B-F2_relaxed_down_v10.bbmodel) |

男性27箱・女性29箱の構成を維持。腰幅は男性6.4→5.9u、女性6.2→5.7u。太ももは外側面だけ連動する。女性は胸2.4→2.1u、胴幅4.6→5.0u。腕と指の全変更寸法は[設計書](v10/design.md)・[70行のCSV](v10/changed-boxes.csv)へ記録。全要素の支点・回転と腕脚の長さを保持する。

原本4点の独立数値確認496項目・失敗0。図版10枚・PDF全13頁の目視検版を完了。資料保存点 `5ef55fe` の全39ファイルをGitHubから独立取得し、原本・図版・PDFのバイト一致と全13頁の再描画を確認済み。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [数値監査](v10/numeric-audit.json) ／ [描画台帳](v10/render-manifest.json) ／ [刊行監査](v10/publication-audit.md) ／ [他設計の扱い](v10/phase-impact.md)。

## v09の編集原本と確認範囲（比較履歴）

修正元は固定コミット `06d856dacf779cb2b1ab2909248f477d5ad7f274` のv08 B。男女それぞれの開き手と自然手から直接修正する。[修正元とハッシュ](v09/source-register.md)。

| 姿勢・用途 | 男性 B-M2 | 女性 B-F2 |
|---|---|---|
| 開き手・Tポーズ | [open](v09/models/LifeRP_B-M2_open_v09.bbmodel) | [open](v09/models/LifeRP_B-F2_open_v09.bbmodel) |
| 腕を下ろした自然手 | [relaxed_down](v09/models/LifeRP_B-M2_relaxed_down_v09.bbmodel) | [relaxed_down](v09/models/LifeRP_B-F2_relaxed_down_v09.bbmodel) |

男性27箱・女性29箱。手は同姿勢のv08 Bから剛体移動だけで引き継ぎ、形・5指・親指支点を保持する。腰・足・全高と腰腿の奥行きを固定し、膝を男性+1.192u・女性+1.132u上げる。女性胸は左右2.4u立方体の付け根を固定してX-20°→-35°。肩・腕の軸長と箱長を含む[実測の定義](v09/design.md)を参照する。

[数値監査](v09/numeric-audit.json) ／ [描画台帳](v09/render-manifest.json) ／ [保持監査](v09/preservation-audit.json) ／ [刊行監査](v09/publication-audit.md) ／ [他設計の扱い](v09/phase-impact.md)。原本4点の独立数値検査は2,382項目合格・失敗0。図版8枚・PDF全10頁の目視検版を完了。前チャットの最終成果を回収し、同じPDF全10頁を再検版済み。回収保存点 `69cbfc7` の全39ファイルをGitHubから再取得し、バイト一致を確認。原本4点の読込とPDF全10頁の再描画も確認済み。Blockbench実開きは未確認。形・比率の採用は未確定。

## v08の編集原本と確認範囲（比較履歴）

成果保存点は [`51076f1`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/51076f11d6cacfdebd928c0f8fbeff8d58a6840a/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md)。[固定版PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/51076f11d6cacfdebd928c0f8fbeff8d58a6840a/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/review.pdf)と原本8点を含む41ファイルを新規再取得し、同一性と読込を確認した。[再取得記録](v08/proof/fixed-commit-reopen.json)。

| 案・姿勢 | 男性 B-M2 | 女性 B-F2 |
|---|---|---|
| A・開き手Tポーズ | [A open](v08/models/LifeRP_B-M2_A_open_v08.bbmodel) | [A open](v08/models/LifeRP_B-F2_A_open_v08.bbmodel) |
| A・腕を下ろした自然手 | [A relaxed down](v08/models/LifeRP_B-M2_A_relaxed_down_v08.bbmodel) | [A relaxed down](v08/models/LifeRP_B-F2_A_relaxed_down_v08.bbmodel) |
| B・開き手Tポーズ | [B open](v08/models/LifeRP_B-M2_B_open_v08.bbmodel) | [B open](v08/models/LifeRP_B-F2_B_open_v08.bbmodel) |
| B・腕を下ろした自然手 | [B relaxed down](v08/models/LifeRP_B-M2_B_relaxed_down_v08.bbmodel) | [B relaxed down](v08/models/LifeRP_B-F2_B_relaxed_down_v08.bbmodel) |

男性27箱・女性29箱、掌1箱・各指1箱、片脚3箱を保持する。A・Bの手は同じ。v07の長さ差追加案は未採用で引き継がず、4指は等長。寸法、自然手の親指の干渉回避、手首先端の測定方法は[v08設計書](v08/design.md)へ記録する。

[数値監査](v08/numeric-audit.json) ／ [描画台帳](v08/render-manifest.json) ／ [保持監査](v08/preservation-audit.json) ／ [刊行監査](v08/publication-audit.md) ／ [修正元](v08/source-register.md) ／ [他設計の扱い](v08/phase-impact.md)。原本8点の独立検査1,256項目合格・失敗0。図版9枚・PDF全11頁の目視検版：確認済み。固定コミット `51076f1` の41ファイルを再取得し、同一性と読込を確認済み。[再取得記録](v08/proof/fixed-commit-reopen.json)。 **Blockbench実開き未確認。** A・Bとも採用はレビュー待ち。v07全配下とそれ以前は保持する。

## v07の編集原本と確認範囲（比較履歴）

成果保存点は [`002fc712`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/002fc712048fc54db1d732f6c8ddf4e009fe6804/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md)。[固定版PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/002fc712048fc54db1d732f6c8ddf4e009fe6804/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/review.pdf)と原本8点を含む42ファイルを再取得し、同一性と読込を確認した。[再取得記録](v07/proof/fixed-commit-reopen.json)。

| 役割 | 男性 B-M2 | 女性 B-F2 |
|---|---|---|
| 基準の開き手・Tポーズ | [open](v07/models/LifeRP_B-M2_open_v07.bbmodel) | [open](v07/models/LifeRP_B-F2_open_v07.bbmodel) |
| 自然手の形を同じ向きで比較 | [relaxed_local](v07/models/LifeRP_B-M2_relaxed_local_v07.bbmodel) | [relaxed_local](v07/models/LifeRP_B-F2_relaxed_local_v07.bbmodel) |
| 腕を下ろした静止姿勢 | [relaxed_down](v07/models/LifeRP_B-M2_relaxed_down_v07.bbmodel) | [relaxed_down](v07/models/LifeRP_B-F2_relaxed_down_v07.bbmodel) |
| 長さ差の追加比較・開き手 | [open_length_trial](v07/models/LifeRP_B-M2_open_length_trial_v07.bbmodel) | [open_length_trial](v07/models/LifeRP_B-F2_open_length_trial_v07.bbmodel) |

掌1箱＋5指各1箱のまま、根元を掌につなぎ、指名・UUID・左右の鏡像を保持する。基準は等長。等長案の先行目視で櫛状の印象が残ったため、中指をわずかに長く・小指を少し短くした比較専用案を追加した。長さ差は未採用。寸法と角度、補助姿勢の定義は[v07設計書](v07/design.md)を参照する。

[数値監査](v07/numeric-audit.json) ／ [描画台帳](v07/render-manifest.json) ／ [刊行監査](v07/publication-audit.md) ／ [修正元](v07/source-register.md) ／ [保持照合](v07/preservation-audit.json) ／ [他設計の扱い](v07/phase-impact.md)。原本8点の独立検査644項目合格。図版10枚・PDF全12頁の目視検版：確認済み。固定コミット `002fc712` からの再取得・読込：確認済み。[再取得記録](v07/proof/fixed-commit-reopen.json)。 **Blockbench実開き未確認。** 採用はレビュー待ち。v06以前はそのまま保持する。

## v06で変更したこと（比較履歴）

腰は男性6.4×1.5×2.8u、女性6.2×1.5×2.6u。上端／下端は男性14.8／13.3u、女性14.2／12.7u。胴を下から0.4u短縮し、太もも上端を男性1.1u・女性0.9u延長。太ももの前後面は男性Z=-1.4／+1.4、女性Z=-1.3／+1.3で腰と同位置。太ももの横幅、胸郭、膝、足裏、全高、片脚3箱は維持する。

女性胸はfrom/to/originをv05と同じにして、X回転のみ-10°→-20°。付け根の背面中心は固定され、前面中心Yが約0.4041u下がる。左右の2.4u立方体・胸郭との接続を維持。男女の指・掌・腕はv05と完全一致し、4手の正しい指順を引き継ぐ。[詳細](v06/design.md) ／ [修正元](v06/source-register.md)。

## v06の確認範囲

[独立数値監査](v06/numeric-audit.json) ／ [独立検査器](v06/tools/verify_models.py) ／ [測定値](v06/metrics.json) ／ [描画台帳](v06/render-manifest.json) ／ [刊行監査](v06/publication-audit.md) ／ [全26設計＋5実装の扱い](v06/phase-impact.md)。原本の独立検査364項目合格。図版7枚・PDF全10頁の目視検版：確認済み。固定コミット再取得：未実施。 **Blockbench実開き未確認。** 採用はレビュー待ち。v05配下の原本・図版・PDF・検証記録と、それ以前を変更しない。

## v06の再現

このディレクトリで実行する。再生成はv06出力を更新するため、寸法を試す場合は別の作業コピーを使う。v05以前は入力・履歴として保持する。

```sh
python v06/tools/revise_models.py
python v06/tools/verify_models.py
blender -b --python v06/tools/render_revision.py -- --output /tmp/liferp-b-base-render-v06
python v06/tools/compose_figures.py --input /tmp/liferp-b-base-render-v06
python v06/tools/build_review.py --proof-dir /tmp/liferp-b-base-v06-pdf-proof
```

## v05で変更したこと（比較履歴）

腰の上端・幅・奥行き・支点を固定し、下端だけを0.8u上げて高さを男性3.0→2.2u、女性2.8→2.0uにする。太ももの上端と付け根支点を同量延長し、腰との隙間は左右とも0u。胴の高さ4.6u／4.4u、膝と足裏、全高、片脚3箱構成はv04のまま。

女性の胸の2.4u立方体は実中心Yを0.4u上げ、X回転+20°→−10°にして正面法線を下向き10°にする。背面支点X・Zと胸郭を固定。実中心の上げ幅と支点Yの移動約1.018802uは別値として記録する。胸郭との接続は回転箱の分離軸検査と実交差体積で確認した。男性胸郭は変更しない。

手は親指・掌・前腕を維持し、各指の名前・UUIDを保って箱本体と支点を移動。男女左右とも上から **親指→人差し指→中指→薬指→小指** にする。指の等長・平行、左右鏡像を維持する。変更箱は男性11、女性13。追加のポーズ変形はしない。[詳細寸法と移動量](v05/design.md) ／ [修正元](v05/source-register.md)。

## v05の確認範囲（履歴）

**独立数値検査324項目合格（男性152・女性172）。** 生成器・metricsを使わず保存JSONを再読込し、実箱頂点と支点、名前・UUID、厳密な変更対象、固定部位と接合を検査した。v04の逆順は不一致として検出し、v05の各指の実移動・正しい隣接順を確認する。[数値監査](v05/numeric-audit.json) ／ [独立検査器](v05/tools/verify_models.py) ／ [測定値](v05/metrics.json) ／ [描画記録](v05/render-manifest.json) ／ [刊行監査](v05/publication-audit.md) ／ [全26設計＋5実装の扱い](v05/phase-impact.md)。

図版7枚・PDF全10頁の目視検版：確認済み。固定コミットからの再取得・読込：確認済み。**Blockbench実開き未確認。** 具体寸法・胸の向き・指の配置・素体の採用はレビュー待ち。数値合格、新01全体の完成、可動リグ・動作・MOD実装の成立を同一視しない。v04配下の原本・画像・PDFと不合格/検版/再取得記録、v03以前を保持する。

## v05の再現（履歴）

このディレクトリで実行する。再生成はv05のファイルを更新するため別の作業コピーを使う。v04以前は入力・比較履歴として上書きしない。

```sh
python v05/tools/revise_models.py
python v05/tools/verify_models.py
blender -b --python v05/tools/render_revision.py -- --output /tmp/liferp-b-base-render-v05
python v05/tools/compose_figures.py --input /tmp/liferp-b-base-render-v05
python v05/tools/build_review.py --proof-dir /tmp/liferp-b-base-v05-pdf-proof
```

## v04で変更したこと（比較履歴・指順不一致）

胸と肩の位置を維持し、腰の箱全体を0.8u上へ移す。腰の横幅・高さ・奥行きは変えず、胸と腰の間の胴の下端だけを0.8u上げる。胴の高さは男性5.4→4.6u、女性5.2→4.4u。太ももの上端と付け根支点だけを腰に合わせ、膝・足裏の高さと脚3箱構成を保つ。

両手の親指の箱本体と支点を、掌の上側面の手首寄りへ移す。掌の世界Y中心面を基準に接続側を反転し、正面から左右とも親指全体が4指より上になる。掌・他4指・前腕の回転を変えず、親指は前腕に接触させず掌へ直接つなぐ。5指は等長・平行、左右は鏡像のまま。[詳細寸法と移動量](v04/design.md)。

v03とv04は保存済みの同じTポーズで比較する。胸・女性胸下の回転2立方体・腕の55:45・男女それぞれの体格を維持し、変更要素は各モデルの腰・胴・左右太もも・左右親指の6箱に限定した。0.8uや短縮後の寸法、親指の配置は採用前の試案。

## v04の確認範囲（履歴）

従来の数値検査は **390項目が当時の検査範囲内で合格**（男性190・女性200）。腰の寸法維持と上方移動、胴の下側からの短縮、膝と足裏の固定、掌上側の親指支点と接合、5指等長・平行、左右鏡像、全回転の維持を確認したが、指の隣接順序は検査していなかった。今回の原本再確認では男女左右4手の親指の隣が小指で、**要求全体は不合格**。[要求監査](v04/requirements-audit.json)と[検査スクリプト](v04/tools/audit_user_requirements.py)、[回収と訂正](v04/recovery-review.md)を参照する。同じモデルの箱と回転から図版を描画し、左右の手の拡大にも全身と同じ手・前腕端を使う。[従来の数値検査](v04/numeric-audit.json)、[寸法・掌相対座標](v04/metrics.json)、[レンダー記録](v04/render-manifest.json)、[刊行監査](v04/publication-audit.md)、[全26設計＋5実装の扱い](v04/phase-impact.md)。

6図版とPDF全8頁のレイアウト目視検版は合格。手の仕様の不合格とは別判定とする。PDF4→5頁は不一致の手の確認用として扱う。GitHub固定コミットからの再取得・読込は **確認済み**。v03の[固定版再取得記録](v03/proof/fixed-commit-reopen.json)は過去の比較履歴として保持し、v04の確認結果に流用しない。v03以前の原本・画像・PDF・共有の旧生成ツールは上書きしない。

**Blockbenchアプリ実開きは未確認。** JSON解析・数値検査・画像描画・GitHub取得とは別の確認項目。リグ、アニメーション、MOD実装、実機、採用判断は今回の対象外。他フェーズの未照合を残し、全体の影響照合を完了とは扱わない。

## v04の再現（履歴）

このディレクトリで次の順に実行する。v04の生成ファイルを更新するため、寸法を試す場合は別の作業コピーを使う。v03以前と元B案を上書きしない。

```sh
python v04/tools/revise_models.py
python v04/tools/verify_models.py
blender -b --python v04/tools/render_revision.py -- --output /tmp/liferp-b-base-render-v04
python v04/tools/compose_figures.py --input /tmp/liferp-b-base-render-v04
python v04/tools/build_review.py --proof-dir /tmp/liferp-b-base-v04-pdf-proof
```

使用環境と描画条件、入力原本SHAは[レンダー記録](v04/render-manifest.json)を参照する。数値の確認とアプリ実開きは独立して記録する。

## v03の比較履歴

腰の「3辺が等しい立方体」は取り消し、独立した横長・低い・薄い1箱にする。胸と胴の分離、女性胸下の回転2立方体、脚の3箱と各長さ、男女の体格差を維持。親指は箱本体と支点を掌基準で0.25u手首側へ移し、手首面からの根元距離を0.35u→0.10uにした。掌や他4指の相対形状は維持する。

v03の保存モデルは静止Tポーズ。v02原本はAポーズのまま保持し、比較時だけ腕と手の一式を剛体配置する。両版共通で肩を胸側面へ寄せ、上腕上辺と胸上辺を揃えるため、T姿勢で肩と胸に隙間を作らない。これは箱の寸法差とは別の比較姿勢の規則。[寸法と配置の定義](v03/design.md)。

### v03の確認範囲（履歴）

保存JSONの再読込による独立数値検査は**197項目合格**。同じモデルの箱と回転から図版を描画し、手の拡大は全身と同じ右手と前腕端を表示する。[数値検査](v03/numeric-audit.json)、[寸法・掌相対座標](v03/metrics.json)、[レンダー記録](v03/render-manifest.json)、[刊行監査](v03/publication-audit.md)、[全26設計＋5実装の扱い](v03/phase-impact.md)。

図版・PDFの目視検版と、保存後のGitHub固定URLからの再取得は刊行監査で別管理。v02の再取得結果をv03へ流用して確認済みとは扱わない。

**Blockbenchアプリ実開きは未確認。** 既存確認環境のWeb版でWebGL初期化エラーがあり、JSON解析・数値確認・画像描画・GitHub取得と区別する。可動リグ、アニメーション、MOD、実機、採用判断は今回の検証範囲に含めない。

### v03の再現（履歴）

このディレクトリで次の順に実行する。v03の生成ファイルを更新するため、寸法を試す場合は別の作業コピーを使う。v02、v01、元B案を上書きしない。

```sh
python v03/tools/revise_models.py
python v03/tools/verify_models.py
blender -b --python v03/tools/render_revision.py -- --output /tmp/liferp-b-base-render-v03
python v03/tools/compose_figures.py --input /tmp/liferp-b-base-render-v03
python v03/tools/build_review.py --proof-dir /tmp/liferp-b-base-v03-pdf-proof
```

使用環境はBlender 4.3.2、Python 3、NumPy、Pillow、PyMuPDF、fontTools、Noto Sans CJK JPの通常・太字。入力原本のSHAとカメラは[レンダー記録](v03/render-manifest.json)、保存物のSHAは[成果物台帳](v03/artifact-manifest.json)を参照。

## v02の再現（履歴）

以下はv02を再現する旧手順。共有の`tools/`は今回変更していない。v03の再現には上の専用手順を使う。


`tools/revise_models.py` は保存したv01を読み、v02の必要な差分だけを適用する。v01と元B案の画像は生成し直さない。再生成はこのディレクトリで、次の順に行う。v02のファイルを更新するため、寸法を試す場合は別の作業コピーを使う。

```sh
python tools/revise_models.py
python tools/verify_models.py
blender -b --python tools/render_revision.py -- --output /tmp/liferp-b-base-render-v02
python tools/compose_figures.py --input /tmp/liferp-b-base-render-v02
python tools/build_review.py --proof-dir /tmp/liferp-b-base-v02-pdf-proof
```

使用環境はBlender 4.3.2、Python 3、NumPy、Pillow、PyMuPDF、fontTools、Noto Sans CJK JPの通常・太字。レンダーの中間PNGは指定した一時ディレクトリに出力する。図版のカメラ・表示部位・入力原本SHAは[レンダー記録](v02/render-manifest.json)、保存する原本・図版・PDF・再生成スクリプトのSHAは[成果物台帳](v02/artifact-manifest.json)を参照。
