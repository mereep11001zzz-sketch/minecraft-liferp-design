# BUST-SIZE-SHAPE v06｜刊行・検版・固定版確認

2026-12-12 JST。**全12例外観不合格・正式採用なし。** この記録の資料検版は、形状・体験の採用判定とは別である。

## 1. 引継ぎと変更範囲

- 指定されたv05の保存点：`2464ec789f7f8e29516c972f2070544ecb0b00c7`。
- 開始時の作業ブランチ `work/bust-deformation-v05` は同じ保存点。mainは `7d661358c497f54c7fb5433826ce6929d6701178`。開始時にv05以降の保存はなく、指定版を引き継いだ。
- 同じ作業ブランチにv06を追加。既存のB-F2 v17、BODY-R5、v05以前の保存原本は変更しない。現行の入口としてルートREADME、01-01索引、フェーズ01正本、進捗表の01行を更新する。
- v05で試した胸郭幅0.40u縮小は継承しない。標準胸郭・胴はB-F2 v17と同じ形状を持つv03無地原本を複製。薄い胸郭とLeanはBODY-R5の該当原本を複製し、各身体固有の胸郭・胴を保持した。

全12原本で、全身29要素中の変更は `breast_R` と `breast_L` のみ。胸郭・胴・首・腰・腕・手・脚・姿勢の保存値は複製元と一致する。

## 2. 保存物

| 保存物 | 内容 |
|---|---|
| review.pdf | A3横17頁。上下差、表示切替、大小、開き、薄い胸郭とLean、空隙の位置、全12例の実測 |
| models/ | 編集可能なBlockbench原本12点。標準胸郭8、薄い胸郭2、Lean2 |
| editable-models.zip | 12原本、設計式、入力と測定、独立検査、編集・再現の案内 |
| renders/ | 同じ無地材質・照明・カメラ設定で描いた56図。4視点×12例と、上下の表示切替8図 |
| figures/sections/ | 保存原本の12辺から作った正確な断面26図 |
| figures/comparisons/ | 最終PDFの3〜15頁を書き出した日本語注釈付き13図 |
| data/・tools/ | 入力台帳、独立幾何検査、外観・検版記録と再現コード |

PDFは **2,321,320 bytes**、SHA-256は `11cee9ece06a10e04e938c7a5a6405544f4ca2897d8f696f40c7088629b86321`。全17頁に「全12例外観不合格・正式採用なし」を表示した。

原本ZIPの確定サイズ・SHA-256・内部ハッシュは [ZIP検証記録](data/zip-audit.json) に記録する。PDF・図・モデルを混ぜず、各保存物の対応は [頁台帳](data/page-map.json) と [入力台帳](data/cases.json) で確認できる。

## 3. 独立した入力と原本検査

サイズは立方体の一辺 `S`、開きは反対方向のyaw `a`、上下はnorth面の法線角 `b`。今回の検証値はS=2.40/2.80/3.20u、a=4/8/12°、b=±65°。いずれも採用値ではない。サイズで角度を自動変更せず、出幅・中心間隔は測定値として残した。

外端・上端・背面余白を保つ位置補正と、内部支点の算出を [設計書](design.md) に記録した。生成器をimportしない独立検証器が保存JSONから回転を再構成し、左右各1個の等辺立方体・6面、入力角、支点、原本保持、外端、背面、接続の極値を照合した。静止幾何条件は **4成立・8不成立**。胴前面への方向別離隔と外観は別判定とし、数値成立を「隙間なし」や採用へ読み替えない。

大サイズは上下とも不成立。前側付け根の最大空隙は標準0.419641u、薄い胸郭0.919641u、Lean0.999641u。全て背面余裕0.120uを保つが、前側接続と中央分離を満たさない。開き4°は脇に0.017455u、12°は前側に0.089217uの空隙を残す。U-standardは胸郭付け根の数値条件を通る一方、胴前面への離隔0.485418uが残る。

記録：[独立幾何検査](data/independent-geometry.json) ／ [実測CSV](data/measurements.csv) ／ [断面座標](data/section-records.json)。

## 4. 少数比較と原因確認

最初のD/U-standard 2例が外観不合格だったため、表示・非表示の原因確認を行った。バストを隠すと胸郭と胴の横棚が残り、胸郭を隠すと左右の広い箱面が残る。胸郭の段差と箱の露出面がそれぞれ寄与することは確認したが、総合的な主因を一つに断定していない。非表示を形状の改善案にはしていない。

その後は、指定の大小・開き対照を埋める6例と、薄い胸郭・Leanの背面診断4例のみ追加した。全体格への量産や採用範囲の探索へ展開していない。**12例全て外観不合格**として、各図と理由をPDFに残す。

記録：[段階の記録](data/stage-gate.json) ／ [独立外観判定](data/appearance-independent.json)。

## 5. 全頁検版

全17頁をMuPDFと実体のPoppler（`/usr/bin/pdftoppm`）で別々に描画し、担当を分けて各エンジンの全頁を1頁ずつ目視した。日本語の欠字・図抜け・図と文字の切れ・表の重なり・IDと方向の取り違えを確認した。形状判定は不合格のまま、レビュー資料として読める状態を確認している。

初回のPDFでは、画像挿入に比率保持を指定していても、実際のPDF内transformが非等方となる不具合を発見した。元PNGは正常。画素寸法から等方fit矩形を明示し、最終PDFの全87画像配置のtransformを検査した。修正後の全頁を再目視し、句点だけの単独行も修正した。誤った初回PDFは刊行版にしない。

画像の対応は、元PNGのSHA-256と最終PDF内の画像を照合した。全87配置でアルファ値と不透明RGB画素は完全一致。半透明の縁だけはPDF内部の処理による微差があり、アルファ重み付きRGBの最大差は8bit値で0.752942未満。これを「元RGBAの全byte一致」とは記録しない。全56無地図は同じ中心・画角で描き、画面端まで13px以上の余白がある。

| 検査 | 記録 |
|---|---|
| MuPDF 1〜8頁・主担当 | [主担当全頁記録](data/pdf-primary-review.json) |
| MuPDF・Poppler 9〜17頁・独立担当 | [独立検版記録](data/pdf-independent-review.json) |
| Poppler 1〜8頁・別担当 | [別描画の検版記録](data/pdf-poppler-first-eight-review.json) |
| 画像比率・保存原図・画素 | [PDF画像監査](data/pdf-image-audit.json) |
| 文字と図の配置・日本語フォント | [組版台帳](data/pdf-layout-audit.json) |
| 無地図の画角・余白 | [構図監査](data/render-framing-audit.json) |

Noto Sans CJK JP Regular/BoldをPDFへ埋め込み、Unicode対応表の存在も確認した。最終PDFと各頁画像のSHA-256を検版記録に結び付けた。

## 6. 固定コミットからの再取得

**再取得確認済み。資料保存点は `1ceb28257d1aaf526a279b64b5ca5d9e4fa9c826`。** 固定コミットのraw URLから、配布物マニフェストと記載された**全214ファイル**を別取得先へ読み直した。全件のバイト数・SHA-256・Git blob SHA-1が保存前の基準と一致し、取得・照合エラーは0件。初回取得したマニフェスト自体のSHA-256も記録した。対象物の合計は7,236,373 bytes。

| 再取得した対象 | 確認結果 |
|---|---|
| PDF | 2,321,320 bytes、上記SHA-256一致。全17頁をMuPDFで再描画し、検版時の17頁とRGB画素が全頁完全一致。全頁の未採用文言も再確認 |
| 編集原本12点 | 全件JSONを開き直し、cases.jsonのSHA-256と一致。各原本29要素、左右各1個の立方体6面、辺長と保存角を確認 |
| 原本ZIP | 161,728 bytes、SHA-256 `afa796dc7868de331806d635b21c6792a5ef91d1a4692f77dbf525047b60a7a6`。32エントリ、内部台帳全件一致、CRC破損0。12原本は個別保存ファイルと一致 |
| 図版・入力・検証・再現コード | マニフェスト記載全件が保存前と同一。再取得のためのモデル・図・PDF再生成は行っていない |
| Gitの保存ツリー | 再取得したツリー `20d6d92a197dba4e8eee86c6d66297367b94dcd7` が保存前のローカル確定ツリーと完全一致 |
| 変更範囲と保護原本 | 資料保存の220ファイルはv06と現行索引4ファイルのみ。B-F2 v17・BODY-R5・v03・v04・v05の5ディレクトリは親保存点と同じツリー |

同じ資料保存点の固定リンク：[17頁レビューPDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1ceb28257d1aaf526a279b64b5ca5d9e4fa9c826/docs/experience-design/design-person/01-01/bust-cube-study/v06/review.pdf) ／ [12編集原本と開き方](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1ceb28257d1aaf526a279b64b5ca5d9e4fa9c826/docs/experience-design/design-person/01-01/bust-cube-study/v06/models/README.md) ／ [原本ZIP](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1ceb28257d1aaf526a279b64b5ca5d9e4fa9c826/docs/experience-design/design-person/01-01/bust-cube-study/v06/editable-models.zip) ／ [設計値・配置式](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1ceb28257d1aaf526a279b64b5ca5d9e4fa9c826/docs/experience-design/design-person/01-01/bust-cube-study/v06/design.md) ／ [日本語比較図](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1ceb28257d1aaf526a279b64b5ca5d9e4fa9c826/docs/experience-design/design-person/01-01/bust-cube-study/v06/figures/README.md) ／ [レビュー入口](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1ceb28257d1aaf526a279b64b5ca5d9e4fa9c826/docs/experience-design/design-person/01-01/bust-cube-study/v06/README.md)。

全ファイル・全頁・原本・ZIPの照合結果は [固定コミット検証記録](data/fixed-commit-verification.json)、保存範囲と保護原本は [Gitツリー検証記録](data/fixed-commit-tree-verification.json) に保存した。本節とこの2記録だけを後続コミットで追記し、検版済みPDF・図版・原本・ZIP・入力は変更しない。

配布物マニフェストは [artifact-manifest.json](data/artifact-manifest.json)。循環参照を避け、マニフェスト自身、本刊行記録、保存後の再取得記録は対象から除く。

## 7. 確認範囲と次工程

保存JSONの静止形状と図・PDFの検証である。Blockbench GUIでの実開き・保存往復、衣服、関節運動、Minecraft実機の検証は含めない。Generic Modelとして編集可能な静止原本であり、3入力の専用GUIは実装していない。

今回の12入力点と配置式が不合格という結果であり、二つの立方体による全ての配置が不可能と証明したものではない。採用値・合格する入力領域は未設定。**正式採用・MOD実装・01-02へは進めない。**
