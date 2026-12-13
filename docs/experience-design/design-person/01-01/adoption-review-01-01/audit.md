# 01-01｜検証の範囲と再現手順

[採否の索引](README.md) ／ [309件別表](blockbench.md) ／ [PDFと原図・原本の対応](data/page-map.json) ／ [バイト照合用スクリプト](verify.py)

## 版の固定

2026-12-13 JST。対象は mereep11001zzz-sketch/minecraft-liferp-design の work/bust-deformation-v05。[照合開始点 b386752](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/b386752c1f36ef2149ac2f7e8f1665af372d0962) は作業ブランチ先端。[main 7d66135](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/7d661358c497f54c7fb5433826ce6929d6701178) はその32コミット前の祖先。開始時にどちらにも後続差分なし。設計原本、モデル、R2・R3の検版済みPDFと台帳はその版を引き継いだ。新しい記録の範囲は画像による採否判断、現行原本と寸法の対応、未実施だった実アプリ検証、追加の静的照合。正式採用なし。

| 継承した証拠 | 今回の扱い |
|---|---|
| [Phase 01](../../../phase-01-person.md) と [R2統合設計](../final-review-r2/design.md) | 本誌は依頼の7項目順。Phaseの条件1は本誌1、2は2、3は2・3・5、4は3・4、5は4・5・6、6は1～4・6、7は7に対応。旧成人15案は比較履歴。 |
| [R2検版](../final-review-r2/publication-audit.md) ／ [再取得](../final-review-r2/data/fixed-retrieval.json) | 100頁PDFのSHA-256は 5841498df9f1f7f6bd46b5d761c4afe47c9854aeaba346bb6850bd7e8a4119ea。112測定、64姿勢、342候補・UV、別枠9診断。 |
| [R3設計](../bust-common-rules-r3/design.md) ／ [検版](../bust-common-rules-r3/publication-audit.md) ／ [再取得](../bust-common-rules-r3/data/fixed-retrieval.json) | 79頁PDFのSHA-256は 5a5153190683ee96b96d154d9404fa738b869aedb3c1b7b5179ee676ecc966d3。承認前14件を除外。414は現行対応表の件数、213は実アプリ用の追加ファイル数。R3は胸だけの追加レビュー。 |
| [基準の照合](data/source-check.json) ／ [元の監査](../final-review-r2/data/standard-geometry-audit.json) | v16・v17の腕下ろしとTを照合。v09は 4848c82c29ede87110cbdda449df0585cd3f5797c82cbb92c8274a8644cd8bcb のまま。D134は 64afe9390ce329ff5173d2cb2d9ab3beea2625d9658816f80d23366de6b0d398。 |

## 第三者が元の形を開く

1. この索引と同じコミットを開く。ローカルでSHA-256を比べる際はチェックアウトの自動改行変換を無効にするか、Gitのblobそのものを使う。この検証ではWindowsのCRLF変換を除いてGitと同じバイトに揃え、読込前後に原本SHAを照合した。
2. [本誌の頁対応](data/page-map.json) の sources からR2/R3の頁、入力ケース、モデルパス、SHA、比較PNGを引く。[R2の原本台帳](../final-review-r2/data/model-manifest.json)は元の形。[R3現行対応](../bust-common-rules-r3/data/review-register.csv) の source_path と path は変更前と変更後。同じ行IDが別のファイルを指すことがある。たとえば R2-M0310 の元はS1.80、現在の path はD134。アプリ記録のidは実際に開いたファイル単位で、index_ids欄はR3側の行ID。
3. 元の体形は [R2の入力](../final-review-r2/data/input-parameters-combined.csv) と [部位寸法](../final-review-r2/data/part-dimensions-combined.csv.gz)、派生は [R3入力](../bust-common-rules-r3/data/current-inputs.json) と [成立範囲](../bust-common-rules-r3/data/feasibility-register.json) を参照。胸以外の差分が空なら元の身体を引き継ぐ。丸めた表示値から再生成せず、該当 .bbmodel を直接開く。ZIPでまとめて参照する場合は [R2](../final-review-r2/editable-models.zip) ／ [R2不成立](../final-review-r2/rejected-diagnostics.zip) ／ [R3](../bust-common-rules-r3/editable-models.zip)。
4. 保存前の完全精度原本で判断する。画面は上＋Y・前−Z。図版では共通の縮尺と床線、アプリの撮影では全件に同じ斜め正射影を用いた。外観の判定は比較PNGと測定結果の両方を見る。[実機証拠](roundtrip-evidence.zip)内の saved は検証時の複製である。
5. リポジトリのルートで Python 3 の標準ライブラリを使い、本ディレクトリの verify.py を実行すると元の台帳、実機保存とプレビュー、誌面を読み取り専用で再照合できる。実機の再実行は別。

## 実機を通した工程

- Windows版 Blockbench 5.2.4、Generic Model（free）、専用プロファイル。実行日時は [application.csv](data/application.csv) の time 列。起動済みの利用者側のプロジェクトに触れず、別インスタンスのアプリ内APIで自動実行。旧Web版の起動失敗は[旧記録](../final-review-r2/application-validation/2026-12-13-attempt-01/README.md)に残した。
- [R2の96件](../final-review-r2/data/application-checklist.json)と[R3の213件](../bust-common-rules-r3/data/application-status.json)をパスとSHA-256で照合し、重複0。先行は M0139 → M0271 → M0344 → M0276 → M0351 → M0272 → D134 → 薄胸大の元姿勢と位置候補 → 標準接合候補。先行10件のアプリ表示・再読込・失敗対照を確かめてから残り299件を処理。M0344とM0276は同名でパスもハッシュも異なる。診断ファイルの失敗保持は正常な再現。
- 各回 Blockbench.read → loadModelFile で実ファイルを開き、画像ロードと実メッシュの描画を確認。Codecs.project.compile と Codecs.project.write で別名の .bbmodel に書き、保存パスの変更を確認。Project.close 後にプロジェクトが空になったことを確認し、保存ファイルをもう一度開いた。別のプロジェクトUUID、箱UUID、実メッシュの世界頂点、描画用UV、面ごとの画像参照、回転と各PNGの復号RGBAを採取した。元パスはCSVに、実行ログ内はファイル名に限定。
- [実行ログと別名保存版](roundtrip-evidence.zip)は309組。[プレビュー](viewport-evidence.zip)は1236×946pxの透過PNG。アプリの Preview.selected.render を使い、補助線を隠した画面を取得。原本と再読込を全件画素比較し、再読込の一覧と先行群・重要箇所を目視。64件でPNGはバイト一致、差の最大はR3-D101の85画素。個々の全方向を実機で拡大観察したという意味はない。
- 309件の8,941箱、53,646面、787画像で部品識別とUV・画素を保持。読込・保存・再読込失敗0。アプリ実メッシュと対応ファイルの剛体変換頂点との最大距離は読込時0.000000242u、再読込時0.000000244u以内。前後の実メッシュ頂点集合には最大0.000015624uの差。実際に保存された小数5桁相当の丸めで座標最大0.000005u、回転最大約0.000005°、辺長最大約0.000010uの差が出た。
- [接続差](data/joint-delta.json)で1e−8uを超える微小な分離は163件、最大約0.000010u。厳密な立方体性56件・鏡像32件・左右辺長9件のいずれかが新たに1e−8uの判定を外れたのは重複を除き77件。分離と合わせて191件。これを消すための補正や原本変更はしていない。CSVの new_strict_fail は立方体・鏡像等、gap_after は接続、result は往復の成否を示す。
- 今回の追加調査の目安は頂点移動2e−5u、二部位の相対変化4e−5u。保存座標の半刻みと回転の実頂点差を確認し、二部位は双方の移動分を見込んだ。これは調査の目安に限り、既存の成立条件を緩和しない。[露出と交差の前後](data/contact-delta.json)で新たな外部交差は0。もともとの失敗のうち309件に含まれるものは維持した。完全精度が必要な工程では別名保存版を正本に置き換えない。

## 静的確認の読み方

- [支持と接続](data/support.json)。R2とR3の136静止姿勢に、保存回転 Rz Ry Rx を適用。両足裏8頂点と頭の前方向を確認し、左右足裏の水平投影の凸包と腰中心の水平距離を求めた。肩、肘、掌、各指、腰、脚などの接続は回転箱の15候補軸で分離を検出。肩の補助箱があるThinLeanの前傾・身構えでは、補助箱経由に加えて上腕と胸郭も重なる。肩自体の接続として区別した。胸と腕は[既存の検査](../bust-common-rules-r3/tools/common_audit.py)で交差立体の頂点が胸郭の外にあるかを判定。内部の重なりや意図した前方の出幅は許容した。
- [旧比較の不足分](data/pose-gaps.json)。R2 p.50–51の4入力を現行対応へ引き直し、D134の既存4姿勢を使用。ほかの12組は[保存済み変換](../final-review-r1/tools/build_postures.py)で既存身体の胸郭中心と回転を用いてメモリ上で剛体変換し、外部交差と接合を点検。ファイル化していないため実機外観は未検証。
- [寸法照合](data/measurement-check.json) は [測定契約](../final-review-r2/measurement-contract.md) の全高・床・左右肩・目線・腰・股下・左右掌の局所north面中心・座面基準と静的座高を [112件の測定CSV](../final-review-r2/data/measurements-combined.csv) と照合。R3対応がある場合は実際の派生を優先した。年齢の連続性・低身長の失敗は [54形状の記録](../final-review-r2/data/age-boundary-audit.json)を継承。
- [UVの追加照合](data/uv-r3.csv)。[既存の面検査](../final-review-r1/tools/uv_audit.py)をR3の追加213件だけに適用。R2既存59,886面と合わせ97,116面。面間の空白、重なり、整数、8×8と実PNG寸法を照合。チェックと1px線の表示は本誌p.20。動作やゲーム内のフィルタリングは判定外。
- PDFは保存済みPNGと実アプリのプレビューを用いて組版。旧PDFの頁参照は照合開始コミットに固定。Poppler 26.11.0 で全頁を描画し、[検版台帳](data/proof.json)に画像数、リンク数、画素とPNGのSHAを保存。p.1–21は画像あり、p.22は採否表と文章。
