# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01：B-M2・B-F2の無地素体 v02 を採用前ラフとして追加。** 胴を伸ばし、腰立方体を縮小し、肩→手首の全長を保った腕55:45を比較する。[別冊8頁PDF](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v02/review.pdf)は **2頁（男性）→3頁（女性）** から。腕の支点測定は4頁、親指接合は5頁、胴・腰は6頁。

[v02の設計・編集原本・比較画像](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md)に、確定した修正方針とレビュー待ちの寸法を分けて記録。修正前v01も版別に保存し、元B案の男女2枚は参照資料として区別する。既存の[成人15案・30頁比較PDF](docs/experience-design/design-person/01-01/review.pdf)と30編集原本は変更せず保持。

**次：けーくんが胴の長さ・腰の大きさ・腕55:45の見え方をレビューする。採用は未確定。** 数値162項目・モデル由来6図版・別冊8頁を検版済み。PDF・画像・編集原本を含む37ファイルの固定版再取得も一致確認済み。[再取得記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v02/proof/fixed-commit-reopen.json)。[01-01索引](docs/experience-design/design-person/01-01/README.md) ／ [v02刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v02/publication-audit.md)。Blockbenchアプリ実開きは未確認で、GitHubからの取得確認とは分ける。新01全体・他フェーズ・MOD実装の完了を示さない。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
