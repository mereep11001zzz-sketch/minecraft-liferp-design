# R2｜刊行・保存・編集再現記録

## 1. 継承と現在の版

R1 `8e5c1b186dcb0016f8de5a17e5c9f615a20c761d` を起点に、同じ `work/bust-deformation-v05` へ小分けで保存する。main `7d661358c497f54c7fb5433826ce6929d6701178` は変更しない。

継承監査の最初の保存点は `d3b7a8db69ac522cef3d23709981fee85776e114`。R1の270原本、45,984面、保存図315点、92測定の照合記録を保存した。

不足モデルと変形規則の保存点は `0d36b8927a2dc2cca9334d2f59902926a45b7426`。新規76原本、入力・基準角可配置域・寸法・統合台帳を保存した。

実原本からの比較図と画像検版の保存点は `97241bf57f7fb8c709e4a4ff125b62259c7a065a`。保存原本の形・回転・UVを使ったレンダー、年齢・胸・影響姿勢の比較、基準角と胸郭の断面を保存した。

日本語100頁PDF、画像付き索引、原本パッケージ、採否、Phase 01とルートREADMEを揃えた保存点は `94c26c44eea2be92ff400746b58d15c0698ebdae`。PDF内の原本・図への720リンクをこの内容へ固定し、描画を変えずに保存した点は `9a7a0901574d0cf145c068d72374a5e38c806356`。

## 2. 原本と規則

統合測定112ケース、静止64姿勢、候補・静止334原本＋UV診断8原本、不成立9原本。新規は76原本で、保存済み原本の全件再生成は行っていない。[統合監査](data/combined-audit.json) / [原本マニフェスト](data/model-manifest.json)

候補と不成立は別ZIP。全収録ファイルを再読込し、元原本SHA-256との一致を[包装記録](data/package-audit.json)に保存する。

## 3. Blockbench実アプリ

**未実施・必須。** 対象96点（新規76全件、男女標準6、既存境界とUV代表14）を[対象表](data/application-checklist.json)に指定。全ての実操作フラグはfalse。JSONの検査PASSを実アプリのPASSにしない。

接続ブラウザは元ブラウザコンテキストを利用できないというエラー。代替のBlockbench Web 5.2.4は「Error creating WebGL context. Try to update your web browser.」を表示し、1回の再読込後も同じ起動エラーだった。原本を開く段階には到達していない。[環境記録](data/application-environment.json)

## 4. PDF全頁の検版

日本語A3横100頁を全頁1.5倍RGBのPNGへ描画し、**全100頁を個別に目視検版した**。298画像配置の元画像SHAと、画像に結んだ原本SHAを照合。表の全セルと日本語の欠落・図切れ・見出し・採否表示を確認した。93〜98頁の112ケース・672寸法セルは完全精度JSONからの表示値と一致した。

初回に13・56〜63頁の比較順と段説明の不一致、40〜45頁の床線不足を検出した。6枚すべて同じ向きの図は元の順を保持し、姿勢図は元レンダーの `floor_origin_px` から床Y=0を投影して追記した。原本・元画像は変更していない。修正15頁を再目視し、残る85頁は目視済みPNGとSHA一致を確認した。未解決の組版問題は0。

- [100頁の検版統合記録](data/pdf-proof.json)
- [1〜34頁の目視記録](data/pdf-visual-001-034.json)
- [35〜67頁の目視記録](data/pdf-visual-035-067.json)
- [68〜100頁の目視記録と112行の寸法照合](data/pdf-visual-068-100.json)

検版対象PDF：12,187,663 bytes、SHA-256 `5841498df9f1f7f6bd46b5d761c4afe47c9854aeaba346bb6850bd7e8a4119ea`。目視記録は実際に見た各頁PNGのSHAを含む。PDF内の720リンクを同じ原本・図を保存した `94c26c44eea2be92ff400746b58d15c0698ebdae` へ固定し、全100頁のRGB・PNG SHAが目視検版済み版と同一であることを再確認した。各原本のバイト列は一致し、頁対応のURLメタデータだけが異なる。[固定リンク差替え記録](data/pdf-fixed-link-audit.json)

## 5. 固定保存点からの再取得

**固定内容の再取得は実施済み。** 2026-12-13 04:12 JST、`9a7a0901574d0cf145c068d72374a5e38c806356` を別の独立Gitディレクトリへネットワークから取得した。元作業コピーのobject alternatesや共有オブジェクトストアを使わず、HEAD一致・追跡ファイルの変更なしを確認した。

- 索引・PDF・図・編集原本・入力台帳・規則・ZIP・Phase 01・ルートREADMEを含む **1,393ファイル** のサイズとSHA-256が、保存前の照合表と全件一致。エラー0。
- 原本の照合範囲は登録351点と、再現・標準照合に使う既存4原本の計355点。追加4点はBODY-R1の女性低身長Tポーズ、v06 D標準、v09 D下辺修正版、女性B-F2 v17であり、候補数へ足していない。
- 再取得した100頁PDFのSHA-256は第4節と一致。全100頁を再描画し、頁寸法とRGB画素ハッシュが検版済み版と一致した。
- [実際の再取得記録](data/fixed-retrieval.json)は固定コミットと対象パス・期待値・取得値を列挙する。この記録自身と、この結果を反映した後続の説明・台帳は、その1,393ファイルを取得した後の追記である。

GitHubの同じ固定保存点で、[画像付き索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/9a7a0901574d0cf145c068d72374a5e38c806356/docs/experience-design/design-person/01-01/final-review-r2/README.md)の12比較画像が読み込まれ、[100頁PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/9a7a0901574d0cf145c068d72374a5e38c806356/docs/experience-design/design-person/01-01/final-review-r2/review.pdf)の表紙が日本語で表示されることをブラウザで確認した。[薄胸候補の測定原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/9a7a0901574d0cf145c068d72374a5e38c806356/docs/experience-design/design-person/01-01/final-review-r2/models/bust-thin-s280-explicit-opening0p5__measurement.bbmodel)も同じ固定点でファイル名・Rawリンクを確認した。[GitHub表示確認の記録](data/github-ui-check.json)

GitHubのファイル表示・PDF表示・取得後の数値照合は、Blockbench実アプリの開く→別名保存→再読込を代行しない。実アプリの完了数は引き続き **0/96**。

## 6. 全体の判定

必須のBlockbench実アプリ証拠が欠けているため、PDF検版と保存が完了しても01-01最終レビュー完成ゲートは未通過。正式採用、mainマージ、01-02、MOD実装は行わない。

## 7. 2026-12-13の実アプリ再接続・起動確認

固定コミット `472a251` 以降の後続検証記録はなく、指定4件のID・原本パス・SHA-256は一致した。接続ブラウザは元ブラウザコンテキストのエラー、代替Blockbench Web 5.2.4はWebGL起動エラーとなり、最初の原本を開く前で停止した。**指定4件0/4、必須96件0/96のまま。** モデル自体の不合格とは判定せず、数値照合を実アプリの合格に読み替えない。

[今回の停止画面・原本照合・再開位置](application-validation/2026-12-13-attempt-01/README.md) ／ [機械可読記録](application-validation/2026-12-13-attempt-01/attempt.json)。設計・原本・比較図・PDF・96件チェック表は変更していない。
