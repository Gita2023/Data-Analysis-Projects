-- Project 03 KPI queries (simulated data). Table: daily_sales_simulated
-- Runs on the RAW CSV: injected duplicates and spelling variants that the Python cleaning step removes are still present here.
SELECT category,
       ROUND(AVG(CASE WHEN ramadan_flag=1 THEN units_sold END),1) AS ramadan_avg_units,
       ROUND(AVG(CASE WHEN phase='baseline' THEN units_sold END),1) AS baseline_avg_units,
       ROUND(100.0*(AVG(CASE WHEN ramadan_flag=1 THEN units_sold END)/AVG(CASE WHEN phase='baseline' THEN units_sold END)-1),1) AS ramadan_uplift_pct
FROM daily_sales_simulated GROUP BY category ORDER BY ramadan_uplift_pct DESC;

SELECT phase, COUNT(*) AS category_days, ROUND(SUM(revenue_sar)/1e6,2) AS revenue_sar_m,
       ROUND(100.0*AVG(stockout_flag),2) AS stockout_rate_pct
FROM daily_sales_simulated GROUP BY phase ORDER BY stockout_rate_pct DESC;

SELECT promotion_flag, COUNT(*) AS category_days, ROUND(AVG(units_sold),1) AS avg_units,
       ROUND(AVG(discount_pct),1) AS avg_discount_pct
FROM daily_sales_simulated GROUP BY promotion_flag;
