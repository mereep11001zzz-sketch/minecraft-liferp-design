# 刊行・保存後照合｜最終レビュー R1

2026-12-13 JST。最終レビュー用・正式採用なし。

このファイルを保存ゲートの正本とする。数値検査、PDFの全頁目視、同じ作業ブランチへの保存、固定コミットからの再取得を個別に記録する。

## 1. 継承点と対象

- `main`：`7d661358c497f54c7fb5433826ce6929d6701178`。
- 同じ作業ブランチ `work/bust-deformation-v05`：`471e2530b00ecc2ec90799af2d656a1cf8751254`。
- v09の形状保存点：`0701b479e9e41881b4ba7f3ccac0145f36b6d7db`。その後の471e253は再取得記録の追記で、胸形状は変わっていない。

開始時と刊行前に両ブランチを照合した。mainに後続なし、作業ブランチも上記保存点を継承。既存標準・R5・v09の原本を上書きせず、新規ディレクトリへ差分と資料を保存した。既存文書の変更はroot README、01-01索引、Phase 01、進行順の4入口。

## 2. 数値・原本の確認

| 確認 | 結果 | 証跡 |
|---|---|---|
| 体格 | 41ケース×3姿勢参照、独立監査PASS | [独立監査](data/independent-body-audit.json) |
| 標準 | 男性v16同一、女性非胸保持、胸はv09と一致 | 同上。頂点最大誤差は浮動小数点再表現の範囲 |
| 胸の補間 | 402有限標本PASS。全独立入力の保証ではない | [補間監査](data/bust-interpolation-audit.json) |
| 年齢・身長 | 51ケースの測定・新胸と20補間検査PASS | [年齢設計](age-design.md) / [補間](data/age-interpolation-audit.json) |
| 静止姿勢 | 36必須＋薄い細身2、計38姿勢PASS | [姿勢台帳](data/postures.json) |
| 測定 | 92ケース、6,393部位行。R5座位22原本と座高差0u | [測定](data/measurements.json) / [座高照合](data/seat-reference-audit.json) |
| UV | 270原本・45,984面PASS、最低面間隔1px | [UV監査](data/uv-audit.json) |
| 参照ハッシュ | 8,027参照、旧比較原本を含む346ファイル、欠落0・不一致0 | [ハッシュ照合](data/reference-hash-audit.json) |
| 編集ZIP | 270原本を展開読みし、原本SHAを全件照合 | [ZIP監査](data/bundle-audit.json) / [原本マニフェスト](data/model-manifest.json) |

不許容の胸入力、低身長への標準胸、修正前の身構えは診断として分離。標準女性の身構え追加2°、胸の大小経路、年齢の設計値は外観レビュー待ち。静止検査を物理重心・動作接触・椅子接触・握りの合格には使わない。

## 3. 図とPDFの全頁検版

保存原本から主比較図253枚を描画。主図マニフェストの切れ頂点は0。p19の初回画角では骨盤1頂点が画面を越えたため、この頁の6図だけ共通span12uへ修正した。モデルは不変。[画角修正](data/page19-framing-fix.json)

PDFはA3横57頁、図の配置276件。原図と対応原本のハッシュ、ページ内の文字範囲を自動確認した後、3担当が57頁すべてを個別ページ画像で目視した。コンタクトシートだけの判定ではない。

| 範囲 | 目視・再確認 | 記録 |
|---|---|---|
| 1–19頁 | 標準の4方向とT、独立入力、胸の大小。説明と配置を修正し再確認 | [1–19頁](data/pdf-visual-review-01-19.json) |
| 20–38頁 | 断面・成立範囲・姿勢・年齢。S/面角、正確な床線、乳児表記等を修正し再確認 | [20–38頁](data/pdf-visual-review-20-38.json) |
| 39–57頁 | 年齢表・測定図・UV・全寸法表。行分割と腰の箱高の表記を修正し再確認 | [39–57頁](data/pdf-visual-review-39-57.json) |

最終段階の変更は43頁の「腰の箱高」の明確化だけ。残る56頁は個別検版済み画像とSHA-256が完全一致し、43頁を再目視した。版をまたぐ検版の引継ぎは[画像一致記録](data/pdf-final-correspondence.json)に明記。最終PDFから寸法736セル・年齢32セル・制限30セル、計798セルを抽出し、台帳と一致した。[数値セル照合](data/pdf-measurement-table-audit.json)

**最終検版PASS、未解決の文字・図・数値不備0。** [全57頁の検版結果](data/pdf-proof.json) / [図・ページ・原本対応](data/page-map.json) / [全配置](data/pdf-layout.json)。見た目の採用とは別の資料検版である。

## 4. 刊行物の同一性

| ファイル | サイズ | SHA-256 |
|---|---:|---|
| `review.pdf` | 6,185,899 bytes / 57頁 | `889615bcfd31db6ed7a4d0ea5de4b60bd2a33f615db19b0ddbf4f758c31fe3cd` |
| `editable-models.zip` | 2,589,813 bytes / 270原本＋入力・寸法表 | `3882b9242e289f79ec81c79a4e68d8185294b91534a4ab977c309dd1d35fd613` |

ZIPは候補・静止262原本とUV表示診断8原本。既存のリポジトリ相対パスを保持し、内蔵画像と面UVを含む編集JSONを収録した。失敗診断は候補ZIPに混ぜず、リポジトリの診断ディレクトリから参照する。

Blockbench実アプリでの開閉・再保存、Minecraft実機の検証をした記録ではない。保存JSONの再読込、独立した頂点・UV・画像・寸法・ハッシュの照合と、設計レンダーの検版を記録する。

## 5. 保存状態

上記の検版済みPDF・原本・入力・寸法表・採否・索引・Phase 01進捗を、同じ `work/bust-deformation-v05` へ保存した。固定コミットからのPDF・原本再取得結果は第6節へ記録した。正式採用、mainへのマージ、01-02、MOD実装は行わない。

## 5.1. 会話上限からの回収と差分

2026-12-13 JSTの再開時、GitHubはmain `7d661358`・作業ブランチ `471e2530` のまま、前環境にはローカル保存点 `190a155400750969599fe1df78b59898e2c1c38d` と送信途中の成果が残っていた。完成済みのモデル・図・57頁PDF・全頁検版を回収し、保存ハッシュと対応を照合した。

- [原本・胸形状・姿勢の回収照合](data/recovery-body-audit.json)：標準非変更、v09一致、保存参照と重点代表を確認。モデル再生成なし。
- [年齢・測定・UVの回収照合](data/recovery-uv-audit.json)：原本と測定に不一致なし。UV本文の「透明な間隔」を、実検査の対象である「未割当て領域」に訂正した。新胸の透明余白は成立。身体アトラスの不透明な未使用画素は30原本・胴120面にあり、UV面の重なりはない。
- [PDFの回収照合](data/recovery-pdf-audit.json)：57頁の保存検版画像、276図配置、対応原本、個別検版記録が一致。済んだ全頁検版を引き継ぎ、PDF・図を再生成していない。

編集ZIPはUV本文とその根拠JSONだけを差し替え・追加し、270原本とその他の既存収録内容はバイト単位で保持した。刊行物のSHAは第4節の訂正後ZIPを正本とする。

PDF内リンクは作業ブランチを参照する。版を固定して開く際は第6節の固定コミットリンクを正本とする。

## 6. 固定コミットからの再取得

**2026-12-13 JST、保存後確認PASS。** 資料の固定保存点は [`b030224d8ed9250e57d543c6f279c5bf56222d00`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/b030224d8ed9250e57d543c6f279c5bf56222d00)。同じ作業ブランチ `work/bust-deformation-v05` に保存した。保存ツリーは照合済みローカルツリー `83dd45173d945268eeb26c98ed04476c5247c287` と完全一致した。

制作元とは別の取得先にGitHubから新しい浅い取得を作り、上記コミットを指定してPDF・ZIP・台帳をダウンロードした。制作元から成果物をコピーする方法は使用していない。詳細は[固定版再取得結果](data/fixed-save-verification.json)。

| 確認 | 実施結果 |
|---|---|
| PDF | 6,185,899 bytes・57頁。第4節のSHA-256と一致。全57頁を再描画し、個別目視検版済みPNGのハッシュに全件一致 |
| 編集原本 | 270件を再取得ZIPから取り出し、JSONを開き直した。全件のSHA-256と固定Gitツリーのblob SHAが一致 |
| ZIP内の資料 | 案内文を除く294収録ファイルが固定Gitツリーと一致。訂正済みUV本文と根拠JSONも含む |
| 入力・寸法・UVのCSV | 5表を固定コミットから開き直した。入力92行・寸法92行・部位6,393行・年齢51行・UV45,984行。ZIPにも入る表はバイト一致 |
| 比較図・診断画像 | 315 PNGを固定コミットから取得して全件デコード。寸法とSHA-256、固定Gitツリーのblob SHAが一致 |
| 刊行ファイル全体 | マニフェストの911ファイルを固定Gitツリーのblob SHAと照合し、欠落・不一致0 |
| 追加のリンク確認 | 固定コミットのレビュー入口、男女の標準 .bbmodel、採否・残件をGitHub連携から直接開き直し、取得を確認 |

PDFのSHA-256は `889615bcfd31db6ed7a4d0ea5de4b60bd2a33f615db19b0ddbf4f758c31fe3cd`。訂正後ZIPは `3882b9242e289f79ec81c79a4e68d8185294b91534a4ab977c309dd1d35fd613`、2,589,813 bytes。前回の検版済みPDF・図・原本は再生成していない。

### 同じ版の固定リンク

| 入口 | 固定リンク |
|---|---|
| レビュー入口・7項目 | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/README.md) |
| 日本語57頁PDF | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/review.pdf) |
| 編集原本270点のZIP | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/editable-models.zip) |
| 各 .bbmodel の索引 | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/models/README.md) |
| 女性標準・測定直立 | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/models/F-standard__measurement.bbmodel) |
| 男性標準・測定直立 | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_relaxed_down_plain_v16.bbmodel) |
| 92ケースの入力 | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/data/input-parameters.csv) |
| 92ケースの寸法 | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/data/measurements.csv) |
| 全部位・姿勢の寸法 | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/data/part-dimensions.csv) |
| 図と原本の対応 | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/data/page-map.json) |
| 採否・残件 | [開く](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/decision-register.md) |

[主比較レンダー](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/tree/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/renders) ／ [断面・測定・UV比較図](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/tree/b030224d8ed9250e57d543c6f279c5bf56222d00/docs/experience-design/design-person/01-01/final-review-r1/figures)。PDF内リンクは作業ブランチを参照するため、版を固定した原本参照には上表を使用する。

### 最初に見る頁と判定

2頁の7項目表、5–6頁の女性統合前後、17–25頁の胸の大小・中間・細身・薄胸と断面、29–32頁の女性姿勢を先に見る。33–44頁は年齢・身長、45–51頁は測定とUV、52–57頁は寸法一覧と引き渡し。

7項目の資料・有限代表の数値・静止幾何・保存確認は揃った。標準女性の身構えに追加した腕の外開き2°、標準胸の低身長・細身・薄胸との組合せ制限、年齢比率や大小の見え方は外観レビュー待ち。すべての独立入力・全72体格・動作中の無条件合格には広げない。

**状態は「最終レビュー提出・正式採用待ち」。** mainは `7d661358c497f54c7fb5433826ce6929d6701178` のまま。mainへのマージ、01-02、MOD実装は行っていない。Blockbench実アプリの開閉・再保存とMinecraft実機の検証は未実施であり、JSON再読込の結果とは分ける。
