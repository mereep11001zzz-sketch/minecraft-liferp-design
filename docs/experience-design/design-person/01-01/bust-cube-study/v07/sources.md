# v07｜原本・参考・検査の出所

2026-12-12 JST。数値はLifeRPの保存モデルから得た設計値で、参考画像や人体統計から推定した寸法ではない。

## 再開点

- 指定された[v06索引と17頁PDFの保存点](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02c1a698b8fe58d67ee79fdfc08a5811d5a0f416/docs/experience-design/design-person/01-01/bust-cube-study/v06/README.md)：`02c1a698b8fe58d67ee79fdfc08a5811d5a0f416`。
- GitHubのブランチ一覧とgitの参照を照合し、開始時の `work/bust-deformation-v05` が指定保存点と一致することを確認。`main` は `7d661358c497f54c7fb5433826ce6929d6701178`。作業ブランチの後続保存はなかった。
- 前作業環境からv06の原本・図・組版スクリプトとgitオブジェクトを回収し、固定コミットのチェックアウトを複製。旧成果は再生成しない。
- v06の原本12点は固定コミットから得たSHA-256で照合。上向き5点も全件一致。記録は[source-preservation.json](data/source-preservation.json)と[connection-audit.json](data/connection-audit.json)。

## 編集元と比較原本

| 原本 | 用途 |
|---|---|
| [v06 D-standard](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02c1a698b8fe58d67ee79fdfc08a5811d5a0f416/docs/experience-design/design-person/01-01/bust-cube-study/v06/models/D-standard.bbmodel) | 下向き修正の唯一の編集元 |
| [v06 U-standard](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/02c1a698b8fe58d67ee79fdfc08a5811d5a0f416/docs/experience-design/design-person/01-01/bust-cube-study/v06/models/U-standard.bbmodel) | 上向きの見た目基準。編集せずバイト同一の比較用複製を使用 |
| [B-F2 v17の原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/7d661358c497f54c7fb5433826ce6929d6701178/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel) | 胸郭・胴の基準。今回は編集対象外 |
| [BODY-R5](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/7d661358c497f54c7fb5433826ce6929d6701178/docs/experience-design/design-person/01-01/body-r5/README.md) | Lean・薄い胸郭の保持元。標準の接続不成立により今回は新規展開しない |

## 参考画像の役割

指定の3画像を取得し、目視で照合した。画像そのものはこの公開リポジトリやPDFへ転載しない。

| 画像 | 用途と観察 |
|---|---|
| IMG_0132.jpg | ハの字。水平断面で前に向かって内側輪郭が開き、中央奥に胸郭が見える。平行の2箱を離す表現ではない |
| IMG_0134.jpg | 下向き。広い上側斜面が前下へ続き、先端で短い四角面に切り替わる読み。服・ストラップを含むため、四隅の非遮蔽を証明する資料にはしない |
| IMG_0133.jpg | 上向き。先端・下面の厚み・奥へ引く胴の関係を読む。最新ユーザーレビューに基づきv06上向きを見た目の基準として保持 |

画像の寸法・回転角・隠れた接続構造は推定しない。第三者モデル、メッシュ、テクスチャは取り込まない。各画像のファイルサイズ・SHA-256と役割は[参考画像台帳](data/reference-provenance.json)。

## 保存形式と測定

Generic/free、north=-Z、Euler順序ZYXの扱いは[v06で照合済みの一次資料](../v06/sources.md#3-blockbenchの保存形式と回転の一次資料)を引き継ぐ。公式Blockbench固定実装 `a9603c8f144de07ef2fad03102fe0ef648ff014e` の[format.ts](https://github.com/JannisX11/blockbench/blob/a9603c8f144de07ef2fad03102fe0ef648ff014e/js/io/format.ts)、[generic.ts](https://github.com/JannisX11/blockbench/blob/a9603c8f144de07ef2fad03102fe0ef648ff014e/js/formats/generic.ts)、[cube.js](https://github.com/JannisX11/blockbench/blob/a9603c8f144de07ef2fad03102fe0ef648ff014e/js/outliner/types/cube.js)を参照する。

今回の全面露出、四辺、四隅、視点遮蔽は[audit_tip_face.py](tools/audit_tip_face.py)が保存原本から独立計算する。接続・背面・保持は[verify_connections.py](tools/verify_connections.py)、比較画像は[render_review.py](tools/render_review.py)、断面は[draw_diagnostics.py](tools/draw_diagnostics.py)。生成器の自己申告値や参考画像の暗い線を合格根拠にしない。

見た目の判断は[独立外観レビュー](data/appearance-review.json)に記録し、幾何の通過・接続・正式採用と区別する。下向きの不合格判定は今回の一体・固定角度・試した配置の範囲であり、二立方体全般の不可能性の証明ではない。
