# B-base v05｜修正元と参照

開始時にGitHub `main` を照合し、先頭が **`c6e87a87a633340f6b9b1424a02a8966ec51611f`** であることを確認した。この固定版のv04男女編集原本を直接の修正元にする。

| 区分 | 原本／用途 |
|---|---|
| 男性の直接の修正元 | [B-M2 v04](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/c6e87a87a633340f6b9b1424a02a8966ec51611f/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/models/LifeRP_B-M2_plain_base_v04.bbmodel) |
| 女性の直接の修正元 | [B-F2 v04](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/c6e87a87a633340f6b9b1424a02a8966ec51611f/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v04/models/LifeRP_B-F2_plain_base_v04.bbmodel) |
| v04の指順不一致 | [回収と訂正](../v04/recovery-review.md)／[指名・実座標の要求監査](../v04/requirements-audit.json)。不合格の履歴として保持 |
| v05の提出原本 | [B-M2](models/LifeRP_B-M2_plain_base_v05.bbmodel)／[B-F2](models/LifeRP_B-F2_plain_base_v05.bbmodel) |
| 比較の描画元 | v04/v05の同じ保存JSON。画像を形状の正本へ置き換えない。[描画条件と原本SHA](render-manifest.json) |
| 元B案・v01〜v03・成人15案 | [版別索引](../README.md)と[01-01索引](../../../README.md)から参照する比較履歴。作り直さない |

## v04原本のSHA-256

| モデル | SHA-256 |
|---|---|
| B-M2 | `15e76fe34f7af28545a06631c8760b94aa814192eb76338af00e6f86387ef77e` |
| B-F2 | `e4e9f9f9cf3847d53515f2a689ec531b96b36c38e311143d127e0864b31e0283` |

v04とv05は保存時点で同じ静止Tポーズ。前腕を回す表示処理はない。手の識別色・指名ラベル、女性の胸の中心点・前面法線、腰の旧下端や寸法線は原本の実頂点に基づく確認用注記。追加のモデル形状や衣装ではない。

腰の短縮0.8u、女性の胸の実中心上昇0.4u・前面下向き10°は今回の比較用試案。腕55:45は前版からの比較条件。いずれも標準素体の採用値ではない。v04のPDF・図版・原本・監査記録を上書きせず、v05は版別ディレクトリに保存する。
