# 公式情報・GitHub公開時の注意

確認日: 2026-12-11。機能提供・料金・制限は変わり得る。導入時に現行の公式文書と実際のアカウントで再確認する。

- ChatGPT Space 入門: https://help.openai.com/ja-jp/articles/20001549-getting-started-with-space-in-chatgpt — Space/ページの整理、会話からの作成、提供条件。
- dot スタートガイド: https://help.openai.com/ja-jp/articles/20001530-getting-started-with-your-dot — dotの設定、接続、継続作業。利用資格に依存。
- ChatGPT のスケジュール済みタスク: https://help.openai.com/ja-jp/articles/10291617-scheduled-tasks-in-chatgpt — 毎時頻度は対象有料プランに依存、実行・通知の遅延があり得る。プロジェクトのアップロードファイルをタスクが参照できない場合があるため、実行指示はタスク本文に保存する。
- ChatGPT ワークと Codex: https://help.openai.com/ja-jp/articles/20001275-chatgpt-work-and-codex — Work/Codexの役割と環境の違い。

## GitHub公開チェック

- リポジトリ名候補: `ai-research-starter-kit`。
- ZIPを解凍した内容をリポジトリに置く。READMEとSTART_HEREを入口にし、ReleaseにZIPを添付する。GitHubへの実際のアップロードは本キットの操作範囲外。
- 個人のPage/Space ID、内部URL、サーバー名、絶対パス、秘密鍵、APIキー、ジョブ情報、未公開研究データ、実際の承認記録は除去する。個別の設定やhandoffは公開しない。
- 第三者の文章・コード・画像を無断転載しない。ライセンスは公開者が選択して追加する（本版では未指定）。
- 少なくとも別アカウントでT01〜T12のうち適用可能な項目を試す。利用資格や手動残作業を明記し「ZIPだけで完全自動構築」「CLIから自動同期」など未検証の表現を避ける。
- 本キットがOpenAI公式製品ではないことを明記する。バージョンごとに変更点・既知の問題を記録する。

## v0.2.0 の変更点

- 診断・構築・既存運用の移行を分離。役割別の再開手順、反対仮説、共有枠、承認の消費、版の照合を追加。
- 任意のオフライン検査、架空のJSONLと投入案、回帰試験を追加。自動同期や実行の権限は含まない。
- 既存版の同梱物にないMCPサーバーの案内を解消。単独版を元の指示と雛形から生成する。
- 既知の制限は手動の観測入力、実サービスとの非同期、担当の本人性や原資料の真偽を検証できないこと。別アカウント・定期実行・HPC連携は環境ごとに確認する。

## 配布物の再生成

公開用の作業コピーで実行する。生成対象は `START_HERE.md` と `dist/` の同じ版名のZIP。単独版は直接編集せず、元ファイルを直す。既存の配布物を残す場合は別に保管する。

```sh
python3 tools/build.py
python3 tools/build.py --check
python3 -m unittest discover -s tests -v
```

ZIPは列挙した配布対象だけから生成する。新しい個人ファイルは自動収録されないが、対象ファイル内に書かれた情報は残る。公開前に内容とGitの追跡対象を点検する。ビルド・試験は公開やリリース作成を行わない。
