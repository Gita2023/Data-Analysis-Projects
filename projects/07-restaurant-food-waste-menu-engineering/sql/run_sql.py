"""Run sql/kpi_queries.sql against data/published_aggregates.csv (sqlite).
Run: python sql/run_sql.py
"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    con = sqlite3.connect(":memory:")
    with (ROOT / "data" / "published_aggregates.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cols = list(rows[0].keys())
    con.execute(f"CREATE TABLE published_aggregates ({', '.join(cols)})")
    con.executemany(
        f"INSERT INTO published_aggregates VALUES ({', '.join('?' * len(cols))})",
        [[r[c] for c in cols] for r in rows])
    sql = (ROOT / "sql" / "kpi_queries.sql").read_text(encoding="utf-8")
    for stmt in [s.strip() for s in sql.split(";") if s.strip() and "SELECT" in s.upper()]:
        cur = con.execute(stmt)
        print(" | ".join(d[0] for d in cur.description))
        for row in cur.fetchall():
            print(" | ".join(str(x) for x in row))
        print()


if __name__ == "__main__":
    main()
