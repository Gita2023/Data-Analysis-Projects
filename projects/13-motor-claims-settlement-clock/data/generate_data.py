"""Validate the published-aggregates table (Project 13). Validation only.

FULLY REAL DATA: every row in published_aggregates.csv was transcribed from
a published source (Insurance Authority / SAMA primary; secondary and
press-only rows flagged per row). This script generates nothing and writes
nothing: it checks the schema and provenance rules so a bad edit fails loudly.

Rules enforced: exact schema, >=12 rows, one http(s) source_url per row,
source_type in {primary, secondary}, press_only in {true, false} and only on
secondary rows, numeric values, no duplicate (period, metric, segment),
retrieved is an ISO date, and no simulated data files remain in data/.

Run: python data/generate_data.py
"""
import csv
import datetime
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parent
SCHEMA = ["period", "metric", "segment", "value", "unit", "source",
          "source_url", "source_type", "press_only", "retrieved"]


def main():
    path = DATA / "published_aggregates.csv"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == SCHEMA, f"schema mismatch: {reader.fieldnames}"
        rows = list(reader)
    assert len(rows) >= 12, f"only {len(rows)} rows"
    seen = set()
    for i, r in enumerate(rows, start=2):
        assert all(r[c].strip() for c in SCHEMA), f"line {i}: empty field"
        float(r["value"])  # numeric
        url = r["source_url"]
        assert url.startswith(("http://", "https://")) and " " not in url \
            and ";" not in url, f"line {i}: source_url is not one URL"
        assert r["source_type"] in {"primary", "secondary"}, f"line {i}"
        assert r["press_only"] in {"true", "false"}, f"line {i}"
        if r["press_only"] == "true":
            assert r["source_type"] == "secondary", f"line {i}: press-only must be secondary"
        datetime.date.fromisoformat(r["retrieved"])
        key = (r["period"], r["metric"], r["segment"])
        assert key not in seen, f"duplicate row {key}"
        seen.add(key)
    simulated = [p.name for p in DATA.glob("*simulated*")]
    assert not simulated, f"simulated files must not exist: {simulated}"
    print(f"OK {path.name}: {len(rows)} rows, "
          f"{Counter(r['source_type'] for r in rows)}, "
          f"press_only={sum(r['press_only'] == 'true' for r in rows)}, "
          f"{len({r['source_url'] for r in rows})} distinct source URLs, "
          "no simulated files. Validation only; nothing written.")


if __name__ == "__main__":
    main()
