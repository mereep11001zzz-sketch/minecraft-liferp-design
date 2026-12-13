# LifeRP 01-01｜素体と体格差　採否レビュー

**現状のままの正式採用は見送り。** 技術確認は7項目のうち4項目が合格、3項目が要修正。小さめの見た目は **R3-D134** で承認済み。今回の外観判断と正式採用は保留した。

[日本語PDF・全22頁](review.pdf) ／ [判定一覧のPNG](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p01.png) ／ [採否票のPNG](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p22.png) ／ [モデル別の実機記録](blockbench.md) ／ [検証手順と保存範囲](audit.md)

まず **A と B** の位置変更を見比べる。次に低身長の制約と、どこまでの入力を認めるかを決める。すべての頁を下のPNGリンクから直接開ける。既存図・原本・PDFは変更していない。

## A　標準の脇を内側へ寄せるか

[本誌 p.13 PNG](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p13.png) ／ [R3 p.17 外観の原寸PNG](../bust-common-rules-r3/figures/standard-junction.png?raw=1) ／ [R3 p.18 断面の原寸PNG](../bust-common-rules-r3/figures/standard-flank-detail.png?raw=1)

![標準の脇の原本と位置候補、断面と実機測定](figures/p13.png)

[R2-M0139 原本](../final-review-r1/models/F-standard__measurement.bbmodel) は脇に **0.014939u** が露出する。[右の候補](../bust-common-rules-r3/models/comparison/standard-junction__measurement.bbmodel)は基準位置を左右各0.032562u内側へ移し、前への出幅0.868137uを保つ。中央の間隔が狭くなる点を確認したい。[D050](../bust-common-rules-r3/models/derived/R3-D050--F-standard__measurement.bbmodel)は同じ入力の派生。v09と標準は据え置いた。

## B　薄い胸郭・大きめの位置変更を認めるか

[本誌 p.14 PNG](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p14.png) ／ [R3 p.56 比較の原寸PNG](../bust-common-rules-r3/figures/pose-thin-large-anchor-before-after.png?raw=1) ／ [6姿勢の記録](../bust-common-rules-r3/data/pose-coverage.json)

![薄胸の大きめ、元の身構えと位置候補、再読込した表示](figures/p14.png)

[元の身構え](../bust-common-rules-r3/diagnostics/postures/pose-F-thorax-low-cube-large-braced.bbmodel)では上腕との交差が胸郭外へ **0.041299u** 出る。[a＝0.22u の候補](../bust-common-rules-r3/models/postures/pose-thin-large-position-alternative-braced.bbmodel)は左右各1立方体、S2.60u、開き8°、面角60°と腕を保ち、同条件の6姿勢で交差が消える。元の失敗は対照に残す。旧図中の実機未実施はR3保存当時の状態。

## 7項目の判定

| 対象 | 技術判定 | 対象IDと根拠 | 外観・適用範囲の判断 |
|---|---|---|---|
| 1　標準素体 | 合格 | [B-M2 v16・B-F2 v17の基準照合](../final-review-r2/data/standard-geometry-audit.json)。M0350/0351・M0138/0139で四方向、指40接続を照合。v09の脇は項目3で扱う。 | [腕下ろし](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p02.png)・[T](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p03.png)・[親指](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p04.png) |
| 2　年齢・身長 | 要修正 | [54境界・96方向](../final-review-r2/data/age-boundary-audit.json)。低身長女性16・25・70・100歳の既定入力4点は下辺が出る。別条件M0274の背面露出はM0280で解消。 | [9節点](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p05.png)・[低身長の制約](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p06.png) |
| 3　体格差 | 要修正 | [独立入力](../final-review-r2/data/input-parameters-combined.csv)と[胸の39入力](../bust-common-rules-r3/data/feasibility-register.csv)。筋肉で胸郭が広がり、脂肪で腹・腰・脚が厚くなる。M0139はA。開き8°で幅不足6入力、INPUT-015は有限探索で未発見。 | [D134と旧案](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p12.png)・[A](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p13.png)・[開きや一辺の別入力](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p15.png) |
| 4　姿勢・接続 | 要修正 | [R2 64＋R3 72の足・視線・接続](data/support.json)。腰中心の投影は支持域内。R3は71件成立、1件がB。M0076→M0258の腕追加2°も別判断。 | [B](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p14.png)・[腕と荷重](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p18.png) |
| 5　寸法 | 合格 | [112件の照合](data/measurement-check.json)。R3対応44測定を含め対象値の差0。座高106件、乳児6件は適用外。 | [静止寸法と手の基準](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p19.png)を渡す範囲 |
| 6　UV | 合格 | [R2の監査](../final-review-r2/data/uv-audit-combined.json)と[R3の37,230面](data/uv-r3.csv)。顔8×8、整数、画像内、重複0、面間1px以上。実機で面と画素が一致。 | [チェック・線と画素密度](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p20.png) |
| 7　資料・原本 | 合格 | [頁から原本、SHA、図へ](data/page-map.json)。[実機309件](data/application.csv)の未実施0。再保存で微小差が出るため元の編集原本を正とする。 | [実機判定](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p21.png)・[採否票](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p22.png) |

## 入力の差が見える比較図

![筋肉を変えたときの胸郭幅](figures/p08.png)
![体脂肪を変えたときの腹・腰・脚](figures/p09.png)
![小さめの承認原本と中間・大きめ](figures/p12.png)

## 未検証と終了条件

- **必須アプリ往復の残りは0件**。R2の96件とR3の213件のパス・SHA重複はともに0。開けたことと形状の合格を別に扱う。R2の不成立診断9件、R3の失敗姿勢1件、外観不採用の旧S1.80／2.20は覆さない。
- **比較用の追加12組は実機外観が未検証**。[旧4例の16組](data/pose-gaps.json)のうちD134は保存4姿勢を照合。D137・D020・R2-M0316の自然立ち／直立／胸張り／片脚荷重は各4組を既存の胸郭座標で計算し、外部交差0。独立した保存原本がないため、採用範囲に含めるなら保存と実機確認が残る。未列挙の連続入力の総件数は定義されていない。
- **01-01を閉じる前に** A・Bと腕＋2°の外観、低身長4境界と別入力の扱い、標準・体格差・密度の許容範囲を決める。選んだ版、除外した入力、再確認対象を採用票に固定する。許可範囲に失敗が残ればその対象を差し戻す。現在は全体未採用。
- **別工程**　動作の接続・可動域・着座・把持・実接触は01-02、表情や動く視線、描き込み・髪・服は対象外。物理重心、MOD実装、実機プレイ採用へは進んでいない。

## 全22頁のPNG直リンク

PDFから同じ版の全頁を描画した。小さな文字はPNGを原寸で開ける。右欄の頁番号は過去版を開く際の参照先。

| 本誌 | PNG | R2・R3 |
|---|---|---|
| 01 | [現状のままでは正式採用を見送る](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p01.png) | R2 p.2,99 ／ R3 p.18,56 |
| 02 | [腕下ろしで見る胸郭・胴・腰の段差](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p02.png) | R2 p.4-7 |
| 03 | [Tポーズで見る肩から指先までの長さ](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p03.png) | R2 p.4-7 |
| 04 | [開いた掌と親指の付け根](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p04.png) | R2 p.3,8 |
| 05 | [9つの制御点で身長の両端を照合](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p05.png) | R2 p.54-65 |
| 06 | [女性低身長の4境界は既定のまま通らない](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p06.png) | R2 p.33,65,80,82 ／ R3 p.26 |
| 07 | [骨格は胸郭と骨盤の比率で読む](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p07.png) | R2 p.16-17 |
| 08 | [筋肉量を上げると胸郭まで広がる](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p08.png) | R2 p.9-10 |
| 09 | [体脂肪は腹・腰・太ももの輪郭を変える](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p09.png) | R2 p.11-12 |
| 10 | [下腹の変化は真横で見分ける](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p10.png) | R2 p.14-15 |
| 11 | [一辺・開き・面の向きを一つずつ変える](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p11.png) | R2 p.29-31 ／ R3 p.2,4 |
| 12 | [小さめの基準は右案 D134](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p12.png) | R2 p.31 ／ R3 p.2-4,14-16 |
| 13 | [標準の脇から出る接合部をどう扱うか](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p13.png) | R3 p.17-18,35-36 |
| 14 | [薄い胸郭・大きめで上腕が胸と交差する](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p14.png) | R3 p.51-56 |
| 15 | [薄胸・Leanで成立する入力を区別する](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p15.png) | R3 p.21-27,76-79 |
| 16 | [男性標準の6姿勢を正面と横で見る](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p16.png) | R2 p.40-42 |
| 17 | [女性標準の6姿勢を正面と横で見る](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p17.png) | R2 p.43-45 ／ R3 p.35-36 |
| 18 | [腕の追加2°と、位置変更の効果を分ける](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p18.png) | R2 p.46,50-53 ／ R3 p.28-36,41-56 |
| 19 | [静止した素体から渡せる値](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p19.png) | R2 p.83-86,93-98 |
| 20 | [顔正面8×8pxと全身の整数境界](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p20.png) | R2 p.87-91 ／ R3 p.33-34 |
| 21 | [別名保存の丸めを、元の形状不良と区別する](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p21.png) | R2 p.92 ／ R3 p.79 |
| 22 | [採用を決める前に残ること](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/figures/p22.png) | R2 p.99-100 ／ R3 p.18,56,76-79 |

## 保存後の再取得

[刊行コミット ee34f3b](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/ee34f3b47335a921e12a27cdfce09515ece2b251) から別の作業先へ再取得し、変更44ファイルのバイト一致と両ZIPのCRCを確認した。**再取得した[固定版PDF](https://raw.githubusercontent.com/mereep11001zzz-sketch/minecraft-liferp-design/ee34f3b47335a921e12a27cdfce09515ece2b251/docs/experience-design/design-person/01-01/adoption-review-01-01/review.pdf)から画像のある21頁を含め全22頁を再描画し、各頁のPNG・RGB・文字数・画像数・リンク数が検版記録と一致した。** 上の22本のPNG直リンクとPDFも個別に取得してハッシュ一致を確認した。[再取得記録](data/fixed-retrieval.json) ／ [全頁の検版値](data/proof.json)

## 編集原本の入口

[Phase 01の正本](../../../phase-01-person.md) ／ [R2統合設計](../final-review-r2/design.md) ／ [R3胸の設計](../bust-common-rules-r3/design.md) ／ [既存版の検版記録](../bust-common-rules-r3/publication-audit.md)

[男性v16・腕下ろし](../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_relaxed_down_plain_v16.bbmodel) ／ [T](../roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_open_plain_v16.bbmodel) ／ [女性v17・腕下ろし](../roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_relaxed_down_plain_v17.bbmodel) ／ [T](../roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel) ／ [v09](../bust-cube-study/v09/models/D-standard-lower-edge-fix.bbmodel) ／ [小さめ・承認済みD134](../bust-common-rules-r3/models/derived/R3-D134--bust-s180-fixed-direction__measurement.bbmodel)

[R2原本351件](../final-review-r2/data/model-manifest.json) ／ [R2入力・寸法](../final-review-r2/data/measurements-combined.json) ／ [R3現行414件と元ID](../bust-common-rules-r3/data/review-register.csv) ／ [R3の設定値](../bust-common-rules-r3/data/current-inputs.json) ／ [PDF描画記録](data/proof.json)
