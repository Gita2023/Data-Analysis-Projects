-- Project 05 KPI queries. Tables: listings_simulated (simulated microdata), published_aggregates (published)
-- Runs on the RAW CSV: injected duplicates and spelling variants that the Python cleaning step removes are still present here.
SELECT city, property_type, COUNT(*) AS listings,
       ROUND(AVG(price_sar/area_sqm),0) AS mean_sar_per_sqm
FROM listings_simulated WHERE purpose='sale' AND property_type='apartment'
GROUP BY city, property_type ORDER BY mean_sar_per_sqm DESC;

SELECT city, quarter, COUNT(*) AS rent_listings, ROUND(AVG(price_sar),0) AS mean_annual_rent_sar
FROM listings_simulated WHERE purpose='rent' AND property_type='apartment'
GROUP BY city, quarter ORDER BY city, quarter;

SELECT s.city,
       ROUND(100.0*AVG(r.price_sar)/AVG(s.price_sar),2) AS rough_gross_yield_pct
FROM listings_simulated s JOIN listings_simulated r
  ON s.city=r.city AND s.property_type=r.property_type AND s.property_type='apartment'
 AND s.purpose='sale' AND r.purpose='rent' AND s.quarter=r.quarter AND s.district_tier=r.district_tier
GROUP BY s.city ORDER BY rough_gross_yield_pct DESC;

SELECT period, series, metric, value, source FROM published_aggregates ORDER BY period, series LIMIT 20;
