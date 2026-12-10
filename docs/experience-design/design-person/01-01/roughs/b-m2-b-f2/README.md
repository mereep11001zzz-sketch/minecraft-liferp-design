# LifeRP 01-01｜B-M2・B-F2 無地素体ラフ

**現在の比較：採用前ラフ v03。寸法・55:45・素体の採用はレビュー待ち。**

最初は[v03別冊PDF（A3縦8頁）](v03/review.pdf)の **2頁（男性）→3頁（女性）**。4頁は胸・胴・腰、5頁は腕・脚、6頁は親指の掌基準移動、7頁はレビュー待ち、8頁は出典と確認範囲。

| 版／区分 | 内容 | 入口 |
|---|---|---|
| v03 採用前ラフ | 胸・上腕・太ももの量感を残し、胴腰と末端の厚み差、親指の近位移動を比較 | [設計書](v03/design.md)、[PDF](v03/review.pdf)、[男性モデル](v03/models/LifeRP_B-M2_plain_base_v03.bbmodel)、[女性モデル](v03/models/LifeRP_B-F2_plain_base_v03.bbmodel) |
| v03 モデル由来画像 | 共通Tポーズの正面・真横・斜め前、胴体、腕脚、手首と親指 | [男性前後](v03/figures/B-M2-before-after.png)、[女性前後](v03/figures/B-F2-before-after.png)、[胸胴腰](v03/figures/torso-before-after.png)、[腕脚](v03/figures/limbs-before-after.png)、[親指](v03/figures/hand-before-after.png)、[全体](v03/figures/v03-overview.png) |
| v02 直接の修正元・比較履歴 | 胴延長・立方体腰縮小・腕55:45の前回ラフ。配下のファイルは変更しない | [設計書](v02/design.md)、[PDF](v02/review.pdf)、[男性モデル](v02/models/LifeRP_B-M2_plain_base_v02.bbmodel)、[女性モデル](v02/models/LifeRP_B-F2_plain_base_v02.bbmodel)、[刊行・再取得記録](v02/publication-audit.md) |
| v01 初期履歴 | 前回提出の原本と確認画像を変更せず保持 | [v01記録](v01/README.md)、[男性モデル](v01/models/LifeRP_B-M2_plain_base.bbmodel)、[女性モデル](v01/models/LifeRP_B-F2_plain_base.bbmodel) |
| 元B案／参照資料 | 輪郭参考で、今回の編集原本や採用図ではない | [元B案台帳](references/source-register.md)、[男性](references/B-M2-original.png)、[女性](references/B-F2-original.png)、[v03修正元の区別](v03/source-register.md) |
| 従来の成人15案 | 既存30頁版と旧編集原本を維持した比較履歴 | [01-01索引](../../README.md)、[既存30頁PDF](../../review.pdf) |

公開した6図版・別冊全8頁を目視検版し、固定コミットから計33ファイルを再取得してSHA一致と内容の読込を確認した。[再取得記録](v03/proof/fixed-commit-reopen.json)。アプリ実開きとは区別する。

## v03で変更すること

腰の「3辺が等しい立方体」は取り消し、独立した横長・低い・薄い1箱にする。胸と胴の分離、女性胸下の回転2立方体、脚の3箱と各長さ、男女の体格差を維持。親指は箱本体と支点を掌基準で0.25u手首側へ移し、手首面からの根元距離を0.35u→0.10uにした。掌や他4指の相対形状は維持する。

v03の保存モデルは静止Tポーズ。v02原本はAポーズのまま保持し、比較時だけ腕と手の一式を剛体配置する。両版共通で肩を胸側面へ寄せ、上腕上辺と胸上辺を揃えるため、T姿勢で肩と胸に隙間を作らない。これは箱の寸法差とは別の比較姿勢の規則。[寸法と配置の定義](v03/design.md)。

## 確認範囲

保存JSONの再読込による独立数値検査は**197項目合格**。同じモデルの箱と回転から図版を描画し、手の拡大は全身と同じ右手と前腕端を表示する。[数値検査](v03/numeric-audit.json)、[寸法・掌相対座標](v03/metrics.json)、[レンダー記録](v03/render-manifest.json)、[刊行監査](v03/publication-audit.md)、[全26設計＋5実装の扱い](v03/phase-impact.md)。

図版・PDFの目視検版と、保存後のGitHub固定URLからの再取得は刊行監査で別管理。v02の再取得結果をv03へ流用して確認済みとは扱わない。

**Blockbenchアプリ実開きは未確認。** 既存確認環境のWeb版でWebGL初期化エラーがあり、JSON解析・数値確認・画像描画・GitHub取得と区別する。可動リグ、アニメーション、MOD、実機、採用判断は今回の検証範囲に含めない。

## v03の再現

このディレクトリで次の順に実行する。v03の生成ファイルを更新するため、寸法を試す場合は別の作業コピーを使う。v02、v01、元B案を上書きしない。

```sh
python v03/tools/revise_models.py
python v03/tools/verify_models.py
blender -b --python v03/tools/render_revision.py -- --output /tmp/liferp-b-base-render-v03
python v03/tools/compose_figures.py --input /tmp/liferp-b-base-render-v03
python v03/tools/build_review.py --proof-dir /tmp/liferp-b-base-v03-pdf-proof
```

使用環境はBlender 4.3.2、Python 3、NumPy、Pillow、PyMuPDF、fontTools、Noto Sans CJK JPの通常・太字。入力原本のSHAとカメラは[レンダー記録](v03/render-manifest.json)、保存物のSHAは[成果物台帳](v03/artifact-manifest.json)を参照。

## v02の再現（履歴）

以下はv02を再現する旧手順。共有の`tools/`は今回変更していない。現在のv03作成には上の専用手順を使う。


`tools/revise_models.py` は保存したv01を読み、v02の必要な差分だけを適用する。v01と元B案の画像は生成し直さない。再生成はこのディレクトリで、次の順に行う。v02のファイルを更新するため、寸法を試す場合は別の作業コピーを使う。

```sh
python tools/revise_models.py
python tools/verify_models.py
blender -b --python tools/render_revision.py -- --output /tmp/liferp-b-base-render-v02
python tools/compose_figures.py --input /tmp/liferp-b-base-render-v02
python tools/build_review.py --proof-dir /tmp/liferp-b-base-v02-pdf-proof
```

使用環境はBlender 4.3.2、Python 3、NumPy、Pillow、PyMuPDF、fontTools、Noto Sans CJK JPの通常・太字。レンダーの中間PNGは指定した一時ディレクトリに出力する。図版のカメラ・表示部位・入力原本SHAは[レンダー記録](v02/render-manifest.json)、保存する原本・図版・PDF・再生成スクリプトのSHAは[成果物台帳](v02/artifact-manifest.json)を参照。
