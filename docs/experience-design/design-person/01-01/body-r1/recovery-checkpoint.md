# BODY-R1｜接続切れからの再開記録

2026-12-11 JST。再開点 `7fe3635ce96db3f743768e6eb87127bd74962722` の56ケース・寸法表・検査記録を保持し、前の環境に残った図版・組版元・44頁PDFを回収した。[回収記録](proof/recovery-record.json)。

現状は **設計内容と図の照合、82図版・44頁PDFの全頁検版、4入口の更新、GitHub保存と固定版からの再取得まで完了**。成果本体の保存点は `5ba6b9af4c26aaf9858ffacb151005c5c5f18d7a`。178編集原本・基準原本4点・PDF44頁を取り直し、同一性と読込みを確認した。[再取得記録](proof/fixed-commit-reopen.json)。モデル・寸法表・元描画は再生成していない。PDFの刊行状態と固定版再取得は[刊行記録](publication-audit.md)を正本とする。

再開するときは `main` の後続保存を確認し、[本版の索引](README.md)・[刊行記録](publication-audit.md)を読む。PDFハッシュ `924b9e7d9cc9661d00d78c21707f10c4be32cc314a5021153a6af2abdaacd3df` と[全頁記録](proof/pdf-visual-review.json)が一致していれば、図版やPDFを作り直さない。保存済みの場合は、ユーザーの追加指示・正式レビュー結果から続ける。

入力は[出典台帳](data/source-register.json)の男性v16・女性v17の4原本。旧成人15案や10頁棚卸しへ戻らない。01-02・肌・服・実装・Codex起動・採用の代行へ自動で進めない。
