# モデル原本からの描画

`render_models.py` は `.bbmodel` の各箱の from / to / origin / rotation、面別UV、内蔵PNGを直接読む。形状の描き足し・平滑化・形状の丸めは行わない。旧成人15案・棚卸し画像は入力にしない。

```sh
blender -b --python tools/render_models.py -- --input render-jobs.json --output figures --samples 8
```

入力は `{"jobs":[{"id":"M-standard","model_path":"保存モデルのリポジトリ内パス","pose":"measurement","views":["front","side","back","oblique","play2","play4","play8"]}]}`。`pose: "open"` はT姿勢用の横長画角にする。形状のデータは姿勢表示名から変更しない。

- 共通座標：上＋Y、正面−Z、1m＝16u、床Y＝0。
- 正投影：中心 `(0,16,0)`、縦36u、画像高900px、25px/u。通常600×900px、T姿勢1080×900px。個体別に自動拡大しない。
- 斜め：方向 `(0.65,0.12,-1)`。真横は＋X、背面は＋Z。
- 遠近：960×540px、水平画角70度。`play2/4/8`は対象のXZ位置から水平距離2/4/8m。カメラ高は25.6u＝1.6m、注視点は共通の `(0,16,0)`。水平距離を固定したまま見下ろす角度が変わる。実装済みのプレイヤーカメラではなく、プレイ距離の検査用に指定した観察条件。view辞書の`camera_y_u`・`center`・`direction`で別条件を明示できる。
- 2mでは人物が画面外へ出る場合がある。自動縮小はしない。切れた頂点数と投影外寸を記録する。
- すべての姿勢・個体で同じ3灯、ワールド強度、Cycles CPU、seed＝0、8 samples、無平滑化を使う。モデルの無地グレーは内蔵画像の値で、陰影はこの照明による。
- 正投影のPNGは透明背景。床の原点投影位置は各viewの`floor_origin_px`。図版側の基準線はこの値で置く。斜めでは足底の各頂点の投影が一致しないので、足元へ水平線を誤って移さない。
- 遠近図の床平面はY＝0の測定用背景。素体モデルの箱数に数えない。

`render-manifest.json` は入力モデルSHA-256、内蔵PNGハッシュ、実際のカメラ位置・角度・画像寸法・画角、描画画像ハッシュ、画面外の頂点数を記録する。`--resume` はモデルと描画条件とスクリプトのハッシュがすべて一致した画像だけを再利用する。

細部用view辞書は`name, direction, center, span, width, height, selected_names`を持つ。`selected_names`を与えた図は部品を非表示にした構造図であり、全身比較には使わない。原本ファイル自体は変更しない。
