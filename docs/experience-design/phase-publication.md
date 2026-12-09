# LifeRP｜全フェーズの仕様・PDF・進捗を同じ版に揃える

[現行フェーズ順](phase-sequence.md)の全設計01〜26・実装01〜05に適用する共通ルール。PDFはフェーズの現行状態を確認する資料。書き出せたこと、仕様を採用したこと、実機で通ったことを同じ意味にしない。

## 変更ごとの進め方

1. **変更を正本に記録する。** 変更した要素・採否・原本版・変更前後・理由を記録。フェーズ番号を変えても旧IDと過去の判断を残す。既決・提案・取り下げを区別する。
2. **例外なく全フェーズを照合する。** 仕様の依存先だけでなく、PDFの本文・図・参照・比較条件、モデル・テクスチャ・動画、他冊の背景や転載画像、実装の前提と受入条件も調べる。各フェーズを「改訂が必要／差し替えが必要／変更の影響なし／未照合」のいずれかにし、影響なしにも理由を残す。共通基準が変わる場合は全冊をその基準で再照合する。
3. **影響がある箇所を同じ原本から直す。** 変更先すべての正本・比較図・PDF・索引・進捗をそろえる。影響なしと照合済みの冊は、同じファイルを現行版から参照してよい。影響のある冊を旧版のまま「最新」とは表示しない。
4. **公開前に検版する。** 使用した原本の版、書き出したPDF、参照リンクと該当ページを照合し、書き出したPDFの全頁を描画して読む。図の欠落・古い背景・項目の引き継ぎ漏れがないかを確認する。PDFだけ更新して仕様や進捗が前の状態なら未反映。共通の画面判断は [全景レビュールール](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/whole-frame-review.md) に従う。
5. **更新点はGitHubの一つの確定版から開けるようにする。** 保存点ごとに、フェーズ／変更された要素／使用した原本版／PDF版・頁／影響確認／設計の採否／実機の確認範囲／未確認・次の一手をそろえる。作業中のPDFは最新版と混同せず「更新待ち」と明記し、直近の確認済み版を比較用として開けるようにする。未照合や未反映が一つでも残るなら、全体更新を完了扱いにしない。

| 記録欄 | 意味 |
|---|---|
| 資料の状態 | 未着手／更新中／検版済み／過去の比較。設計採否とは別。 |
| 設計の採否 | 候補／部分採用／採用／差戻し。対象・条件・根拠を記録。 |
| 実機の状態 | 未実施／部分確認／合格。JAR・場所・設定と試せた範囲を記録。 |

## 変更の波及例：新14（旧設計01）の地形・素材

新14で掘削・回収・埋め戻し後の地面や足場を変更する場合、新03の素材・資源、新12の加工・施工・修復、新25の採取との間で、素材の種類・量・所在を照合する。新15の岸の立点、新17の地表と植生接地、新26の保存・復帰、実装の関連受入条件も確認する。同じ岩棚・土・樹木が別の冊の背景にある場合はそこも差し替える。上記は確認を始める対象で、それ以外を調べなくてよいという意味ではない。

## 現在の状態

- 進行順は人体から始める26フェーズへ改訂。[前の31順との担当対応](phase-sequence.md#previous-order-map)を掲載。順序・入口のみ更新。既存の番号を含むPDF、原本、詳細台帳、比較条件・実装受入の全件移管はまだ実施していない。

- 2026-12-10・刊行完了：旧設計01の[検版済み64頁PDF](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/275ee748df0e246d8cbbdfe3327de1bdecd5387b/docs/experience-design/design-01/review.pdf)を変更せず保存し、固定版から再取得して64頁・SHA-256一致を確認。[刊行監査](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-01/publication-audit.md) ／ [再取得の証拠](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-01/proof/publication-verification.json)。設計採用・実機・他冊の未反映は従来の状態を維持する。
- [現行のフェーズ順](phase-sequence.md)は反映済み。旧設計01の[旧資料索引](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/phase-01-source-index.md)の整理と、現在の[P01-R2比較資料](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-01/README.md)を区別する。R2は設計候補で、採用確定ではない。
- [旧30冊の固定版・検版記録](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/rebaseline/progress.md)は旧構成の比較資料。現行26フェーズの最新版一式ではない。個別の旧採用記録は継承するが、旧冊の完成表示を新構成の進行度に流用しない。
- 2026-12-10・刊行前の履歴：`9b9851a`から、保存済みR1/R2と回収した64頁組版を引き継いで設計01のP01-R2比較資料を検版中。[全31+5の影響表](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-01/phase-impact.md)では保存済みUV差分と、従来の地形再設計から残る後続26設計行・実装5セットの更新待ちを区別する。旧39冊は比較履歴として保持。01の全頁描画・保存後再取得が済んだ固定版を[刊行記録](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/331593bb841b015bcc249a1de96d0fb460a58c5b/docs/experience-design/design-01/publication-audit.md)へ追記する。他冊の未反映を完了とは扱わない。

## READMEと進捗の更新

- GitHubのルートREADMEを入口とする。設計、原本、図、PDF、採否、検証範囲のいずれかが変わったら、同じコミットでルートREADMEの現在地・次の作業、進捗表の該当行、担当フェーズの索引を更新する。
- READMEと進捗表には実在するファイルをリンクする。未保存は「未保存」、旧版は「比較用」、版合わせ中は「更新待ち」。レビューに回すPDFと編集原本は同じ保存点から開けることを確認し、固定リンクを報告する。
- READMEに詳細仕様を二重記載しない。変更履歴と判断根拠は担当フェーズの正本に置く。未採用の設計を実装に渡さない。
