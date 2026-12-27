import importlib.util
import math
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1]/"build.py"
spec=importlib.util.spec_from_file_location("build",path)
core=importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)

class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=core.build(core.ROOT)
    def test_all_projects(self):
        self.assertEqual([p["id"] for p in self.data["projects"]],list(core.SECTORS))
        self.assertTrue(all(p["rows"]>0 for p in self.data["projects"]))
    def test_no_invalid_rows(self):
        self.assertEqual(self.data["quality"]["errors"],[])
    def test_totals(self):
        quality=self.data["quality"]
        self.assertEqual(quality["total_rows"],len(self.data["records"]))
        self.assertEqual(quality["primary"]+quality["secondary"],quality["total_rows"])
        self.assertLessEqual(quality["press_only"],quality["total_rows"])
    def test_record_keys_and_provenance(self):
        rows=self.data["records"]
        self.assertEqual(len(rows),len({r["record_id"] for r in rows}))
        for r in rows:
            self.assertEqual(set(r),set(core.FIELDS))
            self.assertTrue(math.isfinite(r["value"]))
            self.assertTrue((core.ROOT/r["file"]).is_file())
    def test_labor_dimensions_and_retail(self):
        labor=[r for r in self.data["records"] if r["project_id"]=="15"]
        retail=[r for r in self.data["records"] if r["project_id"]=="16"]
        self.assertTrue(all(r["sex"] and r["population"] and r["unit"]=="percent" for r in labor))
        self.assertTrue(all(r["segment"] and r["unit"]=="percent" for r in retail))
    def test_invalid_value_is_rejected(self):
        raw={"period":"2025","metric":"x","segment":"all","value":"nan","unit":"percent",
             "source":"Test","source_url":"https://example.org","source_type":"primary",
             "press_only":"false","retrieved":"2026-12-22"}
        with self.assertRaises(ValueError): core.normalize(raw,"01-construction","file.csv",2)

if __name__=="__main__": unittest.main()
