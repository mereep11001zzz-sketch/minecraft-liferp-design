# BODY-R3｜編集原本索引

版：P01-01-BODY-R3。72体格・216身体原本参照と36静止姿勢。標準B-M2 v16・B-F2 v17と過去版は保持。保存72体格を全件作り直さず、32ケース96原本だけ本版へ差分保存する。

## 体格72ケース

測定直立・T・座位（乳児は仰臥）は同じ体格の用途別原本。姿勢と体格を混同しない。実パス・SHA-256は [ケース台帳](../data/cases.json)、全箱の座標と寸法は [CSV](../data/box-dimensions.csv)。

| ID | 状態 | 原本 | 今回の扱い |
|---|---|---|---|
| M-standard | 成人標準 | [測定](../../body-r1/models/M-standard__measurement.bbmodel) ／ [T](../../body-r1/models/M-standard__T.bbmodel) ／ [座位](../../body-r1/models/M-standard__seat.bbmodel) | 保存原本を継承 |
| M-lean | 細身 | [測定](../models/M-lean__measurement.bbmodel) ／ [T](../models/M-lean__T.bbmodel) ／ [座位](../models/M-lean__seat.bbmodel) | R3差分更新 |
| M-muscle-high | 筋肉の張り | [測定](../models/M-muscle-high__measurement.bbmodel) ／ [T](../models/M-muscle-high__T.bbmodel) ／ [座位](../models/M-muscle-high__seat.bbmodel) | R3差分更新 |
| M-flesh-high | 体脂肪 | [測定](../models/M-flesh-high__measurement.bbmodel) ／ [T](../models/M-flesh-high__T.bbmodel) ／ [座位](../models/M-flesh-high__seat.bbmodel) | R3差分更新 |
| M-height-low | 低身長 | [測定](../../body-r1/models/M-height-low__measurement.bbmodel) ／ [T](../../body-r1/models/M-height-low__T.bbmodel) ／ [座位](../../body-r1/models/M-height-low__seat.bbmodel) | 保存原本を継承 |
| M-height-high | 高身長 | [測定](../../body-r1/models/M-height-high__measurement.bbmodel) ／ [T](../../body-r1/models/M-height-high__T.bbmodel) ／ [座位](../../body-r1/models/M-height-high__seat.bbmodel) | 保存原本を継承 |
| M-shoulder-low | 肩・胸郭幅 下限 | [測定](../../body-r1/models/M-shoulder-low__measurement.bbmodel) ／ [T](../../body-r1/models/M-shoulder-low__T.bbmodel) ／ [座位](../../body-r1/models/M-shoulder-low__seat.bbmodel) | 保存原本を継承 |
| M-shoulder-high | 肩・胸郭幅 上限 | [測定](../../body-r1/models/M-shoulder-high__measurement.bbmodel) ／ [T](../../body-r1/models/M-shoulder-high__T.bbmodel) ／ [座位](../../body-r1/models/M-shoulder-high__seat.bbmodel) | 保存原本を継承 |
| M-thorax-low | 胸郭奥行き 下限 | [測定](../../body-r1/models/M-thorax-low__measurement.bbmodel) ／ [T](../../body-r1/models/M-thorax-low__T.bbmodel) ／ [座位](../../body-r1/models/M-thorax-low__seat.bbmodel) | 保存原本を継承 |
| M-thorax-high | 胸郭奥行き 上限 | [測定](../../body-r1/models/M-thorax-high__measurement.bbmodel) ／ [T](../../body-r1/models/M-thorax-high__T.bbmodel) ／ [座位](../../body-r1/models/M-thorax-high__seat.bbmodel) | 保存原本を継承 |
| M-hip-low | 腰骨格幅 下限 | [測定](../../body-r2/models/M-hip-low__measurement.bbmodel) ／ [T](../../body-r2/models/M-hip-low__T.bbmodel) ／ [座位](../../body-r2/models/M-hip-low__seat.bbmodel) | 保存原本を継承 |
| M-hip-high | 腰骨格幅 上限 | [測定](../../body-r1/models/M-hip-high__measurement.bbmodel) ／ [T](../../body-r1/models/M-hip-high__T.bbmodel) ／ [座位](../../body-r1/models/M-hip-high__seat.bbmodel) | 保存原本を継承 |
| M-leg-low | 胴長側 | [測定](../../body-r1/models/M-leg-low__measurement.bbmodel) ／ [T](../../body-r1/models/M-leg-low__T.bbmodel) ／ [座位](../../body-r1/models/M-leg-low__seat.bbmodel) | 保存原本を継承 |
| M-leg-high | 脚長側 | [測定](../../body-r1/models/M-leg-high__measurement.bbmodel) ／ [T](../../body-r1/models/M-leg-high__T.bbmodel) ／ [座位](../../body-r1/models/M-leg-high__seat.bbmodel) | 保存原本を継承 |
| M-muscle-low | 筋肉量 下限 | [測定](../models/M-muscle-low__measurement.bbmodel) ／ [T](../models/M-muscle-low__T.bbmodel) ／ [座位](../models/M-muscle-low__seat.bbmodel) | R3差分更新 |
| M-flesh-low | 体脂肪 下限 | [測定](../models/M-flesh-low__measurement.bbmodel) ／ [T](../models/M-flesh-low__T.bbmodel) ／ [座位](../models/M-flesh-low__seat.bbmodel) | R3差分更新 |
| M-tall-lean | 高身長＋細身 | [測定](../models/M-tall-lean__measurement.bbmodel) ／ [T](../models/M-tall-lean__T.bbmodel) ／ [座位](../models/M-tall-lean__seat.bbmodel) | R3差分更新 |
| M-short-strong | 低身長＋がっしり | [測定](../models/M-short-strong__measurement.bbmodel) ／ [T](../models/M-short-strong__T.bbmodel) ／ [座位](../models/M-short-strong__seat.bbmodel) | R3差分更新 |
| M-mixed-edge | 骨格＋量感の境界 | [測定](../models/M-mixed-edge__measurement.bbmodel) ／ [T](../models/M-mixed-edge__T.bbmodel) ／ [座位](../models/M-mixed-edge__seat.bbmodel) | R3差分更新 |
| M-age-0p5 | 乳児 | [測定](../../body-r1/models/M-age-0p5__measurement.bbmodel) ／ [T](../../body-r1/models/M-age-0p5__T.bbmodel) ／ [仰臥](../../body-r1/models/M-age-0p5__supine.bbmodel) | 保存原本を継承 |
| M-age-3 | 歩行幼児 | [測定](../../body-r1/models/M-age-3__measurement.bbmodel) ／ [T](../../body-r1/models/M-age-3__T.bbmodel) ／ [座位](../../body-r1/models/M-age-3__seat.bbmodel) | 保存原本を継承 |
| M-age-6 | 学童入口 | [測定](../../body-r1/models/M-age-6__measurement.bbmodel) ／ [T](../../body-r1/models/M-age-6__T.bbmodel) ／ [座位](../../body-r1/models/M-age-6__seat.bbmodel) | 保存原本を継承 |
| M-age-10 | 小学生 | [測定](../../body-r1/models/M-age-10__measurement.bbmodel) ／ [T](../../body-r1/models/M-age-10__T.bbmodel) ／ [座位](../../body-r1/models/M-age-10__seat.bbmodel) | 保存原本を継承 |
| M-age-13 | 中学生・補間 | [測定](../../body-r1/models/M-age-13__measurement.bbmodel) ／ [T](../../body-r1/models/M-age-13__T.bbmodel) ／ [座位](../../body-r1/models/M-age-13__seat.bbmodel) | 保存原本を継承 |
| M-age-16 | 高校生 | [測定](../../body-r1/models/M-age-16__measurement.bbmodel) ／ [T](../../body-r1/models/M-age-16__T.bbmodel) ／ [座位](../../body-r1/models/M-age-16__seat.bbmodel) | 保存原本を継承 |
| M-age-70 | 高齢者 | [測定](../models/M-age-70__measurement.bbmodel) ／ [T](../models/M-age-70__T.bbmodel) ／ [座位](../models/M-age-70__seat.bbmodel) | R3差分更新 |
| M-age-10-low | 10歳・低身長端 | [測定](../../body-r1/models/M-age-10-low__measurement.bbmodel) ／ [T](../../body-r1/models/M-age-10-low__T.bbmodel) ／ [座位](../../body-r1/models/M-age-10-low__seat.bbmodel) | 保存原本を継承 |
| M-age-10-high | 10歳・高身長端 | [測定](../../body-r1/models/M-age-10-high__measurement.bbmodel) ／ [T](../../body-r1/models/M-age-10-high__T.bbmodel) ／ [座位](../../body-r1/models/M-age-10-high__seat.bbmodel) | 保存原本を継承 |
| F-standard | 成人標準 | [測定](../../body-r1/models/F-standard__measurement.bbmodel) ／ [T](../../body-r1/models/F-standard__T.bbmodel) ／ [座位](../../body-r1/models/F-standard__seat.bbmodel) | 保存原本を継承 |
| F-lean | 細身 | [測定](../models/F-lean__measurement.bbmodel) ／ [T](../models/F-lean__T.bbmodel) ／ [座位](../models/F-lean__seat.bbmodel) | R3差分更新 |
| F-muscle-high | 筋肉の張り | [測定](../models/F-muscle-high__measurement.bbmodel) ／ [T](../models/F-muscle-high__T.bbmodel) ／ [座位](../models/F-muscle-high__seat.bbmodel) | R3差分更新 |
| F-flesh-high | 体脂肪 | [測定](../models/F-flesh-high__measurement.bbmodel) ／ [T](../models/F-flesh-high__T.bbmodel) ／ [座位](../models/F-flesh-high__seat.bbmodel) | R3差分更新 |
| F-height-low | 低身長 | [測定](../../body-r1/models/F-height-low__measurement.bbmodel) ／ [T](../../body-r1/models/F-height-low__T.bbmodel) ／ [座位](../../body-r1/models/F-height-low__seat.bbmodel) | 保存原本を継承 |
| F-height-high | 高身長 | [測定](../../body-r1/models/F-height-high__measurement.bbmodel) ／ [T](../../body-r1/models/F-height-high__T.bbmodel) ／ [座位](../../body-r1/models/F-height-high__seat.bbmodel) | 保存原本を継承 |
| F-shoulder-low | 肩・胸郭幅 下限 | [測定](../../body-r1/models/F-shoulder-low__measurement.bbmodel) ／ [T](../../body-r1/models/F-shoulder-low__T.bbmodel) ／ [座位](../../body-r1/models/F-shoulder-low__seat.bbmodel) | 保存原本を継承 |
| F-shoulder-high | 肩・胸郭幅 上限 | [測定](../../body-r1/models/F-shoulder-high__measurement.bbmodel) ／ [T](../../body-r1/models/F-shoulder-high__T.bbmodel) ／ [座位](../../body-r1/models/F-shoulder-high__seat.bbmodel) | 保存原本を継承 |
| F-thorax-low | 胸郭奥行き 下限 | [測定](../../body-r2/models/F-thorax-low__measurement.bbmodel) ／ [T](../../body-r2/models/F-thorax-low__T.bbmodel) ／ [座位](../../body-r2/models/F-thorax-low__seat.bbmodel) | 保存原本を継承 |
| F-thorax-high | 胸郭奥行き 上限 | [測定](../../body-r1/models/F-thorax-high__measurement.bbmodel) ／ [T](../../body-r1/models/F-thorax-high__T.bbmodel) ／ [座位](../../body-r1/models/F-thorax-high__seat.bbmodel) | 保存原本を継承 |
| F-hip-low | 腰骨格幅 下限 | [測定](../../body-r2/models/F-hip-low__measurement.bbmodel) ／ [T](../../body-r2/models/F-hip-low__T.bbmodel) ／ [座位](../../body-r2/models/F-hip-low__seat.bbmodel) | 保存原本を継承 |
| F-hip-high | 腰骨格幅 上限 | [測定](../../body-r1/models/F-hip-high__measurement.bbmodel) ／ [T](../../body-r1/models/F-hip-high__T.bbmodel) ／ [座位](../../body-r1/models/F-hip-high__seat.bbmodel) | 保存原本を継承 |
| F-leg-low | 胴長側 | [測定](../../body-r1/models/F-leg-low__measurement.bbmodel) ／ [T](../../body-r1/models/F-leg-low__T.bbmodel) ／ [座位](../../body-r1/models/F-leg-low__seat.bbmodel) | 保存原本を継承 |
| F-leg-high | 脚長側 | [測定](../../body-r1/models/F-leg-high__measurement.bbmodel) ／ [T](../../body-r1/models/F-leg-high__T.bbmodel) ／ [座位](../../body-r1/models/F-leg-high__seat.bbmodel) | 保存原本を継承 |
| F-muscle-low | 筋肉量 下限 | [測定](../models/F-muscle-low__measurement.bbmodel) ／ [T](../models/F-muscle-low__T.bbmodel) ／ [座位](../models/F-muscle-low__seat.bbmodel) | R3差分更新 |
| F-flesh-low | 体脂肪 下限 | [測定](../models/F-flesh-low__measurement.bbmodel) ／ [T](../models/F-flesh-low__T.bbmodel) ／ [座位](../models/F-flesh-low__seat.bbmodel) | R3差分更新 |
| F-tall-lean | 高身長＋細身 | [測定](../models/F-tall-lean__measurement.bbmodel) ／ [T](../models/F-tall-lean__T.bbmodel) ／ [座位](../models/F-tall-lean__seat.bbmodel) | R3差分更新 |
| F-short-strong | 低身長＋がっしり | [測定](../models/F-short-strong__measurement.bbmodel) ／ [T](../models/F-short-strong__T.bbmodel) ／ [座位](../models/F-short-strong__seat.bbmodel) | R3差分更新 |
| F-mixed-edge | 骨格＋量感の境界 | [測定](../models/F-mixed-edge__measurement.bbmodel) ／ [T](../models/F-mixed-edge__T.bbmodel) ／ [座位](../models/F-mixed-edge__seat.bbmodel) | R3差分更新 |
| F-age-0p5 | 乳児 | [測定](../../body-r1/models/F-age-0p5__measurement.bbmodel) ／ [T](../../body-r1/models/F-age-0p5__T.bbmodel) ／ [仰臥](../../body-r1/models/F-age-0p5__supine.bbmodel) | 保存原本を継承 |
| F-age-3 | 歩行幼児 | [測定](../../body-r1/models/F-age-3__measurement.bbmodel) ／ [T](../../body-r1/models/F-age-3__T.bbmodel) ／ [座位](../../body-r1/models/F-age-3__seat.bbmodel) | 保存原本を継承 |
| F-age-6 | 学童入口 | [測定](../../body-r1/models/F-age-6__measurement.bbmodel) ／ [T](../../body-r1/models/F-age-6__T.bbmodel) ／ [座位](../../body-r1/models/F-age-6__seat.bbmodel) | 保存原本を継承 |
| F-age-10 | 小学生 | [測定](../../body-r1/models/F-age-10__measurement.bbmodel) ／ [T](../../body-r1/models/F-age-10__T.bbmodel) ／ [座位](../../body-r1/models/F-age-10__seat.bbmodel) | 保存原本を継承 |
| F-age-13 | 中学生・補間 | [測定](../../body-r1/models/F-age-13__measurement.bbmodel) ／ [T](../../body-r1/models/F-age-13__T.bbmodel) ／ [座位](../../body-r1/models/F-age-13__seat.bbmodel) | 保存原本を継承 |
| F-age-16 | 高校生 | [測定](../../body-r1/models/F-age-16__measurement.bbmodel) ／ [T](../../body-r1/models/F-age-16__T.bbmodel) ／ [座位](../../body-r1/models/F-age-16__seat.bbmodel) | 保存原本を継承 |
| F-age-70 | 高齢者 | [測定](../models/F-age-70__measurement.bbmodel) ／ [T](../models/F-age-70__T.bbmodel) ／ [座位](../models/F-age-70__seat.bbmodel) | R3差分更新 |
| F-age-10-low | 10歳・低身長端 | [測定](../../body-r1/models/F-age-10-low__measurement.bbmodel) ／ [T](../../body-r1/models/F-age-10-low__T.bbmodel) ／ [座位](../../body-r1/models/F-age-10-low__seat.bbmodel) | 保存原本を継承 |
| F-age-10-high | 10歳・高身長端 | [測定](../../body-r1/models/F-age-10-high__measurement.bbmodel) ／ [T](../../body-r1/models/F-age-10-high__T.bbmodel) ／ [座位](../../body-r1/models/F-age-10-high__seat.bbmodel) | 保存原本を継承 |
| M-mass-ll | 筋肉が少なく、体脂肪が少ない | [測定](../models/M-mass-ll__measurement.bbmodel) ／ [T](../models/M-mass-ll__T.bbmodel) ／ [座位](../models/M-mass-ll__seat.bbmodel) | R3差分更新 |
| M-mass-hl | 筋肉が多く、体脂肪が少ない | [測定](../models/M-mass-hl__measurement.bbmodel) ／ [T](../models/M-mass-hl__T.bbmodel) ／ [座位](../models/M-mass-hl__seat.bbmodel) | R3差分更新 |
| M-mass-lh | 筋肉が少なく、体脂肪が多い | [測定](../models/M-mass-lh__measurement.bbmodel) ／ [T](../models/M-mass-lh__T.bbmodel) ／ [座位](../models/M-mass-lh__seat.bbmodel) | R3差分更新 |
| M-mass-hh | 筋肉が多く、体脂肪が多い | [測定](../models/M-mass-hh__measurement.bbmodel) ／ [T](../models/M-mass-hh__T.bbmodel) ／ [座位](../models/M-mass-hh__seat.bbmodel) | R3差分更新 |
| M-lean-narrow | 低筋量・低体脂肪で腰骨格が狭い | [測定](../models/M-lean-narrow__measurement.bbmodel) ／ [T](../models/M-lean-narrow__T.bbmodel) ／ [座位](../models/M-lean-narrow__seat.bbmodel) | R3差分更新 |
| F-mass-ll | 筋肉が少なく、体脂肪が少ない | [測定](../models/F-mass-ll__measurement.bbmodel) ／ [T](../models/F-mass-ll__T.bbmodel) ／ [座位](../models/F-mass-ll__seat.bbmodel) | R3差分更新 |
| F-mass-hl | 筋肉が多く、体脂肪が少ない | [測定](../models/F-mass-hl__measurement.bbmodel) ／ [T](../models/F-mass-hl__T.bbmodel) ／ [座位](../models/F-mass-hl__seat.bbmodel) | R3差分更新 |
| F-mass-lh | 筋肉が少なく、体脂肪が多い | [測定](../models/F-mass-lh__measurement.bbmodel) ／ [T](../models/F-mass-lh__T.bbmodel) ／ [座位](../models/F-mass-lh__seat.bbmodel) | R3差分更新 |
| F-mass-hh | 筋肉が多く、体脂肪が多い | [測定](../models/F-mass-hh__measurement.bbmodel) ／ [T](../models/F-mass-hh__T.bbmodel) ／ [座位](../models/F-mass-hh__seat.bbmodel) | R3差分更新 |
| F-lean-narrow | 低筋量・低体脂肪で腰骨格が狭い | [測定](../models/F-lean-narrow__measurement.bbmodel) ／ [T](../models/F-lean-narrow__T.bbmodel) ／ [座位](../models/F-lean-narrow__seat.bbmodel) | R3差分更新 |
| F-bust-small | 標準胸郭・バスト小さめ | [測定](../models/F-bust-small__measurement.bbmodel) ／ [T](../models/F-bust-small__T.bbmodel) ／ [座位](../models/F-bust-small__seat.bbmodel) | R3差分更新 |
| F-bust-large | 標準胸郭・バスト大きめ | [測定](../../body-r2/models/F-bust-large__measurement.bbmodel) ／ [T](../../body-r2/models/F-bust-large__T.bbmodel) ／ [座位](../../body-r2/models/F-bust-large__seat.bbmodel) | 保存原本を継承 |
| F-thin-bust-small | 薄い胸郭・バスト小さめ | [測定](../models/F-thin-bust-small__measurement.bbmodel) ／ [T](../models/F-thin-bust-small__T.bbmodel) ／ [座位](../models/F-thin-bust-small__seat.bbmodel) | R3差分更新 |
| F-thin-bust-large | 薄い胸郭・バスト大きめ | [測定](../../body-r2/models/F-thin-bust-large__measurement.bbmodel) ／ [T](../../body-r2/models/F-thin-bust-large__T.bbmodel) ／ [座位](../../body-r2/models/F-thin-bust-large__seat.bbmodel) | 保存原本を継承 |
| F-lean-bust-small | 細身・薄い胸郭・バスト小さめ | [測定](../models/F-lean-bust-small__measurement.bbmodel) ／ [T](../models/F-lean-bust-small__T.bbmodel) ／ [座位](../models/F-lean-bust-small__seat.bbmodel) | R3差分更新 |
| F-lean-bust-large | 細身・薄い胸郭・バスト大きめ | [測定](../models/F-lean-bust-large__measurement.bbmodel) ／ [T](../models/F-lean-bust-large__T.bbmodel) ／ [座位](../models/F-lean-bust-large__seat.bbmodel) | R3差分更新 |

## 静止姿勢36原本

箱寸法とバストを変えず、全て水平な正面視線。測定直立・Tとは別の見本。足裏と支持脚の注記は静止図の見え方で、物理重心や動作の検証ではない。

| 性別・体格 | 姿勢 | 編集原本 |
|---|---|---|
| 男性・標準 | 自然立ち | [posture-M-standard-natural](../models/posture-M-standard-natural.bbmodel) |
| 男性・標準 | 背筋を伸ばす | [posture-M-standard-upright](../models/posture-M-standard-upright.bbmodel) |
| 男性・標準 | 少し前かがみ | [posture-M-standard-forward](../models/posture-M-standard-forward.bbmodel) |
| 男性・標準 | 胸を張って威圧感のある立ち方 | [posture-M-standard-imposing](../models/posture-M-standard-imposing.bbmodel) |
| 男性・標準 | 片足に重さを預ける | [posture-M-standard-weight_shift](../models/posture-M-standard-weight_shift.bbmodel) |
| 男性・標準 | 身構える | [posture-M-standard-braced](../models/posture-M-standard-braced.bbmodel) |
| 男性・細身 | 自然立ち | [posture-M-lean-natural](../models/posture-M-lean-natural.bbmodel) |
| 男性・細身 | 背筋を伸ばす | [posture-M-lean-upright](../models/posture-M-lean-upright.bbmodel) |
| 男性・細身 | 少し前かがみ | [posture-M-lean-forward](../models/posture-M-lean-forward.bbmodel) |
| 男性・細身 | 胸を張って威圧感のある立ち方 | [posture-M-lean-imposing](../models/posture-M-lean-imposing.bbmodel) |
| 男性・細身 | 片足に重さを預ける | [posture-M-lean-weight_shift](../models/posture-M-lean-weight_shift.bbmodel) |
| 男性・細身 | 身構える | [posture-M-lean-braced](../models/posture-M-lean-braced.bbmodel) |
| 男性・体脂肪多め | 自然立ち | [posture-M-flesh-high-natural](../models/posture-M-flesh-high-natural.bbmodel) |
| 男性・体脂肪多め | 背筋を伸ばす | [posture-M-flesh-high-upright](../models/posture-M-flesh-high-upright.bbmodel) |
| 男性・体脂肪多め | 少し前かがみ | [posture-M-flesh-high-forward](../models/posture-M-flesh-high-forward.bbmodel) |
| 男性・体脂肪多め | 胸を張って威圧感のある立ち方 | [posture-M-flesh-high-imposing](../models/posture-M-flesh-high-imposing.bbmodel) |
| 男性・体脂肪多め | 片足に重さを預ける | [posture-M-flesh-high-weight_shift](../models/posture-M-flesh-high-weight_shift.bbmodel) |
| 男性・体脂肪多め | 身構える | [posture-M-flesh-high-braced](../models/posture-M-flesh-high-braced.bbmodel) |
| 女性・標準 | 自然立ち | [posture-F-standard-natural](../models/posture-F-standard-natural.bbmodel) |
| 女性・標準 | 背筋を伸ばす | [posture-F-standard-upright](../models/posture-F-standard-upright.bbmodel) |
| 女性・標準 | 少し前かがみ | [posture-F-standard-forward](../models/posture-F-standard-forward.bbmodel) |
| 女性・標準 | 胸を張って威圧感のある立ち方 | [posture-F-standard-imposing](../models/posture-F-standard-imposing.bbmodel) |
| 女性・標準 | 片足に重さを預ける | [posture-F-standard-weight_shift](../models/posture-F-standard-weight_shift.bbmodel) |
| 女性・標準 | 身構える | [posture-F-standard-braced](../models/posture-F-standard-braced.bbmodel) |
| 女性・細身 | 自然立ち | [posture-F-lean-natural](../models/posture-F-lean-natural.bbmodel) |
| 女性・細身 | 背筋を伸ばす | [posture-F-lean-upright](../models/posture-F-lean-upright.bbmodel) |
| 女性・細身 | 少し前かがみ | [posture-F-lean-forward](../models/posture-F-lean-forward.bbmodel) |
| 女性・細身 | 胸を張って威圧感のある立ち方 | [posture-F-lean-imposing](../models/posture-F-lean-imposing.bbmodel) |
| 女性・細身 | 片足に重さを預ける | [posture-F-lean-weight_shift](../models/posture-F-lean-weight_shift.bbmodel) |
| 女性・細身 | 身構える | [posture-F-lean-braced](../models/posture-F-lean-braced.bbmodel) |
| 女性・体脂肪多め | 自然立ち | [posture-F-flesh-high-natural](../models/posture-F-flesh-high-natural.bbmodel) |
| 女性・体脂肪多め | 背筋を伸ばす | [posture-F-flesh-high-upright](../models/posture-F-flesh-high-upright.bbmodel) |
| 女性・体脂肪多め | 少し前かがみ | [posture-F-flesh-high-forward](../models/posture-F-flesh-high-forward.bbmodel) |
| 女性・体脂肪多め | 胸を張って威圧感のある立ち方 | [posture-F-flesh-high-imposing](../models/posture-F-flesh-high-imposing.bbmodel) |
| 女性・体脂肪多め | 片足に重さを預ける | [posture-F-flesh-high-weight_shift](../models/posture-F-flesh-high-weight_shift.bbmodel) |
| 女性・体脂肪多め | 身構える | [posture-F-flesh-high-braced](../models/posture-F-flesh-high-braced.bbmodel) |

## 更新形状のUV診断

診断表示も無地原本と同じ現行形状。顔8×8を保持。
- [F-short-strong__T_checker.bbmodel](F-short-strong__T_checker.bbmodel)
- [M-tall-lean__T_checker.bbmodel](M-tall-lean__T_checker.bbmodel)
- [F-short-strong__T_lines.bbmodel](F-short-strong__T_lines.bbmodel)
- [M-tall-lean__T_lines.bbmodel](M-tall-lean__T_lines.bbmodel)

[BODY-R3索引](../README.md) ／ [測定契約](../measurement-contract.md) ／ [刊行記録](../publication-audit.md)
