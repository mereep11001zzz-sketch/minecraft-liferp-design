# BODY-R2｜出典と設計値の区別

本版は2026-12-11のユーザーレビューを設計入力とし、保存点`1b1ddf46b9752bc152d74cc1edbc707f2b5634db`のBODY-R1を継承する。

- [固定原本・ハッシュ](../body-r1/data/source-register.json)：男性B-M2 v16・女性B-F2 v17の4原本。元コミット`1475ccd6198ae43c02f816faca284fc6b1ed46e9`。
- [既存の年齢・身長参考資料](../body-r1/references.md)：出典値とLifeRPの造形用制御点を区別したまま継承。
- [Minecraft Style Guide](https://blockbench.net/wiki/guides/minecraft-style-guide/)：2026-12-11に公式本文を再確認。大きい直方体の構成、必要な回転、要素を増やし過ぎない方針を参照。

胸の背面余裕0.10u、膝の片側余裕0.04u、バスト倍率、静止姿勢2/0/8度、筋肉・体脂肪入力-1〜1、個別に許容したSAT値は今回のLifeRP設計値。人体統計・体脂肪率・筋肉の重量・衣料のカップ数の測定値ではない。静止見本の姿勢を年齢や性格に固定しない。

新版の根拠は[保存モデルの独立検査](proof/review-geometry-audit.json)、[有限の境界検査](proof/review-boundary-audit.json)、[原本からの差分](data/revision-edits.json)、実モデル由来の図と全頁検版を合わせて確認する。数値検査を正式採用へ読み替えない。
