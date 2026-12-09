# 新01-01｜素体と体格差

**現在の比較は P01-01-S2：成人男性2案・女性2案の標準素体設定画。4案とも未採用。** 新正本は `mereep11001zzz-sketch/minecraft-liferp-design`。今回の候補は `main` から分けた設計用ブランチ `design/01-01-standard-cuboid-candidates` で管理する。新01の中の01-01成人標準候補だけを扱う。

## 最初に開くもの

1. [4案の比較画像](standard-cuboid-s2/images/00-comparison.png)：男性 M1/M2、女性 F1/F2をそれぞれ比較する。
2. 各案の完成イメージ・構造三面図：[M1](standard-cuboid-s2/images/01-M1.png) ／ [M2](standard-cuboid-s2/images/02-M2.png) ／ [F1](standard-cuboid-s2/images/03-F1.png) ／ [F2](standard-cuboid-s2/images/04-F2.png)。
3. [首・肘・膝・腰と手の接続](standard-cuboid-s2/images/05-connections.png) ／ [女性の胸の回転支点と仮角度](standard-cuboid-s2/images/06-chest-pivot.png)。
4. [設定画一式の索引](standard-cuboid-s2/README.md) ／ [構造メモ](standard-cuboid-s2/structure.md) ／ [確認範囲と検証記録](standard-cuboid-s2/verification.md)。

## 再現の原本と採否

| 保存物 | 入口 |
|---|---|
| 幅・高さ・奥行き・位置・回転 | [geometry.json](standard-cuboid-s2/geometry.json) ／ [部品表](standard-cuboid-s2/parts.csv) |
| 分割・重なり・造形とテクスチャの役割 | [構造メモ](standard-cuboid-s2/structure.md) |
| 公式ガイドと今回の解釈 | [出典と判断](standard-cuboid-s2/sources.md) |
| 比較図と判断順 | [P01-01-S2索引](standard-cuboid-s2/README.md) |

各案の正面・側面・背面は同じ部品座標から投影し、完成イメージと構造図の関係を示す。これらはBlockbenchで同じ形を再現するための設定画であり、本番モデル・リグの完成品ではない。

**次は、けーくんが男性・女性の基準候補をそれぞれ選ぶ。その後にBlockbenchで再現する。** 本番3D制作、Codex起動、MOD実装、採用確定はまだ行わない。首・肘・膝・腰の静止接続と、可動時の成立は別に判断する。

前の2Dラフはユーザー判断で不採用。今回の指示を現行の制作方針とし、過去のラフやR1 PDF・原本・検版記録は上書きしない。R1資料の検版済みという事実は履歴として残し、S2の採用や検証の証拠に流用しない。

[新01の正本](../../phase-01-person.md) ／ [全体の進捗](../../progress.md)。

## 次のチャットで再開するとき

1. 新リポジトリの最新 `main` と設計用ブランチの先頭を確認し、S2の後続保存やレビューを引き継ぐ。
2. [S2索引](standard-cuboid-s2/README.md)・[構造原本](standard-cuboid-s2/geometry.json)・[検証記録](standard-cuboid-s2/verification.md)を照合し、保存済みの設定画を作り直さない。
3. 男女の基準候補が未選定ならレビューから続ける。選定された案・部位・条件が記録されてから、次工程のBlockbench再現へ進む。

<a id="r1-history"></a>

## R1の比較履歴

以下はR1刊行時の記録。R1の推奨・次の作業・再開手順は当時の履歴であり、現在の作業は上記S2から続ける。

**成人15案・30頁の比較PDFを全頁検版済み。採用未判定。** 正本は `mereep11001zzz-sketch/minecraft-liferp-design` の `main`。新01の中の01-01成人比較だけを扱う。

### R1で最初に開くもの

- [30頁比較PDF](review.pdf)：1頁の一覧 → 4頁の輪郭 → 5-6頁の無地／テクスチャ → 25-27頁の共用寸法。
- [設計と判定条件](design.md) ／ [頁と案ID・図・形状SHAの対応](page-map.json)。
- [刊行監査](publication-audit.md)：今回のPDFのSHA・全頁検版・数値と図の一致・確認範囲。
- [新01の正本](../../phase-01-person.md) ／ [全体の進捗](../../progress.md)。

### R1で比較できること

| 頁 | 比較 |
|---|---|
| 1 | 全15案、今回選ぶ点、各案の詳細頁 |
| 2 | 新旧の原本と提案・採用の区別 |
| 3 | 肩、胸の奥行、骨盤の外幅、胴脚配分を一条件ずつ変更 |
| 4 | E1/N0/E2/E3の複合輪郭。男性的／中間／女性的／幅のある見え方 |
| 5-6 | V1/N0/V2/V3の量感。無地と同一形状のテクスチャを横並び |
| 7 | X1/X2で輪郭と量感を独立に組み合わせる |
| 8-9 | 成人の身長差、目線・接点、全15案の寸法 |
| 10-24 | 全15案それぞれの四面・斜め・4m/8m・寸法・変更値 |
| 25-27 | 同じ取っ手と椅子で目線、足裏、座面、到達の関係 |
| 28 | 今回に含めない年齢差、後続の関節・動作との接続 |
| 29 | 推奨構成、けーくんのレビュー票（採否未記入） |
| 30 | 編集原本・再現・出典・確認範囲 |

### R1の原本と再現

| 保存物 | 入口 |
|---|---|
| 設計・出典 | [設計書](design.md)、[出典調査](source-audit.md)、[全26設計＋5実装の参照影響](phase-impact.md) |
| 数値と撮影条件 | [15案の数値](candidates.json)、[カメラ](cameras.json)、[接点](contact-metrics.json)、[目線](contact-eye-metrics.json) |
| 編集モデル30点 | [models](models/)：各案の `-plain.bbmodel` と `-texture.bbmodel`。例：[N0無地](models/N0-plain.bbmodel)、[V2無地](models/V2-plain.bbmodel)、[V2表面](models/V2-texture.bbmodel) |
| 表面と比較図 | [テクスチャ30点](textures/)、[比較画像201点](figures/) |
| 組版と出力 | [編集HTML](review.html)、[組版Python](tools/build_review.py)、[CSS](tools/review.css)、[PDF出力](tools/print_review.py) |
| 手順と監査 | [再現手順](tools/MODEL_README.md)、[保存PDF検査](tools/verify_review.py)、[数値監査](numeric-audit.md)、[検版証拠](proof/) |

HTMLをローカルで開く場合は `figures/` を含むこのディレクトリごと取得する。生成済みモデルはGeneric形式の編集データで、実アプリ内のリグ完成品ではない。

### R1の回収と保存

新正本の開始点は `3142cd195e52ace4ddf42adb7a9be46c0dcb9980`。旧保存点 `5e27f2677939e22bdeeca0e4da342db763c71d31` の98原本を照合し、成人数値・編集原本を新側の `5db06d21135e4069bbc5e1e9db64462244b58868` へ保存。その後、前の環境から201画像・30頁PDF・組版元を回収し、既存成果を用いて不足を修正した。[回収記録](recovery-checkpoint.md) ／ [照合マニフェスト](recovery-manifest.json)。

旧R79の3原本は `references/r79/` に比較用として保持。旧資料の「adopted」は旧V2の履歴で、新LifeRPの採用済み素体・人物IDの対応を示さない。旧側には書き込んでいない。

### R1保存時の現在地と次の作業

保存したPDFの全30頁を開き直し、画像178配置の画素一致、寸法450表示値、横並び、文字の収まりを検版した。GitHub固定コミット `801b8eff162439015776843d5a23d41cf5c1c14b` を別の取得先へ取り直し、PDF30頁・編集モデル30点・全330ファイルの同一性を確認した。[再取得記録](proof/publication-verification.json)。次はけーくんが上記の頁からレビューし、案・部位・角度・条件ごとに採否を記録する。

推奨はN0を比較基準にし、E1/N0/E2/E3の輪郭とV群の量感を独立に選ぶ構成。代表的な筋肉の量感はV2で確認できる。これは本編標準寸法の採用確定ではない。

Blockbenchでの実開き・編集・再保存、MOD実機、関節可動域、着座や把持の成立、年齢別素体は未確認・今回対象外。新01-02以降・旧地形・他フェーズの設計や既存の採否は変更していない。

### R1回収時の再開手順（履歴）

1. 新リポジトリ `main` の先頭とこの索引を確認する。新側の後続成果を優先し、旧側へ書き込まない。
2. [刊行監査](publication-audit.md)のPDF SHA、[頁索引](page-map.json)、案ID・形状SHAを照合する。保存済みのモデル・画像・PDFを作り直さない。
3. 固定コミットの再取得記録があれば読み、完了済み工程を繰り返さず、けーくんの採否または不足する工程から続ける。
