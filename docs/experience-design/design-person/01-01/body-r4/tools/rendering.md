# BODY-R4｜原本・図・PDFの再現

版：P01-01-BODY-R4。開始点は `3243e748b5841a7398bc098b8dfbe4aeea86a3f8`。通常のレビューでは保存原本とPDFを開くだけでよい。モデル生成処理を繰り返さない。

## 原本

`data/cases.json` の72体格は3更新・69継承。`data/comparison-cases.json` の56比較は3継承・53追加。各ケースの実パスとSHA-256で原本を特定する。

1ケースだけ出す場合は `create_case.py`。明示したケースIDはバイト一致でコピーし、未保存の入力だけをその1ケースとして生成・検査する。

初回刊行時の更新処理は `build_additional.py` に保存する。既存R1/R2/R3の一括生成は呼ばない。肩の目視修正は `refresh_selected.py` で該当21比較ケース×3原本だけを更新し、他の原本を再生成しなかった。旧アトラスを使う未変更のR4原本も保持する。

## 独立検査

```bash
python docs/experience-design/design-person/01-01/body-r4/tools/verify_additional.py
python docs/experience-design/design-person/01-01/body-r4/tools/verify_controls.py
python docs/experience-design/design-person/01-01/body-r4/tools/verify_bust_probes.py
```

保存36姿勢は読み込みのみ。再確認は `posture_rechecks.py --case-ids ...` に明示した変更体格だけを扱う。部分修正後は `--merge-existing` で影響しない再確認済み原本を保持する。3件の不許容は診断専用原本として残し、数値PASSへ書き換えない。

## 図の描画

```bash
python docs/experience-design/design-person/01-01/body-r4/tools/prepare_renders.py
blender -b --python docs/experience-design/design-person/01-01/body-r1/tools/render_models.py -- --input docs/experience-design/design-person/01-01/body-r4/data/render-jobs.json --output /tmp/liferp-body-r4-renders --samples 32 --threads 8 --resume
python docs/experience-design/design-person/01-01/body-r4/tools/prepare_renders.py --sections /tmp/liferp-body-r4-renders
python docs/experience-design/design-person/01-01/body-r4/tools/build_review.py --renders /tmp/liferp-body-r4-renders
```

既存画像はモデル・描画設定・画像のハッシュが一致する場合だけ再利用する。全身を個別に拡大縮小せず、同じ縮尺・床線・照明を使う。下腹の拡大欄は同じ原本の腕を非表示にした診断表示で、体の形は変えない。座面は同条件の測定補助表示であり、素体の箱に追加しない。

胸の断面はX=1u。保存された回転箱の辺の交点から描き、模式的な形へ置き換えない。モデルの丸め・形状補正・追加部品を描画側で行わない。

## PDFと目視

通常ビルドは原本検査のPASSを要求する。姿勢再確認は、想定外の失敗が0で、不許容の組み合わせを明示した `PASS_WITH_DOCUMENTED_REJECTIONS` を受け付ける。各不許容原本の状態は `FAIL`／`allowed:false` のまま。

PDFの全頁をPNGへ描画し、文字・図・寸法表・ページ対応・原本と見た目を目視する。`--draft` の途中組版を完成版として扱わない。CJK文字は埋め込みフォントとグリフIDを保持し、実際の描画で確認する。

図版と原本の対応は `proof/pdf-figure-manifest.json` と `proof/pdf-render-manifest.json`。全頁目視の記録は最終PDFのSHA-256に結び付け、[刊行記録](../publication-audit.md)へ記す。

## GitHub保存後

固定40桁コミットから、PDF・全現行原本参照・追加比較原本・保存36姿勢・新しい36確認原本・標準4原本を別ディレクトリへ取得する。原本をJSONとして開き直し、SHA-256とGit blob SHAを照合する。PDFは全頁描画し、検版時の展開画素ハッシュと一致を確認する。再取得時にモデルやPDFを再生成しない。結果と固定リンクは刊行記録第6節へ保存する。
