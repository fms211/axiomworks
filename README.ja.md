![AxiomWorks · Engineering from First Principles](assets/axiomworks.png)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · **日本語** · [한국어](README.ko.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

# AxiomWorks

**Engineering from First Principles** · AxiomWorks by FMS · `1.0.0-alpha.1`

AxiomWorks は、ソースコードやハードウェア仕様、授業の目標をもとに、読者が手順を追って実行でき、レビュアーが根拠を確認できる文書を Codex で作成するためのツールです。ソフトウェアやハードウェアの開発、ロボット教材、API や SDK の解説に使えます。

この開発版はローカルの `axiomworks` ディレクトリから実行します。オフラインの例に必要なのは Python 3.11 以上と標準ライブラリだけです。アカウントや認証情報は不要です。

[English PDF](docs/manuals/AxiomWorks-User-Guide-en.pdf) · [简体中文 PDF](docs/manuals/AxiomWorks-User-Guide-zh-CN.pdf) · [English Markdown](docs/guide.en.md) · [简体中文 Markdown](docs/guide.zh-CN.md)

## リポジトリで試す

リポジトリのルートで次のコマンドを順に実行します。例では架空のセンサー用 SDK を扱います。

```sh
python tools/aw.py doctor
python tools/aw.py plan "SDK のクイックスタートで最初の測定値を取得する手順を確認する" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

`doctor` で環境を確認し、`plan` で 1 章分の作業計画をローカルに作成します。作業を始めるには、計画と資料を Codex に渡します。`demo` の実行後に `output/demo/review.html` を開くとレビュー画面を確認できます。`verify` でリポジトリを検査します。

`demo` は毎回 [Kestrel のレビューデータ](examples/review.json)を読み込みます。問題を選んでメモを入力し、「导出决策」を押して判断結果を JSON ファイルに保存します。

![オフラインレビュー画面（中国語）](assets/review.png)

**ローカルの実例** · [受信頻度の実験](plugins/axiomworks/skills/technical-visualization/assets/rate-lab.html) · [二言語の部品選択画面](plugins/axiomworks/skills/documentation-frontend/assets/components/index.html) · [保守ガイド](CONTRIBUTING.md)

## 作業の種類を選ぶ

| シナリオ | Codex の新しいタスクに入力する例 |
| --- | --- |
| **S1** 新規作成 | `$axiomworks 模擬センサーの仕様に基づいて実習を設計してください。測定値の例と、接続に失敗したときの演習を含めてください。` |
| **S2** 製品シリーズの拡張 | `$axiomworks 教材用ボードの 2 つの版を比較し、共通手順をまとめて、B 版に必要なアダプターを明記してください。` |
| **S3** 既存文書の改善 | `$axiomworks SDK のソースコードと照合し、クイックスタートの初回測定の節だけを修正して、変更ごとに根拠を示してください。` |

SDK の例だけを調べる場合は、`$sdk-documentation-expert 指定の版のソースコードと照合し、インポート先と戻り値の型を確認して、実行確認が必要な手順を挙げてください。` と依頼できます。

| 項目 | 選択肢 |
| --- | --- |
| 進め方 | **I** 共同作業 · **II** 節目ごとに確認 · **III** 合意した範囲で自律的に進行 |
| 調査 | **A** 必要に応じて調査 · **B** 代表的な資料を調査 · **C** 詳細に調査 |
| 技術的な根拠 | **T1** 資料 · **T2** ソースコード · **T3** 成果物と許可された検証 |
| 執筆 | **W1** 体裁調整 · **W2** 推敲 · **W3** 詳細の補足 · **W4** 構成の見直し · **W5** 調査からやり直して新規開発 |
| 図解 | **V1** 注釈 · **V2** 工学図面 · **V3** アニメーション · **V4** 対話型コンテンツ · **V5** シミュレーション |

## チームの役割

親スキル `$axiomworks`（CORE）は、6 グループに分かれた 18 の専門スキルから必要なものを選びます。役割は統括の A00 と専門担当の A01-A15 の計 16 種類です。A14 が想定読者の立場で手順を試し、A15 が最終確認を行います。同時に実行できる数はホスト環境により異なります。

| グループ | 成果物の例 |
| --- | --- |
| A · 調査 | 版、記述内容、出典を対応付けた資料一覧 |
| B · エンジニアリング | 確認済みの関数シグネチャ、インターフェース、ハードウェアの制約 |
| C · 執筆と教育 | 操作手順、演習、期待される結果 |
| D · 図解とフロントエンド | 注釈付きの図や操作できる解説ページ |
| E · 品質管理 | 読者による試行記録と再検証すべき項目 |
| F · 知識管理、納品、報告 | 承認済みの原稿、変更概要、ナレッジベースの登録記録 |

## Codex にインストールする

### サンドボックスで試す

計画に表示されたパスを確認し、専用ディレクトリにインストールして状態を確認します。

```sh
python installer/install.py plan --home .local/sandbox
```

```sh
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

単体でのインストールが完了すると、両グループとも競合が 0 件になり、次のように表示されます。

```text
skills version 1.0.0-alpha.1 managed 19 conflicts 0
agents version 1.0.0-alpha.1 managed 15 conflicts 0
```

次の操作は個別に試せます。ロールバックには以前のバージョンが必要です。版と内容が同じ場合、`upgrade` を繰り返しても新しい復元ポイントは作成されません。

- `python installer/install.py upgrade --home .local/sandbox`
- `python installer/install.py rollback --home .local/sandbox`
- `python installer/install.py uninstall --home .local/sandbox`

### ユーザー単位でインストールする

`--home` を省略すると、現在のユーザーのホームディレクトリが対象になります。既定では 19 のスキルを `~/.agents/skills/` に、15 の専門担当ロールを `~/.codex/agents/` に配置します。まず計画を確認してからインストールします。

```sh
python installer/install.py plan
```

```sh
python installer/install.py install
python installer/install.py status
```

### ローカルプラグインを使う場合

スキルは単体またはプラグインのいずれか一方で導入します。プラグイン対応の Codex CLI で[ローカルカタログ](.agents/plugins/marketplace.json)を登録し、プラグインを導入してからロールを別途インストールします。

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

単体で導入した場合は `$axiomworks` または `$sdk-documentation-expert` を使います。プラグインの場合は選択メニューで **AxiomWorks** を探すか、`$axiomworks:axiomworks` または `$axiomworks:sdk-documentation-expert` を入力します。

## 最初のタスクを始める

Codex で新しいタスクを開き、入力ファイルのパス、製品の版、想定読者、変更可能な範囲、確認したい結果を書きます。以下は単体で導入した場合の例です。

> $axiomworks examples/mica/request.md の 2 つの版を比較してください。初回の測定値が 10 倍違う理由を説明し、修正を確認するコマンドを 1 つ示してください。

[S1 · Reed](examples/reed/request.md) · [S2 · Mica](examples/mica/request.md) · [S3 · Orbit](examples/orbit/request.md)

## 受け入れ確認と登録

1. A14 に初期状態から手順を試してもらい、項目ごとに環境、期待値、実際の結果、証拠を記録します。
2. A15 が版の食い違いと未解決の問題を確認します。修正後は影響を受けた例と `python tools/aw.py verify` を再実行します。オフライン演習ではサンプルデータを使用し、実機の結果は別に記録します。
3. 承認済みのファイル、出典、検証記録、版をまとめて保管します。SiYuan を利用する場合は、担当者が実際の読み書きを有効にし、保存先と権限を確認して、書き込んだ内容を読み戻します。書き込みと公開には許可が必要です。

## 更新、復元、アンインストール

操作前に `status` を確認します。更新する場合は目的の版のソースディレクトリで `plan` を確認し、`upgrade` を実行します。以前の版に戻すには `rollback`、削除には `uninstall` を使います。必要なコマンドだけを実行してください。

- `python installer/install.py status`
- `python installer/install.py upgrade`
- `python installer/install.py rollback`
- `python installer/install.py uninstall`

変更後は `status` を確認し、Codex で新しいタスクを開きます。プラグインを更新するには Codex でローカルの配布元を更新してから再インストールします。削除には `codex plugin remove axiomworks@axiomworks-local` を使います。別途導入したロールの管理には `--only agents` を付けます。
