# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01：B-M2・B-F2の無地素体 v05 を採用前ラフとして比較する。** v04のシルエットを保ち、腰の上端を固定して下端だけを0.8u上げ、太ももの上端を同量延長した。女性の胸は実箱中心を0.4u上げ、正面法線を上向き20°から下向き10°へ変更。両手は各指の名前・UUIDを保って箱そのものを移動し、親指の隣を人差し指に直した。

[v05比較PDF（A3縦10頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v05/review.pdf)は **2頁（男性）→3頁（女性）** から。4頁は腰と脚、5頁は女性の胸、6→7頁は男女の両手。8頁は寸法、9頁は修正範囲と採用前の確認、10頁は出典。

[版別索引・比較画像](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [男性原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v05/models/LifeRP_B-M2_plain_base_v05.bbmodel) ／ [女性原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v05/models/LifeRP_B-F2_plain_base_v05.bbmodel) ／ [設計書](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v05/design.md)。

**独立数値検査324項目合格。寸法と素体の採用は未確定。** [数値監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v05/numeric-audit.json) ／ [描画記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v05/render-manifest.json) ／ [刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v05/publication-audit.md)。図版7枚・PDF全10頁の目視検版：確認済み。固定コミットからの再取得・読込：確認済み。Blockbench実開き未確認。新01全体・他フェーズの影響照合・MOD実装は完了扱いにしない。

[v04は比較履歴・指順不一致](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/recovery-review.md)として原本・画像・PDFと当時の検版記録を保持する。v03以前と既存の[成人15案・30頁PDF](docs/experience-design/design-person/01-01/review.pdf)も変更しない。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
