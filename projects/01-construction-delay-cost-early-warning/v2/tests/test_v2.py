import importlib.util
import math
import unittest
from pathlib import Path
p=Path(__file__).resolve().parents[1]/"build.py"
spec=importlib.util.spec_from_file_location("build",p)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class ResearchTests(unittest.TestCase):
    def setUp(self): self.data=m.calculate(m.load())
    def test_all_source_rows(self): self.assertEqual(len(self.data["records"]),36)
    def test_audit_coverage(self): self.assertEqual(sum(self.data["source_audit_counts"].values()),36)
    def test_hierarchy(self):
        self.assertEqual(len(self.data["matched_components"]),4)
        self.assertEqual(self.data["sectors"]["residential"]["spread_pp"],9.7)
    def test_vintage(self):
        self.assertEqual(self.data["november_release"]["original_release_yoy"],1.0)
        self.assertEqual(self.data["november_release"]["stored_snapshot_yoy"],1.1)
    def test_scenario(self):
        r=m.scenario(1000000,[50,25,15,10],[.2,1.7,1.3,9.9])
        self.assertAlmostEqual(r["weighted_change_pct"],1.71)
        self.assertAlmostEqual(r["increment_sar"],17100)
        self.assertAlmostEqual(r["revised_budget_sar"],1017100)
    def test_invalid(self):
        for w in ([50,25,15,9],[-10,50,50,10],[math.nan,0,0,100]):
            with self.assertRaises(ValueError): m.scenario(1000000,w,[.2,1.7,1.3,9.9])
    def test_zero_cost(self):
        self.assertEqual(m.scenario(0,[50,25,15,10],[.2,1.7,1.3,9.9])["increment_sar"],0)
if __name__=="__main__": unittest.main()
