# v14の再生成と検査

作業順はモデル・画像生成 → 原本検査 → 比較描画 → 図版合成 → PDF → 全頁目視検版。形状の直接修正元は隣の `v13/models/`。生成器は箱寸法や関節を変更しない。

## 必要な環境

- Python 3、Pillow、PyMuPDF、fonttools。
- Blender 4.3系以降。今回の実行版は `render-manifest.json` に記録。
- Noto Sans CJK Regular / Bold、DejaVu Sans。書き出しスクリプト冒頭のフォントパスを必要に応じて変更。
- ネイティブレイヤー検査はNode 24以降と `@napi-rs/canvas`。

## 実行順

以下はv14フォルダを作業ディレクトリとした例。出力先の一時ディレクトリは任意に指定できる。

```bash
python3 tools/build_models_uv.py
python3 tools/verify_models_uv.py
blender -b --python tools/render_comparison.py -- --output /tmp/liferp-v14-render --samples 12
python3 tools/compose_figures.py --render-dir /tmp/liferp-v14-render
python3 tools/build_review.py --proof-dir /tmp/liferp-v14-proof
```

`review.pdf` 全24頁のPNGを実際に開いて、図版・文字・面対応・頁数を検版する。自動の範囲検査だけを目視検版の代わりにしない。再生成後は画像・モデル・PDFのハッシュが変わり得るため、旧検版記録を新しい版へ流用しない。

`render_comparison.py` は原本に内蔵されたPNGを、原本に保存した符号付きUVで最近傍サンプリングする。模様を後から3D画像へ描き足す処理はない。`plain` / `checker` / `painted` と2姿勢を描画し、`render-manifest.json` に元原本と各画像のSHAを記録する。

## Blockbench公式メソッドによるレイヤー確認

`proof/blockbench-compatibility.json` の `reference_sources` にある固定コミットの5ファイルを、ファイル名を保って任意の参照用ディレクトリへ取得する。検査器はGit blobの一致を必須条件としており、実行時に最新版へ置き換えない。

```bash
node tools/verify_blockbench_layers.cjs --reference /tmp/blockbench-a9603c8-reference
```

実行するのは公式のTextureLayerとTextureの読込・保存・合成処理。画像データとレイヤーの表示切替・1px編集まで確認する。UIに関係する環境だけを最小限補い、フルGUIやプロジェクト全体のcodecは実行しない。検証範囲と制約を出力JSONへ残す。
