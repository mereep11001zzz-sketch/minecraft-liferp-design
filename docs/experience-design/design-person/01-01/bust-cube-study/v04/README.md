# P01-01 BUST-TOP-FACE v04｜面の向き3案・外観不合格記録

**[レビュー用PDF（全4頁）](review.pdf) — 全案不採用・正式採用なし。** v03とA・B・Cの既存図・断面・不合格理由を日本語でまとめた。2026-12-12の追加依頼によりPDFだけを作成し、モデル・図の再生成、派生案の追加は行っていない。

版ID：`P01-01-BUST-TOP-FACE-v04`。2026-12-12 JST。
起点は[v03固定版 `67b4e385`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/67b4e385270d310d88acd1ab9a346d53a76868f8/docs/experience-design/design-person/01-01/bust-cube-study/v03/README.md)。開始時の `main` は `7d661358c497f54c7fb5433826ce6929d6701178` でv03より6コミット前。v03ブランチに後続保存はなかったため、指定固定版を比較元とした。

## レビュー用PDF

図版の原本はv04固定版 `a35f93b6b3de3c6bf850d7d71b8ec27d7ec8ed13`。保存先は同じ作業ブランチ `work/bust-top-face-v04`。A3横・4頁を全頁描画して検版し、PDFに埋め込まれた3図の画素が原図と一致することを確認した。

| 頁 | 内容 |
|---|---|
| 1 | v03・A正面向き・B左右8°外向き・C15°下向きの正面比較と比較条件 |
| 2 | 同じ4案の真横・斜め下。脇の四角い側面と横一続きの下の段 |
| 3 | 真横断面・水平断面。接続の成立と外観不合格を分けて確認 |
| 4 | 既存の不合格箇所図と、v03を含む各案の不採用理由 |

全頁に **「全案不採用・正式採用なし」** と明記。図中の「PDFへ進まない」は初回判定時の記録をそのまま残し、4頁の注記で今回のPDFだけの追加依頼を説明した。間隔比較・大小比較・合格候補の編集原本には進めていない。

検版：[PDF刊行確認](data/pdf-publication-verification.json)／[組版・文字・配置台帳](data/pdf-layout-audit.json)／[検版記録第7節](review-audit.md#7-レビュー用pdfだけの追加刊行)。

## 最初に見る図

1. **[正面・真横・斜め下の比較](figures/01-orientation-comparison.png)**：左からv03、正面向き、左右8°外向き、15°下向き。新3案の中心間隔はすべて3.20u。
2. **[不合格箇所の拡大](figures/03-failure-locations.png)**：大きい四角い前面、横一続きの下の段、脇の露出した四角い側面。
3. **[真横断面・水平断面](figures/02-sections.png)**：接続は成立するが、自然な外観には届いていないことを分けて確認する。

## 判定

| 案 | 通った点 | 外観で残った点 | 次段階 |
|---|---|---|---|
| A：正面向き | 左右の面を分離。中央の奥に胸郭。左右とも胸郭より外へ出る | 正方形に近い大きな2面が胸郭に貼り付いて見える。側面にも四角いパーツの輪郭が出る | 停止 |
| B：左右8°外向き | 面の方向差と中央の奥行きが分かる | 前面のタイル状の見え方と、2箱の下を横につなぐ胸郭の段が残る | 停止 |
| C：15°下向き | 付け根回転で前面を下向きにした。箱全体の下降はしていない | 傾いた四角い側面と、下の共通の帯が強く見える | 停止 |

無地の見た目は主担当と独立レビューで確認した。**「2つの立方体では不可能」という結論ではなく、今回の寸法・配置・3方向の試作が外観条件に届かない、という結論。** ユーザー採用・01-01完成を意味しない。

## 共通条件と実測

新3案は胸郭幅だけを6.20uから5.80uへ縮め、胸郭の高さ3.60u・奥行き3.20u・位置を維持。胴は幅4.90u・高さ3.00u・奥行き2.00u・位置を保持。左右各1個、一辺2.80uの立方体。前面 `north` をトップ面とする。

| 実測値 | A 正面 | B 外向き | C 下向き |
|---|---:|---:|---:|
| 箱中心間隔 | 3.200000u | 3.200000u | 3.200000u |
| 最前部までの出幅 | 0.640000u | 0.640000u | 0.640000u |
| トップ面の正面投影間隔 | 0.400000u | 0.816934u | 0.400000u |
| 胸郭前へ露出した輪郭の間隔 | 0.400000u | 0.637042u | 0.400000u |
| 埋まった部分を含む箱全体の投影間隔 | 0.400000u | 0.037565u | 0.400000u |
| トップ面中央の出幅 | 0.640000u | 0.445158u | 0.277653u |
| 左右各側の胸郭からの張り出し | 0.100000u | 0.281218u | 0.100000u |
| 胸郭背面までの余裕 | 1.040000u | 0.677565u | 0.410714u |
| 検証した付け根・脇の空洞 | 0u | 0u | 0u |

「同じ出幅」は胸郭前面から**最前部**までの寸法。面中央の距離は回転によって変わるため、別の行で記録する。埋まった部分を含む間隔を、実際に見える隙間として扱わない。

## 保存物と停止範囲

- [設計・寸法・支点の定義](design.md)
- [独立数値検証](data/independent-geometry.json)／[生成入力](data/orientation-input.json)
- [出典と観察](sources.md)／[今回の指示](request.md)
- [検版・保存記録](review-audit.md)

初回は不合格の比較図・測定・再現手順を保存した。試作用の3モデルは `working-models/` の作業中データで、合格原本として刊行しない。追加依頼でレビュー用PDFだけを作成した。編集原本ZIP、間隔・大小の派生は作成していない。標準B-F2 v17・BODY-R5・v03は上書きしない。

### PDFだけを再出力する場合

既存の3図を読み、PDF内の表示範囲と文字を配置する。モデル生成器や描画器は実行しない。Python、PyMuPDF、fontTools、Pillow、Noto Sans CJKが必要。

```bash
python docs/experience-design/design-person/01-01/bust-cube-study/v04/tools/compose_review_pdf.py
```

### 初回試作の再現手順（今回のPDF作成では実行していない）

再現はリポジトリルートで次を順に実行する。既存版を書き換えず、v04の作業中データと図だけを作る。Python、NumPy、SciPy、Pillow、Noto Sans CJKが必要。

```bash
python docs/experience-design/design-person/01-01/bust-cube-study/v04/tools/build_orientation.py
python docs/experience-design/design-person/01-01/bust-cube-study/v04/tools/verify_geometry.py
python docs/experience-design/design-person/01-01/bust-cube-study/v04/tools/render_analytic.py
python docs/experience-design/design-person/01-01/bust-cube-study/v04/tools/draw_comparison.py
```
