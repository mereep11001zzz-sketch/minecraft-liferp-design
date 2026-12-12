# v09｜基準Dの修正原本1体

| 原本 | 役割 | 今回の判定 |
|---|---|---|
| [D-standard-lower-edge-fix.bbmodel](D-standard-lower-edge-fix.bbmodel) | 新規の修正1体。S2.80u、a8°、b71°、外0.02u・前0.08u | 上下辺・下面・付け根・背面と静止外観の比較条件を通過 |
| [D-standard-v08.bbmodel](../references/D-standard-v08.bbmodel) | 修正前の無変更複製。v08基準D＝v06 D-standard | 新しい下側露出条件では不合格。比較履歴として保持 |

## 編集

Generic Model/freeの `.bbmodel`。全身29要素を含む。新規原本の左右バストは `breast_R`（+X側）と `breast_L`（−X側）の2立方体だけ。残る27要素・階層・テクスチャは変更していない。

新規原本のoriginは上側up/south辺の内側A。右A=(0.282561544299,21.78,−1.565417550264)u、左はX反転。右回転[-71,−8,0]°、左[-71,+8,0]°。一辺は各軸to−from=2.80u。角だけを動かす変形、追加箱、メッシュ、伸縮はない。

比較元の支点表現は旧原本のまま保持しているため、保存originの値だけを直接比較しない。世界座標のAと配置式は [設計書](../design.md)。入力値は [plan.json](../data/plan.json)、モデルハッシュと配置は [cases.json](../data/cases.json)。

保存構造と静止形状を検査済み。Blockbench GUIで開いて保存し直す往復は未実施。専用スライダーや自動補正は組み込んでいない。正式採用・他サイズの合格は含まない。
