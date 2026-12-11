# BODY-R4｜Blockbench編集原本索引

版：P01-01-BODY-R4。設計比較用。正式採用はレビュー待ち。

現在の72体格は小さめ3ケースだけを更新し、69ケースは保存原本を参照する。追加56比較は別台帳。身体原本は各ケースの測定直立・T・座位（乳児は仰臥）。新しく書き出した身体原本は168点で、既存72体格を一括生成していない。

[設計](../design.md) ／ [入力規則](../composition-design.md) ／ [寸法表](../data/measurements.csv) ／ [全箱](../data/box-dimensions.csv) ／ [比較PDF](../review.pdf)

## 現行72体格

| ケース | 状態 | 入力 | 原本 |
|---|---|---|---|
| M-standard | 成人標準 | `{}` | [measurement](../../body-r1/models/M-standard__measurement.bbmodel) / [T](../../body-r1/models/M-standard__T.bbmodel) / [seat](../../body-r1/models/M-standard__seat.bbmodel) |
| M-lean | 細身 | `{"muscle":-0.7,"flesh":-1}` | [measurement](../../body-r3/models/M-lean__measurement.bbmodel) / [T](../../body-r3/models/M-lean__T.bbmodel) / [seat](../../body-r3/models/M-lean__seat.bbmodel) |
| M-muscle-high | 筋肉の張り | `{"muscle":1}` | [measurement](../../body-r3/models/M-muscle-high__measurement.bbmodel) / [T](../../body-r3/models/M-muscle-high__T.bbmodel) / [seat](../../body-r3/models/M-muscle-high__seat.bbmodel) |
| M-flesh-high | 肉付き | `{"flesh":1}` | [measurement](../../body-r3/models/M-flesh-high__measurement.bbmodel) / [T](../../body-r3/models/M-flesh-high__T.bbmodel) / [seat](../../body-r3/models/M-flesh-high__seat.bbmodel) |
| M-height-low | 低身長 | `{"height":-1}` | [measurement](../../body-r1/models/M-height-low__measurement.bbmodel) / [T](../../body-r1/models/M-height-low__T.bbmodel) / [seat](../../body-r1/models/M-height-low__seat.bbmodel) |
| M-height-high | 高身長 | `{"height":1}` | [measurement](../../body-r1/models/M-height-high__measurement.bbmodel) / [T](../../body-r1/models/M-height-high__T.bbmodel) / [seat](../../body-r1/models/M-height-high__seat.bbmodel) |
| M-shoulder-low | 肩・胸郭幅 下限 | `{"shoulder":-1}` | [measurement](../../body-r1/models/M-shoulder-low__measurement.bbmodel) / [T](../../body-r1/models/M-shoulder-low__T.bbmodel) / [seat](../../body-r1/models/M-shoulder-low__seat.bbmodel) |
| M-shoulder-high | 肩・胸郭幅 上限 | `{"shoulder":1}` | [measurement](../../body-r1/models/M-shoulder-high__measurement.bbmodel) / [T](../../body-r1/models/M-shoulder-high__T.bbmodel) / [seat](../../body-r1/models/M-shoulder-high__seat.bbmodel) |
| M-thorax-low | 胸郭奥行き 下限 | `{"thorax":-1}` | [measurement](../../body-r1/models/M-thorax-low__measurement.bbmodel) / [T](../../body-r1/models/M-thorax-low__T.bbmodel) / [seat](../../body-r1/models/M-thorax-low__seat.bbmodel) |
| M-thorax-high | 胸郭奥行き 上限 | `{"thorax":1}` | [measurement](../../body-r1/models/M-thorax-high__measurement.bbmodel) / [T](../../body-r1/models/M-thorax-high__T.bbmodel) / [seat](../../body-r1/models/M-thorax-high__seat.bbmodel) |
| M-hip-low | 腰骨格幅 下限 | `{"hip":-1}` | [measurement](../../body-r2/models/M-hip-low__measurement.bbmodel) / [T](../../body-r2/models/M-hip-low__T.bbmodel) / [seat](../../body-r2/models/M-hip-low__seat.bbmodel) |
| M-hip-high | 腰骨格幅 上限 | `{"hip":1}` | [measurement](../../body-r1/models/M-hip-high__measurement.bbmodel) / [T](../../body-r1/models/M-hip-high__T.bbmodel) / [seat](../../body-r1/models/M-hip-high__seat.bbmodel) |
| M-leg-low | 胴長側 | `{"leg_ratio":-1}` | [measurement](../../body-r1/models/M-leg-low__measurement.bbmodel) / [T](../../body-r1/models/M-leg-low__T.bbmodel) / [seat](../../body-r1/models/M-leg-low__seat.bbmodel) |
| M-leg-high | 脚長側 | `{"leg_ratio":1}` | [measurement](../../body-r1/models/M-leg-high__measurement.bbmodel) / [T](../../body-r1/models/M-leg-high__T.bbmodel) / [seat](../../body-r1/models/M-leg-high__seat.bbmodel) |
| M-muscle-low | 筋肉量 下限 | `{"muscle":-1}` | [measurement](../../body-r3/models/M-muscle-low__measurement.bbmodel) / [T](../../body-r3/models/M-muscle-low__T.bbmodel) / [seat](../../body-r3/models/M-muscle-low__seat.bbmodel) |
| M-flesh-low | 肉付き 下限 | `{"flesh":-1}` | [measurement](../../body-r3/models/M-flesh-low__measurement.bbmodel) / [T](../../body-r3/models/M-flesh-low__T.bbmodel) / [seat](../../body-r3/models/M-flesh-low__seat.bbmodel) |
| M-tall-lean | 高身長＋細身 | `{"height":1,"muscle":-0.7,"flesh":-1}` | [measurement](../../body-r3/models/M-tall-lean__measurement.bbmodel) / [T](../../body-r3/models/M-tall-lean__T.bbmodel) / [seat](../../body-r3/models/M-tall-lean__seat.bbmodel) |
| M-short-strong | 低身長＋がっしり | `{"height":-1,"shoulder":1,"hip":1,"muscle":1,"flesh":0.25}` | [measurement](../../body-r3/models/M-short-strong__measurement.bbmodel) / [T](../../body-r3/models/M-short-strong__T.bbmodel) / [seat](../../body-r3/models/M-short-strong__seat.bbmodel) |
| M-mixed-edge | 骨格＋量感の境界 | `{"thorax":-1,"hip":-0.4,"muscle":0.75,"flesh":0.6}` | [measurement](../../body-r3/models/M-mixed-edge__measurement.bbmodel) / [T](../../body-r3/models/M-mixed-edge__T.bbmodel) / [seat](../../body-r3/models/M-mixed-edge__seat.bbmodel) |
| M-age-0p5 | 乳児 | `{}` | [measurement](../../body-r1/models/M-age-0p5__measurement.bbmodel) / [T](../../body-r1/models/M-age-0p5__T.bbmodel) / [supine](../../body-r1/models/M-age-0p5__supine.bbmodel) |
| M-age-3 | 歩行幼児 | `{}` | [measurement](../../body-r1/models/M-age-3__measurement.bbmodel) / [T](../../body-r1/models/M-age-3__T.bbmodel) / [seat](../../body-r1/models/M-age-3__seat.bbmodel) |
| M-age-6 | 学童入口 | `{}` | [measurement](../../body-r1/models/M-age-6__measurement.bbmodel) / [T](../../body-r1/models/M-age-6__T.bbmodel) / [seat](../../body-r1/models/M-age-6__seat.bbmodel) |
| M-age-10 | 小学生 | `{}` | [measurement](../../body-r1/models/M-age-10__measurement.bbmodel) / [T](../../body-r1/models/M-age-10__T.bbmodel) / [seat](../../body-r1/models/M-age-10__seat.bbmodel) |
| M-age-13 | 中学生・補間 | `{}` | [measurement](../../body-r1/models/M-age-13__measurement.bbmodel) / [T](../../body-r1/models/M-age-13__T.bbmodel) / [seat](../../body-r1/models/M-age-13__seat.bbmodel) |
| M-age-16 | 高校生 | `{}` | [measurement](../../body-r1/models/M-age-16__measurement.bbmodel) / [T](../../body-r1/models/M-age-16__T.bbmodel) / [seat](../../body-r1/models/M-age-16__seat.bbmodel) |
| M-age-70 | 高齢者 | `{"muscle":-0.35,"flesh":0.15}` | [measurement](../../body-r3/models/M-age-70__measurement.bbmodel) / [T](../../body-r3/models/M-age-70__T.bbmodel) / [seat](../../body-r3/models/M-age-70__seat.bbmodel) |
| M-age-10-low | 10歳・低身長端 | `{"height":-1}` | [measurement](../../body-r1/models/M-age-10-low__measurement.bbmodel) / [T](../../body-r1/models/M-age-10-low__T.bbmodel) / [seat](../../body-r1/models/M-age-10-low__seat.bbmodel) |
| M-age-10-high | 10歳・高身長端 | `{"height":1}` | [measurement](../../body-r1/models/M-age-10-high__measurement.bbmodel) / [T](../../body-r1/models/M-age-10-high__T.bbmodel) / [seat](../../body-r1/models/M-age-10-high__seat.bbmodel) |
| F-standard | 成人標準 | `{}` | [measurement](../../body-r1/models/F-standard__measurement.bbmodel) / [T](../../body-r1/models/F-standard__T.bbmodel) / [seat](../../body-r1/models/F-standard__seat.bbmodel) |
| F-lean | 細身 | `{"muscle":-0.7,"flesh":-1}` | [measurement](../../body-r3/models/F-lean__measurement.bbmodel) / [T](../../body-r3/models/F-lean__T.bbmodel) / [seat](../../body-r3/models/F-lean__seat.bbmodel) |
| F-muscle-high | 筋肉の張り | `{"muscle":1}` | [measurement](../../body-r3/models/F-muscle-high__measurement.bbmodel) / [T](../../body-r3/models/F-muscle-high__T.bbmodel) / [seat](../../body-r3/models/F-muscle-high__seat.bbmodel) |
| F-flesh-high | 肉付き | `{"flesh":1}` | [measurement](../../body-r3/models/F-flesh-high__measurement.bbmodel) / [T](../../body-r3/models/F-flesh-high__T.bbmodel) / [seat](../../body-r3/models/F-flesh-high__seat.bbmodel) |
| F-height-low | 低身長 | `{"height":-1}` | [measurement](../../body-r1/models/F-height-low__measurement.bbmodel) / [T](../../body-r1/models/F-height-low__T.bbmodel) / [seat](../../body-r1/models/F-height-low__seat.bbmodel) |
| F-height-high | 高身長 | `{"height":1}` | [measurement](../../body-r1/models/F-height-high__measurement.bbmodel) / [T](../../body-r1/models/F-height-high__T.bbmodel) / [seat](../../body-r1/models/F-height-high__seat.bbmodel) |
| F-shoulder-low | 肩・胸郭幅 下限 | `{"shoulder":-1}` | [measurement](../../body-r1/models/F-shoulder-low__measurement.bbmodel) / [T](../../body-r1/models/F-shoulder-low__T.bbmodel) / [seat](../../body-r1/models/F-shoulder-low__seat.bbmodel) |
| F-shoulder-high | 肩・胸郭幅 上限 | `{"shoulder":1}` | [measurement](../../body-r1/models/F-shoulder-high__measurement.bbmodel) / [T](../../body-r1/models/F-shoulder-high__T.bbmodel) / [seat](../../body-r1/models/F-shoulder-high__seat.bbmodel) |
| F-thorax-low | 胸郭奥行き 下限 | `{"thorax":-1}` | [measurement](../../body-r2/models/F-thorax-low__measurement.bbmodel) / [T](../../body-r2/models/F-thorax-low__T.bbmodel) / [seat](../../body-r2/models/F-thorax-low__seat.bbmodel) |
| F-thorax-high | 胸郭奥行き 上限 | `{"thorax":1}` | [measurement](../../body-r1/models/F-thorax-high__measurement.bbmodel) / [T](../../body-r1/models/F-thorax-high__T.bbmodel) / [seat](../../body-r1/models/F-thorax-high__seat.bbmodel) |
| F-hip-low | 腰骨格幅 下限 | `{"hip":-1}` | [measurement](../../body-r2/models/F-hip-low__measurement.bbmodel) / [T](../../body-r2/models/F-hip-low__T.bbmodel) / [seat](../../body-r2/models/F-hip-low__seat.bbmodel) |
| F-hip-high | 腰骨格幅 上限 | `{"hip":1}` | [measurement](../../body-r1/models/F-hip-high__measurement.bbmodel) / [T](../../body-r1/models/F-hip-high__T.bbmodel) / [seat](../../body-r1/models/F-hip-high__seat.bbmodel) |
| F-leg-low | 胴長側 | `{"leg_ratio":-1}` | [measurement](../../body-r1/models/F-leg-low__measurement.bbmodel) / [T](../../body-r1/models/F-leg-low__T.bbmodel) / [seat](../../body-r1/models/F-leg-low__seat.bbmodel) |
| F-leg-high | 脚長側 | `{"leg_ratio":1}` | [measurement](../../body-r1/models/F-leg-high__measurement.bbmodel) / [T](../../body-r1/models/F-leg-high__T.bbmodel) / [seat](../../body-r1/models/F-leg-high__seat.bbmodel) |
| F-muscle-low | 筋肉量 下限 | `{"muscle":-1}` | [measurement](../../body-r3/models/F-muscle-low__measurement.bbmodel) / [T](../../body-r3/models/F-muscle-low__T.bbmodel) / [seat](../../body-r3/models/F-muscle-low__seat.bbmodel) |
| F-flesh-low | 肉付き 下限 | `{"flesh":-1}` | [measurement](../../body-r3/models/F-flesh-low__measurement.bbmodel) / [T](../../body-r3/models/F-flesh-low__T.bbmodel) / [seat](../../body-r3/models/F-flesh-low__seat.bbmodel) |
| F-tall-lean | 高身長＋細身 | `{"height":1,"muscle":-0.7,"flesh":-1}` | [measurement](../../body-r3/models/F-tall-lean__measurement.bbmodel) / [T](../../body-r3/models/F-tall-lean__T.bbmodel) / [seat](../../body-r3/models/F-tall-lean__seat.bbmodel) |
| F-short-strong | 低身長＋がっしり | `{"height":-1,"shoulder":1,"hip":1,"muscle":1,"flesh":0.25}` | [measurement](../../body-r3/models/F-short-strong__measurement.bbmodel) / [T](../../body-r3/models/F-short-strong__T.bbmodel) / [seat](../../body-r3/models/F-short-strong__seat.bbmodel) |
| F-mixed-edge | 骨格＋量感の境界 | `{"thorax":-1,"hip":-0.4,"muscle":0.75,"flesh":0.6}` | [measurement](../../body-r3/models/F-mixed-edge__measurement.bbmodel) / [T](../../body-r3/models/F-mixed-edge__T.bbmodel) / [seat](../../body-r3/models/F-mixed-edge__seat.bbmodel) |
| F-age-0p5 | 乳児 | `{}` | [measurement](../../body-r1/models/F-age-0p5__measurement.bbmodel) / [T](../../body-r1/models/F-age-0p5__T.bbmodel) / [supine](../../body-r1/models/F-age-0p5__supine.bbmodel) |
| F-age-3 | 歩行幼児 | `{}` | [measurement](../../body-r1/models/F-age-3__measurement.bbmodel) / [T](../../body-r1/models/F-age-3__T.bbmodel) / [seat](../../body-r1/models/F-age-3__seat.bbmodel) |
| F-age-6 | 学童入口 | `{}` | [measurement](../../body-r1/models/F-age-6__measurement.bbmodel) / [T](../../body-r1/models/F-age-6__T.bbmodel) / [seat](../../body-r1/models/F-age-6__seat.bbmodel) |
| F-age-10 | 小学生 | `{}` | [measurement](../../body-r1/models/F-age-10__measurement.bbmodel) / [T](../../body-r1/models/F-age-10__T.bbmodel) / [seat](../../body-r1/models/F-age-10__seat.bbmodel) |
| F-age-13 | 中学生・補間 | `{}` | [measurement](../../body-r1/models/F-age-13__measurement.bbmodel) / [T](../../body-r1/models/F-age-13__T.bbmodel) / [seat](../../body-r1/models/F-age-13__seat.bbmodel) |
| F-age-16 | 高校生 | `{}` | [measurement](../../body-r1/models/F-age-16__measurement.bbmodel) / [T](../../body-r1/models/F-age-16__T.bbmodel) / [seat](../../body-r1/models/F-age-16__seat.bbmodel) |
| F-age-70 | 高齢者 | `{"muscle":-0.35,"flesh":0.15}` | [measurement](../../body-r3/models/F-age-70__measurement.bbmodel) / [T](../../body-r3/models/F-age-70__T.bbmodel) / [seat](../../body-r3/models/F-age-70__seat.bbmodel) |
| F-age-10-low | 10歳・低身長端 | `{"height":-1}` | [measurement](../../body-r1/models/F-age-10-low__measurement.bbmodel) / [T](../../body-r1/models/F-age-10-low__T.bbmodel) / [seat](../../body-r1/models/F-age-10-low__seat.bbmodel) |
| F-age-10-high | 10歳・高身長端 | `{"height":1}` | [measurement](../../body-r1/models/F-age-10-high__measurement.bbmodel) / [T](../../body-r1/models/F-age-10-high__T.bbmodel) / [seat](../../body-r1/models/F-age-10-high__seat.bbmodel) |
| M-mass-ll | 筋肉が少なく、体脂肪が少ない | `{"muscle":-1,"flesh":-1}` | [measurement](../../body-r3/models/M-mass-ll__measurement.bbmodel) / [T](../../body-r3/models/M-mass-ll__T.bbmodel) / [seat](../../body-r3/models/M-mass-ll__seat.bbmodel) |
| M-mass-hl | 筋肉が多く、体脂肪が少ない | `{"muscle":1,"flesh":-1}` | [measurement](../../body-r3/models/M-mass-hl__measurement.bbmodel) / [T](../../body-r3/models/M-mass-hl__T.bbmodel) / [seat](../../body-r3/models/M-mass-hl__seat.bbmodel) |
| M-mass-lh | 筋肉が少なく、体脂肪が多い | `{"muscle":-1,"flesh":1}` | [measurement](../../body-r3/models/M-mass-lh__measurement.bbmodel) / [T](../../body-r3/models/M-mass-lh__T.bbmodel) / [seat](../../body-r3/models/M-mass-lh__seat.bbmodel) |
| M-mass-hh | 筋肉が多く、体脂肪が多い | `{"muscle":1,"flesh":1}` | [measurement](../../body-r3/models/M-mass-hh__measurement.bbmodel) / [T](../../body-r3/models/M-mass-hh__T.bbmodel) / [seat](../../body-r3/models/M-mass-hh__seat.bbmodel) |
| M-lean-narrow | 低筋量・低体脂肪で腰骨格が狭い | `{"muscle":-1,"flesh":-1,"hip":-1}` | [measurement](../../body-r3/models/M-lean-narrow__measurement.bbmodel) / [T](../../body-r3/models/M-lean-narrow__T.bbmodel) / [seat](../../body-r3/models/M-lean-narrow__seat.bbmodel) |
| F-mass-ll | 筋肉が少なく、体脂肪が少ない | `{"muscle":-1,"flesh":-1}` | [measurement](../../body-r3/models/F-mass-ll__measurement.bbmodel) / [T](../../body-r3/models/F-mass-ll__T.bbmodel) / [seat](../../body-r3/models/F-mass-ll__seat.bbmodel) |
| F-mass-hl | 筋肉が多く、体脂肪が少ない | `{"muscle":1,"flesh":-1}` | [measurement](../../body-r3/models/F-mass-hl__measurement.bbmodel) / [T](../../body-r3/models/F-mass-hl__T.bbmodel) / [seat](../../body-r3/models/F-mass-hl__seat.bbmodel) |
| F-mass-lh | 筋肉が少なく、体脂肪が多い | `{"muscle":-1,"flesh":1}` | [measurement](../../body-r3/models/F-mass-lh__measurement.bbmodel) / [T](../../body-r3/models/F-mass-lh__T.bbmodel) / [seat](../../body-r3/models/F-mass-lh__seat.bbmodel) |
| F-mass-hh | 筋肉が多く、体脂肪が多い | `{"muscle":1,"flesh":1}` | [measurement](../../body-r3/models/F-mass-hh__measurement.bbmodel) / [T](../../body-r3/models/F-mass-hh__T.bbmodel) / [seat](../../body-r3/models/F-mass-hh__seat.bbmodel) |
| F-lean-narrow | 低筋量・低体脂肪で腰骨格が狭い | `{"muscle":-1,"flesh":-1,"hip":-1}` | [measurement](../../body-r3/models/F-lean-narrow__measurement.bbmodel) / [T](../../body-r3/models/F-lean-narrow__T.bbmodel) / [seat](../../body-r3/models/F-lean-narrow__seat.bbmodel) |
| F-bust-small | 標準胸郭・バスト小さめ | `{"bust":-1,"bust_fit":1.0}` | [measurement](../models/F-bust-small__measurement.bbmodel) / [T](../models/F-bust-small__T.bbmodel) / [seat](../models/F-bust-small__seat.bbmodel) |
| F-bust-large | 標準胸郭・バスト大きめ | `{"bust":1}` | [measurement](../../body-r2/models/F-bust-large__measurement.bbmodel) / [T](../../body-r2/models/F-bust-large__T.bbmodel) / [seat](../../body-r2/models/F-bust-large__seat.bbmodel) |
| F-thin-bust-small | 薄い胸郭・バスト小さめ | `{"thorax":-1,"bust":-1,"bust_fit":1.0}` | [measurement](../models/F-thin-bust-small__measurement.bbmodel) / [T](../models/F-thin-bust-small__T.bbmodel) / [seat](../models/F-thin-bust-small__seat.bbmodel) |
| F-thin-bust-large | 薄い胸郭・バスト大きめ | `{"thorax":-1,"bust":1}` | [measurement](../../body-r2/models/F-thin-bust-large__measurement.bbmodel) / [T](../../body-r2/models/F-thin-bust-large__T.bbmodel) / [seat](../../body-r2/models/F-thin-bust-large__seat.bbmodel) |
| F-lean-bust-small | 細身・薄い胸郭・バスト小さめ | `{"muscle":-0.7,"flesh":-1,"bust":-1,"bust_fit":1.0}` | [measurement](../models/F-lean-bust-small__measurement.bbmodel) / [T](../models/F-lean-bust-small__T.bbmodel) / [seat](../models/F-lean-bust-small__seat.bbmodel) |
| F-lean-bust-large | 細身・薄い胸郭・バスト大きめ | `{"muscle":-0.7,"flesh":-1,"bust":1}` | [measurement](../../body-r3/models/F-lean-bust-large__measurement.bbmodel) / [T](../../body-r3/models/F-lean-bust-large__T.bbmodel) / [seat](../../body-r3/models/F-lean-bust-large__seat.bbmodel) |

## 追加56比較

このうち保存R3小さめ3ケースはそのまま参照する。その他53ケースは追加入力を明示して書き出した比較用原本。

| ケース | 状態 | 入力 | 原本 |
|---|---|---|---|
| M-belly-mid | 前に出る | `{"belly":0.5}` | [measurement](../models/M-belly-mid__measurement.bbmodel) / [T](../models/M-belly-mid__T.bbmodel) / [seat](../models/M-belly-mid__seat.bbmodel) |
| M-belly-high | しっかり前に出る | `{"belly":1.0}` | [measurement](../models/M-belly-high__measurement.bbmodel) / [T](../models/M-belly-high__T.bbmodel) / [seat](../models/M-belly-high__seat.bbmodel) |
| F-belly-mid | 前に出る | `{"belly":0.5}` | [measurement](../models/F-belly-mid__measurement.bbmodel) / [T](../models/F-belly-mid__T.bbmodel) / [seat](../models/F-belly-mid__seat.bbmodel) |
| F-belly-high | しっかり前に出る | `{"belly":1.0}` | [measurement](../models/F-belly-high__measurement.bbmodel) / [T](../models/F-belly-high__T.bbmodel) / [seat](../models/F-belly-high__seat.bbmodel) |
| saved-r3-F-bust-small | 保存R3の小さめ | `{"bust":-1}` | [measurement](../../body-r3/models/F-bust-small__measurement.bbmodel) / [T](../../body-r3/models/F-bust-small__T.bbmodel) / [seat](../../body-r3/models/F-bust-small__seat.bbmodel) |
| F-bust-small-tilt-shallow | 浅め | `{"bust":-1,"bust_fit":1.0,"bust_tilt":-1.0}` | [measurement](../models/F-bust-small-tilt-shallow__measurement.bbmodel) / [T](../models/F-bust-small-tilt-shallow__T.bbmodel) / [seat](../models/F-bust-small-tilt-shallow__seat.bbmodel) |
| F-bust-small-tilt-strong | 下向き強め | `{"bust":-1,"bust_fit":1.0,"bust_tilt":1.0}` | [measurement](../models/F-bust-small-tilt-strong__measurement.bbmodel) / [T](../models/F-bust-small-tilt-strong__T.bbmodel) / [seat](../models/F-bust-small-tilt-strong__seat.bbmodel) |
| saved-r3-F-thin-bust-small | 保存R3の小さめ | `{"thorax":-1,"bust":-1}` | [measurement](../../body-r3/models/F-thin-bust-small__measurement.bbmodel) / [T](../../body-r3/models/F-thin-bust-small__T.bbmodel) / [seat](../../body-r3/models/F-thin-bust-small__seat.bbmodel) |
| F-thin-bust-small-tilt-shallow | 浅め | `{"thorax":-1,"bust":-1,"bust_fit":1.0,"bust_tilt":-1.0}` | [measurement](../models/F-thin-bust-small-tilt-shallow__measurement.bbmodel) / [T](../models/F-thin-bust-small-tilt-shallow__T.bbmodel) / [seat](../models/F-thin-bust-small-tilt-shallow__seat.bbmodel) |
| F-thin-bust-small-tilt-strong | 下向き強め | `{"thorax":-1,"bust":-1,"bust_fit":1.0,"bust_tilt":1.0}` | [measurement](../models/F-thin-bust-small-tilt-strong__measurement.bbmodel) / [T](../models/F-thin-bust-small-tilt-strong__T.bbmodel) / [seat](../models/F-thin-bust-small-tilt-strong__seat.bbmodel) |
| saved-r3-F-lean-bust-small | 保存R3の小さめ | `{"muscle":-0.7,"flesh":-1,"bust":-1}` | [measurement](../../body-r3/models/F-lean-bust-small__measurement.bbmodel) / [T](../../body-r3/models/F-lean-bust-small__T.bbmodel) / [seat](../../body-r3/models/F-lean-bust-small__seat.bbmodel) |
| F-lean-bust-small-tilt-shallow | 浅め | `{"muscle":-0.7,"flesh":-1,"bust":-1,"bust_fit":1.0,"bust_tilt":-1.0}` | [measurement](../models/F-lean-bust-small-tilt-shallow__measurement.bbmodel) / [T](../models/F-lean-bust-small-tilt-shallow__T.bbmodel) / [seat](../models/F-lean-bust-small-tilt-shallow__seat.bbmodel) |
| F-lean-bust-small-tilt-strong | 下向き強め | `{"muscle":-0.7,"flesh":-1,"bust":-1,"bust_fit":1.0,"bust_tilt":1.0}` | [measurement](../models/F-lean-bust-small-tilt-strong__measurement.bbmodel) / [T](../models/F-lean-bust-small-tilt-strong__T.bbmodel) / [seat](../models/F-lean-bust-small-tilt-strong__seat.bbmodel) |
| M-ind-shoulder-low | 肩幅 控えめ | `{"shoulder_span":-1.0}` | [measurement](../models/M-ind-shoulder-low__measurement.bbmodel) / [T](../models/M-ind-shoulder-low__T.bbmodel) / [seat](../models/M-ind-shoulder-low__seat.bbmodel) |
| M-ind-shoulder-high | 肩幅 広め | `{"shoulder_span":1.0}` | [measurement](../models/M-ind-shoulder-high__measurement.bbmodel) / [T](../models/M-ind-shoulder-high__T.bbmodel) / [seat](../models/M-ind-shoulder-high__seat.bbmodel) |
| M-ind-ribw-low | 胸郭幅 控えめ | `{"rib_width":-1.0}` | [measurement](../models/M-ind-ribw-low__measurement.bbmodel) / [T](../models/M-ind-ribw-low__T.bbmodel) / [seat](../models/M-ind-ribw-low__seat.bbmodel) |
| M-ind-ribw-high | 胸郭幅 広め | `{"rib_width":1.0}` | [measurement](../models/M-ind-ribw-high__measurement.bbmodel) / [T](../models/M-ind-ribw-high__T.bbmodel) / [seat](../models/M-ind-ribw-high__seat.bbmodel) |
| M-ind-ribd-low | 胸郭の厚み 控えめ | `{"rib_depth":-1.0}` | [measurement](../models/M-ind-ribd-low__measurement.bbmodel) / [T](../models/M-ind-ribd-low__T.bbmodel) / [seat](../models/M-ind-ribd-low__seat.bbmodel) |
| M-ind-ribd-high | 胸郭の厚み 厚め | `{"rib_depth":1.0}` | [measurement](../models/M-ind-ribd-high__measurement.bbmodel) / [T](../models/M-ind-ribd-high__T.bbmodel) / [seat](../models/M-ind-ribd-high__seat.bbmodel) |
| M-ind-pelvis-low | 骨盤幅 控えめ | `{"pelvis_width":-1.0}` | [measurement](../models/M-ind-pelvis-low__measurement.bbmodel) / [T](../models/M-ind-pelvis-low__T.bbmodel) / [seat](../models/M-ind-pelvis-low__seat.bbmodel) |
| M-ind-pelvis-high | 骨盤幅 広め | `{"pelvis_width":1.0}` | [measurement](../models/M-ind-pelvis-high__measurement.bbmodel) / [T](../models/M-ind-pelvis-high__T.bbmodel) / [seat](../models/M-ind-pelvis-high__seat.bbmodel) |
| M-ind-ratio-low | 胴と脚の配分 胴長側 | `{"torso_leg":-1.0}` | [measurement](../models/M-ind-ratio-low__measurement.bbmodel) / [T](../models/M-ind-ratio-low__T.bbmodel) / [seat](../models/M-ind-ratio-low__seat.bbmodel) |
| M-ind-ratio-high | 胴と脚の配分 脚長側 | `{"torso_leg":1.0}` | [measurement](../models/M-ind-ratio-high__measurement.bbmodel) / [T](../models/M-ind-ratio-high__T.bbmodel) / [seat](../models/M-ind-ratio-high__seat.bbmodel) |
| M-frame-wide-shoulder | 肩は広い・胸郭は細い | `{"shoulder_span":1.0,"rib_width":-1.0}` | [measurement](../models/M-frame-wide-shoulder__measurement.bbmodel) / [T](../models/M-frame-wide-shoulder__T.bbmodel) / [seat](../models/M-frame-wide-shoulder__seat.bbmodel) |
| M-frame-deep-rib | 肩は控えめ・胸郭は厚い | `{"shoulder_span":-1.0,"rib_depth":1.0}` | [measurement](../models/M-frame-deep-rib__measurement.bbmodel) / [T](../models/M-frame-deep-rib__T.bbmodel) / [seat](../models/M-frame-deep-rib__seat.bbmodel) |
| M-fat-belly-mid | 高脂肪＋下腹中間 | `{"flesh":1.0,"belly":0.5}` | [measurement](../models/M-fat-belly-mid__measurement.bbmodel) / [T](../models/M-fat-belly-mid__T.bbmodel) / [seat](../models/M-fat-belly-mid__seat.bbmodel) |
| M-fat-belly-high | 高脂肪＋強い下腹 | `{"flesh":1.0,"belly":1.0}` | [measurement](../models/M-fat-belly-high__measurement.bbmodel) / [T](../models/M-fat-belly-high__T.bbmodel) / [seat](../models/M-fat-belly-high__seat.bbmodel) |
| M-skeleton-mid-quarter | 骨格の中間 0.25 | `{"shoulder_span":0.25,"rib_width":-0.25,"rib_depth":0.1,"pelvis_width":-0.1,"torso_leg":0.125}` | [measurement](../models/M-skeleton-mid-quarter__measurement.bbmodel) / [T](../models/M-skeleton-mid-quarter__T.bbmodel) / [seat](../models/M-skeleton-mid-quarter__seat.bbmodel) |
| M-skeleton-mid-half | 骨格の中間 0.5 | `{"shoulder_span":0.5,"rib_width":-0.5,"rib_depth":0.2,"pelvis_width":-0.2,"torso_leg":0.25}` | [measurement](../models/M-skeleton-mid-half__measurement.bbmodel) / [T](../models/M-skeleton-mid-half__T.bbmodel) / [seat](../models/M-skeleton-mid-half__seat.bbmodel) |
| M-skeleton-mid-threequarter | 骨格の中間 0.75 | `{"shoulder_span":0.75,"rib_width":-0.75,"rib_depth":0.30000000000000004,"pelvis_width":-0.30000000000000004,"torso_leg":0.375}` | [measurement](../models/M-skeleton-mid-threequarter__measurement.bbmodel) / [T](../models/M-skeleton-mid-threequarter__T.bbmodel) / [seat](../models/M-skeleton-mid-threequarter__seat.bbmodel) |
| F-ind-shoulder-low | 肩幅 控えめ | `{"shoulder_span":-1.0}` | [measurement](../models/F-ind-shoulder-low__measurement.bbmodel) / [T](../models/F-ind-shoulder-low__T.bbmodel) / [seat](../models/F-ind-shoulder-low__seat.bbmodel) |
| F-ind-shoulder-high | 肩幅 広め | `{"shoulder_span":1.0}` | [measurement](../models/F-ind-shoulder-high__measurement.bbmodel) / [T](../models/F-ind-shoulder-high__T.bbmodel) / [seat](../models/F-ind-shoulder-high__seat.bbmodel) |
| F-ind-ribw-low | 胸郭幅 控えめ | `{"rib_width":-1.0}` | [measurement](../models/F-ind-ribw-low__measurement.bbmodel) / [T](../models/F-ind-ribw-low__T.bbmodel) / [seat](../models/F-ind-ribw-low__seat.bbmodel) |
| F-ind-ribw-high | 胸郭幅 広め | `{"rib_width":1.0}` | [measurement](../models/F-ind-ribw-high__measurement.bbmodel) / [T](../models/F-ind-ribw-high__T.bbmodel) / [seat](../models/F-ind-ribw-high__seat.bbmodel) |
| F-ind-ribd-low | 胸郭の厚み 控えめ | `{"rib_depth":-1.0}` | [measurement](../models/F-ind-ribd-low__measurement.bbmodel) / [T](../models/F-ind-ribd-low__T.bbmodel) / [seat](../models/F-ind-ribd-low__seat.bbmodel) |
| F-ind-ribd-high | 胸郭の厚み 厚め | `{"rib_depth":1.0}` | [measurement](../models/F-ind-ribd-high__measurement.bbmodel) / [T](../models/F-ind-ribd-high__T.bbmodel) / [seat](../models/F-ind-ribd-high__seat.bbmodel) |
| F-ind-pelvis-low | 骨盤幅 控えめ | `{"pelvis_width":-1.0}` | [measurement](../models/F-ind-pelvis-low__measurement.bbmodel) / [T](../models/F-ind-pelvis-low__T.bbmodel) / [seat](../models/F-ind-pelvis-low__seat.bbmodel) |
| F-ind-pelvis-high | 骨盤幅 広め | `{"pelvis_width":1.0}` | [measurement](../models/F-ind-pelvis-high__measurement.bbmodel) / [T](../models/F-ind-pelvis-high__T.bbmodel) / [seat](../models/F-ind-pelvis-high__seat.bbmodel) |
| F-ind-ratio-low | 胴と脚の配分 胴長側 | `{"torso_leg":-1.0}` | [measurement](../models/F-ind-ratio-low__measurement.bbmodel) / [T](../models/F-ind-ratio-low__T.bbmodel) / [seat](../models/F-ind-ratio-low__seat.bbmodel) |
| F-ind-ratio-high | 胴と脚の配分 脚長側 | `{"torso_leg":1.0}` | [measurement](../models/F-ind-ratio-high__measurement.bbmodel) / [T](../models/F-ind-ratio-high__T.bbmodel) / [seat](../models/F-ind-ratio-high__seat.bbmodel) |
| F-frame-wide-shoulder | 肩は広い・胸郭は細い | `{"shoulder_span":1.0,"rib_width":-1.0}` | [measurement](../models/F-frame-wide-shoulder__measurement.bbmodel) / [T](../models/F-frame-wide-shoulder__T.bbmodel) / [seat](../models/F-frame-wide-shoulder__seat.bbmodel) |
| F-frame-deep-rib | 肩は控えめ・胸郭は厚い | `{"shoulder_span":-1.0,"rib_depth":1.0}` | [measurement](../models/F-frame-deep-rib__measurement.bbmodel) / [T](../models/F-frame-deep-rib__T.bbmodel) / [seat](../models/F-frame-deep-rib__seat.bbmodel) |
| F-fat-belly-mid | 高脂肪＋下腹中間 | `{"flesh":1.0,"belly":0.5}` | [measurement](../models/F-fat-belly-mid__measurement.bbmodel) / [T](../models/F-fat-belly-mid__T.bbmodel) / [seat](../models/F-fat-belly-mid__seat.bbmodel) |
| F-fat-belly-high | 高脂肪＋強い下腹 | `{"flesh":1.0,"belly":1.0}` | [measurement](../models/F-fat-belly-high__measurement.bbmodel) / [T](../models/F-fat-belly-high__T.bbmodel) / [seat](../models/F-fat-belly-high__seat.bbmodel) |
| F-skeleton-mid-quarter | 骨格の中間 0.25 | `{"shoulder_span":0.25,"rib_width":-0.25,"rib_depth":0.1,"pelvis_width":-0.1,"torso_leg":0.125}` | [measurement](../models/F-skeleton-mid-quarter__measurement.bbmodel) / [T](../models/F-skeleton-mid-quarter__T.bbmodel) / [seat](../models/F-skeleton-mid-quarter__seat.bbmodel) |
| F-skeleton-mid-half | 骨格の中間 0.5 | `{"shoulder_span":0.5,"rib_width":-0.5,"rib_depth":0.2,"pelvis_width":-0.2,"torso_leg":0.25}` | [measurement](../models/F-skeleton-mid-half__measurement.bbmodel) / [T](../models/F-skeleton-mid-half__T.bbmodel) / [seat](../models/F-skeleton-mid-half__seat.bbmodel) |
| F-skeleton-mid-threequarter | 骨格の中間 0.75 | `{"shoulder_span":0.75,"rib_width":-0.75,"rib_depth":0.30000000000000004,"pelvis_width":-0.30000000000000004,"torso_leg":0.375}` | [measurement](../models/F-skeleton-mid-threequarter__measurement.bbmodel) / [T](../models/F-skeleton-mid-threequarter__T.bbmodel) / [seat](../models/F-skeleton-mid-threequarter__seat.bbmodel) |
| F-thinlean-fit-shallow | 薄い細身＋浅め | `{"rib_width":-0.5,"rib_depth":-1.0,"muscle":-0.7,"flesh":-1.0,"bust":-1.0,"bust_fit":1.0,"bust_tilt":-1.0}` | [measurement](../models/F-thinlean-fit-shallow__measurement.bbmodel) / [T](../models/F-thinlean-fit-shallow__T.bbmodel) / [seat](../models/F-thinlean-fit-shallow__seat.bbmodel) |
| F-thinlean-fit-current | 薄い細身＋現行 | `{"rib_width":-0.5,"rib_depth":-1.0,"muscle":-0.7,"flesh":-1.0,"bust":-1.0,"bust_fit":1.0,"bust_tilt":0.0}` | [measurement](../models/F-thinlean-fit-current__measurement.bbmodel) / [T](../models/F-thinlean-fit-current__T.bbmodel) / [seat](../models/F-thinlean-fit-current__seat.bbmodel) |
| F-thinlean-fit-strong | 薄い細身＋下向き | `{"rib_width":-0.5,"rib_depth":-1.0,"muscle":-0.7,"flesh":-1.0,"bust":-1.0,"bust_fit":1.0,"bust_tilt":1.0}` | [measurement](../models/F-thinlean-fit-strong__measurement.bbmodel) / [T](../models/F-thinlean-fit-strong__T.bbmodel) / [seat](../models/F-thinlean-fit-strong__seat.bbmodel) |
| F-bust-fit-mid-quarter | 接合の中間 0.25 | `{"bust":-1.0,"bust_fit":0.25,"bust_tilt":0.0}` | [measurement](../models/F-bust-fit-mid-quarter__measurement.bbmodel) / [T](../models/F-bust-fit-mid-quarter__T.bbmodel) / [seat](../models/F-bust-fit-mid-quarter__seat.bbmodel) |
| F-bust-fit-mid-half | 接合の中間 0.5 | `{"bust":-1.0,"bust_fit":0.5,"bust_tilt":0.0}` | [measurement](../models/F-bust-fit-mid-half__measurement.bbmodel) / [T](../models/F-bust-fit-mid-half__T.bbmodel) / [seat](../models/F-bust-fit-mid-half__seat.bbmodel) |
| F-bust-fit-mid-threequarter | 接合の中間 0.75 | `{"bust":-1.0,"bust_fit":0.75,"bust_tilt":0.0}` | [measurement](../models/F-bust-fit-mid-threequarter__measurement.bbmodel) / [T](../models/F-bust-fit-mid-threequarter__T.bbmodel) / [seat](../models/F-bust-fit-mid-threequarter__seat.bbmodel) |
| F-bust-size-mid-shallow | サイズ中間・傾き -0.5 | `{"bust":-0.5,"bust_fit":0.5,"bust_tilt":-0.5}` | [measurement](../models/F-bust-size-mid-shallow__measurement.bbmodel) / [T](../models/F-bust-size-mid-shallow__T.bbmodel) / [seat](../models/F-bust-size-mid-shallow__seat.bbmodel) |
| F-bust-size-mid-zero | サイズ中間・傾き 0.0 | `{"bust":-0.5,"bust_fit":0.5,"bust_tilt":0.0}` | [measurement](../models/F-bust-size-mid-zero__measurement.bbmodel) / [T](../models/F-bust-size-mid-zero__T.bbmodel) / [seat](../models/F-bust-size-mid-zero__seat.bbmodel) |
| F-bust-size-mid-strong | サイズ中間・傾き 0.5 | `{"bust":-0.5,"bust_fit":0.5,"bust_tilt":0.5}` | [measurement](../models/F-bust-size-mid-strong__measurement.bbmodel) / [T](../models/F-bust-size-mid-strong__T.bbmodel) / [seat](../models/F-bust-size-mid-strong__seat.bbmodel) |

## 既存の36姿勢

BODY-R3の6種類×男女×標準／細身／高脂肪を保持。[保存姿勢の索引](../../body-r3/models/README.md)と[参照台帳](../data/postures.json)。

## 変更体格の36姿勢再確認

6種類の定義は同じ。下表の「不許容」は問題を確認する診断原本であり、使用可能な姿勢の原本ではない。[理由と実測値](../posture-recheck-notes.md)。

| 体格 | 姿勢 | 判定 | 原本 |
|---|---|---|---|
| M-fat-belly-high | 自然立ち | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-fat-belly-high-natural.bbmodel) |
| M-fat-belly-high | 背筋を伸ばす | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-fat-belly-high-upright.bbmodel) |
| M-fat-belly-high | 少し前かがみ | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-fat-belly-high-forward.bbmodel) |
| M-fat-belly-high | 胸を張って威圧感のある立ち方 | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-fat-belly-high-imposing.bbmodel) |
| M-fat-belly-high | 片足に重さを預ける | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-fat-belly-high-weight_shift.bbmodel) |
| M-fat-belly-high | 身構える | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-fat-belly-high-braced.bbmodel) |
| F-fat-belly-high | 自然立ち | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-fat-belly-high-natural.bbmodel) |
| F-fat-belly-high | 背筋を伸ばす | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-fat-belly-high-upright.bbmodel) |
| F-fat-belly-high | 少し前かがみ | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-fat-belly-high-forward.bbmodel) |
| F-fat-belly-high | 胸を張って威圧感のある立ち方（不許容） | 不許容・診断専用 | [bbmodel](../diagnostics/posture-F-fat-belly-high-imposing.bbmodel) |
| F-fat-belly-high | 片足に重さを預ける | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-fat-belly-high-weight_shift.bbmodel) |
| F-fat-belly-high | 身構える | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-fat-belly-high-braced.bbmodel) |
| M-frame-wide-shoulder | 自然立ち | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-frame-wide-shoulder-natural.bbmodel) |
| M-frame-wide-shoulder | 背筋を伸ばす | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-frame-wide-shoulder-upright.bbmodel) |
| M-frame-wide-shoulder | 少し前かがみ | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-frame-wide-shoulder-forward.bbmodel) |
| M-frame-wide-shoulder | 胸を張って威圧感のある立ち方 | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-frame-wide-shoulder-imposing.bbmodel) |
| M-frame-wide-shoulder | 片足に重さを預ける | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-frame-wide-shoulder-weight_shift.bbmodel) |
| M-frame-wide-shoulder | 身構える | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-M-frame-wide-shoulder-braced.bbmodel) |
| F-frame-wide-shoulder | 自然立ち | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-frame-wide-shoulder-natural.bbmodel) |
| F-frame-wide-shoulder | 背筋を伸ばす | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-frame-wide-shoulder-upright.bbmodel) |
| F-frame-wide-shoulder | 少し前かがみ | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-frame-wide-shoulder-forward.bbmodel) |
| F-frame-wide-shoulder | 胸を張って威圧感のある立ち方 | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-frame-wide-shoulder-imposing.bbmodel) |
| F-frame-wide-shoulder | 片足に重さを預ける | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-frame-wide-shoulder-weight_shift.bbmodel) |
| F-frame-wide-shoulder | 身構える | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-frame-wide-shoulder-braced.bbmodel) |
| F-frame-deep-rib | 自然立ち | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-frame-deep-rib-natural.bbmodel) |
| F-frame-deep-rib | 背筋を伸ばす | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-frame-deep-rib-upright.bbmodel) |
| F-frame-deep-rib | 少し前かがみ（不許容） | 不許容・診断専用 | [bbmodel](../diagnostics/posture-F-frame-deep-rib-forward.bbmodel) |
| F-frame-deep-rib | 胸を張って威圧感のある立ち方 | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-frame-deep-rib-imposing.bbmodel) |
| F-frame-deep-rib | 片足に重さを預ける | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-frame-deep-rib-weight_shift.bbmodel) |
| F-frame-deep-rib | 身構える（不許容） | 不許容・診断専用 | [bbmodel](../diagnostics/posture-F-frame-deep-rib-braced.bbmodel) |
| F-thinlean-fit-strong | 自然立ち | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-thinlean-fit-strong-natural.bbmodel) |
| F-thinlean-fit-strong | 背筋を伸ばす | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-thinlean-fit-strong-upright.bbmodel) |
| F-thinlean-fit-strong | 少し前かがみ | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-thinlean-fit-strong-forward.bbmodel) |
| F-thinlean-fit-strong | 胸を張って威圧感のある立ち方 | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-thinlean-fit-strong-imposing.bbmodel) |
| F-thinlean-fit-strong | 片足に重さを預ける | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-thinlean-fit-strong-weight_shift.bbmodel) |
| F-thinlean-fit-strong | 身構える | 数値検査PASS・見た目レビュー対象 | [bbmodel](../models/posture-F-thinlean-fit-strong-braced.bbmodel) |

## 再現

保存ケースは `tools/create_case.py --case-id` でバイト一致のまま新しいフォルダへ出力する。新しい中間入力は `--sex --parameters` で1ケースだけ出力する。[手順](../composition-design.md#7-1ケースだけ出力する)。

全パス・入力・SHA-256は [現行台帳](../data/cases.json)／[追加台帳](../data/comparison-cases.json)。モデルに埋め込まれた無地テクスチャを使い、外部画像を取り直さなくても原本を確認できる。
