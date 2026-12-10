# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01：採用前ラフv08のA「手だけ」とB「A＋膝の位置」を比較する。** v07の等長案を土台に、Aは掌の幅・厚みを手首断面へ合わせ、掌を短くして4指へ長さを配分する。BはAと同じ手に膝+0.5uの試案を加える。箱数・角のある造形・男女の体格を保つ。

[v08比較PDF（A3縦11頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/review.pdf)は **2頁（男性全身）→3頁（女性全身）**から。4・5頁は膝と脚、6・7頁は開き手、8・9頁は自然手、10頁は寸法と手首先端の測定、11頁は原本と確認範囲。 全身はv07／A／Bを同じ腕下ろし姿勢・縮尺・床線・照明で判断し、Tポーズは手の構造確認に使う。

[版別索引・8編集原本・比較画像](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [v08設計書](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/design.md) ／ [刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/publication-audit.md)。

**A・Bとも手の形・寸法・膝位置の採用は未確定。** 原本8点の独立検査1,256項目合格・失敗0。図版9枚・PDF全11頁の目視検版：確認済み。固定コミット `51076f1` の41ファイルを再取得し、同一性と読込を確認済み。[再取得記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/proof/fixed-commit-reopen.json)。 Blockbench実開き未確認。リグ・アニメーション・MOD実装は今回の対象外。

[v07の原本・PDF・確認記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/publication-audit.md)、v06以前、[v04の指順不一致](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/recovery-review.md)、既存の[成人15案・30頁PDF](docs/experience-design/design-person/01-01/review.pdf)を比較履歴として保持する。v07の長さ差追加案は未採用で、v08は等長4指を基準とする。

[成果固定版の版別索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/51076f11d6cacfdebd928c0f8fbeff8d58a6840a/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [成果固定版の11頁PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/51076f11d6cacfdebd928c0f8fbeff8d58a6840a/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/review.pdf)。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
