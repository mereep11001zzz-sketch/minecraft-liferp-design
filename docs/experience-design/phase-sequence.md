# LifeRP：設計と実装の進行順

**進め方：テーマごとに比較・判断し、GitHubで保存を確認してから次へ進む。** [テーマ別レビューとGitHub反映](review-workflow.md)。

**2026-12-16 JST｜01-02 J3：手の造形を差し戻し。** [レビュー結果と次の確認](design-person/01-02/contact-response/joint-contact-r3/hand-review.md)。01-01は維持。01-02は未完了。下記のJ3は差し戻し時点の比較資料。

**2026-12-16 JST｜[01-02 J3 比較候補](design-person/01-02/contact-response/joint-contact-r3/README.md)**　最初の判定は[手と腕の連動・等速23.4秒](design-person/01-02/contact-response/joint-contact-r3/hand.mp4)。[比較PDF 13頁](design-person/01-02/contact-response/joint-contact-r3/review.pdf) ／ [原本と映像時刻](design-person/01-02/contact-response/joint-contact-r3/index.md) ／ [検証台帳](design-person/01-02/contact-response/joint-contact-r3/register.csv)。01-01は維持。J2差し戻しに対する比較で、外観判断と正式採用は保留。

**J2差し戻しの履歴。** [修正指示と更新ルール](design-person/01-02/j2-revision-handoff.md)を参照。以下のJ2資料は数値試験・当時のレビューの履歴。J3の比較は上記を参照。

**2026-12-16 JST ｜ [01-02 関節と身体の接点 J2](design-person/01-02/contact-response/joint-contact-r2/README.md)**　[レビューPDF・12頁](design-person/01-02/contact-response/joint-contact-r2/review.pdf) ／ [三面・等速とスロー](design-person/01-02/contact-response/joint-contact-r2/index.md) ／ [検証台帳](design-person/01-02/contact-response/joint-contact-r2/register.csv)。01-01正式採用とB方針を継承。10体の数値試験まで。外観・ゲーム内確認・01-02採用は保留。以下の旧版の記述は各保存時点の履歴。

**現行の設計順は01「人体・内面・全身動作」から。** 人を基準に、本編開始時にすでに存在する人・自然・物を分野ごとに揃える。既製品から何を設計・改造できるかを決め、必要な施設・動線・生息条件をもとに街と惑星を組み立てる。そのうえで、住民・企業・公共機関がどう動き、世界がどう変わっていくかを設計する。惑星全体が本編の舞台で、開始地点や初回の開放範囲はこの並べ替えでは固定しない。

[前の31設計・5実装の固定版](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/5b8f790a054148d0166411e4af47790e5937bf4a/docs/experience-design/phase-sequence.md) ／ [既存の全411要素の台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/inventory.md) ／ [旧ID対応](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/old-id-map.md) ／ [採用・レビュー記録](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/phase-reviews.md) ／ [刊行・版合わせのルール](phase-publication.md)

## 履歴｜01-01の最終設計レビュー待ち

**01-01「素体と体格差」は[FINAL-REVIEW-R1](design-person/01-01/final-review-r1/README.md)で最終レビューを受ける。** 標準男性B-M2 v16・女性B-F2 v17を保ち、女性標準胸へ確認済みv09の左右2立方体を統合。BODY-R5を引き継いだ92ケース（体格41＋年齢51）、38静止姿勢、診断8点を含むUV270原本が対象で、有限の保存例に残る数値未解決必須条件は0。全入力域・物理重心・動作中の接触の合格とはしない。

[最終レビューPDF・57頁](design-person/01-01/final-review-r1/review.pdf)は **2頁→5〜6頁→17〜25頁→29〜32頁→33〜44頁→45〜51頁**。標準女性の身構えで腕を追加2°開く候補、低身長と胸サイズの成立制限、女性16・25・70歳の身長比較で全3体をS2.20uに揃えた条件を含め、見た目を判断する。[採否・残件](design-person/01-01/final-review-r1/decision-register.md)／[検版・固定保存記録](design-person/01-01/final-review-r1/publication-audit.md)

PDF検版・固定コミット再取得の実施状態は刊行記録で確認する。v09標準形の確認と01-01全体の採用は別で、正式採用・mainへのマージ・01-02・MOD実装へは進めない。01-01の[完成条件7項目](phase-01-person.md#01-01の完成条件)と設計フェーズの順序は変更しない。

> **旧設計01「地形・地表・歩行」は新14に継承。** P01-R2の[検版済み64頁PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/275ee748df0e246d8cbbdfe3327de1bdecd5387b/docs/experience-design/design-01/review.pdf)・[原本と記録](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-01/README.md)・[旧31設計／5実装に対する影響表](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-01/phase-impact.md)はそのまま。保存と検版は済み、設計採用・実機検証・他冊の未反映の扱いは変更しない。草花C・根元Jなど従来の部分採用は継承する。

<a id="design-order"></a>
<a id="設計フェーズ"></a>
## 設計26章

章は分野ごとに設計を蓄積・更新する場所。番号と並びは従来の01〜26を維持するが、章の番号は作業工程や状態を表さない。従来の01〜31やD/I識別子、参照・ファイル名・レビュー記録は改名しない。制作フェーズは各章の比較・設計レビュー、Codexでの制作・統合、実機検証を指す。以下の既存の実装体験セットも維持する。

| 章番号 | 設計章 | この章で決める範囲 | 主な既存D資料 |
|---|---|---|---|
| 01 | [人の設計](phase-01-person.md) | 素体・関節・接点、顔・呼吸・仕草、性格・好み・習慣、欲求・感情・体調、動作台帳と個人差・状況差・中断、比較見本。 | [D06](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d06)・[D07](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d07)・[D10](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d10)・[D11](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d11) |
| 02 | 人物の外見・既製服 | 年齢・体格・顔・髪・肌、装いと既製服ブランド、発祥・取扱い・ラインナップ。身体に沿う表現と立体部品を分ける。 | [D06](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d06)・[D07](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d07)・[D18](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d18) |
| 03 | 素材・資源 | 土・石・砂礫・鉱石・木材・布などの種類、質感、寸法、用途、可採・残量。産地の位置は後で接続。 | [D05](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d05)・[D17](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d17) |
| 04 | 植物・菌類 | 樹木・草花・果樹・作物・水生植物・菌類の種類、姿、生育条件、用途。配置は17、時間による更新は25。 | [D03](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d03)・[D01](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d01) |
| 05 | 動物・生態 | 野生動物・家畜・鳥・魚・虫の種類、姿、行動、生息条件、人との接点。配置は17を参照。 | [D04](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d04)・[D15](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d15) |
| 06 | 食材・既存料理 | 家庭料理・外食・市販品、食材、季節、調理と保存。初期の商品と文化差。 | [D16](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d16) |
| 07 | 道具・家具・生活用品 | 用途、既存メーカーと商品ライン、見本、交換部品と修理の接点。 | [D07](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d07)・[D17](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d17)・[D18](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d18) |
| 08 | 道路の乗り物 | 自転車・二輪・乗用車・商用車・バス・公共車両のメーカー、基本型式、架装と色違い、操作・積載・整備の条件。 | [D19](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d19)・[D22](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d22) |
| 09 | 鉄道の車両 | 近郊・都市間・貨物の型式、用途、必要な駅・保守設備。運行・路線は19。 | [D22](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d22) |
| 10 | 船と航空機 | 船種・機種、旅客・貨物、港・空港の条件。製造者・運航会社・路線を区別する。 | [D22](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d22) |
| 11 | 競技・文化・娯楽 | 種目、用具、ルール、参加・観戦、行事、作品、公演、報道・配信と必要施設。 | [D13](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d13)・[D14](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d14) |
| 12 | 製作・改造・新製品 | 既製品から変更できる形・素材・機能。試作、加工、施工・破損・修理、独自の型と既製品改造の区別。発売と普及は23。 | [D14](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d14)・[D16](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d16)・[D17](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d17)・[D18](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d18)・[D19](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d19)・[D20](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d20) |
| 13 | 住宅・施設・街区 | 家、学校、店、工場、競技場、病院などの用途・寸法・配置・入口・歩行・車両と荷物の動線。 | [D09](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d09)・[D12](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d12)・[D13](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d13)・[D24](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d24) |
| 14 | 地形・地表・歩行 | 地盤、岩・土の境、歩行と支持面、掘削・回収・埋め戻し。前・設計01の資料と判定を継承。 | [D01](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d01)・[D05](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d05)・[D18](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d18) |
| 15 | 水域・水辺 | 川・滝・湖・海、水位・流れ・波・泡・飛沫・水たまり、入水・上陸。14と陸水境界を共有。 | [D02](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d02) |
| 16 | 空・気候・火山 | 太陽・月・星・雲、風・雨・雪・嵐、火山・溶岩・冷却。立地・生育・移動への条件。 | [D05-V](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d05-v)・[D02](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d02) |
| 17 | 植生・生息域の配置 | 04・05で定めた種類を地形・気候・土地利用と接続し、密度・林床・根・倒木・動物の生息域を決める。草花C・根元Jを継承。 | [D03](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d03)・[D04](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d04)・[D01](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d01) |
| 18 | 大陸・国・都市圏の配置 | 人・製品・施設から必要な立地を逆算し、惑星全体の地理、国と都市圏、地名・由来・地域差と照合する。開始国は固定しない。 | [D25](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d25) |
| 19 | 交通網・物流 | 道路・鉄道・航路・航空路、歩行・乗継、欠便、貨物配送、運行・整備網。08〜10の車両・船・航空機と接続。 | [D19](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d19)・[D22](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d22) |
| 20 | 生活設備・復旧 | 給排水・電力・通信、供給、保守、停止と復旧。 | [D23](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d23) |
| 21 | 生活時間・家庭・キャラメイク | 世界時計、生活開始、住民・世帯の選択、日課・休息・成長。前段の人体・外見を入力として使う。 | [D06](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d06)・[D10](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d10) |
| 22 | NPC・人間関係・学習 | 01で定めた内面・動作から、予定・約束・行動・会話を選ぶ。関係、対面・電話・メッセージ、学校・技能、委任と代替行動。 | [D11](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d11)・[D12](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d12)・[D20](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d20) |
| 23 | 仕事・市場・創業 | 仕入れ・在庫・売買・返品・金融、就職・創業・委任、新商品を試験販売して普及・修理・終売する流れ。 | [D21](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d21)・[D20](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d20) |
| 24 | 法律・公共サービス | 行政・医療・消防・警察・軍・司法・支援、反社会的勢力と社会への影響。権利、管轄、監督、相談と救済。 | [D24](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d24) |
| 25 | 季節・経年・継承 | 生育・栽培・飼育・採取、季節、産業・街の変化、転居、世代交代、世界に残る履歴。 | [D03](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d03)・[D15](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d15)・[D26](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d26) |
| 26 | 操作・共有・更新の全体確認 | UI・音・入力、同時操作、共有状態・永続化、再参加、導入・配布・互換。操作と保存の条件は各章で先に決め、本行で統合する。 | [D08](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d08)・[D27](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d27)・[D28](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-roadmap.md#d28) |

<a id="各フェーズに適用する共通基準"></a>
### 各章に適用する共通基準

- 共通基準は独立した章に数えない。1ブロック＝1m、16px/m、Blockbench Minecraft Style Guide、寸法・上限挙動・保存・受入判定を、それが関わる章に適用する。
- 世界の成り立ちを一から実行するのではなく、本編開始時の初期状態を先に設計する。各分野で登場範囲を一巡し、ブランドや型・種を代表例だけで打ち切らない。未定は未定とする。発祥・製造・販売・利用・修理は分け、元ネタと作中の由来も区別する。
- 既製品とプレイヤーの製作品を別の世界にしない。既製品の違いから変更できる形・素材・機能を決め、原型・改造・新商品を区別する。本番モデルを全て作るのは設計段階の条件ではない。
- 視覚資料は世界観を揃える。立体形状の判断が必要ならBlockbenchの代表原本と四面図・プレイ目線。歴史・法律・流通は地図・年表・関係図でよい。出典・地域・年代・固定条件・比較候補を記す。
- 後の段階で判明した地理・文化・物流上の矛盾は前段へ返す。変更を手前の正本に記録し、他冊の図・背景や実装受入条件も照合する。**順序の改訂と、全仕様・PDF・モデルへの反映は別。** 下記の移管表は今回の担当対応であり、詳細台帳・PDF・全画像・受入条件の再照合・移管は更新待ち。

<a id="previous-order-map"></a>
## 前の設計01〜31からの担当移管

| 旧順 | 旧フェーズ | 現行順の主な移管先 |
|---|---|---|
| 01 | 地形・地表・歩行 | 14 地形・地表・歩行 |
| 02 | 水域・水辺 | 15 水域・水辺 |
| 03 | 植物・生育 | 04 植物・菌類 ／ 17 植生・生息域の配置 ／ 25 季節・経年・継承 |
| 04 | 動物・生態 | 05 動物・生態 ／ 17 植生・生息域の配置 |
| 05 | 地質・資源 | 03 素材・資源 ／ 14 地形・地表・歩行 |
| 06 | 火山・溶岩 | 16 空・気候・火山 |
| 07 | 空・気候・天候 | 16 空・気候・火山 |
| 08 | 植生・林床 | 04 植物・菌類 ／ 17 植生・生息域の配置 |
| 09 | 人物生成・キャラメイク | 01 人体・内面・全身動作 ／ 02 人物の外見・既製服 ／ 21 生活時間・家庭・キャラメイク |
| 10 | 身体・服・持ち物 | 01 人体・内面・全身動作 ／ 02 人物の外見・既製服 ／ 07 道具・家具・生活用品 |
| 11 | 操作・UI・手応え | 26 操作・共有・更新の全体確認 |
| 12 | 街区・住居・施設 | 13 住宅・施設・街区 |
| 13 | 生活時間・家庭 | 01 人体・内面・全身動作 ／ 21 生活時間・家庭・キャラメイク |
| 14 | NPC・会話・関係 | 01 人体・内面・全身動作 ／ 22 NPC・人間関係・学習 |
| 15 | 学校・学習・技能 | 13 住宅・施設・街区 ／ 22 NPC・人間関係・学習 |
| 16 | スポーツ・競技 | 11 競技・文化・娯楽 ／ 13 住宅・施設・街区 |
| 17 | 文化・創作・公演 | 11 競技・文化・娯楽 ／ 12 製作・改造・新製品 |
| 18 | 栽培・飼育・採取 | 05 動物・生態 ／ 25 季節・経年・継承 |
| 19 | 食材保管・料理 | 06 食材・既存料理 ／ 12 製作・改造・新製品 |
| 20 | 素材・加工・試作 | 03 素材・資源 ／ 07 道具・家具・生活用品 ／ 12 製作・改造・新製品 |
| 21 | 製作・建築・修復 | 02 人物の外見・既製服 ／ 07 道具・家具・生活用品 ／ 12 製作・改造・新製品 ／ 14 地形・地表・歩行 |
| 22 | 車両・道路交通・整備 | 08 道路の乗り物 ／ 12 製作・改造・新製品 ／ 19 交通網・物流 |
| 23 | 売買・在庫・金融 | 23 仕事・市場・創業 |
| 24 | 仕事・事業・委任 | 12 製作・改造・新製品 ／ 22 NPC・人間関係・学習 ／ 23 仕事・市場・創業 |
| 25 | 公共交通・物流 | 08 道路の乗り物 ／ 09 鉄道の車両 ／ 10 船と航空機 ／ 19 交通網・物流 |
| 26 | 地域設備 | 20 生活設備・復旧 |
| 27 | 公共サービス | 13 住宅・施設・街区 ／ 24 法律・公共サービス |
| 28 | 地域の成り立ち | 18 大陸・国・都市圏の配置 |
| 29 | 季節・経年・継承 | 25 季節・経年・継承 |
| 30 | 多人数・永続化 | 26 操作・共有・更新の全体確認 |
| 31 | 配布・更新 | 26 操作・共有・更新の全体確認 |

<a id="implementation-order"></a>
## 実装フェーズ：設計をつなぎ、遊べる体験でまとめる

| 順番 | フェーズ | できるようにすること | 既存の受入テストID |
|---|---|---|---|
| 01 | 外出して帰る | 人物を作り、自宅から道・水辺・施設を往復する。 | [I01](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i01) → [I02](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i02) → [I03](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i03) → [I08](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i08) → [I04](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i04) → [I09](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i09) |
| 02 | 街で過ごす | 住民と話す、通学する、競技や創作に参加する、買い物する。 | [I10](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i10) → [I11](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i11) → [I12](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i12) → [I13](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i13) → [I20](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i20) |
| 03 | 採って作る | 自然を観察し、採取・栽培・飼育・採掘から料理・製作・修理までつなぐ。 | [I05](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i05) → [I06](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i06) → [I07](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i07) → [I07-V](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i07-v) → [I14](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i14) → [I15](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i15) → [I16](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i16) → [I17](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i17) → [I18](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i18) |
| 04 | 働き、地区を行き来する | 仕事を任せ、車や公共交通で移動し、配送・設備・公共サービスを使う。 | [I19](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i19) → [I21](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i21) → [I22](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i22) → [I23](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i23) → [I24](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i24) → [I25](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i25) → [I26](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i26) |
| 05 | 同じ世界に住み続ける | 季節・転居・多人数・再参加を通し、配布と更新を確認する。 | [I27](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i27) → [I28](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i28) → [I29](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/implementation-roadmap.md#i29) |

**実装への移行条件**：対象体験に必要な設計が採用済みで、仕様・原本・比較見本・実機の合否条件をGitHubの固定コミットから開けること。旧I識別子・5つの体験セットは引き継ぐ。採用前にコーディングを始めず、採用版が揃った後で、全体の依存と実装順を一つのCodex指示へまとめる。ビルド成功だけでは完了としない。実際にプレイし、開けるスクリーンショットまたは短い録画を残す。
