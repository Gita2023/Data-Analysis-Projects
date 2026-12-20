-- Project 12 KPI queries (simulated hotel panel). Table: hotel_monthly_panel_simulated
-- Runs on the RAW CSV: injected duplicates and spelling variants that the Python cleaning step removes are still present here.
SELECT city, year, ROUND(100.0*SUM(sold_room_nights)/SUM(available_room_nights),1) AS occupancy_pct,
       ROUND(SUM(room_revenue_sar)/SUM(sold_room_nights),0) AS adr_sar,
       ROUND(SUM(room_revenue_sar)/SUM(available_room_nights),0) AS revpar_sar
FROM hotel_monthly_panel_simulated GROUP BY city, year ORDER BY city, year;

SELECT star_tier, ROUND(SUM(room_revenue_sar)/SUM(available_room_nights),0) AS revpar_sar,
       ROUND(100.0*SUM(sold_room_nights)/SUM(available_room_nights),1) AS occupancy_pct
FROM hotel_monthly_panel_simulated WHERE year=2025 GROUP BY star_tier ORDER BY revpar_sar DESC;

SELECT city, quarter, properties_opened, rooms_opened FROM city_supply_openings_simulated ORDER BY city, quarter;
