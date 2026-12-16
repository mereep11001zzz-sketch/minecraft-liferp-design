# J3　編集と再試験

2bf125d を起点に、GitHubの J2 履歴をそのまま参照する。01-01のT姿勢、J2の Python と J3 を同じ相対配置で開く。実行環境は Windows 11、Python 3.12.10、OpenGL 3.3以上、Windowsのメイリオ（meiryo.ttc と meiryob.ttc）。今回の描画は GeForce RTX 2070 SUPER。出力は同名置換のため、再計測には作業用コピーを使う。

~~~powershell
py -3.12 -m venv .venv
.venv/Scripts/python.exe -m pip install -r ../joint-contact-r2/requirements.txt
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONUTF8='1'
foreach ($job in 'editor','suite','impact','regression') {
    .venv/Scripts/python.exe "$job.py"
    if ($LASTEXITCODE -ne 0) { throw $job }
}
.venv/Scripts/python.exe screen.py all
.venv/Scripts/python.exe matched.py all
.venv/Scripts/python.exe check.py
.venv/Scripts/python.exe sensitivity.py
~~~

- **原本**　models の J3-F-std は右、J3-M-std は左。close 1.70秒、keep 2.625秒、release 3.00秒、press 1.55秒、step 1.55秒、breath 1.70秒。Blockbench 5.2.4で個別に開く、別名保存、閉じて保存先を再読込。元ファイルは保持する。箱UUID・面UV・テクスチャ画素、ワールド頂点の各成分、姿勢計算と再読込の頂点距離を別に照合。カップの編集箱は衝突外形。動画はその外形に5枚の壁と底を割り当てる。実際に軌道を変更する編集元は lab.py、body.py、controller.py、impact.py。
- **単独再試験**　例は python -c "from suite import test; print(test(('F-std','keep',1)))"。左右は1と−1。各モデルキーは F/M に -std、-lean、-thick、-long、-short を付ける。試験名は body.json の k。trial の第3戻り値に全箱の各標本、次に判定器、明細、局所回転、並進が入る。台帳の再現欄に関数名を記載した。
- **物理**　例は python -c "from impact import score; print(score(('F-std','ledge',1)))"。XMLは女性標準右側の初期構成。先行制御と復帰、足先補正を再現するにはスクリプトを併用。浮動小数点やソルバー差は接触順、停止時刻に影響する。転倒の contacts と limitTime は物理移行を0とした秒。先行制御を含む映像では1秒を加算する。
- **新しい試験**　body.py の actions に関数を追加し、同じ試験時間、素体、物、カメラで旧案と並べる。入力を変更した場合は最初の干渉に加え、戻りと直前合格例を再評価する。数値合格でも見て破綻するなら差し戻す。比較のための動作で、ゲームのモーションデータには使わない。
- **映像**　screen.py の plan が時刻とモデルを決める。カップの拡大は接触時の固定カメラ、胸は胸郭基準、その他の手元は手に追従する平行移動。各欄の全身視点は固定。机に触れる部分と支柱を分け、接触箱は天板・台上面で検査する。支柱は位置の目印で衝突対象外。等速60 fps、半速30 fps相当。両版の全フレームをデコードし、表示順のフレームMD5列のSHA-256を比較。check.py は一時ディレクトリに標本画像を作る。手と腕の抜粋は先頭23.40秒、半速46.80秒まで。
- **判定根拠**　body.json、falling.json、matched.json に全行の検査結果を保存。干渉等の events は空配列なら当該検査に該当なし。未計測項目は合格としない。negative.json の再開は設定を保存し試験を再演算した位置・回転差。ゲームのセーブ・再参加は確認外。
