# B-base v08｜修正元と参照

2026-12-11 JST。直接の修正元は `mereep11001zzz-sketch/minecraft-liferp-design` の固定コミット **`1aade4550ca83f81d56c8ecdaf8acc9f3c0bff47`** にあるv07。手は等長の開き手を基準とし、全身比較は同版の自然に腕を下ろした姿勢にそろえる。

| 比較原本 | 固定リンク | SHA-256 |
|---|---|---|
| B-M2 open | [LifeRP_B-M2_open_v07.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1aade4550ca83f81d56c8ecdaf8acc9f3c0bff47/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/models/LifeRP_B-M2_open_v07.bbmodel) | `9a6af1953c1dd2d90d9686ab4beffaeeeb5840655f2f8c45b69ad06be85f9dac` |
| B-M2 relaxed_down | [LifeRP_B-M2_relaxed_down_v07.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1aade4550ca83f81d56c8ecdaf8acc9f3c0bff47/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/models/LifeRP_B-M2_relaxed_down_v07.bbmodel) | `ffbacc26afd451a118a12cd4d247e09e34192d8a9b0d74487ee573520640494f` |
| B-F2 open | [LifeRP_B-F2_open_v07.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1aade4550ca83f81d56c8ecdaf8acc9f3c0bff47/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/models/LifeRP_B-F2_open_v07.bbmodel) | `b98ba7072355caab3a3266e9f103cd8c4f82f5eec81d40044ce708063125fdd9` |
| B-F2 relaxed_down | [LifeRP_B-F2_relaxed_down_v07.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/1aade4550ca83f81d56c8ecdaf8acc9f3c0bff47/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v07/models/LifeRP_B-F2_relaxed_down_v07.bbmodel) | `5293226d1e5c5da7aa1750690964d7cad312fbb0326c2c26695c645aea890241` |

v07の`open_length_trial`は採用されていない追加比較で、v08の指長へは引き継がない。v07全配下の原本・図版・PDF・検査記録を保持し、[v07刊行監査](../v07/publication-audit.md)と[版別索引](../README.md)から参照する。[保持監査](preservation-audit.json)で基準版510ファイルのうち入口5文書のみの変更、他505ファイルの一致とv07全38ファイルの保持を確認した。

## 今回の指示と試案

Aは前腕を保ち、掌の幅・厚みを手首で前腕断面へ合わせる。短くした掌の長さを4指へ配分し、手首から最長指先までの長さがv07と同程度であることを実測で確認する。親指は掌の手首寄りから独立した方向へ開き、長さを調整する。自然手で延長した指が人差し指と交差することを避けるため、親指の扇角だけv07の20°から31°へ補正する試案とし、他4指の姿勢と腕の下ろし方は保つ。

BはAの手をそのまま使い、膝を0.5u上げる比較試案。太もも下端を短縮し、すね上端を同量延ばし、腰・足裏・全高・脚の幅と奥行きを保つ。具体寸法は[設計書](design.md)へ記録し、標準寸法としての採用とは区別する。

## 画像と原本

全身のv07／A／Bは同じ腕下ろし姿勢の正面・斜め前で、縮尺・床線・照明を統一する。Tポーズは手の構造確認に使う。比較画像は保存したbbmodelの実頂点から描画し、掌・指・脚の形を画像だけで差し替えない。独立数値検査、図版・PDFの目視検版、固定コミットからの取得、Blockbench実開き、採用判断は別の状態として記録する。
