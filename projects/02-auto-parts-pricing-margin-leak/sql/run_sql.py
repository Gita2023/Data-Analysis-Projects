"""Run this project's SQL KPI queries against its CSV data (SQLite, in-memory).

Usage: python sql/run_sql.py
Loads every CSV in ../data/ as a table named after the file, then executes
each query in kpi_queries.sql and prints the first rows.
"""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(":memory:")
for csv in sorted((ROOT / "data").glob("*.csv")):
    pd.read_csv(csv).to_sql(csv.stem, con, index=False)
    print(f"loaded {csv.stem}")
queries = [q.strip() for q in (Path(__file__).parent / "kpi_queries.sql").read_text().split(";") if q.strip() and "SELECT" in q.upper()]
for i, q in enumerate(queries, 1):
    print(f"\n--- query {i} ---")
    print(pd.read_sql_query(q, con).to_string(index=False))
