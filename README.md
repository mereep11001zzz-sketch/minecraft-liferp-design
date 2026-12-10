# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01：v09を直接修正元とする採用前ラフv10。** 腰と指の断面、男性の上腕・前腕、女性の胸・胴・上腕を調整した。肩位置と腕・脚の48：52、各箱の支点・回転を維持する。

[v10比較PDF（A3縦13頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/review.pdf)は **2頁（男性全身）→3頁（女性全身）**から。4・5頁は黒輪郭、6・7頁は左右の開き手、8頁は女性の胸・胴・腰、9頁は男性の腕、10頁は腰と太ももの接合、11・12頁は寸法、13頁は原本と確認範囲。

全身は腕を下ろした正面・真横・斜め前のv09/v10を同じ縮尺・床線・照明で比較する。腰を絞った接続に合わせ、太ももの外側面だけを調整。女性は胴幅を少し広げ、くびれを弱める。[設計書・変更寸法](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/design.md) ／ [版別索引・4編集原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [全変更箱CSV](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/changed-boxes.csv)。

原本4点の独立数値確認496項目・失敗0。図版10枚・PDF全13頁の目視検版を完了。資料保存点 `5ef55fe` の全39ファイルをGitHubから独立取得し、原本・図版・PDFのバイト一致と全13頁の再描画を確認済み。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/publication-audit.md)。次は2・3頁の全身と4・5頁の輪郭をレビューする。

作業開始時のGitHub `main` は `02b3a24b02d5978a0372fe6106a66d7391708e2e`。直前のv09編集原本から差分を作り、v09以前の原本・図・PDFと[従来の成人15案・30頁PDF](docs/experience-design/design-person/01-01/review.pdf)を比較履歴として保持する。[修正元と照合記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/source-register.md)。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
