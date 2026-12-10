# v12｜直接の修正元と差分の継承

**直接の修正元は直前のレビュー版v11の編集原本4点。** 作業開始時にGitHub `main` の先頭を `a975d880d90d763bf01179d1d96b00afae0843ad` と確認した。v11資料保存点は `1dde281166e7c8d19a17de320b2a771f898b412f`。後続 `a975d88` は再取得記録と入口文書の更新であり、4原本は両コミットで同じバイト列である。

今回引き継いだ作業環境のv11原本4点を、上記2コミットの原本と照合した。系譜は **v08 B → v09 → v10 → v11 → v12**。v08 Bやv10へ戻って作り直さない。比較の「前」は直接修正した同じv11原本である。

## 1. 修正前原本の固定リンクとSHA-256

| モデル・姿勢 | 固定コミットの原本 | SHA-256 |
|---|---|---|
| B-M2 / open | [開き手](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/a975d880d90d763bf01179d1d96b00afae0843ad/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/models/LifeRP_B-M2_open_v11.bbmodel) | `e8912eb5aab294cce486aa3ec29d233850338d2c280f346587de33ae080d096b` |
| B-M2 / relaxed_down | [腕下ろし](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/a975d880d90d763bf01179d1d96b00afae0843ad/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/models/LifeRP_B-M2_relaxed_down_v11.bbmodel) | `873dd2c89f0cf142e306bf17f933e46b08e5d9ee5d68ecc3852fb206efe9eaef` |
| B-F2 / open | [開き手](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/a975d880d90d763bf01179d1d96b00afae0843ad/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/models/LifeRP_B-F2_open_v11.bbmodel) | `60f7f4392a3cc7d87e79f60a96aa135d76e5599c41580da79795581170732274` |
| B-F2 / relaxed_down | [腕下ろし](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/a975d880d90d763bf01179d1d96b00afae0843ad/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/models/LifeRP_B-F2_relaxed_down_v11.bbmodel) | `bdfb64c8fb0fdd5e251fddf9660133eecd089fa39dbf7ee538523630797f1a2d` |

[修正前v11比較PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/a975d880d90d763bf01179d1d96b00afae0843ad/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/review.pdf) ／ [修正前v11設計書](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/a975d880d90d763bf01179d1d96b00afae0843ad/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/design.md)。全身は `relaxed_down`、開き手の拡大は `open` の同姿勢同士で比較する。

## 2. 反映済みの変更と今回の差分

| 項目 | v11にある内容 | v12で行うこと |
|---|---|---|
| 肩位置 | 男性Y22.2u・女性Y21.3u。胸郭上端側 | 保持。肩を二重に上げない |
| 腰だけの縮小 | 男性5.5×1.5×2.4u・女性5.3×1.5×2.2u | 幅・高さ・奥行きを保持し、箱全体をY+1.0u |
| 太ももと腰の段差 | X外側・Z前後それぞれ片側0.2u | 太さと段差を保持。太もも上端だけY+1.0u |
| 胴 | 男性高さ4.2u・女性4.0u | 下端から1.0u短縮。幅と奥行きを広げ腰との差を出す |
| 膝・すね・足・全高 | 男性膝Y7.492u・女性7.132u | 全要素・境界を保持。脚48：52を再適用しない |
| 腕 | 関節間48：52、上腕箱には肩側0.3uの重なり | 肩と手首を保持して上腕を+0.17／+0.16u、関節間50：50へ |
| 腕の太さ | 上腕の細化、男性の前腕太化、男女別断面 | 反映済みの断面を保持 |
| 開き手と自然手 | 短い掌・長い指・太化済み断面、5指と親指支点 | 掌と指の全データを同姿勢のv11から保持 |
| 女性胸 | 左右各2.1u立方体、胸郭幅6.4u | 旧小型化指示を取り消し、各3.2u立方体へ。取り付けと下向き回転で調整 |
| 女性のくびれ | 胴幅5.0u | 胴幅5.7uへ広げ、腰との境目を過度の細さで作らない |

v11当時の「太ももを全要素固定」「腰のY位置固定」「腕脚48：52保持」「女性胸2.1u保持」は今回の統合指示で差し替えられた条件である。過去の記録は履歴として残し、v12へ誤って適用しない。

## 3. 保存先と確認範囲

[最新の統合指示](request.md) ／ [設計書・4編集原本](design.md) ／ [差分とハッシュ](metrics.json) ／ [刊行監査](publication-audit.md)。前後比較の画像・PDFは同じ原本の箱を用いて生成する。v11以前の原本・図版・PDFは保持する。

男性27箱・女性29箱、1ブロック＝1m・16u＝1mを継承。静止比較と編集用原本の作成であり、採用・可動リグ・アニメーション・MOD実装の完了は含めない。

## 4. 中断成果の回収

今回の開始時にもGitHub `main` は `a975d88` で、後続の公開版はなかった。前チャットのローカルコミット `46e65dc7504b63ad480f997cc088972714145edc` からv12の4原本・12図版・15頁比較と組版元を回収した。最新レビューと再照合し、追加で適用する未反映の形状差分はなかった。原本・図版は同じバイト列で回収保存点 `04c1941b0ea941dd10a846f9d25c812d989ef3e6` に保全した。

公開PDFは同環境に残る既存の190dpi版、SHA-256 `12ae2fa6c42533bbd8de9a0a19f944b7c9a113d414c1f88fb865a9128756da44`。300dpi版は接続の転送上限を超えるため公開対象から外し、PDF本文・実測値の一致と190dpi版全頁の目視を確認した。独立PNG図版と編集原本の解像度・内容は変えていない。[回収記録](recovery-checkpoint.md) ／ [出版版の全頁検版](proof/pdf-visual-review.json)。

資料保存点 `4fa7ea31603091c4e786e7177939044060142dce` の全47ファイルを独立HTTPS取得し、保存前のハッシュと一致。PDF15頁の再描画、4原本と12図版の読込も確認済み。[固定版の再取得記録](proof/fixed-commit-reopen.json)。
