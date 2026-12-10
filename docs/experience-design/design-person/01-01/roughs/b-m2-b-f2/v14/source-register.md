# v14の直接修正元

依頼指定点：[4753a39e51f23083652e498e6a3a8cefe7af59e2](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/4753a39e51f23083652e498e6a3a8cefe7af59e2)。

開始時のGitHub `main`：[538d232454dfb7b5f6742d596ea104a00684c9c2](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/538d232454dfb7b5f6742d596ea104a00684c9c2)。後続はv13の固定コミット再取得を記録した保存確認で、編集原本の形状変更はない。ローカル回収済みの同一checkoutから4無地原本を取り出し、記録されたSHAと照合した。

使用した原本は男女それぞれの `open_plain_v13` と `relaxed_down_plain_v13`。v13の検版済み23頁版と同じ原本を引き継ぎ、別の45頁草稿は使用しない。旧形状修正は重ねて適用しない。[ファイルとSHA-256](source-register.json)。

全非faceフィールド、箱座標・支点・回転・要素数・UUIDはv14の12表示ファイルで保持。[独立検査](proof/numeric-audit.json)。v13の64×64・端数UVは比較履歴として保持し、今回の版だけ48×96・整数UV・顔8×8へ変更した。
