# P01-01-BODY-R3｜刊行・目視検版・固定版の再取得

版：**P01-01-BODY-R3**。設計比較の完成版。**正式採用はユーザーレビュー待ち。**

[76頁PDF](review.pdf) ／ [設計書](design.md) ／ [編集原本索引](models/README.md) ／ [頁対応](page-map.json)

## 1. 引き継ぎと保全

指定の起点は `bcd6fd3b6f571a9861508a8c9052da143069b232`。開始時と刊行準備時にGitHubの `main` を比較し、どちらもこの保存点と一致した。BODY-R2の63頁版、再取得記録、72ケースの選択原本を引き継いだ。

男性B-M2 v16・女性B-F2 v17の標準4原本はハッシュ一致。BODY-R1・BODY-R2の669ファイルを保存点と照合し、変更がないことを独立検査で確認した。旧成人15案は今回の形状入力に使っていない。

[保全台帳](proof/source-preservation.json) ／ [独立検査](proof/revision-geometry-audit.json)

## 2. 設計判断と差分原本

72体格のうち**32ケースだけを差分更新し、40ケースは継承原本を直接参照**する。現行の身体原本は216参照。R3に保存する身体原本は96点、静止姿勢は36点、更新したUV診断は4点である。姿勢を別の体格ケースとして数えない。

- 小さめは外側幅だけを縮めた初稿を実描画で確認したところ、横長の帯が残った。このため小さめ3ケースに限って、幅・露出する面の高さ・回転角・取り付け位置を調整した。片側2.2×2.4×1.9u、X回転−20度、前出量0.70u、中央間隙0.20u。左右2箱を保ち、追加箱はない。標準・大きめの見える形は維持。
- 筋肉は胸郭の横幅と肩から上腕の張りに差を追加した。低／高筋量の胸幅は男性7.0／8.4u、女性6.0／7.4u。骨格入力を固定し、筋肉で腰や女性バストを広げない。
- 脂肪は腹だけでなく脇腹・腰の幅、下腹と背中側、太腿の前後へ分布する。低筋量＋高脂肪と両方多い体格を同じ条件で並べる。筋肉＋脂肪の合計だけで拒否しない。
- 6姿勢を男女の標準・細身・高脂肪へ適用した。全36例で頭は水平正面、足裏は床、箱の局所寸法・UUID・UV・埋め込み画像は元体格と同一。接合面の外側に見えた楔状の空きを、寸法を変えず取り付け位置と姿勢の連動で修正した。

寸法と計算順は [composition-design.md](composition-design.md)、姿勢の最終座標は [posture-design.md](posture-design.md) と [postures.json](data/postures.json) に記録した。新しい入力の再現手順と保存ケースのバイト一致書き出しも [authoring-tool-audit.json](proof/authoring-tool-audit.json) で確認した。保存72ケース全件の再生成は行っていない。

## 3. 数値・原本・図の照合

生成処理とは別に、保存したJSONを読み直して検査した。

| 確認対象 | 結果 |
|---|---|
| 72体格・216身体原本 | PASS。寸法台帳と保存原本、測定直立・T・座位または仰臥の対応を照合 |
| 標準4原本、R1/R2の669ファイル | 保存点のハッシュと一致 |
| 小さめ3体格・筋肉脂肪4通り×男女 | 前面接合、胸の背面余裕、筋肉／脂肪／バストの独立性、腕と胴、膝を確認 |
| 36姿勢 | 局所寸法、水平な正面視線、両足の接地、必要接合を確認。新しい／深くなった非隣接交差は0 |
| 姿勢の縦方向接合面360組 | 最大の空きは3.55×10⁻¹³uで、数値誤差の範囲 |
| UV診断4点 | 現行T原本と同形。顔8×8、整数UV、画像内の参照、予約容量を確認 |
| 掲載原本の対応 | 現行ジョブ167件が現行原本へ結び付くことを独立確認。履歴図は比較対象と明示 |

図は保存された箱の座標・回転をそのまま使い、全身近景・4m・実断面を描画した。変更のないモデルと撮影条件はハッシュを照合して画像を再利用した。PDFに使った元画像461種は全て元原本と画像自身のハッシュが一致する。掲載図版は141点、全72体格と全36姿勢を掲載する。

[独立幾何検査](proof/revision-geometry-audit.json) ／ [姿勢検査](proof/posture-audit.json) ／ [図版対応](proof/pdf-figure-manifest.json) ／ [元画像対応](proof/pdf-render-manifest.json)

## 4. 全76頁の目視検版

最終PDFは**76頁、11,796,921バイト**。

SHA-256：

```text
f92a2afd372638422d7c0101c65e59c426a31983a19c4cd1538b399ede8e76e9
```

全頁を120dpiで描画し、一枚ずつ実ページ画像を見て、図抜け、文字切れ・重なり、旧図の混入、原本と寸法・日本語の対応、姿勢の水平視線・接地・支持の見え方を確認した。数値検査や文字抽出だけで目視済みとはしていない。

検版で見つかった足元注記の重なりと長い図名を修正し、変更した18〜31・66頁の15頁を再度実画像で確認した。他の61頁は、個別に目視した頁と最終PDFの描画画素が完全一致することを照合した。未解決の指摘は0。

| 担当範囲 | 頁数 | 実画像で確認した内容 |
|---|---:|---|
| 1〜17・32〜33 | 19 | 標準、小さめ3群、筋肉×脂肪の近景と4m、背面、膝、判定条件 |
| 18〜31 | 14 | 男女6姿勢と3体格適用。目線、接地、支持脚、腰・膝の接合、日本語注記 |
| 34〜57 | 24 | 体格、身長、骨格、複合端、年齢別比率、現行図への差し替え |
| 58〜76 | 19 | 年齢後半、測定と座高、手指、UV、距離図、寸法、規則、出典、引継ぎ |

[頁別の目視記録](proof/pdf-visual-review.json) ／ [全頁の描画ハッシュ](proof/pdf-raster-manifest.json) ／ [PDF生成時照合](proof/pdf-generation.json) ／ [文字の範囲検査](proof/pdf-layout-audit.json)

## 5. 版を揃えた保存対象

設計書、寸法・入力台帳、Blockbench編集原本索引、比較図、76頁PDF、刊行記録をBODY-R3へ揃えた。ルートREADME、01正本、進捗表、01-01索引の現行案内も同時にBODY-R3へ更新する。R1/R2と過去の比較履歴は保持する。

最初に見る頁は**2〜7頁（小さめ）、8・9頁（筋肉×脂肪）、18・19頁（6姿勢）**。標準・細身・高脂肪への姿勢適用は20〜31頁。同じ図が再掲載される後半の頁も現行原本に対応している。

## 6. 保存後の固定コミットからの再取得

### 保存点と取得方法

確認日：**2026-12-11 JST**。再開時のGitHub `main` は **`bab29157a1463634ed9493ef21a2ea3ab00204b3`** で、指定保存点以降の後続保存はなかった。本節は未実施の記載だったため、同じ固定コミットのraw URLから、元の制作データとは別の新規ディレクトリ `body-r3-retrieved-raw` へPDF・現行編集原本・標準4原本を取り直した。既存の作業ファイルのコピーや、生成処理の再実行ではない。

照合するGit treeは **`a65309c261a18ef5ecf5940e632e246188a73c91`**。GitHubから取得した固定treeのblob SHA-1・ファイルサイズと、取り直したファイルから計算した値を照合した。

- [成果を保存した固定コミット](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/bab29157a1463634ed9493ef21a2ea3ab00204b3)
- [BODY-R3索引・固定版](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/README.md)
- [76頁PDF・固定版](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/review.pdf)
- [現行編集原本索引・固定版](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/models/README.md)

### PDFと全76頁の描画

取り直したPDFは **76頁・11,796,921 bytes**。SHA-256は、[PDF生成記録](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/proof/pdf-generation.json)・[最終目視記録](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/proof/pdf-visual-review.json)・[全頁描画台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/proof/pdf-raster-manifest.json)に記録された検版済み版と一致した。

```text
f92a2afd372638422d7c0101c65e59c426a31983a19c4cd1538b399ede8e76e9
```

| 照合項目 | 結果 |
|---|---|
| PDFのSHA-256・頁数・バイト数 | すべて一致 |
| 固定treeに対するPDFのGit blob SHA-1 | `0dc235ac755bd775638c40e44be335805db0810d` と一致 |
| 全76頁の画像化 | 76 / 76頁成功 |
| 各頁の画像サイズ | 76 / 76頁一致（1404×1985px） |
| 各頁PNGファイルのSHA-256 | 76 / 76頁一致 |
| 各頁の非圧縮RGB画素SHA-256 | 76 / 76頁一致 |
| 描画失敗・頁画像の不一致 | 0 |

描画照合は **2026-12-11 19:29 JST** に完了。保存時と同じPyMuPDF 1.26.6 / MuPDF 1.26.11を使用し、`page.get_pixmap(matrix=fitz.Matrix(120/72, 120/72), colorspace=fitz.csRGB, alpha=False)` で全頁を描画した。実効120dpi、PNGの解像度メタデータは既定の96dpiで、保存台帳とPNGファイル自体も一致する。最終目視記録にある76頁分の最終PNG・画素ハッシュも、同じ描画台帳と全件一致した。

全頁については、**保存時に個別目視された最終頁画像との完全一致を再取得後に確認した記録**である。今回あらためて全76頁を独立に目視したとの主張にはしない。再取得した2・18頁は実画像でも開き直した。PDFの組版・再生成、モデルからの図版再描画は行っていない。

### 現行編集原本と標準4原本

[ケース台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/data/cases.json)・[姿勢台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/data/postures.json)・[独立幾何検査の原本対応](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/proof/revision-geometry-audit.json)・[標準原本の保全台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/proof/source-preservation.json)の保存済みSHA-256を期待値にした。これら4台帳自体も固定raw URLから再取得し、Git treeのblob SHA-1・バイト数と照合済み。再取得した台帳から読み直した期待値も、最初にGitHub経由で取得した期待値一覧と全件一致する。

| 対象 | 重複を除いた件数 | 検版SHA-256一致・JSON再読取り |
|---|---:|---|
| 現行72体格×3身体原本 | 216 | 216 / 216一致・成功 |
| 6姿勢×男女×標準・細身・高脂肪 | 36 | 36 / 36一致・成功 |
| 現行UV診断 | 4 | 4 / 4一致・成功 |
| 男性B-M2 v16・女性B-F2 v17の標準原本 | 4 | 4 / 4一致・成功 |
| **合計** | **260** | **260 / 260一致・成功** |

身体216点の参照元は **BODY-R1 105点・BODY-R2 15点・BODY-R3 96点**。現行原本索引の256リンクは、身体216・姿勢36・UV4の全対象と過不足なく一致する。これに標準4点を加えた260点はすべて別ファイルで、継承原本や姿勢を重複加算していない。

原本照合は **2026-12-11 19:30 JST** に完了。全260点を固定URLから取得し、新しい取得先へ保存した実ファイルを読み直した。検版SHA-256、固定treeのGit blob SHA-1、ファイルサイズがすべて一致し、JSON再読取りも全点成功。取得失敗・ハッシュ不一致・対象漏れは **0**。身体216点の期待SHA-256はケース台帳と独立幾何検査でも全件一致している。

標準4原本の固定リンクと確認したSHA-256：

| 標準原本 | SHA-256 |
|---|---|
| [男性B-M2 v16・開き手](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_open_plain_v16.bbmodel) | `b172de19f8b5bddb18372699ad401a4dd117cb24bebc3909d6e0bf41820e567f` |
| [男性B-M2 v16・腕下げ](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_relaxed_down_plain_v16.bbmodel) | `e0b81a2fdb7497e9c93565ce30325cec3cf903ed9c056491f8dac3c9bc99c764` |
| [女性B-F2 v17・開き手](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel) | `832dd18e650aaa377f89820830e60b76dcdae88a7ab7fb676019bf64dc5a055e` |
| [女性B-F2 v17・腕下げ](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_relaxed_down_plain_v17.bbmodel) | `3fee1e5c5dd6c6b06cd0a9f8261d0447d33fda75e35fea5926a557b38295d633` |

この原本確認は保存ファイルの再取得・JSON再読取り・ハッシュ同一性の検証であり、Blockbench GUI操作や形状検査の再実行ではない。設計・モデル・図版・PDFは再生成・変更していない。

### レビューへ渡す状態

**保存後照合はPASS。刊行上の再取得確認は完了し、正式採用はレビュー待ち。** 最初は [固定版PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/bab29157a1463634ed9493ef21a2ea3ab00204b3/docs/experience-design/design-person/01-01/body-r3/review.pdf) の **2〜7頁（小さめ）→ 8・9頁（筋肉×脂肪）→ 18・19頁（男女6姿勢）**を見る。標準・細身・高脂肪への姿勢適用は20〜31頁。

本作業は本刊行記録の第6節の更新で終了する。正式採用・01-02・MOD実装・Codex起動は実施していない。

## 確認範囲

ここでの合格は設計資料、保存原本の幾何、静止画での支持の見え方、PDFの検版についてのもの。物理重心、荷重率、関節可動、動作、姿勢切替、Blockbench GUI内での編集操作、MOD実機の合格や正式採用へは読み替えない。今回の範囲は01-01の設計と比較まで。
