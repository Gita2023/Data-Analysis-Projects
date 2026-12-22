-- KPI queries on published_aggregates (one row per published aggregate,
-- one source URL per row, source_type primary/secondary, press_only flag).
-- Row counts by source type and press flag
SELECT source_type, press_only, COUNT(*) AS rows
FROM published_aggregates GROUP BY source_type, press_only ORDER BY 1, 2;

-- Coverage: periods and metrics present
SELECT COUNT(DISTINCT period) AS periods, COUNT(DISTINCT metric) AS metrics,
       COUNT(*) AS rows FROM published_aggregates;

-- Every metric/segment series with first/last period and value range
SELECT metric, segment, unit, COUNT(*) AS observations,
       MIN(period) AS first_period, MAX(period) AS last_period,
       MIN(CAST(value AS REAL)) AS min_value, MAX(CAST(value AS REAL)) AS max_value
FROM published_aggregates GROUP BY metric, segment, unit ORDER BY metric, segment;

-- Press-only rows that need primary-source verification before operational use
SELECT period, metric, segment, value, unit, source
FROM published_aggregates WHERE press_only = 'true' ORDER BY period, metric;
