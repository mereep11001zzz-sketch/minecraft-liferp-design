# v13｜修正元・後続・回収照合

開始時のGitHub `main` は `68b182958adf3c4fba3b974786761c19cfea1fc6`。指定保存点とのcompareはidentical、ahead 0・behind 0。直接の修正元はこのコミットのv12原本4点である。

前の作業環境を確認した。残っていたv12原本4点・比較画像12枚・PDF本体はいずれもGitHubの同じblobと一致した。胴幅・UVが先に修正されたv13の途中成果はなかった。前のコピーには旧版の説明・監査記録もあったため、現在のGitHubの記録を優先した。回収できた原本に同じ変更を二重にかけていない。

[旧作業環境と保存版の照合](proof/recovery-comparison.json)。この比較には存在しない監査記録・旧文言も含み、差がある11件を新しい造形と解釈していない。旧原本・画像・PDF自体は同じである。

| 修正元 | Git blob | SHA-256 |
|---|---|---|
| [B-M2 open](../v12/models/LifeRP_B-M2_open_v12.bbmodel) | `4340f15a31123045492440711da7e077b5e8d956` | `7fd5616e7b67d72a3e90db0793302381152bec25131e183fbe235498b9d7ab70` |
| [B-M2 relaxed_down](../v12/models/LifeRP_B-M2_relaxed_down_v12.bbmodel) | `81bcb5aa7aa0840dac34c13ba72e3d4cbba31538` | `a76b85cd76fa3293933c3a0eb11ce11b2ab6ab36890754b399a20ba06f5cabe1` |
| [B-F2 open](../v12/models/LifeRP_B-F2_open_v12.bbmodel) | `9e3ad2b3a0661864fb583f2c51087ba677e1470a` | `2a76d3567a53ae9e451bd7b103ef9a819fd5d7da9026ab543e77b7c440a6d4b2` |
| [B-F2 relaxed_down](../v12/models/LifeRP_B-F2_relaxed_down_v12.bbmodel) | `ce2f58ebd6e58196c9483b6656742db26ffb0a81` | `4a2a09046c91eab3be7e005cafd8171356a58fe63136ee20d2c0ae252631d61d` |

## 原本の変更と継承

胴のfrom/toのXだけを男女とも内側へ0.3uずつ移した。胴幅の差は合計0.6u。腰より細くなった量は総幅0.2u・左右各0.1u。胴のY/Z・支点・回転、腰・太もも・女性胸・腕・手・膝・すね・足裏・全高はv12を保持する。UVと画像の設定は全ての面で更新し、形の差分とは別に記録した。

## 公式資料

- [Minecraft Style Guide](https://blockbench.net/wiki/guides/minecraft-style-guide/)：Modeling / UV Mapping / Mixels / Size & Proportions / Entity Textures。2026-12-11 JST閲覧。
- [Blockbench cube.js 固定版](https://github.com/JannisX11/blockbench/blob/a9603c8f144de07ef2fad03102fe0ef648ff014e/js/outliner/types/cube.js)：size・updateUV・UVToLocal。Box配置・小数の切り捨て・面の向きを確認。
- [Blockbench Generic形式 固定版](https://github.com/JannisX11/blockbench/blob/a9603c8f144de07ef2fad03102fe0ef648ff014e/js/formats/generic.ts)：free形式の面別UV、テクスチャ別UV寸法、自動Box UVの仕様を確認。

公式実装の調査版は `a9603c8f144de07ef2fad03102fe0ef648ff014e`（v5.2.4）。Blockbench GUIでの実開き・保存往復を実施した記録ではない。
