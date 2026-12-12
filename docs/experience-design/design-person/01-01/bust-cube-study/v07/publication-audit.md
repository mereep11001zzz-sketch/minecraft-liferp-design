# v07｜検版と保存後照合

2026-12-12 JST。**下向き1体の比較資料として刊行。面露出は通過、付け根の接続は不合格。正式採用なし。**

## 1. 回収・起点の照合

指定のv06保存点 `02c1a698b8fe58d67ee79fdfc08a5811d5a0f416` と、開始時の `work/bust-deformation-v05` が一致。`main` は `7d661358c497f54c7fb5433826ce6929d6701178`。後続保存はなかった。回収したgitオブジェクトを同じ保存点でチェックアウトし、旧原本・図・組版スクリプトを継承した。

v06の12モデルは固定コミットからのSHA-256と一致。上向きはU-small、U-standard、U-large、thin-U-large、lean-U-largeの5点を保持。比較用のD/U原本複製もバイト一致。[保持監査](data/connection-audit.json)参照。

## 2. 新規成果の範囲

- 編集原本：D-standard v07の1体。
- 比較用の無変更原本：D-standard v06、U-standard v06の2点。
- 無地の比較レンダー15枚。各原本の正面・真横・斜め下2種・背面。
- 面UV、四隅投影、共通断面、空隙の診断図14枚。
- A3横12頁PDF、モデルZIP、独立監査、再現スクリプトと設計記録。

標準の接続が通らないため、大小・中間角度・Lean・薄い胸郭は新規制作していない。上向きの見た目の良さを維持し、全サイズ接続合格や正式採用へ読み替えていない。参照画像自体は転載していない。

## 3. 幾何と外観の検査

全面監査は生成器の測定値を使わず保存モデルから計算。[tip-face-audit.json](data/tip-face-audit.json)で左右の全面7.84u²、四隅・四辺、2つの斜め下視点の非遮蔽を確認した。四隅のみ・面中央のみの合否ではない。

[connection-audit.json](data/connection-audit.json)は、胸郭外側寄り1.221428u、胴前面方向0.409685u、胴側面方向0.394015uの空きを検出。X=3.05uの内側断面でも0.865660uを確認した。胸郭との重なりと、背面に抜けないことは成立するが、接続は不合格。

[appearance-review.json](data/appearance-review.json)で15枚を目視確認。通常正面の先端は下向きの斜面で、総合形状は接続不成立を残す。四隅の位置が同色で読みにくい箇所は、無地図を保持したうえで別の厳密投影図に引出線付きラベルを付けた。隠れた辺を露出した辺として描いていない。

## 4. 全12頁の検版

- 一次検版：MuPDF、全12頁をPNGへ描画して1頁ずつ目視。[pdf-primary-review.json](data/pdf-primary-review.json)。
- 独立検版：Poppler、110dpiで全12頁をPNGへ描画して1頁ずつ目視。[pdf-independent-review.json](data/pdf-independent-review.json)。
- 日本語の字形、図抜け、文字切れ、表の収まり、ラベルの衝突、頁番号、比較列の対応を確認。欠陥0件。
- 図版32配置の縦横比を保存PDFから検査。面・接続・見た目を分離し、上向きの最新評価、未展開範囲、正式採用なしを確認。
- 6頁の中央角はR-A／L-Bの引出線で区別できる。8頁は境界だけでなく内側断面も併記。

組版と配置台帳は[pdf-layout-audit.json](data/pdf-layout-audit.json)、頁目次は[page-map.json](data/page-map.json)。

## 5. 刊行するPDF

| 項目 | 値 |
|---|---|
| ファイル | review.pdf |
| 頁数・判型 | 12頁・A3横 |
| bytes | 2,150,734 |
| SHA-256 | `0cf345a1e2bbb65bd10e87978416b7eceac1128b792521ce1e521c8ec7f50353` |

原本ZIPと中身の同一性は[zip-audit.json](data/zip-audit.json)、成果全件のハッシュは[artifact-manifest.json](data/artifact-manifest.json)。可変の本刊行記録・保存後照合記録・マニフェスト自身は自己参照を避けて台帳の対象外にする。

## 6. GitHub保存後の照合

2026-12-12 JSTに、同じ作業ブランチ `work/bust-deformation-v05` へ刊行コミット `5c0951c2f72eb48047f4881a2ca6cf8946937f4c` を保存。その固定コミットを別のGitオブジェクト保管先へ取得し直し、次を照合した。結果は **PASS**。ここでのPASSは保存・再取得の一致を示し、形状の総合合格や正式採用を示さない。

| 照合対象 | 結果 |
|---|---|
| 成果台帳の79点 | 全件のバイト数・SHA-256が検版済み手元原本と一致 |
| PDF | 12頁・2,150,734 bytes・第5節のSHA-256と一致 |
| 全頁の再描画 | 固定コミットのPDFを全12頁描画。検版済み全12頁と画素単位で一致 |
| 今回の編集原本と比較用原本 | 3点を再取得してJSONとして開き直し。内容とハッシュが一致 |
| 保護対象のv06原本 | 12点すべてが起点と同じSHA-256。上向き5点を含む |
| 原本ZIP | 台帳のSHA-256と一致。内包原本は保存前のZIP監査どおり |

全件の結果は [fixed-commit-verification.json](data/fixed-commit-verification.json)。照合スクリプトは [verify_publication.py](tools/verify_publication.py)。この節の追記では、PDF・モデル・図版・設計値を変更していない。

固定リンク：

- [12頁レビューPDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/5c0951c2f72eb48047f4881a2ca6cf8946937f4c/docs/experience-design/design-person/01-01/bust-cube-study/v07/review.pdf)
- [D-standard編集原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/5c0951c2f72eb48047f4881a2ca6cf8946937f4c/docs/experience-design/design-person/01-01/bust-cube-study/v07/models/D-standard.bbmodel)
- [編集・比較原本ZIP](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/5c0951c2f72eb48047f4881a2ca6cf8946937f4c/docs/experience-design/design-person/01-01/bust-cube-study/v07/editable-models.zip)
- [v07索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/5c0951c2f72eb48047f4881a2ca6cf8946937f4c/docs/experience-design/design-person/01-01/bust-cube-study/v07/README.md)

## 7. 次のレビュー

3頁→4頁→5・6頁→8・9頁を確認。上向き原本を基準に残し、下向きの面全露出と付け根接続の両立が未解決であることをレビューする。01-01比較まで。正式採用・MOD実装・01-02へ進まない。
