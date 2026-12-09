# 新01-01｜素体と体格差

**成人の比較提案。採用未判定。** 新01「人体・内面・全身動作」のうち01-01だけを扱う。旧地形の `design-01/`、新01-02〜01-09、本番MODには変更を加えない。

- 出発版：[4fc6634](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/4fc663488ed408c5f566ad4baba47644d3d55a86)。作業開始時に対象ブランチと同一で、後続保存なしを照合。
- 正本：[新01の範囲](../../phase-01-person.md)、[旧01.0の照合手順](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/specs/01.0-natural-body.md)。
- この冊子の定義：[設計と判定条件](design.md)。出典と採用範囲は `source-audit.md` に記録する。
- 保存先：`docs/experience-design/design-person/01-01/`。旧地形資料と別に管理する。

## 現在の状態

成人15案の数値・30編集モデル・30テクスチャと検査・生成ツールを旧保存点 `5e27f26` から回収した。[回収記録](recovery-checkpoint.md) ／ [ファイル照合表](recovery-manifest.json)。比較画像と30頁PDF・組版元も前の環境で確認できた。次はそれらの回収保存と全頁再検版。すべて比較提案であり、採用済み人物やゲーム共通寸法を表さない。

- [成人15案の数値原本](candidates.json) ／ [カメラ条件](cameras.json) ／ [接点測定](contact-metrics.json)
- [編集モデル](models/) ／ [テクスチャ](textures/) ／ [検査記録](geometry-checks.json) ／ [再現手順](tools/MODEL_README.md)

## 原本の扱い

`references/r79/` は旧V2の比較原本を取得したまま保存したもの。取得時のGit blob SHAを照合済み。旧資料の「adopted」表記は旧プロジェクトの履歴であり、新LifeRPの人物ID・採用元画像・素体版が対応した証拠ではない。

新見本は数値から作る設計用3Dと編集データ。実際のBlockbenchで開いていないものは **Blockbench未確認** と明記する。外部レンダリング・JSON整合・PDF検版を、Blockbench確認やゲーム内合格に読み替えない。

## 再開時

1. 新リポジトリ `minecraft-liferp-design/main` の最新保存を確認し、このディレクトリの原本・図・組版・刊行記録を優先する。
2. 比較案のID・版・形状ハッシュと頁索引を照合する。保存済みの原本・図は再作成しない。
3. 未保存・未確認の工程だけを続ける。ユーザーの採否は部位・視点・条件ごとに別記録する。
