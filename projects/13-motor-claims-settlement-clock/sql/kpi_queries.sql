-- Project 13 KPI queries (simulated claim lifecycle). Table: motor_claims_simulated
-- Runs on the RAW CSV: injected duplicates and spelling variants that the Python cleaning step removes are still present here.
-- Timestamps are 'YYYY-MM-DD HH:MM' so julianday() works in SQLite.
SELECT parts_availability, COUNT(*) AS claims,
       ROUND(AVG(julianday(payment_ts)-julianday(fnol_ts)),1) AS mean_days_fnol_to_payment
FROM motor_claims_simulated WHERE payment_ts IS NOT NULL GROUP BY parts_availability ORDER BY mean_days_fnol_to_payment DESC;

SELECT ROUND(AVG(julianday(inspection_done_ts)-julianday(fnol_ts)),1) AS fnol_to_inspection_days,
       ROUND(AVG(julianday(estimate_approved_ts)-julianday(inspection_done_ts)),1) AS inspection_to_approval_days,
       ROUND(AVG(julianday(parts_ready_ts)-julianday(workshop_start_ts)),1) AS workshop_to_parts_ready_days,
       ROUND(AVG(julianday(payment_ts)-julianday(repair_done_ts)),1) AS repair_to_payment_days
FROM motor_claims_simulated WHERE payment_ts IS NOT NULL;

SELECT workshop_tier, COUNT(*) AS claims,
       ROUND(100.0*AVG(CASE WHEN julianday(payment_ts)-julianday(fnol_ts)>30 THEN 1.0 ELSE 0 END),1) AS over_30_day_pct
FROM motor_claims_simulated WHERE payment_ts IS NOT NULL GROUP BY workshop_tier ORDER BY over_30_day_pct DESC;
