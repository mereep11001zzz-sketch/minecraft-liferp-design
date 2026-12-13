# 新01-01｜素体と体格差

**01-01「素体と体格差」設計完了・正式採用（2026-12-13 JST）。** 大きめは成人標準・LeanをB、薄い胸郭をA。女性の掌は前腕の手首側に合わせた修正版。[採用記録と固定原本](adoption-accepted-01-01.md)。次は01-02「関節と身体の接点」（未着手）。main・MOD実装は未変更。以下のレビューや未採用表記は各保存時点の履歴。

## 比較履歴｜大きめの高さ（採用前の記録）

[現行・A・Bの比較と35原本](adoption-height-review/README.md) ／ [2頁PDF](adoption-height-review/review.pdf) ／ [比較PNG](adoption-height-review/figures/p01.png?raw=1)

前への出幅1.580uを維持。Aは胸郭の底付近、Bは胴の上部の前まで。薄い胸郭はAのみ。35原本はBlockbench往復済み。掌は前版の修正を維持。最終採否は高さ案の外観判断待ち。

## 手首と大きめの最終差分

[差分索引](adoption-final-candidates/README.md) ／ [4頁PDF](adoption-final-candidates/review.pdf) ／ [掌の前後](adoption-final-candidates/figures/p01.png?raw=1) ／ [大きめ比較](adoption-final-candidates/figures/p02.png?raw=1)

女性の掌を前腕の接続面に合わせ、成人の大きめを3体格で追加。前回の16件を含め差分58件のBlockbench 5.2.4往復とUVを照合。既存原本を保持し、外観の最終判断・正式採用は未確定。

### 比較履歴｜01-01 全体の採否レビュー（当時の記録）

**現状は正式採用を見送り。** [画像付き判定一覧](adoption-review-01-01/README.md) ／ [日本語PDF 22頁](adoption-review-01-01/review.pdf) ／ [標準の脇・原本と位置候補](adoption-review-01-01/figures/p13.png?raw=1) ／ [薄胸・大きめの身構え](adoption-review-01-01/figures/p14.png?raw=1) ／ [実機309件](adoption-review-01-01/blockbench.md)

R2全体とR3の胸差分を照合し、Windows版Blockbench 5.2.4でR2必須96件・R3追加213件の別名保存と再読込を実施。旧版の未実施表示は各版の当時の記録。再保存には丸め差があるため元の編集原本を保持する。低身長側の既定4境界、標準の脇と薄胸大の交差は要修正。小さめD134の外観承認のみを継承し、位置候補・適用範囲と全体の採否は保留。01-02・MOD実装は未着手。

## 継承元の保存履歴｜FINAL-REVIEW-R2・当時の記録

**112測定ケース・64静止姿勢・候補とUV診断342原本・不成立診断9原本を結ぶ継承保存版。日本語PDFは100頁。必須のBlockbench実アプリ確認96件は全件未実施で、01-01最終レビューの完成ゲートは未通過。** 数値確認済み、外観要判断、入力不成立、必須未実施を別の状態として扱う。

男性B-M2 v16、女性B-F2 v17の非胸要素と確認済みv09の左右2立方体を保持する。[画像付きR1](final-review-r1/README.md)の92ケース（体格41＋年齢51）、38姿勢、270原本を再利用し、不足する年齢×身長×体格14ケース、胸6ケース、影響26姿勢と不成立例だけを追加した。**新規は76原本（候補72・不成立4）のみ**。342原本にはUV診断8点を含む。不成立9原本を候補と別に保存し、旧案や全モデルを一括で作り直していない。

[レビューPDF・100頁](final-review-r2/review.pdf) ／ [画像付き索引](final-review-r2/README.md) ／ [原本・入力・再現入口](final-review-r2/models/README.md) ／ [設計本文](final-review-r2/design.md) ／ [胸の変形規則](final-review-r2/bust-design.md) ／ [年齢の変形規則](final-review-r2/age-design.md) ／ [採否・必須残件](final-review-r2/decision-register.md)。最初は **2頁→28〜39頁→52〜53頁→64〜82頁→86頁→92頁→99頁**。

[112ケース台帳](final-review-r2/data/cases-combined.json) ／ [64静止姿勢](final-review-r2/data/postures-combined.json) ／ [寸法CSV](final-review-r2/data/measurements-combined.csv) ／ [完全精度・原本SHA](final-review-r2/data/measurements-combined.json) ／ [候補・不成立を分けた原本台帳](final-review-r2/data/model-manifest.json)。標準女性の身構え追加2°、低身長・薄胸の標準胸入力が通らない条件と別入力の成立候補、R1大きめの一辺・出幅・体積の違い、年齢×身長×体格の見え方を判断する。入力を裏で縮めず、標準原本は変更しない。

静的座高は106ケースで測定済み、乳児6ケースはN/A。標準男性16.7u・女性16.0uを[測定契約](final-review-r2/measurement-contract.md)と原本に結ぶ。服・家具・道具へ渡す静的値と、01-02で確認する動作・実接触を区別する。

[実アプリ対象96件](final-review-r2/data/application-checklist.json)は開く→別名保存→再読込の全フラグが未実施。JSON検査は実アプリ合格の代替としない。PDF全頁検版と固定コミット再取得の実施状態は[刊行・保存記録](final-review-r2/publication-audit.md)へ結ぶ。正式採用、mainへのマージ、01-02、MOD実装へは進めない。

### 継承元の保存履歴｜FINAL-REVIEW-R1

今回の照合起点はR1固定保存 `8e5c1b186dcb0016f8de5a17e5c9f615a20c761d`。[R1の索引・57頁PDF・原本](final-review-r1/README.md)と当時の採否は保持する。

**R1照合開始時の履歴：** 開始時に `main` の `7d661358c497f54c7fb5433826ce6929d6701178` と `work/bust-deformation-v05` の `471e2530b00ecc2ec90799af2d656a1cf8751254` を照合。v09形状の保存点は `0701b479e9e41881b4ba7f3ccac0145f36b6d7db`。後続は再取得記録で、形状を変更した版ではない。[固定入力の説明](final-review-r1/design.md#2-最初に照合した保存点)

## 比較履歴｜基準D1体の下側露出修正 v09（当時の記録）

以下は各保存時点の比較履歴。現在のレビュー対象は上記FINAL-REVIEW-R2で、履歴中の未展開・不許容・次の作業はその版に対する記録である。

**v08の基準D（v06 D-standardを保持）の複製1体だけを、角度と配置で修正したv09。正式採用なし・大小未展開。** 左右各1個の立方体とハの字、胸郭・胴を保ち、上下の白丸位置を胸郭内に収めた。下端余裕は **+0.020957u**。前へのふくらみと胴が奥へ引く輪郭は残るが、出幅は **17.89%減**（1.057233→0.868137u）。

[レビューPDF・A3横9頁](bust-cube-study/v09/review.pdf) ／ [索引・結果](bust-cube-study/v09/README.md) ／ [修正原本1体・比較原本](bust-cube-study/v09/models/README.md) ／ [設計と変更値](bust-cube-study/v09/design.md)。最初は **1頁→3・4頁→5頁→6頁**。真横・斜め下・断面を同じ縮尺で比較し、出幅の変化は8頁に記録した。01-01の比較設計までとし、MOD実装・01-02へ進まない。

## 比較履歴｜2立方体・角基準の形の差 v08（当時の記録）

**v06 D-standard（修正前）を見た目の基準として保持し、一辺・基準点・面方向から7代表点＋複合2点を比較したv08。正式採用なし。** 白丸はup/south共有辺と側面断面の交点。v06の辺全体は胸郭内だったため、標準原本はバイト保持。v07の前方移動DとUは比較履歴へ戻し、先端面の全面露出条件を撤回した。

[レビューPDF・A3横24頁](bust-cube-study/v08/review.pdf) ／ [索引・結果](bust-cube-study/v08/README.md) ／ [編集原本11点](bust-cube-study/v08/models/README.md) ／ [編集原本ZIP](bust-cube-study/v08/editable-models.zip) ／ [設計式と失敗位置](bust-cube-study/v08/design.md) ／ [刊行記録](bust-cube-study/v08/publication-audit.md)。最初は **2頁→4・5頁→6頁→8頁**。小ぶり・外寄り・小ぶり＋低めは比較条件に合格。大きめ・高め・低めの重み表現には外観不合格が残り、中央寄りと大きめ＋外寄りは幾何も不成立。不合格図と最初に崩れる条件を保存した。B-F2 v17・BODY-R5・旧版は保持し、MOD実装・01-02へ進まない。

## 比較履歴｜下向き配置比較 v07（当時の記録）

**下向き配置比較 v07：D-standard 1体だけを修正。トップ面の四隅・四辺・全面露出は通過、付け根に空きが残り総合不合格。正式採用なし。** 上向きは最新レビュー「形はとてもいい」を優先し、v06原本をそのまま見た目の基準に保持する。全サイズの接続合格とは扱わない。

[レビューPDF・A3横12頁](bust-cube-study/v07/review.pdf) ／ [索引と結果](bust-cube-study/v07/README.md) ／ [編集原本1体・比較用2原本](bust-cube-study/v07/models/README.md) ／ [設計と失敗位置](bust-cube-study/v07/design.md) ／ [刊行記録](bust-cube-study/v07/publication-audit.md)。最初は **3頁→4頁→5・6頁→8・9頁**。面の改善と接続の不成立を分け、標準が通っていないため大小・中間角度・Lean・薄い胸郭への新規展開を止めた。v06の上向き5点を含む12原本、B-F2 v17、BODY-R5は保持。MOD実装・正式採用・01-02へ進まない。

## 前の追加比較｜v06（当時の記録）

以下はv06・v07当時の記録。後続のv09の結果と、現在のFINAL-REVIEW-R2の設計・判定は冒頭からたどる。

**追加比較 BUST-SIZE-SHAPE v06：立方体一辺・ハの字の開き・トップ面の上下角を独立入力にした12例。全12例外観不合格・正式採用なし。** 胸郭接続などの数値の形状条件は4例通過・8例不通過。サイズは一辺で変更し、出幅は結果として測定する。サイズから角度への自動連動や選択式の型にはしない。寸法・角度は検証値で、採用値・許容範囲は未設定。

[レビューPDF・A3横17頁](bust-cube-study/v06/review.pdf) ／ [索引・結果](bust-cube-study/v06/README.md) ／ [編集原本12点](bust-cube-study/v06/models/) ／ [配置式と失敗記録](bust-cube-study/v06/design.md) ／ [独立幾何検査](bust-cube-study/v06/data/independent-geometry.json)。最初は **3頁 → 5・6頁 → 7〜10頁 → 15頁**。初回上下2例の外観不合格を受け、表示・非表示で胸郭の段と箱の露出を切り分け、指定の対照と薄い胸郭・Leanの背面診断に限定した。数値通過のU-standardにも胴前面方向の離隔0.485418uがあり、全面密着とは扱わない。B-F2 v17・BODY-R5の胸郭と胴を保持し、正式採用・MOD実装・01-02へ進めない。

## 前の追加比較｜BUST-DEFORMATION v05

**出幅・左右間隔・面の外向き／下向きを独立入力にし、ひとつの連続配置式で25点を比較。接続の数値条件は9点成立、全25点外観不合格・正式採用なし。** v04の後続保存を引き継ぐ。A・B・Cの選択、サイズから角度への自動連動は行わない。左右各1個の立方体と胴を保ち、成人女性の試作胸郭幅だけを調整した。0.64uは比較点で、標準値や上限ではない。

[レビューPDF・A3横16頁](bust-cube-study/v05/review.pdf) ／ [索引と成立範囲](bust-cube-study/v05/README.md) ／ [編集原本25点](bust-cube-study/v05/models/README.md) ／ [編集原本ZIP](bust-cube-study/v05/editable-models.zip) ／ [配置式](bust-cube-study/v05/design.md) ／ [刊行記録](bust-cube-study/v05/publication-audit.md)。最初は **3〜6頁 → 9・10頁 → 13〜15頁**。標準の外観合格範囲がないため、Lean・薄い胸郭の編集モデル派生と正式採用は停止。同一入力の数値転用18件、成立範囲と最初に破れる条件は記録した。

前の[v04・面の向き3例と4頁の不採用記録](bust-cube-study/v04/README.md)を保持する。標準B-F2 v17・BODY-R5・v04以前の比較版は上書きしない。

## 前の追加比較｜BUST-CONNECTION v03

**追加比較 BUST-CONNECTION v03：現行と候補の2体で、胸郭・バスト・胴の接続を比較。** B-F2 v17の胸郭・胴、出幅0.64u、測定直立と照明を固定した。候補は接続の幾何条件を満たすが、左右一続きの広い前面が残り、外観は未採用。下端を胸郭底辺へ揃える指定は撤回し、底面・段差と奥の隙間を分けて確認する。

[比較PDF・A3横8頁](bust-cube-study/v03/review.pdf) ／ [索引・結果と限界](bust-cube-study/v03/README.md) ／ [編集原本2体](bust-cube-study/v03/models/README.md) ／ [刊行記録](bust-cube-study/v03/publication-audit.md)。最初は **1頁 → 3頁 → 4・5頁**。現行の下端には微小な隙間を追加検出し、候補の断面と並べた。PDF検版結果は刊行記録参照。標準原本・BODY-R5・v02を保持し、サイズ差・離れ型・下がり型は外観レビュー前に展開しない。

## 前の追加比較｜BUST-PIVOT v02

**追加比較 BUST-PIVOT v02：バストの形態軸・胸郭内支点・薄い胸郭を比較した24頁版。自然な付け根の外観は未解決。** 保存済みv01の小さめ1体を引き継ぎ、見た目を保って支点を移した。27原本のうち幾何成立23、意図した失敗例4。装甲感が残るため外観合格は0件で、離れ＋下がりと小・標準・大の展開は行っていない。

[比較PDF・24頁](bust-cube-study/v02/review.pdf) ／ [索引・採否](bust-cube-study/v02/README.md) ／ [編集原本27点](bust-cube-study/v02/models/README.md) ／ [刊行記録](bust-cube-study/v02/publication-audit.md)。最初は **7〜10頁（R5・支点・間隔・高低）→14頁（支点の再試行）→19・21頁（独立表現の限界と採否）**。形の洗い出しは3〜6頁、Lean・薄い胸郭は15〜18・20頁。標準男女・BODY-R5・骨格・体格・姿勢原本は保持。01-02・MOD実装・正式採用へ進めない。

## 引継ぎ元｜小さめバストの立方体1体

**SMALL-CUBE-01：女性の標準胸郭・小さめ・測定直立だけを比較。** 左右各2.40uの立方体をX軸まわりに−15°回し、最前辺を水平に置いた。BODY-R5と同じ出幅0.64uの[正面・真横・斜め・断面の比較図と編集原本1体](bust-cube-study/v01/README.md)を確認する。標準B-F2・BODY-R5を保持した保存版。今回のv02はこの原本を引き継ぐ。

## 保存済みの設計基盤｜P01-01-BODY-R5

**P01-01-BODY-R5：付け根を保つ小さめ、正面で斜めに走る最前辺、男女3種ずつの骨格代表をまとめたレビュー反映版。正式採用はレビュー待ち。** 標準B-M2 v16・B-F2 v17、下腹の独立入力、保存姿勢とBODY-R4を保持。現行72体格の小さめ3ケースだけを更新し、69ケースは保存原本参照。骨格代表の図には入力値と実寸を分けて併記する。R5の追加比較20ケースと、影響する静止6姿勢を別に記録した。新原本は計75点。

[本版の索引](body-r5/README.md) ／ [設計書](body-r5/design.md) ／ [比較PDF・119頁](body-r5/review.pdf) ／ [編集原本](body-r5/models/README.md) ／ [測定契約](body-r5/measurement-contract.md)。最初は **6〜11頁（修正前後と辺の角度）→17・18頁（男性3骨格と肩）→26・27頁（女性3骨格と肩）→30〜32頁（出幅と中間角度）**。保存標準・大きめとの再比較は45〜50頁。

影響する新6姿勢は43・44頁。自然立ち・直立・胸張り・片足支持は静止確認済み。**前かがみ・身構えは同側上腕と交差するため、この新しい胸形状との組合せを不許容**とする。保存R4の不許容3件も解除していない。原本ハッシュ・全頁目視・固定コミット再取得は[刊行記録](body-r5/publication-audit.md)、受け渡し先は[影響確認](body-r5/phase-impact.md)。

前版の[BODY-R4・119頁と照合済み原本](body-r4/README.md)、[BODY-R3](body-r3/README.md)、[BODY-R2](body-r2/README.md)、[BODY-R1](body-r1/README.md)を保持。R5保存時点のモデルはBODY-R5のケース台帳が選び、R4の追加比較・保存姿勢は履歴参照を維持する。現在のレビュー対象と原本は冒頭のFINAL-REVIEW-R2を参照。正式採用・01-02・MOD実装・Codex起動には進めない。

## 作業履歴｜P01-01-COMP-R1の棚卸し

以下はBODY-R1着手前の記録。当時の未完事項・次の作業を残す。BODY-R5とv09を引き継いだ現在のレビュー対象は、冒頭のFINAL-REVIEW-R2を参照する。

**P01-01-COMP-R1：完成条件7項目と成人15案の棚卸しを整理。01-01全体は未完成。** 最新の標準候補は男性B-M2 v16・女性B-F2 v17で、採用未判定。旧成人15案は別系列の比較履歴として、11案を差分規則の再検証候補、4案を参考に分類した。最新2体の56箱×2姿勢＝112行の寸法と、336面の整数UVを読み取り照合した。

[完成条件・棚卸し索引](./completion/README.md) ／ [棚卸しPDF 10頁](./completion/review.pdf) ／ [成人15案の分類](./completion/adult-inventory.md) ／ [採否・未決事項](./completion/decision-register.md)。PDFは**1頁→2頁**から。新しい年齢・体格モデルは制作していない。年齢代表、範囲・組合せ上限、正式な目線・座高等の測定基準、最新原本での派生合格が残る。

**次の作業：** 標準候補2体と測定方法の採否、変形軸と範囲を決め、年齢代表と未確認の端・補間境界だけを比較する。静的座高が未設定の間も01-01は未完。関節軸・可動域・動作中の接触は01-02、肌・顔立ち・髪・服は02。

## 比較履歴｜女性の前腕の太さ v17・BODY-R1の女性原本

**01-01 v17：女性B-F2の左右前腕の断面だけを調整した採用前比較。** 修正元は `b42f7be` のv16。男性の「前腕÷上腕」を幅・厚みごとに測り、女性の上腕2.0×2.0uへ掛ける。女性の前腕は1.55×1.45uから**約1.904762×1.809524u**へ。上腕・腕長・前腕中心・支点・掌と指、胴の奥行きなどを引き継ぐ。男性B-M2は比率の参照のみ。

[比較PDF（A3縦7頁）](roughs/b-m2-b-f2/v17/review.pdf)は **2頁（女性の右腕）→3頁（女性の左腕）**から。無地グレーの正面・真横・斜めを同じ縮尺・照明で前後比較する。1頁は男性の参照と左右の実寸・比率、4頁は女性全身、5頁は肘・手首の接合、6頁はUV診断、7頁は変更UV・確認範囲・原本への案内。

女性×2姿勢×無地／チェック／1px線の6原本を追加し、男性はv16の6原本を参照する。女性の左右前腕でUV8面だけを調整し、全336面中の残る328面のUVを保持。面の実寸が変わるのは前腕の計12面。PNGは各24pxの未使用透明画素だけを補い、既存画素と顔8×8枠を保持する。

[設計書・寸法表](roughs/b-m2-b-f2/v17/design.md) ／ [女性6原本・男性参照](roughs/b-m2-b-f2/v17/models/README.md) ／ [比較図版](roughs/b-m2-b-f2/v17/figures/) ／ [全336面CSV](roughs/b-m2-b-f2/v17/uv-faces.csv) ／ [変更UV8面CSV](roughs/b-m2-b-f2/v17/uv-changed-faces.csv) ／ [刊行・検版記録](roughs/b-m2-b-f2/v17/publication-audit.md)。数値検査、全頁の目視、GitHub固定版の再取得は刊行記録で確認範囲を分ける。採用はレビュー待ち。

## 比較履歴｜男女の胴の奥行き v16・v17の直接修正元

**01-01 v16：男女とも胴の奥行きだけを調整した採用前比較。** 修正元は `a50db0b` のv15。胴は男性2.8→2.2u／女性2.6→2.0u、腰は男性2.4u／女性2.2uのまま。前後の中心を固定し、腹側・背中側を各0.3u内側へ入れる。胴の幅・高さと、v15の男性の掌・女性の胸郭などは引き継ぐ。

[比較PDF（A3縦7頁）](roughs/b-m2-b-f2/v16/review.pdf)は **2頁（男性の胴）→3頁（女性の胴）**から。無地グレーの真横・斜めを同じ縮尺・照明で前後比較する。4頁は男女の全身、5頁は接合断面、6頁はUV診断、7頁は変更UV・確認範囲・原本への案内。

男女×2姿勢×無地／チェック／1px線の12原本。UVは胴の東西・上下面だけ奥行きの割当を3→2pxへ縮め、残る328面・顔8×8枠・48×96px画像を保持する。全336面は男女の重複しない面数で、姿勢・表示違いを重複計上しない。

[設計書・寸法表](roughs/b-m2-b-f2/v16/design.md) ／ [12編集原本](roughs/b-m2-b-f2/v16/models/README.md) ／ [比較図版](roughs/b-m2-b-f2/v16/figures/) ／ [全336面CSV](roughs/b-m2-b-f2/v16/uv-faces.csv) ／ [変更8面CSV](roughs/b-m2-b-f2/v16/uv-changed-faces.csv) ／ [刊行・検版記録](roughs/b-m2-b-f2/v16/publication-audit.md)。数値検査、全頁の目視、GitHub固定版の再取得は刊行記録で確認範囲を分ける。採用はレビュー待ち。

## 比較履歴｜男性の掌と女性の胸郭・胴 v15・v16の直接修正元

**01-01 v15：男性の掌、女性の胸郭・胴だけを無地で比べる採用前の次版。** 修正元は `68ebafc` のv14。男性の掌を前腕の手首面と同じ幅2.0×厚み1.9uへ、女性の胸郭幅6.2u・胴幅4.9u・左右胸各3.1uへ。等身・頭・脚・腕の長さ、指と親指の支点、腰は引き継ぐ。

[比較PDF（A3縦14頁）](roughs/b-m2-b-f2/v15/review.pdf)は **2頁（男性の開き手）→5頁（女性の全身）**から。3頁は腕下ろしの手首、6頁は女性の胸郭・胴の正面・真横・斜め。前後を同じ縮尺・照明の無地グレーで並べる。7〜11頁はチェック・1px線・アトラス、12〜13頁は寸法・変更面台帳、14頁は原本と検証範囲。

顔8×8は空の無地。全身は48×96pxと整数UVを引き継ぎ、変更した面の実寸と画素密度を更新する。男女×2姿勢×無地／チェック／1px線の12原本。顔・髪・服・肌の描き込みは含めない。

[設計書・寸法表](roughs/b-m2-b-f2/v15/design.md) ／ [12編集原本](roughs/b-m2-b-f2/v15/models/README.md) ／ [比較図版](roughs/b-m2-b-f2/v15/figures/) ／ [全336面CSV](roughs/b-m2-b-f2/v15/uv-faces.csv) ／ [変更6箱36面CSV](roughs/b-m2-b-f2/v15/uv-changed-faces.csv) ／ [刊行・検版記録](roughs/b-m2-b-f2/v15/publication-audit.md)。数値検査、図版・PDFの目視、固定コミット再取得の確認範囲は刊行記録で個別に扱う。採用確定・MOD実装は行わない。

## 比較履歴｜B-M2・B-F2 顔8×8と全身整数UV v14

**01-01 v14：現在の等身・頭の大きさ・箱構成を保つ、顔8×8と全身整数UVの採用前比較。** 修正元は `538d232` のv13。男女の形状・小数寸法・関節支点を保持し、UVと塗り原本だけを更新した。

[比較PDF（A3縦24頁）](roughs/b-m2-b-f2/v14/review.pdf)は **2頁（顔8×8と透過レイヤー）→7・8頁（男女の全身試し塗り）**から。3・4頁は顔の3状態×3方向、5・6頁は全身の3状態×3方向、9・10頁は2/4/8m相当、11〜13頁は境界・細い面、14・15頁はテンプレートと共通ルール、16〜23頁は全336面台帳。

顔正面は8×8px、全身は必要な面と1px以上の余白を先に配置した **48×96px**。整数UVと1u＝1pxの密度は別条件として、全336面の実寸・割当px・伸縮を記録。男女×2姿勢×無地／チェック／試し塗りの12原本に、編集できる顔ベース・目・眉・口の8×8レイヤーを保存した。

[設計書](roughs/b-m2-b-f2/v14/design.md) ／ [共通UVルール](roughs/b-m2-b-f2/v14/common-uv-rules.md) ／ [12編集原本](roughs/b-m2-b-f2/v14/models/README.md) ／ [塗れるテンプレート](roughs/b-m2-b-f2/v14/templates/README.md) ／ [透過レイヤー](roughs/b-m2-b-f2/v14/layers/README.md) ／ [336面CSV](roughs/b-m2-b-f2/v14/uv-faces.csv) ／ [刊行監査](roughs/b-m2-b-f2/v14/publication-audit.md)。

形状保持・整数座標・画像内・非重複・最小1px余白・合成PNGを照合。公式Blockbenchのレイヤーメソッドで読込・保存・合成と1px編集を確認した。顔8:6と箱の展開切断部のチェック位相は例外として可視化し、肌色の境界と襟・袖口・裾の連続を確認。フルGUIインポート・MOD実機・採用確定は未実施。

## 比較履歴｜B-M2・B-F2 胴幅とUV v13

**01-01 v13：v12から胴の横幅とUVだけを更新した採用前比較。** 男性の胴5.9→5.3u／腰5.5u、女性の胴5.7→5.1u／腰5.3u。腰より左右各0.1u細くする。胴の高さ・奥行き、腰・太もも・女性胸・腕・手はv12を保持。

[比較PDF（A3縦23頁）](roughs/b-m2-b-f2/v13/review.pdf)は **2頁（男性の胴幅）→3頁（女性の胴幅）**から。4・5頁は全身の無地/1pxチェック、6・7頁は腰、8・9頁は左右の手、10頁はピクセルの端数、11〜14頁はUV展開、15〜22頁は全336面の寸法・画素数・UV範囲、23頁は出典・原本。

1m＝16u・1u＝1px。Box配置の面別UVと64×64pxの無地・1pxチェック画像を原本に内蔵。形状・姿勢の原本4点（男女×2姿勢）を表示違いで保存した計8ファイル、比較図8枚、全56箱・重複を除く336面の台帳を回収した。指・首の短辺1u未満は128面として記録し、丸めや局所的な高解像度化は行わない。[設計書](roughs/b-m2-b-f2/v13/design.md) ／ [編集原本一覧](roughs/b-m2-b-f2/v13/models/README.md) ／ [UV図](roughs/b-m2-b-f2/v13/uv/README.md) ／ [全336面CSV](roughs/b-m2-b-f2/v13/uv-faces.csv)。

設計時の修正元はGitHub `68b182958adf3c4fba3b974786761c19cfea1fc6` のv12原本4点。[修正元](roughs/b-m2-b-f2/v13/source-register.md)。今回は前作業環境の検版済み23頁版を再生成せず回収し、**GitHub保存・固定コミット再取得確認済み（資料保存点 `4753a39`）**。保存対象PDFはSHA-256 `e30dd52a…`、元の目視検版PDF `1a00f52b…` と全23頁の描画・テキストが一致する既存の可逆圧縮版。[回収記録](roughs/b-m2-b-f2/v13/recovery-checkpoint.md) ／ [刊行・検版記録](roughs/b-m2-b-f2/v13/publication-audit.md)。形状保持・実UV・内蔵画像も再確認済み。採用はレビュー待ち。

## 比較履歴｜B-M2・B-F2 最終レビュー反映版 v12

**直前のレビュー版v11を直接修正元とする採用前の次版。** GitHub `main` の開始点は `a975d880d90d763bf01179d1d96b00afae0843ad`。資料保存点 `1dde281` と同一のv11原本4点から修正する。男女とも胴を下から1.0u短くし、腰を1.0u上げ、太ももを付け根側へ1.0u伸ばす。膝・すね・足裏・全高は保持。胴と腰の幅・奥行きに段差を付け、女性胸は胸郭幅6.4uの半分に当たる各3.2u立方体へ。腕は肩・手首を保持した関節間50：50とし、男女別の太さと太化済みの手を引き継ぐ。

- [v12比較PDF（A3縦15頁）](roughs/b-m2-b-f2/v12/review.pdf)：**2頁（男性全身）→3頁（女性全身）**から。4・5頁は黒輪郭、6・7頁は男女の胴・腰・太もも、8頁は女性胸、9・10頁は男女の腕、11・12頁は左右の開き手、13・14頁は実寸法、15頁は原本と確認範囲。
- [設計書](roughs/b-m2-b-f2/v12/design.md) ／ [版別索引・編集原本4点](roughs/b-m2-b-f2/README.md) ／ [全変更箱CSV](roughs/b-m2-b-f2/v12/changed-boxes.csv) ／ [修正元](roughs/b-m2-b-f2/v12/source-register.md) ／ [統合指示](roughs/b-m2-b-f2/v12/request.md)。
- [男性全身](roughs/b-m2-b-f2/v12/figures/B-M2-full-body-comparison.png) ／ [女性全身](roughs/b-m2-b-f2/v12/figures/B-F2-full-body-comparison.png) ／ [男性の胴・腰・太もも](roughs/b-m2-b-f2/v12/figures/B-M2-pelvis-comparison.png) ／ [女性の同部位](roughs/b-m2-b-f2/v12/figures/B-F2-pelvis-comparison.png) ／ [女性胸](roughs/b-m2-b-f2/v12/figures/B-F2-torso-comparison.png)。

胴は男性5.9×3.2×2.8u・女性5.7×3.0×2.6u。腰はv11の幅・高さ1.5u・奥行きを維持し、Y位置だけ1.0u上げる。胴と腰、腰と太ももの境目はX・Zとも片側0.2uの段差と上下の空隙0u。腕の関節間比率と箱実長比は区別し、掌・5指・親指の支点は同姿勢のv11を保持する。

v12は編集原本4点・図版12枚・比較PDF15頁。4原本の静止形状・保持条件を独立確認し、図版12枚とPDF全15頁の目視検版を完了した。資料保存点 `4fa7ea3` の全47ファイルをGitHubから独立取得し、保存前とのハッシュ一致、4原本・12図版の読込、PDF全15頁の再描画一致を確認した。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [刊行監査](roughs/b-m2-b-f2/v12/publication-audit.md)。v11以前は以下の比較履歴として保持する。

## 比較履歴｜B-M2・B-F2 統合修正版 v11

**直前のレビュー版v10を直接修正元とする採用前の次版。** GitHub `main` の開始点は `61f2b4157f65b115e97ca88641de1cfca6c350f1`。v10資料保存点 `5ef55fee2f1766735a35f7d668ff71ba01552270` と同一の原本4点を使う。男女の腰だけを横幅・奥行きで小さくし、太ももはv10のまま固定。女性胸は2.1u立方体・X=-35°を維持してZ方向へ+0.8u移し、胸郭からの前への出幅を減らす。

- [v11比較PDF（A3縦14頁）](roughs/b-m2-b-f2/v11/review.pdf)：**2頁（男性全身）→3頁（女性全身）**から。4・5頁は黒輪郭、6・7頁は左右の開き手の保持確認、8頁は女性の胸・胴・腰、9頁は男性の腕の保持確認、10頁は男性の腰と太ももの接合、11頁は女性の同接合、12・13頁は男性／女性の寸法、14頁は編集原本と確認範囲。
- [設計書](roughs/b-m2-b-f2/v11/design.md) ／ [版別索引・編集原本4点](roughs/b-m2-b-f2/README.md) ／ [全変更箱CSV](roughs/b-m2-b-f2/v11/changed-boxes.csv) ／ [修正元](roughs/b-m2-b-f2/v11/source-register.md) ／ [統合指示](roughs/b-m2-b-f2/v11/request.md)。
- [男性全身](roughs/b-m2-b-f2/v11/figures/B-M2-full-body-comparison.png) ／ [女性全身](roughs/b-m2-b-f2/v11/figures/B-F2-full-body-comparison.png) ／ [男性腰接合](roughs/b-m2-b-f2/v11/figures/B-M2-pelvis-comparison.png) ／ [女性腰接合](roughs/b-m2-b-f2/v11/figures/B-F2-pelvis-comparison.png) ／ [女性胸・胴・腰](roughs/b-m2-b-f2/v11/figures/B-F2-torso-comparison.png)。

男性の腰は5.9×1.5×2.8→5.5×1.5×2.4u、女性は5.7×1.5×2.6→5.3×1.5×2.2u。腰のY位置・高さ1.5uを保ち、接触を維持して太ももとの太さの段差を残す。肩、腕脚の48：52、細くした上腕、男性前腕・指の太化、女性胴幅5.0uは反映済みなので再変更しない。v09の太もも幅へ戻すこともしない。

v11は原本4点・図版11枚・PDF14頁。独立数値確認468項目・失敗0、図版11枚とPDF全14頁の目視検版を完了。資料保存点 `1dde281` の全41ファイルをGitHubから独立取得し、全バイトとPDF全14頁の再描画結果が一致。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [刊行監査](roughs/b-m2-b-f2/v11/publication-audit.md)。v10以前は以下の比較履歴として保持する。

## 比較履歴｜B-M2・B-F2 腰・指・腕のシルエット v10

**当時のレビュー版v09を直接修正元とした採用前ラフ。** 作業開始時のGitHub `main` は `02b3a24`。男女の腰をX方向だけ絞り、指の断面を少し太くする。女性は胸を小さくし、胴幅を少し広げてくびれを弱め、上腕を絞る。男性は上腕を絞って前腕を太くする。v09の肩位置と腕・脚48：52は反映済みのため維持。

- [v10比較PDF（A3縦13頁）](roughs/b-m2-b-f2/v10/review.pdf)：**2頁（男性全身）→3頁（女性全身）**から。4・5頁は黒輪郭、6・7頁は左右の開き手、8頁は女性の胸・胴・腰、9頁は男性の腕、10頁は腰と太ももの接合、11・12頁は寸法、13頁は原本と確認範囲。
- [設計書](roughs/b-m2-b-f2/v10/design.md) ／ [版別索引・編集原本4点](roughs/b-m2-b-f2/README.md) ／ [全変更箱CSV](roughs/b-m2-b-f2/v10/changed-boxes.csv) ／ [修正元](roughs/b-m2-b-f2/v10/source-register.md)。
- [男性全身](roughs/b-m2-b-f2/v10/figures/B-M2-full-body-comparison.png) ／ [女性全身](roughs/b-m2-b-f2/v10/figures/B-F2-full-body-comparison.png) ／ [男性の開き手](roughs/b-m2-b-f2/v10/figures/B-M2-open-hands-comparison.png) ／ [女性の開き手](roughs/b-m2-b-f2/v10/figures/B-F2-open-hands-comparison.png)。

腰を狭めた分は太ももの外側面だけ連動し、付け根の張り出しと隙間を防ぐ。全要素の支点・回転と腕脚の長さを保持。全身3方向・黒輪郭・開き手拡大を同じ原本から描画した。原本4点の独立数値確認496項目・失敗0。図版10枚・PDF全13頁の目視検版を完了。資料保存点 `5ef55fe` の全39ファイルをGitHubから独立取得し、原本・図版・PDFのバイト一致と全13頁の再描画を確認済み。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [刊行監査](roughs/b-m2-b-f2/v10/publication-audit.md)。

## 比較履歴｜B-M2・B-F2 肩・腕・脚と女性胸 v09

**v08 Bを修正元とする採用前ラフ。** 肩の付け根を胸箱の上端側へ上げ、腕を少し延長して上腕＜前腕とする。腰・足・全高を固定したまま太もも＜すねへ配分し、女性胸は寸法・付け根を変えず下へ回す。v08の手の形・5指・親指支点を保持する。

- [v09比較PDF（A3縦10頁）](roughs/b-m2-b-f2/v09/review.pdf)：**2頁（男性全身）→3頁（女性全身）**から。4・5頁は黒輪郭、6頁は肩・腕、7頁は腰・脚、8頁は女性胸、9頁は実測値、10頁は編集原本と確認範囲。
- [版別索引・編集原本4点](roughs/b-m2-b-f2/README.md) ／ [設計書と実測の定義](roughs/b-m2-b-f2/v09/design.md) ／ [修正元](roughs/b-m2-b-f2/v09/source-register.md)。
- [男性全身](roughs/b-m2-b-f2/v09/figures/B-M2-full-body-comparison.png) ／ [女性全身](roughs/b-m2-b-f2/v09/figures/B-F2-full-body-comparison.png) ／ [男性黒輪郭](roughs/b-m2-b-f2/v09/figures/B-M2-silhouette-comparison.png) ／ [女性黒輪郭](roughs/b-m2-b-f2/v09/figures/B-F2-silhouette-comparison.png)。
- [肩・腕](roughs/b-m2-b-f2/v09/figures/shoulders-arms-comparison.png) ／ [腰・脚](roughs/b-m2-b-f2/v09/figures/pelvis-legs-comparison.png) ／ [女性胸](roughs/b-m2-b-f2/v09/figures/B-F2-chest-comparison.png) ／ [概要](roughs/b-m2-b-f2/v09/figures/v09-overview.png)。

全身は腕を下ろした正面・真横・斜めを、v08 Bと同じ縮尺・床線・照明で比較する。黒輪郭も同じ原本・投影を使う。肩は男女とも+0.6u、腕軸長は+0.4u、腕・脚は48：52、女性胸X回転は-35°の試作。**48：52を含む具体値と素体の採用は未確定。**

原本4点の独立数値検査は2,382項目合格・失敗0。図版8枚・PDF全10頁の目視検版を完了。前チャットの最終成果を回収し、同じPDF全10頁を再検版済み。回収保存点 `69cbfc7` の全39ファイルをGitHubから再取得し、バイト一致を確認。原本4点の読込とPDF全10頁の再描画も確認済み。[刊行監査](roughs/b-m2-b-f2/v09/publication-audit.md)で確認状態を個別に管理する。Blockbench実開きは未確認。形・比率の採用は未確定。

## 比較履歴｜B-M2・B-F2 手の比率と膝位置 v08

**v07の等長案から、A「手だけ」とB「A＋膝位置」を比較する採用前ラフ。** Aは前腕を保ち、掌幅・厚みを手首断面へ合わせ、掌の長さを0.85u短くして等長4指へ配分する。BはAと同じ手のまま、膝を0.5u上げて太もも・すねの長さを調整する。

- [v08比較PDF（A3縦11頁）](roughs/b-m2-b-f2/v08/review.pdf)：**2頁（男性全身）→3頁（女性全身）**から。4・5頁は膝と脚、6・7頁は開き手、8・9頁は自然手、10頁は寸法と手首先端の測定、11頁は原本と確認範囲。
- [版別索引・編集原本8点](roughs/b-m2-b-f2/README.md) ／ [設計書](roughs/b-m2-b-f2/v08/design.md) ／ [修正元](roughs/b-m2-b-f2/v08/source-register.md)。
- [男性全身](roughs/b-m2-b-f2/v08/figures/B-M2-full-body-comparison.png) ／ [女性全身](roughs/b-m2-b-f2/v08/figures/B-F2-full-body-comparison.png) ／ [男性膝](roughs/b-m2-b-f2/v08/figures/B-M2-knees-comparison.png) ／ [女性膝](roughs/b-m2-b-f2/v08/figures/B-F2-knees-comparison.png)。
- [男性開き手](roughs/b-m2-b-f2/v08/figures/B-M2-open-hands.png) ／ [女性開き手](roughs/b-m2-b-f2/v08/figures/B-F2-open-hands.png) ／ [男性自然手](roughs/b-m2-b-f2/v08/figures/B-M2-relaxed-hands.png) ／ [女性自然手](roughs/b-m2-b-f2/v08/figures/B-F2-relaxed-hands.png)。

全身のv07／A／Bは同じ腕下ろし姿勢の正面・斜め前、縮尺・床線・照明で比較する。Tポーズは手の構造確認に使う。箱数と角のある造形、男女の体格、Bの腰・足裏・全高・脚幅と奥行きを保持する。手首先端の長さはv07と同程度であるか実測し、厳密な不変とは区別する。

[数値監査](roughs/b-m2-b-f2/v08/numeric-audit.json) ／ [描画台帳](roughs/b-m2-b-f2/v08/render-manifest.json) ／ [保持監査](roughs/b-m2-b-f2/v08/preservation-audit.json) ／ [刊行監査](roughs/b-m2-b-f2/v08/publication-audit.md) ／ [他設計の扱い](roughs/b-m2-b-f2/v08/phase-impact.md)。原本8点の独立検査1,256項目合格・失敗0。図版9枚・PDF全11頁の目視検版：確認済み。固定コミット `51076f1` の41ファイルを再取得し、同一性と読込を確認済み。[再取得記録](roughs/b-m2-b-f2/v08/proof/fixed-commit-reopen.json)。 **Blockbench実開き未確認。** 採用・MOD実装は未実施。v07全配下とそれ以前を保持する。

## 比較履歴｜B-M2・B-F2 開き手と自然な手 v07

**v06から手だけを見直す採用前ラフ。等長の開き手を基準に、同じ箱構成の自然な手を比較する。** 前腕・全身の寸法は保持。掌を手首よりわずかに広げ、4指を根元から扇状に開く。親指は手首寄りから上へ開き、男女左右とも正しい指順を保つ。

- [v07比較PDF（A3縦12頁）](roughs/b-m2-b-f2/v07/review.pdf)：**2頁（男性右手）→4頁（女性右手）**から。3・5頁は左手、6・7頁は腕を下ろした左右の自然手、8頁は全身、9頁は寸法、10頁は確認範囲と出典、11・12頁は等長案と長さ差案の追加比較。
- [版別索引・編集原本8点](roughs/b-m2-b-f2/README.md) ／ [設計書](roughs/b-m2-b-f2/v07/design.md) ／ [修正元](roughs/b-m2-b-f2/v07/source-register.md)。
- [男性右手](roughs/b-m2-b-f2/v07/figures/B-M2-hand-R-comparison.png) ／ [男性左手](roughs/b-m2-b-f2/v07/figures/B-M2-hand-L-comparison.png) ／ [女性右手](roughs/b-m2-b-f2/v07/figures/B-F2-hand-R-comparison.png) ／ [女性左手](roughs/b-m2-b-f2/v07/figures/B-F2-hand-L-comparison.png)。
- [男性の下ろした手](roughs/b-m2-b-f2/v07/figures/B-M2-relaxed-down.png) ／ [女性の下ろした手](roughs/b-m2-b-f2/v07/figures/B-F2-relaxed-down.png) ／ [全身比較](roughs/b-m2-b-f2/v07/figures/full-body-comparison.png)。

開き手と同じ向きで自然手の形を比較する`relaxed_local`と、腕を下ろした静止姿勢の`relaxed_down`を区別する。掌と指の箱数・指の長さを保ち、リグやアニメーションは作成しない。等長案の先行目視で櫛状の印象が残ったため、[男性](roughs/b-m2-b-f2/v07/figures/B-M2-length-trial.png)・[女性](roughs/b-m2-b-f2/v07/figures/B-F2-length-trial.png)の長さ差案を追加比較する。等長が基準で、長さ差は未採用。

[独立数値監査](roughs/b-m2-b-f2/v07/numeric-audit.json) ／ [描画台帳](roughs/b-m2-b-f2/v07/render-manifest.json) ／ [刊行監査](roughs/b-m2-b-f2/v07/publication-audit.md) ／ [保持照合](roughs/b-m2-b-f2/v07/preservation-audit.json) ／ [他設計の扱い](roughs/b-m2-b-f2/v07/phase-impact.md)。原本8点の独立検査644項目合格。図版10枚・PDF全12頁の目視検版：確認済み。固定コミット `002fc712` からの再取得・読込：確認済み。[再取得記録](roughs/b-m2-b-f2/v07/proof/fixed-commit-reopen.json)。 **Blockbench実開き未確認。** 採用・MOD実装は未実施。v06以前の原本・画像・PDFは変更しない。

## 比較履歴｜B-M2・B-F2 無地素体 v06

**v05の全体像と指順を引き継ぐ採用前ラフ。腰1.5u・腰上端+0.4u、太ももの前後面合わせ、女性胸の付け根固定回転を比較する。**

- [v06比較PDF（A3縦10頁）](roughs/b-m2-b-f2/v06/review.pdf)：**2頁（男性）→3頁（女性）**から。4頁は腰の高さと脚、5頁は腰・太ももの前後面、6頁は女性の胸、7頁は男女4手の指順維持、8頁は寸法、9頁は確認範囲、10頁は出典。
- [版別索引](roughs/b-m2-b-f2/README.md) ／ [設計書](roughs/b-m2-b-f2/v06/design.md) ／ [男性編集原本](roughs/b-m2-b-f2/v06/models/LifeRP_B-M2_plain_base_v06.bbmodel) ／ [女性編集原本](roughs/b-m2-b-f2/v06/models/LifeRP_B-F2_plain_base_v06.bbmodel)。
- [男性全身](roughs/b-m2-b-f2/v06/figures/B-M2-before-after.png) ／ [女性全身](roughs/b-m2-b-f2/v06/figures/B-F2-before-after.png) ／ [腰と脚](roughs/b-m2-b-f2/v06/figures/pelvis-legs-before-after.png) ／ [前後面の一致](roughs/b-m2-b-f2/v06/figures/pelvis-thigh-depth-before-after.png)。
- [女性胸](roughs/b-m2-b-f2/v06/figures/B-F2-chest-before-after.png) ／ [4手の指順維持](roughs/b-m2-b-f2/v06/figures/hands-preserved.png) ／ [全体](roughs/b-m2-b-f2/v06/figures/v06-overview.png)。

腰上端／下端は男性14.8／13.3u、女性14.2／12.7u。胴は男性4.2u・女性4.0u、太ももは男性7.5u・女性7.2uへ。太ももの奥行きは腰と同じ男性2.8u・女性2.6uとし、前後面も一致。幅、膝、足裏、全高、脚3箱を維持する。

女性胸はv05の付け根とローカル立方体を固定し、X回転だけ-10°→-20°の試案。前面中心Yは約0.4041u下がる。胸郭と左右対称は維持し、接続を確認する。指・掌・腕はv05の要素辞書と完全一致で、4手の上からの順序を親指→人差し指→中指→薬指→小指に保つ。

[数値監査](roughs/b-m2-b-f2/v06/numeric-audit.json) ／ [描画台帳](roughs/b-m2-b-f2/v06/render-manifest.json) ／ [刊行監査](roughs/b-m2-b-f2/v06/publication-audit.md) ／ [他設計の扱い](roughs/b-m2-b-f2/v06/phase-impact.md)。原本の独立検査364項目合格。図版7枚・PDF全10頁の目視検版：確認済み。固定コミット再取得：未実施。 **Blockbench実開き未確認。** 採用・MOD実装は未実施。v05以前の原本・図版・PDFと確認記録は変更しない。

## 比較履歴｜B-M2・B-F2 無地素体 v05

**v04を修正元に、腰の厚み、女性の胸の高さ・向き、左右の指順を直した採用前ラフ。具体寸法・55:45・素体の採用はレビュー待ち。**

- [v05比較PDF（A3縦10頁）](roughs/b-m2-b-f2/v05/review.pdf)：**2頁（男性）→3頁（女性）** から。4頁は腰と脚、5頁は女性の胸、6頁は男性の両手、7頁は女性の両手、8頁は寸法、9頁は修正範囲と採用前の確認、10頁は出典。
- [版別索引](roughs/b-m2-b-f2/README.md) ／ [v05設計書](roughs/b-m2-b-f2/v05/design.md) ／ [男性編集モデル](roughs/b-m2-b-f2/v05/models/LifeRP_B-M2_plain_base_v05.bbmodel) ／ [女性編集モデル](roughs/b-m2-b-f2/v05/models/LifeRP_B-F2_plain_base_v05.bbmodel)。
- [男性全身の前後](roughs/b-m2-b-f2/v05/figures/B-M2-before-after.png) ／ [女性全身の前後](roughs/b-m2-b-f2/v05/figures/B-F2-before-after.png) ／ [腰と脚](roughs/b-m2-b-f2/v05/figures/pelvis-legs-before-after.png) ／ [女性の胸](roughs/b-m2-b-f2/v05/figures/B-F2-chest-before-after.png)。
- [男性の両手](roughs/b-m2-b-f2/v05/figures/B-M2-hands-before-after.png) ／ [女性の両手](roughs/b-m2-b-f2/v05/figures/B-F2-hands-before-after.png) ／ [全体比較](roughs/b-m2-b-f2/v05/figures/v05-overview.png)。

腰の上端・幅・奥行き・支点を保ち、下端だけを0.8u上げる。腰の高さは男性3.0→2.2u、女性2.8→2.0u。太ももの上端と付け根支点を0.8u延長し、腰との隙間をなくした。胴の高さ4.6u／4.4u、膝、足裏、全高と片脚3箱構成はv04から維持する。

女性の胸は2.4u立方体の実中心を0.4u上げ、正面法線を上向き20°から下向き10°にした。胸郭は固定し、背面支点のX・Zを保つ。実中心を狙った高さにする支点Yの移動は約1.018802uで、中心の0.4uと区別する。男性の胸郭は変更しない。

左右4手とも親指・掌・前腕を固定したまま、名前とUUIDを保つ4指の箱本体と支点を実際に移動し、上から **親指→人差し指→中指→薬指→小指** に修正。5指の等長・平行、左右鏡像と全身のTポーズを維持する。[修正元と試案](roughs/b-m2-b-f2/v05/source-register.md)。

[独立数値検査324項目](roughs/b-m2-b-f2/v05/numeric-audit.json)が合格。指名・UUIDと実箱移動、v04の不一致、固定部位、腰と脚の接合、女性胸の実中心・正面法線と胸郭との立体交差を確認した。採用確定を意味しない。[測定値](roughs/b-m2-b-f2/v05/metrics.json) ／ [描画記録](roughs/b-m2-b-f2/v05/render-manifest.json) ／ [刊行監査](roughs/b-m2-b-f2/v05/publication-audit.md) ／ [他フェーズの扱い](roughs/b-m2-b-f2/v05/phase-impact.md)。図版7枚・PDF全10頁の目視検版：確認済み。固定コミットからの再取得・読込：確認済み。**Blockbench実開き未確認。** v04は比較履歴・指順不一致として下記の確認結果を保持し、v03以前・既存30頁版も上書きしない。

> **v04の手は不合格（HAND FAIL）。** 男女の左右4手とも、上から親指→小指→薬指→中指→人差し指。要求する「親指の隣が人差し指」を満たしていない。回収原本・画像・PDFはそのまま保存し、合格扱いにしない。[回収と訂正](roughs/b-m2-b-f2/v04/recovery-review.md)。

## 比較履歴・指順不一致｜B-M2・B-F2 無地素体 v04

**v03の全身シルエットを土台に、腰の高さ、胴の下側、開いた手の3点を修正した採用前ラフ。具体寸法と素体の採用はレビュー待ち。**

- [v04別冊8頁PDF（A3縦）](roughs/b-m2-b-f2/v04/review.pdf)：**2頁（男性）→3頁（女性）**。両手は4頁（男性）→5頁（女性）、腰・胴・太ももの接合は6頁、修正方針とレビュー待ちは7頁、出典と確認範囲は8頁。
- [版別索引](roughs/b-m2-b-f2/README.md) ／ [v04設計書](roughs/b-m2-b-f2/v04/design.md) ／ [男性編集モデル](roughs/b-m2-b-f2/v04/models/LifeRP_B-M2_plain_base_v04.bbmodel) ／ [女性編集モデル](roughs/b-m2-b-f2/v04/models/LifeRP_B-F2_plain_base_v04.bbmodel)。
- [男性Tポーズ前後](roughs/b-m2-b-f2/v04/figures/B-M2-before-after.png) ／ [女性Tポーズ前後](roughs/b-m2-b-f2/v04/figures/B-F2-before-after.png) ／ [男性の両手](roughs/b-m2-b-f2/v04/figures/B-M2-hands-before-after.png) ／ [女性の両手](roughs/b-m2-b-f2/v04/figures/B-F2-hands-before-after.png) ／ [腰・胴の接合](roughs/b-m2-b-f2/v04/figures/torso-before-after.png)。

胸と肩を固定して腰の箱全体を0.8u上へ移し、胴の下端を0.8u上げた。胴の高さは男性5.4→4.6u、女性5.2→4.4u。腰の横幅・高さ・奥行きは維持し、太ももの上端と付け根支点だけを腰に合わせて、膝と足裏の高さを保つ。胸の構造・腕の55:45・男女の体格はv03から変更しない。

左右の親指の箱本体と支点を、掌の上側面の手首寄りへ移した。正面から左右とも4指より上にあり、掌へ直接接合する。前腕の回転、掌と他4指、5指の等長・平行、左右鏡像は維持。比較画像と拡大は保存した同じモデルから描画する。[修正元と参照の区別](roughs/b-m2-b-f2/v04/source-register.md)。

[従来の数値検査390項目](roughs/b-m2-b-f2/v04/numeric-audit.json)は当時の検査範囲内で合格した記録で、指の隣接順序を含まない。[今回の要求監査](roughs/b-m2-b-f2/v04/requirements-audit.json)では腰・胴と固定部位は一致、親指の隣が小指のため**要求全体は不合格**。6図版とPDF全8頁のレイアウト目視検版は合格。GitHub固定コミットからの再取得・読込は **確認済み** として[v04刊行監査](roughs/b-m2-b-f2/v04/publication-audit.md)で管理する。**Blockbenchアプリ実開きは未確認。** v03以前の原本・PDF・画像を維持し、採用確定・MOD実装・他フェーズ全体の影響照合を完了扱いにしない。

## 比較履歴｜B-M2・B-F2 無地素体 v03

**v02の量感と厚みの差を見直した採用前ラフ。腰の立方体条件は取り消し、横長で低く薄い1箱へ変更。比率・寸法と素体の採用はレビュー待ち。**

- [v03別冊8頁PDF（A3縦）](roughs/b-m2-b-f2/v03/review.pdf)：**2頁（男性）→3頁（女性）**。4頁は胸・胴・腰、5頁は腕・脚、6頁は親指、7頁はレビュー待ち、8頁は出典と確認範囲。
- [版別索引](roughs/b-m2-b-f2/README.md) ／ [v03設計書](roughs/b-m2-b-f2/v03/design.md) ／ [男性編集モデル](roughs/b-m2-b-f2/v03/models/LifeRP_B-M2_plain_base_v03.bbmodel) ／ [女性編集モデル](roughs/b-m2-b-f2/v03/models/LifeRP_B-F2_plain_base_v03.bbmodel)。
- [男性Tポーズ前後画像](roughs/b-m2-b-f2/v03/figures/B-M2-before-after.png) ／ [女性Tポーズ前後画像](roughs/b-m2-b-f2/v03/figures/B-F2-before-after.png) ／ [親指の移動](roughs/b-m2-b-f2/v03/figures/hand-before-after.png) ／ [数値検査](roughs/b-m2-b-f2/v03/numeric-audit.json) ／ [刊行監査](roughs/b-m2-b-f2/v03/publication-audit.md)。

胸・上腕・太ももの形と男女の量感差を保ち、胴・腰・前腕・すね・足の幅や奥行きを部位ごとに調整した。脚3箱の長さ、足の前後長、女性胸の回転2立方体は維持。親指は箱8頂点と支点の両方を掌基準で近位へ0.25u動かした。v03はTポーズで保存し、v02は原本を変えず比較時に同じ配置規則でTポーズ表示する。55:45は今回も比較条件であり採用値ではない。[修正元と参照の区別](roughs/b-m2-b-f2/v03/source-register.md)。

独立数値検査197項目合格。6図版・PDF全8頁を検版し、固定コミットの33ファイルを再取得してSHA一致と内容の読込を確認済み。[再取得記録](roughs/b-m2-b-f2/v03/proof/fixed-commit-reopen.json)。**Blockbenchアプリ実開きは未確認。** v02配下、v01、共有の旧生成ツール、既存30頁PDFと原本は上書きしない。

## 比較履歴｜B-M2・B-F2 無地素体 v02

**胴延長・腰縮小・腕55:45の採用前ラフを追加。修正方針は反映、比率・寸法と素体の採用はレビュー待ち。**

- [v02別冊8頁PDF](roughs/b-m2-b-f2/v02/review.pdf)：**2頁（男性）→3頁（女性）**。腕の支点は4頁、親指は5頁、胴・腰は6頁、確定方針とレビュー待ちは7頁。
- [版別索引](roughs/b-m2-b-f2/README.md) ／ [v02設計書](roughs/b-m2-b-f2/v02/design.md) ／ [男性編集モデル](roughs/b-m2-b-f2/v02/models/LifeRP_B-M2_plain_base_v02.bbmodel) ／ [女性編集モデル](roughs/b-m2-b-f2/v02/models/LifeRP_B-F2_plain_base_v02.bbmodel)。
- [男性前後画像](roughs/b-m2-b-f2/v02/figures/B-M2-before-after.png) ／ [女性前後画像](roughs/b-m2-b-f2/v02/figures/B-F2-before-after.png) ／ [数値検査](roughs/b-m2-b-f2/v02/numeric-audit.json) ／ [刊行監査](roughs/b-m2-b-f2/v02/publication-audit.md)。
- [修正前v01の原本と画像](roughs/b-m2-b-f2/v01/README.md)を履歴として保存。[元B案の男女画像](roughs/b-m2-b-f2/references/source-register.md)は輪郭参考として区別。

胸と脚の構成・脚の寸法、男女それぞれの肩幅・腕の太さ、女性胸の回転立方体、すでに接続していた親指は維持。55:45は動画実測ではなく比較試案。既存30頁PDF・旧原本は上書きしていない。別冊8頁の全頁検版と固定コミットからの37ファイル再取得・SHA一致を確認済み。[再取得記録](roughs/b-m2-b-f2/v02/proof/fixed-commit-reopen.json)。Blockbenchアプリ実開きは未確認、GitHub取得・数値検査・PDF検版とは別項目。

## 既存の成人15案・30頁版（比較履歴）

**成人15案・30頁の比較PDFを全頁検版済み。採用未判定。** 正本は `mereep11001zzz-sketch/minecraft-liferp-design` の `main`。新01の中の01-01成人比較だけを扱う。

## 既存30頁版の入口

- [30頁比較PDF](review.pdf)：1頁の一覧 → 4頁の輪郭 → 5-6頁の無地／テクスチャ → 25-27頁の共用寸法。
- [設計と判定条件](design.md) ／ [頁と案ID・図・形状SHAの対応](page-map.json)。
- [刊行監査](publication-audit.md)：今回のPDFのSHA・全頁検版・数値と図の一致・確認範囲。
- [新01の正本](../../phase-01-person.md) ／ [全体の進捗](../../progress.md)。

## 比較できること

| 頁 | 比較 |
|---|---|
| 1 | 全15案、今回選ぶ点、各案の詳細頁 |
| 2 | 新旧の原本と提案・採用の区別 |
| 3 | 肩、胸の奥行、骨盤の外幅、胴脚配分を一条件ずつ変更 |
| 4 | E1/N0/E2/E3の複合輪郭。男性的／中間／女性的／幅のある見え方 |
| 5-6 | V1/N0/V2/V3の量感。無地と同一形状のテクスチャを横並び |
| 7 | X1/X2で輪郭と量感を独立に組み合わせる |
| 8-9 | 成人の身長差、目線・接点、全15案の寸法 |
| 10-24 | 全15案それぞれの四面・斜め・4m/8m・寸法・変更値 |
| 25-27 | 同じ取っ手と椅子で目線、足裏、座面、到達の関係 |
| 28 | 今回に含めない年齢差、後続の関節・動作との接続 |
| 29 | 推奨構成、けーくんのレビュー票（採否未記入） |
| 30 | 編集原本・再現・出典・確認範囲 |

## 原本と再現

| 保存物 | 入口 |
|---|---|
| 設計・出典 | [設計書](design.md)、[出典調査](source-audit.md)、[全26設計＋5実装の参照影響](phase-impact.md) |
| 数値と撮影条件 | [15案の数値](candidates.json)、[カメラ](cameras.json)、[接点](contact-metrics.json)、[目線](contact-eye-metrics.json) |
| 編集モデル30点 | [models](models/)：各案の `-plain.bbmodel` と `-texture.bbmodel`。例：[N0無地](models/N0-plain.bbmodel)、[V2無地](models/V2-plain.bbmodel)、[V2表面](models/V2-texture.bbmodel) |
| 表面と比較図 | [テクスチャ30点](textures/)、[比較画像201点](figures/) |
| 組版と出力 | [編集HTML](review.html)、[組版Python](tools/build_review.py)、[CSS](tools/review.css)、[PDF出力](tools/print_review.py) |
| 手順と監査 | [再現手順](tools/MODEL_README.md)、[保存PDF検査](tools/verify_review.py)、[数値監査](numeric-audit.md)、[検版証拠](proof/) |

HTMLをローカルで開く場合は `figures/` を含むこのディレクトリごと取得する。生成済みモデルはGeneric形式の編集データで、実アプリ内のリグ完成品ではない。

## 回収と保存

新正本の開始点は `3142cd195e52ace4ddf42adb7a9be46c0dcb9980`。旧保存点 `5e27f2677939e22bdeeca0e4da342db763c71d31` の98原本を照合し、成人数値・編集原本を新側の `5db06d21135e4069bbc5e1e9db64462244b58868` へ保存。その後、前の環境から201画像・30頁PDF・組版元を回収し、既存成果を用いて不足を修正した。[回収記録](recovery-checkpoint.md) ／ [照合マニフェスト](recovery-manifest.json)。

旧R79の3原本は `references/r79/` に比較用として保持。旧資料の「adopted」は旧V2の履歴で、新LifeRPの採用済み素体・人物IDの対応を示さない。旧側には書き込んでいない。

## 既存30頁版の保存履歴とレビュー

保存したPDFの全30頁を開き直し、画像178配置の画素一致、寸法450表示値、横並び、文字の収まりを検版した。GitHub固定コミット `801b8eff162439015776843d5a23d41cf5c1c14b` を別の取得先へ取り直し、PDF30頁・編集モデル30点・全330ファイルの同一性を確認した。[再取得記録](proof/publication-verification.json)。この30頁版を再検討する場合は、上記の頁から案・部位・角度・条件ごとに採否を記録する。現在のレビュー対象は冒頭のFINAL-REVIEW-R2で、BODY-R5と確認済みv09を引き継ぐ。

推奨はN0を比較基準にし、E1/N0/E2/E3の輪郭とV群の量感を独立に選ぶ構成。代表的な筋肉の量感はV2で確認できる。これは本編標準寸法の採用確定ではない。

Blockbenchでの実開き・編集・再保存、MOD実機、関節可動域、着座や把持の成立、年齢別素体は未確認・今回対象外。新01-02以降・旧地形・他フェーズの設計や既存の採否は変更していない。

## 次のチャットで再開するとき

1. 同じ作業ブランチ `work/bust-deformation-v05` の先頭と[R2画像付き索引](final-review-r2/README.md)、[刊行・固定保存記録](final-review-r2/publication-audit.md)を確認する。後続の保存があれば優先し、図版・PDF・原本を全件作り直さない。引継ぎ元の[R1](final-review-r1/README.md)、[BODY-R5](body-r5/README.md)、[v09](bust-cube-study/v09/README.md)は保存履歴として参照する。
2. 標準入力は男性B-M2 v16、女性B-F2 v17の非胸要素＋v09の胸2箱。[112ケース台帳](final-review-r2/data/cases-combined.json)、[64姿勢](final-review-r2/data/postures-combined.json)、[完全精度寸法](final-review-r2/data/measurements-combined.json)、[胸規則](final-review-r2/bust-design.md)、[年齢規則](final-review-r2/age-design.md)、[採否・必須残件](final-review-r2/decision-register.md)を照合する。継承した[R1基礎変形規則](final-review-r1/deformation-design.md)と元原本を追跡し、不成立9原本を候補342原本へ混ぜない。
3. 必須の[実アプリ対象96件](final-review-r2/data/application-checklist.json)は全件未実施。開く→別名保存→再読込を実際に行い、形・回転・UV・内蔵画像と保存先SHAを記録する。数値PASS、PDF目視検版、固定保存後の再取得、Blockbench実アプリ再現、ユーザー採用を同一視しない。必須証拠が欠けたまま完成扱いにしない。
4. 100頁PDFは **2頁→28〜39頁→52〜53頁→64〜82頁→86頁→92頁→99頁** から見る。胸の独立入力・基準角と不成立、姿勢差分、年齢・身長・体格、静的寸法、UVと編集再現、採否を確認する。全頁の対応図・原本は[R2索引](final-review-r2/README.md)から選び、変更の影響が及ぶ派生だけを再検証する。
5. 過去の版を扱うときだけ、その版の原本・頁索引・刊行記録を参照する。履歴にある未設定・不採用・不許容を、現在の測定済み状態や別原本の合否へ読み替えない。正式採用、mainへのマージ、01-02、肌・服、MOD実装、Codex起動へ自動で進まない。
