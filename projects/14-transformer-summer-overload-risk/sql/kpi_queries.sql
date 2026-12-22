-- Project 14 KPI queries (fully real published aggregates + NASA POWER).
-- Tables: published_aggregates, nasa_power_daily_real.

-- Q1: source audit (every aggregate row must carry one URL and flags)
SELECT source_type, press_only, COUNT(*) AS rows,
       COUNT(DISTINCT source_url) AS distinct_urls,
       SUM(source_url IS NULL OR source_url = '') AS missing_urls
FROM published_aggregates
GROUP BY source_type, press_only;

-- Q2: peak load (2025 is press-only and must stay labelled)
SELECT period, metric, value, unit, source_type, press_only
FROM published_aggregates
WHERE metric IN ('Grid peak load', 'Peak load', 'Grid peak load growth',
                 'Peak load growth')
ORDER BY period, metric;

-- Q3: distribution fleet scale and derived average unit size
SELECT t.period, t.value AS transformers, c.value AS capacity_mva,
       ROUND(c.value * 1000.0 / t.value) AS avg_kva_derived
FROM published_aggregates t
JOIN published_aggregates c
  ON c.period = t.period
 AND c.metric = 'Distribution transformer capacity'
WHERE t.metric = 'Distribution transformers'
ORDER BY t.period;

-- Q4: consumption mix and losses, 2024 (GASTAT primary)
SELECT metric, value, unit
FROM published_aggregates
WHERE period = '2024'
  AND (metric LIKE '%share of electricity consumption'
       OR metric = 'Transmission and distribution losses')
ORDER BY value DESC;

-- Q5: real extreme-heat exposure by city and year (NASA POWER)
SELECT city, substr(date, 1, 4) AS year, COUNT(*) AS days,
       SUM(temperature_max_c >= 45) AS days_tmax_ge_45c,
       ROUND(MAX(temperature_max_c), 1) AS max_tmax_c,
       ROUND(AVG(CASE WHEN substr(date, 6, 2) IN ('06','07','08','09')
                      THEN temperature_max_c END), 1) AS summer_mean_tmax_c
FROM nasa_power_daily_real
GROUP BY city, year
ORDER BY city, year;
