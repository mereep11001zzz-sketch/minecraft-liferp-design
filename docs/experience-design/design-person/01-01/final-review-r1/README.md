# LifeRP 01-01｜素体と体格差・最終設計レビュー R1

**最終レビュー提出版。正式採用なし。** 2026-12-13 JST。標準B-M2 v16・B-F2 v17、BODY-R5の保存派生、確認済みv09の胸2箱をつないだ。変更のある派生だけを追加し、旧72体格の一括再生成と既存原本の上書きは行っていない。

## 画像で最終レビュー

R1の保存原図をこのページに直接表示します。各図を押すと元のPNGを開けます。全身図は無地の設計レンダーで、ゲーム内映像ではありません。

[①標準](#1-男女の標準素体) ／ [②年齢・身長](#2-年齢と身長) ／ [③体格・胸](#3-体格の変形と胸) ／ [④姿勢](#4-静止姿勢) ／ [⑤測定](#5-測定と引き渡し) ／ [⑥UV](#6-uv) ／ [⑦同じ版の資料](#7-同じ版の資料と採否)

### 1. 男女の標準素体

男性はB-M2 v16の形を保持。女性はB-F2 v17を保持し、胸部の左右2箱だけをv09と一致させています。正面では胸郭・胴・腰が独立した箱として読めるか、側面では胴が腰より浅く、腕や脚が一塊に見えないかを確認します。

| 男性・正面 | 女性・正面 |
| :--: | :--: |
| [![B-M2 v16・正面](renders/M-standard--measurement--34p0x600x900__front.png)](renders/M-standard--measurement--34p0x600x900__front.png) | [![B-F2 v17＋v09・正面](renders/F-standard--measurement--34p0x600x900__front.png)](renders/F-standard--measurement--34p0x600x900__front.png) |

| 男性・側面 | 女性・側面 |
| :--: | :--: |
| [![B-M2 v16・側面](renders/M-standard--measurement--34p0x600x900__side.png)](renders/M-standard--measurement--34p0x600x900__side.png) | [![B-F2 v17＋v09・側面](renders/F-standard--measurement--34p0x600x900__side.png)](renders/F-standard--measurement--34p0x600x900__side.png) |

<details>
<summary>女性の統合前後・Tポーズ・男女の背面と斜め（PDF 3–6頁）</summary>

| 統合前・側面 | 統合後・側面 |
| :--: | :--: |
| [![統合前・側面](renders/F-before--measurement--34p0x600x900__side.png)](renders/F-before--measurement--34p0x600x900__side.png) | [![統合後・側面](renders/F-standard--measurement--34p0x600x900__side.png)](renders/F-standard--measurement--34p0x600x900__side.png) |

| 背面 | 斜め |
| :--: | :--: |
| [![男性・背面](renders/M-standard--measurement--34p0x600x900__back.png)](renders/M-standard--measurement--34p0x600x900__back.png) | [![男性・斜め](renders/M-standard--measurement--34p0x600x900__oblique.png)](renders/M-standard--measurement--34p0x600x900__oblique.png) |
| [![女性・背面](renders/F-standard--measurement--34p0x600x900__back.png)](renders/F-standard--measurement--34p0x600x900__back.png) | [![女性・斜め](renders/F-standard--measurement--34p0x600x900__oblique.png)](renders/F-standard--measurement--34p0x600x900__oblique.png) |

| 男性・Tポーズ | 女性・Tポーズ |
| :--: | :--: |
| [![男性・Tポーズ正面](renders/M-standard--T--34p0x1100x900__front.png)](renders/M-standard--T--34p0x1100x900__front.png) | [![女性・Tポーズ正面](renders/F-standard--T--34p0x1100x900__front.png)](renders/F-standard--T--34p0x1100x900__front.png) |

</details>

### 2. 年齢と身長

年齢差は部位比率、同年齢の身長差は低め・基準・高めで比較。成人の等倍縮小で子どもを作らず、高齢者も年齢だけで猫背にしません。[年齢設計と出典](age-design.md)｜PDF 33–44頁

<details>
<summary>年齢代表と同年齢の身長差を表示</summary>

| 3歳 | 13歳 | 25歳 | 70歳 |
| :--: | :--: | :--: | :--: |
| [![3歳](renders/AGE-F-3-center--measurement--34p0x600x900__front.png)](renders/AGE-F-3-center--measurement--34p0x600x900__front.png) | [![13歳](renders/AGE-F-13-center--measurement--34p0x600x900__front.png)](renders/AGE-F-13-center--measurement--34p0x600x900__front.png) | [![25歳](renders/AGE-F-25-reference--measurement--34p0x600x900__front.png)](renders/AGE-F-25-reference--measurement--34p0x600x900__front.png) | [![70歳](renders/AGE-F-70-reference--measurement--34p0x600x900__front.png)](renders/AGE-F-70-reference--measurement--34p0x600x900__front.png) |

男性6歳：

| 低め | 基準 | 高め |
| :--: | :--: | :--: |
| [![低め](renders/AGE-M-6-low--measurement--23x600x900__front.png)](renders/AGE-M-6-low--measurement--23x600x900__front.png) | [![基準](renders/AGE-M-6-center--measurement--23x600x900__front.png)](renders/AGE-M-6-center--measurement--23x600x900__front.png) | [![高め](renders/AGE-M-6-high--measurement--23x600x900__front.png)](renders/AGE-M-6-high--measurement--23x600x900__front.png) |

女性25歳（胸は比較用S2.20u固定）：

| 低め | 基準 | 高め |
| :--: | :--: | :--: |
| [![低め](renders/AGE-F-25-low--measurement--34x600x900__front.png)](renders/AGE-F-25-low--measurement--34x600x900__front.png) | [![基準](renders/AGE-F-25-center--measurement--34x600x900__front.png)](renders/AGE-F-25-center--measurement--34x600x900__front.png) | [![高め](renders/AGE-F-25-high--measurement--34x600x900__front.png)](renders/AGE-F-25-high--measurement--34x600x900__front.png) |

</details>

### 3. 体格の変形と胸

骨格・筋肉・体脂肪・下腹・胸は独立入力。筋肉は胸郭幅や腕・脚の張り、体脂肪は腹・腰・背中・太ももの量、下腹は前への出方で見分けます。ウェーブ・ストレート・ナチュラルは骨格の代表例で、固定タイプではありません。[変形設計](deformation-design.md)｜PDF 7–25頁

<details>
<summary>筋肉・体脂肪・下腹・骨格の比較を表示</summary>

男性・筋肉（正面）：

| 少なめ | 基準 | 多め |
| :--: | :--: | :--: |
| [![少なめ](renders/M-muscle-low--measurement--34p0x600x900__front.png)](renders/M-muscle-low--measurement--34p0x600x900__front.png) | [![基準](renders/M-standard--measurement--34p0x600x900__front.png)](renders/M-standard--measurement--34p0x600x900__front.png) | [![多め](renders/M-muscle-high--measurement--34p0x600x900__front.png)](renders/M-muscle-high--measurement--34p0x600x900__front.png) |

女性・体脂肪（側面）：

| 少なめ | 比較基準 | 多め |
| :--: | :--: | :--: |
| [![少なめ](renders/F-flesh-low--measurement--34p0x600x900__side.png)](renders/F-flesh-low--measurement--34p0x600x900__side.png) | [![比較基準](renders/F-control-standard--measurement--34p0x600x900__side.png)](renders/F-control-standard--measurement--34p0x600x900__side.png) | [![多め](renders/F-control-flesh-high--measurement--34p0x600x900__side.png)](renders/F-control-flesh-high--measurement--34p0x600x900__side.png) |

女性・下腹だけ変更（側面）：

| 比較基準 | 中間 | 出幅大 |
| :--: | :--: | :--: |
| [![比較基準](renders/F-control-standard--measurement--34p0x600x900__side.png)](renders/F-control-standard--measurement--34p0x600x900__side.png) | [![中間](renders/F-belly-0p5--measurement--34p0x600x900__side.png)](renders/F-belly-0p5--measurement--34p0x600x900__side.png) | [![出幅大](renders/F-belly-1p0--measurement--34p0x600x900__side.png)](renders/F-belly-1p0--measurement--34p0x600x900__side.png) |

女性・骨格（正面）：

| ウェーブ | ストレート | ナチュラル |
| :--: | :--: | :--: |
| [![ウェーブ](renders/R5-F-wave--measurement--34p0x600x900__front.png)](renders/R5-F-wave--measurement--34p0x600x900__front.png) | [![ストレート](renders/R5-F-straight--measurement--34p0x600x900__front.png)](renders/R5-F-straight--measurement--34p0x600x900__front.png) | [![ナチュラル](renders/R5-F-natural--measurement--34p0x600x900__front.png)](renders/R5-F-natural--measurement--34p0x600x900__front.png) |

</details>

胸はv06 D（修正前）の方向を継いだv09を標準形に、左右各1個の立方体で表します。大きさ・基準角の位置・ハの字の開き・面の向きを記録し、形をプリセットの選択にしません。横からは上下の指定辺と背面、上からは開きと中央奥の胸郭を見ます。胸の底辺に強制的に揃えず、接合部の空きや角の突き抜けがないことを確認します。

| 小さめ・側面 | 標準・側面 | 大きめ・側面 |
| :--: | :--: | :--: |
| [![小さめ・側面](renders/F-cube-small--measurement--torso--10p8x720x720__side.png)](renders/F-cube-small--measurement--torso--10p8x720x720__side.png) | [![標準・側面](renders/F-standard--measurement--torso--10p8x720x720__side.png)](renders/F-standard--measurement--torso--10p8x720x720__side.png) | [![大きめ・側面](renders/F-cube-large--measurement--torso--10p8x720x720__side.png)](renders/F-cube-large--measurement--torso--10p8x720x720__side.png) |

[![胸の真横断面・上下の指定辺と背面](figures/bust-sections.png)](figures/bust-sections.png)

<details>
<summary>中間・ハの字・細身（Lean）・薄い胸郭を表示</summary>

| 小さめと標準の中間 | 標準 |
| :--: | :--: |
| [![小さめと標準の中間](renders/F-cube-small-mid--measurement--torso--10p8x720x720__side.png)](renders/F-cube-small-mid--measurement--torso--10p8x720x720__side.png) | [![標準](renders/F-standard--measurement--torso--10p8x720x720__side.png)](renders/F-standard--measurement--torso--10p8x720x720__side.png) |

| 標準と大きめの中間 | 大きめ |
| :--: | :--: |
| [![標準と大きめの中間](renders/F-cube-large-mid--measurement--torso--10p8x720x720__side.png)](renders/F-cube-large-mid--measurement--torso--10p8x720x720__side.png) | [![大きめ](renders/F-cube-large--measurement--torso--10p8x720x720__side.png)](renders/F-cube-large--measurement--torso--10p8x720x720__side.png) |

[![水平断面・ハの字と中央奥の胸郭](figures/bust-horizontal.png)](figures/bust-horizontal.png)

細身（Lean）・側面：

| 小さめ | 中間 | 大きめ |
| :--: | :--: | :--: |
| [![小さめ](renders/F-lean-cube-small--measurement--torso--10p8x720x720__side.png)](renders/F-lean-cube-small--measurement--torso--10p8x720x720__side.png) | [![中間](renders/F-lean-cube-middle--measurement--torso--10p8x720x720__side.png)](renders/F-lean-cube-middle--measurement--torso--10p8x720x720__side.png) | [![大きめ](renders/F-lean-cube-large--measurement--torso--10p8x720x720__side.png)](renders/F-lean-cube-large--measurement--torso--10p8x720x720__side.png) |

薄い胸郭・側面：

| 小さめ | 中間 | 大きめ |
| :--: | :--: | :--: |
| [![小さめ](renders/F-thorax-low-cube-small--measurement--torso--10p8x720x720__side.png)](renders/F-thorax-low-cube-small--measurement--torso--10p8x720x720__side.png) | [![中間](renders/F-thorax-low-cube-middle--measurement--torso--10p8x720x720__side.png)](renders/F-thorax-low-cube-middle--measurement--torso--10p8x720x720__side.png) | [![大きめ](renders/F-thorax-low-cube-large--measurement--torso--10p8x720x720__side.png)](renders/F-thorax-low-cube-large--measurement--torso--10p8x720x720__side.png) |

</details>

### 4. 静止姿勢

姿勢は体格・年齢と切り離し、足の支持と前向きの視線で判断します。女性標準の身構えで腕を外へ追加2°開いた形は採用候補です。[姿勢設計](posture-design.md)｜PDF 26–32頁

<details>
<summary>女性の静止6姿勢・旧交差との比較を表示</summary>

| 自然立ち | 直立 | 前かがみ |
| :--: | :--: | :--: |
| [![自然立ち](renders/posture-F-standard-natural--measurement--34p0x600x900__side.png)](renders/posture-F-standard-natural--measurement--34p0x600x900__side.png) | [![直立](renders/posture-F-standard-upright--measurement--34p0x600x900__side.png)](renders/posture-F-standard-upright--measurement--34p0x600x900__side.png) | [![前かがみ](renders/posture-F-standard-forward--measurement--34p0x600x900__side.png)](renders/posture-F-standard-forward--measurement--34p0x600x900__side.png) |

| 胸張り | 片足支持 | 身構え |
| :--: | :--: | :--: |
| [![胸張り](renders/posture-F-standard-imposing--measurement--34p0x600x900__side.png)](renders/posture-F-standard-imposing--measurement--34p0x600x900__side.png) | [![片足支持](renders/posture-F-standard-weight_shift--measurement--34p0x600x900__side.png)](renders/posture-F-standard-weight_shift--measurement--34p0x600x900__side.png) | [![身構え](renders/posture-F-standard-braced--measurement--34p0x600x900__side.png)](renders/posture-F-standard-braced--measurement--34p0x600x900__side.png) |

[![前かがみ・身構えの旧交差と修正候補](figures/posture-focus.png)](figures/posture-focus.png)

</details>

### 5. 測定と引き渡し

1ブロック＝1m＝16u。床・原点・立位と座位の測り方を統一します。服・家具・道具へ渡す寸法であり、動作中の接触が検証済みという意味ではありません。[測定契約](measurement-contract.md)／[寸法CSV](data/measurements.csv)｜PDF 45–47頁

<details>
<summary>立位・座高・手の接点の測定図を表示</summary>

[![床・原点と立位測定](figures/measurement-standing.png)](figures/measurement-standing.png)

[![太もも下面からの静的座高](figures/measurement-seated.png)](figures/measurement-seated.png)

[![手の静的接点](figures/measurement-hands.png)](figures/measurement-hands.png)

</details>

### 6. UV

空の顔は8×8px、整数UVと最小1pxの面間隔を維持。全身の64×64固定はせず、肌・表情・髪・服のデザインはここに混ぜません。[UV設計](uv-design.md)｜PDF 48–51頁

<details>
<summary>8×8の顔・全身・胸のUV診断を表示</summary>

[![顔8×8と全身のピクセル密度](figures/uv-body-panels.png)](figures/uv-body-panels.png)

[![胸の大小と1ピクセル線のUV診断](figures/uv-size-panels.png)](figures/uv-size-panels.png)

</details>

### 7. 同じ版の資料と採否

- **引き継ぐ決定**：マイクラ風の角のある素体、男女標準原本、胴より幅・奥行きのある独立した腰箱、開き手の5本指と掌につながる親指、v09の標準胸。男性の掌は手首の接続面を維持し、女性の前腕は男性標準の相対的な太さを反映したv17を参照します。[設計・原本の照合](design.md)／[編集原本索引](models/README.md)
- **最終レビューで判断**：胸の大小は前への出幅で比較し、箱の体積が必ず順に増えるという意味ではありません。低身長や薄い胸郭で標準胸が成立しない範囲と、身構えの腕2°変更は採否を分けます。静止した代表例の合格を、すべての入力や動作の合格にはしません。[採否・残件](decision-register.md)
- **版を統一**：このページの画像、[57頁PDF](review.pdf)、[編集原本](models/README.md)、[入力表](data/input-parameters.csv)、[寸法表](data/measurements.csv)は最終レビューR1。図とPDFの対応は[ページ対応表](data/page-map.json)、全画像は[比較レンダー](renders/)と[断面・測定・UV図](figures/)から確認できます。図・数値・原本の保存記録は[刊行記録](publication-audit.md)を参照してください。正式採用はこのレビューの後です。

## 最初に見るページ

[日本語PDF・A3横57頁](review.pdf) ／ [編集原本270点と入力・寸法表のZIP](editable-models.zip) ／ [編集原本の索引](models/README.md)

| ページ | 見るもの | 判断する点 |
|---|---|---|
| **2** | 7項目の判定表 | 数値合格と外観のレビューを区別 |
| **5–6** | 女性の統合前後・測定直立とT | v09の胸と、保持した全身 |
| **17–25** | 胸の大小・中間・細身・薄胸・断面 | ハの字、中央奥、上下指定辺、付け根、背面、組合せ制限 |
| **29–32** | 女性の静止6姿勢と旧交差 | 標準身構えの腕を追加2°開く候補 |
| **33–44** | 年齢代表・同年齢の低めと高め | 子どもの部位比率、設計身長、低身長と胸の制限 |
| **45–51** | 測定基準・座高・手の接点・UV | 後工程へ渡す寸法と面の画素予算 |
| **52–57** | 92ケースの寸法、採否・残件・原本 | 個別原本と完全精度の測定値を確認 |

男性の原本比較は3–4頁、筋肉・体脂肪・下腹・骨格の無地比較は7–16頁、男性の静止姿勢は26–28頁。PDFの図をクリックすると対応する `.bbmodel` へ移動する。固定保存点のリンクは[刊行記録](publication-audit.md)に置く。

## 確定した設計

ここでいう「確定」は、このレビュー版の入力・原本・測定定義が特定できるという意味である。01-01全体の採用確定を意味しない。

- **標準**：男性はB-M2 v16をそのまま参照。女性はB-F2 v17の非胸27要素を保持し、左右の胸だけv09の真の立方体へ統合した。独立再読込でv09の頂点と一致。
- **単位と測定**：1ブロック＝1m＝16u。床Y=0、左右中心X=0、前方−Z。全高・肩高・目線・腰高・股下・静的座高・手の接点を原本から測る。
- **独立入力**：骨格・筋肉・体脂肪・下腹・胸を分離。筋肉・脂肪等を比較する女性は胸S2.20uを明示固定し、標準のS2.80uと区別する。
- **年齢**：8年齢の低／基準／高を同縮尺で比較し、各部比率・区分線形補間を定義。実測統計とLifeRPの設計値を別記し、高齢者の姿勢を年齢だけで変えない。
- **UV**：空の顔8×8px、整数UV、最低余白1px。全身64×64の固定枠は設けず、胸の12面をチェック柄と1px線で確認する。

| 標準の測定値 | 男性 | 女性 |
|---|---:|---:|
| 全高 | 29.600u / 1.8500m | 28.400u / 1.7750m |
| 肩高 | 22.200u | 21.300u |
| 目線の設計基準 | 26.975u | 25.8625u |
| 腰高 | 15.800u | 15.200u |
| 股下の設計基準 | 14.300u | 13.700u |
| 静的座高 | 16.700u / 1.04375m | 16.000u / 1.00000m |

静的座高は保存座位の太もも下面から頭頂まで。直接対応するR5座位22原本と値が一致する。実際の椅子への接触、握り、物理重心、動作中の衝突はこの静止検査の合格に含めない。

## レビューで判断する点

1. 統合後の標準、年齢・身長範囲、筋肉・脂肪・下腹・骨格代表の見え方。
2. 胸の小さめS2.20u／80°、標準S2.80u／71°、大きめS2.60u／60°と中間。大小は前への出幅で読み、箱体積の単調増加を意味しない。
3. 標準女性の身構えだけに追加した腕の外開き2°。胸郭外の交差を解消した数値結果と、見た目の採否を分ける。
4. 低身長・細身・薄い胸郭と胸サイズの制限。標準S2.8／71°を保つ成人女性は、現行比率で身長約1.76845mより高い範囲に限られる。同年齢低高の比較は全3体ともS2.20uを明示指定した。
5. 面ごとの整数画素予算から生じる密度差。形状寸法を画素へ合わせて丸めていない。

## 未解決の必須条件

**列挙した有限代表に残る数値上の未解決条件は0件。** 不許容入力は理由付きの診断として分離し、自由な入力組合せや全72体格の無条件合格とは扱わない。最小の胸下余白は補間402標本で0.003235432uと小さく、動作中の接触余裕を示す値ではない。

PDF全頁の検版と固定コミットからのPDF・原本再取得は、数値検査とは別の保存ゲート。[刊行記録](publication-audit.md)の実施結果を正本とする。正式採用、mainへのマージ、01-02、MOD実装には進まない。

## 7項目と根拠

| 項目 | 判定範囲 | 設計・図・数値・原本 |
|---|---|---|
| 1 標準素体 | 原本保持・v09一致PASS | [総合設計](design.md) / [独立監査](data/independent-body-audit.json) / [原本](models/README.md) |
| 2 年齢・身長 | 51ケースPASS、旧48原本保持 | [年齢設計](age-design.md) / [入力表](data/age-parameters.csv) / [年齢原本](data/age-cases.json) |
| 3 体格・変形 | 41ケース×3参照PASS、胸補間402標本PASS | [変形設計](deformation-design.md) / [入力CSV](data/input-parameters.csv) / [体格原本](data/body-cases.json) |
| 4 静止姿勢 | 必須36＋旧交差の2＝38姿勢PASS | [姿勢設計](posture-design.md) / [姿勢原本・監査](data/postures.json) / [2°の変更](data/posture-adjustments.json) |
| 5 測定・引渡し | 92測定、部位6,393行、R5座高22原本一致 | [測定契約](measurement-contract.md) / [測定CSV](data/measurements.csv) / [完全精度JSON](data/measurements.json) / [部位CSV](data/part-dimensions.csv) |
| 6 UV | 270原本・45,984面PASS | [UV設計](uv-design.md) / [全モデル監査](data/uv-audit.json) / [面CSV](data/uv-audit.csv) / [実表示](data/uv-diagnostics.json) |
| 7 資料・保存 | 全頁検版・固定保存は実施記録参照 | [PDF](review.pdf) / [ページ対応](data/page-map.json) / [採否・残件](decision-register.md) / [刊行記録](publication-audit.md) |

270原本は候補・静止の262原本とUV診断8原本。台帳上の参照数とユニークファイル数は分けて数える。ZIPはこの270原本を既存のリポジトリ相対パスごと収録し、画像を内蔵した編集状態を保つ。不許容モデルはZIPの候補へ入れない。

## 継承した固定保存点

- `main`：[`7d661358c497f54c7fb5433826ce6929d6701178`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/tree/7d661358c497f54c7fb5433826ce6929d6701178)
- 作業ブランチの継承点：[`471e2530b00ecc2ec90799af2d656a1cf8751254`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/tree/471e2530b00ecc2ec90799af2d656a1cf8751254)
- v09胸原本：[`0701b479e9e41881b4ba7f3ccac0145f36b6d7db`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/tree/0701b479e9e41881b4ba7f3ccac0145f36b6d7db/docs/experience-design/design-person/01-01/bust-cube-study/v09)

継承点471e253はv09の固定再取得記録を追加した保存で、0701b479以後の胸形状変更はない。[BODY-R5](../body-r5/README.md)と[v09](../bust-cube-study/v09/README.md)は既存のまま保持する。
