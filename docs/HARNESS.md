# オフライン検査の使い方

研究の記録を手元で照合したいときだけ使います。Python 3.9以降、追加パッケージ不要。指定された入力を読み、結果を標準出力へ返します。ネットワーク接続、投入、ファイル変更、権限付与は行いません。正本は引き続き選んだPageまたはMarkdownです。

## 1. まず1件を追う

解凍したフォルダで `python3 harness.py demo` を実行します。例のイベントを1行ずつ処理し、その時点で止まった場合の再開先を表示します。

| 直前の記録 | 次の表示 | 担当が確認すること |
|---|---|---|
| 1件目の詳細を記録 | PUBLISH | 実行担当が発行欄の前のIDを再読 |
| 1件目を発行後、2件目が到着 | REVIEW | レビュー担当は1件目だけを確認。待ちは1件 |
| 2件目が再送 | REVIEW | 重複は1、待ちは1のまま |
| レビュー本文を保存 | RECOVER_ACK | 本文と発行欄の版を照合し、ACKがまだなら更新 |
| 1件目のACKを記録 | PUBLISH | 実行担当が2件目を発行 |
| 2件目のACKを記録 | IDLE | レビュー待ちなし。「要再検証」の指摘は引き続き有効 |

停止中はPAUSED。入力不備や競合はBLOCKEDとなり、解決するまで対象の更新を保留します。IDLEが示す範囲は入力に含めた記録だけです。

## 2. 手元の記録を照合する

[架空の記録](../examples/demo.jsonl) が入力の見本です。たとえば最初の6行までを別ファイルにコピーして `check` に渡すと、1件目のRECOVER_ACKを再現できます。複数研究は1研究1ファイルでまとめて指定します。手元のデータは公開リポジトリ外の非公開領域で扱い、識別子は必要に応じ別名にしてください。

```sh
python3 harness.py check examples/demo.jsonl
python3 harness.py check --json --pending private/a.jsonl private/b.jsonl
```

2行目は自分のファイル名に置き換えます。`--pending` はACTIVEで次の担当がいるものと異常だけを返します。正常なTESTや停止中の記録は除きます。無差分なら通常出力は空、JSONでは `[]` です。単独の `-` で標準入力を読めます。1件の破損があっても別研究の照合を続けます。同じ研究IDの複数入力は保留します。

### JSONLの契約

UTF-8、空行を除き1行1オブジェクト。各行に `event` を入れます。順序は記録順です。識別子には英数字で始まる英数字と `._-`（96文字以内）を使い、NONEとUNKNOWNは予約語です。説明文は日本語で記録できます。表にないキーと重複キーはエラーです。

| event | event以外の項目 | 内容 |
|---|---|---|
| start | study, plan, state, executor, reviewer | 先頭1行。stateはTESTまたはACTIVE。担当IDを分離 |
| result | actor, id, plan, run, criteria, comparison, finding, evidence, limitation | 詳細保存済みの事前基準、比較、観測、証拠、限界。外部結果のみhandoff_idを追加可 |
| publish | actor, id, plan, publication_rev, previous | 実行担当が発行を確認。previousは直前の発行ID |
| review | actor, id, plan, publication_rev, review_rev, verdict, basis, alternative, control, next | 独立レビュー担当が本文を保存。判定は妥当・条件付き・要再検証・情報不足 |
| ack | actor, id, plan, publication_rev, review_rev, previous, reread | レビュー担当が再読。previousは直前のACK。rereadは真偽値true |
| pause / resume | source | 停止／再開の元記録を示す |
| plan | plan, source | 新しい計画版と採択根拠。古い結果の版は保持 |

- `id` は研究IDに `-R0001` からの連番を付けます。初回のpreviousは文字列 `NONE`。再送は同じhandoff_idかつ同じ登録内容（正式IDを含む）の場合だけ重複として数えます。原データの異同は受信箱で別途確認します。
- `publication_rev` と `review_rev` はそれぞれ発行欄とレビュー本文を照合できる版識別子です。対象箇所の版が取れなければ同じ規則で計算した内容ハッシュを使用します。別の欄の編集で変わるPage全体の版は代用しません。
- この検査は初回からの完全な履歴を対象にします。途中からの抜粋、過去の版情報が残らない台帳、独自採番は手動照合を続けます。検査のために過去の証拠を捏造したりIDを付け直したりしません。
- 入力の真偽、同一人物による別名の利用、文章の科学的な妥当性、正本に未反映の並行変更は判定できません。イベントは正本で確認できた操作だけを記録します。次の操作自体を自動実行しません。

## 3. ジョブ投入案を点検する

```sh
python3 harness.py preflight --json examples/preflight.json
```

[この例](../examples/preflight.json) は意図的に止まります。承認は単発で消費済み、CPUは合計10で上限8を超過し、観測と承認にも有効期間があります。

| 入力 | 記録する値 |
|---|---|
| approval | 元の承認参照source、id、状態、種別ONCEまたはCONTINUING、使用回数uses、valid_fromとexpires、許可されたroot、limits |
| observed | 対象のstudy、plan、environment、approval_id、研究状態、観測日時checked_atと再確認期限fresh_until、既存・予約・状態不明のrun ID一覧known_runs、共有枠でのused |
| request | 一意のrun、対象directory、追加resources。承認と同じstudy、plan、actor、environment、operationを明示 |

operationはsubmitのみ。状態がVALIDかつ研究がACTIVEで、開始時刻以上、期限未満かを照合します。日時は例のようにタイムゾーンを含めます。実行端末の現在時刻を使うため、時計のずれにも注意してください。

資源は全て非負整数です。CPUコア数、GPU数、メモリ（MiB）、同時ジョブ数は使用中と予約を集計し、累積コア分は消費済みと予約・残り見込みを集計します。同じ枠を使う全研究・全担当を含めてください。予算の追加単位、ソフトの利用条件、重なる複数の制限は別途確認します。対象はCPU・メモリ・ジョブ数・コア分の見積もりを持つ投入案です。

**BLOCKED** なら原因を照合します。**RECHECK** なら入力間の矛盾は見つかっていません。元の承認と撤回・消費、実環境で解決したPOSIX実パス、重複ジョブ、他の予約、実残量を直前に再確認してください。ツールは文字列上のパス境界を検査します。リンク先の探索、予約の排他制御、承認の消費処理はしません。

全コマンドで `--json` は配列を返します。終了コード2は入力異常、引数誤り、またはBLOCKEDが1件以上。0は検査完了を表します。**終了コードをジョブ投入やACK更新のトリガーに使わないでください。**
