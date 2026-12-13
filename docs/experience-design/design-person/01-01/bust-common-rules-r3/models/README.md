# R3｜編集原本・設定値の入口

**承認済みの小さめ原本はD134の1体。全体の正式採用と実アプリ再読込は別枠。**

現行レビュー 414 原本、R3現行追加 213 原本、承認前の履歴 14 原本を区別する。旧351原本は上書きしていない。

[原本ZIP](../editable-models.zip) / [全設定値JSON](../data/current-inputs.json) / [設定値CSV](../data/current-inputs.csv) / [現行判定表](../data/review-register.csv) / [成立範囲と原因](../data/feasibility-register.json)

## 主要比較

| 役割 | 編集原本 | 状態 |
|---|---|---|
| 旧小さめ S1.80 | [bust-s180-fixed-direction__measurement.bbmodel](../../final-review-r2/models/bust-s180-fixed-direction__measurement.bbmodel) | reference-preserved |
| 旧小さめ S2.20 | [F-control-standard__measurement.bbmodel](../../final-review-r1/models/F-control-standard__measurement.bbmodel) | reference-preserved |
| 現行標準・原本保持 | [F-standard__measurement.bbmodel](../../final-review-r1/models/F-standard__measurement.bbmodel) | reference-preserved |
| 大きめ・既存形保持 | [F-cube-large__measurement.bbmodel](../../final-review-r1/models/F-cube-large__measurement.bbmodel) | reference-preserved |
| 標準と大きめの中間・保持 | [F-cube-large-mid__measurement.bbmodel](../../final-review-r1/models/F-cube-large-mid__measurement.bbmodel) | reference-preserved |
| 承認小さめ・右案そのまま | [R3-D134--bust-s180-fixed-direction__measurement.bbmodel](derived/R3-D134--bust-s180-fixed-direction__measurement.bbmodel) | 小さめ外観基準承認 |
| 中間・旧S2.20の出幅を保持 | [R3-D011--F-control-standard__measurement.bbmodel](derived/R3-D011--F-control-standard__measurement.bbmodel) | recovered-common-rule-candidate |
| 標準・脇の接合だけ修正 | [standard-junction__measurement.bbmodel](comparison/standard-junction__measurement.bbmodel) | review-candidate |
| 大きめの先・出幅比較 | [large-extension__measurement.bbmodel](comparison/large-extension__measurement.bbmodel) | boundary-probe |

## 現行原本全件

| ID | 判定 | 原本 |
|---|---|---|
| R2-M0001 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-0p5__measurement.bbmodel](../../body-r1/models/M-age-0p5__measurement.bbmodel) |
| R2-M0002 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-0p5__supine.bbmodel](../../body-r1/models/M-age-0p5__supine.bbmodel) |
| R2-M0003 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-10-high__measurement.bbmodel](../../body-r1/models/M-age-10-high__measurement.bbmodel) |
| R2-M0004 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-10-high__seat.bbmodel](../../body-r1/models/M-age-10-high__seat.bbmodel) |
| R2-M0005 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-10-low__measurement.bbmodel](../../body-r1/models/M-age-10-low__measurement.bbmodel) |
| R2-M0006 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-10-low__seat.bbmodel](../../body-r1/models/M-age-10-low__seat.bbmodel) |
| R2-M0007 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-10__measurement.bbmodel](../../body-r1/models/M-age-10__measurement.bbmodel) |
| R2-M0008 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-10__seat.bbmodel](../../body-r1/models/M-age-10__seat.bbmodel) |
| R2-M0009 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-13__measurement.bbmodel](../../body-r1/models/M-age-13__measurement.bbmodel) |
| R2-M0010 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-13__seat.bbmodel](../../body-r1/models/M-age-13__seat.bbmodel) |
| R2-M0011 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-16__measurement.bbmodel](../../body-r1/models/M-age-16__measurement.bbmodel) |
| R2-M0012 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-16__seat.bbmodel](../../body-r1/models/M-age-16__seat.bbmodel) |
| R2-M0013 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-3__measurement.bbmodel](../../body-r1/models/M-age-3__measurement.bbmodel) |
| R2-M0014 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-3__seat.bbmodel](../../body-r1/models/M-age-3__seat.bbmodel) |
| R2-M0015 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-6__measurement.bbmodel](../../body-r1/models/M-age-6__measurement.bbmodel) |
| R2-M0016 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-6__seat.bbmodel](../../body-r1/models/M-age-6__seat.bbmodel) |
| R2-M0017 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-height-high__measurement.bbmodel](../../body-r1/models/M-height-high__measurement.bbmodel) |
| R2-M0018 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-height-high__seat.bbmodel](../../body-r1/models/M-height-high__seat.bbmodel) |
| R2-M0019 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-height-low__measurement.bbmodel](../../body-r1/models/M-height-low__measurement.bbmodel) |
| R2-M0020 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-height-low__seat.bbmodel](../../body-r1/models/M-height-low__seat.bbmodel) |
| R2-M0021 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-standard__measurement.bbmodel](../../body-r1/models/M-standard__measurement.bbmodel) |
| R2-M0022 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-standard__seat.bbmodel](../../body-r1/models/M-standard__seat.bbmodel) |
| R2-M0023 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-70__measurement.bbmodel](../../body-r3/models/M-age-70__measurement.bbmodel) |
| R2-M0024 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-age-70__seat.bbmodel](../../body-r3/models/M-age-70__seat.bbmodel) |
| R2-M0025 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-flesh-high__T.bbmodel](../../body-r3/models/M-flesh-high__T.bbmodel) |
| R2-M0026 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-flesh-high__measurement.bbmodel](../../body-r3/models/M-flesh-high__measurement.bbmodel) |
| R2-M0027 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-flesh-high__seat.bbmodel](../../body-r3/models/M-flesh-high__seat.bbmodel) |
| R2-M0028 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-flesh-low__T.bbmodel](../../body-r3/models/M-flesh-low__T.bbmodel) |
| R2-M0029 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-flesh-low__measurement.bbmodel](../../body-r3/models/M-flesh-low__measurement.bbmodel) |
| R2-M0030 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-flesh-low__seat.bbmodel](../../body-r3/models/M-flesh-low__seat.bbmodel) |
| R2-M0031 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-lean__T.bbmodel](../../body-r3/models/M-lean__T.bbmodel) |
| R2-M0032 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-lean__measurement.bbmodel](../../body-r3/models/M-lean__measurement.bbmodel) |
| R2-M0033 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-lean__seat.bbmodel](../../body-r3/models/M-lean__seat.bbmodel) |
| R2-M0034 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-mass-hh__T.bbmodel](../../body-r3/models/M-mass-hh__T.bbmodel) |
| R2-M0035 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-mass-hh__measurement.bbmodel](../../body-r3/models/M-mass-hh__measurement.bbmodel) |
| R2-M0036 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-mass-hh__seat.bbmodel](../../body-r3/models/M-mass-hh__seat.bbmodel) |
| R2-M0037 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-mass-ll__T.bbmodel](../../body-r3/models/M-mass-ll__T.bbmodel) |
| R2-M0038 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-mass-ll__measurement.bbmodel](../../body-r3/models/M-mass-ll__measurement.bbmodel) |
| R2-M0039 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-mass-ll__seat.bbmodel](../../body-r3/models/M-mass-ll__seat.bbmodel) |
| R2-M0040 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-muscle-high__T.bbmodel](../../body-r3/models/M-muscle-high__T.bbmodel) |
| R2-M0041 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-muscle-high__measurement.bbmodel](../../body-r3/models/M-muscle-high__measurement.bbmodel) |
| R2-M0042 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-muscle-high__seat.bbmodel](../../body-r3/models/M-muscle-high__seat.bbmodel) |
| R2-M0043 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-muscle-low__T.bbmodel](../../body-r3/models/M-muscle-low__T.bbmodel) |
| R2-M0044 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-muscle-low__measurement.bbmodel](../../body-r3/models/M-muscle-low__measurement.bbmodel) |
| R2-M0045 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-muscle-low__seat.bbmodel](../../body-r3/models/M-muscle-low__seat.bbmodel) |
| R2-M0046 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-flesh-high-braced.bbmodel](../../body-r3/models/posture-M-flesh-high-braced.bbmodel) |
| R2-M0047 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-flesh-high-forward.bbmodel](../../body-r3/models/posture-M-flesh-high-forward.bbmodel) |
| R2-M0048 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-flesh-high-imposing.bbmodel](../../body-r3/models/posture-M-flesh-high-imposing.bbmodel) |
| R2-M0049 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-flesh-high-natural.bbmodel](../../body-r3/models/posture-M-flesh-high-natural.bbmodel) |
| R2-M0050 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-flesh-high-upright.bbmodel](../../body-r3/models/posture-M-flesh-high-upright.bbmodel) |
| R2-M0051 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-flesh-high-weight_shift.bbmodel](../../body-r3/models/posture-M-flesh-high-weight_shift.bbmodel) |
| R2-M0052 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-lean-braced.bbmodel](../../body-r3/models/posture-M-lean-braced.bbmodel) |
| R2-M0053 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-lean-forward.bbmodel](../../body-r3/models/posture-M-lean-forward.bbmodel) |
| R2-M0054 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-lean-imposing.bbmodel](../../body-r3/models/posture-M-lean-imposing.bbmodel) |
| R2-M0055 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-lean-natural.bbmodel](../../body-r3/models/posture-M-lean-natural.bbmodel) |
| R2-M0056 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-lean-upright.bbmodel](../../body-r3/models/posture-M-lean-upright.bbmodel) |
| R2-M0057 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-lean-weight_shift.bbmodel](../../body-r3/models/posture-M-lean-weight_shift.bbmodel) |
| R2-M0058 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-standard-braced.bbmodel](../../body-r3/models/posture-M-standard-braced.bbmodel) |
| R2-M0059 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-standard-forward.bbmodel](../../body-r3/models/posture-M-standard-forward.bbmodel) |
| R2-M0060 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-standard-imposing.bbmodel](../../body-r3/models/posture-M-standard-imposing.bbmodel) |
| R2-M0061 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-standard-natural.bbmodel](../../body-r3/models/posture-M-standard-natural.bbmodel) |
| R2-M0062 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-standard-upright.bbmodel](../../body-r3/models/posture-M-standard-upright.bbmodel) |
| R2-M0063 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [posture-M-standard-weight_shift.bbmodel](../../body-r3/models/posture-M-standard-weight_shift.bbmodel) |
| R2-M0064 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [R5-M-natural__T.bbmodel](../../body-r5/models/R5-M-natural__T.bbmodel) |
| R2-M0065 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [R5-M-natural__measurement.bbmodel](../../body-r5/models/R5-M-natural__measurement.bbmodel) |
| R2-M0066 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [R5-M-natural__seat.bbmodel](../../body-r5/models/R5-M-natural__seat.bbmodel) |
| R2-M0067 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [R5-M-straight__T.bbmodel](../../body-r5/models/R5-M-straight__T.bbmodel) |
| R2-M0068 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [R5-M-straight__measurement.bbmodel](../../body-r5/models/R5-M-straight__measurement.bbmodel) |
| R2-M0069 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [R5-M-straight__seat.bbmodel](../../body-r5/models/R5-M-straight__seat.bbmodel) |
| R2-M0070 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [R5-M-wave__T.bbmodel](../../body-r5/models/R5-M-wave__T.bbmodel) |
| R2-M0071 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [R5-M-wave__measurement.bbmodel](../../body-r5/models/R5-M-wave__measurement.bbmodel) |
| R2-M0072 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [R5-M-wave__seat.bbmodel](../../body-r5/models/R5-M-wave__seat.bbmodel) |
| R2-M0078 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D001--F-belly-0p5__T.bbmodel](derived/R3-D001--F-belly-0p5__T.bbmodel) |
| R2-M0079 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D002--F-belly-0p5__measurement.bbmodel](derived/R3-D002--F-belly-0p5__measurement.bbmodel) |
| R2-M0080 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D003--F-belly-0p5__seat.bbmodel](derived/R3-D003--F-belly-0p5__seat.bbmodel) |
| R2-M0081 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D004--F-belly-1p0__T.bbmodel](derived/R3-D004--F-belly-1p0__T.bbmodel) |
| R2-M0082 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D005--F-belly-1p0__measurement.bbmodel](derived/R3-D005--F-belly-1p0__measurement.bbmodel) |
| R2-M0083 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D006--F-belly-1p0__seat.bbmodel](derived/R3-D006--F-belly-1p0__seat.bbmodel) |
| R2-M0084 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D007--F-control-flesh-high__T.bbmodel](derived/R3-D007--F-control-flesh-high__T.bbmodel) |
| R2-M0085 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D008--F-control-flesh-high__measurement.bbmodel](derived/R3-D008--F-control-flesh-high__measurement.bbmodel) |
| R2-M0086 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D009--F-control-flesh-high__seat.bbmodel](derived/R3-D009--F-control-flesh-high__seat.bbmodel) |
| R2-M0087 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D010--F-control-standard__T.bbmodel](derived/R3-D010--F-control-standard__T.bbmodel) |
| R2-M0088 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D011--F-control-standard__measurement.bbmodel](derived/R3-D011--F-control-standard__measurement.bbmodel) |
| R2-M0089 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D012--F-control-standard__seat.bbmodel](derived/R3-D012--F-control-standard__seat.bbmodel) |
| R2-M0090 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-large-mid__T.bbmodel](../../final-review-r1/models/F-cube-large-mid__T.bbmodel) |
| R2-M0091 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-large-mid__measurement.bbmodel](../../final-review-r1/models/F-cube-large-mid__measurement.bbmodel) |
| R2-M0092 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-large-mid__seat.bbmodel](../../final-review-r1/models/F-cube-large-mid__seat.bbmodel) |
| R2-M0093 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-large__T.bbmodel](../../final-review-r1/models/F-cube-large__T.bbmodel) |
| R2-M0094 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-large__measurement.bbmodel](../../final-review-r1/models/F-cube-large__measurement.bbmodel) |
| R2-M0095 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-large__seat.bbmodel](../../final-review-r1/models/F-cube-large__seat.bbmodel) |
| R2-M0096 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D013--F-cube-opening-10__T.bbmodel](derived/R3-D013--F-cube-opening-10__T.bbmodel) |
| R2-M0097 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D014--F-cube-opening-10__measurement.bbmodel](derived/R3-D014--F-cube-opening-10__measurement.bbmodel) |
| R2-M0098 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D015--F-cube-opening-10__seat.bbmodel](derived/R3-D015--F-cube-opening-10__seat.bbmodel) |
| R2-M0099 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D016--F-cube-opening-6__T.bbmodel](derived/R3-D016--F-cube-opening-6__T.bbmodel) |
| R2-M0100 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D017--F-cube-opening-6__measurement.bbmodel](derived/R3-D017--F-cube-opening-6__measurement.bbmodel) |
| R2-M0101 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D018--F-cube-opening-6__seat.bbmodel](derived/R3-D018--F-cube-opening-6__seat.bbmodel) |
| R2-M0102 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-small-mid__T.bbmodel](../../final-review-r1/models/F-cube-small-mid__T.bbmodel) |
| R2-M0103 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-small-mid__measurement.bbmodel](../../final-review-r1/models/F-cube-small-mid__measurement.bbmodel) |
| R2-M0104 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-small-mid__seat.bbmodel](../../final-review-r1/models/F-cube-small-mid__seat.bbmodel) |
| R2-M0105 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D019--F-cube-small__T.bbmodel](derived/R3-D019--F-cube-small__T.bbmodel) |
| R2-M0106 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D020--F-cube-small__measurement.bbmodel](derived/R3-D020--F-cube-small__measurement.bbmodel) |
| R2-M0107 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D021--F-cube-small__seat.bbmodel](derived/R3-D021--F-cube-small__seat.bbmodel) |
| R2-M0108 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D022--F-flesh-high__T.bbmodel](derived/R3-D022--F-flesh-high__T.bbmodel) |
| R2-M0109 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D023--F-flesh-high__measurement.bbmodel](derived/R3-D023--F-flesh-high__measurement.bbmodel) |
| R2-M0110 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D024--F-flesh-high__seat.bbmodel](derived/R3-D024--F-flesh-high__seat.bbmodel) |
| R2-M0111 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D025--F-flesh-low__T.bbmodel](derived/R3-D025--F-flesh-low__T.bbmodel) |
| R2-M0112 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D026--F-flesh-low__measurement.bbmodel](derived/R3-D026--F-flesh-low__measurement.bbmodel) |
| R2-M0113 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D027--F-flesh-low__seat.bbmodel](derived/R3-D027--F-flesh-low__seat.bbmodel) |
| R2-M0114 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-lean-cube-large__T.bbmodel](../../final-review-r1/models/F-lean-cube-large__T.bbmodel) |
| R2-M0115 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-lean-cube-large__measurement.bbmodel](../../final-review-r1/models/F-lean-cube-large__measurement.bbmodel) |
| R2-M0116 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-lean-cube-large__seat.bbmodel](../../final-review-r1/models/F-lean-cube-large__seat.bbmodel) |
| R2-M0117 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D028--F-lean-cube-middle__T.bbmodel](derived/R3-D028--F-lean-cube-middle__T.bbmodel) |
| R2-M0118 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D029--F-lean-cube-middle__measurement.bbmodel](derived/R3-D029--F-lean-cube-middle__measurement.bbmodel) |
| R2-M0119 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D030--F-lean-cube-middle__seat.bbmodel](derived/R3-D030--F-lean-cube-middle__seat.bbmodel) |
| R2-M0120 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D031--F-lean-cube-small__T.bbmodel](derived/R3-D031--F-lean-cube-small__T.bbmodel) |
| R2-M0121 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D032--F-lean-cube-small__measurement.bbmodel](derived/R3-D032--F-lean-cube-small__measurement.bbmodel) |
| R2-M0122 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D033--F-lean-cube-small__seat.bbmodel](derived/R3-D033--F-lean-cube-small__seat.bbmodel) |
| R2-M0123 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D034--F-lean__T.bbmodel](derived/R3-D034--F-lean__T.bbmodel) |
| R2-M0124 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D035--F-lean__measurement.bbmodel](derived/R3-D035--F-lean__measurement.bbmodel) |
| R2-M0125 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D036--F-lean__seat.bbmodel](derived/R3-D036--F-lean__seat.bbmodel) |
| R2-M0126 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D037--F-mass-hh__T.bbmodel](derived/R3-D037--F-mass-hh__T.bbmodel) |
| R2-M0127 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D038--F-mass-hh__measurement.bbmodel](derived/R3-D038--F-mass-hh__measurement.bbmodel) |
| R2-M0128 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D039--F-mass-hh__seat.bbmodel](derived/R3-D039--F-mass-hh__seat.bbmodel) |
| R2-M0129 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D040--F-mass-ll__T.bbmodel](derived/R3-D040--F-mass-ll__T.bbmodel) |
| R2-M0130 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D041--F-mass-ll__measurement.bbmodel](derived/R3-D041--F-mass-ll__measurement.bbmodel) |
| R2-M0131 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D042--F-mass-ll__seat.bbmodel](derived/R3-D042--F-mass-ll__seat.bbmodel) |
| R2-M0132 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D043--F-muscle-high__T.bbmodel](derived/R3-D043--F-muscle-high__T.bbmodel) |
| R2-M0133 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D044--F-muscle-high__measurement.bbmodel](derived/R3-D044--F-muscle-high__measurement.bbmodel) |
| R2-M0134 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D045--F-muscle-high__seat.bbmodel](derived/R3-D045--F-muscle-high__seat.bbmodel) |
| R2-M0135 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D046--F-muscle-low__T.bbmodel](derived/R3-D046--F-muscle-low__T.bbmodel) |
| R2-M0136 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D047--F-muscle-low__measurement.bbmodel](derived/R3-D047--F-muscle-low__measurement.bbmodel) |
| R2-M0137 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D048--F-muscle-low__seat.bbmodel](derived/R3-D048--F-muscle-low__seat.bbmodel) |
| R2-M0138 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D049--F-standard__T.bbmodel](derived/R3-D049--F-standard__T.bbmodel) |
| R2-M0139 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D050--F-standard__measurement.bbmodel](derived/R3-D050--F-standard__measurement.bbmodel) |
| R2-M0140 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D051--F-standard__seat.bbmodel](derived/R3-D051--F-standard__seat.bbmodel) |
| R2-M0141 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D052--F-thinlean__T.bbmodel](derived/R3-D052--F-thinlean__T.bbmodel) |
| R2-M0142 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D053--F-thinlean__measurement.bbmodel](derived/R3-D053--F-thinlean__measurement.bbmodel) |
| R2-M0143 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D054--F-thinlean__seat.bbmodel](derived/R3-D054--F-thinlean__seat.bbmodel) |
| R2-M0144 | REVIEW_REQUIRED / RETAINED_REFERENCE_WITH_POSE_LIMIT | [F-thorax-low-cube-large__T.bbmodel](../../final-review-r1/models/F-thorax-low-cube-large__T.bbmodel) |
| R2-M0145 | REVIEW_REQUIRED / RETAINED_REFERENCE_WITH_POSE_LIMIT | [F-thorax-low-cube-large__measurement.bbmodel](../../final-review-r1/models/F-thorax-low-cube-large__measurement.bbmodel) |
| R2-M0146 | REVIEW_REQUIRED / RETAINED_REFERENCE_WITH_POSE_LIMIT | [F-thorax-low-cube-large__seat.bbmodel](../../final-review-r1/models/F-thorax-low-cube-large__seat.bbmodel) |
| R2-M0147 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D055--F-thorax-low-cube-middle__T.bbmodel](derived/R3-D055--F-thorax-low-cube-middle__T.bbmodel) |
| R2-M0148 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D056--F-thorax-low-cube-middle__measurement.bbmodel](derived/R3-D056--F-thorax-low-cube-middle__measurement.bbmodel) |
| R2-M0149 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D057--F-thorax-low-cube-middle__seat.bbmodel](derived/R3-D057--F-thorax-low-cube-middle__seat.bbmodel) |
| R2-M0150 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D058--F-thorax-low-cube-small__T.bbmodel](derived/R3-D058--F-thorax-low-cube-small__T.bbmodel) |
| R2-M0151 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D059--F-thorax-low-cube-small__measurement.bbmodel](derived/R3-D059--F-thorax-low-cube-small__measurement.bbmodel) |
| R2-M0152 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D060--F-thorax-low-cube-small__seat.bbmodel](derived/R3-D060--F-thorax-low-cube-small__seat.bbmodel) |
| R2-M0153 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-belly-0p5__T.bbmodel](../../final-review-r1/models/M-belly-0p5__T.bbmodel) |
| R2-M0154 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-belly-0p5__measurement.bbmodel](../../final-review-r1/models/M-belly-0p5__measurement.bbmodel) |
| R2-M0155 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-belly-0p5__seat.bbmodel](../../final-review-r1/models/M-belly-0p5__seat.bbmodel) |
| R2-M0156 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-belly-1p0__T.bbmodel](../../final-review-r1/models/M-belly-1p0__T.bbmodel) |
| R2-M0157 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-belly-1p0__measurement.bbmodel](../../final-review-r1/models/M-belly-1p0__measurement.bbmodel) |
| R2-M0158 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-belly-1p0__seat.bbmodel](../../final-review-r1/models/M-belly-1p0__seat.bbmodel) |
| R2-M0159 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D061--R5-F-natural__T.bbmodel](derived/R3-D061--R5-F-natural__T.bbmodel) |
| R2-M0160 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D062--R5-F-natural__measurement.bbmodel](derived/R3-D062--R5-F-natural__measurement.bbmodel) |
| R2-M0161 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D063--R5-F-natural__seat.bbmodel](derived/R3-D063--R5-F-natural__seat.bbmodel) |
| R2-M0162 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D064--R5-F-straight__T.bbmodel](derived/R3-D064--R5-F-straight__T.bbmodel) |
| R2-M0163 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D065--R5-F-straight__measurement.bbmodel](derived/R3-D065--R5-F-straight__measurement.bbmodel) |
| R2-M0164 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D066--R5-F-straight__seat.bbmodel](derived/R3-D066--R5-F-straight__seat.bbmodel) |
| R2-M0165 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D067--R5-F-wave__T.bbmodel](derived/R3-D067--R5-F-wave__T.bbmodel) |
| R2-M0166 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D068--R5-F-wave__measurement.bbmodel](derived/R3-D068--R5-F-wave__measurement.bbmodel) |
| R2-M0167 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D069--R5-F-wave__seat.bbmodel](derived/R3-D069--R5-F-wave__seat.bbmodel) |
| R2-M0168 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-0p5-center__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-0p5-center__measurement.bbmodel) |
| R2-M0169 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-0p5-center__supine.bbmodel](../../final-review-r1/models/age/AGE-F-0p5-center__supine.bbmodel) |
| R2-M0170 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-0p5-high__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-0p5-high__measurement.bbmodel) |
| R2-M0171 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-0p5-high__supine.bbmodel](../../final-review-r1/models/age/AGE-F-0p5-high__supine.bbmodel) |
| R2-M0172 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-0p5-low__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-0p5-low__measurement.bbmodel) |
| R2-M0173 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-0p5-low__supine.bbmodel](../../final-review-r1/models/age/AGE-F-0p5-low__supine.bbmodel) |
| R2-M0174 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-10-center__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-10-center__measurement.bbmodel) |
| R2-M0175 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-10-center__seat.bbmodel](../../final-review-r1/models/age/AGE-F-10-center__seat.bbmodel) |
| R2-M0176 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-10-high__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-10-high__measurement.bbmodel) |
| R2-M0177 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-10-high__seat.bbmodel](../../final-review-r1/models/age/AGE-F-10-high__seat.bbmodel) |
| R2-M0178 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-10-low__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-10-low__measurement.bbmodel) |
| R2-M0179 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-10-low__seat.bbmodel](../../final-review-r1/models/age/AGE-F-10-low__seat.bbmodel) |
| R2-M0180 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D070--AGE-F-13-center__measurement.bbmodel](derived/R3-D070--AGE-F-13-center__measurement.bbmodel) |
| R2-M0181 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D071--AGE-F-13-center__seat.bbmodel](derived/R3-D071--AGE-F-13-center__seat.bbmodel) |
| R2-M0182 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D072--AGE-F-13-high__measurement.bbmodel](derived/R3-D072--AGE-F-13-high__measurement.bbmodel) |
| R2-M0183 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D073--AGE-F-13-high__seat.bbmodel](derived/R3-D073--AGE-F-13-high__seat.bbmodel) |
| R2-M0184 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D074--AGE-F-13-low__measurement.bbmodel](derived/R3-D074--AGE-F-13-low__measurement.bbmodel) |
| R2-M0185 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D075--AGE-F-13-low__seat.bbmodel](derived/R3-D075--AGE-F-13-low__seat.bbmodel) |
| R2-M0186 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D076--AGE-F-16-center__measurement.bbmodel](derived/R3-D076--AGE-F-16-center__measurement.bbmodel) |
| R2-M0187 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D077--AGE-F-16-center__seat.bbmodel](derived/R3-D077--AGE-F-16-center__seat.bbmodel) |
| R2-M0188 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D078--AGE-F-16-high__measurement.bbmodel](derived/R3-D078--AGE-F-16-high__measurement.bbmodel) |
| R2-M0189 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D079--AGE-F-16-high__seat.bbmodel](derived/R3-D079--AGE-F-16-high__seat.bbmodel) |
| R2-M0190 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D080--AGE-F-16-low__measurement.bbmodel](derived/R3-D080--AGE-F-16-low__measurement.bbmodel) |
| R2-M0191 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D081--AGE-F-16-low__seat.bbmodel](derived/R3-D081--AGE-F-16-low__seat.bbmodel) |
| R2-M0192 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D082--AGE-F-16-reference__measurement.bbmodel](derived/R3-D082--AGE-F-16-reference__measurement.bbmodel) |
| R2-M0193 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D083--AGE-F-16-reference__seat.bbmodel](derived/R3-D083--AGE-F-16-reference__seat.bbmodel) |
| R2-M0194 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D084--AGE-F-25-center__measurement.bbmodel](derived/R3-D084--AGE-F-25-center__measurement.bbmodel) |
| R2-M0195 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D085--AGE-F-25-center__seat.bbmodel](derived/R3-D085--AGE-F-25-center__seat.bbmodel) |
| R2-M0196 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D086--AGE-F-25-high__measurement.bbmodel](derived/R3-D086--AGE-F-25-high__measurement.bbmodel) |
| R2-M0197 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D087--AGE-F-25-high__seat.bbmodel](derived/R3-D087--AGE-F-25-high__seat.bbmodel) |
| R2-M0198 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D088--AGE-F-25-low__measurement.bbmodel](derived/R3-D088--AGE-F-25-low__measurement.bbmodel) |
| R2-M0199 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D089--AGE-F-25-low__seat.bbmodel](derived/R3-D089--AGE-F-25-low__seat.bbmodel) |
| R2-M0200 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D090--AGE-F-25-reference__measurement.bbmodel](derived/R3-D090--AGE-F-25-reference__measurement.bbmodel) |
| R2-M0201 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D091--AGE-F-25-reference__seat.bbmodel](derived/R3-D091--AGE-F-25-reference__seat.bbmodel) |
| R2-M0202 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-3-center__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-3-center__measurement.bbmodel) |
| R2-M0203 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-3-center__seat.bbmodel](../../final-review-r1/models/age/AGE-F-3-center__seat.bbmodel) |
| R2-M0204 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-3-high__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-3-high__measurement.bbmodel) |
| R2-M0205 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-3-high__seat.bbmodel](../../final-review-r1/models/age/AGE-F-3-high__seat.bbmodel) |
| R2-M0206 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-3-low__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-3-low__measurement.bbmodel) |
| R2-M0207 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-3-low__seat.bbmodel](../../final-review-r1/models/age/AGE-F-3-low__seat.bbmodel) |
| R2-M0208 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-6-center__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-6-center__measurement.bbmodel) |
| R2-M0209 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-6-center__seat.bbmodel](../../final-review-r1/models/age/AGE-F-6-center__seat.bbmodel) |
| R2-M0210 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-6-high__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-6-high__measurement.bbmodel) |
| R2-M0211 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-6-high__seat.bbmodel](../../final-review-r1/models/age/AGE-F-6-high__seat.bbmodel) |
| R2-M0212 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-6-low__measurement.bbmodel](../../final-review-r1/models/age/AGE-F-6-low__measurement.bbmodel) |
| R2-M0213 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-F-6-low__seat.bbmodel](../../final-review-r1/models/age/AGE-F-6-low__seat.bbmodel) |
| R2-M0214 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D092--AGE-F-70-center__measurement.bbmodel](derived/R3-D092--AGE-F-70-center__measurement.bbmodel) |
| R2-M0215 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D093--AGE-F-70-center__seat.bbmodel](derived/R3-D093--AGE-F-70-center__seat.bbmodel) |
| R2-M0216 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D094--AGE-F-70-high__measurement.bbmodel](derived/R3-D094--AGE-F-70-high__measurement.bbmodel) |
| R2-M0217 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D095--AGE-F-70-high__seat.bbmodel](derived/R3-D095--AGE-F-70-high__seat.bbmodel) |
| R2-M0218 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D096--AGE-F-70-low__measurement.bbmodel](derived/R3-D096--AGE-F-70-low__measurement.bbmodel) |
| R2-M0219 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D097--AGE-F-70-low__seat.bbmodel](derived/R3-D097--AGE-F-70-low__seat.bbmodel) |
| R2-M0220 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D098--AGE-F-70-reference__measurement.bbmodel](derived/R3-D098--AGE-F-70-reference__measurement.bbmodel) |
| R2-M0221 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D099--AGE-F-70-reference__seat.bbmodel](derived/R3-D099--AGE-F-70-reference__seat.bbmodel) |
| R2-M0222 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-0p5-high__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-0p5-high__measurement.bbmodel) |
| R2-M0223 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-0p5-high__supine.bbmodel](../../final-review-r1/models/age/AGE-M-0p5-high__supine.bbmodel) |
| R2-M0224 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-0p5-low__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-0p5-low__measurement.bbmodel) |
| R2-M0225 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-0p5-low__supine.bbmodel](../../final-review-r1/models/age/AGE-M-0p5-low__supine.bbmodel) |
| R2-M0226 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-13-high__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-13-high__measurement.bbmodel) |
| R2-M0227 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-13-high__seat.bbmodel](../../final-review-r1/models/age/AGE-M-13-high__seat.bbmodel) |
| R2-M0228 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-13-low__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-13-low__measurement.bbmodel) |
| R2-M0229 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-13-low__seat.bbmodel](../../final-review-r1/models/age/AGE-M-13-low__seat.bbmodel) |
| R2-M0230 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-16-high__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-16-high__measurement.bbmodel) |
| R2-M0231 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-16-high__seat.bbmodel](../../final-review-r1/models/age/AGE-M-16-high__seat.bbmodel) |
| R2-M0232 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-16-low__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-16-low__measurement.bbmodel) |
| R2-M0233 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-16-low__seat.bbmodel](../../final-review-r1/models/age/AGE-M-16-low__seat.bbmodel) |
| R2-M0234 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-3-high__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-3-high__measurement.bbmodel) |
| R2-M0235 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-3-high__seat.bbmodel](../../final-review-r1/models/age/AGE-M-3-high__seat.bbmodel) |
| R2-M0236 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-3-low__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-3-low__measurement.bbmodel) |
| R2-M0237 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-3-low__seat.bbmodel](../../final-review-r1/models/age/AGE-M-3-low__seat.bbmodel) |
| R2-M0238 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-6-high__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-6-high__measurement.bbmodel) |
| R2-M0239 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-6-high__seat.bbmodel](../../final-review-r1/models/age/AGE-M-6-high__seat.bbmodel) |
| R2-M0240 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-6-low__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-6-low__measurement.bbmodel) |
| R2-M0241 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-6-low__seat.bbmodel](../../final-review-r1/models/age/AGE-M-6-low__seat.bbmodel) |
| R2-M0242 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-70-high__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-70-high__measurement.bbmodel) |
| R2-M0243 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-70-high__seat.bbmodel](../../final-review-r1/models/age/AGE-M-70-high__seat.bbmodel) |
| R2-M0244 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-70-low__measurement.bbmodel](../../final-review-r1/models/age/AGE-M-70-low__measurement.bbmodel) |
| R2-M0245 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [AGE-M-70-low__seat.bbmodel](../../final-review-r1/models/age/AGE-M-70-low__seat.bbmodel) |
| R2-M0246 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D100--posture-F-flesh-high-braced.bbmodel](derived/R3-D100--posture-F-flesh-high-braced.bbmodel) |
| R2-M0247 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D101--posture-F-flesh-high-forward.bbmodel](derived/R3-D101--posture-F-flesh-high-forward.bbmodel) |
| R2-M0248 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D102--posture-F-flesh-high-imposing.bbmodel](derived/R3-D102--posture-F-flesh-high-imposing.bbmodel) |
| R2-M0249 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D103--posture-F-flesh-high-natural.bbmodel](derived/R3-D103--posture-F-flesh-high-natural.bbmodel) |
| R2-M0250 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D104--posture-F-flesh-high-upright.bbmodel](derived/R3-D104--posture-F-flesh-high-upright.bbmodel) |
| R2-M0251 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D105--posture-F-flesh-high-weight_shift.bbmodel](derived/R3-D105--posture-F-flesh-high-weight_shift.bbmodel) |
| R2-M0252 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D106--posture-F-lean-braced.bbmodel](derived/R3-D106--posture-F-lean-braced.bbmodel) |
| R2-M0253 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D107--posture-F-lean-forward.bbmodel](derived/R3-D107--posture-F-lean-forward.bbmodel) |
| R2-M0254 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D108--posture-F-lean-imposing.bbmodel](derived/R3-D108--posture-F-lean-imposing.bbmodel) |
| R2-M0255 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D109--posture-F-lean-natural.bbmodel](derived/R3-D109--posture-F-lean-natural.bbmodel) |
| R2-M0256 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D110--posture-F-lean-upright.bbmodel](derived/R3-D110--posture-F-lean-upright.bbmodel) |
| R2-M0257 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D111--posture-F-lean-weight_shift.bbmodel](derived/R3-D111--posture-F-lean-weight_shift.bbmodel) |
| R2-M0258 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D112--posture-F-standard-braced.bbmodel](derived/R3-D112--posture-F-standard-braced.bbmodel) |
| R2-M0259 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D113--posture-F-standard-forward.bbmodel](derived/R3-D113--posture-F-standard-forward.bbmodel) |
| R2-M0260 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D114--posture-F-standard-imposing.bbmodel](derived/R3-D114--posture-F-standard-imposing.bbmodel) |
| R2-M0261 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D115--posture-F-standard-natural.bbmodel](derived/R3-D115--posture-F-standard-natural.bbmodel) |
| R2-M0262 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D116--posture-F-standard-upright.bbmodel](derived/R3-D116--posture-F-standard-upright.bbmodel) |
| R2-M0263 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D117--posture-F-standard-weight_shift.bbmodel](derived/R3-D117--posture-F-standard-weight_shift.bbmodel) |
| R2-M0264 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D118--posture-F-thinlean-v09-recheck-braced.bbmodel](derived/R3-D118--posture-F-thinlean-v09-recheck-braced.bbmodel) |
| R2-M0265 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D119--posture-F-thinlean-v09-recheck-forward.bbmodel](derived/R3-D119--posture-F-thinlean-v09-recheck-forward.bbmodel) |
| R2-M0266 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-large__checker.bbmodel](../../final-review-r1/models/uv/F-cube-large__checker.bbmodel) |
| R2-M0267 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [F-cube-large__line.bbmodel](../../final-review-r1/models/uv/F-cube-large__line.bbmodel) |
| R2-M0268 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D120--F-cube-small__checker.bbmodel](derived/R3-D120--F-cube-small__checker.bbmodel) |
| R2-M0269 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D121--F-cube-small__line.bbmodel](derived/R3-D121--F-cube-small__line.bbmodel) |
| R2-M0270 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D122--F-standard__checker.bbmodel](derived/R3-D122--F-standard__checker.bbmodel) |
| R2-M0271 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D123--F-standard__line.bbmodel](derived/R3-D123--F-standard__line.bbmodel) |
| R2-M0272 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-standard__checker.bbmodel](../../final-review-r1/models/uv/M-standard__checker.bbmodel) |
| R2-M0273 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [M-standard__line.bbmodel](../../final-review-r1/models/uv/M-standard__line.bbmodel) |
| R2-M0278 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D124--age-F-16-high-mass__measurement.bbmodel](derived/R3-D124--age-F-16-high-mass__measurement.bbmodel) |
| R2-M0279 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D125--age-F-16-high-mass__seat.bbmodel](derived/R3-D125--age-F-16-high-mass__seat.bbmodel) |
| R2-M0280 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [age-F-16-low-lean__measurement.bbmodel](../../final-review-r2/models/age-F-16-low-lean__measurement.bbmodel) |
| R2-M0281 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [age-F-16-low-lean__seat.bbmodel](../../final-review-r2/models/age-F-16-low-lean__seat.bbmodel) |
| R2-M0282 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-F-6-high-mass__measurement.bbmodel](../../final-review-r2/models/age-F-6-high-mass__measurement.bbmodel) |
| R2-M0283 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-F-6-high-mass__seat.bbmodel](../../final-review-r2/models/age-F-6-high-mass__seat.bbmodel) |
| R2-M0284 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-F-6-low-lean__measurement.bbmodel](../../final-review-r2/models/age-F-6-low-lean__measurement.bbmodel) |
| R2-M0285 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-F-6-low-lean__seat.bbmodel](../../final-review-r2/models/age-F-6-low-lean__seat.bbmodel) |
| R2-M0286 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D126--age-F-70-high-mass__measurement.bbmodel](derived/R3-D126--age-F-70-high-mass__measurement.bbmodel) |
| R2-M0287 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D127--age-F-70-high-mass__seat.bbmodel](derived/R3-D127--age-F-70-high-mass__seat.bbmodel) |
| R2-M0288 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D128--age-F-70-low-lean__measurement.bbmodel](derived/R3-D128--age-F-70-low-lean__measurement.bbmodel) |
| R2-M0289 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D129--age-F-70-low-lean__seat.bbmodel](derived/R3-D129--age-F-70-low-lean__seat.bbmodel) |
| R2-M0290 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-16-high-mass__measurement.bbmodel](../../final-review-r2/models/age-M-16-high-mass__measurement.bbmodel) |
| R2-M0291 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-16-high-mass__seat.bbmodel](../../final-review-r2/models/age-M-16-high-mass__seat.bbmodel) |
| R2-M0292 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-16-low-lean-skeleton-end__measurement.bbmodel](../../final-review-r2/models/age-M-16-low-lean-skeleton-end__measurement.bbmodel) |
| R2-M0293 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-16-low-lean-skeleton-end__seat.bbmodel](../../final-review-r2/models/age-M-16-low-lean-skeleton-end__seat.bbmodel) |
| R2-M0294 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-16-low-lean__measurement.bbmodel](../../final-review-r2/models/age-M-16-low-lean__measurement.bbmodel) |
| R2-M0295 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-16-low-lean__seat.bbmodel](../../final-review-r2/models/age-M-16-low-lean__seat.bbmodel) |
| R2-M0296 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-6-high-mass__measurement.bbmodel](../../final-review-r2/models/age-M-6-high-mass__measurement.bbmodel) |
| R2-M0297 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-6-high-mass__seat.bbmodel](../../final-review-r2/models/age-M-6-high-mass__seat.bbmodel) |
| R2-M0298 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-6-low-lean__measurement.bbmodel](../../final-review-r2/models/age-M-6-low-lean__measurement.bbmodel) |
| R2-M0299 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-6-low-lean__seat.bbmodel](../../final-review-r2/models/age-M-6-low-lean__seat.bbmodel) |
| R2-M0300 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-70-high-mass-skeleton-end__measurement.bbmodel](../../final-review-r2/models/age-M-70-high-mass-skeleton-end__measurement.bbmodel) |
| R2-M0301 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-70-high-mass-skeleton-end__seat.bbmodel](../../final-review-r2/models/age-M-70-high-mass-skeleton-end__seat.bbmodel) |
| R2-M0302 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-70-high-mass__measurement.bbmodel](../../final-review-r2/models/age-M-70-high-mass__measurement.bbmodel) |
| R2-M0303 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-70-high-mass__seat.bbmodel](../../final-review-r2/models/age-M-70-high-mass__seat.bbmodel) |
| R2-M0304 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-70-low-lean__measurement.bbmodel](../../final-review-r2/models/age-M-70-low-lean__measurement.bbmodel) |
| R2-M0305 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [age-M-70-low-lean__seat.bbmodel](../../final-review-r2/models/age-M-70-low-lean__seat.bbmodel) |
| R2-M0306 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D130--bust-low-s280-explicit-face87__T.bbmodel](derived/R3-D130--bust-low-s280-explicit-face87__T.bbmodel) |
| R2-M0307 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D131--bust-low-s280-explicit-face87__measurement.bbmodel](derived/R3-D131--bust-low-s280-explicit-face87__measurement.bbmodel) |
| R2-M0308 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D132--bust-low-s280-explicit-face87__seat.bbmodel](derived/R3-D132--bust-low-s280-explicit-face87__seat.bbmodel) |
| R2-M0309 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D133--bust-s180-fixed-direction__T.bbmodel](derived/R3-D133--bust-s180-fixed-direction__T.bbmodel) |
| R2-M0310 | APPROVED_SMALL_VISUAL_REFERENCE / REVISED_CANDIDATE_REVIEW | [R3-D134--bust-s180-fixed-direction__measurement.bbmodel](derived/R3-D134--bust-s180-fixed-direction__measurement.bbmodel) |
| R2-M0311 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D135--bust-s180-fixed-direction__seat.bbmodel](derived/R3-D135--bust-s180-fixed-direction__seat.bbmodel) |
| R2-M0312 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D136--bust-s220-face60__T.bbmodel](derived/R3-D136--bust-s220-face60__T.bbmodel) |
| R2-M0313 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D137--bust-s220-face60__measurement.bbmodel](derived/R3-D137--bust-s220-face60__measurement.bbmodel) |
| R2-M0314 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D138--bust-s220-face60__seat.bbmodel](derived/R3-D138--bust-s220-face60__seat.bbmodel) |
| R2-M0315 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [bust-s250-fixed-direction__T.bbmodel](../../final-review-r2/models/bust-s250-fixed-direction__T.bbmodel) |
| R2-M0316 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [bust-s250-fixed-direction__measurement.bbmodel](../../final-review-r2/models/bust-s250-fixed-direction__measurement.bbmodel) |
| R2-M0317 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [bust-s250-fixed-direction__seat.bbmodel](../../final-review-r2/models/bust-s250-fixed-direction__seat.bbmodel) |
| R2-M0318 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [bust-s290-volume-comparison__T.bbmodel](../../final-review-r2/models/bust-s290-volume-comparison__T.bbmodel) |
| R2-M0319 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [bust-s290-volume-comparison__measurement.bbmodel](../../final-review-r2/models/bust-s290-volume-comparison__measurement.bbmodel) |
| R2-M0320 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [bust-s290-volume-comparison__seat.bbmodel](../../final-review-r2/models/bust-s290-volume-comparison__seat.bbmodel) |
| R2-M0321 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [bust-thin-s280-explicit-opening0p5__T.bbmodel](../../final-review-r2/models/bust-thin-s280-explicit-opening0p5__T.bbmodel) |
| R2-M0322 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [bust-thin-s280-explicit-opening0p5__measurement.bbmodel](../../final-review-r2/models/bust-thin-s280-explicit-opening0p5__measurement.bbmodel) |
| R2-M0323 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [bust-thin-s280-explicit-opening0p5__seat.bbmodel](../../final-review-r2/models/bust-thin-s280-explicit-opening0p5__seat.bbmodel) |
| R2-M0324 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D139--posture-bust-low-s280-explicit-face87-braced.bbmodel](derived/R3-D139--posture-bust-low-s280-explicit-face87-braced.bbmodel) |
| R2-M0325 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D140--posture-bust-low-s280-explicit-face87-forward.bbmodel](derived/R3-D140--posture-bust-low-s280-explicit-face87-forward.bbmodel) |
| R2-M0326 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D141--posture-bust-low-s280-explicit-face87-imposing.bbmodel](derived/R3-D141--posture-bust-low-s280-explicit-face87-imposing.bbmodel) |
| R2-M0327 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D142--posture-bust-low-s280-explicit-face87-natural.bbmodel](derived/R3-D142--posture-bust-low-s280-explicit-face87-natural.bbmodel) |
| R2-M0328 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D143--posture-bust-low-s280-explicit-face87-upright.bbmodel](derived/R3-D143--posture-bust-low-s280-explicit-face87-upright.bbmodel) |
| R2-M0329 | REVIEW_REQUIRED / EXPLICIT_OPENING_ALTERNATIVE_REVIEW | [R3-D144--posture-bust-low-s280-explicit-face87-weight_shift.bbmodel](derived/R3-D144--posture-bust-low-s280-explicit-face87-weight_shift.bbmodel) |
| R2-M0330 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D145--posture-bust-s180-fixed-direction-braced.bbmodel](derived/R3-D145--posture-bust-s180-fixed-direction-braced.bbmodel) |
| R2-M0331 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D146--posture-bust-s180-fixed-direction-forward.bbmodel](derived/R3-D146--posture-bust-s180-fixed-direction-forward.bbmodel) |
| R2-M0332 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D147--posture-bust-s220-face60-braced.bbmodel](derived/R3-D147--posture-bust-s220-face60-braced.bbmodel) |
| R2-M0333 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D148--posture-bust-s220-face60-forward.bbmodel](derived/R3-D148--posture-bust-s220-face60-forward.bbmodel) |
| R2-M0334 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D149--posture-bust-s220-face80-braced.bbmodel](derived/R3-D149--posture-bust-s220-face80-braced.bbmodel) |
| R2-M0335 | REVIEW_REQUIRED / REVISED_CANDIDATE_REVIEW | [R3-D150--posture-bust-s220-face80-forward.bbmodel](derived/R3-D150--posture-bust-s220-face80-forward.bbmodel) |
| R2-M0336 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-s250-fixed-direction-braced.bbmodel](../../final-review-r2/models/posture-bust-s250-fixed-direction-braced.bbmodel) |
| R2-M0337 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-s250-fixed-direction-forward.bbmodel](../../final-review-r2/models/posture-bust-s250-fixed-direction-forward.bbmodel) |
| R2-M0338 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-s290-volume-comparison-braced.bbmodel](../../final-review-r2/models/posture-bust-s290-volume-comparison-braced.bbmodel) |
| R2-M0339 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-s290-volume-comparison-forward.bbmodel](../../final-review-r2/models/posture-bust-s290-volume-comparison-forward.bbmodel) |
| R2-M0340 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-s290-volume-comparison-imposing.bbmodel](../../final-review-r2/models/posture-bust-s290-volume-comparison-imposing.bbmodel) |
| R2-M0341 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-s290-volume-comparison-natural.bbmodel](../../final-review-r2/models/posture-bust-s290-volume-comparison-natural.bbmodel) |
| R2-M0342 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-s290-volume-comparison-upright.bbmodel](../../final-review-r2/models/posture-bust-s290-volume-comparison-upright.bbmodel) |
| R2-M0343 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-s290-volume-comparison-weight_shift.bbmodel](../../final-review-r2/models/posture-bust-s290-volume-comparison-weight_shift.bbmodel) |
| R2-M0344 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel](../../final-review-r2/models/posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel) |
| R2-M0345 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-thin-s280-explicit-opening0p5-forward.bbmodel](../../final-review-r2/models/posture-bust-thin-s280-explicit-opening0p5-forward.bbmodel) |
| R2-M0346 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-thin-s280-explicit-opening0p5-imposing.bbmodel](../../final-review-r2/models/posture-bust-thin-s280-explicit-opening0p5-imposing.bbmodel) |
| R2-M0347 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-thin-s280-explicit-opening0p5-natural.bbmodel](../../final-review-r2/models/posture-bust-thin-s280-explicit-opening0p5-natural.bbmodel) |
| R2-M0348 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-thin-s280-explicit-opening0p5-upright.bbmodel](../../final-review-r2/models/posture-bust-thin-s280-explicit-opening0p5-upright.bbmodel) |
| R2-M0349 | REVIEW_REQUIRED / RETAIN_PASSING_SHAPE | [posture-bust-thin-s280-explicit-opening0p5-weight_shift.bbmodel](../../final-review-r2/models/posture-bust-thin-s280-explicit-opening0p5-weight_shift.bbmodel) |
| R2-M0350 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [LifeRP_B-M2_open_plain_v16.bbmodel](../../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_open_plain_v16.bbmodel) |
| R2-M0351 | REVIEW_REQUIRED / RETAIN_NO_EXTERNAL_CONTOUR | [LifeRP_B-M2_relaxed_down_plain_v16.bbmodel](../../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_relaxed_down_plain_v16.bbmodel) |
| R2-M0073 | REVIEW_REQUIRED / RETAIN_ORIGINAL_DIAGNOSTIC | [AGE-F-25-low-default-size-REJECTED.bbmodel](../../final-review-r1/diagnostics/age/AGE-F-25-low-default-size-REJECTED.bbmodel) |
| R2-M0074 | REVIEW_REQUIRED / RETAIN_ORIGINAL_DIAGNOSTIC | [lean-standard-size.bbmodel](../../final-review-r1/diagnostics/lean-standard-size.bbmodel) |
| R2-M0075 | REVIEW_REQUIRED / RETAIN_ORIGINAL_DIAGNOSTIC | [oversize-standard.bbmodel](../../final-review-r1/diagnostics/oversize-standard.bbmodel) |
| R2-M0076 | REVIEW_REQUIRED / RETAIN_ORIGINAL_DIAGNOSTIC | [posture-F-standard-braced.bbmodel](../../final-review-r1/diagnostics/postures/posture-F-standard-braced.bbmodel) |
| R2-M0077 | REVIEW_REQUIRED / RETAIN_ORIGINAL_DIAGNOSTIC | [thin-standard-size.bbmodel](../../final-review-r1/diagnostics/thin-standard-size.bbmodel) |
| R2-M0274 | REVIEW_REQUIRED / RETAIN_ORIGINAL_DIAGNOSTIC | [age-F-16-low-lean-default-anchor-REJECTED.bbmodel](../../final-review-r2/diagnostics/age-F-16-low-lean-default-anchor-REJECTED.bbmodel) |
| R2-M0275 | REVIEW_REQUIRED / RETAIN_ORIGINAL_DIAGNOSTIC | [bust-thin-initial-placement__measurement.bbmodel](../../final-review-r2/diagnostics/bust-thin-initial-placement__measurement.bbmodel) |
| R2-M0276 | REVIEW_REQUIRED / RETAIN_ORIGINAL_DIAGNOSTIC | [posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel](../../final-review-r2/diagnostics/posture-bust-thin-s280-explicit-opening0p5-braced.bbmodel) |
| R2-M0277 | REVIEW_REQUIRED / RETAIN_ORIGINAL_DIAGNOSTIC | [posture-bust-thin-s280-explicit-opening0p5-forward.bbmodel](../../final-review-r2/diagnostics/posture-bust-thin-s280-explicit-opening0p5-forward.bbmodel) |
| standard-junction | REVIEW_REQUIRED / COMPARISON_CANDIDATE_REVIEW | [standard-junction__measurement.bbmodel](comparison/standard-junction__measurement.bbmodel) |
| large-extension | REVIEW_REQUIRED / COMPARISON_CANDIDATE_REVIEW | [large-extension__measurement.bbmodel](comparison/large-extension__measurement.bbmodel) |
| pose-small-broad-root-natural | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-small-broad-root-natural-approved-reference.bbmodel](postures/pose-small-broad-root-natural-approved-reference.bbmodel) |
| pose-small-broad-root-upright | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-small-broad-root-upright-approved-reference.bbmodel](postures/pose-small-broad-root-upright-approved-reference.bbmodel) |
| pose-small-broad-root-imposing | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-small-broad-root-imposing-approved-reference.bbmodel](postures/pose-small-broad-root-imposing-approved-reference.bbmodel) |
| pose-small-broad-root-weight_shift | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-small-broad-root-weight_shift-approved-reference.bbmodel](postures/pose-small-broad-root-weight_shift-approved-reference.bbmodel) |
| pose-middle-broad-root-natural | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-middle-broad-root-natural-approved-reference.bbmodel](postures/pose-middle-broad-root-natural-approved-reference.bbmodel) |
| pose-middle-broad-root-upright | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-middle-broad-root-upright-approved-reference.bbmodel](postures/pose-middle-broad-root-upright-approved-reference.bbmodel) |
| pose-middle-broad-root-forward | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-middle-broad-root-forward-approved-reference.bbmodel](postures/pose-middle-broad-root-forward-approved-reference.bbmodel) |
| pose-middle-broad-root-imposing | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-middle-broad-root-imposing-approved-reference.bbmodel](postures/pose-middle-broad-root-imposing-approved-reference.bbmodel) |
| pose-middle-broad-root-weight_shift | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-middle-broad-root-weight_shift-approved-reference.bbmodel](postures/pose-middle-broad-root-weight_shift-approved-reference.bbmodel) |
| pose-middle-broad-root-braced | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-middle-broad-root-braced-approved-reference.bbmodel](postures/pose-middle-broad-root-braced-approved-reference.bbmodel) |
| pose-large-retained-natural | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-retained-natural.bbmodel](postures/pose-large-retained-natural.bbmodel) |
| pose-large-retained-upright | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-retained-upright.bbmodel](postures/pose-large-retained-upright.bbmodel) |
| pose-large-retained-forward | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-retained-forward.bbmodel](postures/pose-large-retained-forward.bbmodel) |
| pose-large-retained-imposing | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-retained-imposing.bbmodel](postures/pose-large-retained-imposing.bbmodel) |
| pose-large-retained-weight_shift | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-retained-weight_shift.bbmodel](postures/pose-large-retained-weight_shift.bbmodel) |
| pose-large-retained-braced | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-retained-braced.bbmodel](postures/pose-large-retained-braced.bbmodel) |
| pose-large-extension-natural | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-extension-natural.bbmodel](postures/pose-large-extension-natural.bbmodel) |
| pose-large-extension-upright | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-extension-upright.bbmodel](postures/pose-large-extension-upright.bbmodel) |
| pose-large-extension-forward | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-extension-forward.bbmodel](postures/pose-large-extension-forward.bbmodel) |
| pose-large-extension-imposing | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-extension-imposing.bbmodel](postures/pose-large-extension-imposing.bbmodel) |
| pose-large-extension-weight_shift | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-extension-weight_shift.bbmodel](postures/pose-large-extension-weight_shift.bbmodel) |
| pose-large-extension-braced | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-large-extension-braced.bbmodel](postures/pose-large-extension-braced.bbmodel) |
| pose-F-lean-cube-small-natural | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-small-natural.bbmodel](postures/pose-F-lean-cube-small-natural.bbmodel) |
| pose-F-lean-cube-small-upright | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-small-upright.bbmodel](postures/pose-F-lean-cube-small-upright.bbmodel) |
| pose-F-lean-cube-small-forward | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-small-forward.bbmodel](postures/pose-F-lean-cube-small-forward.bbmodel) |
| pose-F-lean-cube-small-imposing | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-small-imposing.bbmodel](postures/pose-F-lean-cube-small-imposing.bbmodel) |
| pose-F-lean-cube-small-weight_shift | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-small-weight_shift.bbmodel](postures/pose-F-lean-cube-small-weight_shift.bbmodel) |
| pose-F-lean-cube-small-braced | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-small-braced.bbmodel](postures/pose-F-lean-cube-small-braced.bbmodel) |
| pose-F-lean-cube-large-natural | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-large-natural.bbmodel](postures/pose-F-lean-cube-large-natural.bbmodel) |
| pose-F-lean-cube-large-upright | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-large-upright.bbmodel](postures/pose-F-lean-cube-large-upright.bbmodel) |
| pose-F-lean-cube-large-forward | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-large-forward.bbmodel](postures/pose-F-lean-cube-large-forward.bbmodel) |
| pose-F-lean-cube-large-imposing | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-large-imposing.bbmodel](postures/pose-F-lean-cube-large-imposing.bbmodel) |
| pose-F-lean-cube-large-weight_shift | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-large-weight_shift.bbmodel](postures/pose-F-lean-cube-large-weight_shift.bbmodel) |
| pose-F-lean-cube-large-braced | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-lean-cube-large-braced.bbmodel](postures/pose-F-lean-cube-large-braced.bbmodel) |
| pose-F-thorax-low-cube-small-natural | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-small-natural.bbmodel](postures/pose-F-thorax-low-cube-small-natural.bbmodel) |
| pose-F-thorax-low-cube-small-upright | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-small-upright.bbmodel](postures/pose-F-thorax-low-cube-small-upright.bbmodel) |
| pose-F-thorax-low-cube-small-forward | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-small-forward.bbmodel](postures/pose-F-thorax-low-cube-small-forward.bbmodel) |
| pose-F-thorax-low-cube-small-imposing | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-small-imposing.bbmodel](postures/pose-F-thorax-low-cube-small-imposing.bbmodel) |
| pose-F-thorax-low-cube-small-weight_shift | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-small-weight_shift.bbmodel](postures/pose-F-thorax-low-cube-small-weight_shift.bbmodel) |
| pose-F-thorax-low-cube-small-braced | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-small-braced.bbmodel](postures/pose-F-thorax-low-cube-small-braced.bbmodel) |
| pose-F-thorax-low-cube-middle-natural | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-middle-natural.bbmodel](postures/pose-F-thorax-low-cube-middle-natural.bbmodel) |
| pose-F-thorax-low-cube-middle-upright | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-middle-upright.bbmodel](postures/pose-F-thorax-low-cube-middle-upright.bbmodel) |
| pose-F-thorax-low-cube-middle-forward | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-middle-forward.bbmodel](postures/pose-F-thorax-low-cube-middle-forward.bbmodel) |
| pose-F-thorax-low-cube-middle-imposing | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-middle-imposing.bbmodel](postures/pose-F-thorax-low-cube-middle-imposing.bbmodel) |
| pose-F-thorax-low-cube-middle-weight_shift | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-middle-weight_shift.bbmodel](postures/pose-F-thorax-low-cube-middle-weight_shift.bbmodel) |
| pose-F-thorax-low-cube-middle-braced | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-middle-braced.bbmodel](postures/pose-F-thorax-low-cube-middle-braced.bbmodel) |
| pose-F-thorax-low-cube-large-natural | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-large-natural.bbmodel](postures/pose-F-thorax-low-cube-large-natural.bbmodel) |
| pose-F-thorax-low-cube-large-upright | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-large-upright.bbmodel](postures/pose-F-thorax-low-cube-large-upright.bbmodel) |
| pose-F-thorax-low-cube-large-forward | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-large-forward.bbmodel](postures/pose-F-thorax-low-cube-large-forward.bbmodel) |
| pose-F-thorax-low-cube-large-imposing | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-large-imposing.bbmodel](postures/pose-F-thorax-low-cube-large-imposing.bbmodel) |
| pose-F-thorax-low-cube-large-weight_shift | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-F-thorax-low-cube-large-weight_shift.bbmodel](postures/pose-F-thorax-low-cube-large-weight_shift.bbmodel) |
| pose-F-thorax-low-cube-large-braced | NUMERIC_FAILURE_DIAGNOSTIC / STATIC_FAILURE_DIAGNOSTIC | [pose-F-thorax-low-cube-large-braced.bbmodel](../diagnostics/postures/pose-F-thorax-low-cube-large-braced.bbmodel) |
| pose-thin-large-position-alternative-natural | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-thin-large-position-alternative-natural.bbmodel](postures/pose-thin-large-position-alternative-natural.bbmodel) |
| pose-thin-large-position-alternative-upright | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-thin-large-position-alternative-upright.bbmodel](postures/pose-thin-large-position-alternative-upright.bbmodel) |
| pose-thin-large-position-alternative-forward | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-thin-large-position-alternative-forward.bbmodel](postures/pose-thin-large-position-alternative-forward.bbmodel) |
| pose-thin-large-position-alternative-imposing | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-thin-large-position-alternative-imposing.bbmodel](postures/pose-thin-large-position-alternative-imposing.bbmodel) |
| pose-thin-large-position-alternative-weight_shift | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-thin-large-position-alternative-weight_shift.bbmodel](postures/pose-thin-large-position-alternative-weight_shift.bbmodel) |
| pose-thin-large-position-alternative-braced | REVIEW_REQUIRED / NUMERIC_PASS_REVIEW_REQUIRED | [pose-thin-large-position-alternative-braced.bbmodel](postures/pose-thin-large-position-alternative-braced.bbmodel) |
| thin-large-position-alternative__measurement | REVIEW_REQUIRED / EXPLICIT_POSITION_ALTERNATIVE_REVIEW | [body-thin-large-position-alternative__measurement.bbmodel](postures/body-thin-large-position-alternative__measurement.bbmodel) |
| thin-large-position-alternative__T | REVIEW_REQUIRED / EXPLICIT_POSITION_ALTERNATIVE_REVIEW | [body-thin-large-position-alternative__T.bbmodel](postures/body-thin-large-position-alternative__T.bbmodel) |
| thin-large-position-alternative__seat | REVIEW_REQUIRED / EXPLICIT_POSITION_ALTERNATIVE_REVIEW | [body-thin-large-position-alternative__seat.bbmodel](postures/body-thin-large-position-alternative__seat.bbmodel) |

## 承認前の履歴

以下は現行入力・現行姿勢に数えない。原本のバイトを保持し、現行との混同を防ぐ。

| 原本 | SHA-256 |
|---|---|
| [middle-broad-root__measurement.bbmodel](comparison/middle-broad-root__measurement.bbmodel) | 14a8adbbf534ecc6bc6743f6fabc0b05fbde071163b88e338d257e26de7ef98e |
| [small-broad-root__measurement.bbmodel](comparison/small-broad-root__measurement.bbmodel) | 8452b0a0c6a9f63ea67a0815e17ad3df56903c3035cc9d28ebb548e40b4301ed |
| [pose-middle-broad-root-braced.bbmodel](postures/pose-middle-broad-root-braced.bbmodel) | 477f03f4269c516ac05d72aa67546d6963785330a4e593fc648e0acbc3fd620e |
| [pose-middle-broad-root-forward.bbmodel](postures/pose-middle-broad-root-forward.bbmodel) | 7072eda66471ce93b07bccfcf2807d24b43963abdc8a3a83e6995ddf6b937977 |
| [pose-middle-broad-root-imposing.bbmodel](postures/pose-middle-broad-root-imposing.bbmodel) | 53677885e248aa7f3c59e7617aee8a78c3057c2e4c133669b3f7df246e05f170 |
| [pose-middle-broad-root-natural.bbmodel](postures/pose-middle-broad-root-natural.bbmodel) | 3ba5b997d6f8d620a35c68f85b78419899d7bfe8f8596d183315567c6b298f13 |
| [pose-middle-broad-root-upright.bbmodel](postures/pose-middle-broad-root-upright.bbmodel) | 31d029d312e48e9ba34e148412219aa09b660e10f622947a60c13359f9541789 |
| [pose-middle-broad-root-weight_shift.bbmodel](postures/pose-middle-broad-root-weight_shift.bbmodel) | 79a07a120bb358dc546fb627736061d0844fec14ca344f4f7c3ed7b4c7aa81cb |
| [pose-small-broad-root-braced.bbmodel](postures/pose-small-broad-root-braced.bbmodel) | 6663e8b2c989a72241462bfcaf96ba98f4adae0a345e05c0d64e9441ef11fe27 |
| [pose-small-broad-root-forward.bbmodel](postures/pose-small-broad-root-forward.bbmodel) | 8761cd1e4d53ed9e75f3560389992eee9881d8126ca8bc371f6f75174617d4a8 |
| [pose-small-broad-root-imposing.bbmodel](postures/pose-small-broad-root-imposing.bbmodel) | 7617695839fcbcf855e5facb74a606a2035e031552dc3ed4c2b7f9d919e5d2e3 |
| [pose-small-broad-root-natural.bbmodel](postures/pose-small-broad-root-natural.bbmodel) | b73b6d93ba84ce12f6b3398cc98365b634f858d70e60614044439dfc489102b8 |
| [pose-small-broad-root-upright.bbmodel](postures/pose-small-broad-root-upright.bbmodel) | 8c06bd1917e3046cba17d86a48abc734e43e9330c42d0b0e9bfa004826af6925 |
| [pose-small-broad-root-weight_shift.bbmodel](postures/pose-small-broad-root-weight_shift.bbmodel) | 76cfdbb49931b5b52b1d200e91ba00e516c24dfcf54a5dc01c7ccd18b0399529 |
