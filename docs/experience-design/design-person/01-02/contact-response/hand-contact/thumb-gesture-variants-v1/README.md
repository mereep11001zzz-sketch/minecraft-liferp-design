# LifeRP 01-02｜親指の大きさと5つの動作

[前回の可動根元案](../thumb-root-adaptation-v1/README.md)は、小さいシルエットと不自然な回転のため不採用。全身の採用原本、掌と手首、4本指の形は上書きしない。

[女性の比較図](LifeRP-hand-gestures-F.png) ｜ [男性の比較図](LifeRP-hand-gestures-M.png)

- 親指は同じ2箱で、全長1.10T → 1.30T（約18%増）、根元幅は掌幅の31.9% → 37%（約16%増）、厚さ0.402T → 0.466T。Tは掌の厚み。
- 付け根は掌内部の点から回し、親指２箱の根元は掌に接続させる。開閉の片道では各角度を一方向に補間し、途中で向きを反転させない。先端は根元側について回り、独立した横ひねりを廃止。先端の屈曲だけ後から加える。
- パーから力を抜く、グー、つまみ姿勢、指差し、親指を立てる動作を同じ手で比較。各動作は元の開き手に戻る。男女それぞれの右手で各片道121点の箱形状を確認し、調べた手の接続で離れや意図しない食い込みは見つからなかった。
- つまみの指先端面の中心間距離は女性0.439u／男性0.504u。可動根元の前案より縮んだが、接触と保持が成立したとは扱わない。見た目の採否とMinecraft検証も未確定。

再現：`moves.py`、`gallery.py`、`sampler.py` とパラメーターJSONを、[hand-form-v1](../hand-form-v1/README.md)の `core.py`、`form.py`、`check.py`、`poses.json`、`source.json` と同じ場所に置く。Pillow・NumPy・SciPy・Noto Sans CJKを使い、`python gallery.py F` と `python gallery.py M`。判定の記録は `verified.txt`。
