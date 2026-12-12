# v08｜編集可能な原本11点

7代表点＋複合2点＋追加不合格診断2点。すべて比較用で、正式採用なし。基準Dはv06とバイト一致。各ファイルは全身29要素のGeneric Model/freeで、左右のバスト2要素以外を保持する。

| 編集原本 | 比較点 | 静止幾何 | 外観 |
|---|---|---|---|
| [D-standard-v06.bbmodel](D-standard-v06.bbmodel) | 標準 / v06 D原本 | 成立 | 基準保持 |
| [D-small-fixed-anchor-fail.bbmodel](../rejected/D-small-fixed-anchor-fail.bbmodel) | 小ぶり / 基準点固定・不合格 | 不成立 | 接続不合格 |
| [D-small.bbmodel](D-small.bbmodel) | 小ぶり | 成立 | 比較条件に合格 |
| [D-lower-heavy.bbmodel](D-lower-heavy.bbmodel) | 下に重みがある | 成立 | 低めは成立・重みの外観不合格 |
| [D-lower-fuller-trial.bbmodel](../rejected/D-lower-fuller-trial.bbmodel) | 下に重み / 低く前へ残す比較 | 成立 | 外観不合格 |
| [D-large.bbmodel](D-large.bbmodel) | 大きめ | 成立 | 外観不合格 |
| [D-inner.bbmodel](D-inner.bbmodel) | 中央寄り / 接続不合格 | 不成立 | 接続・外観不合格 |
| [D-outer.bbmodel](D-outer.bbmodel) | 外寄り | 成立 | 比較条件に合格 |
| [D-higher-tip.bbmodel](D-higher-tip.bbmodel) | 先端が高め | 成立 | 外観不合格 |
| [D-large-outer.bbmodel](D-large-outer.bbmodel) | 大きめ＋外寄り / 不合格 | 不成立 | 角・接続・背面が不合格 |
| [D-small-low.bbmodel](D-small-low.bbmodel) | 小ぶり＋低め | 成立 | 比較条件に合格 |

## 編集手順

1. BlockbenchのGeneric Modelとして `.bbmodel` を開く。箱は `breast_R` と `breast_L`。Rはモデル+X側、Lは-X側。
2. 一辺は各軸の `to-from`。新規派生の `origin` はup/south共有辺の内側端A。保存角は右 `[-b,-a,0]`、左 `[-b,+a,0]`。
3. 基準 `D-standard-v06` は旧内部支点を残した保存原本そのもの。基準Aの世界座標と式は [設計書](../design.md) を使う。原本を直接上書きせず複製で編集する。
4. 入力は [plan.json](../data/plan.json)、全座標とSHA-256は [cases.json](../data/cases.json)、測定結果は [measurements.csv](../data/measurements.csv)。位置の自動補正や7種類の選択式リグは組み込んでいない。
5. 図と同じ表示はneck/chest/abdomen/pelvis/breast_R/breast_Lのみ。保存原本から残る部位を削除しない。無地図は別の共通材質で表示している。

6面・等辺・左右鏡像・27要素保持は保存データから照合した。GUIで開いて保存し直す往復、衣服・アニメーション・MOD実機は今回の検証に含まない。見た目の不合格ファイルも、失敗を再現するため残す。
