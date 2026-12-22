-- Q1: source-type audit (every row must carry a URL and a flag)
SELECT source_type, press_only, COUNT(*) AS rows,
       COUNT(DISTINCT source_url) AS distinct_urls,
       SUM(source_url IS NULL OR source_url = '') AS missing_urls
FROM published_retail_trade GROUP BY source_type, press_only;

-- Q2: general operating-revenue growth by quarter
SELECT quarter, value_pct AS general_revenue_yoy_pct
FROM published_retail_trade
WHERE measure = 'operating_revenues_yoy' AND activity = 'general'
ORDER BY quarter;

-- Q3: retail e-commerce premium over retail revenue growth (pp)
SELECT e.quarter, e.value_pct AS retail_ecommerce_yoy,
       r.value_pct AS retail_revenue_yoy,
       ROUND(e.value_pct - r.value_pct, 1) AS premium_pp
FROM published_retail_trade e
JOIN published_retail_trade r
  ON r.quarter = e.quarter AND r.activity = 'retail'
 AND r.measure = 'operating_revenues_yoy'
WHERE e.measure = 'ecommerce_sales_yoy' AND e.activity = 'retail'
ORDER BY e.quarter;

-- Q4: latest quarter snapshot, all measures
SELECT measure, activity, value_pct
FROM published_retail_trade
WHERE quarter = (SELECT MAX(quarter) FROM published_retail_trade)
ORDER BY measure, activity;
