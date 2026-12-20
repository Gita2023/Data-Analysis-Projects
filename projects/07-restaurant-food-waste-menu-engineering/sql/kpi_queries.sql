-- Project 07 KPI queries (simulated data).
-- Tables: daily_item_sales_simulated, waste_log_simulated
SELECT branch, ROUND(SUM(revenue_sar)/1e6,2) AS revenue_sar_m,
       ROUND(100.0*SUM(food_cost_sar)/SUM(revenue_sar),1) AS food_cost_pct,
       ROUND(100.0*SUM(revenue_delivery_sar)/SUM(revenue_sar),1) AS delivery_revenue_pct
FROM daily_item_sales_simulated GROUP BY branch ORDER BY revenue_sar_m DESC;

SELECT waste_reason, ROUND(SUM(waste_cost_sar)/1e3,0) AS waste_cost_sar_k,
       ROUND(100.0*SUM(waste_cost_sar)/(SELECT SUM(waste_cost_sar) FROM waste_log_simulated),1) AS share_pct
FROM waste_log_simulated GROUP BY waste_reason ORDER BY waste_cost_sar_k DESC;

SELECT ramadan, ROUND(AVG(waste_cost_sar),0) AS mean_daily_waste_cost_sar,
       ROUND(AVG(forecast_error_pct),1) AS mean_forecast_error_pct
FROM waste_log_simulated GROUP BY ramadan;
