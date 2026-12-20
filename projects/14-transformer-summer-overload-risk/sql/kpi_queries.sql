-- Project 14 KPI queries. Tables: transformers_simulated, transformer_monthly_simulated, fleet_daily_simulated, events_simulated
-- Runs on the RAW CSV: injected duplicates and spelling variants that the Python cleaning step removes are still present here.
SELECT substr(month,1,4) AS year, COUNT(DISTINCT transformer_id) AS units_overloaded_at_least_once
FROM transformer_monthly_simulated
WHERE overload_days>0 AND substr(month,6,2) IN ('06','07','08','09')
GROUP BY substr(month,1,4) ORDER BY year;

SELECT lower(trim(t.city)) AS city, COUNT(DISTINCT m.transformer_id) AS overloaded_units, SUM(m.overload_days) AS overload_unit_days,
       ROUND(SUM(m.equivalent_ageing_hours),0) AS ageing_hours
FROM transformer_monthly_simulated m JOIN transformers_simulated t USING (transformer_id)
WHERE substr(m.month,1,4)='2025' AND substr(m.month,6,2) IN ('06','07','08','09') AND m.overload_days>0
GROUP BY lower(trim(t.city)) ORDER BY overload_unit_days DESC;

SELECT t.cooling_type, COUNT(*) AS failure_events
FROM events_simulated e JOIN transformers_simulated t USING (transformer_id)
WHERE e.event_type NOT LIKE '%inspect%' GROUP BY t.cooling_type;

SELECT city, ROUND(MAX(fleet_peak_mw),1) AS max_fleet_peak_mw, ROUND(MAX(temperature_max_c),1) AS max_tmax_c
FROM fleet_daily_simulated GROUP BY city;
