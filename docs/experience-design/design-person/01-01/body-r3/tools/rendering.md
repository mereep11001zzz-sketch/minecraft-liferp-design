# BODY-R3｜差分原本・図・PDFの再現

版：P01-01-BODY-R3。BODY-R2固定保存点 `bcd6fd3b6f571a9861508a8c9052da143069b232` を入力にする。

1. `data/cases.json` が示す原本を開く。72体格のうち変更なし40ケースはR1/R2を直接参照する。
2. 規則を再現する場合だけ `build_revision.py` を使う。保存済み原本を読み、32ケースへ一度だけ差分を適用する。BODY-R1/R2の一括生成ツールは呼ばない。
3. `posture_rules.py` で同じ体格から36静止姿勢を出力する。箱の局所辺長と顔の水平方向を検査する。
4. `verify_revision.py` で保存した全216身体原本、36姿勢、原本の保持、UV、寸法台帳を独立して再検査する。
5. `prepare_renders.py` で全ての掲載箇所を現行原本へ結ぶ。R1の `render_models.py` は変更せず、`--resume` でモデル・設定・画像のハッシュが一致する図を再利用する。
6. 通常図の後に `prepare_renders.py --sections <描画先>` を実行して実断面を統合する。
7. `build_review.py --renders <描画先>` で全ページを組版する。数値検査PASSと入力画像・原本のハッシュ一致を要求する。`--draft` は途中組版用。
8. 最終PDFの全ページを描画して目視する。原本の見た目、文字切れ、欠け、旧図の混入、目線と支持脚、ページと寸法を確認する。目視記録はそのPDFのSHA-256へ対応させる。

```bash
python docs/experience-design/design-person/01-01/body-r3/tools/prepare_renders.py
blender -b --python docs/experience-design/design-person/01-01/body-r1/tools/render_models.py -- --input docs/experience-design/design-person/01-01/body-r3/data/render-jobs.json --output /tmp/body-r3-renders --samples 32 --threads 8 --resume
python docs/experience-design/design-person/01-01/body-r3/tools/prepare_renders.py --sections /tmp/body-r3-renders
python docs/experience-design/design-person/01-01/body-r3/tools/build_review.py --renders /tmp/body-r3-renders
```

近景は同じ平行投影・縮尺、4m比較は固定画角の全フレームを使う。箱の形・回転・UVは保存モデルから直接読む。描画時の造形補正、追加箱、丸めは行わない。

姿勢の目線・床・支持脚は図の注記であり、人体モデルの追加部品ではない。正面では視線が紙面手前を向く出紙面記号、真横では水平の前向き矢印を使う。実断面は同じX=1.0uを通る辺の交点から作る。

PDFの各図は `proof/pdf-figure-manifest.json`、描画した原本は `proof/pdf-render-manifest.json`、ページは `page-map.json` で照合する。古い図を現行として再利用せず、旧R2小さめと膝幅補正前の履歴は比較欄で明示する。


## 保存後の固定版を開き直す

別ディレクトリへ、保存した40桁コミットのR3一式と台帳が参照するR1/R2原本、v16/v17の標準4原本を取得する。`verify_retrieved.py --retrieved-repo <別取得先> --commit <40桁SHA> --output <再取得記録JSON> --page-images <再描画先>` で、PDFのバイト列と全76頁の画素、216身体原本・36姿勢・4UV診断・4標準原本、寸法表と索引を検版済みの版と照合する。この手順はPDFの再組版やモデルの再生成を行わない。
