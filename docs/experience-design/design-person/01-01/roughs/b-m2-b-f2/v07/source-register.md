# B-base v07｜修正元と比較資料

直接の修正元は `mereep11001zzz-sketch/minecraft-liferp-design` の固定コミット **`234c8776ef31e0df3b2d117d066f7d119993c57f`** に保存されたv06男女編集原本。開始時のGitHub mainも同じコミットであることを確認した。

| 原本 | 固定版 | SHA-256 |
|---|---|---|
| 成人男性 B-M2 v06 | [男性原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/234c8776ef31e0df3b2d117d066f7d119993c57f/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v06/models/LifeRP_B-M2_plain_base_v06.bbmodel) | `39b864c8cba698ab54b942c1cab40356d2c9f7c85e9d85fe8877cf156fbb917a` |
| 成人女性 B-F2 v06 | [女性原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/234c8776ef31e0df3b2d117d066f7d119993c57f/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v06/models/LifeRP_B-F2_plain_base_v06.bbmodel) | `450c444aaa35aa64e4cde3fc5da696afed02d3b15a8fca0a2cc65fd7a8c65935` |

## v07の根拠

今回のユーザー指示「LifeRP 01-01：男女の開き手と自然な手」に基づく。基準はTポーズで掌を正面へ向けた開き手。掌は手首より横にわずかに広くし、等長の4指を付け根から軽く扇状に開く。親指は手首寄りの側面から上へ開き、男女左右とも親指・人差し指・中指・薬指・小指の順序を保つ。

自然な手は同じ箱構成の静止姿勢として比較する。前腕・全身の寸法はv06を保持し、腕を下ろす比較では姿勢の剛体配置を区別して記録する。指の分割や細かい関節、リグ、アニメーションは作らない。

男性の等長の扇状案を先に正面・斜め前で目視し、4本の先端の並びと同長の棒の繰り返しに櫛状の印象が残ると判断した。この条件を満たしたため、男女の中指・小指だけに小さな長さ差を付けた比較専用案を追加する。等長案を基準として保持し、長さ差を標準として採用しない。具体的な角度・掌幅・根元の埋まり量は[設計書](design.md)に記録する採用前の試案。

## 画像と原本の関係

比較図は保存されたv06とv07の編集原本から箱の実頂点を求めて描画する。男女左右の手を手首まで含め、正面・斜め前で同じ倍率にそろえる。描画時だけ形を修正した画像や、画像生成で推測した手は原本の代わりに使わない。表示方向・共通倍率・表示部位は[描画台帳](render-manifest.json)に記録する。

v06の原本・画像・PDF・検査記録は変更しない。[v06刊行記録](../v06/publication-audit.md)とv05以前は[版別索引](../README.md)から参照できる。v04の指順不一致は当時の不合格履歴として保持し、v07の確認結果へ置き換えない。
