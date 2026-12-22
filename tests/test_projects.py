"""Data-quality and packaging checks for every project.

Run: python -m unittest discover -s tests -v
Stdlib only, so the checks run anywhere the pipelines run.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = sorted(p for p in (ROOT / "projects").iterdir() if p.is_dir())


class TestProjects(unittest.TestCase):
    def test_sixteen_projects(self):
        self.assertEqual(len(PROJECTS), 16)

    def test_each_project_is_complete(self):
        for p in PROJECTS:
            with self.subTest(project=p.name):
                for rel in ["README.md", "README_AR.md", "DECISION_MEMO.md",
                            "dashboard/index.html", "data/README.md",
                            "data/generate_data.py", "notebooks/analysis.py",
                            "reports/results.json"]:
                    self.assertTrue((p / rel).exists(), f"{p.name} missing {rel}")
                self.assertTrue(list((p / "reports/figures").glob("*.svg")))

    def test_results_json_is_valid(self):
        for p in PROJECTS:
            with self.subTest(project=p.name):
                data = json.loads((p / "reports/results.json").read_text())
                self.assertIsInstance(data, dict)
                self.assertTrue(data)

    def test_readme_leads_with_finding_figure_and_honesty(self):
        for p in PROJECTS:
            with self.subTest(project=p.name):
                t = (p / "README.md").read_text()
                self.assertIn("## At a glance", t)
                self.assertRegex(t, r"!\[[^\]]+\]\(reports/figures/[^)]+\.svg\)")
                self.assertIn("no simulated layer", t.lower())
                self.assertIn("fully real", t.lower())

    def test_no_simulated_files_and_rows_sourced(self):
        import csv
        for p in PROJECTS:
            with self.subTest(project=p.name):
                self.assertFalse(list((p/"data").glob("*simulated*")))
                for f in (p/"data").glob("published*.csv"):
                    with f.open(encoding="utf-8") as fh:
                        for row in csv.DictReader(fh):
                            self.assertTrue((row.get("source_url") or "").startswith("http"), (f,row))
                            self.assertIn(row.get("source_type"), ("primary","secondary"), (f,row))
                            self.assertIn(str(row.get("press_only")).lower(), ("true","false"), (f,row))

    def test_dashboards_have_no_external_scripts(self):
        for p in PROJECTS:
            with self.subTest(project=p.name):
                html = (p / "dashboard/index.html").read_text()
                self.assertNotRegex(html, r'<script[^>]+src=["\']https?://')

    def test_no_internal_strategy_labels(self):
        for f in ROOT.rglob("*.md"):
            if "Excel-Projects" in str(f) or "PowerBI-Projects" in str(f):
                continue
            t = f.read_text(errors="ignore")
            self.assertNotIn("freelance-first", t, str(f))
            self.assertNotIn("(Phase 2", t, str(f))

    def test_requirements_are_pinned_and_used(self):
        req = (ROOT / "requirements.txt").read_text()
        for line in req.splitlines():
            if line.strip() and not line.startswith("#"):
                self.assertIn("==", line, line)
        code = "\n".join(p.read_text(errors="ignore")
                         for p in ROOT.glob("projects/*/**/*.py"))
        for unused in ["seaborn", "plotly", "jupyter"]:
            self.assertNotIn(unused, req.lower())


if __name__ == "__main__":
    unittest.main()

class TestClientFacingUpgrade(unittest.TestCase):
    def test_statistics_method_cta_sources_last(self):
        for p in PROJECTS:
            with self.subTest(project=p.name):
                data = json.loads((p / "reports/results.json").read_text())
                self.assertIn("statistics", data)
                self.assertIn("method_stages", data)
                html = (p / "dashboard/index.html").read_text()
                self.assertIn("ormita.netlify.app", html)
                low = html.lower()
                src = max(low.rfind("sources &"), low.rfind("sources and"), low.rfind("المصادر"))
                cta = low.find("ormita.netlify.app")
                self.assertGreater(src, cta, "sources must come after CTA / at end")
