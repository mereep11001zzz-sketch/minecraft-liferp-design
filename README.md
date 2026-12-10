# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01：B-M2・B-F2の無地素体 v06 を採用前ラフとして比較する。** v05の全体像と指順を維持し、腰を男女とも縦1.5u、上端は+0.4uの試案へ。胸郭を固定して胴を下から詰め、太ももの上端と前後面を新しい腰へそろえた。女性胸は付け根を保ち、下向き10°から20°へ回す。

[v06比較PDF（A3縦10頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v06/review.pdf)は **2頁（男性）→3頁（女性）**から。4頁は腰の高さと脚、5頁は腰・太ももの前後面、6頁は女性の胸、7頁は男女4手の指順維持、8頁は寸法、9頁は確認範囲、10頁は出典。

[版別索引・比較画像](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [男性原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v06/models/LifeRP_B-M2_plain_base_v06.bbmodel) ／ [女性原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v06/models/LifeRP_B-F2_plain_base_v06.bbmodel) ／ [設計書](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v06/design.md)。

**寸法と素体の採用は未確定。** [数値監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v06/numeric-audit.json) ／ [刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v06/publication-audit.md)。原本の独立検査364項目合格。図版7枚・PDF全10頁の目視検版：確認済み。固定コミット再取得：未実施。 Blockbench実開き未確認。新01全体・他フェーズ・MOD実装は完了扱いにしない。

[v05](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v05/publication-audit.md)と[v04の指順不一致](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/recovery-review.md)、v03以前、既存の[成人15案・30頁PDF](docs/experience-design/design-person/01-01/review.pdf)は比較履歴として保持する。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
