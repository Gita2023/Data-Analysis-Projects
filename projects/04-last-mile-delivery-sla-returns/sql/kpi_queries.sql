-- Project 04 KPI queries (simulated data). Table: orders_simulated
SELECT payment_method, COUNT(*) AS orders,
       ROUND(100.0*AVG(on_time),1) AS on_time_pct,
       ROUND(100.0*AVG(1-delivered),1) AS failed_pct,
       ROUND(100.0*AVG(returned),1) AS returned_pct
FROM orders_simulated GROUP BY payment_method;

SELECT zone_type, COUNT(*) AS orders,
       ROUND(100.0*AVG(on_time),1) AS on_time_pct,
       ROUND(AVG(attempts),2) AS mean_attempts
FROM orders_simulated GROUP BY zone_type ORDER BY on_time_pct;

SELECT failure_reason, COUNT(*) AS failures,
       ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM orders_simulated WHERE failure_reason IS NOT NULL),1) AS share_pct
FROM orders_simulated WHERE failure_reason IS NOT NULL
GROUP BY failure_reason ORDER BY failures DESC;
