# v13｜編集可能なBlockbench原本

**形状・姿勢の編集原本は4点（男女×2姿勢）。無地・チェックの表示違いをそれぞれ保存して計8ファイル。** 各ファイルに無地・1pxチェックの両テクスチャを内蔵している。plain/checkerの同じ姿勢は同じgeometry・同じUVで、起動時の面texture参照だけが異なる。Generic形式の小数座標を保持する。

| 対象・姿勢 | 無地で開く | 1pxチェックで開く |
|---|---|---|
| B-M2 / 腕を下ろした自然手 | [plain](LifeRP_B-M2_relaxed_down_plain_v13.bbmodel) | [checker](LifeRP_B-M2_relaxed_down_checker_v13.bbmodel) |
| B-M2 / Tポーズ・開き手 | [plain](LifeRP_B-M2_open_plain_v13.bbmodel) | [checker](LifeRP_B-M2_open_checker_v13.bbmodel) |
| B-F2 / 腕を下ろした自然手 | [plain](LifeRP_B-F2_relaxed_down_plain_v13.bbmodel) | [checker](LifeRP_B-F2_relaxed_down_checker_v13.bbmodel) |
| B-F2 / Tポーズ・開き手 | [plain](LifeRP_B-F2_open_plain_v13.bbmodel) | [checker](LifeRP_B-F2_open_checker_v13.bbmodel) |

密度：1m＝16u、1u＝1px。各テクスチャは実画像・論理UVとも64×64。画像の外枠を増やして全箱を並べたもので、局所的な高解像度化ではない。

**Box配置の面別UVで保存している。自動Box UVへ切り替えない。** 調査したGeneric形式の自動Box UVは小数寸法を切り捨てるため、`box_uv=false`・`autouv=0`とし、6面のUV座標を明示した。
.bbmodel内の2画像は埋め込み済みで外部ファイル参照を必要としない。別途[元PNG](../textures/)も同梱する。

寸法・UV範囲・完全な1pxが入る数は[重複を除く全336面CSV](../uv-faces.csv)と[Box展開図](../uv/)を参照。短辺1u未満は指・首の128面（男性64・女性64）。腰1.5uとともに小数のまま保持し、丸めや局所的な高解像度化は行っていない。今回の回収確認では8ファイルの実UV計1,344面と内蔵画像計16点を再読込して照合した。[独立確認記録](../proof/v13-uv-recovery-verification.json)。

静止形状・保存ファイル・図版の数値検証済み。BlockbenchのGUIでの開き直し、リグ、可動、エクスポート形式互換性、Minecraftでの実機描画は未確認。採用はレビュー待ち。
