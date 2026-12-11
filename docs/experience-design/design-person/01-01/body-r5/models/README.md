# BODY-R5｜Blockbench編集原本索引

版：P01-01-BODY-R5。設計比較用。正式採用はレビュー待ち。

**現行72体格＋今回の新比較20件＝92ケース・276身体原本参照**。現行は小さめ3ケースだけ更新し、69ケースは保存原本を参照する。新比較は小さめの出幅・辺14件と男女の骨格代表6件。今回の身体原本の実書き出しは69点で、既存72体格の一括再生成は行っていない。

静止姿勢は身体ケース数へ混ぜない。R3の36原本とR4の36原本を保持し、影響する6姿勢を新しい別原本にした。新6件は4件許容、前かがみと身構えの2件は診断専用の不許容。

[設計](../design.md) ／ [小さめの構造](../bust-design.md) ／ [骨格代表](../skeleton-design.md) ／ [実測JSON](../data/measurements.json) ／ [CSV](../data/measurements.csv) ／ [全パスとSHA-256](../data/source-register.json) ／ [比較PDF](../review.pdf)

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
| F-bust-small | 標準胸郭・外上がり15度 | `{"bust_projection_u":0.64,"bust_edge_degrees":15}` | [measurement](F-bust-small__measurement.bbmodel) / [T](F-bust-small__T.bbmodel) / [seat](F-bust-small__seat.bbmodel) |
| F-bust-large | 標準胸郭・バスト大きめ | `{"bust":1}` | [measurement](../../body-r2/models/F-bust-large__measurement.bbmodel) / [T](../../body-r2/models/F-bust-large__T.bbmodel) / [seat](../../body-r2/models/F-bust-large__seat.bbmodel) |
| F-thin-bust-small | 薄い胸郭・外上がり15度 | `{"thorax":-1,"bust_projection_u":0.64,"bust_edge_degrees":15}` | [measurement](F-thin-bust-small__measurement.bbmodel) / [T](F-thin-bust-small__T.bbmodel) / [seat](F-thin-bust-small__seat.bbmodel) |
| F-thin-bust-large | 薄い胸郭・バスト大きめ | `{"thorax":-1,"bust":1}` | [measurement](../../body-r2/models/F-thin-bust-large__measurement.bbmodel) / [T](../../body-r2/models/F-thin-bust-large__T.bbmodel) / [seat](../../body-r2/models/F-thin-bust-large__seat.bbmodel) |
| F-lean-bust-small | 細身・外上がり15度 | `{"muscle":-0.7,"flesh":-1,"bust_projection_u":0.64,"bust_edge_degrees":15}` | [measurement](F-lean-bust-small__measurement.bbmodel) / [T](F-lean-bust-small__T.bbmodel) / [seat](F-lean-bust-small__seat.bbmodel) |
| F-lean-bust-large | 細身・薄い胸郭・バスト大きめ | `{"muscle":-0.7,"flesh":-1,"bust":1}` | [measurement](../../body-r3/models/F-lean-bust-large__measurement.bbmodel) / [T](../../body-r3/models/F-lean-bust-large__T.bbmodel) / [seat](../../body-r3/models/F-lean-bust-large__seat.bbmodel) |

## 今回の新比較20件

女性骨格代表では、筋肉量・体脂肪・身長に加え、バストの局所寸法・回転・前方突出を固定する。タイプ名は代表例で、個別の骨格入力を制限しない。

| ケース | 状態 | 入力と固定値 | 原本 |
|---|---|---|---|
| F-bust-small-edge-negative | 標準胸郭・外下がり15度 | `{"bust_projection_u":0.64,"bust_edge_degrees":-15}` | [measurement](F-bust-small-edge-negative__measurement.bbmodel) / [T](F-bust-small-edge-negative__T.bbmodel) / [seat](F-bust-small-edge-negative__seat.bbmodel) |
| F-bust-small-edge-zero | 標準胸郭・水平 | `{"bust_projection_u":0.64,"bust_edge_degrees":0}` | [measurement](F-bust-small-edge-zero__measurement.bbmodel) / [T](F-bust-small-edge-zero__T.bbmodel) / [seat](F-bust-small-edge-zero__seat.bbmodel) |
| F-thin-bust-small-edge-negative | 薄い胸郭・外下がり15度 | `{"thorax":-1,"bust_projection_u":0.64,"bust_edge_degrees":-15}` | [measurement](F-thin-bust-small-edge-negative__measurement.bbmodel) / [T](F-thin-bust-small-edge-negative__T.bbmodel) / [seat](F-thin-bust-small-edge-negative__seat.bbmodel) |
| F-thin-bust-small-edge-zero | 薄い胸郭・水平 | `{"thorax":-1,"bust_projection_u":0.64,"bust_edge_degrees":0}` | [measurement](F-thin-bust-small-edge-zero__measurement.bbmodel) / [T](F-thin-bust-small-edge-zero__T.bbmodel) / [seat](F-thin-bust-small-edge-zero__seat.bbmodel) |
| F-lean-bust-small-edge-negative | 細身・外下がり15度 | `{"muscle":-0.7,"flesh":-1,"bust_projection_u":0.64,"bust_edge_degrees":-15}` | [measurement](F-lean-bust-small-edge-negative__measurement.bbmodel) / [T](F-lean-bust-small-edge-negative__T.bbmodel) / [seat](F-lean-bust-small-edge-negative__seat.bbmodel) |
| F-lean-bust-small-edge-zero | 細身・水平 | `{"muscle":-0.7,"flesh":-1,"bust_projection_u":0.64,"bust_edge_degrees":0}` | [measurement](F-lean-bust-small-edge-zero__measurement.bbmodel) / [T](F-lean-bust-small-edge-zero__T.bbmodel) / [seat](F-lean-bust-small-edge-zero__seat.bbmodel) |
| F-thinlean-edge-negative | 薄い細身・外下がり15度 | `{"rib_width":-0.5,"rib_depth":-1.0,"muscle":-0.7,"flesh":-1.0,"bust_projection_u":0.64,"bust_edge_degrees":-15}` | [measurement](F-thinlean-edge-negative__measurement.bbmodel) / [T](F-thinlean-edge-negative__T.bbmodel) / [seat](F-thinlean-edge-negative__seat.bbmodel) |
| F-thinlean-edge-zero | 薄い細身・水平 | `{"rib_width":-0.5,"rib_depth":-1.0,"muscle":-0.7,"flesh":-1.0,"bust_projection_u":0.64,"bust_edge_degrees":0}` | [measurement](F-thinlean-edge-zero__measurement.bbmodel) / [T](F-thinlean-edge-zero__T.bbmodel) / [seat](F-thinlean-edge-zero__seat.bbmodel) |
| F-thinlean-edge-positive | 薄い細身・外上がり15度 | `{"rib_width":-0.5,"rib_depth":-1.0,"muscle":-0.7,"flesh":-1.0,"bust_projection_u":0.64,"bust_edge_degrees":15}` | [measurement](F-thinlean-edge-positive__measurement.bbmodel) / [T](F-thinlean-edge-positive__T.bbmodel) / [seat](F-thinlean-edge-positive__seat.bbmodel) |
| F-small-projection-low | 出幅 0.32u | `{"bust_projection_u":0.32,"bust_edge_degrees":15}` | [measurement](F-small-projection-low__measurement.bbmodel) / [T](F-small-projection-low__T.bbmodel) / [seat](F-small-projection-low__seat.bbmodel) |
| F-small-projection-mid | 出幅 0.48u | `{"bust_projection_u":0.48,"bust_edge_degrees":15}` | [measurement](F-small-projection-mid__measurement.bbmodel) / [T](F-small-projection-mid__T.bbmodel) / [seat](F-small-projection-mid__seat.bbmodel) |
| F-small-mid-edge-negative | 出幅0.48u・辺 -7.5度 | `{"bust_projection_u":0.48,"bust_edge_degrees":-7.5}` | [measurement](F-small-mid-edge-negative__measurement.bbmodel) / [T](F-small-mid-edge-negative__T.bbmodel) / [seat](F-small-mid-edge-negative__seat.bbmodel) |
| F-small-mid-edge-zero | 出幅0.48u・辺 0度 | `{"bust_projection_u":0.48,"bust_edge_degrees":0}` | [measurement](F-small-mid-edge-zero__measurement.bbmodel) / [T](F-small-mid-edge-zero__T.bbmodel) / [seat](F-small-mid-edge-zero__seat.bbmodel) |
| F-small-mid-edge-positive | 出幅0.48u・辺 7.5度 | `{"bust_projection_u":0.48,"bust_edge_degrees":7.5}` | [measurement](F-small-mid-edge-positive__measurement.bbmodel) / [T](F-small-mid-edge-positive__T.bbmodel) / [seat](F-small-mid-edge-positive__seat.bbmodel) |
| R5-M-wave | ウェーブ | `{"height":0.0,"muscle":0.0,"flesh":0.0,"belly":0.0,"bust":0.0,"shoulder_span":-0.6,"rib_width":-0.6,"rib_depth":-0.4,"pelvis_width":0.7,"torso_leg":0.0,"arm_length":0.0}` | [measurement](R5-M-wave__measurement.bbmodel) / [T](R5-M-wave__T.bbmodel) / [seat](R5-M-wave__seat.bbmodel) |
| R5-M-straight | ストレート | `{"height":0.0,"muscle":0.0,"flesh":0.0,"belly":0.0,"bust":0.0,"shoulder_span":0.0,"rib_width":0.2,"rib_depth":0.8,"pelvis_width":0.0,"torso_leg":0.25,"arm_length":0.0}` | [measurement](R5-M-straight__measurement.bbmodel) / [T](R5-M-straight__T.bbmodel) / [seat](R5-M-straight__seat.bbmodel) |
| R5-M-natural | ナチュラル | `{"height":0.0,"muscle":0.0,"flesh":0.0,"belly":0.0,"bust":0.0,"shoulder_span":0.9,"rib_width":0.2,"rib_depth":0.0,"pelvis_width":0.0,"torso_leg":0.7,"arm_length":0.5}` | [measurement](R5-M-natural__measurement.bbmodel) / [T](R5-M-natural__T.bbmodel) / [seat](R5-M-natural__seat.bbmodel) |
| R5-F-wave | ウェーブ | `{"height":0.0,"muscle":0.0,"flesh":0.0,"belly":0.0,"bust":0.0,"shoulder_span":-0.6,"rib_width":-0.6,"rib_depth":-0.4,"pelvis_width":0.7,"torso_leg":0.0,"arm_length":0.0}` | [measurement](R5-F-wave__measurement.bbmodel) / [T](R5-F-wave__T.bbmodel) / [seat](R5-F-wave__seat.bbmodel) |
| R5-F-straight | ストレート | `{"height":0.0,"muscle":0.0,"flesh":0.0,"belly":0.0,"bust":0.0,"shoulder_span":0.0,"rib_width":0.2,"rib_depth":0.8,"pelvis_width":0.0,"torso_leg":0.25,"arm_length":0.0}` | [measurement](R5-F-straight__measurement.bbmodel) / [T](R5-F-straight__T.bbmodel) / [seat](R5-F-straight__seat.bbmodel) |
| R5-F-natural | ナチュラル | `{"height":0.0,"muscle":0.0,"flesh":0.0,"belly":0.0,"bust":0.0,"shoulder_span":0.9,"rib_width":0.2,"rib_depth":0.0,"pelvis_width":0.0,"torso_leg":0.7,"arm_length":0.5}` | [measurement](R5-F-natural__measurement.bbmodel) / [T](R5-F-natural__T.bbmodel) / [seat](R5-F-natural__seat.bbmodel) |

## 新しい小さめで再確認した6姿勢

元の姿勢と非胸部の要素は保存R4と一致する。胸部だけを同じ胸郭変換へ追従させた。独立検査の不許容を、許容原本として扱わない。

| 姿勢 | 判定 | 原本 | 確認した制限 |
|---|---|---|---|
| 自然立ち | 許容（有限の静止見本） | [原本](posture-F-thinlean-edge-positive-natural.bbmodel) | 非胸部と姿勢定義を保持。 |
| 背筋を伸ばす | 許容（有限の静止見本） | [原本](posture-F-thinlean-edge-positive-upright.bbmodel) | 非胸部と姿勢定義を保持。 |
| 少し前かがみ（不許容） | **不許容・診断専用** | [原本](../diagnostics/posture-F-thinlean-edge-positive-forward.bbmodel) | 外側の付け根と同側上腕が交差。腕や付け根を修正して合格扱いにしない。 |
| 胸を張って威圧感のある立ち方 | 許容（有限の静止見本） | [原本](posture-F-thinlean-edge-positive-imposing.bbmodel) | 非胸部と姿勢定義を保持。 |
| 片足に重さを預ける | 許容（有限の静止見本） | [原本](posture-F-thinlean-edge-positive-weight_shift.bbmodel) | 非胸部と姿勢定義を保持。 |
| 身構える（不許容） | **不許容・診断専用** | [原本](../diagnostics/posture-F-thinlean-edge-positive-braced.bbmodel) | 外側の付け根と同側上腕が交差。腕や付け根を修正して合格扱いにしない。 |

[姿勢台帳](../data/posture-rechecks.json) ／ [独立検査と交差の実寸](../proof/revision-geometry-audit.json)

## 保存した原本への参照

- [BODY-R4全原本索引](../../body-r4/models/README.md)：下腹、独立骨格入力、保存比較、36再確認姿勢を保持。
- [BODY-R3全原本索引](../../body-r3/models/README.md)：保存36静止姿勢と従来の体格を保持。
- [R4小さめの修正前原本](../../body-r4/data/cases.json)：6・8・10頁の修正前参照。
- 各参照の実パス・SHA-256・Git blob・バイト数は[出典原本台帳](../data/source-register.json)で追跡できる。

## 変更しない標準4原本

| 標準 | 姿勢 | 編集原本 | SHA-256 |
|---|---|---|---|
| 男性 B-M2 v16 | open | [原本](../../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_open_plain_v16.bbmodel) | `b172de19f8b5bddb18372699ad401a4dd117cb24bebc3909d6e0bf41820e567f` |
| 男性 B-M2 v16 | relaxed_down | [原本](../../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_relaxed_down_plain_v16.bbmodel) | `e0b81a2fdb7497e9c93565ce30325cec3cf903ed9c056491f8dac3c9bc99c764` |
| 女性 B-F2 v17 | open | [原本](../../roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel) | `832dd18e650aaa377f89820830e60b76dcdae88a7ab7fb676019bf64dc5a055e` |
| 女性 B-F2 v17 | relaxed_down | [原本](../../roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_relaxed_down_plain_v17.bbmodel) | `3fee1e5c5dd6c6b06cd0a9f8261d0447d33fda75e35fea5926a557b38295d633` |

小さめの2要素だけは、付け根と最前方の辺を独立して定義できる10頂点・11面のメッシュ。その他の身体は保存した箱構成を使う。モデルはBlockbenchのGeneric Model（free）形式で、外部テクスチャへの未解決参照はない。

この索引・寸法台帳の更新処理は[build_catalog.py](../tools/build_catalog.py)。保存モデルを読み直すだけで、形状・姿勢・UVを再生成しない。
