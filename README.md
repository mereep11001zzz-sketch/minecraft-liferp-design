# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01：B-M2・B-F2の無地素体 v03 を採用前ラフとして比較する。** 胸・上腕・太ももの量感を残し、長く薄い胴、横長で低く薄い腰、前腕・すね・足の太さの差を作った。親指の箱本体と支点を掌基準で手首側へ0.25u動かしている。[別冊8頁PDF（A3縦）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v03/review.pdf)は **2頁（男性）→3頁（女性）** から。4頁は胸・胴・腰、5頁は腕・脚、6頁は親指。

[v03の設計・編集原本・比較画像](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md)に、今回の修正方針とレビュー待ちの寸法を分けて記録。v02とv03を共通のTポーズ・縮尺・床線・カメラで比較する。v02原本は変更せず、比較時だけ腕と手を剛体配置した。[v02の比較履歴](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v02/design.md)、v01、元B案、既存の[成人15案・30頁PDF](docs/experience-design/design-person/01-01/review.pdf)と旧原本は保持する。

**次：けーくんが正面の腰幅と量感、真横の厚み差、末端の太さ、親指の近位移動をレビューする。採用は未確定。** 独立数値検査197項目は合格。図版6点・PDF全8頁の検版と、固定版33ファイルの取得・SHA一致を確認済み。[再取得記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v03/proof/fixed-commit-reopen.json)。結果は、[v03刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v03/publication-audit.md)で分けて管理する。[01-01索引](docs/experience-design/design-person/01-01/README.md)。Blockbenchアプリ実開きは未確認。新01全体・他フェーズ・MOD実装の完了を示さない。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
