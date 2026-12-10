# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01：B-M2・B-F2の手を、採用前ラフv07で比較する。** v06の前腕・全身の比率を保ち、掌と5指だけを見直す。基準は等長の扇状の開き手。親指を手首寄りから別方向へ開き、同じ箱構成の自然な手を静止姿勢で並べる。

[v07比較PDF（A3縦12頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/review.pdf)は **2頁（男性右手）→4頁（女性右手）**から。3・5頁は左手、6・7頁は腕を下ろした左右の自然手、8頁は全身、9頁は寸法、10頁は確認範囲と出典、11・12頁は等長案と長さ差案の追加比較。

[版別索引・8編集原本・比較画像](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [v07設計書](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/design.md) ／ [刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/publication-audit.md)。

**手の形・角度・寸法の採用は未確定。** 原本8点の独立検査644項目合格。図版10枚・PDF全12頁の目視検版：確認済み。固定コミット `002fc712` からの再取得・読込：確認済み。[再取得記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/proof/fixed-commit-reopen.json)。 Blockbench実開き未確認。リグ・アニメーション・MOD実装は今回の対象外。

[v06の原本・PDF・確認記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v06/publication-audit.md)、v05以前、[v04の指順不一致](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/recovery-review.md)、既存の[成人15案・30頁PDF](docs/experience-design/design-person/01-01/review.pdf)を比較履歴として保持する。

[成果固定版の版別索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/002fc712048fc54db1d732f6c8ddf4e009fe6804/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [成果固定版の12頁PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/002fc712048fc54db1d732f6c8ddf4e009fe6804/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/review.pdf)。この保存点から原本8点とPDFを開き直している。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
