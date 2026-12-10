# LifeRP 01-01｜B-M2・B-F2 無地素体ラフ

**現在の比較：v02。修正方針を反映した採用前ラフ。寸法・55:45・採用はレビュー待ち。**

最初は[別冊PDF](v02/review.pdf)の **2頁（男性）→3頁（女性）**。腕の測定は4頁、親指は5頁、胴・腰は6頁、確定方針と未確定寸法は7頁、元のB案の参照は8頁。

| 版／区分 | 内容 | 入口 |
|---|---|---|
| v02 採用前ラフ | 胴延長・腰縮小・腕55:45の前後比較。男性27箱、女性29箱 | [設計書](v02/design.md)、[PDF](v02/review.pdf)、[男性モデル](v02/models/LifeRP_B-M2_plain_base_v02.bbmodel)、[女性モデル](v02/models/LifeRP_B-F2_plain_base_v02.bbmodel) |
| v02 モデル由来画像 | 正面・真横の前後、肩／肘／手首、親指、胴体 | [男性前後](v02/figures/B-M2-before-after.png)、[女性前後](v02/figures/B-F2-before-after.png)、[腕](v02/figures/arms-before-after.png)、[親指](v02/figures/hand-attachments.png)、[胴体](v02/figures/torso-before-after.png) |
| v01 修正前履歴 | 今回の修正元。前回提出のモデルと確認画像を変更せず複製 | [v01記録](v01/README.md)、[男性モデル](v01/models/LifeRP_B-M2_plain_base.bbmodel)、[女性モデル](v01/models/LifeRP_B-F2_plain_base.bbmodel) |
| 元B案／参照資料 | 修正前の男女コンセプト画像。輪郭参考で、編集原本や採用図ではない | [参照台帳](references/source-register.md)、[男性](references/B-M2-original.png)、[女性](references/B-F2-original.png) |
| 従来の成人15案 | 既存30頁版と30編集原本を維持した比較履歴 | [01-01索引](../../README.md)、[既存30頁PDF](../../review.pdf) |

## 確認範囲

保存したJSONを再読込して数値・接合を検算し、同じモデルの頂点・回転から図版を描画した。手の拡大は全身と同じ右手の要素を表示する。[数値検査](v02/numeric-audit.json)、[寸法と支点](v02/metrics.json)、[刊行監査](v02/publication-audit.md)、[全26設計＋5実装の扱い](v02/phase-impact.md)。

公開コミットから計37ファイルを固定URLで再取得し、SHA-256一致とPDF・PNG・JSONの読込を確認した。[全件記録](v02/proof/fixed-commit-reopen.json)。この取得記録と入口文書の追記で、原本・画像・PDFは変更していない。

**Blockbenchアプリ実開きは未確認。** この作業環境でWeb版のWebGL初期化エラーを確認しており、JSONの読込・数値確認・画像描画・GitHubからのファイル取得とは区別する。可動リグ、アニメーション、MOD、実機、採用判断はこの別冊の検証範囲に含めない。

## 再現

`tools/revise_models.py` は保存したv01を読み、v02の必要な差分だけを適用する。v01と元B案の画像は生成し直さない。再生成はこのディレクトリで、次の順に行う。v02のファイルを更新するため、寸法を試す場合は別の作業コピーを使う。

```sh
python tools/revise_models.py
python tools/verify_models.py
blender -b --python tools/render_revision.py -- --output /tmp/liferp-b-base-render-v02
python tools/compose_figures.py --input /tmp/liferp-b-base-render-v02
python tools/build_review.py --proof-dir /tmp/liferp-b-base-v02-pdf-proof
```

使用環境はBlender 4.3.2、Python 3、NumPy、Pillow、PyMuPDF、fontTools、Noto Sans CJK JPの通常・太字。レンダーの中間PNGは指定した一時ディレクトリに出力する。図版のカメラ・表示部位・入力原本SHAは[レンダー記録](v02/render-manifest.json)、保存する原本・図版・PDF・再生成スクリプトのSHAは[成果物台帳](v02/artifact-manifest.json)を参照。
