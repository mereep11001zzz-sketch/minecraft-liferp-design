# LifeRP 01-01 R2｜Blockbench起動確認・停止記録

**原本を開く前で停止。指定4件は0/4、必須96件は0/96のまま。実アプリ検証済みにはしない。**

記録：2026-12-13 07:41 JST。起点は固定コミット `472a251f2ea85344d1c8bc070a11cb73705d2e30`。R2の方向性は確認済み、正式採用は未実施。

## 後続記録の確認

GitHubの全9ブランチを確認した。`main` は `7d661358c497f54c7fb5433826ce6929d6701178`、作業ブランチ `work/bust-deformation-v05` は起点の `472a251` と一致する。R2以降の実アプリ検証記録はなく、96件の `open`・`save_as`・`reopen` はすべてfalse。済んだアプリ検証の再実行はない。

## 止まった箇所

1. 接続ブラウザは、元のブラウザコンテキストを利用できないエラーで接続できなかった。
2. 代替の公式Blockbench Webを開くと、5.2.4の起動画面に次のエラーが表示された。

> Error creating WebGL context. Try to update your web browser.

このため、最初のR2-M0139を開く段階に到達していない。今回の再読込・Factory Resetは0回。指定4件の別名保存、再読込、造形・回転・UV・交差の実アプリ判定は未実施。起動停止はモデル自体の不合格を意味しない。

![Blockbench 5.2.4の起動停止画面](blockbench-startup-blocked-20261213.jpg)

この画像は起動停止の証拠だけであり、モデル検証のスクリーンショットではない。

## 指定4件の原本同一性

以下のID・パス・SHA-256は、96件チェック表、全原本台帳、回収済み実ファイルで一致した。これは原本照合であり、アプリ検証には数えない。パスはリポジトリルートからの相対パス。

### R2-M0139｜標準女性・測定直立

- 原本：`docs/experience-design/design-person/01-01/final-review-r1/models/F-standard__measurement.bbmodel`
- SHA-256：`4cc071e06e31e64fd13408ee957a3ddb367821fbfd8797a9344a37a4a3de27bd`
- 検証時の別名保存先：`application-roundtrip/R2-M0139-F-standard__measurement.bbmodel`（まだ未作成）
- 期待判定：原本の形状・回転・UV・内蔵画像を維持する。
- 今回：開く／別名保存／再読込はすべて未実施。

### R2-M0271｜標準女性・1px線UV診断

- 原本：`docs/experience-design/design-person/01-01/final-review-r1/models/uv/F-standard__line.bbmodel`
- SHA-256：`c1fc0c0019fb4fbcd5f327f0d7d16c38f88477a6c384344ec086b9efa264bbb9`
- 検証時の別名保存先：`application-roundtrip/R2-M0271-F-standard__line.bbmodel`（まだ未作成）
- 期待判定：1px線UVと画像割当を維持し、欠落・ぼけ・別テクスチャ化がない。
- 今回：開く／別名保存／再読込はすべて未実施。

### R2-M0344｜修正後の身構え（踏ん張り）姿勢

- 原本：`docs/experience-design/design-person/01-01/final-review-r2/models/posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel`
- SHA-256：`38774213729ccd90d778fedc06332b5bbea9cffd3c04e45f64f3767c505287ca`
- 検証時の別名保存先：`application-roundtrip/R2-M0344-posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel`（まだ未作成）
- 期待判定：胸郭の外に出る上腕と胸の交差がない。胸郭内部の意図した重なりを交差不合格に含めない。
- 今回：開く／別名保存／再読込はすべて未実施。

### R2-M0276｜同姿勢・初回位置の不合格見本

- 原本：`docs/experience-design/design-person/01-01/final-review-r2/diagnostics/posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel`
- SHA-256：`7423e82845e0f017f9767a3ba87a02723446ef7cae1e6c49af77d85a24a8537f`
- 検証時の別名保存先：`application-roundtrip/R2-M0276-posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel`（まだ未作成）
- 期待判定：左右上腕と胸の胸郭外交差が原本どおり残る。不合格形状が保持されることが再保存の期待結果。
- 今回：開く／別名保存／再読込はすべて未実施。

**R2-M0344とR2-M0276は同じファイル名。`models/`と`diagnostics/`、ID接頭辞、原本ハッシュで区別する。** 修正版の合格条件は胸郭外の交差がないことであり、全箱間の重なりゼロではない。両者の再読込後の交差状態は今回未判定。

## 継続位置

Blockbenchが起動する操作可能な環境で、R2-M0139 → R2-M0271 → R2-M0344 → R2-M0276の順に、開く → ID付き別名保存 → 再読込を行う。原本と再保存版の造形・回転・UV・内蔵画像、修正版と不合格見本の交差状態を実アプリ上で判定し、各段階のスクリーンショットと保存ファイルを記録する。4件が通るまでは残り92件へ進まない。

既存の設計・モデル・図版・PDF・96件チェック表は変更していない。数値検証スイートの再実行も行っていない。正式採用・mainマージ・01-02・MOD実装には進んでいない。

[機械可読の停止記録](attempt.json) ／ [96件チェック表](../../data/application-checklist.json) ／ [R2刊行記録](../../publication-audit.md)
