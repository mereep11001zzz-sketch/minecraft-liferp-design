# 使用原本と判断の出所

## 保存元

- 指定された[v04初回比較 `a35f93b6`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/a35f93b6b3de3c6bf850d7d71b8ec27d7ec8ed13/docs/experience-design/design-person/01-01/bust-cube-study/v04/README.md)。A・B・Cの外観不合格を引き継ぐ。
- 開始時に確認した後続：[v04レビューPDF保存 `f037350f`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/f037350fad0d687cdefddcbc3e91003799f75673/docs/experience-design/design-person/01-01/bust-cube-study/v04/README.md)。このコミットを新作業ブランチの親にした。
- 標準素体比較元：[v03の編集原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/f037350fad0d687cdefddcbc3e91003799f75673/docs/experience-design/design-person/01-01/bust-cube-study/v03/models/F-attachment-candidate__measurement.bbmodel)。非バスト部位を保持して胸郭の横幅と左右バストだけを変更。
- 体格転用の数値診断：[BODY-R5 Lean](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/f037350fad0d687cdefddcbc3e91003799f75673/docs/experience-design/design-person/01-01/body-r5/models/F-lean-bust-small__measurement.bbmodel)／[BODY-R5 薄い胸郭](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/f037350fad0d687cdefddcbc3e91003799f75673/docs/experience-design/design-person/01-01/body-r5/models/F-thin-bust-small__measurement.bbmodel)。各ソースの胴を保持し、同一式の入力を数値的に適用した。元のバスト面構成を新ルールに継承せず、同じ6面の立方体へ置き換える検査。

全原本のSHA-256は[data/cases.json](data/cases.json)のsource_register、数値転用は[data/ranges.json](data/ranges.json)に保存。

## 出所の区別

入力の分離、左右1立方体、トップを面で表すこと、外端・脇・下・背面・中央の条件、失敗時もPDFを残すことは[今回のユーザー依頼](request.md)に基づく。

一辺2.80u、総胸郭幅0.40u縮小、回転後中心Y固定、重なり区間中点の支点、比較用数値の選定は、この版で明示して検証した設計判断。人体の統計値・実測の標準値として扱わない。

各数値と成立域は保存原本から再計算した幾何検査の結果。外観不合格の理由は同一条件で描画した無地図の目視判断。どちらも実在人物の身体評価ではなく、LifeRPの箱構成モデルの造形判定である。

v04に記録されている外部作例や実物資料のモデル・テクスチャを取り込んでいない。本版は新たな外部人体データの測定を主張せず、同じ原本・同じ座標で入力独立性と接続を調べる。
