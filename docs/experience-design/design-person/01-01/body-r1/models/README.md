# BODY-R1｜編集できる原本の索引

56ケース×測定・T・座位または仰臥の3姿勢＝168身体原本。別表示のUV診断10点を含め、合計178 `.bbmodel`。すべて同じBODY-R1版の[ケース台帳](../data/cases.json)・[寸法表](../data/measurements.json)に対応する。正式採用はレビュー待ち。

[設計書](../design.md) ／ [測定契約](../measurement-contract.md) ／ [比較PDF・44頁](../review.pdf) ／ [刊行・検版記録](../publication-audit.md) ／ [本版索引](../README.md)

## 開く順序と姿勢

まず男女の `standard__measurement` を開き、PDF1頁と照合する。3歳以上の測定姿勢は原本の腕を鉛直から10°外に保ったM10直立。T姿勢は構造確認用、座位は座高を測る静的治具。3歳未満の `measurement` は身体軸の寸法治具で、主表示は `supine`（仰臥）。各姿勢の局所箱寸法は共通だが、回転後の外寸・位置は異なる。

テクスチャは各原本に内蔵。顔は無地の8×8領域で、肌・表情・服の描画は含まない。左右はR＝+X・L＝−X、正面は−Z、1m＝16u。箱名・UUID・原点は編集後も引き継ぐ。既存原本を上書きせずに別の保存先で編集する。

## 56ケース・168身体原本

入力欄は非ゼロ値だけを記し、省略した7軸の入力は0。年齢と身長・体格の入力を混同しない。`lean`は筋肉−0.7＋肉付き−1、70歳代表は筋肉−0.35＋肉付き+0.15を選んだ例で、同年齢全員への強制値ではない。

| ケースID | 年齢 | 非ゼロ入力 | 測定 | T | 座位・仰臥 |
|---|---:|---|---|---|---|
| `M-standard` | 25 | `なし` | [開く](M-standard__measurement.bbmodel) | [開く](M-standard__T.bbmodel) | [座位](M-standard__seat.bbmodel) |
| `M-lean` | 25 | `muscle=-0.7, flesh=-1` | [開く](M-lean__measurement.bbmodel) | [開く](M-lean__T.bbmodel) | [座位](M-lean__seat.bbmodel) |
| `M-muscle-high` | 25 | `muscle=+1` | [開く](M-muscle-high__measurement.bbmodel) | [開く](M-muscle-high__T.bbmodel) | [座位](M-muscle-high__seat.bbmodel) |
| `M-flesh-high` | 25 | `flesh=+1` | [開く](M-flesh-high__measurement.bbmodel) | [開く](M-flesh-high__T.bbmodel) | [座位](M-flesh-high__seat.bbmodel) |
| `M-height-low` | 25 | `height=-1` | [開く](M-height-low__measurement.bbmodel) | [開く](M-height-low__T.bbmodel) | [座位](M-height-low__seat.bbmodel) |
| `M-height-high` | 25 | `height=+1` | [開く](M-height-high__measurement.bbmodel) | [開く](M-height-high__T.bbmodel) | [座位](M-height-high__seat.bbmodel) |
| `M-shoulder-low` | 25 | `shoulder=-1` | [開く](M-shoulder-low__measurement.bbmodel) | [開く](M-shoulder-low__T.bbmodel) | [座位](M-shoulder-low__seat.bbmodel) |
| `M-shoulder-high` | 25 | `shoulder=+1` | [開く](M-shoulder-high__measurement.bbmodel) | [開く](M-shoulder-high__T.bbmodel) | [座位](M-shoulder-high__seat.bbmodel) |
| `M-thorax-low` | 25 | `thorax=-1` | [開く](M-thorax-low__measurement.bbmodel) | [開く](M-thorax-low__T.bbmodel) | [座位](M-thorax-low__seat.bbmodel) |
| `M-thorax-high` | 25 | `thorax=+1` | [開く](M-thorax-high__measurement.bbmodel) | [開く](M-thorax-high__T.bbmodel) | [座位](M-thorax-high__seat.bbmodel) |
| `M-hip-low` | 25 | `hip=-1` | [開く](M-hip-low__measurement.bbmodel) | [開く](M-hip-low__T.bbmodel) | [座位](M-hip-low__seat.bbmodel) |
| `M-hip-high` | 25 | `hip=+1` | [開く](M-hip-high__measurement.bbmodel) | [開く](M-hip-high__T.bbmodel) | [座位](M-hip-high__seat.bbmodel) |
| `M-leg-low` | 25 | `leg_ratio=-1` | [開く](M-leg-low__measurement.bbmodel) | [開く](M-leg-low__T.bbmodel) | [座位](M-leg-low__seat.bbmodel) |
| `M-leg-high` | 25 | `leg_ratio=+1` | [開く](M-leg-high__measurement.bbmodel) | [開く](M-leg-high__T.bbmodel) | [座位](M-leg-high__seat.bbmodel) |
| `M-muscle-low` | 25 | `muscle=-1` | [開く](M-muscle-low__measurement.bbmodel) | [開く](M-muscle-low__T.bbmodel) | [座位](M-muscle-low__seat.bbmodel) |
| `M-flesh-low` | 25 | `flesh=-1` | [開く](M-flesh-low__measurement.bbmodel) | [開く](M-flesh-low__T.bbmodel) | [座位](M-flesh-low__seat.bbmodel) |
| `M-tall-lean` | 25 | `height=+1, muscle=-0.7, flesh=-1` | [開く](M-tall-lean__measurement.bbmodel) | [開く](M-tall-lean__T.bbmodel) | [座位](M-tall-lean__seat.bbmodel) |
| `M-short-strong` | 25 | `height=-1, shoulder=+1, hip=+1, muscle=+1, flesh=+0.25` | [開く](M-short-strong__measurement.bbmodel) | [開く](M-short-strong__T.bbmodel) | [座位](M-short-strong__seat.bbmodel) |
| `M-mixed-edge` | 25 | `thorax=-1, hip=-0.4, muscle=+0.75, flesh=+0.6` | [開く](M-mixed-edge__measurement.bbmodel) | [開く](M-mixed-edge__T.bbmodel) | [座位](M-mixed-edge__seat.bbmodel) |
| `M-age-0p5` | 0.5 | `なし` | [開く](M-age-0p5__measurement.bbmodel) | [開く](M-age-0p5__T.bbmodel) | [仰臥](M-age-0p5__supine.bbmodel) |
| `M-age-3` | 3 | `なし` | [開く](M-age-3__measurement.bbmodel) | [開く](M-age-3__T.bbmodel) | [座位](M-age-3__seat.bbmodel) |
| `M-age-6` | 6 | `なし` | [開く](M-age-6__measurement.bbmodel) | [開く](M-age-6__T.bbmodel) | [座位](M-age-6__seat.bbmodel) |
| `M-age-10` | 10 | `なし` | [開く](M-age-10__measurement.bbmodel) | [開く](M-age-10__T.bbmodel) | [座位](M-age-10__seat.bbmodel) |
| `M-age-13` | 13 | `なし` | [開く](M-age-13__measurement.bbmodel) | [開く](M-age-13__T.bbmodel) | [座位](M-age-13__seat.bbmodel) |
| `M-age-16` | 16 | `なし` | [開く](M-age-16__measurement.bbmodel) | [開く](M-age-16__T.bbmodel) | [座位](M-age-16__seat.bbmodel) |
| `M-age-70` | 70 | `muscle=-0.35, flesh=+0.15` | [開く](M-age-70__measurement.bbmodel) | [開く](M-age-70__T.bbmodel) | [座位](M-age-70__seat.bbmodel) |
| `M-age-10-low` | 10 | `height=-1` | [開く](M-age-10-low__measurement.bbmodel) | [開く](M-age-10-low__T.bbmodel) | [座位](M-age-10-low__seat.bbmodel) |
| `M-age-10-high` | 10 | `height=+1` | [開く](M-age-10-high__measurement.bbmodel) | [開く](M-age-10-high__T.bbmodel) | [座位](M-age-10-high__seat.bbmodel) |
| `F-standard` | 25 | `なし` | [開く](F-standard__measurement.bbmodel) | [開く](F-standard__T.bbmodel) | [座位](F-standard__seat.bbmodel) |
| `F-lean` | 25 | `muscle=-0.7, flesh=-1` | [開く](F-lean__measurement.bbmodel) | [開く](F-lean__T.bbmodel) | [座位](F-lean__seat.bbmodel) |
| `F-muscle-high` | 25 | `muscle=+1` | [開く](F-muscle-high__measurement.bbmodel) | [開く](F-muscle-high__T.bbmodel) | [座位](F-muscle-high__seat.bbmodel) |
| `F-flesh-high` | 25 | `flesh=+1` | [開く](F-flesh-high__measurement.bbmodel) | [開く](F-flesh-high__T.bbmodel) | [座位](F-flesh-high__seat.bbmodel) |
| `F-height-low` | 25 | `height=-1` | [開く](F-height-low__measurement.bbmodel) | [開く](F-height-low__T.bbmodel) | [座位](F-height-low__seat.bbmodel) |
| `F-height-high` | 25 | `height=+1` | [開く](F-height-high__measurement.bbmodel) | [開く](F-height-high__T.bbmodel) | [座位](F-height-high__seat.bbmodel) |
| `F-shoulder-low` | 25 | `shoulder=-1` | [開く](F-shoulder-low__measurement.bbmodel) | [開く](F-shoulder-low__T.bbmodel) | [座位](F-shoulder-low__seat.bbmodel) |
| `F-shoulder-high` | 25 | `shoulder=+1` | [開く](F-shoulder-high__measurement.bbmodel) | [開く](F-shoulder-high__T.bbmodel) | [座位](F-shoulder-high__seat.bbmodel) |
| `F-thorax-low` | 25 | `thorax=-1` | [開く](F-thorax-low__measurement.bbmodel) | [開く](F-thorax-low__T.bbmodel) | [座位](F-thorax-low__seat.bbmodel) |
| `F-thorax-high` | 25 | `thorax=+1` | [開く](F-thorax-high__measurement.bbmodel) | [開く](F-thorax-high__T.bbmodel) | [座位](F-thorax-high__seat.bbmodel) |
| `F-hip-low` | 25 | `hip=-1` | [開く](F-hip-low__measurement.bbmodel) | [開く](F-hip-low__T.bbmodel) | [座位](F-hip-low__seat.bbmodel) |
| `F-hip-high` | 25 | `hip=+1` | [開く](F-hip-high__measurement.bbmodel) | [開く](F-hip-high__T.bbmodel) | [座位](F-hip-high__seat.bbmodel) |
| `F-leg-low` | 25 | `leg_ratio=-1` | [開く](F-leg-low__measurement.bbmodel) | [開く](F-leg-low__T.bbmodel) | [座位](F-leg-low__seat.bbmodel) |
| `F-leg-high` | 25 | `leg_ratio=+1` | [開く](F-leg-high__measurement.bbmodel) | [開く](F-leg-high__T.bbmodel) | [座位](F-leg-high__seat.bbmodel) |
| `F-muscle-low` | 25 | `muscle=-1` | [開く](F-muscle-low__measurement.bbmodel) | [開く](F-muscle-low__T.bbmodel) | [座位](F-muscle-low__seat.bbmodel) |
| `F-flesh-low` | 25 | `flesh=-1` | [開く](F-flesh-low__measurement.bbmodel) | [開く](F-flesh-low__T.bbmodel) | [座位](F-flesh-low__seat.bbmodel) |
| `F-tall-lean` | 25 | `height=+1, muscle=-0.7, flesh=-1` | [開く](F-tall-lean__measurement.bbmodel) | [開く](F-tall-lean__T.bbmodel) | [座位](F-tall-lean__seat.bbmodel) |
| `F-short-strong` | 25 | `height=-1, shoulder=+1, hip=+1, muscle=+1, flesh=+0.25` | [開く](F-short-strong__measurement.bbmodel) | [開く](F-short-strong__T.bbmodel) | [座位](F-short-strong__seat.bbmodel) |
| `F-mixed-edge` | 25 | `thorax=-1, hip=-0.4, muscle=+0.75, flesh=+0.6` | [開く](F-mixed-edge__measurement.bbmodel) | [開く](F-mixed-edge__T.bbmodel) | [座位](F-mixed-edge__seat.bbmodel) |
| `F-age-0p5` | 0.5 | `なし` | [開く](F-age-0p5__measurement.bbmodel) | [開く](F-age-0p5__T.bbmodel) | [仰臥](F-age-0p5__supine.bbmodel) |
| `F-age-3` | 3 | `なし` | [開く](F-age-3__measurement.bbmodel) | [開く](F-age-3__T.bbmodel) | [座位](F-age-3__seat.bbmodel) |
| `F-age-6` | 6 | `なし` | [開く](F-age-6__measurement.bbmodel) | [開く](F-age-6__T.bbmodel) | [座位](F-age-6__seat.bbmodel) |
| `F-age-10` | 10 | `なし` | [開く](F-age-10__measurement.bbmodel) | [開く](F-age-10__T.bbmodel) | [座位](F-age-10__seat.bbmodel) |
| `F-age-13` | 13 | `なし` | [開く](F-age-13__measurement.bbmodel) | [開く](F-age-13__T.bbmodel) | [座位](F-age-13__seat.bbmodel) |
| `F-age-16` | 16 | `なし` | [開く](F-age-16__measurement.bbmodel) | [開く](F-age-16__T.bbmodel) | [座位](F-age-16__seat.bbmodel) |
| `F-age-70` | 70 | `muscle=-0.35, flesh=+0.15` | [開く](F-age-70__measurement.bbmodel) | [開く](F-age-70__T.bbmodel) | [座位](F-age-70__seat.bbmodel) |
| `F-age-10-low` | 10 | `height=-1` | [開く](F-age-10-low__measurement.bbmodel) | [開く](F-age-10-low__T.bbmodel) | [座位](F-age-10-low__seat.bbmodel) |
| `F-age-10-high` | 10 | `height=+1` | [開く](F-age-10-high__measurement.bbmodel) | [開く](F-age-10-high__T.bbmodel) | [座位](F-age-10-high__seat.bbmodel) |

## UV診断10原本

チェックと1px線は、5ケースのT姿勢の形状を維持した診断表示。身体ケース数に重複計上しない。PDF35・36頁を参照。

| ケースID | チェック | 1px線 |
|---|---|---|
| `M-standard` | [開く](M-standard__T_checker.bbmodel) | [開く](M-standard__T_lines.bbmodel) |
| `F-standard` | [開く](F-standard__T_checker.bbmodel) | [開く](F-standard__T_lines.bbmodel) |
| `M-tall-lean` | [開く](M-tall-lean__T_checker.bbmodel) | [開く](M-tall-lean__T_lines.bbmodel) |
| `F-short-strong` | [開く](F-short-strong__T_checker.bbmodel) | [開く](F-short-strong__T_lines.bbmodel) |
| `F-age-0p5` | [開く](F-age-0p5__T_checker.bbmodel) | [開く](F-age-0p5__T_lines.bbmodel) |

## 変更しない入力原本

入力固定版は `1475ccd6198ae43c02f816faca284fc6b1ed46e9`。[出典台帳](../data/source-register.json)にファイルのハッシュ・Git blob・バイト数を記録する。標準派生の形状は入力と一致し、BODY-R1のUV配置・名称は別の版として保存する。

| 原本 | 開き手T | 腕下ろし |
|---|---|---|
| B-M2 v16 | [原本](../../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_open_plain_v16.bbmodel) | [原本](../../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_relaxed_down_plain_v16.bbmodel) |
| B-F2 v17 | [原本](../../roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel) | [原本](../../roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_relaxed_down_plain_v17.bbmodel) |

任意入力1ケースを作成する場合は[設計書8節](../design.md#8-再現手順と採否の位置付け)の `create_case.py` を使う。入力範囲内でも複合条件・接合・衝突で棄却される場合がある。既存178ファイルの合格から、未検証の全入力へ合格を拡張しない。
