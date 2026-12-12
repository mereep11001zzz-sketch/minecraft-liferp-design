# R2 原本パッケージの再現入口

**編集原本は候補/静止334点＋UV診断8点＝342点。不成立9点は別ZIP。正式採用なし。**

## 最初に開くもの

1. `docs/experience-design/design-person/01-01/final-review-r2/models/README.md` でケースIDを選ぶ。
2. `data/input-parameters-combined.csv` で年齢・身長・骨格・筋肉・脂肪・下腹・胸の入力を照合する。
3. 同じIDの `.bbmodel` をBlockbenchのGeneric Modelとして開く。形・回転・面UV・画像は原本内に保存されている。
4. `data/measurements-combined.json` の完全精度値と `data/part-dimensions-combined.csv.gz` の箱寸法/支点/回転/世界外接を確認する。候補ZIP内には展開済みの同一CSVもある。
5. 実アプリ対象表の原本は別名保存して閉じ、保存したファイルを再読込する。原本を上書きしない。

1ブロック＝1m＝16u、+Y上・−Z前、Y=0床。図中の丸め値より、原本と完全精度JSONを優先する。

完成条件ごとの入力・原本・図・採否は `data/criteria-evidence.json` / `.csv`、全原本の候補/不成立区分とSHA-256は `data/model-manifest.json`、統合数値検査と残るゲートは `data/combined-audit.json` を参照する。胸の入力は `data/bust-inputs.csv` と `data/bust-cases.json`、独立入力の検査は `data/bust-independent-input-audit.json`、年齢の入力と測定は `data/age-inputs-measurements.csv` へ結ぶ。

大きい部位寸法表とUV面表は `data/part-dimensions-combined.csv.gz` / `data/uv-faces-combined.csv.gz` をリポジトリの正本とする。gzipのmtimeは0で、展開後のバイト列は元CSVと完全一致する。[圧縮照合](data/csv-compression-audit.json)にSHA-256を記録。候補ZIPには同じ内容の平文CSVも添える。112ケースの測定表 `measurements-combined.csv` は平文を維持する。UV面表はcategory列で不成立の診断行も区別するが、不成立 `.bbmodel` は別ZIPに置く。

## 2つのZIP

| ZIP | `.bbmodel` の内容 | 用途 |
|---|---|---|
| `editable-models.zip` | 候補/静止334点＋UV診断8点のみ | 編集・採否レビュー・寸法引渡し |
| `rejected-diagnostics.zip` | 不成立9点のみ | 同入力の失敗理由、修正前後の比較 |

両ZIPは元のリポジトリ相対パスを保持する。同じ作業フォルダへ展開すれば索引から対応原本へ進める。共有文書には不成立の説明もあるが、候補ZIPに不成立 `.bbmodel` は含まれない。

**比較図と日本語PDFはZIP同梱対象外。** ZIPと同じ固定GitHub保存点のR2レビュー索引から画像・100頁PDFを開く。別の版の図・PDFと組み合わせない。ZIP自身のハッシュと相互参照する `package-audit`・`delivery-assets` 等の刊行記録もZIPへ同梱せず、同じ保存点のリポジトリ側で確認する。

## 実アプリの必須確認

`data/application-checklist.json` / `.csv` は、**新規76原本全件＋男女標準/主要境界/UV代表20原本＝96原本**を指定済み。原本選び直しは不要。

各行の `source_sha256` と実ファイルを照らし、`open` → `save_as` → `reopen` を実施する。形の欠落、箱回転、面UV、内蔵画像、透明余白を確認し、アプリ名/版・保存先/保存ハッシュ・証拠画像を記録する。不成立例は不成立の形が保持されることを確認し、形状採用へ昇格させない。

現状は `PENDING_REQUIRED`。JSON/UV検査の成功は実アプリの成功ではない。このゲートが欠けたまま01-01最終レビュー完成とは扱わない。

接続・起動を試した環境と未実施理由は `data/application-environment.json` に記録する。この記録をモデルの実アプリ合格へ読み替えない。

## 変形規則と再計算

胸・年齢の設計文書と `tools/build_bust_r2.py`、`tools/build_age_r2.py`、`tools/build_postures_r2.py`、計測・監査ツールを同梱する。原本には生成結果の全頂点を決める箱寸法・支点・回転と、画像を含む面UVが保存されるため、原本を開く編集にはZIP内の実物を使える。

胸の追加6ケースは、`data/bust-cases.json` の `source_body` と `sources` が指定する元原本（測定・T・座位のパスとSHA-256）を基体とし、同じケースの `inputs` にある胸入力を適用して再現する。統合入力表の `body_parameters={}` は追加の身体入力がないことを示し、基体を標準体格へ戻す意味ではない。低身長・薄い胸郭などは指定された元原本の身体寸法を保持する。

生成スクリプトの再実行は、固定GitHub保存点のリポジトリを取得した環境で行う。スクリプトは保持された歴史原本・R1台帳・既存規則を参照するため、この原本ZIPだけをリポジトリ全体の代用とはしない。履歴や不成立を候補ZIPへ大量複製しないための区別である。依存PythonライブラリはNumPy、SciPy、Pillow。PDF生成には別途PDF用依存を使う。

## 版・採否

`data/package-candidate-manifest.json` と `data/package-rejected-manifest.json` で各ZIPの原本パス・SHA-256・役割を確認する。新規76ファイルの内訳は候補72点と不成立4点、既存参照は候補/UV270点と不成立5点。画像と日本語PDFは同じ保存点のレビュー索引を参照する。全入力組合せ・動作・実接触・MOD実装の合格は主張しない。
