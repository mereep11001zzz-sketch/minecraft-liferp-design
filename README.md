# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01：v08 Bを修正元とする採用前ラフv09。** 肩の付け根を0.6u上げ、腕を0.4u延長して上腕＜前腕へ配分。腰・足・全高を固定して太もも＜すねとし、女性胸は同じ付け根で下へ回す。v08 Bの手と男女の体格を引き継ぐ。

[v09比較PDF（A3縦10頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v09/review.pdf)は **2頁（男性全身）→3頁（女性全身）**から。4・5頁は黒輪郭、6頁は肩・腕、7頁は腰・脚、8頁は女性胸、9頁は実測値、10頁は編集原本と確認範囲。 全身は腕を下ろした正面・真横・斜めでv08 Bと並べ、同じ縮尺・床線・照明と黒輪郭で判断する。

[版別索引・4編集原本・比較画像](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [v09設計書](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v09/design.md) ／ [修正元](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v09/source-register.md)。**48：52は試作比率であり、採用値ではない。**

原本4点の独立数値検査は2,382項目合格・失敗0。図版8枚・PDF全10頁の目視検版を完了。前チャットの最終成果を回収し、同じPDF全10頁を再検版済み。回収保存点 `69cbfc7` の全39ファイルをGitHubから再取得し、バイト一致を確認。原本4点の読込とPDF全10頁の再描画も確認済み。[刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v09/publication-audit.md)で確認状態を個別に管理する。Blockbench実開きは未確認。形・比率の採用は未確定。

[v08の原本・11頁PDF・確認記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/publication-audit.md)とv07以前、既存の[成人15案・30頁PDF](docs/experience-design/design-person/01-01/review.pdf)を比較履歴として保持する。v08 Bの指定は今回の修正元に関するもので、A/Bの選び直しやv08の作り直しは行わない。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
