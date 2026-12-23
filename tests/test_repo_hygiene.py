"""Checks added after the portfolio review: SQL coverage, Arabic limits,
sources index, CI presence. Stdlib only."""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALL_PROJECTS = sorted(p for p in (ROOT / "projects").iterdir() if p.is_dir())
# Projects 01-16: real published data only. Project 17 is a clearly
# labelled interactive demo with illustrative data, checked separately.
PROJECTS = [p for p in ALL_PROJECTS if not p.name.endswith("-demo")]
DEMO_PROJECTS = [p for p in ALL_PROJECTS if p.name.endswith("-demo")]


class TestHygiene(unittest.TestCase):
    def test_every_project_has_sql(self):
        for p in ALL_PROJECTS:
            with self.subTest(project=p.name):
                self.assertTrue((p / "sql/kpi_queries.sql").exists())
                self.assertTrue((p / "sql/run_sql.py").exists())
                q = (p / "sql/kpi_queries.sql").read_text()
                self.assertGreaterEqual(q.upper().count("SELECT"), 3)

    def test_arabic_limits_section_is_arabic(self):
        for p in ALL_PROJECTS:
            with self.subTest(project=p.name):
                t = (p / "README_AR.md").read_text(encoding="utf-8")
                m = re.search(r"## حدود الاستنتاج\n(.*?)(?=\n## |\n> |\Z)", t, re.S)
                self.assertTrue(m, "limits section missing")
                body = m.group(1)
                arabic = len(re.findall(r"[\u0600-\u06FF]", body))
                latin = len(re.findall(r"[A-Za-z]", body))
                self.assertGreater(arabic, latin)

    def test_sources_index_is_complete_and_regenerable(self):
        text = (ROOT / "docs/SOURCES.md").read_text(encoding="utf-8")
        self.assertNotIn("No sources recorded", text)
        before = text
        subprocess.run([sys.executable, str(ROOT / "docs/build_sources.py")], check=True,
                       capture_output=True)
        self.assertEqual(before, (ROOT / "docs/SOURCES.md").read_text(encoding="utf-8"))

    def test_ci_workflow_is_in_place(self):
        # Active location once pushed with workflow scope; until then the
        # prepared copy in docs/ is the source of truth and must exist.
        active = ROOT / ".github/workflows/ci.yml"
        prepared = ROOT / "docs/REPRODUCIBILITY_CI.yml"
        self.assertTrue(active.exists() or prepared.exists(),
                        "CI workflow missing from both .github/workflows/ and docs/")
        text = (active if active.exists() else prepared).read_text(encoding="utf-8")
        self.assertIn("compare_results", text)

    def test_repo_has_no_crlf_in_text_data(self):
        for f in ROOT.glob("**/*.csv"):
            if ".git" in f.parts:
                continue
            with self.subTest(file=str(f.relative_to(ROOT))):
                self.assertFalse(b"\r\n" in f.read_bytes()[:200_000], "CRLF line endings; run: sed -i s/\\r$// <file>")


if __name__ == "__main__":
    unittest.main()
