# LifeRP 設計

**設計は章、制作はフェーズ。** [設計26章の目次](docs/experience-design/phase-sequence.md#design-order) ／ [第01章｜人の設計](docs/experience-design/phase-01-person.md)。章は後から設計を足していく場所。制作フェーズは、比較・設計レビュー → Codexで制作・統合 → 実機検証の進行を指す。

**進め方：テーマごとに比較・判断し、GitHubで保存を確認してから次へ進む。** [テーマ別レビューとGitHub反映](docs/experience-design/review-workflow.md)。

**2026-12-16 JST｜01-02 J3：手の造形を差し戻し。** [レビュー結果と次の確認](docs/experience-design/design-person/01-02/contact-response/joint-contact-r3/hand-review.md)。01-01は維持。01-02は未完了。下記のJ3は差し戻し時点の比較資料。

**2026-12-16 JST｜[01-02 J3 比較候補](docs/experience-design/design-person/01-02/contact-response/joint-contact-r3/README.md)**　最初の判定は[手と腕の連動・等速23.4秒](docs/experience-design/design-person/01-02/contact-response/joint-contact-r3/hand.mp4)。[比較PDF 13頁](docs/experience-design/design-person/01-02/contact-response/joint-contact-r3/review.pdf) ／ [原本と映像時刻](docs/experience-design/design-person/01-02/contact-response/joint-contact-r3/index.md) ／ [検証台帳](docs/experience-design/design-person/01-02/contact-response/joint-contact-r3/register.csv)。01-01は維持。J2差し戻しに対する比較で、外観判断と正式採用は保留。

**J2差し戻しの履歴。** [修正指示と更新ルール](docs/experience-design/design-person/01-02/j2-revision-handoff.md)を参照。以下のJ2資料は数値試験・当時のレビューの履歴。J3の比較は上記を参照。

**2026-12-16 JST ｜ [01-02 関節と身体の接点 J2](docs/experience-design/design-person/01-02/contact-response/joint-contact-r2/README.md)**　[レビューPDF・12頁](docs/experience-design/design-person/01-02/contact-response/joint-contact-r2/review.pdf) ／ [三面・等速とスロー](docs/experience-design/design-person/01-02/contact-response/joint-contact-r2/index.md) ／ [検証台帳](docs/experience-design/design-person/01-02/contact-response/joint-contact-r2/register.csv)。01-01正式採用とB方針を継承。10体の数値試験まで。外観・ゲーム内確認・01-02採用は保留。以下の旧版の記述は各保存時点の履歴。

Minecraft向けLifeRPの新しい設計正本。第01章「人の設計」から第26章まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01「素体と体格差」設計完了・正式採用（2026-12-13 JST）。** 大きめは成人標準・LeanをB、薄い胸郭をA。女性の掌は前腕の手首側に合わせた修正版。[採用記録と固定原本](docs/experience-design/design-person/01-01/adoption-accepted-01-01.md)。以下のレビューや未採用表記は各保存時点の履歴。

### 比較履歴｜01-01 全体の採否レビュー（当時の記録）

**現状は正式採用を見送り。** [画像付き判定一覧](docs/experience-design/design-person/01-01/adoption-review-01-01/README.md) ／ [日本語PDF 22頁](docs/experience-design/design-person/01-01/adoption-review-01-01/review.pdf) ／ [標準の脇・原本と位置候補](docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p13.png?raw=1) ／ [薄胸・大きめの身構え](docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p14.png?raw=1) ／ [実機309件](docs/experience-design/design-person/01-01/adoption-review-01-01/blockbench.md)

R2全体とR3の胸差分を照合し、Windows版Blockbench 5.2.4でR2必須96件・R3追加213件の別名保存と再読込を実施。旧版の未実施表示は各版の当時の記録。再保存には丸め差があるため元の編集原本を保持する。低身長側の既定4境界、標準の脇と薄胸大の交差は要修正。小さめD134の外観承認のみを継承し、位置候補・適用範囲と全体の採否は保留。01-02・MOD実装は未着手。

### 胸の追加レビュー｜バスト共通ルール R3・当時の記録

**比較PNG右案R3-D134を小さめの見た目の基準として承認。** 原本をバイト一致で回収し、小さめ・中間・大きめ、薄い胸郭・Lean、指定6静止姿勢へ同じ付け根・突き抜け防止条件を適用した。旧351原本を保持し、現行414原本、設定値、判定表、比較図と日本語79頁PDFをまとめた。標準素体・v09は上書きしない。

[画像付き索引](docs/experience-design/design-person/01-01/bust-common-rules-r3/README.md) ／ [レビューPDF・79頁](docs/experience-design/design-person/01-01/bust-common-rules-r3/review.pdf) ／ [原本と設定値](docs/experience-design/design-person/01-01/bust-common-rules-r3/models/README.md) ／ [現行判定表](docs/experience-design/design-person/01-01/bust-common-rules-r3/data/review-register.csv) ／ [原因と成立範囲](docs/experience-design/design-person/01-01/bust-common-rules-r3/data/feasibility-register.json)。最初は **2-4頁 → 14-18頁 → 21-34頁 → 53・56頁**。Blockbench再読込は別枠で未実施。正式採用・mainマージ・01-02・MOD実装へ進んでいない。

### 全体基礎の継承元｜FINAL-REVIEW-R2・当時の記録

**R2で保存した全体基礎。112測定ケース・64静止姿勢・候補とUV診断342原本・不成立診断9原本を、入力・寸法・比較図・日本語100頁PDFへ結んだ。必須のBlockbench実アプリ確認96件は全件未実施で、01-01最終レビューの完成ゲートは未通過。** 数値確認済み、外観要判断、入力不成立、必須未実施を分けて保存する。

男性B-M2 v16・女性B-F2 v17の非胸要素と確認済みv09の左右2立方体を保持し、[R1の92ケース・38姿勢・270原本](docs/experience-design/design-person/01-01/final-review-r1/README.md)を再利用した。追加は年齢×身長×体格14ケース、胸6ケース、影響する26姿勢と不成立例に限る。**新規は76原本（候補72・不成立4）のみ**で、旧案や全モデルを一括再生成していない。現在の342原本にはUV診断8点を含み、不成立9原本は別台帳・別ZIPで扱う。

[レビューPDF・100頁](docs/experience-design/design-person/01-01/final-review-r2/review.pdf) ／ [画像付き索引](docs/experience-design/design-person/01-01/final-review-r2/README.md) ／ [原本・入力・再現入口](docs/experience-design/design-person/01-01/final-review-r2/models/README.md) ／ [設計本文](docs/experience-design/design-person/01-01/final-review-r2/design.md) ／ [採否・必須残件](docs/experience-design/design-person/01-01/final-review-r2/decision-register.md)。最初は **2頁→28〜39頁→52〜53頁→64〜82頁→86頁→92頁→99頁**。胸の独立入力と不成立、姿勢差分、年齢と身長、測定、UVと編集再現、採否の順で確認する。

[実アプリ対象96件](docs/experience-design/design-person/01-01/final-review-r2/data/application-checklist.json)は、開く→別名保存→再読込の全フラグが未実施。JSONと保存参照の合格を実アプリの証拠に読み替えない。静的座高は106ケースで測定済み、乳児6ケースはN/A。標準は男性16.7u・女性16.0uで、定義と原本は[測定契約](docs/experience-design/design-person/01-01/final-review-r2/measurement-contract.md)からたどる。実着座・把持・動作接触の確認は01-02の範囲。

PDF全頁検版と固定コミット再取得の実施状態は[刊行・保存記録](docs/experience-design/design-person/01-01/final-review-r2/publication-audit.md)を参照する。外観の採否と実アプリ再現は別の必須判断として残す。正式採用、mainへのマージ、01-02、MOD実装へは進めない。

## 比較履歴｜基準D1体の下側露出修正 v09（当時の記録）

以下は各保存時点の比較履歴。v09標準胸の確認後に01-01全体へ統合した現在の対象は、R2の全体基礎と、冒頭のバスト共通ルールR3を参照する。

**v08の基準D（v06 D-standardを保持）の複製1体だけを、角度と配置で修正したv09。正式採用なし・大小未展開。** 左右各1個の立方体とハの字、胸郭・胴を保ち、上下の白丸位置を胸郭内に収めた。下端余裕は **+0.020957u**。前へのふくらみと胴が奥へ引く輪郭は残るが、出幅は **17.89%減**（1.057233→0.868137u）。

[レビューPDF・A3横9頁](docs/experience-design/design-person/01-01/bust-cube-study/v09/review.pdf) ／ [索引・結果](docs/experience-design/design-person/01-01/bust-cube-study/v09/README.md) ／ [修正原本1体・比較原本](docs/experience-design/design-person/01-01/bust-cube-study/v09/models/README.md) ／ [設計と変更値](docs/experience-design/design-person/01-01/bust-cube-study/v09/design.md)。最初は **1頁→3・4頁→5頁→6頁**。真横・斜め下・断面を同じ縮尺で比較し、出幅の変化は8頁に記録した。01-01の比較設計までとし、MOD実装・01-02へ進まない。

### 比較履歴｜2立方体・角基準の形の差 v08（当時の記録）

**v06 D-standard（修正前）を見た目の基準として保持し、一辺・基準点・面方向から7代表点＋複合2点を比較したv08。正式採用なし。** 白丸はup/south共有辺と側面断面の交点。v06の辺全体は胸郭内だったため、標準原本はバイト保持。v07の前方移動DとUは比較履歴へ戻し、先端面の全面露出条件を撤回した。

[レビューPDF・A3横24頁](docs/experience-design/design-person/01-01/bust-cube-study/v08/review.pdf) ／ [索引・結果](docs/experience-design/design-person/01-01/bust-cube-study/v08/README.md) ／ [編集原本11点](docs/experience-design/design-person/01-01/bust-cube-study/v08/models/README.md) ／ [編集原本ZIP](docs/experience-design/design-person/01-01/bust-cube-study/v08/editable-models.zip) ／ [設計式と失敗位置](docs/experience-design/design-person/01-01/bust-cube-study/v08/design.md) ／ [刊行記録](docs/experience-design/design-person/01-01/bust-cube-study/v08/publication-audit.md)。最初は **2頁→4・5頁→6頁→8頁**。小ぶり・外寄り・小ぶり＋低めは比較条件に合格。大きめ・高め・低めの重み表現には外観不合格が残り、中央寄りと大きめ＋外寄りは幾何も不成立。不合格図と最初に崩れる条件を保存した。B-F2 v17・BODY-R5・旧版は保持し、MOD実装・01-02へ進まない。

### 比較履歴｜下向き配置比較 v07（当時の記録）

**下向き配置比較 v07：D-standard 1体だけを修正。トップ面の四隅・四辺・全面露出は通過、付け根に空きが残り総合不合格。正式採用なし。** 上向きは最新レビュー「形はとてもいい」を優先し、v06原本をそのまま見た目の基準に保持する。全サイズの接続合格とは扱わない。

[レビューPDF・A3横12頁](docs/experience-design/design-person/01-01/bust-cube-study/v07/review.pdf) ／ [索引と結果](docs/experience-design/design-person/01-01/bust-cube-study/v07/README.md) ／ [編集原本1体・比較用2原本](docs/experience-design/design-person/01-01/bust-cube-study/v07/models/README.md) ／ [設計と失敗位置](docs/experience-design/design-person/01-01/bust-cube-study/v07/design.md) ／ [刊行記録](docs/experience-design/design-person/01-01/bust-cube-study/v07/publication-audit.md)。最初は **3頁→4頁→5・6頁→8・9頁**。面の改善と接続の不成立を分け、標準が通っていないため大小・中間角度・Lean・薄い胸郭への新規展開を止めた。v06の上向き5点を含む12原本、B-F2 v17、BODY-R5は保持。MOD実装・正式採用・01-02へ進まない。

### 前の追加比較｜v06（当時の記録）

以下はv06・v07当時の記録。後続のv09の結果と、現在のFINAL-REVIEW-R2の設計・判定は冒頭からたどる。

**追加比較 BUST-SIZE-SHAPE v06：立方体一辺・ハの字の開き・トップ面の上下角を独立入力にした12例。全12例外観不合格・正式採用なし。** 胸郭接続などの数値の形状条件は4例通過・8例不通過。サイズは一辺で変更し、出幅は結果として測定する。サイズから角度への自動連動や選択式の型にはしない。寸法・角度は検証値で、採用値・許容範囲は未設定。

[レビューPDF・A3横17頁](docs/experience-design/design-person/01-01/bust-cube-study/v06/review.pdf) ／ [索引・結果](docs/experience-design/design-person/01-01/bust-cube-study/v06/README.md) ／ [編集原本12点](docs/experience-design/design-person/01-01/bust-cube-study/v06/models/) ／ [配置式と失敗記録](docs/experience-design/design-person/01-01/bust-cube-study/v06/design.md) ／ [独立幾何検査](docs/experience-design/design-person/01-01/bust-cube-study/v06/data/independent-geometry.json)。最初は **3頁 → 5・6頁 → 7〜10頁 → 15頁**。初回上下2例の外観不合格を受け、表示・非表示で胸郭の段と箱の露出を切り分け、指定の対照と薄い胸郭・Leanの背面診断に限定した。数値通過のU-standardにも胴前面方向の離隔0.485418uがあり、全面密着とは扱わない。B-F2 v17・BODY-R5の胸郭と胴を保持し、正式採用・MOD実装・01-02へ進めない。

### 前の追加比較｜BUST-DEFORMATION v05

**追加比較 BUST-DEFORMATION v05：出幅・左右間隔・面の外向き／下向きを分け、ひとつの連続配置式で25点を比較。接続の数値条件は9点成立、全25点外観不合格・正式採用なし。** v04の後続保存と不採用判定を引き継ぎ、A・B・Cの選択にはしていない。小さめでも左右各1個の立方体は縮めず、位置と埋め込みを変える。0.64uは比較点であり標準値・上限ではない。

[レビューPDF・A3横16頁](docs/experience-design/design-person/01-01/bust-cube-study/v05/review.pdf) ／ [索引・結果と成立範囲](docs/experience-design/design-person/01-01/bust-cube-study/v05/README.md) ／ [編集原本25点](docs/experience-design/design-person/01-01/bust-cube-study/v05/models/README.md) ／ [編集原本ZIP](docs/experience-design/design-person/01-01/bust-cube-study/v05/editable-models.zip) ／ [刊行記録](docs/experience-design/design-person/01-01/bust-cube-study/v05/publication-audit.md)。最初は **3〜6頁 → 9・10頁 → 13〜15頁**。Lean・薄い胸郭への同一入力転用は数値診断まで記録し、標準の外観合格範囲がないため、その編集モデル派生と正式採用は停止。標準B-F2 v17・R5・過去版は保持。

前の[v04・面の向き3例と4頁の不採用記録](docs/experience-design/design-person/01-01/bust-cube-study/v04/README.md)は比較履歴として保持する。

### 前の追加比較｜BUST-CONNECTION v03

**追加比較 BUST-CONNECTION v03：現行と候補の2体で、胸郭・バスト・胴の接続を比較。** B-F2 v17の胸郭・胴、出幅0.64u、測定直立と照明を固定した。候補は接続の幾何条件を満たすが、左右一続きの広い前面が残り、外観は未採用。下端を胸郭底辺へ揃える指定は撤回し、底面・段差と奥の隙間を分けて確認する。

[比較PDF・A3横8頁](docs/experience-design/design-person/01-01/bust-cube-study/v03/review.pdf) ／ [索引・結果と限界](docs/experience-design/design-person/01-01/bust-cube-study/v03/README.md) ／ [編集原本2体](docs/experience-design/design-person/01-01/bust-cube-study/v03/models/README.md) ／ [刊行記録](docs/experience-design/design-person/01-01/bust-cube-study/v03/publication-audit.md)。最初は **1頁 → 3頁 → 4・5頁**。現行の下端には微小な隙間を追加検出し、候補の断面と並べた。PDF検版結果は刊行記録参照。標準原本・BODY-R5・v02を保持し、サイズ差・離れ型・下がり型は外観レビュー前に展開しない。

### 前の追加比較｜BUST-PIVOT v02

**追加比較 BUST-PIVOT v02：バストの形態軸・胸郭内支点・薄い胸郭を比較した24頁版。自然な付け根の外観は未解決。** 保存済みv01の小さめ1体を引き継ぎ、見た目を保って支点を移した。27原本のうち幾何成立23、意図した失敗例4。装甲感が残るため外観合格は0件で、離れ＋下がりと小・標準・大の展開は行っていない。

[比較PDF・24頁](docs/experience-design/design-person/01-01/bust-cube-study/v02/review.pdf) ／ [索引・採否](docs/experience-design/design-person/01-01/bust-cube-study/v02/README.md) ／ [編集原本27点](docs/experience-design/design-person/01-01/bust-cube-study/v02/models/README.md) ／ [刊行記録](docs/experience-design/design-person/01-01/bust-cube-study/v02/publication-audit.md)。最初は **7〜10頁（R5・支点・間隔・高低）→14頁（支点の再試行）→19・21頁（独立表現の限界と採否）**。形の洗い出しは3〜6頁、Lean・薄い胸郭は15〜18・20頁。標準男女・BODY-R5・骨格・体格・姿勢原本は保持。01-02・MOD実装・正式採用へ進めない。

**引継ぎ元：小さめバストの立方体1体（SMALL-CUBE-01）。** 女性の標準胸郭・測定直立だけを、左右各2.40uの立方体と水平な最前辺で試す。BODY-R5と同じ出幅0.64uの[4方向比較図と編集原本](docs/experience-design/design-person/01-01/bust-cube-study/v01/README.md)を確認する。標準B-F2・BODY-R5を保持した保存版。今回のv02はこの原本を引き継ぐ。

### 保存済みの基盤｜BODY-R5

**P01-01-BODY-R5：付け根を保つ小さめ、正面で斜めに走る最前辺、男女3種ずつの骨格代表をまとめたレビュー反映版。正式採用はレビュー待ち。** 標準B-M2 v16・B-F2 v17、下腹の独立入力、保存姿勢とBODY-R4を保持。現行72体格の小さめ3ケースだけを更新し、69ケースは保存原本参照。骨格代表の図には入力値と実寸を分けて併記する。R5の追加比較20ケースと、影響する静止6姿勢を別に記録した。新原本は計75点。

[本版の索引](docs/experience-design/design-person/01-01/body-r5/README.md) ／ [設計書](docs/experience-design/design-person/01-01/body-r5/design.md) ／ [比較PDF・119頁](docs/experience-design/design-person/01-01/body-r5/review.pdf) ／ [編集原本](docs/experience-design/design-person/01-01/body-r5/models/README.md) ／ [測定契約](docs/experience-design/design-person/01-01/body-r5/measurement-contract.md)。最初は **6〜11頁（修正前後と辺の角度）→17・18頁（男性3骨格と肩）→26・27頁（女性3骨格と肩）→30〜32頁（出幅と中間角度）**。保存標準・大きめとの再比較は45〜50頁。

影響する新6姿勢は43・44頁。自然立ち・直立・胸張り・片足支持は静止確認済み。**前かがみ・身構えは同側上腕と交差するため、この新しい胸形状との組合せを不許容**とする。保存R4の不許容3件も解除していない。原本ハッシュ・全頁目視・固定コミット再取得は[刊行記録](docs/experience-design/design-person/01-01/body-r5/publication-audit.md)、受け渡し先は[影響確認](docs/experience-design/design-person/01-01/body-r5/phase-impact.md)。

前版の[BODY-R4・119頁と照合済み原本](docs/experience-design/design-person/01-01/body-r4/README.md)、[BODY-R3](docs/experience-design/design-person/01-01/body-r3/README.md)、[BODY-R2](docs/experience-design/design-person/01-01/body-r2/README.md)、[BODY-R1](docs/experience-design/design-person/01-01/body-r1/README.md)を保持。R5保存時点のモデルはBODY-R5のケース台帳が選び、R4の追加比較・保存姿勢は履歴参照を維持する。現在のレビュー対象と原本は冒頭のFINAL-REVIEW-R2を参照。正式採用・01-02・MOD実装・Codex起動には進めない。

### 作業履歴｜P01-01-COMP-R1の棚卸し

以下はBODY-R1着手前の記録。当時の未完事項・次の作業を残す。BODY-R5とv09を引き継いだ現在のレビュー対象は、冒頭のFINAL-REVIEW-R2を参照する。

**P01-01-COMP-R1：完成条件7項目と成人15案の棚卸しを整理。01-01全体は未完成。** 最新の標準候補は男性B-M2 v16・女性B-F2 v17で、採用未判定。旧成人15案は別系列の比較履歴として、11案を差分規則の再検証候補、4案を参考に分類した。最新2体の56箱×2姿勢＝112行の寸法と、336面の整数UVを読み取り照合した。

[完成条件・棚卸し索引](docs/experience-design/design-person/01-01/completion/README.md) ／ [棚卸しPDF 10頁](docs/experience-design/design-person/01-01/completion/review.pdf) ／ [成人15案の分類](docs/experience-design/design-person/01-01/completion/adult-inventory.md) ／ [採否・未決事項](docs/experience-design/design-person/01-01/completion/decision-register.md)。PDFは**1頁→2頁**から。新しい年齢・体格モデルは制作していない。年齢代表、範囲・組合せ上限、正式な目線・座高等の測定基準、最新原本での派生合格が残る。

**次の作業：** 標準候補2体と測定方法の採否、変形軸と範囲を決め、年齢代表と未確認の端・補間境界だけを比較する。静的座高が未設定の間も01-01は未完。関節軸・可動域・動作中の接触は01-02、肌・顔立ち・髪・服は02。

### 比較履歴｜女性の前腕 v17・BODY-R1の女性原本

**01-01 v17：女性B-F2の左右前腕の断面だけを調整した採用前比較。** 修正元は `b42f7be` のv16。男性の「前腕÷上腕」を幅・厚みごとに測り、女性の上腕2.0×2.0uへ掛ける。女性の前腕は1.55×1.45uから**約1.904762×1.809524u**へ。上腕・腕長・前腕中心・支点・掌と指、胴の奥行きなどを引き継ぐ。男性B-M2は比率の参照のみ。

[比較PDF（A3縦7頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/review.pdf)は **2頁（女性の右腕）→3頁（女性の左腕）**から。無地グレーの正面・真横・斜めを同じ縮尺・照明で前後比較する。1頁は男性の参照と左右の実寸・比率、4頁は女性全身、5頁は肘・手首の接合、6頁はUV診断、7頁は変更UV・確認範囲・原本への案内。

女性×2姿勢×無地／チェック／1px線の6原本を追加し、男性はv16の6原本を参照する。女性の左右前腕でUV8面だけを調整し、全336面中の残る328面のUVを保持。面の実寸が変わるのは前腕の計12面。PNGは各24pxの未使用透明画素だけを補い、既存画素と顔8×8枠を保持する。

[設計書・寸法表](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/design.md) ／ [女性6原本・男性参照](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/models/README.md) ／ [比較図版](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/figures/) ／ [全336面CSV](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/uv-faces.csv) ／ [変更UV8面CSV](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/uv-changed-faces.csv) ／ [刊行・検版記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/publication-audit.md)。数値検査、全頁の目視、GitHub固定版の再取得は刊行記録で確認範囲を分ける。採用はレビュー待ち。

### v16の比較履歴・v17の直接修正元

**01-01 v16：男女とも胴の奥行きだけを調整した採用前比較。** 修正元は `a50db0b` のv15。胴は男性2.8→2.2u／女性2.6→2.0u、腰は男性2.4u／女性2.2uのまま。前後の中心を固定し、腹側・背中側を各0.3u内側へ入れる。胴の幅・高さと、v15の男性の掌・女性の胸郭などは引き継ぐ。

[比較PDF（A3縦7頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/review.pdf)は **2頁（男性の胴）→3頁（女性の胴）**から。無地グレーの真横・斜めを同じ縮尺・照明で前後比較する。4頁は男女の全身、5頁は接合断面、6頁はUV診断、7頁は変更UV・確認範囲・原本への案内。

男女×2姿勢×無地／チェック／1px線の12原本。UVは胴の東西・上下面だけ奥行きの割当を3→2pxへ縮め、残る328面・顔8×8枠・48×96px画像を保持する。全336面は男女の重複しない面数で、姿勢・表示違いを重複計上しない。

[設計書・寸法表](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/design.md) ／ [12編集原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/models/README.md) ／ [比較図版](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/figures/) ／ [全336面CSV](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/uv-faces.csv) ／ [変更8面CSV](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/uv-changed-faces.csv) ／ [刊行・検版記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/publication-audit.md)。数値検査、全頁の目視、GitHub固定版の再取得は刊行記録で確認範囲を分ける。採用はレビュー待ち。

### v15の比較履歴・v16の直接修正元

**01-01 v15：男性の掌、女性の胸郭・胴だけを無地で比べる採用前の次版。** 修正元は `68ebafc` のv14。男性の掌を前腕の手首面と同じ幅2.0×厚み1.9uへ、女性の胸郭幅6.2u・胴幅4.9u・左右胸各3.1uへ。等身・頭・脚・腕の長さ、指と親指の支点、腰は引き継ぐ。

[比較PDF（A3縦14頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v15/review.pdf)は **2頁（男性の開き手）→5頁（女性の全身）**から。3頁は腕下ろしの手首、6頁は女性の胸郭・胴の正面・真横・斜め。前後を同じ縮尺・照明の無地グレーで並べる。7〜11頁はチェック・1px線・アトラス、12〜13頁は寸法・変更面台帳、14頁は原本と検証範囲。

顔8×8は空の無地。全身は48×96pxと整数UVを引き継ぎ、変更した面の実寸と画素密度を更新する。男女×2姿勢×無地／チェック／1px線の12原本。顔・髪・服・肌の描き込みは含めない。

[設計書・寸法表](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v15/design.md) ／ [12編集原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v15/models/README.md) ／ [比較図版](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v15/figures/) ／ [全336面CSV](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v15/uv-faces.csv) ／ [変更6箱36面CSV](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v15/uv-changed-faces.csv) ／ [刊行・検版記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v15/publication-audit.md)。数値検査、図版・PDFの目視、固定コミット再取得の確認範囲は刊行記録で個別に扱う。採用確定・MOD実装は行わない。

### v14の比較履歴・v15の直接修正元

**01-01 v14：現在の等身・頭の大きさ・箱構成を保つ、顔8×8と全身整数UVの採用前比較。** 修正元は `538d232` のv13。男女の形状・小数寸法・関節支点を保持し、UVと塗り原本だけを更新した。

[比較PDF（A3縦24頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v14/review.pdf)は **2頁（顔8×8と透過レイヤー）→7・8頁（男女の全身試し塗り）**から。3・4頁は顔の3状態×3方向、5・6頁は全身の3状態×3方向、9・10頁は2/4/8m相当、11〜13頁は境界・細い面、14・15頁はテンプレートと共通ルール、16〜23頁は全336面台帳。

顔正面は8×8px、全身は必要な面と1px以上の余白を先に配置した **48×96px**。整数UVと1u＝1pxの密度は別条件として、全336面の実寸・割当px・伸縮を記録。男女×2姿勢×無地／チェック／試し塗りの12原本に、編集できる顔ベース・目・眉・口の8×8レイヤーを保存した。

[設計書](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v14/design.md) ／ [共通UVルール](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v14/common-uv-rules.md) ／ [12編集原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v14/models/README.md) ／ [塗れるテンプレート](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v14/templates/README.md) ／ [透過レイヤー](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v14/layers/README.md) ／ [336面CSV](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v14/uv-faces.csv) ／ [刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v14/publication-audit.md)。

形状保持・整数座標・画像内・非重複・最小1px余白・合成PNGを照合。公式Blockbenchのレイヤーメソッドで読込・保存・合成と1px編集を確認した。顔8:6と箱の展開切断部のチェック位相は例外として可視化し、肌色の境界と襟・袖口・裾の連続を確認。フルGUIインポート・MOD実機・採用確定は未実施。

### v13の比較履歴

**01-01 v13：v12から胴の横幅とUVだけを更新した採用前比較。** 男性の胴5.9→5.3u／腰5.5u、女性の胴5.7→5.1u／腰5.3u。腰より左右各0.1u細くする。胴の高さ・奥行き、腰・太もも・女性胸・腕・手はv12を保持。

[比較PDF（A3縦23頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v13/review.pdf)は **2頁（男性の胴幅）→3頁（女性の胴幅）**から。4・5頁は全身の無地/1pxチェック、6・7頁は腰、8・9頁は左右の手、10頁はピクセルの端数、11〜14頁はUV展開、15〜22頁は全336面の寸法・画素数・UV範囲、23頁は出典・原本。

1m＝16u・1u＝1px。Box配置の面別UVと64×64pxの無地・1pxチェック画像を原本に内蔵。形状・姿勢の原本4点（男女×2姿勢）を表示違いで保存した計8ファイル、比較図8枚、全56箱・重複を除く336面の台帳を回収した。指・首の短辺1u未満は128面として記録し、丸めや局所的な高解像度化は行わない。[設計書](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v13/design.md) ／ [編集原本一覧](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v13/models/README.md) ／ [UV図](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v13/uv/README.md) ／ [全336面CSV](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v13/uv-faces.csv)。

設計時の修正元はGitHub `68b182958adf3c4fba3b974786761c19cfea1fc6` のv12原本4点。[修正元](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v13/source-register.md)。今回は前作業環境の検版済み23頁版を再生成せず回収し、**GitHub保存・固定コミット再取得確認済み（資料保存点 `4753a39`）**。保存対象PDFはSHA-256 `e30dd52a…`、元の目視検版PDF `1a00f52b…` と全23頁の描画・テキストが一致する既存の可逆圧縮版。[回収記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v13/recovery-checkpoint.md) ／ [刊行・検版記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v13/publication-audit.md)。形状保持・実UV・内蔵画像も再確認済み。採用はレビュー待ち。

### v12の比較履歴

以下はv12当時の記録。現在の年齢・体格・UV契約は冒頭のFINAL-REVIEW-R2、当時の形状差分はv17を参照する。

**01-01：直前のレビュー版v11を引き継ぐ、採用前の最終レビュー反映版v12。** 男女とも胴を下から1.0u短くし、腰を1.0u上げ、太ももを付け根側へ1.0u伸ばす。膝・すね・足裏・全高は保持。胴と腰の幅・奥行きに段差を付け、女性胸は胸郭幅6.4uの半分に当たる各3.2u立方体へ。腕は肩・手首を保持した関節間50：50とし、男女別の太さと太化済みの手を引き継ぐ。

[v12比較PDF（A3縦15頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v12/review.pdf)は **2頁（男性全身）→3頁（女性全身）**から。4・5頁は黒輪郭、6・7頁は男女の胴・腰・太もも、8頁は女性胸、9・10頁は男女の腕、11・12頁は左右の開き手、13・14頁は実寸法、15頁は原本と確認範囲。

[設計書・変更寸法](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v12/design.md) ／ [版別索引・4編集原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [今回の統合指示](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v12/request.md)。旧指示の脚48：52、胸の小型化、腰と太ももの奥行き一致はv12に適用しない。

v12は編集原本4点・図版12枚・比較PDF15頁。4原本の静止形状・保持条件を独立確認し、図版12枚とPDF全15頁の目視検版を完了した。資料保存点 `4fa7ea3` の全47ファイルをGitHubから独立取得し、保存前とのハッシュ一致、4原本・12図版の読込、PDF全15頁の再描画一致を確認した。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v12/publication-audit.md)。

修正元は作業開始時のGitHub `main`、`a975d880d90d763bf01179d1d96b00afae0843ad` のv11原本4点。資料保存点 `1dde281166e7c8d19a17de320b2a771f898b412f` と同じ原本である。[修正元と照合記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v12/source-register.md)。

### v11の比較履歴

以下はv11当時の記録。現在の寸法・比率・採用状態は冒頭のFINAL-REVIEW-R2を参照する。

**01-01：直前のレビュー版v10を引き継ぐ、採用前の統合修正版v11。** 男女とも太ももを保持して腰だけを小さくし、女性胸の前への出幅を減らす。肩位置、腕脚の長さ配分、上腕の細化、男性の前腕と指の太化、女性のくびれ弱化は反映済みのため維持する。

[v11比較PDF（A3縦14頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/review.pdf)は **2頁（男性全身）→3頁（女性全身）**から。4・5頁は黒輪郭、6・7頁は左右の開き手の保持確認、8頁は女性の胸・胴・腰、9頁は男性の腕の保持確認、10頁は男性の腰と太ももの接合、11頁は女性の同接合、12・13頁は男性／女性の寸法、14頁は編集原本と確認範囲。

全身は腕を下ろした正面・真横・斜め前のv10/v11を、同じ縮尺・床線・照明で比較する。男性の腰は5.9×1.5×2.8→5.5×1.5×2.4u、女性は5.7×1.5×2.6→5.3×1.5×2.2u。太ももはv10の全要素を固定し、腰との段差を残す。女性胸は2.1u立方体とX=-35°を保ち、箱と支点をZ方向に+0.8u移動して胸郭への納まりを調整する。[設計書・変更寸法](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/design.md) ／ [版別索引・4編集原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [統合指示](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/request.md)。

v11は原本4点・図版11枚・PDF14頁。独立数値確認468項目・失敗0、図版11枚とPDF全14頁の目視検版を完了。資料保存点 `1dde281` の全41ファイルをGitHubから独立取得し、全バイトとPDF全14頁の再描画結果が一致。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/publication-audit.md)。

作業開始時のGitHub `main` は `61f2b4157f65b115e97ca88641de1cfca6c350f1`。直接のv10原本は資料保存点 `5ef55fee2f1766735a35f7d668ff71ba01552270` と同一。v08 Bからの後続修正を引き継ぎ、二重に適用しない。[修正元と照合記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/source-register.md)。

### v10と以前の比較履歴

[v10](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/design.md)ではv09から腰・指・腕、女性胸と胴幅を調整した。原本4点の独立数値確認496項目・失敗0、図版10枚・PDF全13頁検版と、保存点 `5ef55fe` の39ファイル再取得を確認した履歴を保持する。[v10刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/publication-audit.md)。当時の太もも外面を腰に合わせる変更は、今回の腰だけを縮小する条件とは区別する。v10以前の原本・図・PDFと[従来の成人15案・30頁PDF](docs/experience-design/design-person/01-01/review.pdf)は比較履歴として保持する。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
