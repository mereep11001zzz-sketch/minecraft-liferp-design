# v17｜女性の編集原本と男性の比率参照

## 女性B-F2：今回の編集原本6点

対応するv16の6原本から、左右前腕の断面と必要な8面のUVだけを変更。2姿勢×無地／チェック／1px線で、同じ姿勢の表示違いは同じ形状を持つ。各ファイルへ3種のPNGを内蔵する。

| 人物・姿勢 | 無地グレー | チェック | 1px線 |
|---|---|---|---|
| B-F2・開き手 | [plain](LifeRP_B-F2_open_plain_v17.bbmodel) | [checker](LifeRP_B-F2_open_checker_v17.bbmodel) | [lines](LifeRP_B-F2_open_lines_v17.bbmodel) |
| B-F2・腕下ろし | [plain](LifeRP_B-F2_relaxed_down_plain_v17.bbmodel) | [checker](LifeRP_B-F2_relaxed_down_checker_v17.bbmodel) | [lines](LifeRP_B-F2_relaxed_down_lines_v17.bbmodel) |

最初は `plain` を開く。PDF2・3頁は列が正面・真横（外側）・斜め、上段がv16修正前、下段がv17修正後。前腕の断面は左右とも幅40/21u・厚み38/21u（約1.904762×1.809524u）。上腕2.0×2.0u、前腕長4.0u、前腕中心・肘手首の支点・掌1.55×1.45u・指を保持。胴の奥行き2.0u・胸郭・脚・顔8×8枠もv16のまま。

## 男性B-M2：変更しないv16の参照原本6点

以下はv16を直接参照する。上腕2.1×2.1u・前腕2.0×1.9uから、幅20/21・厚み19/21の比率を測る。v17として複製・変更しない。

| 人物・姿勢 | 無地グレー | チェック | 1px線 |
|---|---|---|---|
| B-M2・開き手 | [plain](../../v16/models/LifeRP_B-M2_open_plain_v16.bbmodel) | [checker](../../v16/models/LifeRP_B-M2_open_checker_v16.bbmodel) | [lines](../../v16/models/LifeRP_B-M2_open_lines_v16.bbmodel) |
| B-M2・腕下ろし | [plain](../../v16/models/LifeRP_B-M2_relaxed_down_plain_v16.bbmodel) | [checker](../../v16/models/LifeRP_B-M2_relaxed_down_checker_v16.bbmodel) | [lines](../../v16/models/LifeRP_B-M2_relaxed_down_lines_v16.bbmodel) |

修正前の女性原本も[v16一覧](../../v16/models/README.md)から同じ姿勢・表示を参照する。直接の修正元は [`b42f7be1ed75e7387c18abb28658470c83c97e14`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/b42f7be1ed75e7387c18abb28658470c83c97e14)。[入力ハッシュ](../source-register.json) ／ [設計書](../design.md) ／ [数値検査](../proof/numeric-audit.json) ／ [刊行・検版記録](../publication-audit.md)。

静止原本のJSON読込・数値照合・描画を、Blockbench GUIの実開きや可動・MOD実機の合格とは区別する。採用は未確定。
