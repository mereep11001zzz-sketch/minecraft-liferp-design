# LifeRP 01-01｜素体と体格差・設計レビュー R2

**原本・変形規則・寸法・比較図・日本語100頁PDFを揃えた継続保存版。必須のBlockbench実アプリ再保存確認が残っているため、01-01最終レビューの完成ゲートは未通過。正式採用なし。** 2026-12-13 JST。

R1の270原本を照合して保持し、不足した組合せと修正の影響派生だけを76原本追加した。旧案や全モデルの作り直しは行っていない。確認済み、外観要判断、入力不成立、必須未実施を別に記録する。

## 最初に見るところ

[日本語レビューPDF・100頁](review.pdf)の **2頁 → 28〜39頁 → 52〜53頁 → 64〜82頁 → 86頁 → 92頁 → 99頁**。標準の四方向・Tポーズは3〜8頁。各頁から実原本へ進む対応は[頁・画像・原本台帳](data/page-map.json)。

| 内容 | PDF | 正本・入力・採否 |
|---|---|---|
| 7完成条件と現在の判定 | 2頁 | [条件別の証拠対応](data/criteria-evidence.json) / [CSV](data/criteria-evidence.csv) / [採否表](decision-register.md) |
| 標準素体・掌と手首・5指・腕比 | 3〜8頁 | [標準形状照合](data/standard-geometry-audit.json) |
| 骨格・筋肉・脂肪・独立した下腹 | 9〜19頁 | [統合設計](design.md) / [R1変形規則](../final-review-r1/deformation-design.md) |
| 胸の大小・開き・面方向・基準角・未成立 | 20〜39頁 | [胸の変形と配置式](bust-design.md) / [独立入力](data/bust-inputs.csv) / [可配置域](data/bust-anchor-domains.json) |
| 男女6静止姿勢・影響派生・腕追加2° | 40〜53頁 | [静止姿勢64点](data/postures-combined.json) / [新規姿勢26点](data/posture-cases.json) |
| 年齢比率・同年齢の身長差・体格との重ね合わせ | 54〜82頁 | [年齢設計](age-design.md) / [補間境界](data/age-boundary-audit.json) / [追加14ケース](data/age-cases.json) |
| 測定点・静的座高・後工程への値 | 83〜86、93〜98頁 | [測定契約](measurement-contract.md) / [完全精度JSON](data/measurements-combined.json) / [CSV](data/measurements-combined.csv) |
| 空顔8×8・整数UV・内蔵画像・実アプリ残件 | 87〜92頁 | [UV監査](data/uv-audit-combined.json) / [96原本の実アプリ対象表](data/application-checklist.json) |
| 採否・再現と引き渡し | 99〜100頁 | [原本索引](models/README.md) / [保存・検版記録](publication-audit.md) |

## 原本と再現に使う一式

[編集原本・候補342点のZIP](editable-models.zip) ／ [不成立診断9点の別ZIP](rejected-diagnostics.zip) ／ [個別.bbmodelの索引](models/README.md) ／ [全原本ID・SHA-256](data/model-manifest.json)

1ブロック＝1m＝16u、床Y=0、左右中心X=0、前方−Z。寸法は保存原本から算出し、図の見かけから逆算しない。入力は[112ケースの明示入力](data/input-parameters-combined.csv)、各箱の寸法・支点・回転は[部位寸法9,720行](data/part-dimensions-combined.csv.gz)、UVは[候補58,320面＋不成立診断1,566面の台帳](data/uv-faces-combined.csv.gz)。大きいCSVはgzip、ZIPには展開したCSVも同梱している。[再現手順と構成](package-README.md)

| 集計 | R1から継承 | R2追加 | 現在の合計 |
|---|---:|---:|---:|
| 測定ケース | 92（体格41＋年齢51） | 20（胸6＋年齢×体格14） | 112 |
| 静止姿勢 | 38 | 26 | 64 |
| 候補・静止原本＋UV診断 | 270 | 72 | 342 |
| 不成立診断原本 | 5 | 4 | 9 |
| 静的座高の測定ケース | 86 | 20 | 106（乳児6はN/A） |

ファイル数とケース数、有限例の合格と任意入力域の合格を混同しない。全登録351原本のうち、今回新しく制作したファイルは76点。JSON・頂点・UVの照合は実施済みだが、Blockbench実アプリの合格を意味しない。[統合監査](data/combined-audit.json)

## 1｜標準素体を保持

男性B-M2 v16、女性B-F2 v17の非胸27要素、確認済みv09の左右2立方体を照合した。胴は腰より幅・奥行きが小さく、腰の縦1.5uを保持。男性の掌と手首は2.0×1.9uの接続面が回転後の四隅まで一致する。女性の前腕/上腕は幅0.95238095、厚み0.90476190。現在の腕長を旧48:52の試行値へ戻していない。

![男女標準の前腕・掌・5指の接続](figures/supplement-hands.png)

[標準の原本照合と完全精度値](data/standard-geometry-audit.json) / PDF3〜8頁。四方向とTポーズは保存R1原本・保存画像を引き継ぐ。

## 2｜年齢比率と、同年齢の身長・体格差

R1の年齢・身長51ケースを保持し、男女6・16・70歳の低身長細身／高身長量感と骨格端の計14ケースを追加した。子どもを成人の一律縮小にせず、年齢だけで高齢者を猫背にしない。54境界形状・96方向の有限プローブは補間のC0収束を確認したもので、すべての多入力組合せの合格ではない。

![女性16歳の身長と体格を重ねた比較](figures/age-F-16-composition-comparison-front.png)

女性16歳・低身長細身では、S2.2u・開き8°・面角71°を保ったまま、基準角の深さdを0.161215276277uから0.12uへ明示変更した候補を保存した。元位置は背面へ0.024693176789u出る不成立例として別に残す。

![女性16歳の基準角を変更した前後の実断面](figures/age-F-16-low-lean-anchor-sections.png)

[年齢設計と全入力](age-design.md) / PDF54〜82頁。

## 3｜胸を独立入力で比較

左右各1個の立方体を、一辺S、開き、面角、胸郭に対する基準角a/q/dで表す。同じ一辺で開きだけ、同じ一辺で面向きだけ、同じ開きと面向きで一辺だけを変えた原本を比較する。ウェーブ・ストレート・ナチュラルも、胸の比較例も固定プリセットにはしない。

![同じ一辺と面角で開きだけを変える](figures/bust-same-size-opening.png)

![同じ開きと面角で一辺だけを変える](figures/bust-same-direction-size.png)

[同じ一辺で面角だけを変える図](figures/bust-same-size-face.png)も含め、PDF29〜31頁に条件を並べた。

**v09標準入力S2.8u・開き8°・面角71°は、低身長・薄い胸郭・Leanで、位置だけを動かして成立させることができない。** 胸郭に対する基準角の置ける区間を算出し、空の区間は不成立と記録した。入力を裏で縮めない。

![低身長の標準入力不成立と面角87度の別入力候補](figures/bust-low-fit.png)

![薄い胸郭の標準入力不成立と開き0.5度の別入力候補](figures/bust-thin-fit.png)

低身長候補は一辺2.8uを保ち面角87°、薄胸候補は一辺2.8uを保ち開き0.5°・基準角X=.05u。数値成立の候補で、標準の輪郭を保ったという判定ではない。出幅やハの字、中央の奥の胸郭が意図どおり読めるかは要判断。Leanの標準入力は不成立のまま保持する。

![標準・R1大きめ・一辺増大候補の実断面](figures/bust-volume-sections.png)

R1大きめは出幅1.252766040uに増える一方、一辺は標準2.8→2.6uと小さくなる。追加S2.9u候補は体積24.389u³に増すが出幅0.777401160uへ減る。[横・斜め下の比較](figures/bust-prominence-volume.png)とPDF32・37頁で量感を判断する。[胸の設計・配置式・採否](bust-design.md)

## 4｜静止姿勢と同版での再検証

既存男女38姿勢を引き継ぎ、新しい胸の影響26姿勢を追加した。低身長87°・薄胸a=.05u・一辺2.9uの3候補は各6姿勢を照合。胸のほか4比較例は前かがみと身構えを確認し、残る4姿勢を検証済みに含めない。

![薄胸の基準角X変更前後と腕の交差](figures/posture-thin-anchor-before-after.png)

薄胸の初回位置a=.2825615443uは胸単体が収まっても前かがみ・身構えで腕と交差した。a=.05u候補と前後を並べ、失敗原本も別に保存している。

![標準女性の身構えで腕を追加2度開いた前後](figures/posture-r1-arm-plus2.png)

PDF40〜53頁。床Y=0、支持足、前向き視線、胸郭外の腕交差を確認。動作中の接触や物理重心の合格とは扱わない。

## 5｜後工程へ渡す寸法

112ケースについて全高／体長、肩高、設計目線、腰高、設計股下、手の静的接点を測定し、106ケースに静的座高を設定した。標準男性16.7u、標準女性16.0u。乳児6ケースは座高N/Aと明示する。Phase 01正本もこの現在の状態へ揃える。

![保存原本に基づく静的座高の測定](../final-review-r1/figures/measurement-seated.png)

[測定契約](measurement-contract.md) / [完全精度JSON](data/measurements-combined.json) / PDF83〜86・93〜98頁。服・家具・道具へ渡す静的設計値であり、椅子との実接触・握り・動作中の接触は01-02で確認する。

## 6｜UVと実アプリ確認の残件

空の顔8×8px、整数UV、余白、密度、画像外、意図しない重なり、内蔵画像を保存ファイルで検査した。全身を64×64へ固定せず、実寸と面の画素予算を保つ。肌・顔立ち・髪・服は作っていない。

![追加胸6ケースの実UVによる1px線診断](figures/supplement-uv-current.png)

**Blockbenchでの「開く→別名保存→再読込」は、96点すべて必須未実施。** 新規76全件、標準6、既存境界・UV代表14を[個別対象台帳](data/application-checklist.json)に指定した。接続ブラウザは利用できず、代替Blockbench Web 5.2.4は再読込後もWebGL起動エラーとなり、原本を開く段階へ到達していない。[環境記録](data/application-environment.json)

JSON・頂点・UV検査のPASSを実アプリPASSへ読み替えない。この残件があるため、最終レビュー完成とは扱わない。

## 7｜同じ保存点で読むための記録

[7完成条件の証拠対応](data/criteria-evidence.json) ／ [採否・未成立・必須残件](decision-register.md) ／ [全頁検版](data/pdf-proof.json) ／ [刊行・固定保存記録](publication-audit.md)

固定内容 `9a7a0901574d0cf145c068d72374a5e38c806356` を独立取得し、1,393ファイルのサイズ・SHA-256とPDF全100頁の再描画を照合した。[再取得の実記録](data/fixed-retrieval.json) / [GitHub上の12比較画像・PDF表紙・原本リンク確認](data/github-ui-check.json)。この結果を追記した後続資料と、照合対象の内容コミットを区別して記録する。

継承点は同じ作業ブランチ work/bust-deformation-v05 のR1 8e5c1b186dcb0016f8de5a17e5c9f615a20c761d。mainは7d661358c497f54c7fb5433826ce6929d6701178。R1の270原本・315保存図を照合して保持した。[継承監査](inherited-audit.md)

正式採用、mainマージ、01-02、MOD実装には進んでいない。外観の採否と必須の実アプリ証拠が揃うまで、完成フラグを上げない。
