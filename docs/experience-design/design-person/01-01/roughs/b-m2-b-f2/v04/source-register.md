# B-base v04｜修正元と参照の区別

作業開始時に`main`を照合し、先頭が **`ee01b21f699782b9e7cf10649fb3a1694386f38a`** であることを確認した。この固定コミットのv03男女編集原本だけを直接の修正元にする。

| 区分 | 原本／用途 |
|---|---|
| 男性の修正元 | [B-M2 v03](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/ee01b21f699782b9e7cf10649fb3a1694386f38a/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v03/models/LifeRP_B-M2_plain_base_v03.bbmodel) |
| 女性の修正元 | [B-F2 v03](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/ee01b21f699782b9e7cf10649fb3a1694386f38a/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v03/models/LifeRP_B-F2_plain_base_v03.bbmodel) |
| v03時点の版別索引 | [固定版README](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/ee01b21f699782b9e7cf10649fb3a1694386f38a/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) |
| 元B案 | [既存の参照台帳](../references/source-register.md)。輪郭参考として保持。今回の直接の編集原本に置き換えない |
| v01・v02・v03比較資料 | [版別索引](../README.md)からたどれる履歴。画像を形状の正本として再生成しない |
| 新しい提出形状 | [B-M2 v04](models/LifeRP_B-M2_plain_base_v04.bbmodel)／[B-F2 v04](models/LifeRP_B-F2_plain_base_v04.bbmodel)。比較画像のv04側はこの保存JSONの実頂点から描画 |

## 直接の修正元を識別するSHA-256

| v03原本 | SHA-256 |
|---|---|
| B-M2 | `1915778e78f485a9e705227098c18914ef6a9096dbc62ff57ea8de893c355089` |
| B-F2 | `7d79b0ae6f3636cdfd8cdf19124fca3158bdf94504de276b29cd1d657b662887` |

v03・v04の両方が保存時点でTポーズ。比較時に腕を回したり、手全体を置き換えたりする処理は不要。提出原本の親指実体と支点を直して比較する。親指の旧位置を示す破線や寸法線は注記であり、追加形状ではない。

腰を上げる量0.8uは今回のレビュー用試案。55：45は前版から継続する比較条件で、動画の実測値や採用寸法ではない。元B案にある顔・肌・髪・服は追加していない。以前の修正画像・構造確認図・旧B-F2試作を正本として使わない。
