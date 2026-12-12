#!/usr/bin/env python3
"""Read-only rehearsal of research handoffs. No network, job execution or writes."""
import argparse
from contextlib import nullcontext
from datetime import datetime, timezone
import json
from pathlib import Path, PurePosixPath
import re
import sys


class Invalid(ValueError):
    """An incomplete, conflicting or unsafe observation."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def fields(obj, required, optional=""):
    require(type(obj) is dict, "JSON オブジェクトが必要です")
    keys = set(required.split())
    missing = keys - obj.keys()
    require(not missing, "必須項目の欠落 " + ", ".join(sorted(missing)))
    require(not (obj.keys() - keys - set(optional.split())), "定義外の項目があります")


def words(obj, names):
    for key in names.split():
        text = obj[key]
        require(isinstance(text, str) and text.strip() and text == text.strip()
                and text not in ("—", "未設定", "NONE", "UNKNOWN"), f"{key} が未設定です")


def identifier(value):
    require(isinstance(value, str) and value not in ("NONE", "UNKNOWN")
            and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}", value), "識別子が不正です")


def unique_keys(items):
    obj = {}
    for key, value in items:
        require(key not in obj, "重複した JSON キーです")
        obj[key] = value
    return obj


def invalid_constant(_):
    raise Invalid("数値が不正です")


def decode(text):
    try:
        return json.loads(text, object_pairs_hook=unique_keys,
                          parse_constant=invalid_constant)
    except (ValueError, RecursionError) as error:
        raise Invalid("JSON の形式またはキーを確認してください") from error


class Ledger:
    """One study. Only a valid prefix may be used to check the next event."""

    def __init__(self, first):
        fields(first, "event study plan state executor reviewer")
        require(first["event"] == "start", "先頭に start が必要です")
        for key in ("study", "plan", "executor", "reviewer"):
            identifier(first[key])
        require(first["executor"] != first["reviewer"], "実行担当とレビュー担当が同じです")
        require(first["state"] in ("TEST", "ACTIVE"), "初期状態は TEST または ACTIVE です")
        self.study, self.plan, self.mode = first["study"], first["plan"], first["state"]
        self.executor, self.reviewer = first["executor"], first["reviewer"]
        self.plans = {self.plan}
        self.publication_rev = self.review_rev = None
        self.paused = False
        self.results = []
        self.handoffs = {}
        self.duplicates = 0
        self.published = self.reviewed = self.acked = 0

    def rid(self, index):
        return f"{self.study}-R{index:04d}" if index else "NONE"

    def apply(self, item):
        require(type(item) is dict and "event" in item, "event が必要です")
        event = item["event"]
        if event in ("pause", "resume", "plan"):
            fields(item, "event source" + (" plan" if event == "plan" else ""))
            words(item, "source")
            if event == "plan":
                identifier(item["plan"])
                require(item["plan"] not in self.plans, "計画版は再使用できません")
                self.plans.add(item["plan"])
                self.plan = item["plan"]
            else:
                require(self.paused == (event == "resume"), "停止状態と操作が一致しません")
                self.paused = event == "pause"
            return
        require(not self.paused, "PAUSED のため再開根拠を確認してください")
        if event == "result":
            self.record(item)
            return
        require(event in ("publish", "review", "ack"), "未定義のイベントです")
        extra = {"publish": "previous", "review": "review_rev verdict basis alternative control next",
                 "ack": "review_rev previous reread"}[event]
        fields(item, "event actor id plan publication_rev " + extra)
        identifier(item["publication_rev"])
        require(item["actor"] == (self.executor if event == "publish" else self.reviewer),
                "担当が一致しません")
        if event == "publish":
            require(self.published == self.acked, "未ACKの発行欄を上書きできません")
            require(item["previous"] == self.rid(self.published), "発行欄が旧版です")
            require(self.published < len(self.results), "詳細結果がありません")
            index = self.published + 1
        else:
            require(self.published > self.acked, "未ACKの発行結果がありません")
            index = self.published
            identifier(item["review_rev"])
            require(item["publication_rev"] == self.publication_rev, "発行内容の版が変化しています")
        require(item["id"] == self.rid(index), "対象IDが一致しません。FIFOと発行欄を照合してください")
        require(item["plan"] == self.results[index - 1]["plan"], "結果作成時の計画版と異なります")
        if event == "publish":
            self.publication_rev = item["publication_rev"]
            self.published = index
        elif event == "review":
            require(self.reviewed < index, "レビュー本文が既にあります。再読してACKを確認してください")
            require(item["verdict"] in ("妥当", "条件付き", "要再検証", "情報不足"), "判定が不正です")
            words(item, "basis alternative control next")
            self.review_rev = item["review_rev"]
            self.reviewed = index
        else:
            require(item["previous"] == self.rid(self.acked), "更新前のACKが一致しません")
            require(self.reviewed == index and item["reread"] is True, "レビュー本文の保存・再読が必要です")
            require(item["review_rev"] == self.review_rev, "レビュー本文の版が変化しています")
            self.acked = index

    def record(self, item):
        fields(item, "event actor id plan run criteria comparison finding evidence limitation", "handoff_id")
        require(item["actor"] == self.executor, "正式結果は実行担当のみが発行できます")
        identifier(item["run"])
        words(item, "criteria comparison finding evidence limitation")
        if "handoff_id" in item:
            key = item["handoff_id"]
            identifier(key)
            if key in self.handoffs:
                require(item == self.handoffs[key], "handoff_id が競合しています。原記録を照合してください")
                self.duplicates += 1
                return
        require(item["plan"] == self.plan, "採択中の計画版と異なります。取り込みを保留してください")
        require(item["id"] == self.rid(len(self.results) + 1), "結果IDが重複または欠番です")
        if "handoff_id" in item:
            self.handoffs[item["handoff_id"]] = item
        self.results.append(item)

    def status(self):
        queued = len(self.results) - self.published
        if self.paused:
            action, target = "PAUSED", 0
        elif self.published > self.reviewed:
            action, target = "REVIEW", self.published
        elif self.reviewed > self.acked:
            action, target = "RECOVER_ACK", self.reviewed
        elif queued:
            action, target = "PUBLISH", self.published + 1
        else:
            action, target = "IDLE", 0
        actor = None
        if target:
            actor = self.executor if action == "PUBLISH" else self.reviewer
        return dict(study=self.study, mode=self.mode, plan=self.plan, action=action,
                    actor=actor, target=self.rid(target),
                    target_plan=self.results[target - 1]["plan"] if target else None,
                    published=self.rid(self.published), ack=self.rid(self.acked),
                    queued=queued, duplicates=self.duplicates)


def replay(lines, trace=None, on_start=None):
    ledger = None
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            item = decode(line)
            if ledger is None:
                ledger = Ledger(item)
                if on_start:
                    on_start(ledger.study)
            else:
                ledger.apply(item)
            if trace is not None:
                trace.append(dict(event=item["event"], **ledger.status()))
        except Invalid as error:
            raise Invalid(f"{number} 行目 {error}") from error
    require(ledger is not None, "記録が空です。読み取り元を確認してください")
    return ledger.status()


def timestamp(value):
    require(isinstance(value, str), "日時が必要です")
    try:
        value = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
        require(value.tzinfo is not None, "日時のタイムゾーンが必要です")
        return value
    except ValueError as error:
        raise Invalid("タイムゾーン付き ISO 8601 日時を確認してください") from error


def count(value):
    require(type(value) is int and value >= 0, "資源量と使用回数は非負整数にしてください")
    return value


def absolute_path(value):
    require(isinstance(value, str) and value.startswith("/") and not value.startswith("//")
            and ".." not in value.split("/") and str(PurePosixPath(value)) == value
            and not any(ord(c) < 32 for c in value), "正規化済みの POSIX 絶対パスが必要です")
    return PurePosixPath(value)


def preflight(data, now):
    """Cross-check supplied observations only. Never authorize or reserve resources."""
    fields(data, "approval observed request")
    a, o, r = data["approval"], data["observed"], data["request"]
    scope = "study plan actor environment operation"
    fields(a, scope + " id source state kind uses valid_from expires root limits")
    fields(o, "study plan environment approval_id state checked_at fresh_until known_runs used")
    fields(r, scope + " run directory resources")
    words(a, "source")
    for key in scope.split():
        identifier(a[key])
        identifier(r[key])
    identifier(a["id"])
    identifier(r["run"])
    problems = []
    if a["state"] != "VALID" or a["kind"] not in ("ONCE", "CONTINUING"):
        problems.append("承認状態・種別を確認")
    if count(a["uses"]) and a["kind"] == "ONCE":
        problems.append("一度限りの承認は消費済み")
    if not timestamp(a["valid_from"]) <= now < timestamp(a["expires"]):
        problems.append("承認期間外")
    if o["approval_id"] != a["id"] or any(o[k] != r[k] for k in ("study", "plan", "environment")):
        problems.append("観測対象が一致しません")
    if o["state"] != "ACTIVE":
        problems.append("研究が非稼働")
    if not timestamp(o["checked_at"]) <= now < timestamp(o["fresh_until"]):
        problems.append("観測の有効期間外")
    for key in scope.split():
        if a[key] != r[key]:
            problems.append(f"承認範囲外 {key}")
    root, directory = absolute_path(a["root"]), absolute_path(r["directory"])
    if directory != root and root not in directory.parents:
        problems.append("許可ルート外")
    require(type(o["known_runs"]) is list, "既存・予約・状態不明の run 一覧が必要です")
    for run in o["known_runs"]:
        identifier(run)
    if r["run"] in o["known_runs"]:
        problems.append("run が既存・予約済み・状態不明")
    dimensions = "cpu gpu memory_mib jobs core_minutes"
    for bucket in (a["limits"], o["used"], r["resources"]):
        fields(bucket, dimensions)
    for key in dimensions.split():
        total = count(o["used"][key]) + count(r["resources"][key])
        limit = count(a["limits"][key])
        if total > limit:
            problems.append(f"{key} {total} > {limit}")
    require(r["operation"] == "submit" and r["resources"]["jobs"] > 0
            and r["resources"]["cpu"] > 0 and r["resources"]["memory_mib"] > 0
            and r["resources"]["core_minutes"] > 0, "対象は資源見積り付きの submit のみです")
    return {"action": "BLOCKED" if problems else "RECHECK", "reasons": problems}


def open_input(path):
    return nullcontext(sys.stdin) if path == "-" else Path(path).open(encoding="utf-8")


def inspect_logs(paths):
    reports, seen = [], {}

    def register(study):
        # A second copy can have a valid header and a damaged tail.
        if study in seen:
            first = seen[study]
            reports[first] = dict(input=first + 1, study=study, action="BLOCKED", reasons=["研究IDの重複"])
            raise Invalid("研究IDの重複")
        seen[study] = len(reports)

    for number, path in enumerate(paths, 1):
        try:
            with open_input(path) as source:
                row = replay(source, on_start=register)
        except (Invalid, OSError, UnicodeError) as error:
            reason = str(error) if isinstance(error, Invalid) else "ファイルの読み取りに失敗しました"
            row = dict(action="BLOCKED", reasons=[reason])
        row["input"] = number
        reports.append(row)
    return reports


def display(row):
    if row["action"] == "BLOCKED":
        prefix = f"[{row['input']}] " if "input" in row else ""
        return prefix + "BLOCKED  " + " / ".join(row["reasons"])
    if row["action"] == "RECHECK":
        return "RECHECK  入力上の矛盾なし。元承認・実パス・実残量を直前に照合。実行権限の付与なし。"
    target = f" {row['target']} ({row['target_plan']}, {row['actor']})" if row["target_plan"] else ""
    return (f"{row.get('event', ''):8} {row['mode']} {row['study']}  "
            f"発行={row['published']} ACK={row['ack']} 待ち={row['queued']} "
            f"重複={row['duplicates']}  → {row['action']}{target}").lstrip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in (("demo", "架空の発行・復旧を順に表示"),
                              ("check", "研究ごとに JSONL を照合"),
                              ("preflight", "投入前の承認・資源 JSON を照合")):
        command = commands.add_parser(name, help=description)
        command.add_argument("--json", action="store_true", help="JSON 配列で出力")
        if name == "check":
            command.add_argument("--pending", action="store_true", help="ACTIVE の要対応分と異常だけを表示")
        if name != "demo":
            command.add_argument("files", nargs="+" if name == "check" else 1, metavar="FILE")
    args = parser.parse_args()
    try:
        if args.command == "demo":
            rows = []
            replay(Path(__file__).with_name("examples").joinpath("demo.jsonl").read_text(
                encoding="utf-8").splitlines(), rows)
        elif args.command == "check":
            rows = inspect_logs(args.files)
            if args.pending:
                rows = [r for r in rows if r["action"] == "BLOCKED"
                        or (r["mode"] == "ACTIVE" and r["actor"])]
        else:
            with open_input(args.files[0]) as source:
                rows = [preflight(decode(source.read()), datetime.now(timezone.utc))]
    except (OSError, UnicodeError, Invalid) as error:
        reason = str(error) if isinstance(error, Invalid) else "ファイルを読み取れません"
        rows = [dict(action="BLOCKED", reasons=[reason])]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False))
    elif rows:
        print("\n".join(map(display, rows)))
    return 2 if any(r["action"] == "BLOCKED" for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
