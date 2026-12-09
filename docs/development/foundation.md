# LifeRP 配布 JAR のビルドと起動確認

対象は開発土台 00-01（`e-8868ef1715`）と 00-02（`e-f8149a9bf5`）。採用単位は `liferp` がクライアントと専用サーバーの両方で読み込まれ、新規ワールドを保存して再接続できること。設計見本の採用とけーくんのプレイ採用は別途記録する。

| 対象 | 固定値 |
| --- | --- |
| 設計リポジトリの出発点 | [main の 560c505920f5aec769d1f10bc51f495851fe71e9](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/560c505920f5aec769d1f10bc51f495851fe71e9) |
| 旧実装の比較元 | [R4.2 の 8343ebce9e7836b3aa4ff1eaee783b19aa2eb148](https://github.com/mereep11001zzz-sketch/minecraft-liferp/tree/8343ebce9e7836b3aa4ff1eaee783b19aa2eb148) |
| 実行環境 | Minecraft Java Edition 26.1.2、NeoForge 26.1.2.130、JDK 25 |
| ビルド | Gradle 9.2.1、`net.neoforged.moddev` 2.0.149 |
| 配布物 | `liferp-0.1.0.jar`、MOD ID `liferp`、バージョン `0.1.0` |

R4.2 は Gradle 9.2.1 の ZIP を 8.14 系の Wrapper JAR で取得していた。この土台は起動スクリプトと Wrapper JAR を Gradle 9.2.1 公式版にそろえた。Wrapper JAR の SHA-256 は `423cb469ccc0ecc31f0e4e1c309976198ccb734cdcbb7029d4bda0f18f57e8d9`、配布 ZIP は `72f44c9f8ebcb1af43838f45ee5c4aa9c5444898b3468ab3f4af7b6076c5bc3f`。[R4.2 のビルド](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/8343ebce9e7836b3aa4ff1eaee783b19aa2eb148/build.gradle) ／ [R4.2 の MOD 記述](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/8343ebce9e7836b3aa4ff1eaee783b19aa2eb148/src/main/resources/META-INF/neoforge.mods.toml) ／ [Gradle 公式チェックサム](https://gradle.org/release-checksums/#v9.2.1)

## 新規チェックアウトからビルドする

JDK 25 と Git を用意する。以下は空の作業先を使う Linux の例。`REV` には再現したい PR の検証対象コミット SHA を入れる。依存物はネットワークから取得する。公開ランナーによる Maven Central の HTTP 429 を受け、Central のライブラリと Gradle プラグインの推移依存には Google が公開するミラーを先に照会する。[ミラーの提供元](https://docs.cloud.google.com/docs/buildpacks/java#hosted_maven_central_mirror) [Temurin JDK 25](https://adoptium.net/temurin/releases/?version=25)

```bash
read -r -p '検証対象コミットの完全な SHA: ' REV
workdir=$(mktemp -d)
cd "$workdir"
git clone --filter=blob:none --no-checkout https://github.com/mereep11001zzz-sketch/minecraft-liferp-design.git source
cd source
git fetch --depth=1 origin "$REV"
git checkout --detach "$REV"
git rev-parse HEAD
export GRADLE_USER_HOME="$(mktemp -d)"
java -version
./gradlew --no-daemon clean test build
sha256sum build/libs/liferp-0.1.0.jar
```

`test` は配布 JAR 内のクラスと TOML を開き、MOD ID・版、Minecraft・NeoForge の版と適用先を照合する。メタデータを欠くテスト用 JAR の拒否も確認する。テスト報告は `build/reports/tests/test/index.html`。Windows でビルドするときは JDK 25 で `.\gradlew.bat --no-daemon clean test build` を実行する。

## クラウドで再現する

PR の **Checks → LifeRP foundation** から該当コミットの実行を開く。通常の PR はビルドとタイトル表示まで検査する。このリポジトリ内の PR でサーバー運用者が EULA に同意して本文に `[x] Disposable server EULA accepted` と記載した場合、使い捨て専用サーバーへの接続まで検査する。手動実行は **Actions → LifeRP foundation → Run workflow** で対象ブランチを選び、同意した実行に限り `eula` を有効にする。PR 本文に後から同意を記入する場合は、その後の新しいコミットまたは PR の再オープンで検査を起動する。手動起動にはワークフローの default branch への登録とリポジトリへの書き込み権限が必要。PR 作成と GitHub-hosted runner の利用には対象リポジトリで GitHub Actions が有効であることが必要。[ワークフロー](../../.github/workflows/foundation.yml) ／ [Minecraft EULA](https://www.minecraft.net/eula)

Linux で同じ検査を行うには、ワークフローと同じ JDK 25、Python 3.11 以降、Xvfb・Mesa のソフトウェア OpenGL、Openbox、wmctrl、xdotool、Tesseract の英語データ、FFmpeg を用意する。CI のセットアップでクライアントのランタイムを用意し、同じ仮想ディスプレイを開いて実行する。ゲームとローダーは実行環境で公式配布元から取得する。検証用クライアントは ModDevGradle の標準開発プロフィールを使用し、LifeRP のソースを持たない独立プロジェクトで用意する。Java を別プロセスで起動して、一時ディレクトリの `mods/` から配布 JAR を読む。専用サーバーは NeoForge の公式インストーラーで構築する。スクリプトはリポジトリ直下から起動し、各検査には新しい作業先と `evidence/` を使う。

```bash
./gradlew -p verification/client --no-daemon --max-workers=2 -Dorg.gradle.jvmargs=-Xmx2g prepareIsolatedClient
# 専用サーバーも試す回は、規約を確認した運用者が次の環境変数を設定する。
# export LIFERP_ACCEPT_EULA=true
LIBGL_ALWAYS_SOFTWARE=1 ALSOFT_DRIVERS=null \
  xvfb-run -a -s '-screen 0 854x480x24 +extension GLX' \
  bash -euc 'openbox >/dev/null 2>&1 & python3 ci/verify.py'
```

今回の比較では GitHub-hosted runner が Xvfb と llvmpipe で OpenGL 4.5 のコンテキストを生成できた。Codex Cloud はこのチャットに実行器が接続されておらず、同じ描画試験は未実施。実際のゲーム画面と接続結果は、配布 JAR を入れた回の証拠で判定する。[Actions の描画事前試験](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/actions/runs/48425070728/job/148736356666) ／ [R4.2 の撮影環境](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/8343ebce9e7836b3aa4ff1eaee783b19aa2eb148/.github/workflows/futaiwa-capture-host.yml) ／ [R4.2 の起動試験](https://github.com/mereep11001zzz-sketch/minecraft-liferp/blob/8343ebce9e7836b3aa4ff1eaee783b19aa2eb148/.github/workflows/futaiwa-r42-play.yml)

### 証拠と合格条件

実行ページの **Artifacts** にある `liferp-0.1.0` が配布物、`foundation-evidence` がログ・画像などの検証記録。保存期間は最長 90 日。成功した撮影の `title.png`、`first.png`、`reentry.png` と `first.mp4` は同じ実行の Artifacts から個別に開ける。GitHub の artifact ダウンロードにはサインインが必要な場合がある。PR から対象 SHA の実行を開き、次を照合する。

| 工程 | 合格条件 |
| --- | --- |
| ビルド | 新規チェックアウトのテストが通り、JAR 名・バージョン・SHA-256 が記録される |
| クライアント | 配布 JAR を置いた隔離インスタンスの起動ログに `LifeRP loaded: liferp 0.1.0`。タイトルの実画面が読める |
| 初回接続 | 同一ハッシュの JAR を置いた専用サーバーでも同じ読込ログが出る。入場ログ、ワールドの実画面、ゲーム内入力の応答がそろう |
| 保存・再入場 | テスト用の値を保存し、専用サーバーを正常終了して同じディレクトリで起動。再入場ログと実画面を取得し、ワールドの保存スコアと初回参加中に付与したプレイヤータグの両方を照合する |
| 中断 | 最後に通った工程と最初に失敗した工程のログを記録。スクリーンショット・録画は取得できた実画面の範囲を明記する |

初回のクリーン実行では 2 件の配布テスト、タイトル、初回接続、保存・再起動後のスコア照合と再入場が通った。比較する配布 JAR の SHA-256 は `8906e45b5abf311a377c3b6514cffa66407cc65ff0d5ffb554c68a4661751fd0`。[初回実行のログと成果物](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/actions/runs/48425870556)

GitHub に残すのは配布 MOD、検証結果、実画面と関連ログ。Minecraft 本体・ライブラリ・使い捨てワールド・アカウント情報は配布対象外。GitHub-hosted runner の標準枠を使い、外部公開サーバーや個人の Minecraft アカウントを利用しない。

### 固定した検証結果

Ubuntu 24.04、Temurin JDK 25、Xvfb／llvmpipe で `c5b4c906` を検証した。クライアント・専用サーバーの読込ログはいずれも `LifeRP loaded: liferp 0.1.0`。初回のプレイヤーに付与したタグとワールドのスコア `95528825` は、専用サーバーの正常終了・再起動・再入場を経て照合できた。配布 JAR の SHA-256 は初回クリーンビルドとも一致した。[検証コミット](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/commit/c5b4c90614f535236e4294f79b354dec3eec1aa3) ／ [実行ログと全成果物](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/actions/runs/48427661228)

| 記録 | 固定保存したファイル |
| --- | --- |
| ビルドした配布物 | [LifeRP JAR](evidence/0.1.0/liferp-0.1.0.jar) ／ [SHA-256](evidence/0.1.0/SHA256SUMS) ／ [テスト 2 件の結果](evidence/0.1.0/TEST-dev.liferp.DistributionTest.xml) |
| 実画面・操作 | [タイトル](evidence/0.1.0/title.png) ／ [初回入場](evidence/0.1.0/first.png) ／ [再入場](evidence/0.1.0/reentry.png) ／ [6 秒のプレイ動画](evidence/0.1.0/first.mp4) |
| 読込・保存・再入場 | [両側のログ抜粋](evidence/0.1.0/runtime.log) ／ [各検査の結果](evidence/0.1.0/result.json) ／ [専用サーバーの JAR 照合](evidence/0.1.0/server-artifact.json) |
| 実行環境 | [OpenGL](evidence/0.1.0/render-host.log) ／ [撮影記録](evidence/0.1.0/capture.json) |

修正前には公開ランナーで Maven Central の HTTP 429 が 2 回発生し、ビルド開始前のプラグイン依存解決で停止した。公開ミラーを使った上記の実行で、空の Gradle キャッシュから復旧を確認した。[失敗した実行](https://github.com/mereep11001zzz-sketch/minecraft-liferp-design/actions/runs/48426829092)

## Windows で同じ配布 JAR を確認する

1. 上の固定版の配布 JAR を GitHub の **Download raw file** で保存し、同じ表の SHA-256 を用意する。別の CI 実行を確認する場合は、その実行の `liferp-0.1.0` を展開して同梱の `SHA256SUMS` を使う。Windows 用 Temurin **JDK 25** と公式 Minecraft Launcher を入れる。公式ランチャーでの手動プレイには本人が利用できる Minecraft Java Edition アカウントを使う。[JDK 25](https://adoptium.net/temurin/releases/?version=25) ／ [Minecraft Launcher](https://www.minecraft.net/download)
2. NeoForge **26.1.2.130** の `installer.jar` を取得する。同じ配布ディレクトリの `.jar.sha256` でインストーラー自体も照合できる。[固定版の配布一覧](https://maven.neoforged.net/releases/net/neoforged/neoforge/26.1.2.130/)
3. 以下を PowerShell で実行する。入力するパスは展開済み MOD JAR と NeoForge インストーラーのフルパス。新規ディレクトリ配下にだけテストデータを作る。

```powershell
java -version
$jar = Get-Item -LiteralPath (Read-Host 'liferp-0.1.0.jar のフルパス')
$installer = Get-Item -LiteralPath (Read-Host 'NeoForge installer.jar のフルパス')
$expected = (Read-Host '同じ CI 実行に記録された MOD JAR の SHA-256').Trim()
if ((Get-FileHash -LiteralPath $jar.FullName -Algorithm SHA256).Hash -ne $expected) {
    throw '配布 JAR の SHA-256 が一致しません'
}
$root = Join-Path $env:LOCALAPPDATA ('LifeRP-Test-' + [guid]::NewGuid())
$client = Join-Path $root 'client'
$server = Join-Path $root 'server'
foreach ($dir in @($client, $server)) {
    $mods = New-Item -ItemType Directory -Path (Join-Path $dir 'mods') -Force
    $installed = Join-Path $mods.FullName $jar.Name
    Copy-Item -LiteralPath $jar.FullName -Destination $installed
    if ((Get-FileHash -LiteralPath $installed -Algorithm SHA256).Hash -ne $expected) {
        throw "配置後のハッシュ不一致 $installed"
    }
}
$client
$server
```

4. `java -version` のメジャーバージョンが 25 であることを確認する。公式ランチャーを初期化して閉じ、`java -jar $installer.FullName` の **Install client** を選ぶ。公式ランチャーの **起動構成 → 新規作成** でインストールした NeoForge 26.1.2.130 を選ぶ。ゲームディレクトリには上の `$client` の出力を、Java 実行ファイルには JDK 25 の `bin\javaw.exe` を指定する。この構成で起動し、タイトルの Mods 一覧と `$client\logs\latest.log` で ID と版を確認する。[NeoForge のクライアント手順](https://docs.neoforged.net/user/docs/client/)
5. PowerShell で `Set-Location -LiteralPath $server`、`java -jar $installer.FullName --installServer` を実行する。以下の設定で新規ワールドとループバックに限定する。同意する本人が EULA を読み、`eula.txt` に `eula=true` を記録したうえで `.\run.bat nogui` を起動する。ポートが使用中なら未使用の番号を選び、接続先もそろえる。[NeoForge の専用サーバー手順](https://docs.neoforged.net/user/docs/server/) ／ [Minecraft EULA](https://www.minecraft.net/eula)

```properties
# 新しく作った $server 内の server.properties
server-ip=127.0.0.1
server-port=25565
level-name=liferp-foundation-test
online-mode=true
```

6. サーバーの `logs\latest.log` で `LifeRP loaded: liferp 0.1.0` と起動完了を確認する。クライアントの **マルチプレイ → ダイレクト接続** から `127.0.0.1:25565` に入り、移動して F2 で撮影する。サーバーのコンソールから次を一行ずつ実行し、保存完了を待つ。

```text
scoreboard objectives add liferp_check dummy
scoreboard players set marker liferp_check 42
scoreboard objectives setdisplay sidebar liferp_check
save-all flush
```

7. 切断し、サーバーのコンソールで `stop` を実行する。終了後に同じ `$server` から `.\run.bat nogui` を起動し、同じクライアントから再入場する。サイドバーで 42 を確認して F2 で撮影し、サーバーでも `scoreboard players get marker liferp_check` が 42 を返すことを確かめる。対象 SHA、配布 JAR の SHA-256、双方の読込行、初回・再入場時刻、保存値、`$client\screenshots` の画像を記録する。終了はクライアントを切断してサーバーで `stop`。
