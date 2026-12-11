# BUST-PIVOT v02｜編集と再現

通常の閲覧・編集には保存済みのPDF・図版・bbmodelを使う。下記は再現が必要な場合の手順であり、保存済み原本の一括再生成を要求するものではない。作業場所はリポジトリのルート。

## 原本を読む

`models/` の27原本は全身29箱で、胸以外の27要素と埋め込みテクスチャ・outlinerを元の胸郭ケースから保持している。Blockbenchの汎用モデルとして開くためのJSONであり、MOD用の書き出しではない。今回の確認は保存JSONの読み取り・座標検証・Blender描画まで。Blockbench GUIへの手動読み込み確認は含まない。

独立検証は生成処理をimportせず、保存した原本を読む。

```bash
python docs/experience-design/design-person/01-01/bust-cube-study/v02/tools/verify_models.py
```

出力先は `data/independent-verification.json` と `data/numeric-boundaries.json`。固定元コミットが取得されているGit作業コピーで実行する。意図した幾何失敗4件は、正しく記録された診断例としてファイル監査を通る。幾何合格23件と混同しない。

`build_models.py --phase pivot` は支点を移す1体、`--phase diagnostics` は `data/case-plan.json` の26体を作る。`--ids` にケースIDを渡すと指定ケースだけ更新できる。寸法の採用判断を自動で行う処理はない。

## 図を再現する場合

今回の実行環境は Blender 4.3.2 / Cycles CPU、32 samples、seed 0、denoiseなし。カメラは8uの平行投影、中心 `(0,19.2,-0.3)`、同一照明。胸郭まわりの図では頭・腕・脚を表示対象から外すが、bbmodelの要素は削除しない。腹部下端が画角外になるのは意図した胸郭の抜粋である。

以下の3つのジョブを別の作業用ディレクトリへ描画する。最初のジョブはv01に保存されたR5と小さめの6画像を再現するためのもの。今回の刊行時には既存画像を照合して再利用した。

```bash
blender -b --python docs/experience-design/design-person/01-01/body-r5/tools/render_models.py -- --input docs/experience-design/design-person/01-01/bust-cube-study/v01/data/render-jobs.json --output /tmp/liferp-bust-v01-views --samples 32 --threads 8
blender -b --python docs/experience-design/design-person/01-01/body-r5/tools/render_models.py -- --input docs/experience-design/design-person/01-01/bust-cube-study/v02/data/checkpoint-render-jobs.json --output /tmp/liferp-bust-pivot-under --samples 32 --threads 8
blender -b --python docs/experience-design/design-person/01-01/body-r5/tools/render_models.py -- --input docs/experience-design/design-person/01-01/bust-cube-study/v02/data/render-jobs.json --output /tmp/liferp-bust-diagnostics --samples 32 --threads 8
```

描画記録の各 `models[].views[]` が実際の画角・解像度を示す。継承したR5描画ツールが持つ未使用の全身カメラ既定値は、刊行用の記録では `unused_renderer_defaults` に分けた。

保存済みの `figures/checkpoint-R5-vs-pivot.png` と形態ラフ4枚を保持したまま、比較PDFを組む。

```bash
python docs/experience-design/design-person/01-01/bust-cube-study/v02/tools/compose_review.py --renders /tmp/liferp-bust-diagnostics --old /tmp/liferp-bust-v01-views --checkpoint /tmp/liferp-bust-pivot-under
```

Python依存は Pillow、NumPy、ReportLab。PDFはA3横24頁、頁画像は3200px幅、PDF内は2560px幅・JPEG quality 90・4:4:4。元の座標を丸める、面を削る、スムージングする工程はない。比較ラフは `draw_taxonomy.py`、原本からの実断面は `visuals.py`。ラフは寸法の実測資料でも、立方体の完成予想図でもない。

先行保存の比較図を完全に同じ図版として扱う場合は、コミット `51ca209cc41a3e8e7947d1c5123f1b5d3001b3d9` の画像とマニフェストを使う。現在の `visuals.py` はyaw時の読み違いを防ぐため、断面上の印を「断面内最前」と明記する更新を含む。

## 刊行の照合

PDFのバイト列・24頁・描画ハッシュは `data/pdf-proof.json`、配布物のハッシュは `data/artifact-manifest.json`。図の内容と採否は目視記録も併用する。別のBlender版やCPUでピクセルが変わる場合に、画像ハッシュだけを形状の不一致へ読み替えない。原本のハッシュ、頂点、カメラ条件を順に照合する。
