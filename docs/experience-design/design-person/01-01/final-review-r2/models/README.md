# R2 編集原本索引

**112測定ケース・64静止姿勢。候補/静止334原本＋UV診断8原本＝342原本。正式採用なし。**
不成立9原本は別のZIPへ分ける。実アプリの開く・別名保存・再読込は未実施で、最終レビュー完成の必須ゲートを残す。

[レビュー索引](../README.md) ／ [候補・UV原本ZIP](../editable-models.zip) ／ [不成立診断ZIP](../rejected-diagnostics.zip) ／ [再現入口](../package-README.md)

[112ケースの入力](../data/input-parameters-combined.csv) ／ [測定CSV](../data/measurements-combined.csv) ／ [完全精度JSON](../data/measurements-combined.json) ／ [部位寸法CSV.gz](../data/part-dimensions-combined.csv.gz) ／ [UV面CSV.gz](../data/uv-faces-combined.csv.gz) ／ [原本ハッシュ台帳](../data/model-manifest.json)

大きな部位寸法表とUV面表の正本はgzip。値を変えず圧縮しており、候補ZIP内には同じ内容の平文CSVも添える。112ケースの測定CSVは平文のまま。

## 112ケースの原本

同じIDの入力・寸法・原本を結ぶ。継承原本は参照先を維持し、新しいモデルを作り直していない。

| ID | 入力群 | 継承/追加 | 測定 | T | 座位/仰臥 |
|---|---|---|---|---|---|
| M-standard | body | R1継承 | [measurement](../../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_relaxed_down_plain_v16.bbmodel) | [T](../../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_open_plain_v16.bbmodel) | [seat](../../body-r1/models/M-standard__seat.bbmodel) |
| M-lean | body | R1継承 | [measurement](../../body-r3/models/M-lean__measurement.bbmodel) | [T](../../body-r3/models/M-lean__T.bbmodel) | [seat](../../body-r3/models/M-lean__seat.bbmodel) |
| M-flesh-high | body | R1継承 | [measurement](../../body-r3/models/M-flesh-high__measurement.bbmodel) | [T](../../body-r3/models/M-flesh-high__T.bbmodel) | [seat](../../body-r3/models/M-flesh-high__seat.bbmodel) |
| F-standard | body | R1継承 | [measurement](../../final-review-r1/models/F-standard__measurement.bbmodel) | [T](../../final-review-r1/models/F-standard__T.bbmodel) | [seat](../../final-review-r1/models/F-standard__seat.bbmodel) |
| F-lean | body | R1継承 | [measurement](../../final-review-r1/models/F-lean__measurement.bbmodel) | [T](../../final-review-r1/models/F-lean__T.bbmodel) | [seat](../../final-review-r1/models/F-lean__seat.bbmodel) |
| F-flesh-high | body | R1継承 | [measurement](../../final-review-r1/models/F-flesh-high__measurement.bbmodel) | [T](../../final-review-r1/models/F-flesh-high__T.bbmodel) | [seat](../../final-review-r1/models/F-flesh-high__seat.bbmodel) |
| M-muscle-low | mass | R1継承 | [measurement](../../body-r3/models/M-muscle-low__measurement.bbmodel) | [T](../../body-r3/models/M-muscle-low__T.bbmodel) | [seat](../../body-r3/models/M-muscle-low__seat.bbmodel) |
| M-muscle-high | mass | R1継承 | [measurement](../../body-r3/models/M-muscle-high__measurement.bbmodel) | [T](../../body-r3/models/M-muscle-high__T.bbmodel) | [seat](../../body-r3/models/M-muscle-high__seat.bbmodel) |
| M-flesh-low | mass | R1継承 | [measurement](../../body-r3/models/M-flesh-low__measurement.bbmodel) | [T](../../body-r3/models/M-flesh-low__T.bbmodel) | [seat](../../body-r3/models/M-flesh-low__seat.bbmodel) |
| M-mass-ll | mass | R1継承 | [measurement](../../body-r3/models/M-mass-ll__measurement.bbmodel) | [T](../../body-r3/models/M-mass-ll__T.bbmodel) | [seat](../../body-r3/models/M-mass-ll__seat.bbmodel) |
| M-mass-hh | mass | R1継承 | [measurement](../../body-r3/models/M-mass-hh__measurement.bbmodel) | [T](../../body-r3/models/M-mass-hh__T.bbmodel) | [seat](../../body-r3/models/M-mass-hh__seat.bbmodel) |
| F-muscle-low | mass | R1継承 | [measurement](../../final-review-r1/models/F-muscle-low__measurement.bbmodel) | [T](../../final-review-r1/models/F-muscle-low__T.bbmodel) | [seat](../../final-review-r1/models/F-muscle-low__seat.bbmodel) |
| F-muscle-high | mass | R1継承 | [measurement](../../final-review-r1/models/F-muscle-high__measurement.bbmodel) | [T](../../final-review-r1/models/F-muscle-high__T.bbmodel) | [seat](../../final-review-r1/models/F-muscle-high__seat.bbmodel) |
| F-flesh-low | mass | R1継承 | [measurement](../../final-review-r1/models/F-flesh-low__measurement.bbmodel) | [T](../../final-review-r1/models/F-flesh-low__T.bbmodel) | [seat](../../final-review-r1/models/F-flesh-low__seat.bbmodel) |
| F-mass-ll | mass | R1継承 | [measurement](../../final-review-r1/models/F-mass-ll__measurement.bbmodel) | [T](../../final-review-r1/models/F-mass-ll__T.bbmodel) | [seat](../../final-review-r1/models/F-mass-ll__seat.bbmodel) |
| F-mass-hh | mass | R1継承 | [measurement](../../final-review-r1/models/F-mass-hh__measurement.bbmodel) | [T](../../final-review-r1/models/F-mass-hh__T.bbmodel) | [seat](../../final-review-r1/models/F-mass-hh__seat.bbmodel) |
| F-control-standard | mass | R1継承 | [measurement](../../final-review-r1/models/F-control-standard__measurement.bbmodel) | [T](../../final-review-r1/models/F-control-standard__T.bbmodel) | [seat](../../final-review-r1/models/F-control-standard__seat.bbmodel) |
| F-control-flesh-high | mass | R1継承 | [measurement](../../final-review-r1/models/F-control-flesh-high__measurement.bbmodel) | [T](../../final-review-r1/models/F-control-flesh-high__T.bbmodel) | [seat](../../final-review-r1/models/F-control-flesh-high__seat.bbmodel) |
| R5-M-wave | skeleton | R1継承 | [measurement](../../body-r5/models/R5-M-wave__measurement.bbmodel) | [T](../../body-r5/models/R5-M-wave__T.bbmodel) | [seat](../../body-r5/models/R5-M-wave__seat.bbmodel) |
| R5-M-straight | skeleton | R1継承 | [measurement](../../body-r5/models/R5-M-straight__measurement.bbmodel) | [T](../../body-r5/models/R5-M-straight__T.bbmodel) | [seat](../../body-r5/models/R5-M-straight__seat.bbmodel) |
| R5-M-natural | skeleton | R1継承 | [measurement](../../body-r5/models/R5-M-natural__measurement.bbmodel) | [T](../../body-r5/models/R5-M-natural__T.bbmodel) | [seat](../../body-r5/models/R5-M-natural__seat.bbmodel) |
| R5-F-wave | skeleton | R1継承 | [measurement](../../final-review-r1/models/R5-F-wave__measurement.bbmodel) | [T](../../final-review-r1/models/R5-F-wave__T.bbmodel) | [seat](../../final-review-r1/models/R5-F-wave__seat.bbmodel) |
| R5-F-straight | skeleton | R1継承 | [measurement](../../final-review-r1/models/R5-F-straight__measurement.bbmodel) | [T](../../final-review-r1/models/R5-F-straight__T.bbmodel) | [seat](../../final-review-r1/models/R5-F-straight__seat.bbmodel) |
| R5-F-natural | skeleton | R1継承 | [measurement](../../final-review-r1/models/R5-F-natural__measurement.bbmodel) | [T](../../final-review-r1/models/R5-F-natural__T.bbmodel) | [seat](../../final-review-r1/models/R5-F-natural__seat.bbmodel) |
| F-cube-small | bust | R1継承 | [measurement](../../final-review-r1/models/F-cube-small__measurement.bbmodel) | [T](../../final-review-r1/models/F-cube-small__T.bbmodel) | [seat](../../final-review-r1/models/F-cube-small__seat.bbmodel) |
| F-cube-small-mid | bust | R1継承 | [measurement](../../final-review-r1/models/F-cube-small-mid__measurement.bbmodel) | [T](../../final-review-r1/models/F-cube-small-mid__T.bbmodel) | [seat](../../final-review-r1/models/F-cube-small-mid__seat.bbmodel) |
| F-cube-large-mid | bust | R1継承 | [measurement](../../final-review-r1/models/F-cube-large-mid__measurement.bbmodel) | [T](../../final-review-r1/models/F-cube-large-mid__T.bbmodel) | [seat](../../final-review-r1/models/F-cube-large-mid__seat.bbmodel) |
| F-cube-large | bust | R1継承 | [measurement](../../final-review-r1/models/F-cube-large__measurement.bbmodel) | [T](../../final-review-r1/models/F-cube-large__T.bbmodel) | [seat](../../final-review-r1/models/F-cube-large__seat.bbmodel) |
| F-lean-cube-small | bust-combination | R1継承 | [measurement](../../final-review-r1/models/F-lean-cube-small__measurement.bbmodel) | [T](../../final-review-r1/models/F-lean-cube-small__T.bbmodel) | [seat](../../final-review-r1/models/F-lean-cube-small__seat.bbmodel) |
| F-lean-cube-middle | bust-combination | R1継承 | [measurement](../../final-review-r1/models/F-lean-cube-middle__measurement.bbmodel) | [T](../../final-review-r1/models/F-lean-cube-middle__T.bbmodel) | [seat](../../final-review-r1/models/F-lean-cube-middle__seat.bbmodel) |
| F-lean-cube-large | bust-combination | R1継承 | [measurement](../../final-review-r1/models/F-lean-cube-large__measurement.bbmodel) | [T](../../final-review-r1/models/F-lean-cube-large__T.bbmodel) | [seat](../../final-review-r1/models/F-lean-cube-large__seat.bbmodel) |
| F-thorax-low-cube-small | bust-combination | R1継承 | [measurement](../../final-review-r1/models/F-thorax-low-cube-small__measurement.bbmodel) | [T](../../final-review-r1/models/F-thorax-low-cube-small__T.bbmodel) | [seat](../../final-review-r1/models/F-thorax-low-cube-small__seat.bbmodel) |
| F-thorax-low-cube-middle | bust-combination | R1継承 | [measurement](../../final-review-r1/models/F-thorax-low-cube-middle__measurement.bbmodel) | [T](../../final-review-r1/models/F-thorax-low-cube-middle__T.bbmodel) | [seat](../../final-review-r1/models/F-thorax-low-cube-middle__seat.bbmodel) |
| F-thorax-low-cube-large | bust-combination | R1継承 | [measurement](../../final-review-r1/models/F-thorax-low-cube-large__measurement.bbmodel) | [T](../../final-review-r1/models/F-thorax-low-cube-large__T.bbmodel) | [seat](../../final-review-r1/models/F-thorax-low-cube-large__seat.bbmodel) |
| F-thinlean | combined-limit | R1継承 | [measurement](../../final-review-r1/models/F-thinlean__measurement.bbmodel) | [T](../../final-review-r1/models/F-thinlean__T.bbmodel) | [seat](../../final-review-r1/models/F-thinlean__seat.bbmodel) |
| F-cube-opening-6 | bust-opening | R1継承 | [measurement](../../final-review-r1/models/F-cube-opening-6__measurement.bbmodel) | [T](../../final-review-r1/models/F-cube-opening-6__T.bbmodel) | [seat](../../final-review-r1/models/F-cube-opening-6__seat.bbmodel) |
| F-cube-opening-10 | bust-opening | R1継承 | [measurement](../../final-review-r1/models/F-cube-opening-10__measurement.bbmodel) | [T](../../final-review-r1/models/F-cube-opening-10__T.bbmodel) | [seat](../../final-review-r1/models/F-cube-opening-10__seat.bbmodel) |
| M-belly-0p5 | belly | R1継承 | [measurement](../../final-review-r1/models/M-belly-0p5__measurement.bbmodel) | [T](../../final-review-r1/models/M-belly-0p5__T.bbmodel) | [seat](../../final-review-r1/models/M-belly-0p5__seat.bbmodel) |
| M-belly-1p0 | belly | R1継承 | [measurement](../../final-review-r1/models/M-belly-1p0__measurement.bbmodel) | [T](../../final-review-r1/models/M-belly-1p0__T.bbmodel) | [seat](../../final-review-r1/models/M-belly-1p0__seat.bbmodel) |
| F-belly-0p5 | belly | R1継承 | [measurement](../../final-review-r1/models/F-belly-0p5__measurement.bbmodel) | [T](../../final-review-r1/models/F-belly-0p5__T.bbmodel) | [seat](../../final-review-r1/models/F-belly-0p5__seat.bbmodel) |
| F-belly-1p0 | belly | R1継承 | [measurement](../../final-review-r1/models/F-belly-1p0__measurement.bbmodel) | [T](../../final-review-r1/models/F-belly-1p0__T.bbmodel) | [seat](../../final-review-r1/models/F-belly-1p0__seat.bbmodel) |
| AGE-M-0p5-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-0p5-low__measurement.bbmodel) | — | [supine](../../final-review-r1/models/age/AGE-M-0p5-low__supine.bbmodel) |
| AGE-M-0p5-center | same-age-height | R1継承 | [measurement](../../body-r1/models/M-age-0p5__measurement.bbmodel) | — | [supine](../../body-r1/models/M-age-0p5__supine.bbmodel) |
| AGE-M-0p5-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-0p5-high__measurement.bbmodel) | — | [supine](../../final-review-r1/models/age/AGE-M-0p5-high__supine.bbmodel) |
| AGE-M-3-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-3-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-M-3-low__seat.bbmodel) |
| AGE-M-3-center | same-age-height | R1継承 | [measurement](../../body-r1/models/M-age-3__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-3__seat.bbmodel) |
| AGE-M-3-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-3-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-M-3-high__seat.bbmodel) |
| AGE-M-6-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-6-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-M-6-low__seat.bbmodel) |
| AGE-M-6-center | same-age-height | R1継承 | [measurement](../../body-r1/models/M-age-6__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-6__seat.bbmodel) |
| AGE-M-6-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-6-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-M-6-high__seat.bbmodel) |
| AGE-M-10-low | same-age-height | R1継承 | [measurement](../../body-r1/models/M-age-10-low__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-10-low__seat.bbmodel) |
| AGE-M-10-center | same-age-height | R1継承 | [measurement](../../body-r1/models/M-age-10__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-10__seat.bbmodel) |
| AGE-M-10-high | same-age-height | R1継承 | [measurement](../../body-r1/models/M-age-10-high__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-10-high__seat.bbmodel) |
| AGE-M-13-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-13-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-M-13-low__seat.bbmodel) |
| AGE-M-13-center | same-age-height | R1継承 | [measurement](../../body-r1/models/M-age-13__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-13__seat.bbmodel) |
| AGE-M-13-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-13-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-M-13-high__seat.bbmodel) |
| AGE-M-16-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-16-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-M-16-low__seat.bbmodel) |
| AGE-M-16-center | same-age-height | R1継承 | [measurement](../../body-r1/models/M-age-16__measurement.bbmodel) | — | [seat](../../body-r1/models/M-age-16__seat.bbmodel) |
| AGE-M-16-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-16-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-M-16-high__seat.bbmodel) |
| AGE-M-25-low | same-age-height | R1継承 | [measurement](../../body-r1/models/M-height-low__measurement.bbmodel) | — | [seat](../../body-r1/models/M-height-low__seat.bbmodel) |
| AGE-M-25-center | same-age-height | R1継承 | [measurement](../../body-r1/models/M-standard__measurement.bbmodel) | — | [seat](../../body-r1/models/M-standard__seat.bbmodel) |
| AGE-M-25-high | same-age-height | R1継承 | [measurement](../../body-r1/models/M-height-high__measurement.bbmodel) | — | [seat](../../body-r1/models/M-height-high__seat.bbmodel) |
| AGE-M-70-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-70-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-M-70-low__seat.bbmodel) |
| AGE-M-70-center | same-age-height | R1継承 | [measurement](../../body-r3/models/M-age-70__measurement.bbmodel) | — | [seat](../../body-r3/models/M-age-70__seat.bbmodel) |
| AGE-M-70-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-M-70-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-M-70-high__seat.bbmodel) |
| AGE-F-0p5-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-0p5-low__measurement.bbmodel) | — | [supine](../../final-review-r1/models/age/AGE-F-0p5-low__supine.bbmodel) |
| AGE-F-0p5-center | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-0p5-center__measurement.bbmodel) | — | [supine](../../final-review-r1/models/age/AGE-F-0p5-center__supine.bbmodel) |
| AGE-F-0p5-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-0p5-high__measurement.bbmodel) | — | [supine](../../final-review-r1/models/age/AGE-F-0p5-high__supine.bbmodel) |
| AGE-F-3-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-3-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-3-low__seat.bbmodel) |
| AGE-F-3-center | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-3-center__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-3-center__seat.bbmodel) |
| AGE-F-3-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-3-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-3-high__seat.bbmodel) |
| AGE-F-6-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-6-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-6-low__seat.bbmodel) |
| AGE-F-6-center | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-6-center__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-6-center__seat.bbmodel) |
| AGE-F-6-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-6-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-6-high__seat.bbmodel) |
| AGE-F-10-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-10-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-10-low__seat.bbmodel) |
| AGE-F-10-center | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-10-center__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-10-center__seat.bbmodel) |
| AGE-F-10-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-10-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-10-high__seat.bbmodel) |
| AGE-F-13-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-13-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-13-low__seat.bbmodel) |
| AGE-F-13-center | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-13-center__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-13-center__seat.bbmodel) |
| AGE-F-13-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-13-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-13-high__seat.bbmodel) |
| AGE-F-16-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-16-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-16-low__seat.bbmodel) |
| AGE-F-16-center | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-16-center__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-16-center__seat.bbmodel) |
| AGE-F-16-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-16-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-16-high__seat.bbmodel) |
| AGE-F-16-reference | age-reference | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-16-reference__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-16-reference__seat.bbmodel) |
| AGE-F-25-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-25-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-25-low__seat.bbmodel) |
| AGE-F-25-center | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-25-center__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-25-center__seat.bbmodel) |
| AGE-F-25-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-25-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-25-high__seat.bbmodel) |
| AGE-F-25-reference | age-reference | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-25-reference__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-25-reference__seat.bbmodel) |
| AGE-F-70-low | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-70-low__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-70-low__seat.bbmodel) |
| AGE-F-70-center | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-70-center__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-70-center__seat.bbmodel) |
| AGE-F-70-high | same-age-height | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-70-high__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-70-high__seat.bbmodel) |
| AGE-F-70-reference | age-reference | R1継承 | [measurement](../../final-review-r1/models/age/AGE-F-70-reference__measurement.bbmodel) | — | [seat](../../final-review-r1/models/age/AGE-F-70-reference__seat.bbmodel) |
| bust-s220-face60 | same_size_orientation | R2追加 | [measurement](bust-s220-face60__measurement.bbmodel) | [T](bust-s220-face60__T.bbmodel) | [seat](bust-s220-face60__seat.bbmodel) |
| bust-s180-fixed-direction | same_orientation_size | R2追加 | [measurement](bust-s180-fixed-direction__measurement.bbmodel) | [T](bust-s180-fixed-direction__T.bbmodel) | [seat](bust-s180-fixed-direction__seat.bbmodel) |
| bust-s250-fixed-direction | same_orientation_size | R2追加 | [measurement](bust-s250-fixed-direction__measurement.bbmodel) | [T](bust-s250-fixed-direction__T.bbmodel) | [seat](bust-s250-fixed-direction__seat.bbmodel) |
| bust-low-s280-explicit-face87 | explicit_direction_alternative | R2追加 | [measurement](bust-low-s280-explicit-face87__measurement.bbmodel) | [T](bust-low-s280-explicit-face87__T.bbmodel) | [seat](bust-low-s280-explicit-face87__seat.bbmodel) |
| bust-thin-s280-explicit-opening0p5 | explicit_direction_alternative | R2追加 | [measurement](bust-thin-s280-explicit-opening0p5__measurement.bbmodel) | [T](bust-thin-s280-explicit-opening0p5__T.bbmodel) | [seat](bust-thin-s280-explicit-opening0p5__seat.bbmodel) |
| bust-s290-volume-comparison | volume_not_prominence | R2追加 | [measurement](bust-s290-volume-comparison__measurement.bbmodel) | [T](bust-s290-volume-comparison__T.bbmodel) | [seat](bust-s290-volume-comparison__seat.bbmodel) |
| age-M-6-low-lean | age_height_composition | R2追加 | [measurement](age-M-6-low-lean__measurement.bbmodel) | — | [seat](age-M-6-low-lean__seat.bbmodel) |
| age-M-6-high-mass | age_height_composition | R2追加 | [measurement](age-M-6-high-mass__measurement.bbmodel) | — | [seat](age-M-6-high-mass__seat.bbmodel) |
| age-M-16-low-lean | age_height_composition | R2追加 | [measurement](age-M-16-low-lean__measurement.bbmodel) | — | [seat](age-M-16-low-lean__seat.bbmodel) |
| age-M-16-high-mass | age_height_composition | R2追加 | [measurement](age-M-16-high-mass__measurement.bbmodel) | — | [seat](age-M-16-high-mass__seat.bbmodel) |
| age-M-70-low-lean | age_height_composition | R2追加 | [measurement](age-M-70-low-lean__measurement.bbmodel) | — | [seat](age-M-70-low-lean__seat.bbmodel) |
| age-M-70-high-mass | age_height_composition | R2追加 | [measurement](age-M-70-high-mass__measurement.bbmodel) | — | [seat](age-M-70-high-mass__seat.bbmodel) |
| age-F-6-low-lean | age_height_composition | R2追加 | [measurement](age-F-6-low-lean__measurement.bbmodel) | — | [seat](age-F-6-low-lean__seat.bbmodel) |
| age-F-6-high-mass | age_height_composition | R2追加 | [measurement](age-F-6-high-mass__measurement.bbmodel) | — | [seat](age-F-6-high-mass__seat.bbmodel) |
| age-F-16-low-lean | age_height_composition | R2追加 | [measurement](age-F-16-low-lean__measurement.bbmodel) | — | [seat](age-F-16-low-lean__seat.bbmodel) |
| age-F-16-high-mass | age_height_composition | R2追加 | [measurement](age-F-16-high-mass__measurement.bbmodel) | — | [seat](age-F-16-high-mass__seat.bbmodel) |
| age-F-70-low-lean | age_height_composition | R2追加 | [measurement](age-F-70-low-lean__measurement.bbmodel) | — | [seat](age-F-70-low-lean__seat.bbmodel) |
| age-F-70-high-mass | age_height_composition | R2追加 | [measurement](age-F-70-high-mass__measurement.bbmodel) | — | [seat](age-F-70-high-mass__seat.bbmodel) |
| age-M-16-low-lean-skeleton-end | age_height_composition_skeleton | R2追加 | [measurement](age-M-16-low-lean-skeleton-end__measurement.bbmodel) | — | [seat](age-M-16-low-lean-skeleton-end__seat.bbmodel) |
| age-M-70-high-mass-skeleton-end | age_height_composition_skeleton | R2追加 | [measurement](age-M-70-high-mass-skeleton-end__measurement.bbmodel) | — | [seat](age-M-70-high-mass-skeleton-end__seat.bbmodel) |

## 64静止姿勢

支持足と床、視線、胸と腕の静止交差は保存した有限姿勢の検査。動作中の接触へ広げない。入力と元身体のハッシュは [姿勢台帳](../data/postures-combined.json) を参照。

| ID | 元体格 | 継承/追加 | 原本 | 判定範囲 |
|---|---|---|---|---|
| posture-M-standard-natural | standard | R1継承 | [posture-M-standard-natural.bbmodel](../../body-r3/models/posture-M-standard-natural.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-standard-upright | standard | R1継承 | [posture-M-standard-upright.bbmodel](../../body-r3/models/posture-M-standard-upright.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-standard-forward | standard | R1継承 | [posture-M-standard-forward.bbmodel](../../body-r3/models/posture-M-standard-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-standard-imposing | standard | R1継承 | [posture-M-standard-imposing.bbmodel](../../body-r3/models/posture-M-standard-imposing.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-standard-weight_shift | standard | R1継承 | [posture-M-standard-weight_shift.bbmodel](../../body-r3/models/posture-M-standard-weight_shift.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-standard-braced | standard | R1継承 | [posture-M-standard-braced.bbmodel](../../body-r3/models/posture-M-standard-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-lean-natural | lean | R1継承 | [posture-M-lean-natural.bbmodel](../../body-r3/models/posture-M-lean-natural.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-lean-upright | lean | R1継承 | [posture-M-lean-upright.bbmodel](../../body-r3/models/posture-M-lean-upright.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-lean-forward | lean | R1継承 | [posture-M-lean-forward.bbmodel](../../body-r3/models/posture-M-lean-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-lean-imposing | lean | R1継承 | [posture-M-lean-imposing.bbmodel](../../body-r3/models/posture-M-lean-imposing.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-lean-weight_shift | lean | R1継承 | [posture-M-lean-weight_shift.bbmodel](../../body-r3/models/posture-M-lean-weight_shift.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-lean-braced | lean | R1継承 | [posture-M-lean-braced.bbmodel](../../body-r3/models/posture-M-lean-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-flesh-high-natural | flesh-high | R1継承 | [posture-M-flesh-high-natural.bbmodel](../../body-r3/models/posture-M-flesh-high-natural.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-flesh-high-upright | flesh-high | R1継承 | [posture-M-flesh-high-upright.bbmodel](../../body-r3/models/posture-M-flesh-high-upright.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-flesh-high-forward | flesh-high | R1継承 | [posture-M-flesh-high-forward.bbmodel](../../body-r3/models/posture-M-flesh-high-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-flesh-high-imposing | flesh-high | R1継承 | [posture-M-flesh-high-imposing.bbmodel](../../body-r3/models/posture-M-flesh-high-imposing.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-flesh-high-weight_shift | flesh-high | R1継承 | [posture-M-flesh-high-weight_shift.bbmodel](../../body-r3/models/posture-M-flesh-high-weight_shift.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-M-flesh-high-braced | flesh-high | R1継承 | [posture-M-flesh-high-braced.bbmodel](../../body-r3/models/posture-M-flesh-high-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-standard-natural | standard | R1継承 | [posture-F-standard-natural.bbmodel](../../final-review-r1/models/postures/posture-F-standard-natural.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-standard-upright | standard | R1継承 | [posture-F-standard-upright.bbmodel](../../final-review-r1/models/postures/posture-F-standard-upright.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-standard-forward | standard | R1継承 | [posture-F-standard-forward.bbmodel](../../final-review-r1/models/postures/posture-F-standard-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-standard-imposing | standard | R1継承 | [posture-F-standard-imposing.bbmodel](../../final-review-r1/models/postures/posture-F-standard-imposing.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-standard-weight_shift | standard | R1継承 | [posture-F-standard-weight_shift.bbmodel](../../final-review-r1/models/postures/posture-F-standard-weight_shift.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-standard-braced | standard | R1継承 | [posture-F-standard-braced.bbmodel](../../final-review-r1/models/postures/posture-F-standard-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-lean-natural | lean | R1継承 | [posture-F-lean-natural.bbmodel](../../final-review-r1/models/postures/posture-F-lean-natural.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-lean-upright | lean | R1継承 | [posture-F-lean-upright.bbmodel](../../final-review-r1/models/postures/posture-F-lean-upright.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-lean-forward | lean | R1継承 | [posture-F-lean-forward.bbmodel](../../final-review-r1/models/postures/posture-F-lean-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-lean-imposing | lean | R1継承 | [posture-F-lean-imposing.bbmodel](../../final-review-r1/models/postures/posture-F-lean-imposing.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-lean-weight_shift | lean | R1継承 | [posture-F-lean-weight_shift.bbmodel](../../final-review-r1/models/postures/posture-F-lean-weight_shift.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-lean-braced | lean | R1継承 | [posture-F-lean-braced.bbmodel](../../final-review-r1/models/postures/posture-F-lean-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-flesh-high-natural | flesh-high | R1継承 | [posture-F-flesh-high-natural.bbmodel](../../final-review-r1/models/postures/posture-F-flesh-high-natural.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-flesh-high-upright | flesh-high | R1継承 | [posture-F-flesh-high-upright.bbmodel](../../final-review-r1/models/postures/posture-F-flesh-high-upright.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-flesh-high-forward | flesh-high | R1継承 | [posture-F-flesh-high-forward.bbmodel](../../final-review-r1/models/postures/posture-F-flesh-high-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-flesh-high-imposing | flesh-high | R1継承 | [posture-F-flesh-high-imposing.bbmodel](../../final-review-r1/models/postures/posture-F-flesh-high-imposing.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-flesh-high-weight_shift | flesh-high | R1継承 | [posture-F-flesh-high-weight_shift.bbmodel](../../final-review-r1/models/postures/posture-F-flesh-high-weight_shift.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-flesh-high-braced | flesh-high | R1継承 | [posture-F-flesh-high-braced.bbmodel](../../final-review-r1/models/postures/posture-F-flesh-high-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-thinlean-v09-recheck-forward | thinlean-edge-positive | R1継承 | [posture-F-thinlean-v09-recheck-forward.bbmodel](../../final-review-r1/models/postures/posture-F-thinlean-v09-recheck-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-F-thinlean-v09-recheck-braced | thinlean-edge-positive | R1継承 | [posture-F-thinlean-v09-recheck-braced.bbmodel](../../final-review-r1/models/postures/posture-F-thinlean-v09-recheck-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s220-face60-forward | bust-s220-face60 | R2追加 | [posture-bust-s220-face60-forward.bbmodel](posture-bust-s220-face60-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s220-face60-braced | bust-s220-face60 | R2追加 | [posture-bust-s220-face60-braced.bbmodel](posture-bust-s220-face60-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s220-face80-forward | F-cube-small | R2追加 | [posture-bust-s220-face80-forward.bbmodel](posture-bust-s220-face80-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s220-face80-braced | F-cube-small | R2追加 | [posture-bust-s220-face80-braced.bbmodel](posture-bust-s220-face80-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s180-fixed-direction-forward | bust-s180-fixed-direction | R2追加 | [posture-bust-s180-fixed-direction-forward.bbmodel](posture-bust-s180-fixed-direction-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s180-fixed-direction-braced | bust-s180-fixed-direction | R2追加 | [posture-bust-s180-fixed-direction-braced.bbmodel](posture-bust-s180-fixed-direction-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s250-fixed-direction-forward | bust-s250-fixed-direction | R2追加 | [posture-bust-s250-fixed-direction-forward.bbmodel](posture-bust-s250-fixed-direction-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s250-fixed-direction-braced | bust-s250-fixed-direction | R2追加 | [posture-bust-s250-fixed-direction-braced.bbmodel](posture-bust-s250-fixed-direction-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-low-s280-explicit-face87-natural | bust-low-s280-explicit-face87 | R2追加 | [posture-bust-low-s280-explicit-face87-natural.bbmodel](posture-bust-low-s280-explicit-face87-natural.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-low-s280-explicit-face87-upright | bust-low-s280-explicit-face87 | R2追加 | [posture-bust-low-s280-explicit-face87-upright.bbmodel](posture-bust-low-s280-explicit-face87-upright.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-low-s280-explicit-face87-forward | bust-low-s280-explicit-face87 | R2追加 | [posture-bust-low-s280-explicit-face87-forward.bbmodel](posture-bust-low-s280-explicit-face87-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-low-s280-explicit-face87-imposing | bust-low-s280-explicit-face87 | R2追加 | [posture-bust-low-s280-explicit-face87-imposing.bbmodel](posture-bust-low-s280-explicit-face87-imposing.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-low-s280-explicit-face87-weight_shift | bust-low-s280-explicit-face87 | R2追加 | [posture-bust-low-s280-explicit-face87-weight_shift.bbmodel](posture-bust-low-s280-explicit-face87-weight_shift.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-low-s280-explicit-face87-braced | bust-low-s280-explicit-face87 | R2追加 | [posture-bust-low-s280-explicit-face87-braced.bbmodel](posture-bust-low-s280-explicit-face87-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-thin-s280-explicit-opening0p5-natural | bust-thin-s280-explicit-opening0p5 | R2追加 | [posture-bust-thin-s280-explicit-opening0p5-natural.bbmodel](posture-bust-thin-s280-explicit-opening0p5-natural.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-thin-s280-explicit-opening0p5-upright | bust-thin-s280-explicit-opening0p5 | R2追加 | [posture-bust-thin-s280-explicit-opening0p5-upright.bbmodel](posture-bust-thin-s280-explicit-opening0p5-upright.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-thin-s280-explicit-opening0p5-forward | bust-thin-s280-explicit-opening0p5 | R2追加 | [posture-bust-thin-s280-explicit-opening0p5-forward.bbmodel](posture-bust-thin-s280-explicit-opening0p5-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-thin-s280-explicit-opening0p5-imposing | bust-thin-s280-explicit-opening0p5 | R2追加 | [posture-bust-thin-s280-explicit-opening0p5-imposing.bbmodel](posture-bust-thin-s280-explicit-opening0p5-imposing.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-thin-s280-explicit-opening0p5-weight_shift | bust-thin-s280-explicit-opening0p5 | R2追加 | [posture-bust-thin-s280-explicit-opening0p5-weight_shift.bbmodel](posture-bust-thin-s280-explicit-opening0p5-weight_shift.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-thin-s280-explicit-opening0p5-braced | bust-thin-s280-explicit-opening0p5 | R2追加 | [posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel](posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s290-volume-comparison-natural | bust-s290-volume-comparison | R2追加 | [posture-bust-s290-volume-comparison-natural.bbmodel](posture-bust-s290-volume-comparison-natural.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s290-volume-comparison-upright | bust-s290-volume-comparison | R2追加 | [posture-bust-s290-volume-comparison-upright.bbmodel](posture-bust-s290-volume-comparison-upright.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s290-volume-comparison-forward | bust-s290-volume-comparison | R2追加 | [posture-bust-s290-volume-comparison-forward.bbmodel](posture-bust-s290-volume-comparison-forward.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s290-volume-comparison-imposing | bust-s290-volume-comparison | R2追加 | [posture-bust-s290-volume-comparison-imposing.bbmodel](posture-bust-s290-volume-comparison-imposing.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s290-volume-comparison-weight_shift | bust-s290-volume-comparison | R2追加 | [posture-bust-s290-volume-comparison-weight_shift.bbmodel](posture-bust-s290-volume-comparison-weight_shift.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |
| posture-bust-s290-volume-comparison-braced | bust-s290-volume-comparison | R2追加 | [posture-bust-s290-volume-comparison-braced.bbmodel](posture-bust-s290-volume-comparison-braced.bbmodel) | 静止数値成立・外観要判断・実アプリ未実施 |

## UV診断8原本

チェック柄・1px線は実UVの確認表示。肌・表情・服の案ではない。

| ID/役割 | 原本 |
|---|---|
| uv:F-cube-large-checker | [F-cube-large__checker.bbmodel](../../final-review-r1/models/uv/F-cube-large__checker.bbmodel) |
| uv:F-cube-large-line | [F-cube-large__line.bbmodel](../../final-review-r1/models/uv/F-cube-large__line.bbmodel) |
| uv:F-cube-small-checker | [F-cube-small__checker.bbmodel](../../final-review-r1/models/uv/F-cube-small__checker.bbmodel) |
| uv:F-cube-small-line | [F-cube-small__line.bbmodel](../../final-review-r1/models/uv/F-cube-small__line.bbmodel) |
| uv:F-standard-checker | [F-standard__checker.bbmodel](../../final-review-r1/models/uv/F-standard__checker.bbmodel) |
| uv:F-standard-line | [F-standard__line.bbmodel](../../final-review-r1/models/uv/F-standard__line.bbmodel) |
| uv:M-standard-checker | [M-standard__checker.bbmodel](../../final-review-r1/models/uv/M-standard__checker.bbmodel) |
| uv:M-standard-line | [M-standard__line.bbmodel](../../final-review-r1/models/uv/M-standard__line.bbmodel) |

## 不成立9原本は別枠

候補ZIPへ入れず、[不成立診断ZIP](../rejected-diagnostics.zip) で入力と失敗理由を保持する。UVが通過していても形状が成立するとは限らない。

| ID/役割 | 原本 | 判定 |
|---|---|---|
| rejected:AGE-F-25-low-default-size-REJECTED | [AGE-F-25-low-default-size-REJECTED.bbmodel](../../final-review-r1/diagnostics/age/AGE-F-25-low-default-size-REJECTED.bbmodel) | 未成立・候補外 |
| rejected:lean-standard-size | [lean-standard-size.bbmodel](../../final-review-r1/diagnostics/lean-standard-size.bbmodel) | 未成立・候補外 |
| rejected:oversize-standard | [oversize-standard.bbmodel](../../final-review-r1/diagnostics/oversize-standard.bbmodel) | 未成立・候補外 |
| rejected:R1-standard-braced-before-extra2deg | [posture-F-standard-braced.bbmodel](../../final-review-r1/diagnostics/postures/posture-F-standard-braced.bbmodel) | 未成立・候補外 |
| rejected:thin-standard-size | [thin-standard-size.bbmodel](../../final-review-r1/diagnostics/thin-standard-size.bbmodel) | 未成立・候補外 |
| rejected:age-F-16-low-lean-default-anchor-REJECTED | [age-F-16-low-lean-default-anchor-REJECTED.bbmodel](../diagnostics/age-F-16-low-lean-default-anchor-REJECTED.bbmodel) | 未成立・候補外 |
| rejected:bust-thin-initial-placement | [bust-thin-initial-placement__measurement.bbmodel](../diagnostics/bust-thin-initial-placement__measurement.bbmodel) | 未成立・候補外 |
| rejected:posture-bust-thin-initial-placement-braced | [posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel](../diagnostics/posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel) | 未成立・候補外 |
| rejected:posture-bust-thin-initial-placement-forward | [posture-bust-thin-s280-explicit-opening0p5-forward.bbmodel](../diagnostics/posture-bust-thin-s280-explicit-opening0p5-forward.bbmodel) | 未成立・候補外 |

## 実アプリで確認する対象

[対象JSON](../data/application-checklist.json) ／ [記録用CSV](../data/application-checklist.csv)。新規76原本の全件と、男女標準・主要境界・UV代表20原本、計96原本を指定した。

各行のsource SHA-256を確認して原本を開き、指定した別名へ保存し、保存したファイルを閉じて再読込する。形・回転・UV・内蔵画像を確認し、実アプリ名/版、別名保存ファイルのハッシュ、証拠画像を記録する。元原本は上書きしない。

一覧の `serialized_JSON_hash_UV_check_pass` はファイル検査の結果。`open`・`save_as`・`reopen` と形/回転/UV/内蔵画像の確認フラグはすべて未実施から始まる。JSONのPASSを実アプリのPASSに置き換えない。
