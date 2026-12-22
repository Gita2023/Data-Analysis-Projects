-- Project 10 KPI queries (fully real published Hajj/Umrah aggregates).
SELECT period, value AS hajj_pilgrims, source_type FROM published_aggregates
WHERE metric='Hajj pilgrims total' ORDER BY period;
SELECT period, metric, value, unit FROM published_aggregates
WHERE metric LIKE 'Umrah%' ORDER BY period, metric;
-- Haramain published capacity
SELECT metric, value, unit, source_type FROM published_aggregates
WHERE segment='Haramain railway' ORDER BY metric;
-- Source audit
SELECT source_type, press_only, COUNT(*) AS rows, COUNT(DISTINCT source_url) AS distinct_urls
FROM published_aggregates GROUP BY source_type, press_only;
