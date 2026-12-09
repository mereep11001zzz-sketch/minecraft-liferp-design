# 設定画の描画元

このツールは部品の数値定義から2D設定画を出力する。本番Blockbenchモデル、メッシュ、リグ、MODデータは出力しない。

## 実行

Python 3、NumPy、Pillow、Noto Sans CJK JP Regular/Boldが必要。フォントの配置場所は`draw_sheets.py`冒頭の`FONT`と`BOLD`で指定する。

```bash
python tools/audit_geometry.py
python tools/draw_sheets.py
```

実行ディレクトリに依存せず、スクリプトの親にある`geometry.json`を読む。最終納品には検図済みPNGを含むため、レビュー時に再描画は不要。

`draw_sheets.py --only M1`などで個別の表示調整もできる。ただしその場合`layout-check.json`は当該実行分の記録になる。全画像の検版記録を更新する際は引数なしで7枚を出力して確認する。

## 形と表示

- 平行な視線と各直方体の交差から見える表面を算出する。胸箱では視線を支点まわりの逆変換で箱の局所座標へ移して判定する。
- 正面、左側面、背面は固定した座標軸に投影する。輪郭を視点ごとに描き直さない。
- 完成図は同じ表面配色と照明。構造図は同じ位置の部品を色分けし、外枠を重ねる。側面の腕は透視、背面の胸箱は破線。
- 補助の斜め図は平行投影の傾いたカメラを使用する。三面の寸法確認を斜め図で代用しない。
- 表・寸法線・胸の回転後の座標も、同じJSONの値から生成する。

再現用の座標正本は [geometry.json](../geometry.json)、転記表は [parts.csv](../parts.csv)、手順と全パーツの数値は [structure.md](../structure.md) を参照。
