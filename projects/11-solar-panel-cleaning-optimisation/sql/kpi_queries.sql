-- Project 11 KPI queries (real NASA POWER daily + published aggregates).
-- Annual GHI and rain by site from real daily data
SELECT site, substr(date,1,4) AS year, ROUND(SUM(ghi_kwh_m2_day),0) AS ghi_kwh_m2,
       ROUND(SUM(precipitation_mm_day),0) AS rain_mm, ROUND(AVG(temperature_c),1) AS mean_temp_c
FROM nasa_power_daily_real GROUP BY site, year ORDER BY site, year;
-- Weather-risk proxies by site
SELECT site, COUNT(*) AS days,
       SUM(CASE WHEN precipitation_mm_day<1 THEN 1 ELSE 0 END) AS dry_days,
       SUM(CASE WHEN temperature_max_c>=45 THEN 1 ELSE 0 END) AS hot_days,
       SUM(CASE WHEN wind_speed_10m_ms>=6 THEN 1 ELSE 0 END) AS windy_days
FROM nasa_power_daily_real GROUP BY site ORDER BY site;
-- Published capacity and soiling evidence
SELECT period, metric, segment, value, unit, source_type FROM published_aggregates
ORDER BY metric, period;
-- Source audit
SELECT source_type, press_only, COUNT(*) AS rows FROM published_aggregates
GROUP BY source_type, press_only;
