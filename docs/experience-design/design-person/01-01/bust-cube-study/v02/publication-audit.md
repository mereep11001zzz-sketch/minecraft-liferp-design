# BUST-PIVOT v02｜刊行・検版記録

記録日：2026-12-11 JST。版ID：`P01-01-BUST-PIVOT-v02`。本書は比較物の一致・検版を記録する。**自然な付け根は未解決、外観合格0件、正式採用なし。** 刊行の成立を形状の採用へ読み替えない。

## 1. 再開点と済んだ作業の引継ぎ

指定BODY-R5は `7d661358c497f54c7fb5433826ce6929d6701178`。開始時と刊行直前に `main` がこの保存点であることを確認した。後続の `work/small-bust-cube-study-v01` は `744a28c4ea47c4e8d810d9d87fa2bb280452db1f` で、指定された2.40u立方体の初期試作とR5比較が保存されていた。この原本を引き継ぎ、元の正面・真横・斜め6画像をハッシュ照合して再利用した。

最初の小さめ1体を胸郭内の支点へ移し、下からの2画像と実断面を加えた比較図を **`51ca209cc41a3e8e7947d1c5123f1b5d3001b3d9`** に先行保存した。後の26診断原本はこの保存後に追加した。先行保存のモデル・比較図・マニフェストを今回の図版訂正で上書きしていない。

保護対象は `body-r1`〜`body-r5`、標準B-M2 v16・B-F2 v17、`bust-cube-study/v01`。これらと保存済み骨格・体格・姿勢の内容は変更しない。今回の追加保存と、ルート索引・01-01索引・進捗表の案内だけを更新する。

## 2. 実物資料の同定

ユーザーが指定したReece et al. (2015) Figure 6とWeiherer et al. (2022/2023) Figure 9を実画像で確認した。Fig6は著者研究室の出版物一覧から公開された出版社版PDFでも照合し、立位は左列の3例だけを用いた。Fig9は実スキャンから学習した統計モデルであり、個人の実スキャン一覧とは扱わない。

取得先・ハッシュ・図の読み取り・版別ライセンスは [sources.md](sources.md)。公開成果には元の論文図を転載せず、出典リンクと独自の模式図を使う。ラフから人体の実寸や隠れた支点を推定していない。

## 3. 原本と数値の検証

[独立検査](data/independent-verification.json)は生成処理をimportせず、保存原本のJSONを読む。27原本・54立方体・1,235項目を照合した。ファイル監査27 PASS、幾何条件23 PASS、意図した失敗4 EXPECTED_FAIL、想定外0件。計算した世界頂点の最大差は3.5527×10^-15u。

基準支点移設では左右各8頂点の不変性、全モデルでは胸の各辺2.40u、Y平行移動0、前側稜線の両端Y、出幅、支点の内包、胸郭と箱の接触多角形、上下左右背面の余裕を検査した。全29要素中、胸以外27要素・UUID・埋め込みテクスチャ・outlinerを元のケースから保持した。

幾何失敗は `lower60-rejected` の胸郭上端、`lean-lower40`・`lean-outward10`・`thin-lower40` の背面。小さな負の余裕もゼロへ丸めていない。未補正対照2例は出幅0.64uの主比較と分ける。yawを含む場合、正面で水平な稜線と全箱の最小Z点は同じ集合ではない。断面図の橙点は「断面内最前」と明記した。

[目視記録](data/visual-review.json)では14ケース・53画像レコードを別担当が確認した。残りの診断もPDF検版で確認した。板状の広い面、脇の硬い境界、下面の棚やくさびが残り、今回の比較で外観合格は得られなかった。**離れ＋下がりと小・標準・大へのモデル展開は、指定された合格条件を満たさないため実施していない。**

## 4. 図版とPDFの検版

比較セルは8uの平行投影範囲、同じ測定直立、同じR5照明。Blender 4.3.2 / Cycles CPU / 32 samples / seed 0 / denoiseなし。胸郭まわりを抜粋し、元の全身原本は保持する。形のラフ4枚は独自の2D模式図で、保存立方体のレンダリングと明確に分けた。

PDFはA3横24頁。保存したPDF本体をPyMuPDFで全頁描画し、1〜12頁と13〜24頁を分担して目視した。欠図、文字切れ、重なり、図と採否の対応、支点と角度の表示を確認した。検版で見つけた逆行列の上付き文字の欠けは `R^(-1)` の表記へ直し、句点だけの改行も修正した。修正頁だけを再目視し、変更していない頁は描画ハッシュで同一性を確認した。

[全頁の検版・描画記録](data/pdf-proof.json)、[1〜12頁](data/pdf-review-part1.json)、[13〜24頁](data/pdf-review-part2.json)。PDF内の頁画像は2560px幅、個別の頁画像は3200px幅。原本の頂点や寸法に表示上の丸めを反映していない。

## 5. 配布物の固定値

| 物 | 内容 | bytes | SHA-256 |
|---|---|---:|---|
| `review.pdf` | A3横24頁 | 10,463,317 | `00811971fa31aac8ef409b11ec33a5e450edf008dc5fa8c6437e5392eed336c4` |
| `editable-models.zip` | 27原本と寸法・検証台帳 | 203,142 | `133558f25ab13b9745b2424b0ae989dc4e0a8d22bade75edab77f4f5b85ec62e` |

ZIPを開いて全27原本を取り出し、個別配布の原本とバイト単位で一致することを確認した。原本ごとの値は [model-sha256.txt](data/model-sha256.txt)、配布物全体の一覧は [artifact-manifest.json](data/artifact-manifest.json)。再現手順は [tools/README.md](tools/README.md)。

Blockbench GUIへの手動インポート、動作・服の接触、MOD実機は未実施。01-02および正式採用も未実施。今回の外観不合格は試した有限の配置についての判定であり、立方体のあらゆる配置が不可能だという証明ではない。

## 6. GitHub固定版の再取得

**再取得照合を完了した。** 刊行コミットは **`2ceb3565ffc0dc4b88139c0903f8c164953020bf`**、保存ブランチは `work/bust-shape-pivot-v02`。GitHubへ保存したツリーはローカル検版ツリー `f567efcc279e8b4e3f13df674ffbeee7d8ee1bb5` と一致した。

- [固定刊行版の索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/2ceb3565ffc0dc4b88139c0903f8c164953020bf/docs/experience-design/design-person/01-01/bust-cube-study/v02/README.md)
- [固定24頁PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/2ceb3565ffc0dc4b88139c0903f8c164953020bf/docs/experience-design/design-person/01-01/bust-cube-study/v02/review.pdf)
- [固定27原本の索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/2ceb3565ffc0dc4b88139c0903f8c164953020bf/docs/experience-design/design-person/01-01/bust-cube-study/v02/models/README.md)
- [固定編集原本ZIP](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/2ceb3565ffc0dc4b88139c0903f8c164953020bf/docs/experience-design/design-person/01-01/bust-cube-study/v02/editable-models.zip)
- [固定配布物一覧](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/2ceb3565ffc0dc4b88139c0903f8c164953020bf/docs/experience-design/design-person/01-01/bust-cube-study/v02/data/artifact-manifest.json)

固定コミットのraw URLから、一覧ファイルと**配布物86点・計33,353,304 bytes**を作業コピーとは別の取得先へHTTPで取得した。86点すべてのSHA-256とbytesが検版版の一覧に一致。PDFは10,463,317 bytes、SHA-256 `00811971fa31aac8ef409b11ec33a5e450edf008dc5fa8c6437e5392eed336c4` で一致した。

取り直したPDFをPyMuPDF 1.26.6・倍率1.1で**全24頁描画**し、全頁のPNGハッシュが目視検版したPDFの描画と一致した。取得した27原本はすべてJSONとして開き、各29要素が立方体であることを確認。取得したZIPも開き、各原本が個別配布の27ファイルとバイト単位で一致した。

詳細は [再取得記録](data/retrieval-audit.json)。この第6節と再取得記録は、図版・原本・PDFを変えずに後続コミットへ追記する。配布物一覧は循環参照を避け、この刊行記録・一覧自身・再取得記録を対象外と明示している。同じ後続コミットから開いても、配布物は上の固定刊行版と同一である。
