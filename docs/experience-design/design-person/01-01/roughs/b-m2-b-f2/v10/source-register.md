# v10｜直接の修正元と保存原本

作業開始時にGitHubの `main` を照合し、`02b3a24b02d5978a0372fe6106a66d7391708e2e` を確認。直前のレビュー版はv09。v09の成果保存点は `69cbfc783bce04de87b99ef752cf2d2ff07784dc`、最新コミットはその再取得検証と索引更新で、原本の形状は同じ。

前の作業環境に残るv09原本・図・PDFと現行GitHub保存版を利用した。直接の編集元は下表の4点で、v08へ戻して作り直していない。ソース原本の各バイト列は、固定コミットのGitオブジェクトと照合した。

| モデル・姿勢 | 直接のv09原本 | SHA-256 |
|---|---|---|
| B-M2 / open | [固定原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02b3a24b02d5978a0372fe6106a66d7391708e2e/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v09/models/LifeRP_B-M2_open_v09.bbmodel) | `7b23ad4cc0ea3016ce46f0f9e6d136e2551f53eec6374545bdb162bfc536afad` |
| B-M2 / relaxed_down | [固定原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02b3a24b02d5978a0372fe6106a66d7391708e2e/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v09/models/LifeRP_B-M2_relaxed_down_v09.bbmodel) | `06cd18adb97d5ae7e2603fa48829ca4a7f01a277095d6f003c9f0717d69cb125` |
| B-F2 / open | [固定原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02b3a24b02d5978a0372fe6106a66d7391708e2e/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v09/models/LifeRP_B-F2_open_v09.bbmodel) | `96053a01de3a32c8915d553c7e0947bd1c035ff80e6cf9ebd57a2f947e275238` |
| B-F2 / relaxed_down | [固定原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02b3a24b02d5978a0372fe6106a66d7391708e2e/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v09/models/LifeRP_B-F2_relaxed_down_v09.bbmodel) | `266676e68ca2ab0a624c4b6ee02f1a55b9e3a3b8dbaf3a608b3095e2589982ad` |

[v09比較PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02b3a24b02d5978a0372fe6106a66d7391708e2e/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v09/review.pdf) ／ [前回の設計・肩と腕脚比率](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02b3a24b02d5978a0372fe6106a66d7391708e2e/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v09/design.md)。

## v10の編集原本

| モデル・姿勢 | 編集原本 | SHA-256 |
|---|---|---|
| B-M2 / open | [LifeRP_B-M2_open_v10.bbmodel](models/LifeRP_B-M2_open_v10.bbmodel) | `78cd76a4171333f1063610685b58e6dee146950a29d3ccb0db4265c215c93889` |
| B-M2 / relaxed_down | [LifeRP_B-M2_relaxed_down_v10.bbmodel](models/LifeRP_B-M2_relaxed_down_v10.bbmodel) | `4b28caa0326bd34cb04c5737cc2c17cad9fd79e3e0b1f0aa052faa24ee04d956` |
| B-F2 / open | [LifeRP_B-F2_open_v10.bbmodel](models/LifeRP_B-F2_open_v10.bbmodel) | `3f3431344941b7c05ae01d6f839fda6fce4c417e7ed9a10670718b12279eab64` |
| B-F2 / relaxed_down | [LifeRP_B-F2_relaxed_down_v10.bbmodel](models/LifeRP_B-F2_relaxed_down_v10.bbmodel) | `d59ab1e0d05c2ed0501d8159f5f092aeaa8936747559913e6d66cf402a1bcbbc` |

今回変更した寸法は[設計書](design.md)、全変更箱の座標と支点は[metrics.json](metrics.json)・[CSV](changed-boxes.csv)。全要素の支点・回転を保持している。独立の数値検査は[検査記録](numeric-audit.json)、描画とPDFの版は[刊行監査](publication-audit.md)を参照。

## 資料の役割

- v09：今回の修正前。肩位置・腕脚の長さ比・静止姿勢を引き継ぐ。
- v10：今回の採用前の次版。原本から同条件で図版を書き出す。
- v08以前：比較履歴。今回の直接編集元ではなく、ファイルは維持。
- 黒輪郭：同じ保存原本の同じカメラ投影から生成。
- 編集原本：静止したBlockbench形式。リグ、アニメーション、MOD動作は今回の成果に含めない。
