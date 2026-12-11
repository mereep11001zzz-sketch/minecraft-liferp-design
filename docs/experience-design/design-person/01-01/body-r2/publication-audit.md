# BODY-R2｜設計資料の刊行・全頁検版記録

確認日：2026-12-11 JST。対象は01-01「素体と体格差」の **P01-01-BODY-R2、A3縦63頁**。設計と比較の検査結果を記録し、ユーザーによる正式採用、01-02、動作、MOD実装の成立とは分ける。

## 現在の状態

**原本・図の同一性照合、独立形状検査、101組版図版とPDF全63頁の目視検版が完了。残る刊行上の修正要求は0。正式採否はレビュー待ち。** GitHub保存点 `4c03bb623a640d4d1e59135163690bf09fce9a95` からの再取得照合も完了。PDF全63頁の描画と編集原本244点が保存版と一致した。結果と固定リンクは第6節に記録する。

- [設計判断](design.md) ／ [測定契約](measurement-contract.md) ／ [63頁PDF](review.pdf)
- [現行72ケースと編集原本の索引](models/README.md) ／ [頁・図・ケースの対応](page-map.json)
- [独立形状検査](proof/review-geometry-audit.json) ／ [有限89要求の境界検査](proof/review-boundary-audit.json)
- [全63頁の最終目視記録](proof/pdf-visual-review.json) ／ [最終頁画像のPNG・RGBハッシュ](proof/pdf-page-raster-manifest.json)
- [描画元の同一性](proof/render-source-audit.json) ／ [元描画台帳](proof/pdf-render-manifest.json) ／ [掲載図版台帳](proof/pdf-figure-manifest.json)

最初に見る頁は **1頁 → 2〜5頁 → 6〜8頁 → 9・10頁 → 17・18頁**。1頁は保持した男女の標準、2〜5頁は胸の修正前後、6〜8頁はバストだけの3段階、9・10頁は筋肉量と体脂肪の4象限、17・18頁は同一体格の静止姿勢。4m比較は11〜14頁、膝は15・16頁、許容条件と不許容の実モデルは19・20頁。

## 1. 継承と差分の範囲

本版の継承点は `1b1ddf46b9752bc152d74cc1edbc707f2b5634db`。開始時の `main` と照合してから作業した。男性B-M2 v16・女性B-F2 v17の `open` / `relaxed_down` 計4標準原本を保持し、旧成人15案へ戻していない。

BODY-R1の保存済み56ケースを一括再生成せず、**45ケースは既存原本を参照し、11ケースだけを更新**。16ケースを追加した現行72ケースを [ケース台帳](data/cases.json) にまとめる。静止姿勢6点と不許容診断2点は身体ケース数に加算しない。BODY-R1の追跡対象393ファイルは変更なし。[原本保持台帳](proof/source-preservation.json) と独立検査の `R1_archive_preservation` / `previous_56_change_scope` に範囲を記録した。

更新した原本を使う図だけを差し替え、変更のないR1の描画はハッシュを照合して継承した。修正前図は `before-`、反例は `diagnostic-` と日本語の状態名を付ける。旧形状を比較用の修正前図として示す場合と、現行ケースの図を区別する。過去の44頁PDFをそのまま綴じ込まず、本文・図・版表示をBODY-R2として全頁組み直した。

## 2. 設計・実モデル・数値の対応

| 対象 | 確認した内容と範囲 |
|---|---|
| 保存身体 | 独立検査で72ケース×3姿勢＝216モデルと、静止姿勢6モデルを再読取り。形状・接合・床・左右・差分の検査はPASS |
| 胸の取り付け | 左右の回転箱と前側の形を保持し、胸郭背面を越える隠れた取り付け部分だけを制限。Lean・薄胸郭・低筋量・高身長細身の4ケースを真横・背面・実箱断面で前後比較 |
| バスト独立性 | 標準胸郭・薄い胸郭・Leanの各3段階を比較。他の入力を固定し、胸の前方投影が小・標準・大の順になることを独立照合 |
| 筋肉量と体脂肪 | 男女とも低/高×低/高の4象限。同じ性別内で身長・骨格・姿勢・無地を固定し、女性はバスト入力も固定。近景と4mの正面・真横を掲載 |
| 膝 | 細身＋狭い腰の修正前後を全身と局所図で比較。太腿がすねを内外それぞれ所定の余裕で包み、すね・足や骨格基点を都合よく変更していないことを確認 |
| 静止姿勢 | 同一標準体格の自然立ち・背筋を伸ばす・少し前かがみを男女の正面と真横で比較。頭・肩・骨盤の注記は実座標、足裏はY=0。年齢や筋肉量から姿勢を決定しない |
| 有限の境界検査 | 89要求の内訳は追加接触なし84、目視を要する接触候補3、不許容2。これを連続入力全域の合格へ広げない。反例2モデルは20頁に掲載し、現行72ケースから除外 |
| 1ケース作成補助 | 既知ケースの完全再現、有限の新規補間ケース、範囲外入力拒否、既存出力保護の4件を [作成補助検査](proof/authoring-tool-audit.json) に記録。保存コレクションを再生成していない |

標準の胴は腰より幅・奥行きとも細いまま保持する。派生へ同じ比率を強制せず、旧正値合計1.35の上限と一律の張り出し上限を、接合・背面余裕・膝輪郭・部位交差の実形状検査へ置き換える。M10姿勢で許す接触の候補値は腹と上腕0.25u以下、前腕と太腿0.15u以下。SAT値は分離軸の投影重なりであり、人体の侵入距離や実際の体脂肪率ではない。

## 3. 図の出所と共通条件

元描画台帳は **154モデル記録・480ビュー**。すべてのモデルと画像のSHA-256が一致し、PDFで使った **383の異なる元ビュー・101組版図版** の対応を保存した。元ビュー480枚をすべて個別目視したという主張ではなく、刊行する101図版・63頁を検版した記録である。

Blender描画は継承元のレンダラーと保存した箱・回転・UVを使い、Cycles CPU・32 samples。標準的な全身図は36uの共通画面高、座位は30u、4mは水平画角70度・960×540pxのフレーム全体を使う。人物ごとにズームして体格差を消していない。胸・膝の寄り図は別の固定局所画角として明記する。2mの一部が画面外になるのは固定画角の条件で、56〜59頁に説明を付けた。

断面は実際の回転箱と切断面の交点から作成し、同じケースの前後で切断Xと表示範囲を固定。右胸の中央を通る面と交わらない箱は描かない。姿勢の位置マーカーも保存モデルから投影した注記である。原本の形を図の段階で補描・平滑化・追加箱によって修正していない。

更新・追加したモデルの胸面には48×160pxの拡張帯を使い、変更のない48×144pxのR1モデルは保持した。53頁では両方の実アトラスを示す。図横の日本語には状態・変更・固定条件・注目部位を添え、IDと寸法は再現用に併記した。詳しい手順は [描画・組版手順](tools/rendering.md) に保存する。

## 4. 全63頁の目視検版と修正

初回63頁PDFのSHA-256は `caa5188ced281b18616226ef1d51ab1812b8d9f11ed1ffbd45d4dd68e535a2f0`。120dpiで全頁を画像化し、1〜21頁・22〜42頁・43〜63頁の3担当で、すべての頁を個別に開いて確認した。縮小一覧だけを合格根拠にしていない。

初回記録は [1〜21頁](proof/pdf-visual-review-001-021.json)、[22〜42頁](proof/pdf-visual-review-022-042.json)、[43〜63頁](proof/pdf-visual-review-publication-initial.json) に保存。図抜け、文字切れ・文字化け、重なり、図とケースの対応、注記、同じ比較条件、現行原本との一致を確認した。

| 頁 | 修正と再確認 |
|---|---|
| 20 | 不許容診断例のフッターを専用文へ変更。数値検査PASSと誤読させず、現行72ケースに含めないと明記 |
| 46 | 70歳の側注を、筋肉−0.35・体脂肪＋0.15、成人の全高・頭・四肢長・姿勢を保持する正確な説明へ訂正。短文化して単独の句点行も解消 |
| 55 | UVの副題を、部位対応を維持しR2の胸面だけ拡張帯を使う説明へ訂正 |
| 62 | 参考値と年齢アンカーの継承元を `../body-r1/data/` と明記 |
| 63 | 標準原本ハッシュ台帳を `../body-r1/data/source-register.json` と明記 |

最終版も全63頁を再描画した。**修正5頁は再度個別に開いて目視し、残る58頁は初回に個別目視した頁PNGと完全一致**した。46頁の最後の短文化の後も全63頁を描画し、その1頁を再度目視、他62頁は直前の画像と一致した。初回記録のハッシュ、各頁の最終PNG・RGBハッシュ、修正箇所と引継ぎ根拠は [最終目視記録](proof/pdf-visual-review.json) にまとめた。

最終PDFは **63頁・9,294,579 bytes**。SHA-256：

`c4df9a879c07f6224e9af7df715b55276183bfb31617da932e76a0df0b608c46`

[生成記録](proof/pdf-generation.json) と [レイアウト検査](proof/pdf-layout-audit.json) は同じPDFに対応する。既存56ケースはすべて正面・真横・背面・斜めの4方向を掲載し、新規16ケースを含む現行72ケースの必要な比較図を収録した。

## 5. 適用範囲

胸郭が薄いときの背面突き抜け、膝の輪郭、高筋量＋高体脂肪の形、静止姿勢を、保存モデルに対応する図で判断できる状態にした。体脂肪率や実際の筋肉量へ数値を対応付けていない。標準原本の変更、正式採用、01-02、関節可動、動作への接続、性格・疲労による姿勢切替、MOD実装、Codex起動は行っていない。

Blockbench形式の保存ファイル、箱・回転・内蔵PNG・UVを対象とした確認であり、Blockbench GUIの実操作、ゲーム実機、全連続入力、物理重心の検証を含めない。幾何検査の合格と、人の意図した体格としての正式採否を混同しない。

## 6. GitHub保存と固定版の再取得

### 保存点と再開時の照合

確認日：**2026-12-11 JST**。再開時にGitHubの `main` を確認し、先頭は **`4c03bb623a640d4d1e59135163690bf09fce9a95`**、後続保存はなかった。本節には再取得結果が未記録だったため、その固定コミットを元作業環境とは別の新規Git cloneへ取得した。取得したcommitのtreeは `e42c487adc6dcf38eb60b8277f92df384b8aecf5` と一致する。

- [成果を保存した固定コミット](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/4c03bb623a640d4d1e59135163690bf09fce9a95)
- [BODY-R2索引・固定版](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/README.md)
- [63頁PDF・固定版](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/review.pdf)
- [編集原本索引・固定版](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/models/README.md)

### PDFと全63頁の描画

固定コミットから取得したPDFを開き直し、**63頁・9,294,579 bytes**を確認。[生成記録](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/proof/pdf-generation.json)、[最終目視記録](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/proof/pdf-visual-review.json)、[頁画像ハッシュ台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/proof/pdf-page-raster-manifest.json)に記録された検版済みPDFとSHA-256が一致した。

`c4df9a879c07f6224e9af7df715b55276183bfb31617da932e76a0df0b608c46`

| 照合項目 | 結果 |
|---|---|
| PDFのSHA-256・頁数・バイト数 | すべて一致 |
| 全63頁の画像化 | 63 / 63頁成功 |
| 各頁PNGファイルのSHA-256 | 63 / 63頁一致 |
| 各頁の非圧縮RGB画素SHA-256 | 63 / 63頁一致 |
| 描画失敗・頁画像の不一致 | 0 |

照合時刻は **2026-12-11 18:03 JST**。PyMuPDF 1.26.6 / MuPDF 1.26.11を使用し、保存台帳と同じ実効120dpiの画素数で、`page.get_pixmap(matrix=fitz.Matrix(120/72, 120/72), colorspace=fitz.csRGB, alpha=False)` により全頁を描画した。保存時のPNGは既定の96dpi解像度メタデータを持つため、同じ指定でPNGファイル自体の同一性も確認した。

これは**すでに個別目視された最終頁画像との完全一致を確認した記録**である。今回あらためて全63頁を独立に目視したとの主張にはしない。PDFの組版・再生成、モデルからの図版再描画は行っていない。

### 編集原本の再読取りとハッシュ

[ケース台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/data/cases.json)、[静止姿勢台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/data/postures.json)、[元描画台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/proof/pdf-render-manifest.json)、[原本保持台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/proof/source-preservation.json)、[標準原本台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r1/data/source-register.json)の保存済み期待値を使い、参照先を重複なしで再取得・再読取りした。期待値の5台帳自体も固定コミットのGit blob内容と一致した。

| 対象 | 重複を除いた件数 | SHA-256・JSON再読取り |
|---|---:|---|
| 現行72ケース×3身体原本 | 216（R2 81・R1保持135） | 216 / 216一致・成功 |
| 同一体格の静止姿勢 | 6 | 6 / 6一致・成功 |
| 上記以外のUV・修正前比較・診断原本 | 18 | 18 / 18一致・成功 |
| 男性B-M2 v16・女性B-F2 v17の固定標準 | 4 | 4 / 4一致・成功 |
| **合計** | **244** | **244 / 244一致・成功** |

全244ファイルで、算出したGit blob SHA-1と固定コミットのtreeが一致し、Git blobとのバイト単位の比較も一致。不一致・読取り失敗は **0**。R2フォルダ内の93モデルをすべて含み、参照元の内訳は **R2 93・R1 147・固定標準4**。現行身体216件にR2の93件を重複加算していない。

今回の原本確認は保存ファイルのJSON再読取り・ハッシュ・バイト同一性の検証であり、Blockbench GUI操作や形状検査の再実行ではない。設計・モデル・図版・PDFは再生成・変更していない。

### レビューへ渡す状態

**保存後照合はPASS。刊行上の再取得確認は完了し、正式採用はレビュー待ち。** 最初は [固定版PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/4c03bb623a640d4d1e59135163690bf09fce9a95/docs/experience-design/design-person/01-01/body-r2/review.pdf) の **1頁 → 2〜5頁 → 6〜8頁 → 9・10頁 → 17・18頁**を見る。4m比較は11〜14頁、膝は15・16頁、許容条件と不許容例は19・20頁。本作業は刊行記録の更新で止め、正式採用と01-02へは進めていない。
