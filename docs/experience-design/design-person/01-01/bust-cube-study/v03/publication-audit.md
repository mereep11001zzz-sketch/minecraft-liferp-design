# BUST-CONNECTION v03｜刊行・検版記録

2026-12-12 JST。胸郭・バスト・胴の接続に限定した現行1体＋候補1体の比較。資料の検版完了と、形の採用は別に扱う。候補の接続条件は成立するが、無地の正面が一続きの帯に見えるため外観は未採用。サイズ差・離れ型・下がり型へ展開していない。

## 1. 修正元と原本の保持

開始時にGitHubの `main` は `7d661358c497f54c7fb5433826ce6929d6701178`、比較作業ブランチ `work/bust-shape-pivot-v02` は `ebe8e344d66fbc4ab3d2b01587f68d6b03373110` と確認した。後者の保存済み原本・24頁PDF・検版記録を回収し、別の作業ブランチ `work/bust-connection-v03` へ継承した。

現行モデルはv02の `F-pivot-preserved__measurement.bbmodel` とバイト一致。候補は左右の胸の2要素だけを変更し、他27要素・アウトライナー・無地の埋め込みテクスチャを保持した。胸郭・胴の形状は標準B-F2 v17と一致する。標準B-M2 v16・B-F2 v17、BODY-R5、v01・v02の既存原本・図・PDFに変更を加えていない。

## 2. 今回の条件と出典

「バスト下端を胸郭底辺へ揃える」条件を撤回。底面や段差は許容し、付け根の奥の隙間、背面への突出を実断面で調べた。小さめを箱の縮小で作らず、両体の前方出幅0.64uを維持した。

BiNdi_の作例と添付動画は見え方の参考。動画4.0秒・7.5秒等の観察を記録し、内部の支点や寸法は推測で写していない。外部モデル・テクスチャ・動画画面を成果物へ取り込んでいない。[出典](sources.md)、[時刻別の観察](data/reference-observations.json)、[依頼原文](request.md)。

## 3. 独立した数値・外観の検証

[verify_pair.py](tools/verify_pair.py)は生成処理をimportせず、保存したJSONを読み直す。[検証記録](data/independent-verification.json)と[CSV](data/parameters.csv)に、箱寸法・世界頂点・接触断面・支点・局所隙間・背面余裕・不変要素を保存した。

- 候補：左右各3.10u立方体、X回転+15°、出幅0.64u、真の最前辺の両端Y差0。
- 胸郭前面で片側3.10×2.56uの広い接合。支点は胸と胸郭が重なるYZ断面の面積重心。
- 胸郭より下の中央部は胴の内部に収まる。胴より外側の左右0.65u幅は、上へ胸郭に続く露出下面・段差。
- 候補の最下点Y=17.903291uと胴上端Y=18.20uは一致しない。背面余裕は0.043291u。
- 現行の下端には最大0.018834292uの局所隙間。高さ範囲Y=18.301778017〜18.306824650u。比較対象の失敗として記録し、元版は変更しない。

候補の接続条件はPASS、現行の局所隙間はREFERENCE_FAIL、想定外の監査失敗0。数値上の成立を自然な外観の採用に読み替えない。左右がX=0で接して同じY/Z位置・角度なので、無地の前面は一続きになる。

## 4. 描画と全8頁の検版

Blender 4.3.2 / Cycles CPU / 32 samples / seed 0 / denoiseなし。現行・候補の対応する6方向は同一カメラ・照明。胸郭周辺4方向は縦10.8uで首から腰まで、全身2方向は縦30u。全12画像の入力原本・カメラ・画像ハッシュと、画角で切れた頂点0件を照合した。[描画記録](renders/render-manifest.json)。

初回の候補では胸郭とバストの共面が黒く表示された。これを空洞の証拠にせず、両体とも首・胸郭・胴・腰・左右胸の6固体の正確な和集合を一時的に描画して内部の重複面を除いた。追加の穴埋め形状・平滑化・ベベルはない。保存bbmodelは29箱のまま。外接範囲を保存値と照合した。原本の共面は残るため、Blockbench GUIやMOD実装で解決済みとは扱わない。

PDFはA3横8頁。最終PDF本体をPyMuPDF 1.26.6・倍率1.45で全頁描画した。主担当が全頁を確認し、別担当が1〜5頁の幾何説明、6〜8頁の寸法・出典・確認範囲を検版した。

検版中に支点座標の途中改行、水平断面の見出し配置、微小隙間拡大図の前方表示を修正。断面の凡例を白地へ分離し、胴の下部省略・外側断面に胴がない旨、現行支点の断面への投影表示も明記した。変更した1・4・5頁は再目視し、未変更2・3・6〜8頁は検版済み頁との描画ハッシュ一致を確認した。

[全頁描画](data/pdf-render-proof.json)、[1〜5頁の検版・修正後の確認](data/pdf-review-geometry.json)、[6〜8頁の検版と不変性](data/pdf-review-docs.json)、[頁と図版の対応](data/page-manifest.json)。最終版に欠図・文字の切れ・文字化け・未解決の配置不備は認めなかった。

## 5. 配布物

| 配布物 | 内容 | bytes | SHA-256 |
|---|---|---:|---|
| `review.pdf` | 日本語注釈付きA3横8頁 | 5,525,568 | `335ba919c96e030438a83d5e3278be1e48ec77dd738243372cbca4d084f288e5` |
| `editable-models.zip` | 編集原本2点・寸法表・入力条件・検証記録 | 21,547 | `73656a290f86682a0ace79987d586eda1a407577a16eacfc11d3e5aa8cf83a3c` |

編集原本2点は `editable-models.zip` にも収録。ZIPを開き直し、個別配布の原本とのバイト一致を照合済み。[配布物の値](data/package-verification.json)、[全保存物の一覧](data/artifact-manifest.json)。一覧自身・本記録・再取得記録は循環参照を避けて一覧の対象外とする。

ルートREADME、進捗表、設計01正本、01-01索引を同じ刊行コミットで更新済み。[26設計・5実装の影響確認](phase-impact.md)。外観採用・01-02・MOD実装・動作・服の接触は未実施。

## 6. 固定保存点からの再取得

2026-12-12 JST、比較ブランチ `work/bust-connection-v03` の刊行保存点 **`1b0db2d969cd9681eb106b3f54dd786d29abe6f2`** から再取得を完了した。親は継承元v02の `ebe8e344d66fbc4ab3d2b01587f68d6b03373110`。GitHubの刊行ツリー `7e4b53ef92e8ca260955a7bca18563f394cfba15` は、検版済みローカルのツリーと一致する。`main` への統合は行っていない。

作業コピーの再利用をせず、固定コミットのHTTPS URLから別の取得先へ57ファイル・合計18,559,934 bytesを取り直した。成果物一覧の51ファイル、一覧自身、刊行記録、4つの入口文書の全てでサイズとSHA-256が一致した。[機械可読の再取得記録](data/retrieval-audit.json)。

- PDF：5,525,568 bytes、SHA-256 `335ba919c96e030438a83d5e3278be1e48ec77dd738243372cbca4d084f288e5`。再取得PDFの全8頁を描画し、検版済みの8枚のPNGと全てハッシュ一致。
- 編集原本：2点をJSONとして開き直し、各29箱を確認。個別配布とZIP内の原本はバイト一致。
- 図版・寸法表・独立検証・再現手順：固定保存点から取得した全対象ファイルが検版時のハッシュと一致。

固定リンク：

- [比較資料の索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1b0db2d969cd9681eb106b3f54dd786d29abe6f2/docs/experience-design/design-person/01-01/bust-cube-study/v03/README.md)
- [8頁の比較PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1b0db2d969cd9681eb106b3f54dd786d29abe6f2/docs/experience-design/design-person/01-01/bust-cube-study/v03/review.pdf)
- [編集原本ZIP](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1b0db2d969cd9681eb106b3f54dd786d29abe6f2/docs/experience-design/design-person/01-01/bust-cube-study/v03/editable-models.zip)
- [個別の編集原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/tree/1b0db2d969cd9681eb106b3f54dd786d29abe6f2/docs/experience-design/design-person/01-01/bust-cube-study/v03/models)

この節と再取得記録のみを刊行後の追記とし、PDF・原本・図版を再生成していない。最初に見る順番は1頁→3頁→4・5頁。7頁に外観上の未解決点と描画・実装の確認範囲を記した。
