# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01「素体と体格差」：成人男性2案・女性2案の標準素体候補 P01-01-S2。4案とも未採用。** [4案の比較画像](docs/experience-design/design-person/01-01/standard-cuboid-s2/images/00-comparison.png) → [各案の三面図・接続・胸の支点](docs/experience-design/design-person/01-01/standard-cuboid-s2/README.md) の順に確認する。

部品の幅・高さ・奥行き・位置・回転から、同一縮尺・同一姿勢の正面・側面・背面を起こした設定画。完成イメージと構造図を対応させる。[構造メモ](docs/experience-design/design-person/01-01/standard-cuboid-s2/structure.md) ／ [部品座標の原本](docs/experience-design/design-person/01-01/standard-cuboid-s2/geometry.json) ／ [確認範囲と検証記録](docs/experience-design/design-person/01-01/standard-cuboid-s2/verification.md)。設計用ブランチ `design/01-01-standard-cuboid-candidates` で管理する。

**次：けーくんが男性・女性の基準候補をそれぞれ選び、次の工程でBlockbenchによる再現を行う。** 本番3D制作・リグ・MOD実装・Codex起動・採用確定は今回の範囲に含めない。前の2Dラフは不採用として履歴を保持する。

R1の成人15案・30頁PDF、編集原本30点、比較画像、組版と検版記録は[比較履歴](docs/experience-design/design-person/01-01/README.md#r1-history)として保持。[R1 PDF](docs/experience-design/design-person/01-01/review.pdf) ／ [R1の刊行監査](docs/experience-design/design-person/01-01/publication-audit.md)。R1の保存状態と今回の4案の採否は別管理。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
