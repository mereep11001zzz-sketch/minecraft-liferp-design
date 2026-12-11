# BODY-R2｜現行の編集原本

版：P01-01-BODY-R2。正式採用待ち。現行72体格×3姿勢＝216身体原本参照。表のファイルが現行版の選択であり、同名のBODY-R1ファイルを無条件に選ばない。変更がない45体格は、元のBODY-R1ファイルへ直接リンクする。

男性B-M2 v16・女性B-F2 v17の固定標準原本は保持。見た目入力の筋肉量・体脂肪・バストは医学的な測定値と対応させない。M10測定直立と、別原本の静止姿勢を混同しない。

[PDF](../review.pdf) ／ [設計](../design.md) ／ [正確な入力・パス](../data/cases.json) ／ [寸法表](../data/measurements.csv)

## 体格原本

| ID | どんな状態か | 本版での扱い | 測定用 | T | 座位・仰臥 |
|---|---|---|---|---|---|
| `M-standard` | 成人標準 | 既存・保持 | [measurement](../../body-r1/models/M-standard__measurement.bbmodel) | [T](../../body-r1/models/M-standard__T.bbmodel) | [seat](../../body-r1/models/M-standard__seat.bbmodel) |
| `M-lean` | 細身 | 既存・差分更新 | [measurement](M-lean__measurement.bbmodel) | [T](M-lean__T.bbmodel) | [seat](M-lean__seat.bbmodel) |
| `M-muscle-high` | 筋肉の張り | 既存・保持 | [measurement](../../body-r1/models/M-muscle-high__measurement.bbmodel) | [T](../../body-r1/models/M-muscle-high__T.bbmodel) | [seat](../../body-r1/models/M-muscle-high__seat.bbmodel) |
| `M-flesh-high` | 肉付き | 既存・保持 | [measurement](../../body-r1/models/M-flesh-high__measurement.bbmodel) | [T](../../body-r1/models/M-flesh-high__T.bbmodel) | [seat](../../body-r1/models/M-flesh-high__seat.bbmodel) |
| `M-height-low` | 低身長 | 既存・保持 | [measurement](../../body-r1/models/M-height-low__measurement.bbmodel) | [T](../../body-r1/models/M-height-low__T.bbmodel) | [seat](../../body-r1/models/M-height-low__seat.bbmodel) |
| `M-height-high` | 高身長 | 既存・保持 | [measurement](../../body-r1/models/M-height-high__measurement.bbmodel) | [T](../../body-r1/models/M-height-high__T.bbmodel) | [seat](../../body-r1/models/M-height-high__seat.bbmodel) |
| `M-shoulder-low` | 肩・胸郭幅 下限 | 既存・保持 | [measurement](../../body-r1/models/M-shoulder-low__measurement.bbmodel) | [T](../../body-r1/models/M-shoulder-low__T.bbmodel) | [seat](../../body-r1/models/M-shoulder-low__seat.bbmodel) |
| `M-shoulder-high` | 肩・胸郭幅 上限 | 既存・保持 | [measurement](../../body-r1/models/M-shoulder-high__measurement.bbmodel) | [T](../../body-r1/models/M-shoulder-high__T.bbmodel) | [seat](../../body-r1/models/M-shoulder-high__seat.bbmodel) |
| `M-thorax-low` | 胸郭奥行き 下限 | 既存・保持 | [measurement](../../body-r1/models/M-thorax-low__measurement.bbmodel) | [T](../../body-r1/models/M-thorax-low__T.bbmodel) | [seat](../../body-r1/models/M-thorax-low__seat.bbmodel) |
| `M-thorax-high` | 胸郭奥行き 上限 | 既存・保持 | [measurement](../../body-r1/models/M-thorax-high__measurement.bbmodel) | [T](../../body-r1/models/M-thorax-high__T.bbmodel) | [seat](../../body-r1/models/M-thorax-high__seat.bbmodel) |
| `M-hip-low` | 腰骨格幅 下限 | 既存・差分更新 | [measurement](M-hip-low__measurement.bbmodel) | [T](M-hip-low__T.bbmodel) | [seat](M-hip-low__seat.bbmodel) |
| `M-hip-high` | 腰骨格幅 上限 | 既存・保持 | [measurement](../../body-r1/models/M-hip-high__measurement.bbmodel) | [T](../../body-r1/models/M-hip-high__T.bbmodel) | [seat](../../body-r1/models/M-hip-high__seat.bbmodel) |
| `M-leg-low` | 胴長側 | 既存・保持 | [measurement](../../body-r1/models/M-leg-low__measurement.bbmodel) | [T](../../body-r1/models/M-leg-low__T.bbmodel) | [seat](../../body-r1/models/M-leg-low__seat.bbmodel) |
| `M-leg-high` | 脚長側 | 既存・保持 | [measurement](../../body-r1/models/M-leg-high__measurement.bbmodel) | [T](../../body-r1/models/M-leg-high__T.bbmodel) | [seat](../../body-r1/models/M-leg-high__seat.bbmodel) |
| `M-muscle-low` | 筋肉量 下限 | 既存・差分更新 | [measurement](M-muscle-low__measurement.bbmodel) | [T](M-muscle-low__T.bbmodel) | [seat](M-muscle-low__seat.bbmodel) |
| `M-flesh-low` | 肉付き 下限 | 既存・差分更新 | [measurement](M-flesh-low__measurement.bbmodel) | [T](M-flesh-low__T.bbmodel) | [seat](M-flesh-low__seat.bbmodel) |
| `M-tall-lean` | 高身長＋細身 | 既存・差分更新 | [measurement](M-tall-lean__measurement.bbmodel) | [T](M-tall-lean__T.bbmodel) | [seat](M-tall-lean__seat.bbmodel) |
| `M-short-strong` | 低身長＋がっしり | 既存・保持 | [measurement](../../body-r1/models/M-short-strong__measurement.bbmodel) | [T](../../body-r1/models/M-short-strong__T.bbmodel) | [seat](../../body-r1/models/M-short-strong__seat.bbmodel) |
| `M-mixed-edge` | 骨格＋量感の境界 | 既存・保持 | [measurement](../../body-r1/models/M-mixed-edge__measurement.bbmodel) | [T](../../body-r1/models/M-mixed-edge__T.bbmodel) | [seat](../../body-r1/models/M-mixed-edge__seat.bbmodel) |
| `M-age-0p5` | 乳児 | 既存・保持 | [measurement](../../body-r1/models/M-age-0p5__measurement.bbmodel) | [T](../../body-r1/models/M-age-0p5__T.bbmodel) | [supine](../../body-r1/models/M-age-0p5__supine.bbmodel) |
| `M-age-3` | 歩行幼児 | 既存・保持 | [measurement](../../body-r1/models/M-age-3__measurement.bbmodel) | [T](../../body-r1/models/M-age-3__T.bbmodel) | [seat](../../body-r1/models/M-age-3__seat.bbmodel) |
| `M-age-6` | 学童入口 | 既存・保持 | [measurement](../../body-r1/models/M-age-6__measurement.bbmodel) | [T](../../body-r1/models/M-age-6__T.bbmodel) | [seat](../../body-r1/models/M-age-6__seat.bbmodel) |
| `M-age-10` | 小学生 | 既存・保持 | [measurement](../../body-r1/models/M-age-10__measurement.bbmodel) | [T](../../body-r1/models/M-age-10__T.bbmodel) | [seat](../../body-r1/models/M-age-10__seat.bbmodel) |
| `M-age-13` | 中学生・補間 | 既存・保持 | [measurement](../../body-r1/models/M-age-13__measurement.bbmodel) | [T](../../body-r1/models/M-age-13__T.bbmodel) | [seat](../../body-r1/models/M-age-13__seat.bbmodel) |
| `M-age-16` | 高校生 | 既存・保持 | [measurement](../../body-r1/models/M-age-16__measurement.bbmodel) | [T](../../body-r1/models/M-age-16__T.bbmodel) | [seat](../../body-r1/models/M-age-16__seat.bbmodel) |
| `M-age-70` | 高齢者 | 既存・保持 | [measurement](../../body-r1/models/M-age-70__measurement.bbmodel) | [T](../../body-r1/models/M-age-70__T.bbmodel) | [seat](../../body-r1/models/M-age-70__seat.bbmodel) |
| `M-age-10-low` | 10歳・低身長端 | 既存・保持 | [measurement](../../body-r1/models/M-age-10-low__measurement.bbmodel) | [T](../../body-r1/models/M-age-10-low__T.bbmodel) | [seat](../../body-r1/models/M-age-10-low__seat.bbmodel) |
| `M-age-10-high` | 10歳・高身長端 | 既存・保持 | [measurement](../../body-r1/models/M-age-10-high__measurement.bbmodel) | [T](../../body-r1/models/M-age-10-high__T.bbmodel) | [seat](../../body-r1/models/M-age-10-high__seat.bbmodel) |
| `F-standard` | 成人標準 | 既存・保持 | [measurement](../../body-r1/models/F-standard__measurement.bbmodel) | [T](../../body-r1/models/F-standard__T.bbmodel) | [seat](../../body-r1/models/F-standard__seat.bbmodel) |
| `F-lean` | 細身 | 既存・差分更新 | [measurement](F-lean__measurement.bbmodel) | [T](F-lean__T.bbmodel) | [seat](F-lean__seat.bbmodel) |
| `F-muscle-high` | 筋肉の張り | 既存・保持 | [measurement](../../body-r1/models/F-muscle-high__measurement.bbmodel) | [T](../../body-r1/models/F-muscle-high__T.bbmodel) | [seat](../../body-r1/models/F-muscle-high__seat.bbmodel) |
| `F-flesh-high` | 肉付き | 既存・保持 | [measurement](../../body-r1/models/F-flesh-high__measurement.bbmodel) | [T](../../body-r1/models/F-flesh-high__T.bbmodel) | [seat](../../body-r1/models/F-flesh-high__seat.bbmodel) |
| `F-height-low` | 低身長 | 既存・保持 | [measurement](../../body-r1/models/F-height-low__measurement.bbmodel) | [T](../../body-r1/models/F-height-low__T.bbmodel) | [seat](../../body-r1/models/F-height-low__seat.bbmodel) |
| `F-height-high` | 高身長 | 既存・保持 | [measurement](../../body-r1/models/F-height-high__measurement.bbmodel) | [T](../../body-r1/models/F-height-high__T.bbmodel) | [seat](../../body-r1/models/F-height-high__seat.bbmodel) |
| `F-shoulder-low` | 肩・胸郭幅 下限 | 既存・保持 | [measurement](../../body-r1/models/F-shoulder-low__measurement.bbmodel) | [T](../../body-r1/models/F-shoulder-low__T.bbmodel) | [seat](../../body-r1/models/F-shoulder-low__seat.bbmodel) |
| `F-shoulder-high` | 肩・胸郭幅 上限 | 既存・保持 | [measurement](../../body-r1/models/F-shoulder-high__measurement.bbmodel) | [T](../../body-r1/models/F-shoulder-high__T.bbmodel) | [seat](../../body-r1/models/F-shoulder-high__seat.bbmodel) |
| `F-thorax-low` | 胸郭奥行き 下限 | 既存・差分更新 | [measurement](F-thorax-low__measurement.bbmodel) | [T](F-thorax-low__T.bbmodel) | [seat](F-thorax-low__seat.bbmodel) |
| `F-thorax-high` | 胸郭奥行き 上限 | 既存・保持 | [measurement](../../body-r1/models/F-thorax-high__measurement.bbmodel) | [T](../../body-r1/models/F-thorax-high__T.bbmodel) | [seat](../../body-r1/models/F-thorax-high__seat.bbmodel) |
| `F-hip-low` | 腰骨格幅 下限 | 既存・差分更新 | [measurement](F-hip-low__measurement.bbmodel) | [T](F-hip-low__T.bbmodel) | [seat](F-hip-low__seat.bbmodel) |
| `F-hip-high` | 腰骨格幅 上限 | 既存・保持 | [measurement](../../body-r1/models/F-hip-high__measurement.bbmodel) | [T](../../body-r1/models/F-hip-high__T.bbmodel) | [seat](../../body-r1/models/F-hip-high__seat.bbmodel) |
| `F-leg-low` | 胴長側 | 既存・保持 | [measurement](../../body-r1/models/F-leg-low__measurement.bbmodel) | [T](../../body-r1/models/F-leg-low__T.bbmodel) | [seat](../../body-r1/models/F-leg-low__seat.bbmodel) |
| `F-leg-high` | 脚長側 | 既存・保持 | [measurement](../../body-r1/models/F-leg-high__measurement.bbmodel) | [T](../../body-r1/models/F-leg-high__T.bbmodel) | [seat](../../body-r1/models/F-leg-high__seat.bbmodel) |
| `F-muscle-low` | 筋肉量 下限 | 既存・差分更新 | [measurement](F-muscle-low__measurement.bbmodel) | [T](F-muscle-low__T.bbmodel) | [seat](F-muscle-low__seat.bbmodel) |
| `F-flesh-low` | 肉付き 下限 | 既存・差分更新 | [measurement](F-flesh-low__measurement.bbmodel) | [T](F-flesh-low__T.bbmodel) | [seat](F-flesh-low__seat.bbmodel) |
| `F-tall-lean` | 高身長＋細身 | 既存・差分更新 | [measurement](F-tall-lean__measurement.bbmodel) | [T](F-tall-lean__T.bbmodel) | [seat](F-tall-lean__seat.bbmodel) |
| `F-short-strong` | 低身長＋がっしり | 既存・保持 | [measurement](../../body-r1/models/F-short-strong__measurement.bbmodel) | [T](../../body-r1/models/F-short-strong__T.bbmodel) | [seat](../../body-r1/models/F-short-strong__seat.bbmodel) |
| `F-mixed-edge` | 骨格＋量感の境界 | 既存・保持 | [measurement](../../body-r1/models/F-mixed-edge__measurement.bbmodel) | [T](../../body-r1/models/F-mixed-edge__T.bbmodel) | [seat](../../body-r1/models/F-mixed-edge__seat.bbmodel) |
| `F-age-0p5` | 乳児 | 既存・保持 | [measurement](../../body-r1/models/F-age-0p5__measurement.bbmodel) | [T](../../body-r1/models/F-age-0p5__T.bbmodel) | [supine](../../body-r1/models/F-age-0p5__supine.bbmodel) |
| `F-age-3` | 歩行幼児 | 既存・保持 | [measurement](../../body-r1/models/F-age-3__measurement.bbmodel) | [T](../../body-r1/models/F-age-3__T.bbmodel) | [seat](../../body-r1/models/F-age-3__seat.bbmodel) |
| `F-age-6` | 学童入口 | 既存・保持 | [measurement](../../body-r1/models/F-age-6__measurement.bbmodel) | [T](../../body-r1/models/F-age-6__T.bbmodel) | [seat](../../body-r1/models/F-age-6__seat.bbmodel) |
| `F-age-10` | 小学生 | 既存・保持 | [measurement](../../body-r1/models/F-age-10__measurement.bbmodel) | [T](../../body-r1/models/F-age-10__T.bbmodel) | [seat](../../body-r1/models/F-age-10__seat.bbmodel) |
| `F-age-13` | 中学生・補間 | 既存・保持 | [measurement](../../body-r1/models/F-age-13__measurement.bbmodel) | [T](../../body-r1/models/F-age-13__T.bbmodel) | [seat](../../body-r1/models/F-age-13__seat.bbmodel) |
| `F-age-16` | 高校生 | 既存・保持 | [measurement](../../body-r1/models/F-age-16__measurement.bbmodel) | [T](../../body-r1/models/F-age-16__T.bbmodel) | [seat](../../body-r1/models/F-age-16__seat.bbmodel) |
| `F-age-70` | 高齢者 | 既存・保持 | [measurement](../../body-r1/models/F-age-70__measurement.bbmodel) | [T](../../body-r1/models/F-age-70__T.bbmodel) | [seat](../../body-r1/models/F-age-70__seat.bbmodel) |
| `F-age-10-low` | 10歳・低身長端 | 既存・保持 | [measurement](../../body-r1/models/F-age-10-low__measurement.bbmodel) | [T](../../body-r1/models/F-age-10-low__T.bbmodel) | [seat](../../body-r1/models/F-age-10-low__seat.bbmodel) |
| `F-age-10-high` | 10歳・高身長端 | 既存・保持 | [measurement](../../body-r1/models/F-age-10-high__measurement.bbmodel) | [T](../../body-r1/models/F-age-10-high__T.bbmodel) | [seat](../../body-r1/models/F-age-10-high__seat.bbmodel) |
| `M-mass-ll` | 筋肉が少なく、体脂肪が少ない | 追加比較 | [measurement](M-mass-ll__measurement.bbmodel) | [T](M-mass-ll__T.bbmodel) | [seat](M-mass-ll__seat.bbmodel) |
| `M-mass-hl` | 筋肉が多く、体脂肪が少ない | 追加比較 | [measurement](M-mass-hl__measurement.bbmodel) | [T](M-mass-hl__T.bbmodel) | [seat](M-mass-hl__seat.bbmodel) |
| `M-mass-lh` | 筋肉が少なく、体脂肪が多い | 追加比較 | [measurement](M-mass-lh__measurement.bbmodel) | [T](M-mass-lh__T.bbmodel) | [seat](M-mass-lh__seat.bbmodel) |
| `M-mass-hh` | 筋肉が多く、体脂肪が多い | 追加比較 | [measurement](M-mass-hh__measurement.bbmodel) | [T](M-mass-hh__T.bbmodel) | [seat](M-mass-hh__seat.bbmodel) |
| `M-lean-narrow` | 低筋量・低体脂肪で腰骨格が狭い | 追加比較 | [measurement](M-lean-narrow__measurement.bbmodel) | [T](M-lean-narrow__T.bbmodel) | [seat](M-lean-narrow__seat.bbmodel) |
| `F-mass-ll` | 筋肉が少なく、体脂肪が少ない | 追加比較 | [measurement](F-mass-ll__measurement.bbmodel) | [T](F-mass-ll__T.bbmodel) | [seat](F-mass-ll__seat.bbmodel) |
| `F-mass-hl` | 筋肉が多く、体脂肪が少ない | 追加比較 | [measurement](F-mass-hl__measurement.bbmodel) | [T](F-mass-hl__T.bbmodel) | [seat](F-mass-hl__seat.bbmodel) |
| `F-mass-lh` | 筋肉が少なく、体脂肪が多い | 追加比較 | [measurement](F-mass-lh__measurement.bbmodel) | [T](F-mass-lh__T.bbmodel) | [seat](F-mass-lh__seat.bbmodel) |
| `F-mass-hh` | 筋肉が多く、体脂肪が多い | 追加比較 | [measurement](F-mass-hh__measurement.bbmodel) | [T](F-mass-hh__T.bbmodel) | [seat](F-mass-hh__seat.bbmodel) |
| `F-lean-narrow` | 低筋量・低体脂肪で腰骨格が狭い | 追加比較 | [measurement](F-lean-narrow__measurement.bbmodel) | [T](F-lean-narrow__T.bbmodel) | [seat](F-lean-narrow__seat.bbmodel) |
| `F-bust-small` | 標準胸郭・バスト小さめ | 追加比較 | [measurement](F-bust-small__measurement.bbmodel) | [T](F-bust-small__T.bbmodel) | [seat](F-bust-small__seat.bbmodel) |
| `F-bust-large` | 標準胸郭・バスト大きめ | 追加比較 | [measurement](F-bust-large__measurement.bbmodel) | [T](F-bust-large__T.bbmodel) | [seat](F-bust-large__seat.bbmodel) |
| `F-thin-bust-small` | 薄い胸郭・バスト小さめ | 追加比較 | [measurement](F-thin-bust-small__measurement.bbmodel) | [T](F-thin-bust-small__T.bbmodel) | [seat](F-thin-bust-small__seat.bbmodel) |
| `F-thin-bust-large` | 薄い胸郭・バスト大きめ | 追加比較 | [measurement](F-thin-bust-large__measurement.bbmodel) | [T](F-thin-bust-large__T.bbmodel) | [seat](F-thin-bust-large__seat.bbmodel) |
| `F-lean-bust-small` | 細身・薄い胸郭・バスト小さめ | 追加比較 | [measurement](F-lean-bust-small__measurement.bbmodel) | [T](F-lean-bust-small__T.bbmodel) | [seat](F-lean-bust-small__seat.bbmodel) |
| `F-lean-bust-large` | 細身・薄い胸郭・バスト大きめ | 追加比較 | [measurement](F-lean-bust-large__measurement.bbmodel) | [T](F-lean-bust-large__T.bbmodel) | [seat](F-lean-bust-large__seat.bbmodel) |

## 同一体格の静止姿勢6点

頭・肩・骨盤と足裏を比較するための別原本。局所寸法・UV・テクスチャはそれぞれの標準M10と同じ。骨盤・脚・足も元ファイルの要素と一致する。[姿勢の座標と接地](../data/postures.json)。

| 性別 | 自然に立つ | 背筋を伸ばす | 少し前かがみ |
|---|---|---|---|
| 男性 | [前傾2度](posture-M-natural.bbmodel) | [0度](posture-M-upright.bbmodel) | [前傾8度](posture-M-forward.bbmodel) |
| 女性 | [前傾2度](posture-F-natural.bbmodel) | [0度](posture-F-upright.bbmodel) | [前傾8度](posture-F-forward.bbmodel) |

## UV診断

UV診断は既存5体格×チェック／1px線の10点。男性の高身長細身だけ膝のX範囲を更新し、残りはBODY-R1を参照する。

- `M-standard`：[checker](../../body-r1/models/M-standard__T_checker.bbmodel) ／ [lines](../../body-r1/models/M-standard__T_lines.bbmodel)
- `F-standard`：[checker](../../body-r1/models/F-standard__T_checker.bbmodel) ／ [lines](../../body-r1/models/F-standard__T_lines.bbmodel)
- `M-tall-lean`：[checker](M-tall-lean__T_checker.bbmodel) ／ [lines](M-tall-lean__T_lines.bbmodel)
- `F-short-strong`：[checker](../../body-r1/models/F-short-strong__T_checker.bbmodel) ／ [lines](../../body-r1/models/F-short-strong__T_lines.bbmodel)
- `F-age-0p5`：[checker](../../body-r1/models/F-age-0p5__T_checker.bbmodel) ／ [lines](../../body-r1/models/F-age-0p5__T_lines.bbmodel)

## 修正前・不許容の診断用

以下は現行72体格へ含めない。前後比較の「前」または明示した不許容例としてのみ表示する。

- 狭い腰・低筋量・低体脂肪を旧規則で作った膝：[男性](diagnostic-before-M-lean-narrow.bbmodel) ／ [女性](diagnostic-before-F-lean-narrow.bbmodel)。
- 低身長・狭く薄い骨格へ高筋量と高体脂肪を重ねた不許容例：[男性](diagnostic-M-short-narrow-hh.bbmodel) ／ [女性](diagnostic-F-short-narrow-hh.bbmodel)。
- 胸の修正前は未変更のBODY-R1：[細身](../../body-r1/models/F-lean__measurement.bbmodel) ／ [薄い胸郭](../../body-r1/models/F-thorax-low__measurement.bbmodel) ／ [低筋量](../../body-r1/models/F-muscle-low__measurement.bbmodel) ／ [高身長細身](../../body-r1/models/F-tall-lean__measurement.bbmodel)。

## 単独ケースの再現

保存済みケースを同じ内容で取り出す例：

```bash
python docs/experience-design/design-person/01-01/body-r2/tools/create_case.py --case-id F-lean-bust-large --output /tmp/liferp-one-case
```

新しい入力では、個別の数値検査を通しても目視と正式採用は別。既存出力先の上書きや、入力値の黙った切り詰めは行わない。
