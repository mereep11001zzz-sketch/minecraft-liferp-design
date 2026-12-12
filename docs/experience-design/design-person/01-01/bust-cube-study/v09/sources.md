# v09｜出所と保持

寸法は保存原本から読み、今回の角度と配置は比較用設計値として明示する。撮影画像の画素を人体寸法の測定資料には使わない。

| 保護した原本 | SHA-256 |
|---|---|
| [D-standard-v06.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/122a2436ec67d28d0c319654ed5c22a63f243fc9/docs/experience-design/design-person/01-01/bust-cube-study/v08/models/D-standard-v06.bbmodel) | `e7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d` |
| [D-standard.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/122a2436ec67d28d0c319654ed5c22a63f243fc9/docs/experience-design/design-person/01-01/bust-cube-study/v06/models/D-standard.bbmodel) | `e7cbc69aa3a8bf0b7f60eaf706fdbdfc5eb824dd27b3784da774e793824c347d` |
| [LifeRP_B-F2_open_plain_v17.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/122a2436ec67d28d0c319654ed5c22a63f243fc9/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel) | `832dd18e650aaa377f89820830e60b76dcdae88a7ab7fb676019bf64dc5a055e` |
| [F-bust-small__measurement.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/122a2436ec67d28d0c319654ed5c22a63f243fc9/docs/experience-design/design-person/01-01/body-r5/models/F-bust-small__measurement.bbmodel) | `d4b1d098386311edc0f8689dfacd1f462a9783f8c011873eff0e0481128f6f7f` |

すべて着手時の固定コミット `122a2436ec67d28d0c319654ed5c22a63f243fc9` とバイト比較。v06 Dとv08基準Dは同じ原本。B-F2 v17・BODY-R5の胸郭・胴と同じ形状を保つ。新規原本はv08の27非バスト要素をそのまま継承した。

添付 `image(5).webp` を実際に開き、下側白丸をdown/north辺に同定した。画像SHA-256は `84b01c027b104a19ed33a09d098c13abbe9412de66d10859e7e41c08024853de`。今回の公開図は原本座標から描き、撮影画像の画素は転載していない。

保存形式と回転の一次資料は [v06出所第3節](../v06/sources.md#3-blockbenchの保存形式と回転の一次資料) のBlockbench公式実装固定参照を継承。既存のGeneric/free・ZYX回転・north=−Z・rescale=falseの契約を用い、今回も保存座標から8頂点と面を再構成した。

通常図は保存済みv04の厳密な箱のレイ描画、独立幾何は固定ハッシュのv08・v06処理を継承。生成器は独立検査へ取り込まない。図は生成画像AIによる見た目推定ではなく、保存した立方体の正確な投影と断面である。

数値は [独立幾何](data/independent-geometry.json)、[断面記録](data/section-records.json)、[測定CSV](data/measurements.csv)。外観は [画像ハッシュ付き目視記録](data/appearance-review.json)。
