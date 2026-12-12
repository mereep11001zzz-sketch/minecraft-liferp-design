# v08｜検版と保存後照合

2026-12-12 JSTの依頼に対応。**01-01の比較設計として刊行。全例の完成合格・正式採用なし。**

## 1. 着手時の照合と原本の保持

同じ作業ブランチ `work/bust-deformation-v05` の着手時最新は `c6eb61d0e71bc047fe9f49db1ccd5a4564ae36d7`、mainは `7d661358c497f54c7fb5433826ce6929d6701178`。後続はv07までで、今回の角基準・7代表点は未保存だった。既存の保存原本と描画・幾何処理を回収し、v08を追加した。

指定基準は `02c1a698b8fe58d67ee79fdfc08a5811d5a0f416` のv06 D-standard。v08のD-standard-v06はバイト一致。B-F2 v17・BODY-R5・v06 Dなどの4原本を固定保存点と照合。v01〜v07、B-F2 v17、BODY-R5の既存ディレクトリに変更なし。全11原本で胸郭・胴を含む27要素を保持した。詳細は[source-register.json](data/source-register.json)と[independent-geometry.json](data/independent-geometry.json)。

## 2. 刊行内容

- 編集可能な全身29要素の原本11点：7代表点＋複合2点＋追加の不合格診断2点。
- 無地の同一条件レンダー55枚、厳密な断面・接続診断54枚。
- 24頁A3横の日本語PDF、原本ZIP、入力・測定台帳、共通配置式、生成・独立検査・描画・組版スクリプト。
- v07の前方移動DとUは履歴。新しいU専用形状は作っていない。

## 3. 幾何と見た目の結果

白丸はup/south共有辺と側面断面の交点P。v06は辺全体が胸郭内で、最小余裕は前0.114582u、上0.020000u、脇0.064688u。標準を押し出していない。

11点の静止幾何は8成立・3不成立。外観は基準保持1・比較条件合格3・不合格7。小ぶり・外寄り・小ぶり＋低めが今回の比較条件への合格。中央寄りは前側付け根空隙、大きめ＋外寄りは上側辺・背面・接続が不成立。大きめ・高め・60°低下試行は下角の外観不合格、77°低めは重さより浅さが強く外観不合格。値を黙って変えず全原本と不合格図を残した。

標準の先端下には実際の空間があり、下空間ゼロとはしていない。胸郭内の付け根面と下の先端縁を分けて測定。境界経路3件は[崩れ始めの記録](data/failure-boundaries.json)へ保存した。Blockbench保存JSONの形状・構造を照合したが、GUIで開いて再保存する往復、アニメーション・実機は未検証。

## 4. 段階確認と全24頁の検版

最初の標準・小ぶり・低め77°は、白丸の辺・付け根・背面・左右の見え方を5視点と独立幾何で確認してから残りを作成した。低め77°の重みの外観は未合格のまま比較を継続した。

**手順上の不足：初期記録には真上・水平断面の画像確認が含まれていなかった。** 水平断面3枚を全例作成後の最終検版で追録・再照合し、ハの字と中央奥の胸郭を確認した。依頼の全視点が後続制作前にそろっていたとは記載しない。[初期記録と追録](data/initial-stage-review.json)、PDF5頁を参照。

全24頁をMuPDFで描画し、担当レビューで各頁を個別に目視。主担当も全頁コンタクトシートと白丸・式・接続・補正・測定表・成立境界の重要頁を拡大確認した。日本語字形、図抜け、文字切れ、ラベル、頁対応、合否、画像の縦横比を照合。最終結果・各頁ハッシュは[pdf-layout.json](data/pdf-layout.json)。図版の入力ハッシュも一致する。モデル・図・PDFの版を混在させていない。

## 5. 刊行版

| 項目 | 値 |
|---|---|
| ファイル | review.pdf |
| 頁数・判型 | 24頁・A3横 |
| bytes | 3,610,595 |
| SHA-256 | `58be8a66e43f1128a482d380c8ddffd045126dbd64dc8cb0d38d6bf4784e6b09` |
| 台帳対象 | 151点 |

[原本ZIP照合](data/zip-audit.json)、[成果台帳](data/artifact-manifest.json)。可変の本記録、保存後照合記録、台帳自身は自己参照を避けて成果台帳から除く。

## 6. GitHub保存後の照合

同じ作業ブランチ `work/bust-deformation-v05` に最初の刊行コミット `074ac96f4fe83eab7e7594b771e827a8cbb10f4d` を保存。PDF・モデル・図を変えず、再取得検証の描画手順と原因記録を `1896bd3c3633a1f6d75dfbbfa0c8363ed051f9ff` へ追記した。この固定コミットを、ローカルの既存Gitオブジェクトを共用しない別の取得先にネットワークから取り直し、結果は **PASS**。

| 照合対象 | 保存後の結果 |
|---|---|
| 成果台帳151点 | 全件のbytes・SHA-256・ローカル検版版とバイト一致 |
| 編集原本11点 | JSONとして開き直し、29要素・左右2立方体・27要素保持・階層・テクスチャを照合 |
| 標準のD-standard-v06 | 指定v06 D-standardとバイト一致 |
| 保護対象4原本 | B-F2 v17・BODY-R5・v06などの固定保存点のSHA-256と一致 |
| PDF | 24頁・3,610,595 bytes・第5節のSHA-256と一致 |
| 全頁の再描画 | 全24頁を再描画。検版PNGとRGB全画素一致・許容誤差0 |
| 原本ZIP | 成果台帳とSHA-256一致。内包11原本はZIP監査のとおり |

最初の再描画では、ファイルのバイトが一致しているのに図の画素だけが異なった。新しいプロセス7条件で調べ、画像を含む `get_text('dict')` の後のMuPDFキャッシュ状態に依存することを確認した。検版時と同じ `get_text()` → `get_text('dict')` → `get_image_info()` → 1.2倍描画の順序へ検証をそろえると、全24頁が完全一致した。PDF・モデル・図を変更せず、比較の許容誤差も緩めていない。[原因と再現記録](data/renderer-retrieval-check.json)を参照。

全件の結果は[fixed-commit-verification.json](data/fixed-commit-verification.json)、照合処理は[verify_publication.py](tools/verify_publication.py)。この照合のPASSは保存の一致を示し、外観不合格の解除・正式採用を意味しない。今回の追記は本刊行記録と保存後照合記録の2点だけで、PDF・原本・図・入力・測定値を変更していない。

固定リンク：

- [24頁レビューPDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1896bd3c3633a1f6d75dfbbfa0c8363ed051f9ff/docs/experience-design/design-person/01-01/bust-cube-study/v08/review.pdf)
- [編集原本11点の索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1896bd3c3633a1f6d75dfbbfa0c8363ed051f9ff/docs/experience-design/design-person/01-01/bust-cube-study/v08/models/README.md)
- [編集原本ZIP](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1896bd3c3633a1f6d75dfbbfa0c8363ed051f9ff/docs/experience-design/design-person/01-01/bust-cube-study/v08/editable-models.zip)
- [v08設計索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1896bd3c3633a1f6d75dfbbfa0c8363ed051f9ff/docs/experience-design/design-person/01-01/bust-cube-study/v08/README.md)
- [共通式と結果](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1896bd3c3633a1f6d75dfbbfa0c8363ed051f9ff/docs/experience-design/design-person/01-01/bust-cube-study/v08/design.md)

## 7. 最初に見る頁と停止範囲

**2頁 → 4・5頁 → 6頁 → 8頁。** 小ぶり補正は7頁、残りの代表点・複合例は9〜16頁、失敗箇所は17・18・22頁、入力と判定一覧は20・21頁。正式採用、MOD実装、01-02へ進めない。
