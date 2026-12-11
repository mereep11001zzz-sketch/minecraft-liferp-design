# v16｜編集可能なBlockbench原本

v15の対応する12原本から、胴 `abdomen` の前後座標と必要な4面のUVだけを変更した採用前の比較原本。各ファイルへ無地・チェック・1px線のPNGを内蔵する。ファイル名の表示違いは初期表示で、箱構成・形状・姿勢は対応する原本間で同一。

| 人物・姿勢 | 無地グレー | チェック | 1px線 |
|---|---|---|---|
| B-M2・開き手 | [plain](LifeRP_B-M2_open_plain_v16.bbmodel) | [checker](LifeRP_B-M2_open_checker_v16.bbmodel) | [lines](LifeRP_B-M2_open_lines_v16.bbmodel) |
| B-M2・腕下ろし | [plain](LifeRP_B-M2_relaxed_down_plain_v16.bbmodel) | [checker](LifeRP_B-M2_relaxed_down_checker_v16.bbmodel) | [lines](LifeRP_B-M2_relaxed_down_lines_v16.bbmodel) |
| B-F2・開き手 | [plain](LifeRP_B-F2_open_plain_v16.bbmodel) | [checker](LifeRP_B-F2_open_checker_v16.bbmodel) | [lines](LifeRP_B-F2_open_lines_v16.bbmodel) |
| B-F2・腕下ろし | [plain](LifeRP_B-F2_relaxed_down_plain_v16.bbmodel) | [checker](LifeRP_B-F2_relaxed_down_checker_v16.bbmodel) | [lines](LifeRP_B-F2_relaxed_down_lines_v16.bbmodel) |

最初は `plain` を開く。PDF2・3頁は胴周辺の真横・斜め、4頁は全身の確認。修正前と比較する場合は、同じ姿勢・表示の[v15原本](../../v15/models/README.md)を使う。

- 男性の胴：幅5.3×高さ3.2×奥行き2.2u。腰5.5×1.5×2.4u。
- 女性の胴：幅4.9×高さ3.0×奥行き2.0u。腰5.3×1.5×2.2u。
- 前後中心0u、胴のX/Y座標・支点・回転、全ての他の箱とUVを保持。胴の東西・上下面だけ奥行きの割当を3→2pxに変更。
- 顔8×8枠と48×96px画像はv15を継承し、内蔵PNG・テクスチャ設定を変更しない。

修正元は固定コミット [`a50db0b7861843d8cea28abb2317787bfb6942ed`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/a50db0b7861843d8cea28abb2317787bfb6942ed)。[入力ハッシュ](../source-register.json) ／ [数値検査](../proof/numeric-audit.json) ／ [設計書](../design.md) ／ [刊行・検版記録](../publication-audit.md)。

JSONの再読込・数値照合・保存原本からの描画と、Blockbench GUIで開いた確認は別に扱う。可動・MOD実機・採用確定は行わない。
