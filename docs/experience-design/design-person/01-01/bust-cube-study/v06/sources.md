# v06｜使用原本・参考画像・保存形式の出所

2026-12-12 JST。今回の入力は立方体一辺 `S`、ハの字の開き角 `a`、トップ面の上下角 `b` の3つ。寸法・角度・配置補正はLifeRPの比較用設計値であり、人体計測や参考画像から推定した値ではない。

## 1. 再開点と原本の継承

- ユーザー指定の再開点は [v05・`2464ec789f7f8e29516c972f2070544ecb0b00c7`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/2464ec789f7f8e29516c972f2070544ecb0b00c7/docs/experience-design/design-person/01-01/bust-cube-study/v05/README.md)。開始時の `work/bust-deformation-v05` はこのコミットで、後続の保存はなかった。
- 開始時の [`main`・`7d661358c497f54c7fb5433826ce6929d6701178`](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/7d661358c497f54c7fb5433826ce6929d6701178) も確認した。BODY-R5と基準原本は保存済み。v06の試作は同じGitHub作業ブランチの別ディレクトリに保存する。
- v05の外観不合格を引き継ぐ。水平断面で左右が前へハの字に開く関係は残し、サイズを出幅で入力する方式と、試作胸郭の総幅を0.40u縮める変更は引き継がない。

### 標準・Lean・薄い胸郭のソース

| 対象 | 固定版の編集原本 | v06での用途 |
|---|---|---|
| 標準女性 | [v03の比較原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/2464ec789f7f8e29516c972f2070544ecb0b00c7/docs/experience-design/design-person/01-01/bust-cube-study/v03/models/F-attachment-candidate__measurement.bbmodel) | 無地・測定直立の複製元。左右バストの2箱だけを置き換える |
| 基準との形状照合 | [B-F2 v17・無地原本](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/7d661358c497f54c7fb5433826ce6929d6701178/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v17/models/LifeRP_B-F2_open_plain_v17.bbmodel) | 胸郭と胴の形状・位置・支点・回転を照合する |
| Lean | [BODY-R5 Lean](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/7d661358c497f54c7fb5433826ce6929d6701178/docs/experience-design/design-person/01-01/body-r5/models/F-lean-bust-small__measurement.bbmodel) | 固有の胸郭と胴を保ち、大サイズの上向き・下向きを確認する |
| 薄い胸郭 | [BODY-R5 薄い胸郭](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/7d661358c497f54c7fb5433826ce6929d6701178/docs/experience-design/design-person/01-01/body-r5/models/F-thin-bust-small__measurement.bbmodel) | 固有の胸郭と胴を保ち、大サイズの上向き・下向きを確認する |

標準の複製元であるv03とB-F2 v17を読み比べると、`chest` と `abdomen` の相違は無地表示用の `faces` のUV情報だけで、形状に関わる `from`・`to`・`origin`・`rotation` は一致する。標準胸郭は X=-3.10〜3.10u、Y=18.20〜21.80u、Z=-1.60〜1.60u。胴は X=-2.45〜2.45u、Y=15.20〜18.20u、Z=-1.00〜1.00u。この基準形状を継承し、胸郭や胴をバストへ合わせて変更しない。

| ソース | SHA-256 |
|---|---|
| v03標準複製元 | `2c0adb2c84c32ee9e1f066c6c22fc888d8a84f09606216b66e052f967751b65a` |
| B-F2 v17無地原本 | `832dd18e650aaa377f89820830e60b76dcdae88a7ab7fb676019bf64dc5a055e` |
| BODY-R5 Lean | `6469f448b10b72380509bb01a8aaa41f2bd032d5531b6b447d328b94b495c1e9` |
| BODY-R5 薄い胸郭 | `68127e755161774f6c1ed108282819e429db150bcdacacef30a86437bad05271` |

各試作が使用したソースとSHA-256は [data/cases.json](data/cases.json) にも保存する。B-F2 v17・BODY-R5・v03・v05の編集原本は上書きしない。

## 2. ユーザーの参考画像と観察の範囲

以下の保存済み画像を実際に開いて確認した。画像自体は公開リポジトリへ転載していない。

| 参考画像 | 目視で確認した関係 | 使用する判定 |
|---|---|---|
| `7D723C2C-30EB-47D4-ACEB-596BB05AC246.png` | 首下・肩につながる上側から、左右別の広い面が前下へ続き、終端で短い面に切り替わる。内側の面と、その奥の胸郭の深さも区別できる | 下向きで、広い上側の面と短く見える先端面を読めるか |
| `IMG_0129.jpg` | 斜め下から、胸部の前への量、下面、胴へ戻る段差が読める | 下から見た下面と奥の胴の位置関係 |
| `IMG_0133.jpg` | 別の斜め下方向で、前へ出た左右胸部の下面が暗い面として見え、その奥に引いた胴が別の面として見える | 上向き条件で、下面と胴が一枚の棚にまとまらず別々に読めるか |

`IMG_0129.jpg` と `IMG_0133.jpg` はカメラ方向の異なる見え方を補う資料。画像だけからトップ面の法線や同一モデルであることまで確定せず、ユーザーが示した上下方向の要求を読む材料として用いる。透視投影・照明・テクスチャの影響があるため、すべての暗い線を立体の境界とはみなさない。

| 参考画像 | bytes | SHA-256 |
|---|---:|---|
| `7D723C2C-30EB-47D4-ACEB-596BB05AC246.png` | 121,539 | `bd6d5b2c48282669be636828d339f5465e7fb43d08223bacd9f01bca5f88b6ae` |
| `IMG_0129.jpg` | 113,499 | `76b187580815b1c79ed965e5902c29dc4dc3de84092bb8d0df2a3a42e1f5696d` |
| `IMG_0133.jpg` | 105,244 | `f1d3a00cff47f335c382ccece532878fb8c2a49786a36ed7280266a8938064e8` |

参考画像から立方体数、寸法、回転角、隠れた付け根構造を推定していない。第三者のモデル・メッシュ・テクスチャは取り込んでいない。今回使用していない外部スキャンや人体統計を、試作値の出典にはしていない。

## 3. Blockbenchの保存形式と回転の一次資料

公式実装の固定コミット [`a9603c8f144de07ef2fad03102fe0ef648ff014e`](https://github.com/JannisX11/blockbench/tree/a9603c8f144de07ef2fad03102fe0ef648ff014e) を参照した。

| 一次資料 | 確認する内容 |
|---|---|
| [js/io/format.ts](https://github.com/JannisX11/blockbench/blob/a9603c8f144de07ef2fad03102fe0ef648ff014e/js/io/format.ts) | Euler回転順序の既定値 `ZYX` |
| [js/formats/generic.ts](https://github.com/JannisX11/blockbench/blob/a9603c8f144de07ef2fad03102fe0ef648ff014e/js/formats/generic.ts) | Genericの形式ID `free`。既定のEuler回転順序を変更しない |
| [js/outliner/types/cube.js](https://github.com/JannisX11/blockbench/blob/a9603c8f144de07ef2fad03102fe0ef648ff014e/js/outliner/types/cube.js) | 箱の支点と回転、`rescale` の扱い、ローカル `north` 面が -Z 側であること |

v06は `model_format="free"`、各バスト箱 `rescale=false` で保存する。回転による拡縮は加えず、`from` と `to` の差を各軸とも `S` とする。トップはローカル `north` 面。保存した回転から `ZYX` の規則で頂点と法線を読み直し、設計値と照合する。これは保存形式と静止幾何の検査であり、Blockbench GUIで実際に開いて保存し直した記録ではない。

## 4. 設計値と評価の出所

3入力の分離、左右各1立方体、原本保持、外端・中央・付け根・背面の条件、少数比較と失敗時の表示切替、レビューまでの停止範囲は今回のユーザー指示に基づく。

`S`・`a`・`b` の比較点、外端の余白、上側の配置基準、埋め込みと背面への余白、内部支点の求め方は今回の設計判断。[design.md](design.md) に式と適用範囲を記録する。出幅は回転・配置後に原本から測った結果で、サイズ入力には使わない。

接続・背面・入力一致の判定は保存済みBlockbench原本からの幾何計算、胸筋・胸板・装甲・棚に見えるかの判定は同一条件の無地図の目視評価による。数値上の接続成立を外観合格と同一視せず、参考画像の印象を数値の採用根拠にはしない。
