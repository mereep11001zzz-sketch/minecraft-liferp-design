# v09｜検版と保存後照合

2026-12-12 JSTの追記に対応。**基準Dの複製1体の比較設計として刊行。正式採用なし。**

## 1. 着手時の照合と原本の保持

同じ作業ブランチ `work/bust-deformation-v05` の着手時最新は `122a2436ec67d28d0c319654ed5c22a63f243fc9`、mainは `7d661358c497f54c7fb5433826ce6929d6701178`。ユーザー指定の `1896bd3` より後はv08の保存後照合だけで、下側露出の修正は未保存だった。保存前にも両ブランチのheadを再確認した。

修正元はv08 `D-standard-v06.bbmodel`。指定v06 `D-standard.bbmodel` とバイト同一であり、v09では `references/D-standard-v08.bbmodel` に無変更で複製した。新規修正は `models/D-standard-lower-edge-fix.bbmodel` の1体だけ。v01〜v08、B-F2 v17、BODY-R5の既存ファイルを変更していない。保護原本4点のSHA-256、全身29要素中の非バスト27要素・階層・テクスチャの保持を照合した。[出所台帳](data/source-register.json)と[独立幾何](data/independent-geometry.json)を参照。

## 2. 刊行内容

- 新規の編集原本1体と、無変更の比較元1体。いずれも全身29要素、バストは左右各1立方体。
- 同じカメラ・縮尺・照明の無地レンダー10枚。修正前5枚はv08保存図とハッシュ・設定を照合して再利用し、修正後5枚だけ生成。
- 上下の白丸対応、2か所の真横断面、3高さの水平断面、辺と下面の3D診断、下角の拡大を含む比較図8枚。
- 日本語レビューPDF全9頁、原本ZIP、入力・測定・目視記録、生成・独立検査・描画・組版・再取得検証スクリプト。

## 3. 幾何と見た目の結果

今回の白丸は局所down/north共有辺。胴幅の外にあるX=2.75uの実断面で、修正前の下側露出を特定した。以前の白丸はup/south共有辺であり、両方を別々に検査する。

一辺2.80u・ハの字8°は固定し、面角65→71°、基準角を各側で外0.02u・前0.08uへ移した。基準角のY移動は0。下端は18.059007→18.220957u、胸郭底18.20uへの余裕は−0.140993→+0.020957u。下端を底辺へ一致させず、胸郭・胴を拡幅せずに、左右の下側辺と下面全体を胸郭内へ収めた。前の上側辺も内側。前と脇の付け根の支持領域は存在し、その方向の空気区間は0。背面余裕は0.154046u。

前への出幅は1.057233→0.868137u、**17.885917%減少**。ふくらみが同量維持されたとは扱わない。無地の真横・斜め下・正面・背面で、ふくらみと胴の後退、中央奥の胸郭、下角の露出解消を確認した。胸郭から胴前面の後退0.60uは保持。担当の図・モデル照合に加え、別担当が真横・斜め下・背面を目視した。

修正前は旧v08条件では成立していたが、今回の下側露出禁止条件では不合格。旧判定を変更せず、今回の不合格図を残した。修正後は指定された静止幾何と外観の比較条件に合格。下側断面が存在しない場合はN/Aとし、「空隙0」の測定結果へ置き換えていない。余裕が小さいため、他サイズや動作への成立は未確認。[測定CSV](data/measurements.csv)・[目視記録](data/appearance-review.json)。

## 4. 全9頁の検版

保存した最終PDFをMuPDFで開き直し、各頁を個別に目視。主担当も1・4・8頁を拡大確認した。日本語字形、文字と図の重なり・切れ、図抜け、原本名、入力と測定値、修正前後の同縮尺を照合した。4頁の拡大図で+0.020957uの内側余裕を判読できる。PDFの図は縦横比を保持して配置した。

検版PNGは `get_text()` → `get_text('dict')` → `get_image_info()` → `get_pixmap(Matrix(1.2,1.2), alpha=False)` の順で作成する。v08で確認されたMuPDFの画像キャッシュ依存に合わせ、保存後の再描画にも同じ手順を使用する。画素比較の許容差は0。頁ごとの確認・PNGハッシュ・図版入力ハッシュは[pdf-layout.json](data/pdf-layout.json)に記録した。

## 5. 刊行版

| 項目 | 値 |
|---|---|
| ファイル | review.pdf |
| 頁数・判型 | 9頁・A3横 |
| bytes | 1,715,376 |
| SHA-256 | `377ea5d05c6b49e2d53ed732739462fbc4ee8760302d963bec53bfa375297092` |
| 成果台帳の対象 | 46点 |
| 編集原本 | 新規修正1体＋無変更の比較元1体 |

[原本ZIP照合](data/zip-audit.json)、[成果台帳](data/artifact-manifest.json)。可変の本刊行記録、保存後照合記録、台帳自身は自己参照を避けて成果台帳から除く。

## 6. GitHub保存後の照合

同じ作業ブランチ `work/bust-deformation-v05` に刊行コミット `0701b479e9e41881b4ba7f3ccac0145f36b6d7db` を保存した。この固定コミットを、既存Gitオブジェクトを共用しない新しい取得先へネットワークから取り直し、結果は **PASS**。独立取得先にはalternatesを設定せず、対象50個のblobを取得した。

| 照合対象 | 保存後の結果 |
|---|---|
| 成果台帳46点 | 全件のbytes・SHA-256・ローカル検版版とのバイト一致 |
| 原本2点 | 新規修正1体＋比較元1体をJSONとして開き直し、29要素・2立方体・非バスト27要素・階層・テクスチャを照合 |
| 比較元D-standard-v08 | 指定v06 D-standardおよびv08の保存原本とバイト一致 |
| 保護対象4原本 | B-F2 v17・BODY-R5・v06 D・v08基準DのSHA-256一致 |
| PDF | 9頁・1,715,376 bytes・第5節のSHA-256と一致 |
| 全頁の再描画 | 全9頁を同じpreflightで再描画。検版PNGとRGB全画素一致・許容誤差0 |
| 原本ZIP | 成果台帳のSHA-256一致。内包8ファイルはZIP監査のとおり |

結果は[fixed-commit-verification.json](data/fixed-commit-verification.json)、照合処理は[verify_publication.py](tools/verify_publication.py)。保存の一致は、正式採用や大小の合格を示すものではない。この追記コミットで変更するのは本刊行記録と保存後照合記録の2点だけで、PDF・原本・図・入力・測定値を変更していない。

固定リンク：

- [9頁レビューPDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/0701b479e9e41881b4ba7f3ccac0145f36b6d7db/docs/experience-design/design-person/01-01/bust-cube-study/v09/review.pdf)
- [新規修正1体・比較原本の索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/0701b479e9e41881b4ba7f3ccac0145f36b6d7db/docs/experience-design/design-person/01-01/bust-cube-study/v09/models/README.md)
- [編集原本ZIP](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/0701b479e9e41881b4ba7f3ccac0145f36b6d7db/docs/experience-design/design-person/01-01/bust-cube-study/v09/editable-models.zip)
- [v09の索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/0701b479e9e41881b4ba7f3ccac0145f36b6d7db/docs/experience-design/design-person/01-01/bust-cube-study/v09/README.md)
- [変更値と設計](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/0701b479e9e41881b4ba7f3ccac0145f36b6d7db/docs/experience-design/design-person/01-01/bust-cube-study/v09/design.md)

## 7. 最初に見る頁と範囲

**1頁 → 3・4頁 → 5頁 → 6頁。** 真横と斜め下の見た目、胴幅の外の断面、下角の拡大、下側水平断面、上下辺と下面の同時包含を順に確認する。ハの字は7頁、入力・出幅減少・背面は8頁、正面と原本・出所は9頁。

今回の新規制作は基準Dの複製1体だけ。大小は未展開。正式採用、MOD実装、01-02へ進めない。Blockbench用保存JSONの構造と静止形状は照合済みだが、GUIで開いて再保存する往復、動作と実機は未実施。
