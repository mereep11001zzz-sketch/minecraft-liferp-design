# BODY-R5｜保存原本・比較図・PDFの再現

版：**P01-01-BODY-R5**。保存版の通常のレビューや再開では、PDFと編集原本を開き、刊行記録とハッシュを確認すればよい。原本・図・PDFの再生成を再開の必須手順にはしない。

## 1. 入力の確定

原本の入口は [現行72体格](../data/cases.json)、[バスト17比較](../data/bust-cases.json)、[骨格6例](../data/skeleton-cases.json)、[影響する6姿勢](../data/posture-rechecks.json)。実パスとSHA-256で原本を特定する。保存版を再現するために、元の72体格や保存済み姿勢を一括生成しない。

保存例の1ケースを別の場所へ取り出す場合は `create_case.py --case-id ... --output ...`。原本をバイト一致でコピーする。未保存入力だけを出力する場合は[入力の契約](../composition-design.md)に従い、そのケースを数値検査と目視へ回す。

## 2. cubeとmeshを原本のまま描く

[render_models.py](render_models.py)は `.bbmodel` の要素形式を区別して読む。

- `cube`：`from / to / origin / rotation` から回転後の8頂点を求め、面別UVを使う。
- `mesh`：`vertices / origin / rotation` と、各 `MeshFace` の頂点順・頂点別UVを使う。箱へ置き換えない。

頂点の描き足し、隙間を隠す部品、輪郭の丸め、スムージングは行わない。保存された無地のPNGと整数UVを読み、共通のカメラ・照明で描画する。詳細図で腕などを非表示にする場合は表示対象だけを限定し、原本は変更しない。足元の床線や座面は測定補助表示で、身体の要素に含めない。

比較する案は同じ尺度とカメラを使い、個別の身体に合わせた拡大縮小をしない。最前方の辺の強調線は、原本の該当頂点を同じカメラへ投影して描く。

## 3. 保存原本から図を再作成する場合

以下はリポジトリのルートから実行する。`/tmp/liferp-r5-renders` は再生成可能な描画キャッシュで、刊行原本の保存先ではない。既存のキャッシュがあれば `--resume` で、原本と描画条件が一致する画像を再利用する。

```bash
python docs/experience-design/design-person/01-01/body-r5/tools/prepare_renders.py --output /tmp/liferp-r5-renders
blender -b --python docs/experience-design/design-person/01-01/body-r5/tools/render_models.py -- --input docs/experience-design/design-person/01-01/body-r5/data/render-jobs.json --output /tmp/liferp-r5-renders --samples 32 --threads 8 --resume
python docs/experience-design/design-person/01-01/body-r5/tools/prepare_renders.py --output /tmp/liferp-r5-renders --sections
```

`prepare_renders.py` は、今回変更した原本、修正前のR4小さめ、保存標準・大きめ、骨格例、影響する姿勢を描画対象にする。`--old-renders /path/to/r4-renders` を指定した場合だけ、R4の元画像を原本・画像ハッシュ一致で確認して再利用する。旧キャッシュがなければ、必要な保存参照原本を描画する。

`render-jobs.json` は全対象、`new-render-jobs.json` は小さめ・姿勢・保存参照の選択更新用。骨格の対象は `skeleton-render-jobs.json` にもある。通常の完全再描画では上の全対象ジョブを使い、選択更新用のジョブだけで全図が揃ったと判定しない。

## 4. 実断面を作る

`--sections` は描画済みの原本ハッシュと一致を確認した上で、保存された箱・メッシュの面境界と `X=1u` の交点を求める。図のYZ範囲は同じ胸郭条件内で揃え、胸郭前面・背面と付け根の関係を示す。模式的な三角形を実断面の代用にはしない。

結果は `section-records.json` と描画キャッシュの `render-manifest.json` に記録する。左右外側と下側の接合は独立した全頂点検査でも確認し、1断面だけで全周の接合を保証しない。

## 5. PDFを再組版する場合

まず保存原本の独立監査を行い、記録された不許容以外の失敗がないことを確認する。モデルを生成するスクリプトの実行は、PDFの組版に必要ない。

```bash
python docs/experience-design/design-person/01-01/body-r5/tools/verify_revision.py
python docs/experience-design/design-person/01-01/body-r5/tools/build_review.py --renders /tmp/liferp-r5-renders
```

`build_review.py` は保存BODY-R4の照合済み119頁PDFを読み、変更した頁を新しい比較図へ差し替える。未変更の比較頁は保存版から引き継ぎ、現行版と保存参照の表示を揃える。原本や頂点の形は組版中に変更しない。

通常の組版は `revision-geometry-audit.json` と `skeleton-audit.json` の成立状態を要求する。`PASS_WITH_DOCUMENTED_REJECTIONS` では個別の不許容状態を図と台帳へ明示する。`--draft` は途中確認用で、完成版の検査を省くためには使わない。

描画サンプル数やフォント・描画器の版を変えて再組版したPDFが、刊行済みPDFとバイト一致するとは限らない。刊行版そのものが必要な場合は固定コミットから取得する。図やPDFを改めて作った場合は、その新しいファイルを全頁画像化し、文字・図・原本対応を再度目視する。

## 6. 刊行時と保存後の確認

掲載する全図の元原本・元画像のハッシュを照合する。各図に「状態／変えたもの／揃えたもの／見るところ」を添え、図抜け、文字切れ、重なり、版の混在、正面・真横・斜め・断面の一致を全頁の実画像で確認する。文字抽出や画像化の成功を目視検版の代わりにしない。

GitHub保存後は、固定40桁コミットからPDF・現行原本・追加比較・保存姿勢参照・標準原本を別の取得先へ取り直す。原本をJSONとして開き直し、SHA-256とGit blobを照合する。PDFは全119頁を同じ条件で描画し、目視検版済みの画像とPNG・復号後の画素ハッシュを比較する。この工程でモデルやPDFを再生成しない。

実際の検査結果、最終PDFのハッシュ、保存コミット、固定リンクは[刊行記録](../publication-audit.md)を参照する。正式採用と後工程の開始は、刊行・保存の完了とは別に扱う。

## 6. 刊行PDFの可逆圧縮

今回の保存版は、組版後に `lossless_pdf.py --output /tmp/liferp-r5-storage.pdf` で保存サイズを減らした。JPEGの符号化バイトを変えず、FlateとPDFオブジェクト格納だけを圧縮する。全119頁のPNG・RGB画素・文字・文字位置が目視版と一致した場合だけ採用する。記録は [可逆圧縮監査](../proof/pdf-lossless-storage.json)。固定版の取得を、この再圧縮の実行で置き換えない。

## 中断したBODY-R5から骨格の実寸注記だけを補う

`refresh_skeleton_pages.py --renders <保存renderディレクトリ> --source <回収PDF> --output <出力PDF> --record <差し替え記録JSON>` は、全版ビルダーと同じ骨格頁関数を使い、17・18・26・27頁だけを書き換える。図は保存JPEGと図版台帳のSHA-256を照合して再利用し、他の115頁は入力PDFから保持する。モデル・比較図・テクスチャは書き換えない。出力後の目視と115頁の表示一致は `proof/recovery-caption-verification.json` を参照する。
