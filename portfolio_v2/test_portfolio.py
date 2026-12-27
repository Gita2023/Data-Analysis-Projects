import unittest,json,subprocess,math
from pathlib import Path
from build import ROOT,S,load,analyse,scenario,build

class Portfolio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
    def test_coverage_and_traceability(self):
        rows_total=0
        for p in sorted((ROOT/"projects").glob("[0-9][0-9]-*")):
            if p.name[:2] not in S:continue
            with self.subTest(project=p.name):
                rows,_=load(p);rows_total+=len(rows)
                text=(p/"v2/index.html").read_text()
                d=json.loads(text.split('<script type="application/json" id="data">')[1].split('</script>')[0])
                self.assertEqual(len(d["rows"]),len(rows))
                self.assertEqual(d["id"],p.name[:2])
                self.assertEqual(sum(d["counts"].values()),len(rows))
                for r,published in zip(d["rows"],rows):
                    self.assertEqual(r[4],published["value"])
                    self.assertEqual(d["sources"][r[6]][1],published["url"])
                    self.assertEqual(r[7],published["row"])
                self.assertTrue(all(s["points"] for s in d["series"]))
        self.assertEqual(rows_total,809)
    def test_scenario_defaults(self):
        expected={"02":28,"03":700,"04":92,"05":6,"06":25,"07":25,"08":30,"09":80,"10":200,"11":100,"12":222.897,"13":82,"14":75,"15":45.5345,"16":1040000}
        for pid,s in S.items():
            kind,_,_,inputs=s[9]
            with self.subTest(project=pid): self.assertAlmostEqual(scenario(kind,[i[2] for i in inputs])[0],expected[pid],places=6)
    def test_invalid(self):
        for k,a in [("ratio",[0,1]),("bounded_ratio",[10,11]),("nrw",[10,11]),("growth",[100,-101]),("revpar",[20,101]),("margin",[20,10,101]),("menu",[1,-2,0])]:
            with self.assertRaises(ValueError):scenario(k,a)
    def test_derived_values(self):
        for pid,label in [("06","Derived Saudi share"),("09","Monthly reconciliation residual (total minus components)"),("12","Derived Q4 RevPAR"),("15","Employment identity rounding residual"),("16","Retail e-commerce growth premium")]:
            p=next((ROOT/"projects").glob(pid+"-*"));series,ex=analyse(pid,load(p)[0]);s=next(s for s in series if s["name"]==label)
            self.assertTrue(s["points"])
            self.assertTrue(all(math.isfinite(x["value"]) for x in s["points"]))
        p=next((ROOT/"projects").glob("09-*"));s=analyse("09",load(p)[0])[0][-1]
        self.assertTrue(any(abs(x["value"])>0 for x in s["points"]))
if __name__=="__main__":unittest.main()
