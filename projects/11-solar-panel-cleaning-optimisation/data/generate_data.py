"""Validate the published aggregates for this project. VALIDATES ONLY — writes nothing.

Fully real data: every row in data/published_aggregates.csv is a published
aggregate with exactly one source_url, a primary/secondary source_type and a
press_only flag. There is no simulated layer and this script generates none.
It fails loudly if the schema, sourcing flags or row count regress.
NASA daily file: also validates data/nasa_power_daily_real.csv carries
source/source_url/source_type/press_only/retrieved on every row.
"""
import csv, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCHEMA=["period","metric","segment","value","unit","source","source_url","source_type","press_only","retrieved"]
def main():
    path=ROOT/"data/published_aggregates.csv"
    rows=list(csv.DictReader(path.open(encoding="utf-8")))
    assert list(rows[0].keys())==SCHEMA, f"schema mismatch: {list(rows[0].keys())}"
    assert len(rows)>=12, f"only {len(rows)} sourced rows (<12)"
    for i,r in enumerate(rows,2):
        assert all(str(r[c]).strip() for c in SCHEMA), f"row {i}: empty field"
        float(r["value"])
        assert r["source_url"].startswith("http"), f"row {i}: source_url not a URL"
        assert r["source_type"] in ("primary","secondary"), f"row {i}: bad source_type"
        assert r["press_only"] in ("true","false"), f"row {i}: bad press_only"
        if r["press_only"]=="true": assert r["source_type"]=="secondary", f"row {i}: press-only must be secondary"
    sim=[p.name for p in (ROOT/"data").glob("*simulated*")]
    assert not sim, f"simulated files present: {sim}"
    prim=sum(r["source_type"]=="primary" for r in rows)
    print(f"OK {path.name}: {len(rows)} sourced rows ({prim} primary, {len(rows)-prim} secondary, "
          f"{sum(r['press_only']=='true' for r in rows)} press-only), "
          f"{len({r['source_url'] for r in rows})} distinct source URLs, no simulated files")

    nasa=list(csv.DictReader((ROOT/"data/nasa_power_daily_real.csv").open(encoding="utf-8")))
    assert len(nasa)>=4000
    for r in nasa:
        assert r["source_url"].startswith("https://power.larc.nasa.gov/api/")
        assert r["source_type"]=="primary" and r["press_only"]=="false" and r["retrieved"]
    print(f"OK nasa_power_daily_real.csv: {len(nasa)} real daily rows, "
          f"{len({r['source_url'] for r in nasa})} NASA POWER API URLs, all primary")

if __name__=="__main__":
    main()
