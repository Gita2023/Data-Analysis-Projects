-- Project 12 KPI queries (fully real published hotel/tourism aggregates).
-- GASTAT Q4 occupancy vs ADR (primary)
SELECT period, metric, value, unit FROM published_aggregates
WHERE source LIKE 'GASTAT%' AND metric LIKE 'Hotel%' ORDER BY period, metric;
-- Regional RevPAR 2025 (secondary, flagged)
SELECT segment AS region, value AS revpar_sar, source_type FROM published_aggregates
WHERE metric='RevPAR, all licensed facilities' ORDER BY value DESC;
-- Supply pipeline (Knight Frank, primary)
SELECT period, metric, value, unit FROM published_aggregates
WHERE source LIKE 'Knight Frank%' ORDER BY metric;
-- Source audit
SELECT source_type, press_only, COUNT(*) AS rows, COUNT(DISTINCT source_url) AS distinct_urls
FROM published_aggregates GROUP BY source_type, press_only;
