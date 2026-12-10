# v14｜編集可能なBlockbench原本

男女×2姿勢×3表示の12ファイル。各ファイルはv13の対応原本からUVとテクスチャだけを変更した。箱の寸法・位置・支点・回転・UUID・箱数を維持する。無地・1pxチェック・試し塗りの間で形状とUVは同じ。

| 対象・姿勢 | 無地 | 1pxチェック | 試し塗り |
|---|---|---|---|
| B-M2・開き手 | [plain](LifeRP_B-M2_open_plain_v14.bbmodel) | [checker](LifeRP_B-M2_open_checker_v14.bbmodel) | [painted](LifeRP_B-M2_open_painted_v14.bbmodel) |
| B-M2・腕下ろし | [plain](LifeRP_B-M2_relaxed_down_plain_v14.bbmodel) | [checker](LifeRP_B-M2_relaxed_down_checker_v14.bbmodel) | [painted](LifeRP_B-M2_relaxed_down_painted_v14.bbmodel) |
| B-F2・開き手 | [plain](LifeRP_B-F2_open_plain_v14.bbmodel) | [checker](LifeRP_B-F2_open_checker_v14.bbmodel) | [painted](LifeRP_B-F2_open_painted_v14.bbmodel) |
| B-F2・腕下ろし | [plain](LifeRP_B-F2_relaxed_down_plain_v14.bbmodel) | [checker](LifeRP_B-F2_relaxed_down_checker_v14.bbmodel) | [painted](LifeRP_B-F2_relaxed_down_painted_v14.bbmodel) |

各原本に4枚の48×96pxテクスチャを内蔵する。index 0=無地、1=1pxチェック、2=試し塗り、3=継ぎ目検査。ファイル名に対応する表示を各面へ割り当て済み。継ぎ目検査は、各箱の四側面を一周するシアンの1px線で、四側面の対応を確認するための診断用。

試し塗りテクスチャは [顔8×8のネイティブ透過レイヤー](../layers/README.md) を含む。PNGの見た目だけでなく、レイヤーを編集して目・眉・口を個別に変えられる。原本はGeneric Model・面別UVで保存し、自動Box UVを無効にしている。自動展開やテクスチャのリサイズを行うと検証済みの配置が変わるため、この版を複製してから作業する。

頭正面の8×8と頭側面の6×6は画素密度が異なる。指・首などの1u未満の辺にも最低1pxを割り当てるため、画素の実寸は面によって異なる。すべての実寸・整数UV・伸縮は [面対応表](../uv-faces.csv) にある。顔や服の本番採用は未決定で、今回は設計と比較の原本。
