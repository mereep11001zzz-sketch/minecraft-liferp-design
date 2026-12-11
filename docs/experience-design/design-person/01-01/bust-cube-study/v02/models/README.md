# BUST-PIVOT v02｜編集原本27点

**自然さの外観合格は0件。正式採用した原本はない。** このフォルダには、形態の独立性・支点・胸郭への収まりを確認する27点の全身Blockbench原本を保存する。失敗例と未補正の対照も含む。「離れ＋下がり」や小・標準・大の展開原本は作っていない。

[版のREADME](../README.md) ／ [24頁の比較PDF](../review.pdf) ／ [一括ZIP](../editable-models.zip) ／ [全精度CSV](../data/parameters.csv) ／ [独立数値検証](../data/independent-verification.json)

## 原本の共通条件と開き方

各 `.bbmodel` を取得してBlockbenchで編集する形式。頭・腕・手・脚を含む全身で、胸は左右各1個・一辺2.40uの立方体。他の27要素は対応するR5胸郭ケースを保持し、追加箱・メッシュ・面加工はない。原本内の埋め込みテクスチャとアウトライナーも保つ。

座標は+Yが上、−Zが前。回転は `Rz @ Ry @ Rx`。下記のX角度とworld-Y角度は右／左の順で、Z角度は全例0°。左右が同じ値の欄は1値だけを示す。出幅は胸郭前面から全頂点の最小Zまでの距離。表示は小数4桁で、原本・CSVの精度は丸めていない。

`PASS` は数値上の接続・境界余裕・正面での前側稜線の水平性を検証した状態。`EXPECTED_FAIL` は意図して保存した境界失敗であり、合格ではない。独立数値検証は27点・54立方体・1,235項目を確認し、23 PASS／4 EXPECTED_FAIL、想定外0件。外観を数値検証で判定していない。

不採用理由は[PDFの診断コメント](../review.pdf)に対応する。独立目視で確認した14例は[visual-review.json](../data/visual-review.json)に画像と理由を個別保存し、残りは薄い胸郭での幾何診断・失敗例・未補正対照を含む。全27例を独立目視14例と同じ確認範囲だったとは扱わない。

## 標準胸郭：15点

| 原本ID・編集ファイル | X角度 右／左 | world-Y角度 右／左 | 出幅u 右／左 | geometry_status | 採否・外観を通さなかった理由 |
|---|---:|---:|---:|---|---|
| [pivot-preserved](F-pivot-preserved__measurement.bbmodel) | -15° | 0° | 0.6400 | `PASS` | 不採用。広い矩形平面と脇の段差が残る。 |
| [near](F-near__measurement.bbmodel) | -15° | 0° | 0.6400 | `PASS` | 不採用。間隔は変わるが、2枚の板を寄せた印象。 |
| [far](F-far__measurement.bbmodel) | -15° | 0° | 0.6400 | `PASS` | 不採用。脇近くの矩形境界と別パーツ感が残る。 |
| [high](F-high__measurement.bbmodel) | -5° | 0° | 0.6400 | `PASS` | 不採用。大きな縦の平面と下から見える棚が残る。 |
| [lower25](F-lower25__measurement.bbmodel) | -25° | 0° | 0.6400 | `PASS` | 不採用。短い矩形の塊で、自然な付け根に見えない。 |
| [lower40](F-lower40__measurement.bbmodel) | -40° | 0° | 0.6400 | `PASS` | 不採用。水平くさびに見え、下側が高く戻るため下垂ではない。 |
| [lower60-rejected](F-lower60-rejected__measurement.bbmodel) | -60° | 0° | 0.6400 | `EXPECTED_FAIL` | 不採用。上端へ0.1461u突出。形と収まりの失敗例。 |
| [high-raw](F-high-raw__measurement.bbmodel) | -5° | 0° | 0.5535 | `PASS` | 未補正の対照。出幅0.5535uで、同出幅の合格案に数えない。 |
| [lower40-raw](F-lower40-raw__measurement.bbmodel) | -40° | 0° | 0.7341 | `PASS` | 未補正の対照。出幅0.7341uで、回転による出幅変化を確認。 |
| [outward05](F-outward05__measurement.bbmodel) | -15° | -5° / 5° | 0.6400 | `PASS` | 不採用。向きは変わるが、四角い板を外へ開いた印象。 |
| [outward10](F-outward10__measurement.bbmodel) | -15° | -10° / 10° | 0.6400 | `PASS` | 不採用。方向差は明瞭だが、盾状の面が残る。 |
| [asym-spacing](F-asym-spacing__measurement.bbmodel) | -15° | 0° | 0.6400 | `PASS` | 不採用。間隔差は読めるが、部品位置の不揃いに見える。 |
| [asym-pitch](F-asym-pitch__measurement.bbmodel) | -5° / -25° | 0° | 0.6400 | `PASS` | 不採用。長い板と短いくさびの組合せに見える。 |
| [deep65](F-deep65__measurement.bbmodel) | -65° | 0° | 0.6400 | `PASS` | 不採用。修正支点でも長い上面と短い下面のくさびに見える。 |
| [deep75](F-deep75__measurement.bbmodel) | -75° | 0° | 0.6400 | `PASS` | 不採用。下向きの縦長板と明瞭な底面が残る。 |

## Lean：6点

| 原本ID・編集ファイル | X角度 右／左 | world-Y角度 右／左 | 出幅u 右／左 | geometry_status | 採否・外観を通さなかった理由 |
|---|---:|---:|---:|---|---|
| [lean-base](F-lean-base__measurement.bbmodel) | -15° | 0° | 0.6400 | `PASS` | 不採用。胸郭へ登録し直しても基準の平面感を継承。 |
| [lean-lower25](F-lean-lower25__measurement.bbmodel) | -25° | 0° | 0.6400 | `PASS` | 外観合格なし。背面余裕0.0706uの幾何診断として保存。 |
| [lean-lower40](F-lean-lower40__measurement.bbmodel) | -40° | 0° | 0.6400 | `EXPECTED_FAIL` | 不採用。背面へ0.1212u突出し、外観合格へ進めない。 |
| [lean-outward05](F-lean-outward05__measurement.bbmodel) | -15° | -5° / 5° | 0.6400 | `PASS` | 不採用。背面余裕0.1226uだが板状の境界が残る。 |
| [lean-outward10](F-lean-outward10__measurement.bbmodel) | -15° | -10° / 10° | 0.6400 | `EXPECTED_FAIL` | 不採用。背面へ0.0515u突出。 |
| [lean-deep65](F-lean-deep65__measurement.bbmodel) | -65° | 0° | 0.6400 | `PASS` | 不採用。収まりを改善しても矩形のくさびの別パーツ感が残る。 |

## 薄い胸郭：6点

| 原本ID・編集ファイル | X角度 右／左 | world-Y角度 右／左 | 出幅u 右／左 | geometry_status | 採否・外観を通さなかった理由 |
|---|---:|---:|---:|---|---|
| [thin-base](F-thin-base__measurement.bbmodel) | -15° | 0° | 0.6400 | `PASS` | 不採用。胸郭へ登録し直しても板状の外観を継承。 |
| [thin-lower25](F-thin-lower25__measurement.bbmodel) | -25° | 0° | 0.6400 | `PASS` | 不採用。背面余裕0.1506uでも矩形の別パーツ感が残る。 |
| [thin-lower40](F-thin-lower40__measurement.bbmodel) | -40° | 0° | 0.6400 | `EXPECTED_FAIL` | 不採用。背面へ0.0412u突出。小さくても許容しない。 |
| [thin-outward05](F-thin-outward05__measurement.bbmodel) | -15° | -5° / 5° | 0.6400 | `PASS` | 不採用。方向差は読めるが自然な接続に見えない。 |
| [thin-outward10](F-thin-outward10__measurement.bbmodel) | -15° | -10° / 10° | 0.6400 | `PASS` | 外観合格なし。背面余裕0.0285uだけの幾何診断として保存。 |
| [thin-deep65](F-thin-deep65__measurement.bbmodel) | -65° | 0° | 0.6400 | `PASS` | 不採用。長い上面と下面の硬い接線が残る。 |

## 支点・補正を編集する前に見る箇所

基準は `pivot-preserved`。右P=(1.40,20.20,−1.35)u、左はXを鏡像、X角度−15°、出幅0.64u。最前辺はY=20.62u・Z=−2.24u。支点移設時は回転前from/toへ(0,+0.216037797182652,+0.139030013545788)uを加え、各8頂点の位置を保持した。

各原本の支点は前後補正後の値で保存する。角度を変えたうえで出幅を0.64uへ揃える場合、箱と支点をworld-Z方向へ一緒に補正し、支点が胸郭・立方体の両方に含まれることを再確認する。下がり試行を箱全体のY移動で作っていない。`high-raw` と `lower40-raw` は前後補正を加えない比較用で、同じ出幅の候補ではない。

Leanは胸郭前面Z=−1.31u、薄い胸郭はZ=−1.35uへ登録し直す。出幅0.64uを揃えた結果でも背面余裕は同じにならない。`deep65` 系・`deep75` は別の支点候補へ形を保って置き直した追加診断であり、初期支点での回転範囲の合格を示すものではない。

外向きでは、正面で水平な前側稜線の両端Zは異なる。厳密な最小Zの点と、その稜線を区別する。また `lower40` などで最前辺が下がっても、下面が胸郭へ戻る位置は上がるため、自然な下垂輪郭とは判定しない。

[parameters.csv](../data/parameters.csv)は左右別のP・回転・補正前後の出幅・ΔZ・最前辺Y・各境界余裕・SHA-256を収録する。[case-metrics.json](../data/case-metrics.json)と[pivot-checkpoint.json](../data/pivot-checkpoint.json)には全頂点と接続検査を保存している。原本を変えた場合、以前の幾何PASSと目視結果をそのまま引き継がない。

## 保全と未実施範囲

小さめ1体とR5比較は `51ca209cc41a3e8e7947d1c5123f1b5d3001b3d9` で先行保存し、その後に診断原本を追加した。v01の初期試作は `744a28c4ea47c4e8d810d9d87fa2bb280452db1f`。標準B-M2 v16・B-F2 v17、既存R5、骨格・体格・姿勢の原本を上書きしていない。

保存JSONを読み直した独立検証と描画を行った。Blockbench GUIでの手動インポート、動作中の変形、服との接触、MOD実機は未検証。01-02・MOD実装・正式採用へ進めていない。
