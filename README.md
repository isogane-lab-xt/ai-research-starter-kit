# AI Research Starter Kit

**v0.1.0 — ChatGPT-first / 日本語**

研究者・研究実行AI（dot）・独立レビューAI・研究立案AIが、ChatGPT Space / Page を共通の研究記録として使うための導入キット。計算化学・計算科学を想定しているが、他分野にも使える。外部API、APIキー、追加サーバー、外部データベースの構築は初期導入に不要。計算サーバーへの接続は必要になった時点で別途設定する。

## 最短の使い方

1. ChatGPTで新規Workを開く（利用できなければ、ファイル読取とSpace操作が可能な新規Chat）。
2. このZIPを添付し、次の文を送る。

> 添付した AI Research Starter Kit を読み、README.md と prompts/00_BOOTSTRAP.md に従って、私専用の研究環境を構築してください。最初に利用可能な機能を確認し、必要な設定をまとめて質問してください。未承認のサーバー操作や研究計算は行わないでください。

3. 初期質問に答え、提示された構築計画の実行範囲を確認する。
4. 初期設定担当が実際のSpace / Pageを作成し、各役割の引継ぎ文を生成する。dot・研究立案用Chat/Work・レビュー用Chat/Workを自動で開設できない場合は、案内に従い本人が開いて引継ぎ文を貼る。
5. レビュー用の会話から定期タスクを1件作成し、テスト結果が確認できた後、研究立案用の会話に研究案を送る。

ZIPの内容を読めない場合は解凍して README.md と prompts/ 以下、templates/ 以下を添付する。複数添付も難しい場合は、同梱の `START_HERE.md` を単独で添付するか、その全文を貼り付ける（全中核ルールを収録）。ZIPはインストーラーではなく、AIに読み込ませる導入仕様である。

## 運用イメージ

```mermaid
flowchart TD
    H[研究者本人] --> P[研究立案 Chat/Work]
    P --> S[Space / 研究台帳]
    S --> D[dot: 実装・計算・解析]
    D --> R[研究Page: 最新結果 / 詳細記録]
    R --> V[独立レビュー Chat/Work: 毎時]
    V --> R
    R --> D
    H --> C[任意: Codex CLI]
    C -. 手動または許可済み引継ぎ .-> D
    D --> H
```

- 研究案を伝える場所：研究立案用Chat/Work。文献調査・仮説・最小検証計画を作る。
- 主な実務：dot。研究者の承認範囲で作業を進め、結果をPageへ記録する。
- 評価：独立したChat/Workに統合レビューの定期タスクを1件。新規結果だけを読む。研究ごとに定期タスクを増やさない。
- 情報の正本：Space内のPage（方針、結果、レビュー、権限）。サーバー上の生データは許可済み作業領域に残す。
- Codex CLI：任意の追加導線。CLIに直接Pageアクセスがない場合は、共通形式で書いたログをdot/Workが取り込む。自動同期は初期版では必須にしない。

## 構成ファイル

| ファイル | 用途 |
|---|---|
| START_HERE.md | 全中核仕様の単独ファイル版 |
| prompts/00_BOOTSTRAP.md | 初期設定・権限確認・機能検査 |
| prompts/01_DOT_RESEARCHER.md | 研究実行AIの永続指示 |
| prompts/02_HOURLY_REVIEW.md | 統合差分レビュー・定期タスク登録 |
| prompts/03_RESEARCH_PLANNER.md | 研究案受付・文献調査・計画 |
| prompts/04_IMPORT_RESULTS.md | 外部/手動結果の取り込み |
| templates/ | Space / Page / 権限 / 結果 / レビューの雛形 |
| docs/ | 運用、導入テスト、公開時の注意、公式情報 |
| optional/codex-cli/ | CLI向けAGENTS.mdとログ受け渡し手順 |
| examples/ | 架空の計算科学研究の記入例 |

## 必要な機能と制限

完全な構成には dot、Space/Pageの作成・編集、独立したChat/Work、定期タスクの利用資格が必要。提供状況・契約・管理者ポリシーによって異なる。毎時実行は対象の有料プランで利用可能な場合に限る。自動化の開始時刻や通知の到着時刻は保証されない。別モデル指定・維持も実際に確認できた場合のみ記録する。

定期タスクではプロジェクト内のアップロードファイルを参照できない場合があるため、定期レビューに必要な指示と実際のPage識別子をタスク本文およびアクセス可能な台帳に保存する。タスクからPageを読めるかは実行元ごとに検査する。不可なら手動レビューに切り替え、未検証の機能を稼働中と呼ばない。

初期版は公開可能な汎用仕様であり、特定の研究者のサーバー名・個人パス・ID・研究データを含まない。導入時に作られる個別の設定は公開リポジトリに入れないこと。

## さらに詳しく

- [運用仕様](docs/OPERATIONS.md)
- [導入・受入テスト](docs/ACCEPTANCE_TESTS.md)
- [公式情報・公開チェック](docs/REFERENCES_AND_RELEASE.md)
- [Codex CLI連携](optional/codex-cli/README.md)
- [初回セットアップ用プロンプト](00_START_HERE_PROMPT.md)

## よくある質問（FAQ）

### Q. API キーや専用サーバー、プログラミング環境は必要ですか？
初期導入には不要です。ChatGPT の標準機能（Space / Page / dot / 定期タスク）だけで研究立案・実行・独立レビューのワークフローを立ち上げられます。ローカル実行や計算サーバー連携が必要になった段階で、`optional/codex-cli/` を使って Codex CLI を追加できます。

### Q. ChatGPT の dot と Codex CLI はどう使い分けますか？
研究方針や進捗の正本は **Space / Page** に集約します。**研究立案用 Chat** が Page に計画メモを残し、**dot** がそれを参照して実装・計算・解析・考察を進めます。研究者（自分）は **dot への直接指示** と **Codex CLI への直接解析依頼** のどちらも使い分けられ、指定ワークスペース内のみ権限を付与して安全に運用できます。

### Q. 計算化学・計算科学以外の分野でも使えますか？
はい。テンプレートとプロンプトは汎用設計のため、データサイエンス、機械学習、バイオインフォマティクス、文献調査中心の研究など幅広い分野にそのまま転用できます。

## English Overview

**AI Research Starter Kit** is a lightweight, ChatGPT-first multi-agent workflow template for scientific and computational research—requiring **no external API keys, databases, or custom servers** to get started.

- **Role Separation**: Splits research into a **Research Planner**, an execution agent (**dot**), an optional **Codex CLI** runner within a scoped workspace permission boundary, and an **Independent Reviewer** running periodic diff-only checks.
- **Single Source of Truth**: Uses **ChatGPT Space / Page** as the shared hub for research plans, calculation/analysis results, reviews, and approval boundaries.
- **Quick Start**: Attach the kit ZIP (or `START_HERE.md`) to ChatGPT and paste the prompt from `00_START_HERE_PROMPT.md` or `prompts/00_BOOTSTRAP.md` to initialize your workspace interactively.

本キットは非公式の研究運用テンプレート。研究結果の妥当性・計算環境の安全性・利用規約への適合は研究者が最終確認する。v0.1.0は仕様とプロンプトの配布版であり、異なるアカウントでの実動作は受入テストを必要とする。
