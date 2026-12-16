# 第01章｜人の設計

<a id="現行設計01人体内面全身動作"></a>

素体・体格差、関節、内面と動作を扱う設計章。01-01〜01-09の番号・参照は維持する。

**2026-12-16 JST｜01-02 J3：手の造形を差し戻し。** [レビュー結果と次の確認](design-person/01-02/contact-response/joint-contact-r3/hand-review.md)。01-01は維持。01-02は未完了。下記のJ3は差し戻し時点の比較資料。

**2026-12-16 JST｜[01-02 J3 比較候補](design-person/01-02/contact-response/joint-contact-r3/README.md)**　最初の判定は[手と腕の連動・等速23.4秒](design-person/01-02/contact-response/joint-contact-r3/hand.mp4)。[比較PDF 13頁](design-person/01-02/contact-response/joint-contact-r3/review.pdf) ／ [原本と映像時刻](design-person/01-02/contact-response/joint-contact-r3/index.md) ／ [検証台帳](design-person/01-02/contact-response/joint-contact-r3/register.csv)。01-01は維持。J2差し戻しに対する比較で、外観判断と正式採用は保留。

**J2差し戻しの履歴。** [修正指示と更新ルール](design-person/01-02/j2-revision-handoff.md)を参照。以下のJ2資料は数値試験・当時のレビューの履歴。J3の比較は上記を参照。

**2026-12-16 JST ｜ [01-02 関節と身体の接点 J2](design-person/01-02/contact-response/joint-contact-r2/README.md)**　[レビューPDF・12頁](design-person/01-02/contact-response/joint-contact-r2/review.pdf) ／ [三面・等速とスロー](design-person/01-02/contact-response/joint-contact-r2/index.md) ／ [検証台帳](design-person/01-02/contact-response/joint-contact-r2/register.csv)。01-01正式採用とB方針を継承。10体の数値試験まで。外観・ゲーム内確認・01-02採用は保留。以下の旧版の記述は各保存時点の履歴。

**01-01「素体と体格差」設計完了・正式採用（2026-12-13 JST）。** 大きめは成人標準・LeanをB、薄い胸郭をA。女性の掌は前腕の手首側に合わせた修正版。[採用記録と固定原本](design-person/01-01/adoption-accepted-01-01.md)。以下のレビューや未採用表記は各保存時点の履歴。

**人体の次の設計：** [01-01 次期人体素体の最初の比較](design-person/01-01/next-body-study.md)。既採用の原本は維持し、画像なしで体格を生成できる別候補を検討する。

## 人の動きに共通する基準

[形に命が宿って見える動き](design-person/living-motion.md)。息・荷重・力の入り抜きを止まった姿勢にも残す。写実より、ゲーム画面で意図と重さが読める大きさを優先。体格・性格・癖は同じ行動にも違いを生むが、接地・把持・安全な関節接続は守る。

### 比較履歴｜01-01 全体の採否レビュー（当時の記録）

**現状は正式採用を見送り。** [画像付き判定一覧](design-person/01-01/adoption-review-01-01/README.md) ／ [日本語PDF 22頁](design-person/01-01/adoption-review-01-01/review.pdf) ／ [標準の脇・原本と位置候補](design-person/01-01/adoption-review-01-01/figures/p13.png?raw=1) ／ [薄胸・大きめの身構え](design-person/01-01/adoption-review-01-01/figures/p14.png?raw=1) ／ [実機309件](design-person/01-01/adoption-review-01-01/blockbench.md)

R2全体とR3の胸差分を照合し、Windows版Blockbench 5.2.4でR2必須96件・R3追加213件の別名保存と再読込を実施。旧版の未実施表示は各版の当時の記録。再保存には丸め差があるため元の編集原本を保持する。低身長側の既定4境界、標準の脇と薄胸大の交差は要修正。小さめD134の外観承認のみを継承し、位置候補・適用範囲と全体の採否は保留。01-02・MOD実装は未着手。

### 継承した胸差分と全体基礎（以下、各版の保存時点）

**01-01の最新の胸形状差分は[バスト共通ルールR3・承認基準反映版](design-person/01-01/bust-common-rules-r3/README.md)。** 比較PNG右案D134を小さめの見た目の承認基準として保持し、大小・薄胸郭・Lean・指定6静止姿勢へ同じ条件を適用した。[日本語79頁PDF](design-person/01-01/bust-common-rules-r3/review.pdf)、[現行原本・設定値](design-person/01-01/bust-common-rules-r3/models/README.md)、[判定表](design-person/01-01/bust-common-rules-r3/data/review-register.csv)、[不成立の原因と範囲](design-person/01-01/bust-common-rules-r3/data/feasibility-register.json)を同版で保存。標準素体・v09を上書きせず、実アプリ再読込は別枠。正式採用・01-02・MOD実装は未着手。

以下はR2で保存した全体基礎と完成条件。胸形状の現行差分と小さめの承認状態は上記R3を参照する。

[現行の進行順](phase-sequence.md#design-order) ／ [従来の人物仕様](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/people.md) ／ [旧D06・人物生成](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/phase-06.md) ／ [旧D07・身体と動作](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/phase-07.md)

**範囲は合意済み。01-01の全体基礎は[FINAL-REVIEW-R2の継承保存版](design-person/01-01/final-review-r2/README.md)。必須の実アプリ確認96件が全件未実施のため、最終レビューの完成ゲートは未通過。** 男性B-M2 v16、女性B-F2 v17の非胸要素、確認済みv09の左右2立方体を保持する。R1の92ケース・38静止姿勢・270原本を引き継ぎ、不足する年齢×身長×体格14ケース、胸6ケースと影響26姿勢を追加した。新規は76原本（候補72・不成立4）のみ。現在の対象は**112測定ケース・64静止姿勢・候補とUV診断342原本（UV診断8点を含む）・不成立診断9原本**で、候補と不成立は別台帳・別ZIPに分ける。

[レビューPDF・100頁](design-person/01-01/final-review-r2/review.pdf) ／ [設計本文](design-person/01-01/final-review-r2/design.md) ／ [原本・入力・寸法](design-person/01-01/final-review-r2/models/README.md) ／ [採否・必須残件](design-person/01-01/final-review-r2/decision-register.md) ／ [検版・固定保存記録](design-person/01-01/final-review-r2/publication-audit.md)。最初は **2頁→28〜39頁→52〜53頁→64〜82頁→86頁→92頁→99頁**。胸の独立入力・基準角の可配置域・不成立、標準女性の身構え追加2°と薄胸の配置差分、年齢×身長×体格、測定とUVを確認する。

数値確認済み・外観要判断・入力不成立・必須未実施を分ける。[実アプリ対象96件](design-person/01-01/final-review-r2/data/application-checklist.json)の開く→別名保存→再読込は全件未実施で、JSON合格は実アプリ合格を意味しない。R1原本・既決の標準形を保持し、過去の不採用・不許容を一括で解除しない。正式採用、mainへのマージ、01-02、MOD実装へは進めない。

立つ・歩く・座るは素体を確かめる最初の比較であって、01の上限ではない。『01-01』〜『01-09』は一つの設計フェーズの項目ID。独立したフェーズやCodexへの個別発注にはしない。旧「設計01・地形」と旧「01.0・素体照合」の番号は変更しない。

### 比較履歴｜基準D1体の下側露出修正 v09（当時の記録）

**v09保存時点の追加比較は[基準D1体の下側露出修正](design-person/01-01/bust-cube-study/v09/README.md)。** v08の基準D（v06 D-standardを保持）の複製1体だけを角度と配置で修正し、上下の白丸位置を胸郭内へ収めた。下端余裕+0.020957u、出幅17.89%減。当時は正式採用なし・大小未展開。現在の統合と検証は冒頭のFINAL-REVIEW-R2を参照する。

[レビューPDF・A3横9頁](design-person/01-01/bust-cube-study/v09/review.pdf) ／ [修正原本1体・比較原本](design-person/01-01/bust-cube-study/v09/models/README.md) ／ [設計と変更値](design-person/01-01/bust-cube-study/v09/design.md)。最初は **1頁→3・4頁→5頁→6頁**。左右各1個の立方体とハの字、胸郭・胴を保持。前へのふくらみと胴が奥へ引く輪郭を同縮尺で比較し、出幅の変化は8頁に記録した。今回も01-01の比較設計までとし、MOD実装・01-02へ進まない。

比較履歴：[BUST-ANCHOR v08](design-person/01-01/bust-cube-study/v08/README.md)は、v06 Dを基準に7代表点＋複合2点と不合格診断2点を比較した当時の記録。外観・接続の不合格と正式採用なしの判定を保持する。

| ID | 項目 | ここで決めること・渡すもの |
|---|---|---|
| 01-01 | 素体と体格差 | 年齢・身長・骨格・筋肉量・体脂肪・独立した下腹・バスト差、無地の輪郭と静止時の支持・量感。同じ体格の自然立ち・背筋を伸ばす・少し前かがみ・胸を張る威圧姿勢・片足支持・身構えるの6静止姿勢を、男女の標準・細身・高脂肪で比較する。プレイヤーとNPCで共用する身体定義、単位・測定姿勢・許容範囲、後工程へ渡す外寸・目線・座高・手の静的基準。完成は下記7条件で判定。 |
| 01-02 | 関節と身体の接点 | 親子関係、左右、支点、回転方向、可動域、接続の見え方。足裏・手・座面、持つ物・装いとの基準点。 |
| 01-03 | 顔・呼吸・仕草 | 目線、まばたき、眉・口、発話・聞き手の反応、息の速さ・深さ、胸・肩と待機時の仕草。顔の造作・髪・既製服の品揃えは02。 |
| 01-04 | 性格・好み・習慣 | 性格、価値観、好み、利き手、間合い、普段の癖、身につき方と変化。性格から動作を一意に決めず、見た目・出身・職業とも固定しない。 |
| 01-05 | 欲求・感情・体調 | 空腹・休息・安心・交流などの欲求、感情と気分、眠気・疲労・緊張・痛み。発生・減衰・重なり・本人の意思、見える部分と外から決めつけられない部分。 |
| 01-06 | [動作台帳](#motion-register) | 移動・水中・日常・着替え・食事・睡眠・運搬・道具・仕事・乗降と操縦・学び・競技・演奏やダンス・会話・協働。既存の分野とシナリオから掘り起こし、台帳の対象動作ごとに見本・合格条件を結ぶ。 |
| 01-07 | 動きの個人差と状況差 | 体格・普段の癖・欲求・体調・相手・環境・目的を組み合わせ、歩幅・姿勢・食べ方・手順・間にどう出るか。地面や身体・物との接触を表現上の個性で壊さない。 |
| 01-08 | 動作のつなぎと中断 | 動作の開始・途中・終わり、持ち替え・受け渡し・支持の移動、途中取消・失敗・復帰。同じ物や持ち手の位置を重複させない。 |
| 01-09 | 比較見本と引き渡し | 素体の四面図、関節図、表情・呼吸・動作、全動作台帳。条件と判断を再現できる原本、服・家具・車・NPCが参照する仕様・寸法・状態・接点。 |

<a id="motion-register"></a>
## 01-06｜動作台帳

初期の本編に必要な動作を先に登録し、未設計・比較中・採用を区別する。他の章で料理や乗降などの動作が決まったときも、同じ台帳に追記する。各章が用途・成立条件・ゲーム内の結果を持ち、01-06は動作ID、元の章と固定版、編集原本と比較見本、関節・接点（01-02）、個人差（01-07）、中断と復帰（01-08）、採否を結ぶ索引とする。仕様を二重管理しない。既存の作品を完成済みとして一括登録するものではない。

## 比較と合格の考え方

- 同じ人物の平常・急ぎ・疲労を、同じカメラ・光・地面で「歩く → 座る → 食べる」と比較する。別の人物にも同条件を使い、個人差と状況差を区別。通常プレイ距離と問題部位の寄りを併記する。
- 代表見本だけで網羅としない。本編の動作台帳に対象・使用する関節と接点・差分・中断・見本・合格条件を残す。共通動作から成立する派生はその参照を記し、動作や前提が異なるものは独立して確認する。未決・未検証は区別する。
- 01は内面の仕組みと身体への現れを定義する。22はこれを参照し、誰との約束を優先するか、会話や予定をどう選ぶかを決める。食事姿勢は01、調理や食材は06。競技の選手動作は01、得点や反則は11。年齢による身体差は01、暦や世代交代は21・25。モデルの採用と実機合格は別。

## 01-01の完成条件

完成ラインは、年齢・身長・体格を変えても同じ規則で無地の素体を作り、後の関節・服・家具設計が版付きの寸法を使えること。**標準男女2体だけを整えた段階では完成としない。**

1. 成人基準原本の採否、箱構成・全寸法、単位・床・原点・測定直立・T姿勢。
2. 必要な年齢区分と代表、成長で変わる寸法と同年齢の個人差。成人の縮小や高齢者の一律猫背を使わない。
3. 年齢別身長範囲、部位別伸縮、独立した骨格比率、全高・肩高・目線・腰高・股下・座高の測定。
4. 筋肉量・体脂肪・バストを骨格から分けた部位別差分、標準・上下限・連動・組合せ限界。同じ体格での静止姿勢を別原本にし、体格比較では姿勢を揃える。
5. 接続・床・左右基準、空顔8×8・整数UV・密度と余白、服・家具・道具へ渡す静的寸法。
6. 年齢代表、単独差と組合せ端・必要な補間境界を同条件で比較し、無地の差・指定外保持・接合・UVを判定。
7. 原本・年齢代表・寸法表・規則・比較PDF・採否・入口・進捗を同じ保存点に揃える。

静的測定点・寸法・比較用の静止姿勢は01-01、動作の関節軸・可動域・動作中の接触と姿勢間のつなぎは01-02、視線・表情の動きは01-03、肌色・描き込み・顔立ち・髪・服は02。部位質量を置かず物理重心の合格を主張しない。

**静的座高は現在、106ケースで測定済み、乳児6ケースはN/A。** R1の86測定・乳児6N/Aを引き継ぎ、R2の追加20ケースを測定した。静的座高は保存された座位原本の座面基準から頭頂までとし、標準男性は**16.7u（1.04375m）**、標準女性は**16.0u（1.0m）**。1ブロック＝1m＝16u。完全精度値と原本SHAは[112ケースの測定台帳](design-person/01-01/final-review-r2/data/measurements-combined.json)、測定姿勢・基準点・後工程への渡し方は[測定契約](design-person/01-01/final-review-r2/measurement-contract.md)へ結ぶ。服・家具・道具へ渡す静的設計値であり、実着座の接触・把持・動作接触は01-02で確認する。

「静的座高の基準・値が未設定の間は01-01の条件5は未達」は、未設定時の完成条件として残す。下記の棚卸し履歴にある「静的座高が未設定」は当時の状態を示し、R1・R2の測定済み原本を未測定へ戻すものではない。01-01全体の完成は、実アプリ再保存など残る必須条件も含めて判定する。

## 01-01の比較履歴｜BUST-SIZE-SHAPE v06（当時の記録）

**追加比較 BUST-SIZE-SHAPE v06：立方体一辺・ハの字の開き・トップ面の上下角を独立入力にした12例。全12例外観不合格・正式採用なし。** 胸郭接続などの数値の形状条件は4例通過・8例不通過。サイズは一辺で変更し、出幅は結果として測定する。サイズから角度への自動連動や選択式の型にはしない。寸法・角度は検証値で、採用値・許容範囲は未設定。

[レビューPDF・A3横17頁](design-person/01-01/bust-cube-study/v06/review.pdf) ／ [索引・結果](design-person/01-01/bust-cube-study/v06/README.md) ／ [編集原本12点](design-person/01-01/bust-cube-study/v06/models/) ／ [配置式と失敗記録](design-person/01-01/bust-cube-study/v06/design.md) ／ [独立幾何検査](design-person/01-01/bust-cube-study/v06/data/independent-geometry.json)。最初は **3頁 → 5・6頁 → 7〜10頁 → 15頁**。初回上下2例の外観不合格を受け、表示・非表示で胸郭の段と箱の露出を切り分け、指定の対照と薄い胸郭・Leanの背面診断に限定した。数値通過のU-standardにも胴前面方向の離隔0.485418uがあり、全面密着とは扱わない。B-F2 v17・BODY-R5の胸郭と胴を保持し、正式採用・MOD実装・01-02へ進めない。

## 01-01の前の追加比較｜BUST-DEFORMATION v05

**出幅・左右間隔・面の外向き／下向きを分け、ひとつの連続配置式で25点を比較。接続の数値条件は9点成立、全25点外観不合格・正式採用なし。** v04の後続保存を引き継ぎ、外向き・下向きを選択式の別案にしない。左右各1立方体を保ち、小さめは出幅を抑えて表す。胸郭幅の変更は女性試作だけ。胴と標準原本を保持し、胸郭とバストの下端は揃えない。

[レビューPDF・A3横16頁](design-person/01-01/bust-cube-study/v05/review.pdf) ／ [索引・成立範囲](design-person/01-01/bust-cube-study/v05/README.md) ／ [編集原本25点](design-person/01-01/bust-cube-study/v05/models/README.md) ／ [配置式](design-person/01-01/bust-cube-study/v05/design.md) ／ [刊行記録](design-person/01-01/bust-cube-study/v05/publication-audit.md)。最初は **3〜6頁 → 9・10頁 → 13〜15頁**。標準の外観合格範囲がないため、Lean・薄い胸郭の編集モデル派生と正式採用は停止。同一入力の数値診断18件と成立境界を保存した。0.64uは比較点であり、標準値・上限ではない。

[v04の外観不合格と4頁PDF](design-person/01-01/bust-cube-study/v04/README.md)は比較履歴として保持する。

## 01-01の前の追加比較｜BUST-CONNECTION v03

**追加比較 BUST-CONNECTION v03：現行と候補の2体で、胸郭・バスト・胴の接続を比較。** B-F2 v17の胸郭・胴、出幅0.64u、測定直立と照明を固定した。候補は接続の幾何条件を満たすが、左右一続きの広い前面が残り、外観は未採用。下端を胸郭底辺へ揃える指定は撤回し、底面・段差と奥の隙間を分けて確認する。

[比較PDF・A3横8頁](design-person/01-01/bust-cube-study/v03/review.pdf) ／ [索引・結果と限界](design-person/01-01/bust-cube-study/v03/README.md) ／ [編集原本2体](design-person/01-01/bust-cube-study/v03/models/README.md) ／ [刊行記録](design-person/01-01/bust-cube-study/v03/publication-audit.md)。最初は **1頁 → 3頁 → 4・5頁**。現行の下端には微小な隙間を追加検出し、候補の断面と並べた。PDF検版結果は刊行記録参照。標準原本・BODY-R5・v02を保持し、サイズ差・離れ型・下がり型は外観レビュー前に展開しない。

## 01-01の設計基盤｜BODY-R5

**P01-01-BODY-R5：付け根を保つ小さめ、正面で斜めに走る最前辺、男女3種ずつの骨格代表をまとめたレビュー反映版。正式採用はレビュー待ち。** 標準B-M2 v16・B-F2 v17、下腹の独立入力、保存姿勢とBODY-R4を保持。現行72体格の小さめ3ケースだけを更新し、69ケースは保存原本参照。骨格代表の図には入力値と実寸を分けて併記する。R5の追加比較20ケースと、影響する静止6姿勢を別に記録した。新原本は計75点。

[本版の索引](design-person/01-01/body-r5/README.md) ／ [設計書](design-person/01-01/body-r5/design.md) ／ [比較PDF・119頁](design-person/01-01/body-r5/review.pdf) ／ [編集原本](design-person/01-01/body-r5/models/README.md) ／ [測定契約](design-person/01-01/body-r5/measurement-contract.md)。最初は **6〜11頁（修正前後と辺の角度）→17・18頁（男性3骨格と肩）→26・27頁（女性3骨格と肩）→30〜32頁（出幅と中間角度）**。保存標準・大きめとの再比較は45〜50頁。

影響する新6姿勢は43・44頁。自然立ち・直立・胸張り・片足支持は静止確認済み。**前かがみ・身構えは同側上腕と交差するため、この新しい胸形状との組合せを不許容**とする。保存R4の不許容3件も解除していない。原本ハッシュ・全頁目視・固定コミット再取得は[刊行記録](design-person/01-01/body-r5/publication-audit.md)、受け渡し先は[影響確認](design-person/01-01/body-r5/phase-impact.md)。

前版の[BODY-R4・119頁と照合済み原本](design-person/01-01/body-r4/README.md)、[BODY-R3](design-person/01-01/body-r3/README.md)、[BODY-R2](design-person/01-01/body-r2/README.md)、[BODY-R1](design-person/01-01/body-r1/README.md)を保持。R5保存時点のモデルはBODY-R5のケース台帳が選び、R4の追加比較・保存姿勢は履歴参照を維持する。現在のレビュー対象と原本は冒頭のFINAL-REVIEW-R2を参照。正式採用・01-02・MOD実装・Codex起動には進めない。

### 作業履歴｜P01-01-COMP-R1の棚卸し

以下はBODY-R1着手前の記録。当時の未完事項・次の作業を残す。BODY-R5とv09を引き継いだ現在のレビュー対象は、冒頭のFINAL-REVIEW-R2を参照する。

**P01-01-COMP-R1：完成条件7項目と成人15案の棚卸しを整理。01-01全体は未完成。** 最新の標準候補は男性B-M2 v16・女性B-F2 v17で、採用未判定。旧成人15案は別系列の比較履歴として、11案を差分規則の再検証候補、4案を参考に分類した。最新2体の56箱×2姿勢＝112行の寸法と、336面の整数UVを読み取り照合した。

[完成条件・棚卸し索引](design-person/01-01/completion/README.md) ／ [棚卸しPDF 10頁](design-person/01-01/completion/review.pdf) ／ [成人15案の分類](design-person/01-01/completion/adult-inventory.md) ／ [採否・未決事項](design-person/01-01/completion/decision-register.md)。PDFは**1頁→2頁**から。新しい年齢・体格モデルは制作していない。年齢代表、範囲・組合せ上限、正式な目線・座高等の測定基準、最新原本での派生合格が残る。

**次の作業：** 標準候補2体と測定方法の採否、変形軸と範囲を決め、年齢代表と未確認の端・補間境界だけを比較する。静的座高が未設定の間も01-01は未完。関節軸・可動域・動作中の接触は01-02、肌・顔立ち・髪・服は02。

[01-01索引](design-person/01-01/README.md)。

### 比較履歴｜v17・BODY-R1の女性原本

**01-01 v17：女性B-F2の左右前腕の断面だけを調整した採用前比較。** 修正元は `b42f7be` のv16。男性の「前腕÷上腕」を幅・厚みごとに測り、女性の上腕2.0×2.0uへ掛ける。女性の前腕は1.55×1.45uから**約1.904762×1.809524u**へ。上腕・腕長・前腕中心・支点・掌と指、胴の奥行きなどを引き継ぐ。男性B-M2は比率の参照のみ。

[比較PDF（A3縦7頁）](design-person/01-01/roughs/b-m2-b-f2/v17/review.pdf)は **2頁（女性の右腕）→3頁（女性の左腕）**から。無地グレーの正面・真横・斜めを同じ縮尺・照明で前後比較する。1頁は男性の参照と左右の実寸・比率、4頁は女性全身、5頁は肘・手首の接合、6頁はUV診断、7頁は変更UV・確認範囲・原本への案内。

女性×2姿勢×無地／チェック／1px線の6原本を追加し、男性はv16の6原本を参照する。女性の左右前腕でUV8面だけを調整し、全336面中の残る328面のUVを保持。面の実寸が変わるのは前腕の計12面。PNGは各24pxの未使用透明画素だけを補い、既存画素と顔8×8枠を保持する。

[設計書・寸法表](design-person/01-01/roughs/b-m2-b-f2/v17/design.md) ／ [女性6原本・男性参照](design-person/01-01/roughs/b-m2-b-f2/v17/models/README.md) ／ [比較図版](design-person/01-01/roughs/b-m2-b-f2/v17/figures/) ／ [全336面CSV](design-person/01-01/roughs/b-m2-b-f2/v17/uv-faces.csv) ／ [変更UV8面CSV](design-person/01-01/roughs/b-m2-b-f2/v17/uv-changed-faces.csv) ／ [刊行・検版記録](design-person/01-01/roughs/b-m2-b-f2/v17/publication-audit.md)。数値検査、全頁の目視、GitHub固定版の再取得は刊行記録で確認範囲を分ける。採用はレビュー待ち。

### v16の比較履歴・v17の直接修正元

**01-01 v16：男女とも胴の奥行きだけを調整した採用前比較。** 修正元は `a50db0b` のv15。胴は男性2.8→2.2u／女性2.6→2.0u、腰は男性2.4u／女性2.2uのまま。前後の中心を固定し、腹側・背中側を各0.3u内側へ入れる。胴の幅・高さと、v15の男性の掌・女性の胸郭などは引き継ぐ。

[比較PDF（A3縦7頁）](design-person/01-01/roughs/b-m2-b-f2/v16/review.pdf)は **2頁（男性の胴）→3頁（女性の胴）**から。無地グレーの真横・斜めを同じ縮尺・照明で前後比較する。4頁は男女の全身、5頁は接合断面、6頁はUV診断、7頁は変更UV・確認範囲・原本への案内。

男女×2姿勢×無地／チェック／1px線の12原本。UVは胴の東西・上下面だけ奥行きの割当を3→2pxへ縮め、残る328面・顔8×8枠・48×96px画像を保持する。全336面は男女の重複しない面数で、姿勢・表示違いを重複計上しない。

[設計書・寸法表](design-person/01-01/roughs/b-m2-b-f2/v16/design.md) ／ [12編集原本](design-person/01-01/roughs/b-m2-b-f2/v16/models/README.md) ／ [比較図版](design-person/01-01/roughs/b-m2-b-f2/v16/figures/) ／ [全336面CSV](design-person/01-01/roughs/b-m2-b-f2/v16/uv-faces.csv) ／ [変更8面CSV](design-person/01-01/roughs/b-m2-b-f2/v16/uv-changed-faces.csv) ／ [刊行・検版記録](design-person/01-01/roughs/b-m2-b-f2/v16/publication-audit.md)。数値検査、全頁の目視、GitHub固定版の再取得は刊行記録で確認範囲を分ける。採用はレビュー待ち。

### v15の比較履歴・v16の直接修正元

**01-01 v15：男性の掌、女性の胸郭・胴だけを無地で比べる採用前の次版。** 修正元は `68ebafc` のv14。男性の掌を前腕の手首面と同じ幅2.0×厚み1.9uへ、女性の胸郭幅6.2u・胴幅4.9u・左右胸各3.1uへ。等身・頭・脚・腕の長さ、指と親指の支点、腰は引き継ぐ。

[比較PDF（A3縦14頁）](design-person/01-01/roughs/b-m2-b-f2/v15/review.pdf)は **2頁（男性の開き手）→5頁（女性の全身）**から。3頁は腕下ろしの手首、6頁は女性の胸郭・胴の正面・真横・斜め。前後を同じ縮尺・照明の無地グレーで並べる。7〜11頁はチェック・1px線・アトラス、12〜13頁は寸法・変更面台帳、14頁は原本と検証範囲。

顔8×8は空の無地。全身は48×96pxと整数UVを引き継ぎ、変更した面の実寸と画素密度を更新する。男女×2姿勢×無地／チェック／1px線の12原本。顔・髪・服・肌の描き込みは含めない。

[設計書・寸法表](design-person/01-01/roughs/b-m2-b-f2/v15/design.md) ／ [12編集原本](design-person/01-01/roughs/b-m2-b-f2/v15/models/README.md) ／ [比較図版](design-person/01-01/roughs/b-m2-b-f2/v15/figures/) ／ [全336面CSV](design-person/01-01/roughs/b-m2-b-f2/v15/uv-faces.csv) ／ [変更6箱36面CSV](design-person/01-01/roughs/b-m2-b-f2/v15/uv-changed-faces.csv) ／ [刊行・検版記録](design-person/01-01/roughs/b-m2-b-f2/v15/publication-audit.md)。数値検査、図版・PDFの目視、固定コミット再取得の確認範囲は刊行記録で個別に扱う。採用確定・MOD実装は行わない。

### v14の比較履歴・v15の直接修正元

**01-01 v14：現在の等身・頭の大きさ・箱構成を保つ、顔8×8と全身整数UVの採用前比較。** 修正元は `538d232` のv13。男女の形状・小数寸法・関節支点を保持し、UVと塗り原本だけを更新した。

[比較PDF（A3縦24頁）](design-person/01-01/roughs/b-m2-b-f2/v14/review.pdf)は **2頁（顔8×8と透過レイヤー）→7・8頁（男女の全身試し塗り）**から。3・4頁は顔の3状態×3方向、5・6頁は全身の3状態×3方向、9・10頁は2/4/8m相当、11〜13頁は境界・細い面、14・15頁はテンプレートと共通ルール、16〜23頁は全336面台帳。

顔正面は8×8px、全身は必要な面と1px以上の余白を先に配置した **48×96px**。整数UVと1u＝1pxの密度は別条件として、全336面の実寸・割当px・伸縮を記録。男女×2姿勢×無地／チェック／試し塗りの12原本に、編集できる顔ベース・目・眉・口の8×8レイヤーを保存した。

[設計書](design-person/01-01/roughs/b-m2-b-f2/v14/design.md) ／ [共通UVルール](design-person/01-01/roughs/b-m2-b-f2/v14/common-uv-rules.md) ／ [12編集原本](design-person/01-01/roughs/b-m2-b-f2/v14/models/README.md) ／ [塗れるテンプレート](design-person/01-01/roughs/b-m2-b-f2/v14/templates/README.md) ／ [透過レイヤー](design-person/01-01/roughs/b-m2-b-f2/v14/layers/README.md) ／ [336面CSV](design-person/01-01/roughs/b-m2-b-f2/v14/uv-faces.csv) ／ [刊行監査](design-person/01-01/roughs/b-m2-b-f2/v14/publication-audit.md)。

形状保持・整数座標・画像内・非重複・最小1px余白・合成PNGを照合。公式Blockbenchのレイヤーメソッドで読込・保存・合成と1px編集を確認した。顔8:6と箱の展開切断部のチェック位相は例外として可視化し、肌色の境界と襟・袖口・裾の連続を確認。フルGUIインポート・MOD実機・採用確定は未実施。

### v13の比較履歴

**01-01 v13：v12から胴の横幅とUVだけを更新した採用前比較。** 男性の胴5.9→5.3u／腰5.5u、女性の胴5.7→5.1u／腰5.3u。腰より左右各0.1u細くする。胴の高さ・奥行き、腰・太もも・女性胸・腕・手はv12を保持。

[比較PDF（A3縦23頁）](design-person/01-01/roughs/b-m2-b-f2/v13/review.pdf)は **2頁（男性の胴幅）→3頁（女性の胴幅）**から。4・5頁は全身の無地/1pxチェック、6・7頁は腰、8・9頁は左右の手、10頁はピクセルの端数、11〜14頁はUV展開、15〜22頁は全336面の寸法・画素数・UV範囲、23頁は出典・原本。

1m＝16u・1u＝1px。Box配置の面別UVと64×64pxの無地・1pxチェック画像を原本に内蔵。形状・姿勢の原本4点（男女×2姿勢）を表示違いで保存した計8ファイル、比較図8枚、全56箱・重複を除く336面の台帳を回収した。指・首の短辺1u未満は128面として記録し、丸めや局所的な高解像度化は行わない。[設計書](design-person/01-01/roughs/b-m2-b-f2/v13/design.md) ／ [編集原本一覧](design-person/01-01/roughs/b-m2-b-f2/v13/models/README.md) ／ [UV図](design-person/01-01/roughs/b-m2-b-f2/v13/uv/README.md) ／ [全336面CSV](design-person/01-01/roughs/b-m2-b-f2/v13/uv-faces.csv)。

設計時の修正元はGitHub `68b182958adf3c4fba3b974786761c19cfea1fc6` のv12原本4点。[修正元](design-person/01-01/roughs/b-m2-b-f2/v13/source-register.md)。今回は前作業環境の検版済み23頁版を再生成せず回収し、**GitHub保存・固定コミット再取得確認済み（資料保存点 `4753a39`）**。保存対象PDFはSHA-256 `e30dd52a…`、元の目視検版PDF `1a00f52b…` と全23頁の描画・テキストが一致する既存の可逆圧縮版。[回収記録](design-person/01-01/roughs/b-m2-b-f2/v13/recovery-checkpoint.md) ／ [刊行・検版記録](design-person/01-01/roughs/b-m2-b-f2/v13/publication-audit.md)。形状保持・実UV・内蔵画像も再確認済み。採用はレビュー待ち。

### 比較履歴

[v12の原本・PDF・確認記録](design-person/01-01/roughs/b-m2-b-f2/v12/publication-audit.md)は直接の修正元として保持。v12で済んだ胴短縮・太もも延長・女性胸立方体・腕比率・手はv13で再変更していない。

[v11の原本・PDF・確認記録](design-person/01-01/roughs/b-m2-b-f2/v11/publication-audit.md)は比較履歴として保持する。v11当時は原本4点・図版11枚・PDF14頁、独立数値確認468項目・失敗0、保存点 `1dde281` の41ファイル再取得を確認した。腰の小型化を引き継ぎ、胸2.1u・腕脚48：52・太もも全要素固定の旧条件は最新の統合指示で差し替える。

[v10の原本・PDF・確認記録](design-person/01-01/roughs/b-m2-b-f2/v10/publication-audit.md)では原本4点・図版10枚・PDF13頁、独立数値確認496項目・失敗0、保存点 `5ef55fe` の39ファイル再取得を確認した。v10当時の太もも外面を腰に合わせる変更は今回の条件とは区別する。[v09の記録](design-person/01-01/roughs/b-m2-b-f2/v09/publication-audit.md)と以前の版、[成人15案・30頁PDF](design-person/01-01/review.pdf)も比較履歴として保持する。

[既存の素体照合手順](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/specs/01.0-natural-body.md)と[原本記録](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/sources.md)から、同じ人物の元画像・編集原本・人物ID・採用範囲を確認する。旧V2のR79は同条件で使える比較原本であり、新LifeRPの採用原本や全年齢の標準寸法と同一視しない。原本未確認の部位は未確認のまま。BODY-R1を継承する設計基盤はBODY-R5。現在のレビュー対象は、BODY-R5と確認済みv09を結ぶ冒頭のFINAL-REVIEW-R2。正式採用は未決。v17と以前の比較は原本の履歴として保持し、関節・動作・実装の合格へ読み替えない。
