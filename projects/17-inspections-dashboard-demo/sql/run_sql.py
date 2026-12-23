"""Runs KPI queries against an in-memory demo register."""
import sqlite3
from pathlib import Path
con=sqlite3.connect(":memory:")
con.executescript("CREATE TABLE inspections(discipline TEXT,status TEXT);CREATE TABLE ncrs(contractor TEXT,closure_days REAL,closed INT);INSERT INTO inspections VALUES('Civil','Accepted'),('Civil','Rejected');INSERT INTO ncrs VALUES('Demo Contractor',9,1);")
q=(Path(__file__).parent/"kpi_queries.sql").read_text()
for stmt in [s for s in q.split(";") if "SELECT" in s.upper()]:
    print(con.execute(stmt).fetchall())
