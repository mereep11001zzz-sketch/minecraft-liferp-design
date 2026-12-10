# v11｜直接の修正元と継承した変更

**直接の修正元は、直前のレビュー版v10の編集原本4点。** 作業開始時のGitHub `main` は `61f2b4157f65b115e97ca88641de1cfca6c350f1`。v10資料の保存点は `5ef55fee2f1766735a35f7d668ff71ba01552270` で、後続の `61f2b41` は固定コミット再取得記録と入口文書の更新。v10の原本・図版・PDFは同一内容である。

系譜は **v08 B → v09 → v10 → 今回のv11**。v08 Bへ戻して作り直さず、v10に残る修正を引き継ぐ。残存作業環境を版番号付きBlockbench原本で探索した範囲では、今回の作業前にv11以降の原本は見つからなかった。探索した範囲を超えて未保存成果が存在しないと断定するものではない。

## 1. 直接編集したv10原本

下表のSHA-256は修正前原本のバイト列を示す。比較の「前」はこの同じ原本を使用する。開き手の拡大は `open`、腕を下ろした全身比較は `relaxed_down` の同姿勢同士で作る。

| モデル・姿勢 | 固定コミットの直接原本 | SHA-256 |
|---|---|---|
| B-M2 / open | [男性・開き手](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/61f2b4157f65b115e97ca88641de1cfca6c350f1/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/models/LifeRP_B-M2_open_v10.bbmodel) | `78cd76a4171333f1063610685b58e6dee146950a29d3ccb0db4265c215c93889` |
| B-M2 / relaxed_down | [男性・腕下ろし](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/61f2b4157f65b115e97ca88641de1cfca6c350f1/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/models/LifeRP_B-M2_relaxed_down_v10.bbmodel) | `4b28caa0326bd34cb04c5737cc2c17cad9fd79e3e0b1f0aa052faa24ee04d956` |
| B-F2 / open | [女性・開き手](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/61f2b4157f65b115e97ca88641de1cfca6c350f1/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/models/LifeRP_B-F2_open_v10.bbmodel) | `3f3431344941b7c05ae01d6f839fda6fce4c417e7ed9a10670718b12279eab64` |
| B-F2 / relaxed_down | [女性・腕下ろし](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/61f2b4157f65b115e97ca88641de1cfca6c350f1/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/models/LifeRP_B-F2_relaxed_down_v10.bbmodel) | `d59ab1e0d05c2ed0501d8159f5f092aeaa8936747559913e6d66cf402a1bcbbc` |

[修正前v10比較PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/61f2b4157f65b115e97ca88641de1cfca6c350f1/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/review.pdf) ／ [修正前v10設計書](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/61f2b4157f65b115e97ca88641de1cfca6c350f1/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/design.md)。

## 2. 反映済みのため再適用しない変更

| 項目 | v10原本に反映されている内容 | v11の扱い |
|---|---|---|
| 肩の付け根 | 肩支点Yは男性22.2u・女性21.3u | 位置と姿勢を保持 |
| 腕の延長と長さ配分 | 肩→肘／肘→手首の軸長は男性4.08／4.42u、女性3.84／4.16u。両方48：52 | 再延長・再配分しない |
| すねを長くする配分 | 足を除いた太もも／すねは男性5.808／6.292u、女性5.568／6.032u。両方48：52 | 膝と脚の全要素を保持 |
| 男女の上腕細化 | 上腕断面X×Zは男性2.1×2.1u、女性2.0×2.0u | 再細化しない |
| 男性の前腕太化 | 前腕断面X×Zは2.0×1.9u | 断面を保持 |
| 指の断面太化 | 指の長さ・向き・付け根を固定した太化済みの開き手と自然手 | 指・掌を全要素保持 |
| 女性胸の小型化と下向き回転 | 左右2.1u立方体、X=-35° | サイズと回転を保持し、前への出幅を調整 |
| 女性のくびれ弱化 | 胴幅は4.6→5.0uへ拡張済み | 胴をさらに細くしない |

上腕箱の実長には肩側の重なり0.3uを含む。男性4.38／4.42u、女性4.14／4.16uで上腕＜前腕を満たす。48：52は肩・肘・手首間の軸長比であり、箱実長比と区別する。どちらも採用確定値ではない。

v10では腰を狭める際に太ももの外面も狭めたため、腰と太ももの外端・奥行きが揃っていた。今回の統合指示はこの条件を差し替える。**v10の太ももを変更せず、腰だけを小さくして、接触を保ちながら外形の段差を残す。** v09の太ももへ無断で戻すこともしない。

## 3. v11の編集原本と記録

| 用途 | 男性 B-M2 | 女性 B-F2 |
|---|---|---|
| 開き手・Tポーズ | [open](models/LifeRP_B-M2_open_v11.bbmodel) | [open](models/LifeRP_B-F2_open_v11.bbmodel) |
| 腕を下ろした自然手 | [relaxed_down](models/LifeRP_B-M2_relaxed_down_v11.bbmodel) | [relaxed_down](models/LifeRP_B-F2_relaxed_down_v11.bbmodel) |

変更寸法・移動量は[設計書](design.md)、原本差分は[測定記録](metrics.json)へ記録する。今回のモデル・図版・PDFのSHAと固定コミット再取得の状況は[刊行監査](publication-audit.md)を参照する。上表のリンクはv11の納品先を示し、本文だけで生成・検証完了を宣言するものではない。

v10以前は比較履歴として保持する。男性27箱・女性29箱、Blockbench `format_version: 5.0` / `model_format: free` を継承する。原本は静止した編集用モデルであり、可動リグ・アニメーション・MOD実装・採用確定を含めない。
