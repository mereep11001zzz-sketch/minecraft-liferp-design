# v13｜UV図と数値表

図は保存原本の各面UVから生成する。Box配置の面別UVであり、自動Box UVモードを有効にしたという意味ではない。全図に実アトラスの1px整数グリッドを用い、画素を伸縮させていない。

| 内容 | 男性 B-M2 | 女性 B-F2 |
|---|---|---|
| 全箱アトラス | [PNG](B-M2-atlas.png) / [SVG](B-M2-atlas.svg) | [PNG](B-F2-atlas.png) / [SVG](B-F2-atlas.svg) |
| 腰・指拡大 | [PNG](B-M2-special-nets.png) | [PNG](B-F2-special-nets.png) |

[端数と完全セルの説明](pixel-budget.png) / [全336面のCSV](../uv-faces.csv) / [全UV配置JSON](../uv-layout.json)。

## 全56箱の個別展開図

| 箱 | 男性 | 女性 |
|---|---|---|
| head | [SVG](nets/B-M2-head.svg) | [SVG](nets/B-F2-head.svg) |
| neck | [SVG](nets/B-M2-neck.svg) | [SVG](nets/B-F2-neck.svg) |
| chest | [SVG](nets/B-M2-chest.svg) | [SVG](nets/B-F2-chest.svg) |
| abdomen | [SVG](nets/B-M2-abdomen.svg) | [SVG](nets/B-F2-abdomen.svg) |
| pelvis | [SVG](nets/B-M2-pelvis.svg) | [SVG](nets/B-F2-pelvis.svg) |
| arm_R_upper | [SVG](nets/B-M2-arm_R_upper.svg) | [SVG](nets/B-F2-arm_R_upper.svg) |
| arm_R_lower | [SVG](nets/B-M2-arm_R_lower.svg) | [SVG](nets/B-F2-arm_R_lower.svg) |
| hand_R_palm | [SVG](nets/B-M2-hand_R_palm.svg) | [SVG](nets/B-F2-hand_R_palm.svg) |
| hand_R_index | [SVG](nets/B-M2-hand_R_index.svg) | [SVG](nets/B-F2-hand_R_index.svg) |
| hand_R_middle | [SVG](nets/B-M2-hand_R_middle.svg) | [SVG](nets/B-F2-hand_R_middle.svg) |
| hand_R_ring | [SVG](nets/B-M2-hand_R_ring.svg) | [SVG](nets/B-F2-hand_R_ring.svg) |
| hand_R_little | [SVG](nets/B-M2-hand_R_little.svg) | [SVG](nets/B-F2-hand_R_little.svg) |
| hand_R_thumb | [SVG](nets/B-M2-hand_R_thumb.svg) | [SVG](nets/B-F2-hand_R_thumb.svg) |
| arm_L_upper | [SVG](nets/B-M2-arm_L_upper.svg) | [SVG](nets/B-F2-arm_L_upper.svg) |
| arm_L_lower | [SVG](nets/B-M2-arm_L_lower.svg) | [SVG](nets/B-F2-arm_L_lower.svg) |
| hand_L_palm | [SVG](nets/B-M2-hand_L_palm.svg) | [SVG](nets/B-F2-hand_L_palm.svg) |
| hand_L_index | [SVG](nets/B-M2-hand_L_index.svg) | [SVG](nets/B-F2-hand_L_index.svg) |
| hand_L_middle | [SVG](nets/B-M2-hand_L_middle.svg) | [SVG](nets/B-F2-hand_L_middle.svg) |
| hand_L_ring | [SVG](nets/B-M2-hand_L_ring.svg) | [SVG](nets/B-F2-hand_L_ring.svg) |
| hand_L_little | [SVG](nets/B-M2-hand_L_little.svg) | [SVG](nets/B-F2-hand_L_little.svg) |
| hand_L_thumb | [SVG](nets/B-M2-hand_L_thumb.svg) | [SVG](nets/B-F2-hand_L_thumb.svg) |
| leg_R_thigh | [SVG](nets/B-M2-leg_R_thigh.svg) | [SVG](nets/B-F2-leg_R_thigh.svg) |
| leg_R_shin | [SVG](nets/B-M2-leg_R_shin.svg) | [SVG](nets/B-F2-leg_R_shin.svg) |
| leg_R_foot | [SVG](nets/B-M2-leg_R_foot.svg) | [SVG](nets/B-F2-leg_R_foot.svg) |
| leg_L_thigh | [SVG](nets/B-M2-leg_L_thigh.svg) | [SVG](nets/B-F2-leg_L_thigh.svg) |
| leg_L_shin | [SVG](nets/B-M2-leg_L_shin.svg) | [SVG](nets/B-F2-leg_L_shin.svg) |
| leg_L_foot | [SVG](nets/B-M2-leg_L_foot.svg) | [SVG](nets/B-F2-leg_L_foot.svg) |
| breast_R | 該当なし | [SVG](nets/B-F2-breast_R.svg) |
| breast_L | 該当なし | [SVG](nets/B-F2-breast_L.svg) |

各面に実寸＝UV占有寸法、保存UV `[u0,v0,u1,v1]`、完全セル数・交差セル数を記載。図上の色は面識別用で、原本テクスチャではない。
