-- KPI queries for a production inspection register (demo structure)
SELECT discipline, COUNT(*) AS inspections FROM inspections GROUP BY discipline;
SELECT status, COUNT(*) AS n FROM inspections GROUP BY status;
SELECT contractor, AVG(closure_days) AS avg_closure_days FROM ncrs WHERE closed=1 GROUP BY contractor;
