# B-base v08｜刊行と確認範囲

2026-12-11 JST。B-M2・B-F2の採用前ラフv08。直接の修正元は固定コミット `1aade4550ca83f81d56c8ecdaf8acc9f3c0bff47` のv07。Aは手だけ、BはAと同じ手に膝+0.5uの試案を加える。提出物は8編集原本・9比較図版・A3縦11頁PDF。

## 確認状態

| 確認対象 | 状態 | 確認範囲 |
|---|---|---|
| 編集原本8点 | 独立検査1,256項目合格・失敗0 | 男性27箱／女性29箱。Aの変更は手12箱、Bは同じ手と脚4箱。掌と手首の接合四隅一致、全指の根元接触・非交差、指順・左右鏡像、等長4指、A/Bの手一致、膝+0.5u・脚3箱と固定箇所を確認。[数値監査](numeric-audit.json) |
| 手首先端までの長さ | 保存原本の測定・独立検査済み | T開き手の手首中心→最遠の指先面中心は男性3.494177→3.492391u、女性3.282835→3.269783u。自然手の差は男性-0.015299u、女性-0.023163u。軸投影と定義を[測定値](metrics.json)・[数値監査](numeric-audit.json)・[設計書](design.md)へ記録 |
| モデル由来の比較図9枚 | 作成・目視検版済み | v07／A／Bの同じ腕下ろし全身、膝、Tポーズの手、自然手。正面・斜め前・共通倍率と床線。[描画台帳](render-manifest.json)は56視点を記録。[合成記録](proof/figure-composition.json) |
| PDF | 全11頁を個別目視済み | A3縦11頁。自然手の注記訂正後、8・9頁も再確認。図抜け・文字切れ・図と文字の衝突・性別左右のラベル誤りは認めなかった。[PDF生成記録](proof/pdf-generation.json)・[最終目視記録](proof/pdf-visual-review.json) |
| v07以前の保持 | 保存前・GitHub固定版で照合済み | 基準版の既存510ファイル中、入口5文書だけを変更し、他505ファイルを保持。v07全38ファイルも一致。[保持監査](preservation-audit.json)・[固定版のツリー照合](proof/fixed-commit-reopen.json) |
| GitHub固定コミットから再取得 | `51076f1` の41ファイルを確認済み | 固定raw URLから新規取得し、全バイトとGit blob SHAが一致。8原本のJSON解析とPDF11頁の再描画に成功。[再取得記録](proof/fixed-commit-reopen.json) |
| Blockbench実開き | 未確認 | JSON解析・描画・GitHub取得とは別の確認 |
| 採用・リグ・アニメーション・MOD実装 | 未確定／未実施 | 今回は静止した採用前ラフの比較 |

独立検査は保存JSONを読み、生成器・測定値ファイル・旧版の検査モジュールを取り込まず、頂点変換・箱の交差・根元の面接触を計算した。自然手の親指31°も実原本で非交差を確認済み。手首先端の差1%以内は内部確認目安で、ユーザーの採用条件ではない。図版とPDFの目視検版、固定版の再取得は完了した。造形の採用、Blockbench実開き、リグ・アニメーション・MOD実装は別の状態として扱う。

## 凍結した提出物

編集原本8点・比較図版9枚・A3縦11頁PDF。最終PDFは[review.pdf](review.pdf)、**9,463,905 bytes**、SHA-256 **`72ac672507d054615304168c7e471bf361b0f6a499f0a687fb8b04e6399a0901`**。生成記録と最終目視記録のPDFハッシュはこのファイルに一致する。自然手の指の分離は斜め前と合わせて判断し、正面での投影重なりや等長先端の反復感は採用レビューの留保として残す。

成果の固定コミットは **`51076f11d6cacfdebd928c0f8fbeff8d58a6840a`**（tree `be40bd46a122a0dbc4a4e0ffae121d89e96358f8`）。[固定版の版別索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/51076f11d6cacfdebd928c0f8fbeff8d58a6840a/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [固定版PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/51076f11d6cacfdebd928c0f8fbeff8d58a6840a/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/review.pdf)。この保存点の41ファイルを検証した記録を追記しており、成果保存点自体は変更していない。

## 見る順

まず全身の**2頁（男性）→3頁（女性）**。4・5頁は膝と脚、6・7頁は開き手の接合と5指、8・9頁は自然手、10頁は寸法と手首先端の測定、11頁は原本と確認範囲。全身は腕を下ろした同じ姿勢で判断し、Tポーズは手の構造確認に使う。

[設計書・再現手順](design.md) ／ [修正元](source-register.md) ／ [他設計の扱い](phase-impact.md) ／ [版別索引](../README.md)。
