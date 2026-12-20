-- Project 09 KPI queries. Tables: published_annual_mawani (published), port_month_simulated (simulated layer)
-- Runs on the RAW CSV: injected duplicates and spelling variants that the Python cleaning step removes are still present here.
SELECT year, total_teu, transshipment_teu,
       ROUND(100.0*transshipment_teu/total_teu,1) AS transshipment_share_pct,
       ROUND(100.0*(total_teu*1.0/LAG(total_teu) OVER (ORDER BY year)-1),1) AS yoy_pct
FROM published_annual_mawani ORDER BY year;

SELECT year, ROUND(SUM(teu_simulated)/1e6,2) AS sim_teu_m,
       ROUND(100.0*SUM(transshipment_teu_simulated)/SUM(teu_simulated),1) AS sim_transshipment_pct
FROM port_month_simulated GROUP BY year ORDER BY year;

SELECT port, ROUND(AVG(berth_occupancy_pct_simulated),1) AS mean_berth_occupancy_pct,
       ROUND(AVG(dwell_days_simulated),2) AS mean_dwell_days
FROM port_month_simulated GROUP BY port ORDER BY mean_berth_occupancy_pct DESC;
