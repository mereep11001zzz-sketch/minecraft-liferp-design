# BUST-CONNECTION v03｜原本と比較の再現

通常のレビューには保存した原本・図・PDFを使う。以下は再現が必要な場合の手順で、作業場所はリポジトリのルート。原本の生成、独立検証、描画、PDF検版、外観採用を別の工程として扱う。

## 保存原本を検証する

```bash
python3 docs/experience-design/design-person/01-01/bust-cube-study/v03/tools/verify_pair.py
```

PythonとNumPyを使用する。起点のコミット `ebe8e344d66fbc4ab3d2b01587f68d6b03373110` を取得済みのGit作業コピーで実行する。生成処理 `build_pair.py` と設計入力の測定値をimportせず、2つの保存JSONから頂点・断面・間隔を再計算する。出力は `data/independent-verification.json` と `data/parameters.csv`。

現行の下端の微小な隙間は `REFERENCE_FAIL`、候補の接続条件は `PASS` と区別する。検証全体の `PASS` は、現行の不成立を消したり、外観の採用を行ったりする意味ではない。目視記録は数値処理が自動生成せず、既存の記録があれば保持する。

## 原本を再生成する必要がある場合

```bash
python3 docs/experience-design/design-person/01-01/bust-cube-study/v03/tools/build_pair.py
```

v02の保存原本から現行コピーと候補を作り、`data/design-input.json` と `data/render-jobs.json` を出力する。変更するのは候補の `breast_R` と `breast_L` のみ。元のv02、標準、R5のファイルは書き換えない。再生成後は保存済みのハッシュと比較し、意図していない差があれば検版済み成果物を置き換えない。

## 同じ条件で描画する

記録された実行環境はBlender 4.3.2、Cycles CPU、32 samples、seed 0、denoiseなし、8 threads。例では保存図を上書きせず一時ディレクトリへ出力する。

```bash
blender -b --python docs/experience-design/design-person/01-01/bust-cube-study/v03/tools/render_pair.py -- --input docs/experience-design/design-person/01-01/bust-cube-study/v03/data/render-jobs.json --output /tmp/liferp-bust-connection-v03-render --samples 32 --threads 8
```

`render_pair.py` は既存R5の描画処理を参照し、保存JSONから形を読む。胸郭周辺4方向は縦10.8u、中心(0,18.2,-0.1)u、1000×1000pxの平行投影。同じ方向の現行・候補には同じカメラ・照明を使う。全身2方向は縦30u、700×1100px。実際の条件と画像・原本のSHA-256は `renders/render-manifest.json` に残す。

胸郭周辺では首・胸郭・胴・腰・左右胸を表示し、全身画像では29要素を使う。表示から外した頭・四肢を原本から削除しない。

### 重複面の処理

胸郭と候補の側面には同一平面上の重複がある。両体とも首・胸郭・胴・腰・左右胸の6立体へ `Boolean UNION / EXACT` を適用し、一時的な和集合の外面で描く。重複面による黒い自己遮蔽模様を防ぐための描画処理。入力の外接範囲を保つことを記録し、保存 `.bbmodel` は変更しない。

穴埋めの追加部品、ベベル、平滑化、リメッシュは使用しない。この処理でBlockbenchやMOD側の重複面問題が解決したことにはならない。原本の同一平面の重複面と、GUI・実行時描画の未検証は資料にも残す。

## PDFと刊行の確認

比較PDFはA3横8頁。[組版原本](compose_review.py)は保存原本・`renders/` の同条件描画を読み、実頂点から求めた断面と日本語注釈を組み合わせる。Python依存はNumPy、SciPy、Pillow、ReportLab。フォントはシステムのNotoSansCJK Regular/Boldを参照する。

```bash
python3 docs/experience-design/design-person/01-01/bust-cube-study/v03/tools/compose_review.py
```

この処理はv03内の `review.pdf`、`figures/`、`data/page-manifest.json`、`data/section-records.json`、`data/layout-records.json` を書き出す。再現の試行は別の作業コピーで行い、検版済み成果物を未確認の出力で置き換えない。全頁の目視、配布物ハッシュ、固定保存点からの再取得は[刊行記録](../publication-audit.md)に記す。PDF検版結果は同記録を参照し、数値検証だけで検版完了にしない。

保存JSONの読込確認はBlockbench GUIの手動インポート・編集確認ではない。異なるBlender版や環境で画像ハッシュが変わる場合は、原本ハッシュ・カメラ・照明・形状を順に確認する。採用判断をスクリプトで自動実行しない。
