-- Project 09 KPI queries (fully real published Mawani aggregates).
-- Annual total and transshipment share
SELECT t.period AS year, t.value AS total_teu, tr.value AS transshipment_teu,
       ROUND(100.0*tr.value/t.value,1) AS transshipment_share_pct
FROM published_aggregates t
JOIN published_aggregates tr ON tr.period=t.period AND tr.metric='container_transshipment'
WHERE t.metric='container_throughput_total' AND t.segment='Mawani-supervised ports'
ORDER BY t.period;
-- Gateway (imports+exports) by year
SELECT period AS year, SUM(value) AS gateway_teu FROM published_aggregates
WHERE metric IN ('container_imports','container_exports') GROUP BY period ORDER BY period;
-- Published monthly totals, 2025
SELECT period AS month, value AS total_teu FROM published_aggregates
WHERE metric='container_throughput_total_monthly' AND period LIKE '2025-%' ORDER BY period;
-- Source audit
SELECT source_type, press_only, COUNT(*) AS rows, COUNT(DISTINCT source_url) AS distinct_urls
FROM published_aggregates GROUP BY source_type, press_only;
