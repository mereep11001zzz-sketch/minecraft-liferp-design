# P01-01 BUST-PIVOT v02｜バストの造形と胸郭内の支点

**自然な付け根と、胸郭に装甲を貼ったように見える問題は未解決。外観合格は0件で、正式採用は実施していない。** 支点を移しても元の輪郭を保つ編集と、形の差・胸郭への収まりの診断を保存した版である。数値上の成立を外観合格へ読み替えず、「離れ＋下がり」の組合せと小・標準・大の展開は行っていない。

版ID：`P01-01-BUST-PIVOT-v02`。対象は成人女性の測定直立。標準B-M2 v16・B-F2 v17、既存BODY-R5、骨格・体格・姿勢原本は保持し、01-02・MOD実装へ進めない。

## 開くもの

| 保存物 | 内容 |
|---|---|
| **[比較PDF](review.pdf)** | A3横・24頁。正面・真横・斜め・下から・断面、採否と理由、支点・角度・出幅、見る箇所を日本語で併記。 |
| **[編集原本27点の索引](models/README.md)** | 原本ごとの `geometry_status` と、不採用・診断用保存の理由。個別の `.bbmodel` へ進める。 |
| **[編集原本の一括ZIP](editable-models.zip)** | 同版の27原本をまとめて取得する。 |
| [先行保存した小さめ1体](models/F-pivot-preserved__measurement.bbmodel) | 一辺2.40uの立方体を左右各1個。支点移設後も初期試作の形を維持。 |
| [R5との比較図](figures/checkpoint-R5-vs-pivot.png) | 先行保存した正面・真横・斜め・下からと支点断面。 |
| [出典と実物資料の読み取り](sources.md) | 実在成人のスキャンと、実スキャンから学習した統計形状を区別。 |
| [数値台帳CSV](data/parameters.csv) | 左右別の支点座標・角度・出幅・前後補正・境界余裕・原本SHA-256。 |

形態ラフ4枚の図内表示 `BUST-CUBE-02` は、この比較版に含むラフの識別名である。同じ固定コミットの構成資料として配布する。

このREADMEからの成果物リンクは相対パスで揃えている。GitHubの同じコミットでREADMEを開き、そこからPDF・原本・台帳へ進めば同じ版を確認できる。

## 結果と判定の範囲

[独立数値検証](data/independent-verification.json)は保存した27原本を読み直し、生成処理を読み込まずに**1,235項目**を照合した。全27原本のファイル監査はPASS、幾何条件は23原本がPASS、意図して残した失敗例4原本がEXPECTED_FAIL。想定外の結果は0件だった。これは自然さの合格件数ではない。

[独立目視記録](data/visual-review.json)には、基準・間隔・高低・外向き・左右差・支点再試行など14例の確認画像と不採用理由を保存した。広い矩形平面、脇の段差、下から見える棚状の面が残り、外観合格は得られなかった。PDFには残りの胸郭診断・未補正対照・幾何失敗も含め、全27原本の扱いを載せている。

| 比較軸 | この版で確認したこと | 採否・限界 |
|---|---|---|
| 寄り／離れ | 箱と支点をX方向へ一緒に動かし、向きを保ったまま間隔を変える。 | 操作は成立。基準の板状の外観を引き継ぐため不採用。 |
| 外向き | 付け根の横位置を保ち、方向を変える。 | 間隔とは別操作だが投影幅・接触形が連動。外観不採用。Leanの10°は背面失敗。 |
| トップの高／低 | 付け根を通る左右軸で回転。箱全体のY平行移動は0。 | 上下の面比率と下側の戻り位置も変わる。低い最前辺を下垂輪郭とは呼ばない。 |
| 上側／下側の厚み | トップ高さ・付け根・下側輪郭を固定した独立差を検討。 | 今回の1立方体・面加工なし条件では独立表現できない。候補表には残す。 |
| 下側がなだらか／下へ垂れる | 輪郭の下方への回り込みをトップ高さから分けて検討。 | 曲率・折り返しを独立に持たせられず、下垂として合格した原本はない。 |
| 付け根が狭い／広い | 同じ等辺2.40uの立方体で横幅だけの差を検討。 | 幅だけの独立変更はできない。拡大・yawでは他の量も変わる。 |
| 左右差 | 横位置差と角度差を別々に入力。 | 各側の水平性を照合。元の形の外観不合格は解消しない。 |
| 出幅・サイズ | 主比較の出幅を0.64uへ揃え、未補正対照も保存。 | 小さめは横や下を削らず出幅で扱う方針を維持。サイズ展開は未実施。 |

外向き案では、正面で水平な前側稜線の両端に奥行き差がある。`geometry_status` の水平性はその稜線の両端Yの一致を示す。**厳密な最小Zの点と、水平な前側稜線は同じ集合ではない。** この区別と、数値合格が外観合格を意味しない点を[独立検証の限界](data/independent-verification.json)に残した。

今回の結果は、調べた有限の角度・支点・胸郭・測定直立に対するもの。立方体一般による自然な表現がすべて不可能だと証明したものではない。画像の脇に見える暗い接線も、それだけで実際の空洞とは断定しない。

## 小さめ1体の支点移設と先行保存

開始時に指定BODY-R5 `7d661358c497f54c7fb5433826ce6929d6701178` とGitHubの後続保存を照合した。[v01](../v01/README.md)の保存点 `744a28c4ea47c4e8d810d9d87fa2bb280452db1f` にあった2.40u立方体の試作とR5比較を引き継いだ。済んでいた正面・真横・斜めの6画像はハッシュを照合して再利用し、下からの2画像と実断面を追加した。

その後、小さめ1体の編集原本とR5比較を、診断展開より先にコミット **`51ca209cc41a3e8e7947d1c5123f1b5d3001b3d9`** へ保存した。途中段階のREADMEもその履歴で確認できる。

座標は+Yが上、−Zが前。標準胸郭の前面はZ=−1.60u。基準の右箱はX=0.20〜2.60u、左は鏡像。X回転−15°、最前辺Y=20.62u・Z=−2.24u、出幅0.64u。

| 項目 | 値 |
|---|---|
| 初期支点Q・右 | (1.40, 20.62, −2.24)u |
| 胸郭内支点P・右 | (1.40, 20.20, −1.35)u |
| 胸郭内支点P・左 | (−1.40, 20.20, −1.35)u |
| 回転前from/toへ加えた共通補正 | (0, +0.216037797182652, +0.139030013545788)u |
| 最終箱サイズ | 左右とも2.40 × 2.40 × 2.40u |

胸郭前面から0.25u内側のPへ支点を移し、回転前座標を補正して回転後の各8頂点を保持した。支点だけを変える段階では見た目を動かしていない。[支点検証](data/pivot-checkpoint.json)と[描画再利用記録](data/checkpoint-figure-manifest.json)に保存している。これらは試す値であり、採用寸法ではない。

### 同じ出幅に揃える前後補正

以下は右側の代表値。補正後の出幅はすべて0.64u。ΔZは回転後に箱と支点へ共通で加えるworld-Z平行移動で、正は後方、負は前方。Y平行移動は0。表示のみ小数4桁へ丸め、原本と台帳は元の精度を保持する。

| 試行 | X角度 | 補正前出幅 | ΔZ | 補正後Pz | 最前辺Y |
|---|---:|---:|---:|---:|---:|
| 基準 | -15° | 0.6400u | +0.0000u | -1.3500u | 20.6200u |
| 高め | -5° | 0.5535u | -0.0865u | -1.4365u | 20.7682u |
| 下がり試行・弱 | -25° | 0.6994u | +0.0594u | -1.2906u | 20.4591u |
| 下がり試行・強 | -40° | 0.7341u | +0.0941u | -1.2559u | 20.2045u |

[未補正高め](models/F-high-raw__measurement.bbmodel)と[未補正下がり強](models/F-lower40-raw__measurement.bbmodel)も、出幅が変化することを確認する対照として残した。修正支点のdeep65／deep75は、初期支点候補を採用固定値にせず再検討した追加診断であり、自然な下垂の成立やサイズ展開を意味しない。

### Lean・薄い胸郭で残した失敗

胸郭の前面に合わせて基準配置を登録し直し、標準と同じ出幅0.64uで比較した。Leanの胸郭Z範囲は±1.31u、薄い胸郭は±1.35u。余裕が小さくても勝手に胸郭を厚くしたり、出幅を減らして失敗を隠したりしていない。

| 原本 | 失敗した境界 | 突出量 |
|---|---|---:|
| [lower60-rejected](models/F-lower60-rejected__measurement.bbmodel) | 胸郭上端 | 0.1461u |
| [lean-lower40](models/F-lean-lower40__measurement.bbmodel) | 背面 | 0.1212u |
| [lean-outward10](models/F-lean-outward10__measurement.bbmodel) | 背面 | 0.0515u |
| [thin-lower40](models/F-thin-lower40__measurement.bbmodel) | 背面 | 0.0412u |

詳細な境界余裕は[CSV](data/parameters.csv)、角度の境界探索は[numeric-boundaries.json](data/numeric-boundaries.json)。23件の幾何PASSと4件の失敗例は、どちらも編集可能な原本として残す。

## 24頁の索引

内容名を開くと対応する頁画像を確認できる。通して読む場合は[比較PDF](review.pdf)を開く。

| 頁 | 内容・頁画像 |
|---:|---|
| 1 | [結果と見る順番](figures/review-01-overview.jpg) |
| 2 | [実物資料と統計モデルの区別](figures/review-02-sources.jpg) |
| 3 | [形態比較ラフ 1](figures/review-03-taxonomy.jpg) |
| 4 | [形態比較ラフ 2](figures/review-04-taxonomy.jpg) |
| 5 | [形態比較ラフ 3](figures/review-05-taxonomy.jpg) |
| 6 | [形態比較ラフ 4](figures/review-06-taxonomy.jpg) |
| 7 | [小さめ1体とR5の5方向比較](figures/review-07-checkpoint.jpg) |
| 8 | [支点移設の座標と不変性](figures/review-08-pivot.jpg) |
| 9 | [寄り・基準・離れ](figures/review-09-spacing.jpg) |
| 10 | [高めと下がり試行：付け根の軸で回す](figures/review-10-pitch.jpg) |
| 11 | [回転で変わる出幅と前後補正](figures/review-11-projection.jpg) |
| 12 | [離れと外向きを分ける](figures/review-12-outward.jpg) |
| 13 | [左右差を入力ごとに分ける](figures/review-13-asymmetry.jpg) |
| 14 | [支点候補も再検討する](figures/review-14-deeper-pivot.jpg) |
| 15 | [Lean：薄い奥行きでの再検査](figures/review-15-lean.jpg) |
| 16 | [薄い胸郭：標準で通っても同じとは限らない](figures/review-16-thin.jpg) |
| 17 | [外向きにも背面の上限がある](figures/review-17-yaw-thorax.jpg) |
| 18 | [薄い胸郭と支点再試行の残り](figures/review-18-deeper-thorax.jpg) |
| 19 | [高さと下垂・上下厚みの独立性](figures/review-19-limits.jpg) |
| 20 | [背面失敗を正確に記録](figures/review-20-failures.jpg) |
| 21 | [採否と展開ゲート](figures/review-21-decisions.jpg) |
| 22 | [全原本の数値台帳 1](figures/review-22-parameters.jpg) |
| 23 | [全原本の数値台帳 2](figures/review-23-parameters.jpg) |
| 24 | [保存・検証・未実施範囲](figures/review-24-verification.jpg) |

## 実物資料と模式図の区別

| 指定資料 | この版での扱い |
|---|---|
| Reece et al. (2015), [Figure 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC4380553/pdf/#page=21) | 実在成人の3D表面スキャン。左列i・iv・viiのみ立位。Bには左側再建歴がある。正面図なので真横の出幅・支点は採寸しない。 |
| Weiherer et al. (2022 online / 2023 issue), [Figure 9](https://link.springer.com/article/10.1007/s00371-022-02431-3#Fig9) | 実スキャンから学習した統計形状の主成分比較。各個人の実スキャン一覧ではなく、各主成分を独立した形態軸へ一対一で割り当てない。 |

両図の実画像を確認し、題名・著者・取得経路・ライセンス・読み取りの限界を[sources.md](sources.md)と[形態データ](data/shape-taxonomy.json)へ記録した。原図は転載せずリンクを示す。3〜6頁の正面・真横ラフは独自の2D模式図で、実物のトレースや立方体の完成予想ではない。図上の量は無次元の説明用設計値であり、LifeRPのuや人体実測値へ換算しない。

## 保存物と検証記録

| 記録 | 内容 |
|---|---|
| [刊行・検版記録](publication-audit.md) | 全頁検版・配布物ハッシュ・固定コミット再取得。 |
| [再現手順](tools/README.md) | 保存原本の検証と、必要な場合だけ行う描画・組版。 |
| [case-plan.json](data/case-plan.json) | 各診断の目的と入力条件。 |
| [pivot-checkpoint.json](data/pivot-checkpoint.json)・[case-metrics.json](data/case-metrics.json) | 基準と各診断の支点・全頂点・出幅・境界余裕。 |
| [independent-verification.json](data/independent-verification.json) | 27原本・54立方体・1,235項目の独立照合と固定原本の保全確認。 |
| [visual-review.json](data/visual-review.json) | 独立目視14例の画像ハッシュ・判定・理由・展開条件。 |
| [全24頁の検版](data/pdf-proof.json)・[後半頁と薄い胸郭の追加目視](data/pdf-review-part2.json) | 全頁描画と目視、図抜け・文字切れ・採否対応の確認。 |
| [render-manifest.json](data/render-manifest.json)・[page-manifest.json](data/page-manifest.json) | 描画入力・カメラ・照明・画像／PDFのSHA-256。 |
| [build_models.py](tools/build_models.py)・[verify_models.py](tools/verify_models.py) | 原本生成と、それをimportせず保存JSONを読む独立数値検証。 |
| [draw_taxonomy.py](tools/draw_taxonomy.py)・[compose_review.py](tools/compose_review.py) | 形態ラフと比較PDFの編集用作図原本。 |

各比較セルは縦8uの平行投影範囲、同じ測定直立・R5の照明条件を使う。立方体を丸めたり、メッシュ化したり、陰影で境界を隠したりしていない。断面は保存原本の頂点から計算する。

保存JSON・埋め込みテクスチャ・アウトライナーを検査して図を生成した。Blockbench GUIでの手動インポート、動作中の変形、服との接触、MOD実機の検証は実施していない。測定直立以外に合格を広げず、正式採用は未実施のままとする。
