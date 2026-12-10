# B-base v09｜修正元と参照

2026-12-11 JST。直接の修正元は **v08のB**。保存点 `06d856dacf779cb2b1ab2909248f477d5ad7f274` と開始時のGitHub `main` は一致し、後続は0件だった。前の環境から回収した既存547ファイルをGitHubツリーと照合し、すべてのGit blob SHAが一致した。v08の原本・PDF・図版を再生成せず引き継ぐ。

## 直接の編集元4点

開き手と自然手は、それぞれ同じ姿勢の原本を直接入力する。v07の長さ差案やv08 Aを新しい修正元にしない。v08 Bを修正元に使う指定と、素体・具体寸法の採用確定は区別する。

| 比較原本 | 固定リンク | SHA-256 |
|---|---|---|
| B-M2 B open | [LifeRP_B-M2_B_open_v08.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/06d856dacf779cb2b1ab2909248f477d5ad7f274/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/models/LifeRP_B-M2_B_open_v08.bbmodel) | `1a97db75b18fd82d1c672c89932c55fbcd82f826b219c103fe15185d44ec6963` |
| B-M2 B relaxed_down | [LifeRP_B-M2_B_relaxed_down_v08.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/06d856dacf779cb2b1ab2909248f477d5ad7f274/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/models/LifeRP_B-M2_B_relaxed_down_v08.bbmodel) | `d6d395104a3b543b3ad977d3a8c992523fd95f872c1f1c4a952de2ef044fe012` |
| B-F2 B open | [LifeRP_B-F2_B_open_v08.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/06d856dacf779cb2b1ab2909248f477d5ad7f274/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/models/LifeRP_B-F2_B_open_v08.bbmodel) | `ae5a2466fbce844875c2b6efdb04d8c193ee56bfaf5f9ba9f3e6b4bbaf99d425` |
| B-F2 B relaxed_down | [LifeRP_B-F2_B_relaxed_down_v08.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/06d856dacf779cb2b1ab2909248f477d5ad7f274/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/models/LifeRP_B-F2_B_relaxed_down_v08.bbmodel) | `893d9292710963975b4c6b34cc02264e5feeecf6d9ac6c20998178a8b8295784` |

[v08比較PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/06d856dacf779cb2b1ab2909248f477d5ad7f274/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/review.pdf)はA3縦11頁、9,463,905 bytes、SHA-256 `72ac672507d054615304168c7e471bf361b0f6a499f0a687fb8b04e6399a0901`。PDFのB欄、[v08設計書](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/06d856dacf779cb2b1ab2909248f477d5ad7f274/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v08/design.md)と編集原本の膝Y（男性6.3u・女性6.0u）、掌・指の形を対応させる。

## 今回の指示と試作

肩の付け根を胸箱の上端側へ上げ、腕を少し伸ばし、上腕より前腕を長くする。v08の手の形・5指・親指支点を保つ。脚は腰の位置と箱の高さ・足裏・全高を固定し、膝を調整して太ももよりすねを長くする。女性胸は左右2箱の寸法と付け根を変えず下へ回し、正面では手前の辺を境に二面を見せる。

今回の試作は肩+0.6u、腕軸長+0.4u、腕・脚の配分48：52、女性胸X回転-35°。これらは寸法と見え方を検討する試作値で、採用値ではない。[具体寸法と計測定義](design.md)。

## 原本・図版・確認範囲

男女の腕を下ろした正面・真横・斜めをv08 Bと同じ縮尺・床線・照明で比較し、同じ投影の黒輪郭を並べる。全身と拡大は同じ提出原本の頂点・回転から描画する。手や胸を図版だけで差し替えない。

v08以前の保存物と検査・検版・固定版取得の履歴は保持する。v09の独立数値検査、全頁目視、GitHub固定版の再取得、Blockbench実開き、採用判断はそれぞれ新しい確認状態として[刊行監査](publication-audit.md)へ記録する。
