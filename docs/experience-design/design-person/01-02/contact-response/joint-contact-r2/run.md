# J2　再計測

起点593211520a33f32e1b134966523cf7dcb409b449。Windows 11、Python 3.12.10、Blockbench 5.2.4、RTX 2070 SUPER。標準原本は rig.py の SRC に固定した B-F2 v17 掌修正と B-M2 v16。01-01 を含むチェックアウトでこのディレクトリから実行する。ゲームのビルドはない。出力は同名を置き換えるので比較時は別の作業コピーを使う。

~~~powershell
py -3.12 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
$env:OPENBLAS_NUM_THREADS = '1'
foreach ($script in 'rig','edit','gates','limits','outline','series','follow','audit') {
  .venv/Scripts/python.exe "$script.py"
  if ($LASTEXITCODE -ne 0) { throw $script }
}
.venv/Scripts/python.exe replay.py F-std example.csv --fixed-feet
.venv/Scripts/python.exe film.py all
.venv/Scripts/python.exe compare.py
.venv/Scripts/python.exe check_video.py
~~~

- 新しい回転は example.csv と同じ秒列、axes.csv の joint.axis を使う。例の先頭・末尾は0秒と1.4秒。0始まりで単調増加、指定軸は度、未指定軸は基準姿勢。単軸の符号は設計書参照。両足固定では足底四隅を初期位置に照合。非ゼロ終了時は events の最初の時間・対を調べ、入力を縮めて全区間を再計算する。補間は線形、240 Hz と元キーの和集合。複合入力は軸表の個別上限に加え実際の箱を判定する。任意の物や支持脚が変わる試験は motion.py に追加し、Audit.inspect と専用の保持・荷重・接地規則を通す。
- gates は0.5°刻みの往復と陰性対照、follow は制限後の再入力と前腕、limits は固定目標の肘と膝の比較、outline は断面、series は240 Hzの全身と局所。単独で再現する例は python -c "from series import job; print(job(('F-std','cup',1,False)))"。左右は1 / −1。trials.json の track は標本番号と対象中心。各区間の全標本で計測し、開始・中間・終端と境界付近を抜粋する。全時系列の箱は motion(Rig(model),case,side,np.arange(601)/240,fast) の第1戻り値。CSVの行に対応する case を使う。
- audit は物理試験。python -c "from audit import physics; print(physics(('F-std','ledge',1)))" で後方段差を再計算。models のXMLは女性標準右側の初期構成。傾き・初速・制限・接触補正は fall.py を併用する。補正なしとの比較は guard=False。接触時刻は物理接触制約の初回有効時刻。接触余白を含み、画面上の衝突より先になることがある。時間積分の差で長い転倒の終点は変わり得る。
- before.json は前段の不合格記録。再現時は旧入力の股62°、膝116°または観測窓5秒に限って比較する。negative.json は破綻7件、挙上前取消、カップ途中の設定を一時ファイルから復元して再演算した中心差。ゲームの保存再開は未確認。
- Blockbenchで models/*.bbmodel を開き、別名保存、閉じる、別名のほうを再読込。各面のUV、箱UUID、テクスチャ画素、ワールド頂点を照合し、原本へ上書きしない。blockbench.json に原本と別名保存のSHA-256、比較結果。画像は images/J2-*.png。モデルはリグ付き静止原本。運動編集は motion.py、grip.py、fall.py で行う。
- 動画と図は Meiryo、OpenGL 3.3 を使用。物理と同じ三次元の箱に識別色を付け、カメラを固定する。音声なし。check_video は両方の全フレームを復号し同一順序を照合する。映像の自然さや実機合格は自動判定しない。
