-- Project 10 KPI queries (simulated operations). Table: operations_hourly_simulated
-- Runs on the RAW CSV: injected duplicates and spelling variants that the Python cleaning step removes are still present here.
SELECT period, SUM(guest_arrivals) AS guest_arrivals, ROUND(MAX(wait_p90_min),1) AS worst_hour_p90_wait_min,
       ROUND(AVG(pct_within_15min),1) AS mean_pct_within_15min
FROM operations_hourly_simulated GROUP BY period ORDER BY worst_hour_p90_wait_min DESC;

SELECT hour, ROUND(AVG(guest_arrivals),0) AS mean_guest_arrivals, ROUND(AVG(desks_open),1) AS mean_desks_open,
       ROUND(AVG(wait_p90_min),1) AS mean_p90_wait_min
FROM operations_hourly_simulated WHERE period='Hajj peak days' GROUP BY hour ORDER BY hour;

SELECT period, ROUND(AVG(occupancy_pct),1) AS mean_occupancy_pct, SUM(delay_incidents) AS delay_incidents
FROM operations_hourly_simulated GROUP BY period ORDER BY mean_occupancy_pct DESC;
