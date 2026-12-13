# LifeRP 01-01｜素体と体格差・正式採用

**2026-12-13 18:45 JST、設計完了。** ディレクターが「その組み合わせで確定」を選択。対象は [高さ比較の固定版](adoption-height-review/README.md) と [前版の掌](adoption-final-candidates/figures/p01.png?raw=1)。正式採用はこの設計範囲に限る。

## 採用する原本

| 対象 | 採用 | 編集原本 |
|---|---|---|
| 成人標準・大きめ | B：胸郭の底から **0.268u下**、胴の上の前まで | [標準B](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/62be383fdfc07017b16e19d0041a5243f8c073ab/docs/experience-design/design-person/01-01/adoption-height-review/models/adult-standard-upper-torso.bbmodel) |
| Lean・大きめ | B：胸郭の底から **0.268u下** | [Lean B](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/62be383fdfc07017b16e19d0041a5243f8c073ab/docs/experience-design/design-person/01-01/adoption-height-review/models/adult-lean-upper-torso.bbmodel) |
| 薄い胸郭・大きめ | A：胸郭の底より **0.042u上** | [薄胸郭A](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/62be383fdfc07017b16e19d0041a5243f8c073ab/docs/experience-design/design-person/01-01/adoption-height-review/models/adult-thorax-low-chest-bottom.bbmodel) |
| 女性の掌 | 前腕の手首側と同じ幅・厚み。前腕の寸法、掌の長さ、5本指・親指の支点は維持 | [Tポーズ](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/62be383fdfc07017b16e19d0041a5243f8c073ab/docs/experience-design/design-person/01-01/adoption-final-candidates/models/hand-LifeRP_B-F2_open_plain_v17.bbmodel) ／ [腕下ろし](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/62be383fdfc07017b16e19d0041a5243f8c073ab/docs/experience-design/design-person/01-01/adoption-final-candidates/models/hand-LifeRP_B-F2_relaxed_down_plain_v17.bbmodel) |

高さだけを変更し、前への出幅は **1.580u**、上から見た開きは **8°**。Bで胸郭の底を越えるのは胴より前の輪郭だけ。正面に見える高さと、胴・脇・背中への突き抜けは区別する。この例外を他のサイズや年齢へ自動適用しない。薄い胸郭のBは成立未確認で採用外。

- 男性B-M2 v16・女性B-F2 v17・v09・承認済み小さめD134は基準／履歴原本として保持する。標準の脇の位置補正と旧薄胸大の姿勢修正は [採用までの差分記録](adoption-repair-01-01/README.md) に残し、同条件の大きめを作るときは今回指定した高さ原本を優先する。新たに候補を混ぜたり原本を上書きしたりしない。
- 低身長4条件は [個別の高さ・形状台帳](adoption-repair-01-01/age.json) の候補が対象。25・70・100歳は同じ出幅を保った別入力で、旧入力の合格ではない。開き固定で不成立の6入力と、有限探索で候補未発見の1入力は、元条件のまま採用しない。未列挙の連続入力を合格扱いしない。
- 静止姿勢・接地・外寸・目線・座高・手の接続・UVの引き継ぎは [22頁の全体レビュー](adoption-review-01-01/README.md)、[最終差分](adoption-final-candidates/README.md)、[高さ別の各6姿勢と検査値](adoption-height-review/height-review.json) を参照する。元の編集原本を正とし、丸めを含むBlockbench再保存ファイルで置き換えない。

## 検証と引き継ぎ

Blockbench 5.2.4 の「開く→別名保存→再読込」は、[旧309件](adoption-review-01-01/blockbench.md)、[修正58件](adoption-final-candidates/roundtrip.json)、[高さ比較35件](adoption-height-review/roundtrip.json) の各記録で確認済み。35件には比較用の非採用案も含む。表示・UV・画像の再読込結果と、外観の採否は別判定。既存PDFの「採否待ち」は各版の作成時点であり、現在の判断は本記録を優先する。

[高さ比較PDF・2頁](adoption-height-review/review.pdf) ／ [掌と大きめの差分PDF・4頁](adoption-final-candidates/review.pdf) ／ [全体のレビューPDF・22頁](adoption-review-01-01/review.pdf)

**次は01-02「関節と身体の接点」。** 01-01からは原本・外寸・静止時の接続を渡す。動作中の接触、可動域、把持、着座、物理重心、ゲームでの実用確認は完了扱いに含めない。01-02・MOD実装への着手も、mainへのマージもこの採用記録では行わない。
