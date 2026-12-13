# LifeRP 01-01｜素体と体格差・修正候補

基準は [採否レビューの固定版 d69da24](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/d69da2460ffbbf2a24a863fe1c44708d3349365b/docs/experience-design/design-person/01-01/adoption-review-01-01/README.md)。合格済みの標準素体・寸法・UV・資料は作り直さず、要修正3項目だけ扱う。男性B-M2 v16、女性B-F2 v17、v09、小さめD134、過去PDFは未変更。新規候補は正式採用ではない。

[4頁PDF](review.pdf) ／ [判定](figures/p01.png?raw=1) ／ [低身長16・25歳](figures/p02.png?raw=1) ／ [低身長70・100歳](figures/p03.png?raw=1) ／ [追加12姿勢](figures/p04.png?raw=1)

## 年齢・身長

R2の年齢境界監査にある女性・身長入力−1の当初値から、各年齢を別々に再構成した。中立の体格と胸郭は維持。既存の2.20u例や16歳低身長Leanの修正とは区別する。

| 年齢 | 保持した前への出幅 | 候補の差分 | 比較元 → 編集候補 |
|---|---:|---|---|
| 16 | 0.581083u | 一辺 2.324896u・開き8°を保ち、面角と接合位置を変更 | [元](diagnostics/age-16-low-default.bbmodel) → [候補](models/age-16-low-candidate.bbmodel) |
| 25 | 0.868137u | 一辺 2.80→2.249380u、開き 8→14.653978°。面角・位置も変更 | [元](diagnostics/age-25-low-default.bbmodel) → [候補](models/age-25-low-candidate.bbmodel) |
| 70 | 0.868137u | 25歳と同じ設定が、その年齢の原本でも通る | [元](diagnostics/age-70-low-default.bbmodel) → [候補](models/age-70-low-candidate.bbmodel) |
| 100 | 0.868137u | 100歳で再計算し、同じ設定が通ることを別原本で確認 | [元](diagnostics/age-100-low-default.bbmodel) → [候補](models/age-100-low-candidate.bbmodel) |

4候補で付け根、下・脇・背面の露出、交差、整数UVを静的確認。元の4入力は不合格のまま保持する。25・70・100歳で元と同じ開きや一辺を保つ候補は今回の有限探索では得られなかった。出幅を保った別入力であり、固定入力の合格や全年齢の連続変形には外挿しない。図も正面の間隔が広がることを示す。履歴・全設定・判定は [age.json](age.json)。

## 体格差

- **標準の脇 A**：a=0.25uの [保存済み候補](../bust-common-rules-r3/models/comparison/standard-junction__measurement.bbmodel) を修正版に選定。前への出幅を維持しつつ脇の露出を0にした。標準は原本のままで、今回の参照先だけを分ける。[Aの図](../adoption-review-01-01/figures/p13.png?raw=1)
- **入力範囲**：[R3の成立表](../bust-common-rules-r3/data/feasibility-register.json)で、開き8°では幅の必要条件を満たせない INPUT-009／017／021〜023／037 は、元入力を不成立とする。INPUT-015は8°では探索未発見。数学的な不成立とは扱わない。出幅を保持した既存の別入力候補は、元の条件とは別の候補として維持する。元の開きと一辺に黙って上書きする自動補正は入れない。採用範囲は、保存済み・数値確認済みで外観も確認できる候補までとし、未列挙の入力は保証しない。[比較図](../adoption-review-01-01/figures/p15.png?raw=1)

## 姿勢・接続

- **薄い胸郭・大きめ B**：[a=0.22uの既存修正版](../bust-common-rules-r3/models/postures/pose-thin-large-position-alternative-braced.bbmodel)。胸郭や腕を縮めず、位置だけで対象の外部交差を消した。既存の6姿勢・Blockbench再読込記録を引き継ぐ。[Bの図](../adoption-review-01-01/figures/p14.png?raw=1)
- **標準女性の身構え**：腕外開き＋2°は当該姿勢だけに限定し、標準の脇修正を併用した [D112](../bust-common-rules-r3/models/derived/R3-D112--posture-F-standard-braced.bbmodel) を候補に選定。すべての体格や姿勢への共通補正にはしない。[腕＋2°の図](../adoption-review-01-01/figures/p18.png?raw=1)
- **追加12姿勢**：[台帳と原本へのパス](pose.json) ／ [全身比較図](figures/p04.png?raw=1)。既存の測定体から胸の2箱を胸郭基準で移し、骨格・腕・足の形状を保った。外部交差ゼロと整数UVを確認。接地と視線は保存元と同じ。物理重心、動作遷移中の接触、01-02は対象外。

## 残る確認

新規の候補16原本（年齢4＋姿勢12）は、Blockbenchの別名保存→再読込と外観の確認が残る。従来309件の往復ログを新規16件へ流用しない。比較用の旧4診断には合格を付けない。全候補を原本と置換したり、mainや01-02へ進めたりしない。

同じリポジトリを取得し Python の NumPy、SciPy、Pillow、PyMuPDF を使い、`python build.py age`、`python build.py pose`、`python report.py` で候補と図版を再現できる。PDFは図入りの全4頁を描画・目視確認。モデルの個別SHA-256は各台帳に記録。
