# v15の再生成と検査

順番は、v14原本から差分生成 → 独立数値検査 → 原本から比較描画 → 図版合成 → PDF → 全頁の目視検版。旧v14以下のファイルは入力・比較履歴として保持する。

## 環境

- Python 3、Pillow、NumPy、PyMuPDF、fonttools。
- Blender。実行版・描画条件は生成される `render-manifest.json` に記録。
- Noto Sans CJK Regular / Bold、DejaVu Sans。各スクリプトのフォントパスを必要に応じて変更する。

## 実行順

以下はv15フォルダを作業ディレクトリとした例。今回の原本・検版済みPDFを保持するには、作業コピーで実行する。

```bash
python3 tools/build_models.py
python3 tools/verify_models.py
blender -b --python tools/render_comparison.py -- --output /tmp/liferp-v15-render --samples 12
python3 tools/compose_figures.py --render-dir /tmp/liferp-v15-render
python3 tools/build_review.py --proof-dir /tmp/liferp-v15-proof
```

`build_models.py` はv14の男女×2姿勢の無地原本を直接読み、指定の6箱へだけ寸法変更を適用する。既存UVの整数端点と48×96の配置は保持。全336面台帳と変更36面の実寸・画素密度を更新し、無地・チェック・1px線のPNGと12原本を書き出す。指・頭・脚・腕の寸法を再計算しない。

`verify_models.py` は保存されたモデルを読み直し、生成器の結果説明とは独立に比較する。許可した変更以外の形状保持、前腕と掌の接続、指の接続、女性胸立方体と胸郭・上腕の接続、整数UV・画像内・非重複・最小1px余白、空の顔8×8を検査する。結果は `proof/numeric-audit.json`。

描画では保存された箱、支点、回転、UVとPNGを使う。比較前のv14は同じ無地・診断テクスチャで表示し、形状は変えない。各前後組は同じカメラ・縮尺・照明を使用し、画像へ後から模様や形を描き足さない。原本・画像・カメラの対応は `render-manifest.json` で確認する。

PDF全頁のPNGを実際に開き、図抜け・文字切れ・前後表示・寸法・頁案内を確認する。再生成後は図版やPDFのハッシュが変わり得るため、以前の検版記録を流用しない。GitHubへ保存した後の固定コミット再取得は、生成・数値検査・目視検版と区別して[刊行監査](../publication-audit.md)へ記録する。
