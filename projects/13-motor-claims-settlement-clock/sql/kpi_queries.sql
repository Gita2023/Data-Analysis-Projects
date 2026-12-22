-- Project 13 KPI queries (fully real published aggregates).
-- Table: published_aggregates (one row per published figure, with
-- source_url, source_type and press_only on every row).

-- Q1: source audit (every row must carry one URL and flags)
SELECT source_type, press_only, COUNT(*) AS rows,
       COUNT(DISTINCT source_url) AS distinct_urls,
       SUM(source_url IS NULL OR source_url = '') AS missing_urls
FROM published_aggregates
GROUP BY source_type, press_only;

-- Q2: motor premiums, claims (chart) and insured vehicles by year
SELECT period, metric, value, unit, source_type, press_only
FROM published_aggregates
WHERE metric IN ('Motor gross written premiums',
                 'Motor insurance claims (chart value)',
                 'Insured vehicles')
ORDER BY metric, period;

-- Q3: motor ratios (combined above 100 = above breakeven)
SELECT period, metric, value AS pct
FROM published_aggregates
WHERE metric IN ('Motor net combined ratio', 'Motor gross claims ratio',
                 'Motor attributable expense ratio')
ORDER BY metric, period;

-- Q4: complaint intensity by line, 2025
SELECT metric, value AS per_10000_active_insured
FROM published_aggregates
WHERE metric LIKE '%complaint intensity' AND period = '2025'
ORDER BY value DESC;

-- Q5: settlement-deadline rules (rules, not measured durations)
SELECT period, metric, value, unit, source_type, press_only
FROM published_aggregates
WHERE metric LIKE 'Settlement%' OR metric LIKE 'Acknowledgement%'
   OR metric LIKE 'Vehicle inspection obligation%'
ORDER BY value;
