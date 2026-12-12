# 最終レビューの編集原本

対象は候補の92ケースと静止38姿勢。保存済み原本は参照し、変更した原本だけをこの版へ追加した。胸の旧メッシュや不許容診断を候補の入力へ混ぜない。

[レビュー索引](../README.md) ／ [入力CSV](../data/input-parameters.csv) ／ [完全な原本・ハッシュ台帳](../data/cases.json) ／ [編集原本ZIP](../editable-models.zip)

## 体格・年齢・身長の92ケース

| ID | 内容 | 測定 | T | 座位／仰臥 |
|---|---|---|---|---|
| M-standard | 標準 | [measurement](../../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_relaxed_down_plain_v16.bbmodel) | [T](../../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_open_plain_v16.bbmodel) | [seat](../../body-r1/models/M-standard__seat.bbmodel) |
| M-lean | 細身 | [measurement](../../body-r3/models/M-lean__measurement.bbmodel) | [T](../../body-r3/models/M-lean__T.bbmodel) | [seat](../../body-r3/models/M-lean__seat.bbmodel) |
| M-flesh-high | 高脂肪 | [measurement](../../body-r3/models/M-flesh-high__measurement.bbmodel) | [T](../../body-r3/models/M-flesh-high__T.bbmodel) | [seat](../../body-r3/models/M-flesh-high__seat.bbmodel) |
| F-standard | 標準 | [measurement](F-standard__measurement.bbmodel) | [T](F-standard__T.bbmodel) | [seat](F-standard__seat.bbmodel) |
| F-lean | 細身 | [measurement](F-lean__measurement.bbmodel) | [T](F-lean__T.bbmodel) | [seat](F-lean__seat.bbmodel) |
| F-flesh-high | 高脂肪 | [measurement](F-flesh-high__measurement.bbmodel) | [T](F-flesh-high__T.bbmodel) | [seat](F-flesh-high__seat.bbmodel) |
| M-muscle-low | 筋肉 -1 | [measurement](../../body-r3/models/M-muscle-low__measurement.bbmodel) | [T](../../body-r3/models/M-muscle-low__T.bbmodel) | [seat](../../body-r3/models/M-muscle-low__seat.bbmodel) |
| M-muscle-high | 筋肉 +1 | [measurement](../../body-r3/models/M-muscle-high__measurement.bbmodel) | [T](../../body-r3/models/M-muscle-high__T.bbmodel) | [seat](../../body-r3/models/M-muscle-high__seat.bbmodel) |
| M-flesh-low | 体脂肪 -1 | [measurement](../../body-r3/models/M-flesh-low__measurement.bbmodel) | [T](../../body-r3/models/M-flesh-low__T.bbmodel) | [seat](../../body-r3/models/M-flesh-low__seat.bbmodel) |
| M-mass-ll | 筋肉 -1・脂肪 -1 | [measurement](../../body-r3/models/M-mass-ll__measurement.bbmodel) | [T](../../body-r3/models/M-mass-ll__T.bbmodel) | [seat](../../body-r3/models/M-mass-ll__seat.bbmodel) |
| M-mass-hh | 筋肉 +1・脂肪 +1 | [measurement](../../body-r3/models/M-mass-hh__measurement.bbmodel) | [T](../../body-r3/models/M-mass-hh__T.bbmodel) | [seat](../../body-r3/models/M-mass-hh__seat.bbmodel) |
| F-muscle-low | 筋肉 -1 | [measurement](F-muscle-low__measurement.bbmodel) | [T](F-muscle-low__T.bbmodel) | [seat](F-muscle-low__seat.bbmodel) |
| F-muscle-high | 筋肉 +1 | [measurement](F-muscle-high__measurement.bbmodel) | [T](F-muscle-high__T.bbmodel) | [seat](F-muscle-high__seat.bbmodel) |
| F-flesh-low | 体脂肪 -1 | [measurement](F-flesh-low__measurement.bbmodel) | [T](F-flesh-low__T.bbmodel) | [seat](F-flesh-low__seat.bbmodel) |
| F-mass-ll | 筋肉 -1・脂肪 -1 | [measurement](F-mass-ll__measurement.bbmodel) | [T](F-mass-ll__T.bbmodel) | [seat](F-mass-ll__seat.bbmodel) |
| F-mass-hh | 筋肉 +1・脂肪 +1 | [measurement](F-mass-hh__measurement.bbmodel) | [T](F-mass-hh__T.bbmodel) | [seat](F-mass-hh__seat.bbmodel) |
| F-control-standard | 量感比較の基準・胸S2.20 | [measurement](F-control-standard__measurement.bbmodel) | [T](F-control-standard__T.bbmodel) | [seat](F-control-standard__seat.bbmodel) |
| F-control-flesh-high | 体脂肪 +1・胸S2.20固定 | [measurement](F-control-flesh-high__measurement.bbmodel) | [T](F-control-flesh-high__T.bbmodel) | [seat](F-control-flesh-high__seat.bbmodel) |
| R5-M-wave | ウェーブ代表 | [measurement](../../body-r5/models/R5-M-wave__measurement.bbmodel) | [T](../../body-r5/models/R5-M-wave__T.bbmodel) | [seat](../../body-r5/models/R5-M-wave__seat.bbmodel) |
| R5-M-straight | ストレート代表 | [measurement](../../body-r5/models/R5-M-straight__measurement.bbmodel) | [T](../../body-r5/models/R5-M-straight__T.bbmodel) | [seat](../../body-r5/models/R5-M-straight__seat.bbmodel) |
| R5-M-natural | ナチュラル代表 | [measurement](../../body-r5/models/R5-M-natural__measurement.bbmodel) | [T](../../body-r5/models/R5-M-natural__T.bbmodel) | [seat](../../body-r5/models/R5-M-natural__seat.bbmodel) |
| R5-F-wave | ウェーブ代表 | [measurement](R5-F-wave__measurement.bbmodel) | [T](R5-F-wave__T.bbmodel) | [seat](R5-F-wave__seat.bbmodel) |
| R5-F-straight | ストレート代表 | [measurement](R5-F-straight__measurement.bbmodel) | [T](R5-F-straight__T.bbmodel) | [seat](R5-F-straight__seat.bbmodel) |
| R5-F-natural | ナチュラル代表 | [measurement](R5-F-natural__measurement.bbmodel) | [T](R5-F-natural__T.bbmodel) | [seat](R5-F-natural__seat.bbmodel) |
| F-cube-small | 小さめ | [measurement](F-cube-small__measurement.bbmodel) | [T](F-cube-small__T.bbmodel) | [seat](F-cube-small__seat.bbmodel) |
| F-cube-small-mid | 小さめから標準の中間 | [measurement](F-cube-small-mid__measurement.bbmodel) | [T](F-cube-small-mid__T.bbmodel) | [seat](F-cube-small-mid__seat.bbmodel) |
| F-cube-large-mid | 標準から大きめの中間 | [measurement](F-cube-large-mid__measurement.bbmodel) | [T](F-cube-large-mid__T.bbmodel) | [seat](F-cube-large-mid__seat.bbmodel) |
| F-cube-large | 大きめ | [measurement](F-cube-large__measurement.bbmodel) | [T](F-cube-large__T.bbmodel) | [seat](F-cube-large__seat.bbmodel) |
| F-lean-cube-small | 細身・small | [measurement](F-lean-cube-small__measurement.bbmodel) | [T](F-lean-cube-small__T.bbmodel) | [seat](F-lean-cube-small__seat.bbmodel) |
| F-lean-cube-middle | 細身・middle | [measurement](F-lean-cube-middle__measurement.bbmodel) | [T](F-lean-cube-middle__T.bbmodel) | [seat](F-lean-cube-middle__seat.bbmodel) |
| F-lean-cube-large | 細身・large | [measurement](F-lean-cube-large__measurement.bbmodel) | [T](F-lean-cube-large__T.bbmodel) | [seat](F-lean-cube-large__seat.bbmodel) |
| F-thorax-low-cube-small | 薄い胸郭・small | [measurement](F-thorax-low-cube-small__measurement.bbmodel) | [T](F-thorax-low-cube-small__T.bbmodel) | [seat](F-thorax-low-cube-small__seat.bbmodel) |
| F-thorax-low-cube-middle | 薄い胸郭・middle | [measurement](F-thorax-low-cube-middle__measurement.bbmodel) | [T](F-thorax-low-cube-middle__T.bbmodel) | [seat](F-thorax-low-cube-middle__seat.bbmodel) |
| F-thorax-low-cube-large | 薄い胸郭・large | [measurement](F-thorax-low-cube-large__measurement.bbmodel) | [T](F-thorax-low-cube-large__T.bbmodel) | [seat](F-thorax-low-cube-large__seat.bbmodel) |
| F-thinlean | 薄い細身・胸一辺1.80u | [measurement](F-thinlean__measurement.bbmodel) | [T](F-thinlean__T.bbmodel) | [seat](F-thinlean__seat.bbmodel) |
| F-cube-opening-6 | 開き 6° | [measurement](F-cube-opening-6__measurement.bbmodel) | [T](F-cube-opening-6__T.bbmodel) | [seat](F-cube-opening-6__seat.bbmodel) |
| F-cube-opening-10 | 開き 10° | [measurement](F-cube-opening-10__measurement.bbmodel) | [T](F-cube-opening-10__T.bbmodel) | [seat](F-cube-opening-10__seat.bbmodel) |
| M-belly-0p5 | 下腹 0.5 | [measurement](M-belly-0p5__measurement.bbmodel) | [T](M-belly-0p5__T.bbmodel) | [seat](M-belly-0p5__seat.bbmodel) |
| M-belly-1p0 | 下腹 1.0 | [measurement](M-belly-1p0__measurement.bbmodel) | [T](M-belly-1p0__T.bbmodel) | [seat](M-belly-1p0__seat.bbmodel) |
| F-belly-0p5 | 下腹 0.5 | [measurement](F-belly-0p5__measurement.bbmodel) | [T](F-belly-0p5__T.bbmodel) | [seat](F-belly-0p5__seat.bbmodel) |
| F-belly-1p0 | 下腹 1.0 | [measurement](F-belly-1p0__measurement.bbmodel) | [T](F-belly-1p0__T.bbmodel) | [seat](F-belly-1p0__seat.bbmodel) |
| AGE-M-0p5-low |  | [measurement](age/AGE-M-0p5-low__measurement.bbmodel) | — | [supine](age/AGE-M-0p5-low__supine.bbmodel) |
| AGE-M-0p5-center |  | [measurement](../../body-r1/models/M-age-0p5__measurement.bbmodel) | — | [supine](../../body-r1/models/M-age-0p5__supine.bbmodel) |
| AGE-M-0p5-high |  | [measurement](age/AGE-M-0p5-high__measurement.bbmodel) | — | [supine](age/AGE-M-0p5-high__supine.bbmodel) |
| AGE-M-3-low |  | [measurement](age/AGE-M-3-low__measurement.bbmodel) | — | [seat](age/AGE-M-3-low__seat.bbmodel) |
| AGE-M-3-center |  | [measurement](../../body-r1/models/M-age-3__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-3__seat.bbmodel) |
| AGE-M-3-high |  | [measurement](age/AGE-M-3-high__measurement.bbmodel) | — | [seat](age/AGE-M-3-high__seat.bbmodel) |
| AGE-M-6-low |  | [measurement](age/AGE-M-6-low__measurement.bbmodel) | — | [seat](age/AGE-M-6-low__seat.bbmodel) |
| AGE-M-6-center |  | [measurement](../../body-r1/models/M-age-6__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-6__seat.bbmodel) |
| AGE-M-6-high |  | [measurement](age/AGE-M-6-high__measurement.bbmodel) | — | [seat](age/AGE-M-6-high__seat.bbmodel) |
| AGE-M-10-low |  | [measurement](../../body-r1/models/M-age-10-low__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-10-low__seat.bbmodel) |
| AGE-M-10-center |  | [measurement](../../body-r1/models/M-age-10__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-10__seat.bbmodel) |
| AGE-M-10-high |  | [measurement](../../body-r1/models/M-age-10-high__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-10-high__seat.bbmodel) |
| AGE-M-13-low |  | [measurement](age/AGE-M-13-low__measurement.bbmodel) | — | [seat](age/AGE-M-13-low__seat.bbmodel) |
| AGE-M-13-center |  | [measurement](../../body-r1/models/M-age-13__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-13__seat.bbmodel) |
| AGE-M-13-high |  | [measurement](age/AGE-M-13-high__measurement.bbmodel) | — | [seat](age/AGE-M-13-high__seat.bbmodel) |
| AGE-M-16-low |  | [measurement](age/AGE-M-16-low__measurement.bbmodel) | — | [seat](age/AGE-M-16-low__seat.bbmodel) |
| AGE-M-16-center |  | [measurement](../../body-r1/models/M-age-16__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-16__seat.bbmodel) |
| AGE-M-16-high |  | [measurement](age/AGE-M-16-high__measurement.bbmodel) | — | [seat](age/AGE-M-16-high__seat.bbmodel) |
| AGE-M-25-low |  | [measurement](../../body-r1/models/M-height-low__measurement.bbmodel) | — | [seat](../../body-r1/models/M-height-low__seat.bbmodel) |
| AGE-M-25-center |  | [measurement](../../body-r1/models/M-standard__measurement.bbmodel) | — | [seat](../../body-r1/models/M-standard__seat.bbmodel) |
| AGE-M-25-high |  | [measurement](../../body-r1/models/M-height-high__measurement.bbmodel) | — | [seat](../../body-r1/models/M-height-high__seat.bbmodel) |
| AGE-M-70-low |  | [measurement](age/AGE-M-70-low__measurement.bbmodel) | — | [seat](age/AGE-M-70-low__seat.bbmodel) |
| AGE-M-70-center |  | [measurement](../../body-r3/models/M-age-70__measurement.bbmodel) | — | [seat](../../body-r3/models/M-age-70__seat.bbmodel) |
| AGE-M-70-high |  | [measurement](age/AGE-M-70-high__measurement.bbmodel) | — | [seat](age/AGE-M-70-high__seat.bbmodel) |
| AGE-F-0p5-low |  | [measurement](age/AGE-F-0p5-low__measurement.bbmodel) | — | [supine](age/AGE-F-0p5-low__supine.bbmodel) |
| AGE-F-0p5-center |  | [measurement](age/AGE-F-0p5-center__measurement.bbmodel) | — | [supine](age/AGE-F-0p5-center__supine.bbmodel) |
| AGE-F-0p5-high |  | [measurement](age/AGE-F-0p5-high__measurement.bbmodel) | — | [supine](age/AGE-F-0p5-high__supine.bbmodel) |
| AGE-F-3-low |  | [measurement](age/AGE-F-3-low__measurement.bbmodel) | — | [seat](age/AGE-F-3-low__seat.bbmodel) |
| AGE-F-3-center |  | [measurement](age/AGE-F-3-center__measurement.bbmodel) | — | [seat](age/AGE-F-3-center__seat.bbmodel) |
| AGE-F-3-high |  | [measurement](age/AGE-F-3-high__measurement.bbmodel) | — | [seat](age/AGE-F-3-high__seat.bbmodel) |
| AGE-F-6-low |  | [measurement](age/AGE-F-6-low__measurement.bbmodel) | — | [seat](age/AGE-F-6-low__seat.bbmodel) |
| AGE-F-6-center |  | [measurement](age/AGE-F-6-center__measurement.bbmodel) | — | [seat](age/AGE-F-6-center__seat.bbmodel) |
| AGE-F-6-high |  | [measurement](age/AGE-F-6-high__measurement.bbmodel) | — | [seat](age/AGE-F-6-high__seat.bbmodel) |
| AGE-F-10-low |  | [measurement](age/AGE-F-10-low__measurement.bbmodel) | — | [seat](age/AGE-F-10-low__seat.bbmodel) |
| AGE-F-10-center |  | [measurement](age/AGE-F-10-center__measurement.bbmodel) | — | [seat](age/AGE-F-10-center__seat.bbmodel) |
| AGE-F-10-high |  | [measurement](age/AGE-F-10-high__measurement.bbmodel) | — | [seat](age/AGE-F-10-high__seat.bbmodel) |
| AGE-F-13-low |  | [measurement](age/AGE-F-13-low__measurement.bbmodel) | — | [seat](age/AGE-F-13-low__seat.bbmodel) |
| AGE-F-13-center |  | [measurement](age/AGE-F-13-center__measurement.bbmodel) | — | [seat](age/AGE-F-13-center__seat.bbmodel) |
| AGE-F-13-high |  | [measurement](age/AGE-F-13-high__measurement.bbmodel) | — | [seat](age/AGE-F-13-high__seat.bbmodel) |
| AGE-F-16-low |  | [measurement](age/AGE-F-16-low__measurement.bbmodel) | — | [seat](age/AGE-F-16-low__seat.bbmodel) |
| AGE-F-16-center |  | [measurement](age/AGE-F-16-center__measurement.bbmodel) | — | [seat](age/AGE-F-16-center__seat.bbmodel) |
| AGE-F-16-high |  | [measurement](age/AGE-F-16-high__measurement.bbmodel) | — | [seat](age/AGE-F-16-high__seat.bbmodel) |
| AGE-F-16-reference |  | [measurement](age/AGE-F-16-reference__measurement.bbmodel) | — | [seat](age/AGE-F-16-reference__seat.bbmodel) |
| AGE-F-25-low |  | [measurement](age/AGE-F-25-low__measurement.bbmodel) | — | [seat](age/AGE-F-25-low__seat.bbmodel) |
| AGE-F-25-center |  | [measurement](age/AGE-F-25-center__measurement.bbmodel) | — | [seat](age/AGE-F-25-center__seat.bbmodel) |
| AGE-F-25-high |  | [measurement](age/AGE-F-25-high__measurement.bbmodel) | — | [seat](age/AGE-F-25-high__seat.bbmodel) |
| AGE-F-25-reference |  | [measurement](age/AGE-F-25-reference__measurement.bbmodel) | — | [seat](age/AGE-F-25-reference__seat.bbmodel) |
| AGE-F-70-low |  | [measurement](age/AGE-F-70-low__measurement.bbmodel) | — | [seat](age/AGE-F-70-low__seat.bbmodel) |
| AGE-F-70-center |  | [measurement](age/AGE-F-70-center__measurement.bbmodel) | — | [seat](age/AGE-F-70-center__seat.bbmodel) |
| AGE-F-70-high |  | [measurement](age/AGE-F-70-high__measurement.bbmodel) | — | [seat](age/AGE-F-70-high__seat.bbmodel) |
| AGE-F-70-reference |  | [measurement](age/AGE-F-70-reference__measurement.bbmodel) | — | [seat](age/AGE-F-70-reference__seat.bbmodel) |

## 静止38姿勢

姿勢は[原本・測定・監査の台帳](../data/postures.json)と[姿勢設計](../posture-design.md)に結ぶ。標準女性の身構えだけ、追加の腕開き2°を明示した候補である。

| ID | 原本 | 判定 |
|---|---|---|
| posture-M-standard-natural | [posture-M-standard-natural.bbmodel](../../body-r3/models/posture-M-standard-natural.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-standard-upright | [posture-M-standard-upright.bbmodel](../../body-r3/models/posture-M-standard-upright.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-standard-forward | [posture-M-standard-forward.bbmodel](../../body-r3/models/posture-M-standard-forward.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-standard-imposing | [posture-M-standard-imposing.bbmodel](../../body-r3/models/posture-M-standard-imposing.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-standard-weight_shift | [posture-M-standard-weight_shift.bbmodel](../../body-r3/models/posture-M-standard-weight_shift.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-standard-braced | [posture-M-standard-braced.bbmodel](../../body-r3/models/posture-M-standard-braced.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-lean-natural | [posture-M-lean-natural.bbmodel](../../body-r3/models/posture-M-lean-natural.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-lean-upright | [posture-M-lean-upright.bbmodel](../../body-r3/models/posture-M-lean-upright.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-lean-forward | [posture-M-lean-forward.bbmodel](../../body-r3/models/posture-M-lean-forward.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-lean-imposing | [posture-M-lean-imposing.bbmodel](../../body-r3/models/posture-M-lean-imposing.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-lean-weight_shift | [posture-M-lean-weight_shift.bbmodel](../../body-r3/models/posture-M-lean-weight_shift.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-lean-braced | [posture-M-lean-braced.bbmodel](../../body-r3/models/posture-M-lean-braced.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-flesh-high-natural | [posture-M-flesh-high-natural.bbmodel](../../body-r3/models/posture-M-flesh-high-natural.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-flesh-high-upright | [posture-M-flesh-high-upright.bbmodel](../../body-r3/models/posture-M-flesh-high-upright.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-flesh-high-forward | [posture-M-flesh-high-forward.bbmodel](../../body-r3/models/posture-M-flesh-high-forward.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-flesh-high-imposing | [posture-M-flesh-high-imposing.bbmodel](../../body-r3/models/posture-M-flesh-high-imposing.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-flesh-high-weight_shift | [posture-M-flesh-high-weight_shift.bbmodel](../../body-r3/models/posture-M-flesh-high-weight_shift.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-M-flesh-high-braced | [posture-M-flesh-high-braced.bbmodel](../../body-r3/models/posture-M-flesh-high-braced.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-standard-natural | [posture-F-standard-natural.bbmodel](postures/posture-F-standard-natural.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-standard-upright | [posture-F-standard-upright.bbmodel](postures/posture-F-standard-upright.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-standard-forward | [posture-F-standard-forward.bbmodel](postures/posture-F-standard-forward.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-standard-imposing | [posture-F-standard-imposing.bbmodel](postures/posture-F-standard-imposing.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-standard-weight_shift | [posture-F-standard-weight_shift.bbmodel](postures/posture-F-standard-weight_shift.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-standard-braced | [posture-F-standard-braced.bbmodel](postures/posture-F-standard-braced.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-lean-natural | [posture-F-lean-natural.bbmodel](postures/posture-F-lean-natural.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-lean-upright | [posture-F-lean-upright.bbmodel](postures/posture-F-lean-upright.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-lean-forward | [posture-F-lean-forward.bbmodel](postures/posture-F-lean-forward.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-lean-imposing | [posture-F-lean-imposing.bbmodel](postures/posture-F-lean-imposing.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-lean-weight_shift | [posture-F-lean-weight_shift.bbmodel](postures/posture-F-lean-weight_shift.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-lean-braced | [posture-F-lean-braced.bbmodel](postures/posture-F-lean-braced.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-flesh-high-natural | [posture-F-flesh-high-natural.bbmodel](postures/posture-F-flesh-high-natural.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-flesh-high-upright | [posture-F-flesh-high-upright.bbmodel](postures/posture-F-flesh-high-upright.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-flesh-high-forward | [posture-F-flesh-high-forward.bbmodel](postures/posture-F-flesh-high-forward.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-flesh-high-imposing | [posture-F-flesh-high-imposing.bbmodel](postures/posture-F-flesh-high-imposing.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-flesh-high-weight_shift | [posture-F-flesh-high-weight_shift.bbmodel](postures/posture-F-flesh-high-weight_shift.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-flesh-high-braced | [posture-F-flesh-high-braced.bbmodel](postures/posture-F-flesh-high-braced.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-thinlean-v09-recheck-forward | [posture-F-thinlean-v09-recheck-forward.bbmodel](postures/posture-F-thinlean-v09-recheck-forward.bbmodel) | 静止数値PASS・外観レビュー待ち |
| posture-F-thinlean-v09-recheck-braced | [posture-F-thinlean-v09-recheck-braced.bbmodel](postures/posture-F-thinlean-v09-recheck-braced.bbmodel) | 静止数値PASS・外観レビュー待ち |

## UV診断と不許容例

[UVの8診断原本](../data/uv-diagnostics.json)はチェック柄と1px線の検査表示。肌の描き込み原本ではない。

不許容の入力は [胸の3例](../data/bust-rejected-inputs.json)、[低身長の1例](../data/age-rejected-example.json)、[標準身構えの修正前](../data/posture-first-failure.json)で理由と原本を確認する。候補の一覧と配布用270原本へは含めない。

## 形式

`.bbmodel` はGeneric Modelの保存JSON。画像を内蔵し、面ごとのUVを保存。Blockbench実アプリでの開閉・再保存を実施したという意味ではなく、保存JSONの独立再読込と全頂点・面UV・画像・ハッシュを照合した。
