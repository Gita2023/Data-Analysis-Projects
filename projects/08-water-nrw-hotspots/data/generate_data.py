"""Validate the committed published-aggregates CSV (Project 8).

FULLY REAL DATA: every row is a published Saudi public aggregate transcribed
with one source URL per row. There is no simulated layer in this project.
This script generates nothing: it validates data/published_aggregates.csv
(schema, source flags, URLs, numeric values) and prints row counts.
Run: python data/generate_data.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "published_aggregates.csv"
FIELDS = ["period", "metric", "segment", "value", "unit", "source",
          "source_url", "source_type", "press_only", "retrieved"]


def main():
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == FIELDS, reader.fieldnames
        rows = list(reader)
    assert len(rows) >= 12, f"expected >=12 sourced rows, got {len(rows)}"
    seen = set()
    for r in rows:
        assert all(r[k].strip() for k in FIELDS), r
        assert r["source_url"].startswith("http"), r
        assert r["source_type"] in {"primary", "secondary"}, r
        assert r["press_only"] in {"true", "false"}, r
        float(r["value"])  # numeric
        key = (r["period"], r["metric"], r["segment"], r["unit"])
        assert key not in seen, f"duplicate row {key}"
        seen.add(key)
    primary = sum(r["source_type"] == "primary" for r in rows)
    press = sum(r["press_only"] == "true" for r in rows)
    print(f"validated {CSV_PATH.name}: {len(rows)} rows "
          f"({primary} primary, {len(rows) - primary} secondary, "
          f"{press} press-only)")


if __name__ == "__main__":
    main()
