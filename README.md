# AI Research Starter Kit

**v0.2.0  ·  日本語  ·  ChatGPT / Markdown  ·  Pythonは任意**

研究案を渡し、AIが出した結果を、別の担当が根拠までたどって検証するためのキットです。長い計算を待つ間や担当が交代したときも、**どの結果を誰が確認し、次に何を試すか**が残ります。

たとえば「手法Bは20.8%速い」と報告された直後、別の試行で未収束が見つかったとします。先の結果を残したまま失敗も記録し、順番にレビューします。[架空の研究を追ってみる](examples/EXAMPLE.md)

## まず試す

1. このリポジトリの **Code → Download ZIP** から取得し、新しいChatまたはWorkにZIPを添付します。添付を読めない場合は [START_HERE.md](START_HERE.md) を単独で渡せます。
2. 次の文を送ります。研究データ、APIキー、サーバー接続は不要です。

> 添付の AI Research Starter Kit で DRY_RUN を行い、使える機能と未確認の点を分け、架空の研究でレビュー中断からの復旧を説明してください。既存環境は変更せず、診断で終了してください。

3. 運用を始めるなら [初回に送る文](00_START_HERE_PROMPT.md) から、新規導入の **SETUP** または既存環境の **MIGRATE** を選びます。初回は研究1件、計算投入なしで確認できます。

| 使い方 | 研究の正本 | レビュー |
|---|---|---|
| ChatGPT中心 | Space内のPage | 独立した会話で全研究をまとめて差分確認。定期化は任意 |
| ローカル中心 | 許可した専用フォルダのMarkdown | 必要な記録だけを別の会話へ手渡す |
| Codex CLI等を併用 | 上のどちらか一つ | CLIの結果は受信箱へ。正式な発行は実行担当に集約 |

利用できる機能は環境ごとに確認します。別の会話、定期実行、ファイルアクセスを設定できない場合は手動の引継ぎ文が使えます。本人が承認した操作だけが対象です。

## 研究を1件進める

```mermaid
flowchart TD
    H["研究者が問いを選ぶ"] --> P["立案担当が判定基準を提案"]
    P --> A{"方針の採択と実行範囲を確認"}
    A -->|保留| P
    A -->|確認済み| D["実行担当が結果と根拠を記録"]
    C["CLIや手動の記録"] --> I["受信箱で照合"]
    I --> D
    D --> Q{"前の結果は確認済みか"}
    Q -->|はい・初回| S["先頭の1件を発行"]
    Q -->|いいえ| W["待ち行列に保持"]
    S --> V["独立レビューと本文の再読"]
    V --> K["確認済みIDを更新"]
    K -->|次の結果があれば| Q
    W -->|前の確認が済んだら| Q
```

| 担当 | 渡すもの | 次へ進む条件 |
|---|---|---|
| [立案](prompts/03_RESEARCH_PLANNER.md) | 問い、反対仮説、判定基準、最小の比較 | 研究者が方針を採択し、実行範囲が明確 |
| [実行](prompts/01_DOT_RESEARCHER.md) | 入力条件、結果、失敗、証拠、次の案 | 対象・承認・残量を照合。前の結果の確認後に次を発行 |
| [独立レビュー](prompts/02_HOURLY_REVIEW.md) | 根拠、代替説明、判断を変える最小の対照 | 本文を保存して再読した後に確認済みID（ACK）を更新 |
| [外部結果の取込](prompts/04_IMPORT_RESULTS.md) | 原記録と一意の受渡しID | 重複・競合・条件の違いを照合 |

**ACKはレビュー記録が残った印です。** 判定が「要再検証」でも記録します。研究方針の採択、計算の許可、成果の確定にはそれぞれ別の根拠が必要です。

## 変更せずに動作を確認する

Python 3.9以降の標準ライブラリだけで動きます。コードを確認し、手元で試す場合は解凍したフォルダで実行します。通常の導入にこの手順は不要です。

```sh
python3 harness.py demo
python3 harness.py check examples/demo.jsonl
python3 harness.py preflight examples/preflight.json
```

- `demo` は途中で止まった段階ごとに、次の担当が確認する結果IDを表示します。
- `check` は記録を照合します。例では再送1件を除き、2件ともレビュー済みで `IDLE` になります。
- `preflight` の例は消費済みの承認とCPU上限超過などを含み、意図どおり `BLOCKED`（終了コード2）になります。

検査はローカルでの読み取りだけです。Page更新、ジョブ投入、権限付与、MCPサーバー、自動同期は含みません。[入力の作り方と判定一覧](docs/HARNESS.md)

## すでに使っている方へ

v0.1系からは [移行と復旧](docs/OPERATIONS.md) を参照してください。結果IDを振り直す必要はありません。既存のPageやタスクを複製せず、未確認の先頭1件から再開します。実際の承認記録・個人の設定・研究ログを公開リポジトリに置かないでください。

- [導入前診断](DRY_RUN.md) · [初期構築](prompts/00_BOOTSTRAP.md) · [受入テスト](docs/ACCEPTANCE_TESTS.md)
- [記録の雛形](templates/) · [Codex CLIとの手動連携](optional/codex-cli/README.md) · [配布と検証](docs/REFERENCES_AND_RELEASE.md)

非公式の研究支援テンプレートです。コードの試験結果と、各アカウントから実際に操作できる範囲は分けて確認してください。研究上の最終判断は研究者が行います。

## よくある質問

**プログラミング環境やAPIキーは必要ですか？**

添付を読める会話と、研究記録を残す場所があれば手動で試せます。Pythonが必要なのはオフライン検査と配布物の再生成です。

**dotとCodex CLIは両方必要ですか？**

実行担当を一人決めれば、CLIは任意です。CLIを併用する場合も、結果を一度受信箱で照合すれば、正式な結果IDが二重に発行されるのを防げます。

**計算以外にも使えますか？**

文献調査では入力と出力の代わりに、検索条件、採択と除外の基準、原典の該当箇所、主張を裏付ける観測を記録できます。計算資源の欄は対象外にします。

## English overview

A Japanese starter kit for research planning, execution and independent review. Attach the ZIP or the standalone guide to a conversation and start in read-only mode. An optional, offline Python checker replays recorded events and flags inconsistent resource or approval data. It never submits jobs.
