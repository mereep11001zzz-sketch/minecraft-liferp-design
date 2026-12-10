# LifeRP 設計

Minecraft向けLifeRPの新しい設計正本。01「人体・内面・全身動作」から26まで、世界でプレイヤーや住民が体験する要素を順に設計する。旧リポジトリのMODや設計履歴は変更しない。

## 現在地と次の作業

**01-01：直前のレビュー版v11を引き継ぐ、採用前の最終レビュー反映版v12。** 男女とも胴を下から1.0u短くし、腰を1.0u上げ、太ももを付け根側へ1.0u伸ばす。膝・すね・足裏・全高は保持。胴と腰の幅・奥行きに段差を付け、女性胸は胸郭幅6.4uの半分に当たる各3.2u立方体へ。腕は肩・手首を保持した関節間50：50とし、男女別の太さと太化済みの手を引き継ぐ。

[v12比較PDF（A3縦15頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v12/review.pdf)は **2頁（男性全身）→3頁（女性全身）**から。4・5頁は黒輪郭、6・7頁は男女の胴・腰・太もも、8頁は女性胸、9・10頁は男女の腕、11・12頁は左右の開き手、13・14頁は実寸法、15頁は原本と確認範囲。

[設計書・変更寸法](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v12/design.md) ／ [版別索引・4編集原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [今回の統合指示](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v12/request.md)。旧指示の脚48：52、胸の小型化、腰と太ももの奥行き一致はv12に適用しない。

v12は編集原本4点・図版12枚・比較PDF15頁。4原本の静止形状・保持条件を独立確認し、図版12枚とPDF全15頁の目視検版を完了した。資料保存点 `4fa7ea3` の全47ファイルをGitHubから独立取得し、保存前とのハッシュ一致、4原本・12図版の読込、PDF全15頁の再描画一致を確認した。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v12/publication-audit.md)。

修正元は作業開始時のGitHub `main`、`a975d880d90d763bf01179d1d96b00afae0843ad` のv11原本4点。資料保存点 `1dde281166e7c8d19a17de320b2a771f898b412f` と同じ原本である。[修正元と照合記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v12/source-register.md)。

### v11の比較履歴

以下はv11当時の記録。現在の寸法・比率・採用状態は上のv12を参照する。

**01-01：直前のレビュー版v10を引き継ぐ、採用前の統合修正版v11。** 男女とも太ももを保持して腰だけを小さくし、女性胸の前への出幅を減らす。肩位置、腕脚の長さ配分、上腕の細化、男性の前腕と指の太化、女性のくびれ弱化は反映済みのため維持する。

[v11比較PDF（A3縦14頁）](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/review.pdf)は **2頁（男性全身）→3頁（女性全身）**から。4・5頁は黒輪郭、6・7頁は左右の開き手の保持確認、8頁は女性の胸・胴・腰、9頁は男性の腕の保持確認、10頁は男性の腰と太ももの接合、11頁は女性の同接合、12・13頁は男性／女性の寸法、14頁は編集原本と確認範囲。

全身は腕を下ろした正面・真横・斜め前のv10/v11を、同じ縮尺・床線・照明で比較する。男性の腰は5.9×1.5×2.8→5.5×1.5×2.4u、女性は5.7×1.5×2.6→5.3×1.5×2.2u。太ももはv10の全要素を固定し、腰との段差を残す。女性胸は2.1u立方体とX=-35°を保ち、箱と支点をZ方向に+0.8u移動して胸郭への納まりを調整する。[設計書・変更寸法](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/design.md) ／ [版別索引・4編集原本](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/README.md) ／ [統合指示](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/request.md)。

v11は原本4点・図版11枚・PDF14頁。独立数値確認468項目・失敗0、図版11枚とPDF全14頁の目視検版を完了。資料保存点 `1dde281` の全41ファイルをGitHubから独立取得し、全バイトとPDF全14頁の再描画結果が一致。Blockbenchアプリ実開き・可動確認・採用確定は未実施。 [刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/publication-audit.md)。

作業開始時のGitHub `main` は `61f2b4157f65b115e97ca88641de1cfca6c350f1`。直接のv10原本は資料保存点 `5ef55fee2f1766735a35f7d668ff71ba01552270` と同一。v08 Bからの後続修正を引き継ぎ、二重に適用しない。[修正元と照合記録](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v11/source-register.md)。

### v10と以前の比較履歴

[v10](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/design.md)ではv09から腰・指・腕、女性胸と胴幅を調整した。原本4点の独立数値確認496項目・失敗0、図版10枚・PDF全13頁検版と、保存点 `5ef55fe` の39ファイル再取得を確認した履歴を保持する。[v10刊行監査](docs/experience-design/design-person/01-01/roughs/b-m2-b-f2/v10/publication-audit.md)。当時の太もも外面を腰に合わせる変更は、今回の腰だけを縮小する条件とは区別する。v10以前の原本・図・PDFと[従来の成人15案・30頁PDF](docs/experience-design/design-person/01-01/review.pdf)は比較履歴として保持する。

## 資料

- [26設計フェーズの順番・範囲・旧番号との対応](docs/experience-design/phase-sequence.md)
- [全フェーズの進捗・PDF索引](docs/experience-design/progress.md)
- [設計01の正本](docs/experience-design/phase-01-person.md) ／ [01-01の原本と再開手順](docs/experience-design/design-person/01-01/README.md)
- [仕様・PDF・READMEを同じコミットで更新するルール](docs/experience-design/phase-publication.md)

旧実装と過去のレビューは [旧リポジトリ](https://github.com/mereep11001zzz-sketch/minecraft-liferp) に保持。引き継ぎ元は [`331593b`](https://github.com/mereep11001zzz-sketch/minecraft-liferp/commit/331593bb841b015bcc249a1de96d0fb460a58c5b)。旧01「地形・地表・歩行」は新14から参照し、新01の人体とは混ぜない。

設計・比較・レビューを先に進める。Codexが実装に使うのは、対象設計が採用され、原本・仕様・受入条件がGitHubから開けるようになってから。
