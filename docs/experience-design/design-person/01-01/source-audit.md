# 新01-01｜出典・人物同定・採用範囲の照合

## 新リポジトリへ引き継いだ時点

2026-12-10 JST。今回の正本は `minecraft-liferp-design/main`、開始点は `3142cd195e52ace4ddf42adb7a9be46c0dcb9980`。旧保存点 `5e27f2677939e22bdeeca0e4da342db763c71d31` の98原本を照合し、新側にない成人原本を `5db06d21135e4069bbc5e1e9db64462244b58868` で回収した。以下の `4fc6634`・旧設計ブランチ・後続0件の記述は**最初の出典調査時点の履歴**であり、今回の最新状態ではない。

現在の入口は[01-01索引](README.md)、検版対象は[刊行監査](publication-audit.md)、新旧の差分は[回収記録](recovery-checkpoint.md)。旧R79原本と出典調査そのものは再制作していない。

## 初回の出典調査記録

照合日: 2026-12-10 JST。開始コミット: `4fc663488ed408c5f566ad4baba47644d3d55a86`。対象ブランチ: `design/18-phases-terrain`。作業開始時のリモート照合で、指定保存点からの後続コミットは0件。

**今回の成人見本は新規の比較提案。採用済み人物の再現とはしていない。** 旧R79の編集モデル・寸法図・撮影条件は現物を取得し、ファイルの同一性と相互の寸法を照合した。一方、新LifeRPで採用する元画像・人物ID・身体定義版・採用部位を一組として示す記録は、以下の正本では未照合とされている。この不足を新しい図で埋めたことにはしない。

## 1. 判断の優先順位と固定版

| 根拠 | 確認した範囲 | 今回への適用 |
|---|---|---|
| [新01の正本](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/4fc663488ed408c5f566ad4baba47644d3d55a86/docs/experience-design/phase-01-person.md) | 01-01～01-09の範囲、01-01の入口、R79の位置付け | 今回は01-01内の成人比較。個別仕様・見本の採用・実装は未実施。旧R79を新LifeRPの採用原本・全年齢標準寸法と同一視しない。 |
| [旧素体の照合手順](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/4fc663488ed408c5f566ad4baba47644d3d55a86/docs/specs/01.0-natural-body.md) | 無地、同じ光・姿勢・縮尺、正面・側面・背面、原本との対応記録 | 観察方法を継承。旧文書中の実装発注文は今回実行しない。見えていない角度を生成画像で補って採用扱いにしない。 |
| [原本と未確認箇所](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/4fc663488ed408c5f566ad4baba47644d3d55a86/docs/experience-design/sources.md) | 「同一人物IDに結び付く採用元画像・編集モデル・上着の版は現物未照合」の記録 | 人物同定の不足を保持。ファイル名が旧索引に載ることと、採用現物の取得証明を区別する。 |
| [人物の編集方針](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/4fc663488ed408c5f566ad4baba47644d3d55a86/docs/experience-design/people.md) | 骨格・肉付きの独立、身長変更時の接点、プレイヤーとNPCの共通定義 | 性別から筋肉・体格・性格を固定しない。外見の下書きや比較IDを住民IDとして発行しない。 |
| [採用条件](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/4fc663488ed408c5f566ad4baba47644d3d55a86/docs/experience-design/acceptance.md) | 詳細設計、見本採用、実装、実機採用の区別 | 原本が未照合でも独立した比較は進められる。静止画で接触動作・入力復帰・ゲーム内品質を合格にしない。 |
| [要素台帳](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/4fc663488ed408c5f566ad4baba47644d3d55a86/docs/elements/person.md) | 素体の輪郭、胸郭・背面、体格差、接点の観察対象 | 今回の比較と後続確認を結ぶ。台帳の観察条件を実施済み結果に読み替えない。 |
| [Minecraft Style Guide](https://blockbench.net/wiki/guides/minecraft-style-guide/) | Modeling / Texturingを参照 | 主要な形を立体、細部をテクスチャ。16モデル単位=1m、16px/mを今回の尺度とする。個別体格の数値は公式規定ではなく比較案。 |

ユーザーの今回の指示が作業範囲を定める。旧仕様に存在する数値・採用表現から、新01の身長・関節可動域・年齢別上限を自動確定しない。

## 2. 取得した旧R79の原本

原本の固定コミットは、別リポジトリ `minecraft-rp-ecosystem-v2` の `b163913e05f4edccda5716bb23ccce633d124ce0`。以下の3点を内容を変更せず `references/r79/` に保管した。ローカルのGit blob SHAが取得先のSHAと一致することを確認した。

| 現物 | 固定リンク | Git blob SHA | 状態 |
|---|---|---|---|
| 編集モデル | [character_reference.bbmodel](https://github.com/mereep11001zzz-sketch/minecraft-rp-ecosystem-v2/blob/b163913e05f4edccda5716bb23ccce633d124ce0/design_r7/physics_r79/char_fix/models/character_reference.bbmodel) | `7eb2ae2df4303cc304759035a6d9691978a5fe36` | 取得・JSON構造・6主要身体箱の数値を照合。今回のBlockbench実アプリ開閉は未実施。 |
| 寸法図 | [BP-CHAR-01.svg](https://github.com/mereep11001zzz-sketch/minecraft-rp-ecosystem-v2/blob/b163913e05f4edccda5716bb23ccce633d124ce0/design_r7/physics_r79/char_fix/blueprints/BP-CHAR-01.svg) | `3509f8a32775b5b2b923226334c497e636caf4e2` | 取得・記載寸法をモデルと照合。正面／側面の設計投影図であり、採用元の写真・実機画像ではない。 |
| 撮影条件 | [camera_manifest.json](https://github.com/mereep11001zzz-sketch/minecraft-rp-ecosystem-v2/blob/b163913e05f4edccda5716bb23ccce633d124ce0/design_r7/physics_r79/char_fix/renders/camera_manifest.json) | `dbd536a0141b98af38e284a6cf1e5b4f2565ddca` | 取得。`DESIGN_MODEL_RENDER_NOT_MINECRAFT` と明記。旧ビューの再現条件として保存。 |

編集モデルのSHA-256: `c9b1b9123168dc09e132843f07c296a4000ee4940dcedb0b2ee9e0df0666153d`。

### 旧資料内で確認できた人物・版の対応

[旧照合記録](https://github.com/mereep11001zzz-sketch/minecraft-rp-ecosystem-v2/blob/b163913e05f4edccda5716bb23ccce633d124ce0/design_r7/physics_r79/char_fix/character_reconciliation.md)と[旧出典表](https://github.com/mereep11001zzz-sketch/minecraft-rp-ecosystem-v2/blob/b163913e05f4edccda5716bb23ccce633d124ce0/design_r7/physics_r79/char_fix/source_provenance.json)を追加照合した。

| 識別子 | 旧資料が示す意味 | 新LifeRPとの対応 |
|---|---|---|
| `R79-CHAR-01` | 旧V2の照合・修正対象 | 新01-01とは別のID。 |
| `R79-CHAR-REF` | 単体見本のレビューinstance。取得モデルの要素名にも存在 | 新LifeRPの住民ID・採用人物との結合は未確認。 |
| `R77-HUMAN7-CROPPED` | 旧参照に使った静的表示定義 | 新しい身体定義IDとして登録・採用していない。 |
| `r79.box-correction.1` | 旧照合記録に記載されたレビュー資産版 | 取得bbmodel自体には独立したこの版フィールドがない。旧記録と固定コミットで追跡する。 |
| `resident0` / `resident1` / `resident2` | 旧街区 `R78-S01` のinstance | 旧街区内の識別子であり、新LifeRPの人物IDへの対応表はない。 |
| `crew` / `observer` | 旧船 `R78-S02`／旧境界 `R78-S03` のinstance | 同上。境界ON/OFFの同名は比較snapshotであり、新人物の追加ではない。 |

旧照合記録は `Blockbench` 実アプリでの開閉・再保存を `NOT_RUN`、今回のMinecraft実機起動も `NOT_RUN` としている。旧READMEも「実3Dモデルの設計レンダー」と明記している。旧静的検査のPASSを、アプリ検証・実機合格・新LifeRP美術採用へ転記しない。

### 採用元画像について分かった範囲

新LifeRPの `sources.md` と `01.0-natural-body.md` は、同一人物の採用元画像・編集原本・人物ID・採用版を未照合としている。今回の限定照合で、これを覆す新しい対応記録は見つからなかった。

[旧checkpoint](https://github.com/mereep11001zzz-sketch/minecraft-rp-ecosystem-v2/blob/acc4b8ac3a0d7ac444379f343674114e3d0cc810/qa/checkpoints/2026-11-25-box-actors.md)には、旧実機の [前・横・後ろ画像](https://github.com/mereep11001zzz-sketch/minecraft-rp-ecosystem-v2/blob/acc4b8ac3a0d7ac444379f343674114e3d0cc810/qa/checkpoints/images/box-turnaround.png) や比較画像への参照がある。ただし、本作業では画像本体を再取得・視覚照合しておらず、新LifeRPの採用元画像としての指定もない。旧checkpointに記載された「主参考」動画・補助静止画も、新LifeRPの同一人物を同定する資料とは認定していない。

## 3. R79モデルと寸法図の照合結果

変換は `16u=1m`。以下は**旧比較原本の観測値**で、新しい標準寸法ではない。

| 部位 | 取得モデルの寸法（幅×高さ×奥行、u） | m換算 | 旧寸法図との対応 |
|---|---|---|---|
| 頭本体 | 6.88×6.88×6.88 | 0.430×0.430×0.430 | 一致。 |
| 胴本体 | 6.88×10.32×3.44 | 0.430×0.645×0.215 | 一致。 |
| 左右の腕・脚（各） | 3.44×10.32×3.44 | 0.215×0.645×0.215 | 一致。 |
| 裸足底から頭本体上端 | 27.52 | 1.720 | 一致。頭本体4個分。 |
| 頭底と胴上端 | y=20.64で接する | 首の隙間0 | 一致。 |

モデル全体には30個のcube、9個のgroup、10個の埋込テクスチャがある。そのうち名前に `.body.` を持つ6箱が主要身体。顔・髪・服を含めた30cubeを「身体30部位」とは扱わない。髪の上端はy=27.92uで、身体の高さ27.52uとは異なる。新しい比較では髪・服を外した身体高を使う。

旧R79は正面を+Z側で読む構成で、顔部品は頭の+Z面に置かれている。旧正面カメラも+Z側から原点を見る。新しい原本の軸が異なる場合は対応表を用い、正面を取り違えない。

### 比較用に留める理由

- 旧図の `adopted six-box body` と旧照合記録の「採用」は、旧V2の当時の記録。現行新01の正本はR79を比較原本と指定している。
- 取得モデルの主要body面には、寸法の異なる面にも同じ32×32のUV範囲が付く。単色材なので見た目だけでは差が出にくいが、これを新01の16px/mの適合証拠には使えない。
- 旧checkpointは身体素材を1uあたり2画素と記載し、今回の16px/mとは異なる記録がある。旧アトラス仕様を新01へ自動継承しない。
- 旧単体の身体高1.72mは旧街区の比較尺度。旧runtimeの30/32/34uや、新しい全世代の標準高への決定ではない。
- 旧主要形は肘・膝の分割を持たない。新しい接触図に必要な仮支点は提案値であり、旧R79から採用済み関節を回収したとは記載しない。

## 4. 今回の新規見本の扱い

`N0`、`A1`～`A4`、`E1`～`E3`、`V1`～`V3`、`X1`～`X2`、`H1`～`H2`は、成人比較用の案ID。人物IDではない。今回の数値原本、生成モデル、図、寸法表の対応を追うために使用する。

新しい身体形状と寸法は提案。数値から作成した外部レンダーと生成 `.bbmodel` は **「Blockbench未確認」** と明記する。ファイル拡張子が `.bbmodel` であることやJSON構造検査の成功だけで、Blockbench実アプリでの表示・編集・再保存を合格としない。

今回比較できるのは、無地での輪郭、同一形状に対するテクスチャの寄与、同一尺度での成人寸法差、固定した椅子・取っ手との幾何的な関係。元の採用人物の再現度、可動域の妥当性、実ゲームでの接触、快適な操作距離、実機性能は別途確認する。

## 5. 未確認の範囲と、後から原本を合わせるための項目

| 未確認項目 | 現在の扱い | 後で必要な対応 |
|---|---|---|
| 新LifeRPの採用元画像と人物ID | 未同定 | 元画像の固定版、人物ID、画像と編集素体の対応、採用した部位・角度・日付を一組にする。 |
| 元画像に写らない背面・上面・奥行 | 未確認 | 原本の追加角度・編集データが得られるまで、今回の見本は提案のまま。 |
| 元素体の細部と新しい比率の一致 | 未照合 | 同じ姿勢・縮尺・光で元素体と新案を比較。見えた範囲だけを採用票へ記載。 |
| Blockbench実アプリ表示 | 未実施 | アプリ版・形式・原本ハッシュを記録して開き、全案の面・UV・階層・寸法を確認、再保存して開き直す。 |
| 身長の許容上下限・関節可動域 | 未決 | 今回の成人比較値を使って差を観察し、適用範囲を別途選ぶ。ゲーム共通値として凍結しない。 |
| 座位・把持の実接触 | 幾何比較のみ | 次の関節・接点の検討で、姿勢遷移と接触を確認。静止図から自然な着座・到達を合格にしない。 |

### 年齢差で後に独立比較する項目

成人の等倍縮小を年齢差の完成案にしない。年齢別の原本が揃った段階で、頭と身体の比率、胴と四肢の配分、肩幅・骨盤幅、手足の大きさ、目線高・到達範囲・座面との接点、立位での支持を別々に比較する。同じ年齢でも体格の幅を設け、年齢から筋肉量・性別表現・姿勢を一意に決めない。年齢区分、全世代の身体高、成長曲線、関節可動域は本冊では確定しない。

## 6. 採用状態

| 対象 | 状態 |
|---|---|
| 1ブロック=1m・16px/m、頭／胴／左右手足の主要形を保つ方針 | 今回のユーザー指定として固定。 |
| 旧R79のファイル同一性・主要身体寸法 | 本作業で照合済み。比較資料に限定。 |
| 新LifeRPの同一人物・採用原本の同定 | 未確認。 |
| 新成人15案と数値 | 提案・採用待ち。 |
| 旧地形、新01の01-02以降、MOD実装、Codex起動 | 本作業の対象外。採用状態を変更しない。 |

