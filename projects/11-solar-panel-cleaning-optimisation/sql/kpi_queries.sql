-- Project 11 KPI queries. Tables: plant_daily_operations_simulated, nasa_power_daily_real (real weather)
-- Runs on the RAW CSV: injected duplicates and spelling variants that the Python cleaning step removes are still present here.
SELECT season, ROUND(AVG(soiling_loss_pct),2) AS mean_soiling_loss_pct,
       ROUND(SUM(soiling_loss_mwh),0) AS lost_mwh, SUM(dust_event_flag) AS dust_event_days
FROM plant_daily_operations_simulated GROUP BY season ORDER BY mean_soiling_loss_pct DESC;

SELECT SUM(cleaning_event) AS cleans, ROUND(SUM(cleaning_cost_sar),0) AS cleaning_cost_sar,
       ROUND(SUM(water_used_m3),0) AS water_m3, ROUND(100.0*SUM(soiling_loss_mwh)/SUM(clean_potential_mwh),2) AS yield_loss_pct
FROM plant_daily_operations_simulated;

SELECT site, ROUND(AVG(ghi_kwh_m2_day),2) AS mean_ghi, ROUND(AVG(temperature_max_c),1) AS mean_tmax_c,
       ROUND(SUM(precipitation_mm_day),0) AS total_rain_mm
FROM nasa_power_daily_real GROUP BY site ORDER BY mean_ghi DESC;
