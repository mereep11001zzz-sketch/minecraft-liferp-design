# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

> **v04の手は不合格（HAND FAIL）。** 男女の左右4手とも、上から親指→小指→薬指→中指→人差し指。要求する「親指の隣が人差し指」を満たしていない。回収した原本・画像・PDFは変更せず、採用前ラフとして保存する。[回収と訂正](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/recovery-review.md)。

## 現在地と次の作業

**01-01：B-M2・B-F2の無地素体 v04 を採用前ラフとして比較する。** v03の全身シルエットを土台に、腰の高さ、胸と腰の間の胴の長さ、開いた手の3点を修正した。胸と肩を固定して腰を0.8u上げ、胴を下側から0.8u短くし、左右の親指を掌の上側面へ移した。[別冊8頁PDF（A3縦）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/review.pdf)は **2頁（男性）→3頁（女性）** から。両手は4頁（男性）→5頁（女性）、腰と胴・脚の接合は6頁。

[v04の設計・編集原本・比較画像](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md)に、今回の修正方針とレビュー待ちの寸法を分けて記録。v03とv04を共通のTポーズ・縮尺・床線・カメラで比較する。胴の高さは男性5.4→4.6u、女性5.2→4.4u。胸の構造、腕の55:45、男女の体格、膝と足裏の高さは維持する。[v03の比較履歴](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v03/design.md)、v02、v01、元B案、既存の[成人15案・30頁PDF](docs/experience-design/design-person/01-01/review.pdf)と旧原本は保持する。

**現在：腰・胴の指定は一致、手の並びが不一致のため要求全体は不合格。採用は未確定。** 2→3頁で腰と胴、4→5頁で手の不合格箇所を見る。従来の数値検査390項目には指の隣接順序が含まれておらず、総合合格の根拠にはしない。[今回の要求監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/requirements-audit.json)。6図版とPDF全8頁のレイアウト目視検版は合格。保存コミットからの固定版開き直しは **確認済み** として、[v04刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/publication-audit.md)で別々に管理する。[01-01索引](docs/experience-design/design-person/01-01/README.md)。Blockbenchアプリ実開きは未確認。新01全体・他フェーズの影響照合・MOD実装は完了扱いにしない。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
