# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01「素体と体格差」：成人15案の30頁比較PDFを全頁検版済み。** [比較PDF](docs/experience-design/design-person/01-01/review.pdf)を1頁から開き、輪郭は4頁、無地とテクスチャは5-6頁、椅子・取っ手は25-27頁で判断できる。

数値原本、編集モデル30点、テクスチャ、比較画像201点、組版元、検版記録を保存。[01-01の索引](docs/experience-design/design-person/01-01/README.md) ／ [刊行監査](docs/experience-design/design-person/01-01/publication-audit.md)。旧保存点 `5e27f26` の原本と、前の作業環境の比較原稿を回収し、必要な組版修正と目線追記を行った。

**GitHub固定版からPDFと編集原本を再取得して一致を確認済み。次：けーくんが1→4→5-6→25-27頁を見て、案・部位・条件ごとにレビューする。** [再取得の証拠](docs/experience-design/design-person/01-01/proof/publication-verification.json)。 設計は候補。Blockbench・MOD・実機は未確認。成人の試験値を本編標準にせず、年齢差と01-02以降は今回の比較に含めない。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。

## 配布 JAR の開発環境

Minecraft Java 26.1.2、NeoForge 26.1.2.130、JDK 25、Gradle Wrapper 9.2.1 を使う。新規チェックアウトで `./gradlew --no-daemon clean test build`（Windows は `.\gradlew.bat --no-daemon clean test build`）を実行すると、`build/libs/liferp-0.1.0.jar` を生成する。

[検証と Windows 導入の手順](docs/development/foundation.md) ／ [配布 JAR と実画面を検査する GitHub Actions](.github/workflows/foundation.yml) ／ [土台の検証結果・JAR・撮影記録](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/pull/1)

検証済みの [JAR](docs/development/evidence/0.1.0/liferp-0.1.0.jar) ／ [初回入場の実画面](docs/development/evidence/0.1.0/first.png) ／ [再入場の実画面](docs/development/evidence/0.1.0/reentry.png) ／ [実プレイ動画](docs/development/evidence/0.1.0/first.mp4) ／ [読込・保存ログ](docs/development/evidence/0.1.0/runtime.log)。
