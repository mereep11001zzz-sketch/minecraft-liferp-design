# BUST-DEFORMATION v05｜刊行・検版・固定版確認

2026-12-12 JST。**全25点外観不合格・正式採用なし。** 本記録の検版合格は資料の読める状態と測定の整合を示し、形状の採用を意味しない。

## 1. 引継ぎと変更範囲

- ユーザー指定のv04図版保存点：`a35f93b6b3de3c6bf850d7d71b8ec27d7ec8ed13`。
- 開始時と保存前のmain：`7d661358c497f54c7fb5433826ce6929d6701178`。
- 後続のv04 PDF保存を確認し、`work/bust-top-face-v04` の `f037350fad0d687cdefddcbc3e91003799f75673` を親にした。
- 今回の作業ブランチ：`work/bust-deformation-v05`。追加はv05のみ。現行入口としてルートREADME・01-01索引・フェーズ01正本を更新する。
- 標準B-F2 v17、BODY-R5、v04以前の比較版を保持。女性試作内の胸郭X幅と左右のバスト以外はソース原本を保持する。胴・首・腕・手・腰・脚・姿勢・テクスチャは変更しない。

v04のB・Cは方向を読む検証例であり、選択肢から採用案を選んだものではない。同じ式の入力だけを変える。下向きをサイズへ自動連動させない。入力を丸めて救済する処理はない。

## 2. 保存物

| 保存物 | 内容 |
|---|---|
| review.pdf | A3横16頁。出幅・間隔の中間点、3方向の無地図、実断面、入力と実測、成立範囲、不合格理由 |
| models/ | 標準試作胸郭の25編集原本。各左右1個の2.80u立方体。入力・原本SHA-256はcases.json |
| editable-models.zip | 25原本と配置式・入力・実測・数値検査・再現コード。比較用で正式採用原本ではない |
| renders/ | 同一の照明・材質・カメラによる75視点。正面・真横・斜め下 |
| figures/ | 比較5図、断面5図、個別25カードの計35図 |
| data/ | 入力、保存原本の独立測定、成立範囲、外観判定、図版・PDF検版 |
| tools/ | 生成・独立測定・範囲走査・図版・組版・梱包の再現コード |

PDFの最終SHA-256は `4174d73c53284fafbd6a5c3d474e3aab5fc5112cd79d074cde0f1dffd8043aca`、大きさは **3,217,458 bytes**。全頁に「全25点外観不合格・正式採用なし」を表示する。

## 3. 保存原本の独立検査

生成器とは別の検証器で25原本のJSONを読み、回転後の立方体を再構成した。出幅・中心間隔・面法線の方位角と俯角、内部支点、等辺・6面・左右対称、胸郭幅以外の身体要素保持を照合。凸半空間と投影多角形の全頂点から付け根・脇の空隙の極値を求め、描いた2断面だけで接続を判定していない。

数値条件は **9成立・16不成立**。v03の既知の微小空隙 `0.01883429175394946u` も独立に検出する。幾何比較の許容差は1e-8u。入力と面角度の中間30点の最大誤差は約3.6e-15度。

**正面外端の測定を訂正した。** 胸郭のX範囲より外にある部分は、Zが胸郭前面より奥でも正面から見える。この外端と、胸郭前面より前の部分だけを切り出した外端を分離した。外向きp=0.32uは数値成立へ訂正し、最終の図・表・PDF・集計を9成立で統一した。モデル・入力は変えていない。中央の間隔は胸郭に隠れない前方輪郭で別に測定する。

記録：[独立幾何検査](data/independent-geometry.json) ／ [入力と原本ハッシュ](data/cases.json) ／ [実測CSV](data/measurements.csv)。

## 4. 成立範囲・体格転用と外観

1,598件の数値プローブ、12個の1次元断面、30件の中間角度、標準で数値成立した9入力のLean・薄い胸郭への18転用を保存。転用の数値成立は7件。下向き15°では薄い胸郭・Leanとも背面突出を防ぐ下限が下側接続を守る上限を上回る。今回の固定寸法・固定配置の制約であり、将来の全配置を否定しない。

範囲走査は0.02u刻みで見つけた遷移を幅1e-7u以内まで二分した。探索下端0.01uは設計上の最小値ではない。未探索の4次元全域や、粗い刻みの間の細い孤立成立領域を証明したとは扱わない。

主担当と独立担当が全25点の正面・真横・斜め下を確認した。広い板状の前面、傾いた四角い側面、共通の棚・帯、出幅が小さい混合方向の折れ目状の露出が残った。**外観合格0件。** 底面の段差だけで失格にせず、全体が板・棚に見えることを失格理由とした。

標準の外観合格範囲が得られなかったため、Lean・薄い胸郭の編集原本派生は制作せず、同一入力の数値診断で止めた。25比較原本・図・PDFは残す。正式採用・01-02・MOD実装には進めない。

記録：[成立範囲](data/ranges.json) ／ [主担当の外観判定](data/appearance-review.json) ／ [独立外観判定](data/appearance-independent.json)。

## 5. 図版とPDF全頁の検版

75視点は画角の欠けなし。35図は注釈領域外・文字同士の重なり0件。断面は保存原本の12辺との平面交差から作り、図のために形状を補正していない。

**MuPDFとPopplerで全16頁をそれぞれ描画し、担当を分けて1頁ずつ目視した。** 日本語の欠字、図抜け、切れ、表・注釈の重なり、状態表示の不足は認めない。最終変更は16頁の資料案内文のみで、1〜15頁は変更前後の描画画素が完全一致し、16頁は最終版を再目視した。

PDFに埋め込んだ10比較・断面図は抽出RGB画素が原図と完全一致。別の透過図2枚はアルファと不透明RGBが完全一致し、半透明の縁だけPDF内部の乗算・逆乗算で8bit値の差が最大0.753未満となる。形状や視認差はなく、この差を「全画素一致」とは記録しない。図の元SHA-256、25編集原本のSHA-256は最終版と一致する。

記録：[図版監査](data/figure-audit.json) ／ [構図監査](data/render-framing-audit.json) ／ [組版台帳](data/pdf-layout-audit.json) ／ [MuPDF全頁検版](data/pdf-visual-audit.json) ／ [Poppler独立全頁検版](data/pdf-poppler-audit.json)。

## 6. 固定コミットからの再取得

**再取得確認済み。資料保存点は `b980bf78b6fa155baa66f691dd216013ba1dc4a4`。** 固定コミットのraw URLから、PDF・編集原本・ZIP・図版・数値資料・入口を別の取得先へHTTPで読み直した。全194ファイルの大きさとGit blob SHA-1が保存前と一致し、配布物マニフェスト189件のSHA-256も全件一致した。GitHubのツリー `ba077b00fa8001797c3724d63dc7d972e1702e4b` は検版・梱包時のローカルツリーと同一。

| 再取得した対象 | 確認結果 |
|---|---|
| PDF | 3,217,458 bytes、上記SHA-256一致。全16頁をMuPDFで再描画し、検版版と全頁RGB画素が一致。各頁の不採用文言も読み取り確認 |
| 編集原本25点 | 全件JSONを開き直し、cases.jsonのSHA-256一致。左右2個の6面立方体を保持 |
| 編集原本ZIP | 301,584 bytes。SHA-256 `531007815383fb26138f3b03d94ff97634dd166ae0e41bcf9d9a5e766951bdb1`。43エントリ、内部ハッシュ42件一致、25原本は個別保存ファイルと一致、破損0 |
| 図版・入力・数値検証・コード | 保存前と全件ハッシュ一致。再取得による再生成・補正なし |
| 変更範囲 | v05の追加とルートREADME・01-01索引・フェーズ01正本の入口更新のみ |
| 保護原本 | B-F2 v17、BODY-R5、v03、v04の各ディレクトリのGitツリーは親保存点と同一 |

同じ資料保存点の固定リンク：[16頁PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b980bf78b6fa155baa66f691dd216013ba1dc4a4/docs/experience-design/design-person/01-01/bust-cube-study/v05/review.pdf) ／ [25原本の一覧](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b980bf78b6fa155baa66f691dd216013ba1dc4a4/docs/experience-design/design-person/01-01/bust-cube-study/v05/models/README.md) ／ [原本ZIP](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b980bf78b6fa155baa66f691dd216013ba1dc4a4/docs/experience-design/design-person/01-01/bust-cube-study/v05/editable-models.zip) ／ [配置式](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b980bf78b6fa155baa66f691dd216013ba1dc4a4/docs/experience-design/design-person/01-01/bust-cube-study/v05/design.md) ／ [成立範囲](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/b980bf78b6fa155baa66f691dd216013ba1dc4a4/docs/experience-design/design-person/01-01/bust-cube-study/v05/data/ranges.json)。

全ファイル・頁別の照合結果は [固定コミット検証記録](data/fixed-commit-verification.json)。本節と同記録の追記は後続コミットで行い、資料本体のblobは変えない。現在の固定版から相対リンクで開くPDF・原本も、上記で検証した内容と同じ。

ファイル単位の保存前基準は [配布物マニフェスト](data/artifact-manifest.json)。マニフェスト自身と、後から確認結果を追記する本記録・固定コミット検証記録は循環参照を避けるため対象から外す。原本・図・PDF・入力・検証・組版コードは含める。

## 7. 確認の限界

保存済みJSONの静止形状と図・PDFの検証である。BlockbenchのGUI実操作、アニメーション、衣服、Minecraft実機の確認は行っていない。今回のルールは採用版ではなく、数値上つながっても外観で失格となる範囲と理由を含む比較記録。
