-- Project 02 KPI queries (simulated data). Table: quotes_simulated
-- Note: discount_pct and margin_pct are fractions in the raw file.
SELECT payment_terms, stock_available, COUNT(*) AS quotes,
       ROUND(100.0*AVG(outcome='Won'),1) AS win_pct,
       ROUND(100*AVG(discount_pct),1) AS mean_discount_pct
FROM quotes_simulated GROUP BY payment_terms, stock_available
ORDER BY payment_terms, stock_available;

SELECT lost_reason, COUNT(*) AS lost_quotes,
       ROUND(SUM(quoted_price_sar*quantity)/1e6,2) AS lost_value_sar_m
FROM quotes_simulated WHERE outcome='Lost'
GROUP BY lost_reason ORDER BY lost_value_sar_m DESC;

SELECT customer_segment, COUNT(*) AS quotes,
       ROUND(100.0*AVG(outcome='Won'),1) AS win_pct,
       ROUND(100*AVG(margin_pct),1) AS mean_margin_pct
FROM quotes_simulated GROUP BY customer_segment ORDER BY win_pct DESC;
