from pathlib import Path
import re
import tempfile
import unittest
import zipfile

from tools import build


class DistributionTests(unittest.TestCase):
    def test_standalone_matches_instructions(self):
        combined = (build.ROOT / "START_HERE.md").read_text(encoding="utf-8")
        self.assertEqual(combined, build.standalone())
        for name in build.CORE:
            self.assertEqual(combined.count(f"## 同梱仕様: {name}\n"), 1)

    def test_version_and_modes(self):
        for name in ["README.md", "START_HERE.md", "docs/REFERENCES_AND_RELEASE.md"]:
            self.assertIn("v" + build.VERSION, (build.ROOT / name).read_text(encoding="utf-8"))
        for name in ["README.md", "00_START_HERE_PROMPT.md", "prompts/00_BOOTSTRAP.md"]:
            for mode in ("DRY_RUN", "SETUP", "MIGRATE"):
                self.assertIn(mode, (build.ROOT / name).read_text(encoding="utf-8"))

    def test_docs_links_inside_kit(self):
        for name in build.FILES:
            if not name.endswith(".md"):
                continue
            path = build.ROOT / name
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if "://" in link:
                    continue
                target = (path.parent / link.split("#")[0]).resolve().relative_to(build.ROOT)
                self.assertTrue(any(f == str(target) or f.startswith(str(target) + "/")
                                    for f in build.FILES), (name, link))

    def test_archive_matches_files(self):
        self.assertEqual(len(build.FILES), len(set(build.FILES)))
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "a.zip", Path(tmp) / "b.zip"
            build.archive(first)
            build.archive(second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with zipfile.ZipFile(first) as z:
                self.assertEqual(z.namelist(), [build.NAME + "/" + f for f in sorted(build.FILES)])
                self.assertIsNone(z.testzip())
                for name in build.FILES:
                    self.assertEqual(z.read(build.NAME + "/" + name), (build.ROOT / name).read_bytes())
