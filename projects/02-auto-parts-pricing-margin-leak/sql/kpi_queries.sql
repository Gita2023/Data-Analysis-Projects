-- KPI queries on published_aggregates (fully real published data, no simulated layer).
-- 1. Row counts by source type and press-only flag
SELECT source_type, press_only, COUNT(*) AS rows_count
FROM published_aggregates GROUP BY source_type, press_only ORDER BY source_type, press_only;

-- 2. Coverage: metrics, periods, distinct sources
SELECT COUNT(*) AS rows_count, COUNT(DISTINCT metric) AS metrics,
       COUNT(DISTINCT period) AS periods, COUNT(DISTINCT source_url) AS sources
FROM published_aggregates;

-- 3. Every published value, traceable to its source
SELECT period, metric, segment, value, unit, source_type, press_only, source_url
FROM published_aggregates ORDER BY metric, segment, period;

-- 4. Change between first and last period for repeated metric/segment/unit series
SELECT metric, segment, unit, MIN(period) AS first_period, MAX(period) AS last_period,
       COUNT(*) AS observations
FROM published_aggregates GROUP BY metric, segment, unit
HAVING COUNT(*) > 1 ORDER BY metric, segment;
