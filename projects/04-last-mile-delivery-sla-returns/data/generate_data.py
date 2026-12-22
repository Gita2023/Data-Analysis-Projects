"""Validate the committed published-aggregates CSV. Generates nothing.

Fully real data only, no simulated layer: every row must carry a source URL,
a primary/secondary flag, and a press_only flag consistent with that type
(press-only figures are always secondary and labelled as such).
Run: python data/generate_data.py
"""
import csv
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent / "published_aggregates.csv"
FIELDS = ["period", "metric", "segment", "value", "unit", "source",
          "source_url", "source_type", "press_only", "retrieved"]


def main():
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == FIELDS, f"schema mismatch: {reader.fieldnames}"
        rows = list(reader)
    assert len(rows) >= 12, f"only {len(rows)} rows"
    for i, r in enumerate(rows, 2):
        assert all((r[k] or "").strip() for k in FIELDS), f"line {i}: empty field"
        assert r["source_url"].startswith(("http://", "https://")), f"line {i}: bad source_url"
        assert r["source_type"] in ("primary", "secondary"), f"line {i}: bad source_type"
        assert r["press_only"] in ("true", "false"), f"line {i}: bad press_only"
        if r["press_only"] == "true":
            assert r["source_type"] == "secondary", f"line {i}: press_only must be secondary"
        float(r["value"])  # numeric value required
    primary = sum(r["source_type"] == "primary" for r in rows)
    press = sum(r["press_only"] == "true" for r in rows)
    print(f"OK {CSV_PATH.name}: {len(rows)} rows "
          f"({primary} primary, {len(rows) - primary} secondary, {press} press-only); nothing generated")


if __name__ == "__main__":
    main()
