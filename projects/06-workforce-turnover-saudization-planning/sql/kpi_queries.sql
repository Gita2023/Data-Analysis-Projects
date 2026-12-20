-- Project 06 KPI queries (simulated HR data). Table: employees_simulated
-- Runs on the RAW CSV: injected duplicates and spelling variants that the Python cleaning step removes are still present here.
SELECT department, COUNT(*) AS employees,
       ROUND(100.0*AVG(CASE WHEN exit_date IS NOT NULL THEN 1.0 ELSE 0 END),1) AS exit_pct,
       ROUND(100.0*AVG(CASE WHEN exit_date IS NOT NULL AND tenure_months<=12 THEN 1.0 ELSE 0 END),1) AS early_exit_pct
FROM employees_simulated GROUP BY department ORDER BY early_exit_pct DESC;

SELECT nationality_group, COUNT(*) AS employees,
       ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM employees_simulated),1) AS share_pct,
       ROUND(100.0*AVG(CASE WHEN exit_date IS NOT NULL THEN 1.0 ELSE 0 END),1) AS exit_pct
FROM employees_simulated GROUP BY nationality_group;

SELECT exit_reason, COUNT(*) AS exits
FROM employees_simulated WHERE exit_date IS NOT NULL GROUP BY exit_reason ORDER BY exits DESC;

SELECT CASE WHEN onboarding_score<60 THEN 'under 60' WHEN onboarding_score<80 THEN '60-79' ELSE '80+' END AS onboarding_band,
       COUNT(*) AS employees,
       ROUND(100.0*AVG(CASE WHEN exit_date IS NOT NULL AND tenure_months<=12 THEN 1.0 ELSE 0 END),1) AS early_exit_pct
FROM employees_simulated GROUP BY 1 ORDER BY 1;
