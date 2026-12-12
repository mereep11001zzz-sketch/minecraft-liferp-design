# v08｜原本と参考の出所

寸法・位置補正・角度はLifeRPの比較用設計値。参考画像を人体寸法の測定資料として使っていない。

## 保存点の照合

見た目の指定原本は `02c1a698b8fe58d67ee79fdfc08a5811d5a0f416`、着手時の同じ作業ブランチ最新は `c6eb61d0e71bc047fe9f49db1ccd5a4564ae36d7`。v06ツリーは指定保存点と同一で、v07以後の保存はなかった。旧作業環境の既存原本・図・生成処理を回収し、remote最新へ合わせた別チェックアウトから継続した。

| 原本 | SHA-256 | 用途 |
|---|---|---|
| [D-standard.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02c1a698b8fe58d67ee79fdfc08a5811d5a0f416/docs/experience-design/design-person/01-01/bust-cube-study/v06/models/D-standard.bbmodel) | e7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d | 見た目の基準 |
| [LifeRP_B-F2_open_plain_v17.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02c1a698b8fe58d67ee79fdfc08a5811d5a0f416/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel) | 832dd18e650aaa377f89820830e60b76dcdae88a7ab7fb676019bf64dc5a055e | 胸郭・胴の保持照合 |
| [F-bust-small__measurement.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02c1a698b8fe58d67ee79fdfc08a5811d5a0f416/docs/experience-design/design-person/01-01/body-r5/models/F-bust-small__measurement.bbmodel) | d4b1d098386311edc0f8689dfacd1f462a9783f8c011873eff0e0481128f6f7f | 胸郭・胴の保持照合 |
| [F-attachment-candidate__measurement.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02c1a698b8fe58d67ee79fdfc08a5811d5a0f416/docs/experience-design/design-person/01-01/bust-cube-study/v03/models/F-attachment-candidate__measurement.bbmodel) | 2c0adb2c84c32ee9e1f066c6c22fc888d8a84f09606216b66e052f967751b65a | 胸郭・胴の保持照合 |

4原本を指定コミットのGitオブジェクトとバイト比較。v08の全11原本はv06の残る27要素を保持する。v17・R5との照合は胸郭・胴の形状・位置・回転を対象とし、既存UVの差は形状差へ数えない。

## 添付画像

今回添付のIMG_0135相当画像は、v07断面の上側の角を白丸で指定する資料。IMG_0132相当画像は、上から見た左右の開きと中央奥の胸郭を示す資料。両画像を実際に開いて照合した。資料の図は保存原本の頂点から再描画し、元写真の画素は公開物へ取り込まない。

| ユーザー参照名 | 添付名 | bytes | SHA-256 |
|---|---|---|---|
| IMG_0135 | image(3).webp | 714808 | a5c9b42b6cf0b02b2a247bc41c62acdd6f81cb7624e6219d243f4ab31ace12f8 |
| IMG_0132 | image(4).webp | 39022 | 0b05fd4abaed003d694367c34abd99943a7346834c30271b43ffbdea66410fa0 |

白丸は「up/south共有辺と断面の交点」と同定した。画像の斜め撮影を寸法測定には使わず、同じ切断平面で保存原本を切った図にPを示す。IMG_0132からは開きの関係を継承し、角度値そのものは比較設計値として8°・14°を明記する。

## 保存形式と描画の継承

保存形式の一次資料は [v06の出所第3節](../v06/sources.md#3-blockbenchの保存形式と回転の一次資料) にあるBlockbench公式実装の固定参照を引き継ぐ。Generic Model/free、ZYX回転、north=-Z、rescale=falseの契約を用い、今回も保存JSONから回転行列と8頂点を読み直した。公式アプリの最新版の仕様全体を確認したという意味ではない。

比較レンダーはv04の保存済み厳密な立方体レイ描画、独立幾何はv06の凸半空間処理を継承し、使用ファイルのSHA-256を記録する。新規生成処理はv08独立監査へ取り込まない。生成画像AIや見た目だけのラフを寸法の根拠にはしていない。

数値の根拠は [独立幾何](data/independent-geometry.json)、[測定CSV](data/measurements.csv)、[断面座標](data/section-records.json)、[最初に崩れる境界](data/failure-boundaries.json)。外観の根拠は [画像ハッシュ付き目視記録](data/appearance-review.json)。正式採用・MOD実装は含まない。
