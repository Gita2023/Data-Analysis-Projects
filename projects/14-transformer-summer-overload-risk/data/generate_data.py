"""Validate the published-aggregates + NASA POWER tables (Project 14).

Validation only: this script generates nothing and writes nothing.
FULLY REAL DATA: published_aggregates.csv rows were transcribed from
published sources (SEC / GASTAT primary; secondary and press-only rows
flagged per row) and nasa_power_daily_real.csv is real NASA POWER daily
reanalysis for Riyadh, Jeddah and Dammam, 2023-2025.

Rules enforced: exact aggregate schema, >=12 rows, one http(s) source_url
per row, source_type in {primary, secondary}, press_only in {true, false}
and only on secondary rows, numeric values, no duplicate
(period, metric, segment), ISO retrieved dates, no simulated files in
data/, and NASA coverage (3 cities x 1096 days, 2023-01-01..2025-12-31,
no missing temperatures, one source_url per row).

Run: python data/generate_data.py
"""
import csv
import datetime
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parent
SCHEMA = ["period", "metric", "segment", "value", "unit", "source",
          "source_url", "source_type", "press_only", "retrieved"]


def validate_aggregates():
    path = DATA / "published_aggregates.csv"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == SCHEMA, f"schema mismatch: {reader.fieldnames}"
        rows = list(reader)
    assert len(rows) >= 12, f"only {len(rows)} rows"
    seen = set()
    for i, r in enumerate(rows, start=2):
        assert all(r[c].strip() for c in SCHEMA), f"line {i}: empty field"
        float(r["value"])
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
    print(f"OK {path.name}: {len(rows)} rows, "
          f"{Counter(r['source_type'] for r in rows)}, "
          f"press_only={sum(r['press_only'] == 'true' for r in rows)}, "
          f"{len({r['source_url'] for r in rows})} distinct source URLs.")


def validate_nasa():
    path = DATA / "nasa_power_daily_real.csv"
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cities = Counter(r["city"] for r in rows)
    assert set(cities) == {"Riyadh", "Jeddah", "Dammam"}, cities
    assert all(n == 1096 for n in cities.values()), cities
    dates = [datetime.date.fromisoformat(r["date"]) for r in rows]
    assert min(dates) == datetime.date(2023, 1, 1)
    assert max(dates) == datetime.date(2025, 12, 31)
    for r in rows:
        float(r["temperature_max_c"]); float(r["temperature_mean_c"])
        assert r["source_url"].startswith("https://power.larc.nasa.gov/")
        datetime.date.fromisoformat(r["retrieved"])
    print(f"OK {path.name}: {len(rows)} rows, {dict(cities)}, "
          "2023-01-01..2025-12-31, no missing temperatures.")


def main():
    simulated = [p.name for p in DATA.glob("*simulated*")]
    assert not simulated, f"simulated files must not exist: {simulated}"
    validate_aggregates()
    validate_nasa()
    print("No simulated files. Validation only; nothing written.")


if __name__ == "__main__":
    main()
