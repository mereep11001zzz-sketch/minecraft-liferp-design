# BODY-R5｜刊行・検版・固定保存の記録

版：**P01-01-BODY-R5**。日付：2026-12-11 JST。正式採用はレビュー待ち。

## 1. 起点と保全

開始時と刊行準備時のGitHub `main` を取得し、`495d2918afa94d94121449c887861a70cd4ad9da` と一致した。後続の保存はなかった。R4保存版の119頁PDFはSHA-256 `2f6dd9b34055975d4ae4c1cded81d4d9e13e91950942696ecd84f09ea217798f`。

男性B-M2 v16・女性B-F2 v17の標準4原本、BODY-R1〜R4、独立した下腹の規則、保存36姿勢とR4の再確認36件を保持する。既存ファイルは4つの案内入口以外の2645点を基点のGit blobへ照合する。保全結果は[保全台帳](proof/protected-inputs.json)。

## 2. 今回の原本と図

設計判断を先に記録し、影響する小さめの胸2パーツと新しい骨格代表を別原本へ反映した。小さめ17ケース×3原本＝51、骨格6ケース×3原本＝18、影響する静止6原本、**新規合計75点**。現行72体格の3ケースだけを更新し、69ケースは元の原本を参照する。

今回の入力・寸法・原本の台帳は[編集原本索引](models/README.md)、[実ファイルとハッシュ](data/source-register.json)、[92ケースの測定値](data/measurements.json)。索引は535個の一意な原本を参照する。刊行後の照合では、保存PDFで使うUV・表示違いの追加12原本も含めて扱う。

図は保存されたcube／meshの実頂点と面から描画する。最前辺の赤線は同じカメラで実頂点を投影し、断面は面の辺とX=1uの交点を使う。保存R4の画像を使う場合も原本と画像のハッシュを照合する。別の箱、描画だけの形状補正、スムージングは追加しない。[描画原本・条件](proof/pdf-render-manifest.json) ／ [図版の対応](proof/pdf-figure-manifest.json)

## 3. 数値検査と不許容の区別

| 対象 | 結果・記録 |
|---|---|
| 小さめ51身体原本 | 51点PASS。横・下の空きゼロ、固定した付け根、最前辺、出幅、背面余裕、閉じた面構造、UV、非胸要素の保持。[独立検査](proof/revision-geometry-audit.json) |
| 骨格18原本 | 18点PASS。同全高・固定量感・固定女性バスト、腕下ろし／Tの肩接合。[骨格検査](proof/skeleton-audit.json) |
| 出幅・辺の有限標本 | 336モデル・672胸メッシュPASS。入力不正10例を拒否。[有限プローブ](proof/bust-probes.json) |
| 一件だけの再現 | 保存3ケースは原本ハッシュ一致、新入力4ケースは独立数値検査。計21原本、8不正要求拒否、既存出力保持。[再現記録](proof/cli-reproduction.json) |
| 寸法台帳 | 72＋20＝92ケースを実頂点と座位から測定。未変更69ケースの共通値はR4との差0。[台帳監査](proof/catalog-audit.json) |
| 影響する6静止姿勢 | 4許容・2不許容。胸以外の保存姿勢を保持し、最大胸郭相対誤差5.06×10⁻¹³u。[姿勢の記録](posture-recheck-notes.md) |

薄い細身の新しい小さめは、**前かがみ・身構えで同側上腕との交差が残るため、この組合せを不許容**とする。片側の実交差体積は前かがみ0.002129862995u³、身構え0.001196331485u³。胸郭外にも交差領域があることを確認し、内部の取り付けだけの誤検出とは区別した。腕や保存姿勢を動かして解消したことにはしない。

保存R4の既存不許容3件も保持する。数値検査の総括は `PASS_WITH_DOCUMENTED_REJECTIONS`、想定外の失敗0。有限標本と静止原本の確認であり、全入力域・関節可動域・動作・MOD実機・正式採用の合格ではない。Blockbench GUIでの全原本の実開きはこの検査に含めない。

## 4. PDFの全頁目視検版と途中成果の回収

最終ファイル：[review.pdf](review.pdf)、**119頁、17,369,544 bytes**。

SHA-256：`ab8f53954a87d078a343b75dd6b07475e12d55d5ae0df08b2a70a8f092ba64f5`

前の作業環境から設計・75編集原本・45比較図・組版元・119頁PDF・検版記録を回収した。GitHub `main` は起点の `495d2918afa94d94121449c887861a70cd4ad9da` のままで、後続保存はなかった。回収時には192刊行物・547原本と2645保全ファイルのハッシュを照合し、原本のJSON読込と全119頁の目視台帳を確認した。[回収照合](proof/recovery-check.json)

回収PDFは `1b7413e4485eae5ebccc4fe1b1b77f9029e28e430b897b9792fb0b9d6a5ad371`、16,279,797 bytes。前の担当による全119頁の個別目視と75・110・117・119頁の修正が完了していた。回収時点の記録は[保存した目視台帳](proof/recovered/pdf-visual-review.json)、[描画台帳](proof/recovered/pdf-raster-manifest.json)、[可逆圧縮の記録](proof/recovered/pdf-lossless-storage.json)に保持する。初回記録の指摘は履歴として残している。

今回の指示と照合して残っていたのは、骨格代表の図の横に**実寸を併記すること**。17・18・26・27頁だけを、回収した原本・図のバイトを変えずに差し替えた。正規化入力と、肩支点間・胸郭幅／厚み・骨盤幅・股下基準Y・腕長・全高の実寸を分けて表示する。女性バストの局所実寸・回転・突出を固定し、胸郭との重なりと見える面積が変わり得ることも記した。[差し替えの原本対応](proof/skeleton-annotation-update.json)

この4頁の120dpi画像をrootがそれぞれ実際に開き、実寸・固定条件・日本語・図・頁番号を目視した。残る115頁は、回収版とPNG・RGB画素・文字・文字位置・頁寸法が完全一致した。全119頁の確認を既存記録から引き継ぎ、同じ全頁目視を繰り返したとは扱わない。[4頁の目視と115頁の同一性](proof/recovery-caption-verification.json) ／ [最終目視台帳](proof/pdf-visual-review.json) ／ [最終描画台帳](proof/pdf-raster-manifest.json)

最終版は119頁の確認を網羅し、**未解決の刊行上の指摘0**。モデルの不許容姿勢とは別の判定である。R4からの差し替えは27頁、保存比較は92頁で、全119頁の番号を維持する。モデル・比較画像の再生成はしていない。

## 5. GitHubへ保存する範囲

BODY-R5の設計書、入力・寸法台帳、75新原本、比較図、119頁PDF、検版記録と、ルートREADME・進捗表・01の正本・01-01索引を同じ資料コミットに揃える。元のR4・標準原本を上書きしない。

保存前のファイルハッシュは[刊行物台帳](proof/publication-artifacts.json)。対象PDFと全編集原本を、資料コミットの固定URLから別の取得先へ取り直す。刊行記録自身と保存後照合記録は、自己参照を避けて監査だけの後続コミットで完成させる。

最初に見る頁は **6〜11 → 17・18 → 26・27 → 30〜32**。新しい姿勢制限は43・44頁、保存標準・大きめとの比較は45〜50頁。正式採用・01-02・MOD実装・Codex起動は行わない。

## 6. 固定コミットからの再取得

**完了：PASS。** 照合完了日時：2026-12-11T22:57:21+09:00（JST）。

再開時の `main` は `495d2918afa94d94121449c887861a70cd4ad9da`、作業ブランチ `work/body-r5-publication-upload` は `c14208aa01f7cb6314442915c5580e397d585b83`。後者の設計・75新原本・図版・検版記録と4つの案内入口は保存済みで、PDFだけが未保存だった。

前の作業環境に残っていた最終119頁PDFを、サイズ・SHA-256・Git blobで特定してそのまま回収した。17・18・26・27頁は実寸追記後の最終描画台帳とPNG・RGB画素が一致することも確認した。旧回収版を混ぜず、設計・モデル・図版・PDFの再生成は行っていない。

PDFを同じ作業ブランチへ追加した資料保存点は [`c773713`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/c77371389bc48177cde40c7052e8b2f46a6444c5)。資料ツリーは `b83c75f98f25ba35d86ffcfccdf9d2ac074182c7` で、前回準備された刊行物のツリーと完全一致した。案内はすでに同版へ揃っていたため重ねて変更せず、資料保存点を `main` へfast-forwardで反映した。

取得期間：2026-12-11T22:50:19+09:00 〜 2026-12-11T22:56:53+09:00。GitHubの固定コミットURLから、作業原本とは別の新規ディレクトリへ各ファイルをHTTPS GETし、保存後にディスクから読み直した。同じ固定ツリーをGitHub連携と独立したHTTPS取得の双方で取得し、全3001エントリの一致・省略なしを確認した。

| 照合対象 | 実結果 |
|---|---|
| 最終PDF | 119頁、17,369,544 bytes、SHA-256 `ab8f53954a87d078a343b75dd6b07475e12d55d5ae0df08b2a70a8f092ba64f5`、Git blob `35c35e96a73640d094c71bbedd0ae542a9c6d1c2`。すべて一致 |
| 再取得した資料 | 台帳・刊行記録を含む676ファイル。サイズ・SHA-256・Git blob・固定ツリーの値が一致。不一致0 |
| 編集原本 | 547点すべてJSONとして読込成功。原本索引535点＋保存PDFのUV・表示違い用12点。新規75点・標準4点はこの547点に含む |
| 全119頁の描画 | 保存済みスクリプトで再取得PDFを120dpi・RGB・alpha=falseに描画。119/119頁でPNGハッシュ・RGB画素ハッシュ・画像寸法が最終目視版と完全一致 |
| 描画環境 | PyMuPDF 1.26.6 / MuPDF 1.26.11。最終検版台帳と一致 |
| 実寸追記頁 | 17・18・26・27頁を含む最終版で一致。追記前のPDFへの差し戻しなし |

実ファイルごとの固定URL・取得結果・ハッシュと全頁の描画結果は [再取得照合記録](proof/fixed-redownload.json) に残した。これは既存の全頁目視検版を引き継いだ同一性確認であり、全119頁をもう一度目視したという記録ではない。モデルの不許容姿勢も変更していない。

固定リンク：

- [最終119頁PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/c77371389bc48177cde40c7052e8b2f46a6444c5/docs/experience-design/design-person/01-01/body-r5/review.pdf)
- [編集原本の索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/c77371389bc48177cde40c7052e8b2f46a6444c5/docs/experience-design/design-person/01-01/body-r5/models/README.md)
- [原本のパスとハッシュ台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/c77371389bc48177cde40c7052e8b2f46a6444c5/docs/experience-design/design-person/01-01/body-r5/data/source-register.json)
- [同版の刊行物台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/c77371389bc48177cde40c7052e8b2f46a6444c5/docs/experience-design/design-person/01-01/body-r5/proof/publication-artifacts.json)
- [最終目視台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/c77371389bc48177cde40c7052e8b2f46a6444c5/docs/experience-design/design-person/01-01/body-r5/proof/pdf-visual-review.json)
- [最終描画台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/c77371389bc48177cde40c7052e8b2f46a6444c5/docs/experience-design/design-person/01-01/body-r5/proof/pdf-raster-manifest.json)

この第6節と再取得照合記録だけを監査用の後続コミットで保存する。資料保存点のPDF・設計・編集原本・図版は保持する。正式採用・01-02・MOD実装・Codex起動は行わず、レビュー用の資料を渡したところで停止する。
