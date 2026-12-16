# LifeRP｜設計26章の進捗

章は設計の分野、制作フェーズは作業の段階。章番号と既存の採否は変更しない。

**第01章｜次期人体素体の設計に着手。** [01-01の比較条件](design-person/01-01/next-body-study.md)。採用済み01-01は維持。新規原本・造形レビューは未実施。

**進め方：テーマごとに比較・判断し、GitHubで保存を確認してから次へ進む。** [テーマ別レビューとGitHub反映](review-workflow.md)。

**2026-12-16 JST｜01-02 J3：手の造形を差し戻し。** [レビュー結果と次の確認](design-person/01-02/contact-response/joint-contact-r3/hand-review.md)。01-01は維持。01-02は未完了。下記のJ3は差し戻し時点の比較資料。

**2026-12-16 JST｜[01-02 J3 比較候補](design-person/01-02/contact-response/joint-contact-r3/README.md)**　最初の判定は[手と腕の連動・等速23.4秒](design-person/01-02/contact-response/joint-contact-r3/hand.mp4)。[比較PDF 13頁](design-person/01-02/contact-response/joint-contact-r3/review.pdf) ／ [原本と映像時刻](design-person/01-02/contact-response/joint-contact-r3/index.md) ／ [検証台帳](design-person/01-02/contact-response/joint-contact-r3/register.csv)。01-01は維持。J2差し戻しに対する比較で、外観判断と正式採用は保留。

**J2差し戻しの履歴。** [修正指示と更新ルール](design-person/01-02/j2-revision-handoff.md)を参照。以下のJ2資料は数値試験・当時のレビューの履歴。J3の比較は上記を参照。

**2026-12-16 JST ｜ [01-02 関節と身体の接点 J2](design-person/01-02/contact-response/joint-contact-r2/README.md)**　[レビューPDF・12頁](design-person/01-02/contact-response/joint-contact-r2/review.pdf) ／ [三面・等速とスロー](design-person/01-02/contact-response/joint-contact-r2/index.md) ／ [検証台帳](design-person/01-02/contact-response/joint-contact-r2/register.csv)。01-01正式採用とB方針を継承。10体の数値試験まで。外観・ゲーム内確認・01-02採用は保留。以下の旧版の記述は各保存時点の履歴。

**01-01「素体と体格差」設計完了・正式採用（2026-12-13 JST）。** 大きめは成人標準・LeanをB、薄い胸郭をA。女性の掌は前腕の手首側に合わせた修正版。[採用記録と固定原本](design-person/01-01/adoption-accepted-01-01.md)。以下のレビューや未採用表記は各保存時点の履歴。

設計の採否、PDFの刊行、実機検証は別管理。2026-12-16 JST更新。01-01は今回の刊行状態、その他の行は移行時点の状態を保持し、旧資料の完成率を流用しない。[フェーズ順と範囲](phase-sequence.md) ／ [更新ルール](phase-publication.md)

## 比較履歴｜基準D1体の下側露出修正 v09（当時の記録）

**v08の基準D（v06 D-standardを保持）の複製1体だけを、角度と配置で修正したv09。正式採用なし・大小未展開。** 左右各1個の立方体とハの字、胸郭・胴を保ち、上下の白丸位置を胸郭内に収めた。下端余裕は **+0.020957u**。前へのふくらみと胴が奥へ引く輪郭は残るが、出幅は **17.89%減**（1.057233→0.868137u）。

[レビューPDF・A3横9頁](design-person/01-01/bust-cube-study/v09/review.pdf) ／ [索引・結果](design-person/01-01/bust-cube-study/v09/README.md) ／ [修正原本1体・比較原本](design-person/01-01/bust-cube-study/v09/models/README.md) ／ [設計と変更値](design-person/01-01/bust-cube-study/v09/design.md)。最初は **1頁→3・4頁→5頁→6頁**。真横・斜め下・断面を同じ縮尺で比較し、出幅の変化は8頁に記録した。01-01の比較設計までとし、MOD実装・01-02へ進まない。

## 比較履歴｜2立方体・角基準の形の差 v08（当時の記録）

**v06 D-standard（修正前）を見た目の基準として保持し、一辺・基準点・面方向から7代表点＋複合2点を比較したv08。正式採用なし。** 白丸はup/south共有辺と側面断面の交点。v06の辺全体は胸郭内だったため、標準原本はバイト保持。v07の前方移動DとUは比較履歴へ戻し、先端面の全面露出条件を撤回した。

[レビューPDF・A3横24頁](design-person/01-01/bust-cube-study/v08/review.pdf) ／ [索引・結果](design-person/01-01/bust-cube-study/v08/README.md) ／ [編集原本11点](design-person/01-01/bust-cube-study/v08/models/README.md) ／ [編集原本ZIP](design-person/01-01/bust-cube-study/v08/editable-models.zip) ／ [設計式と失敗位置](design-person/01-01/bust-cube-study/v08/design.md) ／ [刊行記録](design-person/01-01/bust-cube-study/v08/publication-audit.md)。最初は **2頁→4・5頁→6頁→8頁**。小ぶり・外寄り・小ぶり＋低めは比較条件に合格。大きめ・高め・低めの重み表現には外観不合格が残り、中央寄りと大きめ＋外寄りは幾何も不成立。不合格図と最初に崩れる条件を保存した。B-F2 v17・BODY-R5・旧版は保持し、MOD実装・01-02へ進まない。

## 比較履歴｜下向き配置比較 v07（当時の記録）

**下向き配置比較 v07：D-standard 1体だけを修正。トップ面の四隅・四辺・全面露出は通過、付け根に空きが残り総合不合格。正式採用なし。** 上向きは最新レビュー「形はとてもいい」を優先し、v06原本をそのまま見た目の基準に保持する。全サイズの接続合格とは扱わない。

[レビューPDF・A3横12頁](design-person/01-01/bust-cube-study/v07/review.pdf) ／ [索引と結果](design-person/01-01/bust-cube-study/v07/README.md) ／ [編集原本1体・比較用2原本](design-person/01-01/bust-cube-study/v07/models/README.md) ／ [設計と失敗位置](design-person/01-01/bust-cube-study/v07/design.md) ／ [刊行記録](design-person/01-01/bust-cube-study/v07/publication-audit.md)。最初は **3頁→4頁→5・6頁→8・9頁**。面の改善と接続の不成立を分け、標準が通っていないため大小・中間角度・Lean・薄い胸郭への新規展開を止めた。v06の上向き5点を含む12原本、B-F2 v17、BODY-R5は保持。MOD実装・正式採用・01-02へ進まない。

## 前の追加比較｜v06（当時の記録）

以下はv06・v07当時の記録。現在の追加比較と条件は冒頭のv09を優先する。

**追加比較 BUST-SIZE-SHAPE v06：立方体一辺・ハの字の開き・トップ面の上下角を独立入力にした12例。全12例外観不合格・正式採用なし。** 胸郭接続などの数値の形状条件は4例通過・8例不通過。サイズは一辺で変更し、出幅は結果として測定する。サイズから角度への自動連動や選択式の型にはしない。寸法・角度は検証値で、採用値・許容範囲は未設定。

[レビューPDF・A3横17頁](design-person/01-01/bust-cube-study/v06/review.pdf) ／ [索引・結果](design-person/01-01/bust-cube-study/v06/README.md) ／ [編集原本12点](design-person/01-01/bust-cube-study/v06/models/) ／ [配置式と失敗記録](design-person/01-01/bust-cube-study/v06/design.md) ／ [独立幾何検査](design-person/01-01/bust-cube-study/v06/data/independent-geometry.json)。最初は **3頁 → 5・6頁 → 7〜10頁 → 15頁**。初回上下2例の外観不合格を受け、表示・非表示で胸郭の段と箱の露出を切り分け、指定の対照と薄い胸郭・Leanの背面診断に限定した。数値通過のU-standardにも胴前面方向の離隔0.485418uがあり、全面密着とは扱わない。B-F2 v17・BODY-R5の胸郭と胴を保持し、正式採用・MOD実装・01-02へ進めない。

[v05の25点比較と16頁PDF](design-person/01-01/bust-cube-study/v05/README.md)、[v04の不採用記録](design-person/01-01/bust-cube-study/v04/README.md)は履歴として保持する。

### 前の追加比較｜BUST-CONNECTION v03

**追加比較 BUST-CONNECTION v03：現行と候補の2体で、胸郭・バスト・胴の接続を比較。** B-F2 v17の胸郭・胴、出幅0.64u、測定直立と照明を固定した。候補は接続の幾何条件を満たすが、左右一続きの広い前面が残り、外観は未採用。下端を胸郭底辺へ揃える指定は撤回し、底面・段差と奥の隙間を分けて確認する。

[比較PDF・A3横8頁](design-person/01-01/bust-cube-study/v03/review.pdf) ／ [索引・結果と限界](design-person/01-01/bust-cube-study/v03/README.md) ／ [編集原本2体](design-person/01-01/bust-cube-study/v03/models/README.md) ／ [刊行記録](design-person/01-01/bust-cube-study/v03/publication-audit.md)。最初は **1頁 → 3頁 → 4・5頁**。現行の下端には微小な隙間を追加検出し、候補の断面と並べた。PDF検版結果は刊行記録参照。標準原本・BODY-R5・v02を保持し、サイズ差・離れ型・下がり型は外観レビュー前に展開しない。

### 前の追加比較｜BUST-PIVOT v02

**追加比較 BUST-PIVOT v02：バストの形態軸・胸郭内支点・薄い胸郭を比較した24頁版。自然な付け根の外観は未解決。** 保存済みv01の小さめ1体を引き継ぎ、見た目を保って支点を移した。27原本のうち幾何成立23、意図した失敗例4。装甲感が残るため外観合格は0件で、離れ＋下がりと小・標準・大の展開は行っていない。

[比較PDF・24頁](design-person/01-01/bust-cube-study/v02/review.pdf) ／ [索引・採否](design-person/01-01/bust-cube-study/v02/README.md) ／ [編集原本27点](design-person/01-01/bust-cube-study/v02/models/README.md) ／ [刊行記録](design-person/01-01/bust-cube-study/v02/publication-audit.md)。最初は **7〜10頁（R5・支点・間隔・高低）→14頁（支点の再試行）→19・21頁（独立表現の限界と採否）**。形の洗い出しは3〜6頁、Lean・薄い胸郭は15〜18・20頁。標準男女・BODY-R5・骨格・体格・姿勢原本は保持。01-02・MOD実装・正式採用へ進めない。

### 保存済みの基盤｜BODY-R5

**P01-01-BODY-R5：付け根を保つ小さめ、正面で斜めに走る最前辺、男女3種ずつの骨格代表をまとめたレビュー反映版。正式採用はレビュー待ち。** 標準B-M2 v16・B-F2 v17、下腹の独立入力、保存姿勢とBODY-R4を保持。現行72体格の小さめ3ケースだけを更新し、69ケースは保存原本参照。骨格代表の図には入力値と実寸を分けて併記する。R5の追加比較20ケースと、影響する静止6姿勢を別に記録した。新原本は計75点。

[本版の索引](design-person/01-01/body-r5/README.md) ／ [設計書](design-person/01-01/body-r5/design.md) ／ [比較PDF・119頁](design-person/01-01/body-r5/review.pdf) ／ [編集原本](design-person/01-01/body-r5/models/README.md) ／ [測定契約](design-person/01-01/body-r5/measurement-contract.md)。最初は **6〜11頁（修正前後と辺の角度）→17・18頁（男性3骨格と肩）→26・27頁（女性3骨格と肩）→30〜32頁（出幅と中間角度）**。保存標準・大きめとの再比較は45〜50頁。

影響する新6姿勢は43・44頁。自然立ち・直立・胸張り・片足支持は静止確認済み。**前かがみ・身構えは同側上腕と交差するため、この新しい胸形状との組合せを不許容**とする。保存R4の不許容3件も解除していない。原本ハッシュ・全頁目視・固定コミット再取得は[刊行記録](design-person/01-01/body-r5/publication-audit.md)、受け渡し先は[影響確認](design-person/01-01/body-r5/phase-impact.md)。

前版の[BODY-R4・119頁と照合済み原本](design-person/01-01/body-r4/README.md)、[BODY-R3](design-person/01-01/body-r3/README.md)、[BODY-R2](design-person/01-01/body-r2/README.md)、[BODY-R1](design-person/01-01/body-r1/README.md)を保持。現行モデルはBODY-R5のケース台帳が選び、R4の追加比較・保存姿勢は履歴参照を維持する。次は今回版の見え方のレビュー。正式採用・01-02・MOD実装・Codex起動には進めない。


| 番号 | 設計章 | 現在地 | PDF |
|---|---|---|---|
| 01 | [人の設計](phase-01-person.md) | 01-01設計完了・正式採用。[01-02 J3 比較候補](design-person/01-02/contact-response/joint-contact-r3/README.md) の最初の判定は手と腕。[J3 PDF](design-person/01-02/contact-response/joint-contact-r3/review.pdf)。J3の手の造形は差し戻し。その他の外観・実機は未採用。履歴として[01-02 J2](design-person/01-02/contact-response/joint-contact-r2/README.md) の数値試験と [12頁のレビュー](design-person/01-02/contact-response/joint-contact-r2/review.pdf) を保存。外観は差し戻し。[修正指示](design-person/01-02/j2-revision-handoff.md)。実機・正式採用は未実施。 | [01-01採用記録と固定原本](design-person/01-01/adoption-accepted-01-01.md) ／ [高さ比較PDF](design-person/01-01/adoption-height-review/review.pdf) |
| 02 | 人物の外見・既製服 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 03 | 素材・資源 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 04 | 植物・菌類 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 05 | 動物・生態 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 06 | 食材・既存料理 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 07 | 道具・家具・生活用品 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 08 | 道路の乗り物 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 09 | 鉄道の車両 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 10 | 船と航空機 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 11 | 競技・文化・娯楽 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 12 | 製作・改造・新製品 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 13 | 住宅・施設・街区 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 14 | 地形・地表・歩行 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | [旧64頁版・比較用](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/design-01/review.pdf) |
| 15 | 水域・水辺 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 16 | 空・気候・火山 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 17 | 植生・生息域の配置 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 18 | 大陸・国・都市圏の配置 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 19 | 交通網・物流 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 20 | 生活設備・復旧 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 21 | 生活時間・家庭・キャラメイク | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 22 | NPC・人間関係・学習 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 23 | 仕事・市場・創業 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 24 | 法律・公共サービス | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 25 | 季節・経年・継承 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |
| 26 | 操作・共有・更新の全体確認 | 新番号に旧資料を対応済み。個別設計の移行・再評価は未実施 | 新構成のPDFは未確認 |

**次：** v09の1頁で真横・斜め下、3・4頁で外側断面と下端余裕、5・6頁で胸郭下の断面なしと上下辺・下面の包含を確認し、基準D1体の見え方をレビューする。出幅17.89%減は8頁。大小は未展開で、正式採用なし。01-01の比較設計までとし、MOD実装・01-02へ進まない。

## 比較・保存履歴

### P01-01-COMP-R1の作業履歴

以下はBODY-R1着手前の記録。現在の状態・次の作業には上記を用いる。

**P01-01-COMP-R1：完成条件7項目と成人15案の棚卸しを整理。01-01全体は未完成。** 最新の標準候補は男性B-M2 v16・女性B-F2 v17で、採用未判定。旧成人15案は別系列の比較履歴として、11案を差分規則の再検証候補、4案を参考に分類した。最新2体の56箱×2姿勢＝112行の寸法と、336面の整数UVを読み取り照合した。

[完成条件・棚卸し索引](design-person/01-01/completion/README.md) ／ [棚卸しPDF 10頁](design-person/01-01/completion/review.pdf) ／ [成人15案の分類](design-person/01-01/completion/adult-inventory.md) ／ [採否・未決事項](design-person/01-01/completion/decision-register.md)。PDFは**1頁→2頁**から。新しい年齢・体格モデルは制作していない。年齢代表、範囲・組合せ上限、正式な目線・座高等の測定基準、最新原本での派生合格が残る。

**次の作業：** 標準候補2体と測定方法の採否、変形軸と範囲を決め、年齢代表と未確認の端・補間境界だけを比較する。静的座高が未設定の間も01-01は未完。関節軸・可動域・動作中の接触は01-02、肌・顔立ち・髪・服は02。

### v17の形状比較・標準女性候補

**01-01 v17：女性B-F2の左右前腕の断面だけを調整した採用前比較。** 修正元は `b42f7be` のv16。男性の「前腕÷上腕」を幅・厚みごとに測り、女性の上腕2.0×2.0uへ掛ける。女性の前腕は1.55×1.45uから**約1.904762×1.809524u**へ。上腕・腕長・前腕中心・支点・掌と指、胴の奥行きなどを引き継ぐ。男性B-M2は比率の参照のみ。

[比較PDF（A3縦7頁）](design-person/01-01/roughs/b-m2-b-f2/v17/review.pdf)は **2頁（女性の右腕）→3頁（女性の左腕）**から。無地グレーの正面・真横・斜めを同じ縮尺・照明で前後比較する。1頁は男性の参照と左右の実寸・比率、4頁は女性全身、5頁は肘・手首の接合、6頁はUV診断、7頁は変更UV・確認範囲・原本への案内。

女性×2姿勢×無地／チェック／1px線の6原本を追加し、男性はv16の6原本を参照する。女性の左右前腕でUV8面だけを調整し、全336面中の残る328面のUVを保持。面の実寸が変わるのは前腕の計12面。PNGは各24pxの未使用透明画素だけを補い、既存画素と顔8×8枠を保持する。

[設計書・寸法表](design-person/01-01/roughs/b-m2-b-f2/v17/design.md) ／ [女性6原本・男性参照](design-person/01-01/roughs/b-m2-b-f2/v17/models/README.md) ／ [比較図版](design-person/01-01/roughs/b-m2-b-f2/v17/figures/) ／ [全336面CSV](design-person/01-01/roughs/b-m2-b-f2/v17/uv-faces.csv) ／ [変更UV8面CSV](design-person/01-01/roughs/b-m2-b-f2/v17/uv-changed-faces.csv) ／ [刊行・検版記録](design-person/01-01/roughs/b-m2-b-f2/v17/publication-audit.md)。数値検査、全頁の目視、GitHub固定版の再取得は刊行記録で確認範囲を分ける。採用はレビュー待ち。

### v16当時の記録・v17の直接修正元

**01-01 v16：男女とも胴の奥行きだけを調整した採用前比較。** 修正元は `a50db0b` のv15。胴は男性2.8→2.2u／女性2.6→2.0u、腰は男性2.4u／女性2.2uのまま。前後の中心を固定し、腹側・背中側を各0.3u内側へ入れる。胴の幅・高さと、v15の男性の掌・女性の胸郭などは引き継ぐ。

[比較PDF（A3縦7頁）](design-person/01-01/roughs/b-m2-b-f2/v16/review.pdf)は **2頁（男性の胴）→3頁（女性の胴）**から。無地グレーの真横・斜めを同じ縮尺・照明で前後比較する。4頁は男女の全身、5頁は接合断面、6頁はUV診断、7頁は変更UV・確認範囲・原本への案内。

男女×2姿勢×無地／チェック／1px線の12原本。UVは胴の東西・上下面だけ奥行きの割当を3→2pxへ縮め、残る328面・顔8×8枠・48×96px画像を保持する。全336面は男女の重複しない面数で、姿勢・表示違いを重複計上しない。

[設計書・寸法表](design-person/01-01/roughs/b-m2-b-f2/v16/design.md) ／ [12編集原本](design-person/01-01/roughs/b-m2-b-f2/v16/models/README.md) ／ [比較図版](design-person/01-01/roughs/b-m2-b-f2/v16/figures/) ／ [全336面CSV](design-person/01-01/roughs/b-m2-b-f2/v16/uv-faces.csv) ／ [変更8面CSV](design-person/01-01/roughs/b-m2-b-f2/v16/uv-changed-faces.csv) ／ [刊行・検版記録](design-person/01-01/roughs/b-m2-b-f2/v16/publication-audit.md)。数値検査、全頁の目視、GitHub固定版の再取得は刊行記録で確認範囲を分ける。採用はレビュー待ち。

### v15当時の記録・v16の直接修正元

**01-01 v15：男性の掌、女性の胸郭・胴だけを無地で比べる採用前の次版。** 修正元は `68ebafc` のv14。男性の掌を前腕の手首面と同じ幅2.0×厚み1.9uへ、女性の胸郭幅6.2u・胴幅4.9u・左右胸各3.1uへ。等身・頭・脚・腕の長さ、指と親指の支点、腰は引き継ぐ。

[比較PDF（A3縦14頁）](design-person/01-01/roughs/b-m2-b-f2/v15/review.pdf)は **2頁（男性の開き手）→5頁（女性の全身）**から。3頁は腕下ろしの手首、6頁は女性の胸郭・胴の正面・真横・斜め。前後を同じ縮尺・照明の無地グレーで並べる。7〜11頁はチェック・1px線・アトラス、12〜13頁は寸法・変更面台帳、14頁は原本と検証範囲。

顔8×8は空の無地。全身は48×96pxと整数UVを引き継ぎ、変更した面の実寸と画素密度を更新する。男女×2姿勢×無地／チェック／1px線の12原本。顔・髪・服・肌の描き込みは含めない。

[設計書・寸法表](design-person/01-01/roughs/b-m2-b-f2/v15/design.md) ／ [12編集原本](design-person/01-01/roughs/b-m2-b-f2/v15/models/README.md) ／ [比較図版](design-person/01-01/roughs/b-m2-b-f2/v15/figures/) ／ [全336面CSV](design-person/01-01/roughs/b-m2-b-f2/v15/uv-faces.csv) ／ [変更6箱36面CSV](design-person/01-01/roughs/b-m2-b-f2/v15/uv-changed-faces.csv) ／ [刊行・検版記録](design-person/01-01/roughs/b-m2-b-f2/v15/publication-audit.md)。数値検査、図版・PDFの目視、固定コミット再取得の確認範囲は刊行記録で個別に扱う。採用確定・MOD実装は行わない。

### v14当時の記録

**01-01 v14：現在の等身・頭の大きさ・箱構成を保つ、顔8×8と全身整数UVの採用前比較。** 修正元は `538d232` のv13。男女の形状・小数寸法・関節支点を保持し、UVと塗り原本だけを更新した。

[比較PDF（A3縦24頁）](design-person/01-01/roughs/b-m2-b-f2/v14/review.pdf)は **2頁（顔8×8と透過レイヤー）→7・8頁（男女の全身試し塗り）**から。3・4頁は顔の3状態×3方向、5・6頁は全身の3状態×3方向、9・10頁は2/4/8m相当、11〜13頁は境界・細い面、14・15頁はテンプレートと共通ルール、16〜23頁は全336面台帳。

顔正面は8×8px、全身は必要な面と1px以上の余白を先に配置した **48×96px**。整数UVと1u＝1pxの密度は別条件として、全336面の実寸・割当px・伸縮を記録。男女×2姿勢×無地／チェック／試し塗りの12原本に、編集できる顔ベース・目・眉・口の8×8レイヤーを保存した。

[設計書](design-person/01-01/roughs/b-m2-b-f2/v14/design.md) ／ [共通UVルール](design-person/01-01/roughs/b-m2-b-f2/v14/common-uv-rules.md) ／ [12編集原本](design-person/01-01/roughs/b-m2-b-f2/v14/models/README.md) ／ [塗れるテンプレート](design-person/01-01/roughs/b-m2-b-f2/v14/templates/README.md) ／ [透過レイヤー](design-person/01-01/roughs/b-m2-b-f2/v14/layers/README.md) ／ [336面CSV](design-person/01-01/roughs/b-m2-b-f2/v14/uv-faces.csv) ／ [刊行監査](design-person/01-01/roughs/b-m2-b-f2/v14/publication-audit.md)。

形状保持・整数座標・画像内・非重複・最小1px余白・合成PNGを照合。公式Blockbenchのレイヤーメソッドで読込・保存・合成と1px編集を確認した。顔8:6と箱の展開切断部のチェック位相は例外として可視化し、肌色の境界と襟・袖口・裾の連続を確認。フルGUIインポート・MOD実機・採用確定は未実施。

### v13当時の記録

**01-01 v13：v12から胴の横幅とUVだけを更新した採用前比較。** 男性の胴5.9→5.3u／腰5.5u、女性の胴5.7→5.1u／腰5.3u。腰より左右各0.1u細くする。胴の高さ・奥行き、腰・太もも・女性胸・腕・手はv12を保持。

[比較PDF（A3縦23頁）](design-person/01-01/roughs/b-m2-b-f2/v13/review.pdf)は **2頁（男性の胴幅）→3頁（女性の胴幅）**から。4・5頁は全身の無地/1pxチェック、6・7頁は腰、8・9頁は左右の手、10頁はピクセルの端数、11〜14頁はUV展開、15〜22頁は全336面の寸法・画素数・UV範囲、23頁は出典・原本。

1m＝16u・1u＝1px。Box配置の面別UVと64×64pxの無地・1pxチェック画像を原本に内蔵。形状・姿勢の原本4点（男女×2姿勢）を表示違いで保存した計8ファイル、比較図8枚、全56箱・重複を除く336面の台帳を回収した。指・首の短辺1u未満は128面として記録し、丸めや局所的な高解像度化は行わない。[設計書](design-person/01-01/roughs/b-m2-b-f2/v13/design.md) ／ [編集原本一覧](design-person/01-01/roughs/b-m2-b-f2/v13/models/README.md) ／ [UV図](design-person/01-01/roughs/b-m2-b-f2/v13/uv/README.md) ／ [全336面CSV](design-person/01-01/roughs/b-m2-b-f2/v13/uv-faces.csv)。

設計時の修正元はGitHub `68b182958adf3c4fba3b974786761c19cfea1fc6` のv12原本4点。[修正元](design-person/01-01/roughs/b-m2-b-f2/v13/source-register.md)。今回は前作業環境の検版済み23頁版を再生成せず回収し、**GitHub保存・固定コミット再取得確認済み（資料保存点 `4753a39`）**。保存対象PDFはSHA-256 `e30dd52a…`、元の目視検版PDF `1a00f52b…` と全23頁の描画・テキストが一致する既存の可逆圧縮版。[回収記録](design-person/01-01/roughs/b-m2-b-f2/v13/recovery-checkpoint.md) ／ [刊行・検版記録](design-person/01-01/roughs/b-m2-b-f2/v13/publication-audit.md)。形状保持・実UV・内蔵画像も再確認済み。採用はレビュー待ち。

### v12当時の記録

**v12当時：01-01 v12「男女素体の最終レビュー反映・統合版」の採用前比較。直接の修正元はv11。** 男女とも胴を下から1.0u短くし、腰を1.0u上げ、太ももを付け根側へ1.0u伸ばす。膝・すね・足裏・全高は保持。胴と腰の幅・奥行きに段差を付け、女性胸は胸郭幅6.4uの半分に当たる各3.2u立方体へ。腕は肩・手首を保持した関節間50：50とし、男女別の太さと太化済みの手を引き継ぐ。 [v12設計書](design-person/01-01/roughs/b-m2-b-f2/v12/design.md) ／ [確認記録](design-person/01-01/roughs/b-m2-b-f2/v12/publication-audit.md)。

v12は編集原本4点・図版12枚・比較PDF15頁。4原本の静止形状・保持条件を独立確認し、図版12枚とPDF全15頁の目視検版を完了した。資料保存点 `4fa7ea3` の全47ファイルをGitHubから独立取得し、保存前とのハッシュ一致、4原本・12図版の読込、PDF全15頁の再描画一致を確認した。Blockbenchアプリ実開き・可動確認・採用確定は未実施。


**v11の保存履歴：** 原本4点・図版11枚・PDF14頁、独立数値確認468項目・失敗0、全頁目視と資料保存点 `1dde281` の41ファイル再取得を確認済み。[v11刊行監査](design-person/01-01/roughs/b-m2-b-f2/v11/publication-audit.md)。腰の小型化を引き継ぎ、胸2.1u・腕脚48：52・太もも全固定は今回の統合指示で差し替える。

**v10の保存履歴：** v09から腰・指・腕、女性胸と胴幅を調整。原本4点の独立数値確認496項目・失敗0、図版10枚・PDF全13頁検版と保存点 `5ef55fe` の全39ファイル再取得を確認済み。[v10刊行監査](design-person/01-01/roughs/b-m2-b-f2/v10/publication-audit.md)。太もも外面を腰に合わせた当時の条件は、今回の統合指示では適用しない。

**v09の比較履歴：** PDFは2頁（男性全身）→3頁（女性全身）から、4・5頁は黒輪郭、6頁は肩・腕、7頁は腰・脚、8頁は女性胸、9頁は実測値、10頁は編集原本と確認範囲。[v09の原本と計測定義](design-person/01-01/roughs/b-m2-b-f2/v09/design.md) ／ [v09刊行監査](design-person/01-01/roughs/b-m2-b-f2/v09/publication-audit.md)。

v09では回収した既存547ファイルをGitHubの06d856dと照合し、全件一致を確認してから作業を開始した。v09一式と入口5文書を刊行対象とし、旧版の保持は[保持監査](design-person/01-01/roughs/b-m2-b-f2/v09/preservation-audit.json)へ記録する。

**v08の保存履歴：** 基準版の既存510ファイルのうち入口5文書のみを変更し、他505ファイルの保持を照合した。v07全38ファイルも一致し、等長の基準案と未採用の長さ差案、刊行・再取得の記録を上書きしていない。[保持監査](design-person/01-01/roughs/b-m2-b-f2/v08/preservation-audit.json)。

v06配下の原本・画像・PDF・確認記録を変更せず保持する。

v05配下27ファイルと[確認記録](design-person/01-01/roughs/b-m2-b-f2/v05/publication-audit.md)を変更せず保持する。v04の原本・図版・PDFと[不合格記録](design-person/01-01/roughs/b-m2-b-f2/v04/requirements-audit.json)は保持する。v04の従来390項目検査に指の隣接順は含まれず、要求全体は不合格だった。当時の6図版・PDF全8頁のレイアウト検版とGitHub固定版再取得は確認済みであり、履歴を変更しない。[v03再取得記録](design-person/01-01/roughs/b-m2-b-f2/v03/proof/fixed-commit-reopen.json)、[v02の再取得記録](design-person/01-01/roughs/b-m2-b-f2/v02/proof/fixed-commit-reopen.json)、[従来30頁版の記録](design-person/01-01/proof/publication-verification.json)も各版の履歴として保持する。各版の数値検査・刊行、新01全体の完了、他フェーズ全体の影響照合、MOD実装・実機は別に扱う。
