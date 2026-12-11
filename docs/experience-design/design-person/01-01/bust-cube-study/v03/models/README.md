# BUST-CONNECTION v03｜編集原本2体

成人女性・標準胸郭・測定直立の一対。両方とも胸以外の27要素を保持した全身29要素で、左右のバストは各1個の立方体。胸郭・胴はB-F2 v17の形状、出幅は0.64uで固定する。

| 原本 | 修正元・差分 | 判定の範囲 |
|---|---|---|
| [F-current__measurement.bbmodel](F-current__measurement.bbmodel) | v02の `F-pivot-preserved__measurement.bbmodel` とバイト一致。左右各2.40u、X回転-15°。 | 比較元。今回の断面検査で下端の微小な隙間を追加検出した。 |
| [F-attachment-candidate__measurement.bbmodel](F-attachment-candidate__measurement.bbmodel) | 左右胸2要素だけを変更。各3.10u、X回転+15°。支点は胸郭との重なり断面から決定。 | 標準胸郭での接続の幾何条件は成立。左右一続きの広い前面が残り、外観は未採用。 |

[2原本の一括ZIP](../editable-models.zip) ／ [寸法と支点](../design.md) ／ [入力と原本SHA-256](../data/design-input.json) ／ [独立数値検証](../data/independent-verification.json)

候補でも元のテクスチャ、アウトライナー、グループを保持している。箱の面を削る、メッシュ化する、追加部品で隙間を塞ぐ編集はしていない。両箱はX=0で接するが別要素のまま。

**保存JSONの読込・頂点計算・比較描画を確認した原本であり、Blockbench GUIでの手動インポートや編集成功は未検証。** 胸郭と胸の側面が同じ平面で重なる箇所も保存されている。PDFの描画では6立体の一時的な正確和集合を両体に適用しており、原本の重複面の表示問題を解決済みとは扱わない。

標準B-M2 v16・B-F2 v17、BODY-R5、v01・v02を上書きしない。サイズ差・離れ型・下がり型・別胸郭・動作姿勢の原本はこの版に追加していない。
