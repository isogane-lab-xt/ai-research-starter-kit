"""Build the standalone instructions and a reproducible, allowlisted ZIP."""
import argparse
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.2.0"
NAME = "ai-research-starter-kit-" + VERSION
CORE = (
    "00_START_HERE_PROMPT.md",
    "DRY_RUN.md",
    "prompts/00_BOOTSTRAP.md",
    "prompts/01_DOT_RESEARCHER.md",
    "prompts/02_HOURLY_REVIEW.md",
    "prompts/03_RESEARCH_PLANNER.md",
    "prompts/04_IMPORT_RESULTS.md",
    "templates/RESEARCH_REGISTRY.md",
    "templates/PERMISSIONS.md",
    "templates/RESEARCH_PAGE.md",
    "templates/JOBS_AND_QUEUE.md",
    "templates/RESULT_RECORD.md",
    "templates/REVIEW_RECORD.md",
    "templates/SETUP_STATUS.md",
    "docs/OPERATIONS.md",
    "docs/ACCEPTANCE_TESTS.md",
    "examples/EXAMPLE.md",
    "optional/codex-cli/AGENTS.md",
    "optional/codex-cli/README.md",
)
FILES = CORE + (
    ".gitignore",
    "README.md",
    "START_HERE.md",
    "docs/HARNESS.md",
    "docs/REFERENCES_AND_RELEASE.md",
    "examples/demo.jsonl",
    "examples/preflight.json",
    "harness.py",
    "tests/test_harness.py",
    "tests/test_distribution.py",
    "tools/build.py",
)


def safe_path(name):
    path = ROOT / name
    if path.resolve() != path:
        raise ValueError(f"配布用パスにリンクがあります {name}")
    return path


def standalone():
    header = f"""# AI Research Starter Kit v{VERSION}　単独添付版

この1ファイルだけで、導入前診断・初期構築・既存環境の移行を案内できます。
まず利用者が選んだ目的を確認し、該当する節だけを実行してください。
診断の依頼では DRY_RUN.md を適用して終了します。添付しただけでは導入しません。
以下のファイル名はこの文書内の節を指します。Pythonによる検査と配布用ツールはZIP版の任意機能です。
CLI向けの指示はその役割を明示的に担当するときだけ使います。
"""
    sections = [header.rstrip()]
    for name in CORE:
        content = safe_path(name).read_text(encoding="utf-8").strip()
        sections.append(f"## 同梱仕様: {name}\n\n{content}")
    return "\n\n---\n\n".join(sections) + "\n"


def archive(path):
    with zipfile.ZipFile(path, mode="w") as bundle:
        for name in sorted(FILES):
            info = zipfile.ZipInfo(f"{NAME}/{name}", (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, safe_path(name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="単独版と配布対象を変更せず確認")
    args = parser.parse_args()
    content = standalone().encode("utf-8")
    target = safe_path("START_HERE.md")
    if args.check:
        if target.read_bytes() != content or not all(safe_path(f).is_file() for f in FILES):
            sys.exit("単独版と元ファイルの差分、または配布対象の欠落があります")
        print("OK", len(FILES), "files")
        return
    target.write_bytes(content)
    output = safe_path("dist/" + NAME + ".zip")
    output.parent.mkdir(exist_ok=True)
    archive(output)
    print(output)


if __name__ == "__main__":
    main()
