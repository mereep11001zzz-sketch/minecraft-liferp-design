# 01-02｜肘・膝の外側の切り欠き

[新旧の同角度比較PNG](notch-comparison.png?raw=1) ／ [1頁PDF](notch-review.pdf) ／ [数値台帳](notch-audit.json) ／ [再現スクリプト](notch_check.py)

白丸の指摘は、二つの箱が完全に分離することではなく、曲げたときに外側の輪郭が関節で切り欠かれること。前回の箱同士の分離チェックはこの外観を合格と判定するものではない。

## 比較結果

前腕・すねの外側、接合面の端を軸にする。箱の形状・寸法・数は変えず、伸ばした0°の世界頂点は元のまま。部位の太さの差で生じる小さな段差は元からあるため残す。

- B-M2 v16と掌修正版B-F2の左右、肘・膝の8組。0〜90°を0.25°刻みで比較。
- 中央の支点のままでは、上腕／太もも側の外縁に対し、前腕／すね側の外縁が角度に応じて離れて切り欠きが開く。女性の90°で、肘0.905u、膝1.150uの回転面上の横ずれがあった。
- 外側案では前腕／すね側の外縁自体を支点に置くため動かない。8組とも回転で増える外縁の横ずれ0、隣接箱の分離0。今回の回転面では、反対側へ曲げた箱の角が上腕・太ももの外側の基準線まで突き出す例もなかった。これは角の投影と2箱の検査であり、腕全体・脚全体の干渉を判定したものではない。
- 90°での女性の手足側の位置は、中央支点の案より肘約1.28u、膝約1.63u変わる。旧ポーズや接地・把持の座標を再利用して合格にしない。深く曲げる角度、反対向き、ツイスト、胴や物との衝突は次の検証。

**状態：初回試験、外観採否待ち。** 肩・股関節などに一律適用せず、01-01原本と以前の比較PDFを上書きしない。次は全身で腕・脚の曲げを見て、特に深い角度と手首・足裏の動きの変化を確認する。

再現には [01-01の採用固定版](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/68c86e80f5b4fd36661e0265187010bf1b0293c3/docs/experience-design/design-person/01-01/adoption-accepted-01-01.md) にある [男性標準T](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/68c86e80f5b4fd36661e0265187010bf1b0293c3/docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v16/models/LifeRP_B-M2_open_plain_v16.bbmodel) と [女性の掌修正版T](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/blob/68c86e80f5b4fd36661e0265187010bf1b0293c3/docs/experience-design/design-person/01-01/adoption-final-candidates/models/hand-LifeRP_B-F2_open_plain_v17.bbmodel) を、試験コードの横に `M.bbmodel`、`F.bbmodel` として置く。Python、NumPy、SciPy、Pillow、PyMuPDF、Noto Sans CJKを使用。アプリ／ゲームのテストではない。
