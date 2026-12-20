-- Project 01 KPI queries (simulated data). Table: projects_simulated
-- Note: raw file (163 rows incl. duplicates the analysis cleans to 160), delay_pct is a fraction.
SELECT sector, COUNT(*) AS projects,
       ROUND(100.0*AVG(1-on_time_flag),1) AS late_pct,
       ROUND(100.0*AVG(over_budget_flag),1) AS over_budget_pct,
       ROUND(100*AVG(delay_pct),1) AS mean_delay_pct
FROM projects_simulated GROUP BY sector ORDER BY late_pct DESC;

SELECT CASE WHEN progress_pct_at_midpoint < 40 THEN 'under 40%'
            WHEN progress_pct_at_midpoint < 60 THEN '40-60%'
            ELSE '60%+' END AS midpoint_progress_band,
       COUNT(*) AS projects,
       ROUND(100.0*AVG(severe_delay_flag),1) AS severe_delay_pct
FROM projects_simulated GROUP BY 1 ORDER BY 1;

SELECT region, COUNT(*) AS projects,
       ROUND(SUM(contract_value_sar)/1e6,1) AS contract_value_sar_m,
       ROUND(AVG(change_orders_count),1) AS mean_change_orders,
       ROUND(AVG(material_delay_days),1) AS mean_material_delay_days
FROM projects_simulated GROUP BY region ORDER BY contract_value_sar_m DESC;
