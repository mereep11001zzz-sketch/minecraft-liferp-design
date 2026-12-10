# v14｜8×8の顔と透過レイヤー

これは表情と塗り分けの比較用原本。本番の顔・服の採用は未決定。

顔の正面は男女とも8×8px。男性の頭6×6×6u、女性の頭5.8×5.8×5.8uは変更していない。正面の既存面にテクスチャを合成し、表情用の箱や面は追加していない。

## そのまま描ける原本

| ファイル | 用途 |
|---|---|
| `face-blank-8x8.png` | 8×8の透明な描画用原紙 |
| `face-base-8x8.png` | 顔ベース。外周1pxを側面と同じ肌色にする |
| `eyes-8x8.png` | 目だけの透過原本 |
| `brows-8x8.png` | 眉だけの透過原本 |
| `mouth-8x8.png` | 口だけの透過原本 |
| `face-composite-8x8.png` | ベースと目・眉・口の合成結果 |
| `B-M2-*-atlas.png` / `B-F2-*-atlas.png` | 同じ原本を48×96の全身画像上の所定位置に置いた参照用画像 |
| `B-M2-test-clothes.png` / `B-F2-test-clothes.png` | 襟・袖口・裾のある試し塗り用の服だけを残した透過画像 |

`B-M2-face-base.png`などの男女別原本も同じ8×8サイズ。PNGの拡大やアンチエイリアスを行わず、1px鉛筆で描く。原点は左上、x・yとも0〜7。外周に眉・目・口のピクセルを置いていないため、顔と側面の接合には同じ肌色が残る。

## 編集原本内のレイヤー

各 `.bbmodel` の3番目のテクスチャ（index 2、painted）に、Blockbenchのネイティブなピクセルレイヤーとして保存した。下から `body-base`、`test-clothes`、`face-base`、`eyes`、`brows`、`mouth` の順。`body-base`と`test-clothes`は48×96・offset `[0,0]`。顔の4レイヤーは実画像8×8・offset `[8,8]`・scale `[1,1]`であり、全レイヤーが同じ8×8格子に重なる。

レイヤーは `type: pixel_layer`、`opacity: 100`、`blend_mode: default`、PNGは `data_url` に内蔵。対応する全身テクスチャの `source` は同じレイヤーを合成した48×96のPNG。全レイヤーと外部原本の対応・位置・SHA-256は [manifest.json](manifest.json) に記録した。

### 編集する入口

1. [編集原本一覧](../models/README.md) の男女それぞれの `painted` 原本を開く。3番目の `painted-48x96.png` が試し塗りのテクスチャ。
2. 顔を直すときはレイヤー一覧で `eyes`、`brows`、`mouth` を選ぶ。各レイヤーの実画像は8×8。画像全体の大きさやoffsetを変更せず、1px単位で編集する。
3. 服の色や境目は `test-clothes`、肌は `body-base` と `face-base` で編集する。顔の肌を変える場合は側面との色も合わせる。
4. 編集後はレイヤーを保持した `.bbmodel` を保存する。合成PNGだけを書き出した場合は、目・眉・口が独立した編集原本にはならない。

顔のベースと3枚の特徴レイヤーが使う全身側の範囲はx=8〜15、y=8〜15。UV境界座標では `[8,8,16,16]`。透過は0または255で、ぼかしや半透明の輪郭は今回の試し塗りに使っていない。

正面と側面の画素密度は異なる。男性は正面8px/6u、側面6px/6u、女性は正面8px/5.8u、側面6px/5.8u。外周の色は合わせられるが、8行と6行のチェック柄を1対1で一致させることはできない。この密度差を顔正面だけの意図的な例外として扱い、側面の顔模様への延長はしない。

## 形式の出典

[Blockbench v5.2.4・TextureLayer](https://github.com/JannisX11/blockbench/blob/a9603c8f144de07ef2fad03102fe0ef648ff014e/js/texturing/layers.ts) と [Textureのレイヤー保存・合成](https://github.com/JannisX11/blockbench/blob/a9603c8f144de07ef2fad03102fe0ef648ff014e/js/texturing/textures.js) の実装を参照。比較資料の検証方法と結果は [原本検証記録](../proof/blockbench-compatibility.json) を参照。

検証では、固定した公式ソースのレイヤー読込・保存・合成メソッドを、実際のCanvas描画処理が動く検査環境で実行した。12原本すべてについて、内蔵合成PNGとの画素一致、ネイティブ形式の保存後の再読込、目・眉・口の表示切替、各レイヤーへの1px編集と復元を確認した。1px編集は想定した顔の1画素だけを変え、別の面へ色を出さなかった。

これはネイティブメソッドを実行した検証であり、BlockbenchアプリのGUI全体を起動してファイルを操作した確認ではない。再実行用の [verify_blockbench_layers.cjs](../tools/verify_blockbench_layers.cjs) と、参照ソースの固定URL・Git blob・SHA-256を検証記録に残した。造形、整数UV、画素密度の区別と拡張時の扱いは [共通ルール](../common-uv-rules.md) に従う。
