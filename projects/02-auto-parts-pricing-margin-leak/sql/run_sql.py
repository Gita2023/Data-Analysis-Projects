"""Run SQL KPI queries against data/published_aggregates.csv (SQLite, in-memory).
Usage: python sql/run_sql.py
"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(":memory:")
with (ROOT / "data" / "published_aggregates.csv").open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
con.execute("CREATE TABLE published_aggregates (period TEXT, metric TEXT, segment TEXT,"
            " value REAL, unit TEXT, source TEXT, source_url TEXT, source_type TEXT,"
            " press_only TEXT, retrieved TEXT)")
con.executemany("INSERT INTO published_aggregates VALUES (?,?,?,?,?,?,?,?,?,?)",
                [(r["period"], r["metric"], r["segment"], float(r["value"]), r["unit"],
                  r["source"], r["source_url"], r["source_type"], r["press_only"],
                  r["retrieved"]) for r in rows])
print(f"loaded published_aggregates ({len(rows)} rows)")
queries = [q.strip() for q in (Path(__file__).parent / "kpi_queries.sql").read_text(encoding="utf-8").split(";")
           if q.strip() and "SELECT" in q.upper()]
for i, q in enumerate(queries, 1):
    print(f"\n--- query {i} ---")
    cur = con.execute(q)
    print(" | ".join(d[0] for d in cur.description))
    for row in cur.fetchall():
        print(" | ".join(str(x) for x in row))
