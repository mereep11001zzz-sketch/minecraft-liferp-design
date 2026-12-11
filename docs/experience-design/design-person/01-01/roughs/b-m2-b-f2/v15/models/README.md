# v15｜編集可能なBlockbench原本

男女×2姿勢×3表示の12ファイル。直接の修正元は保存点 `68ebafc` のv14。男性の掌2箱、女性の胸郭・胴・左右胸4箱だけを変更した採用前の比較原本。形状とUVは[設計書](../design.md)、実寸差分は[寸法台帳](../geometry-metrics.json)、入力ハッシュは[修正元台帳](../source-register.json)を参照する。

| 対象・姿勢 | 無地グレー | 1pxチェック | 1px線 |
|---|---|---|---|
| B-M2・開き手 | [plain](LifeRP_B-M2_open_plain_v15.bbmodel) | [checker](LifeRP_B-M2_open_checker_v15.bbmodel) | [lines](LifeRP_B-M2_open_lines_v15.bbmodel) |
| B-M2・腕下ろし | [plain](LifeRP_B-M2_relaxed_down_plain_v15.bbmodel) | [checker](LifeRP_B-M2_relaxed_down_checker_v15.bbmodel) | [lines](LifeRP_B-M2_relaxed_down_lines_v15.bbmodel) |
| B-F2・開き手 | [plain](LifeRP_B-F2_open_plain_v15.bbmodel) | [checker](LifeRP_B-F2_open_checker_v15.bbmodel) | [lines](LifeRP_B-F2_open_lines_v15.bbmodel) |
| B-F2・腕下ろし | [plain](LifeRP_B-F2_relaxed_down_plain_v15.bbmodel) | [checker](LifeRP_B-F2_relaxed_down_checker_v15.bbmodel) | [lines](LifeRP_B-F2_relaxed_down_lines_v15.bbmodel) |

各原本に同じ3枚の48×96px PNGを内蔵する。index 0＝無地、1＝1pxチェック、2＝1px線。ファイル名に対応する表示を全ての面へ割り当て済み。同じ人物・姿勢の表示違い3点で、箱寸法・配置・支点・回転・UVは同一。

無地は全身 `RGB=(160,160,160)`。顔正面の8×8pxは空のグレーで、顔パーツ用レイヤーや追加の箱はない。目眉口、髪、服、肌の陰影を含めない。チェック・シアンの線は面のUVと1画素の実寸を読むための診断表示で、素体のデザインには含めない。

原本はGeneric Model、明示的な面別UV。自動Box UVは無効。形状差分を試す際はこの版を複製し、UVの整数端点・画像内・非重複・1px以上の余白を再検査する。保存する実寸には小数を残しており、UVが整数であることを理由にモデル寸法や関節を整数へ丸めない。

比較画像のv14側は、v14の箱とUVをそのまま使い、表示画像だけをv15と同じ無地・診断画像へ合わせる。旧v14原本のテクスチャやファイルは上書きしない。

[全336面UV台帳](../uv-faces.csv) ／ [変更6箱36面](../uv-changed-faces.csv) ／ [独立検査](../proof/numeric-audit.json) ／ [刊行・検版記録](../publication-audit.md)。このJSON形式の保存・検査と、Blockbench GUIの実開き・可動確認・MOD実機の確認範囲は区別する。
