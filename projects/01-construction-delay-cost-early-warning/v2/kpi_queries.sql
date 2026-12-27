-- Standalone SQL queries for the existing published_aggregates table.
-- Four mutually exclusive top-level cost categories; not the nested subcomponents.
SELECT period, segment, value AS yoy_pct, source_url
FROM published_aggregates
WHERE period='2025-12' AND metric='cci_component_change_yoy'
AND segment IN ('residential_basic_materials','residential_labour','residential_equipment_rental','residential_energy',
'non_residential_basic_materials','non_residential_labour','non_residential_equipment_rental','non_residential_energy')
ORDER BY segment;

-- Do not combine licence definitions with one another or compare as a time series.
SELECT period, metric, segment, value, unit FROM published_aggregates
WHERE metric LIKE '%licence%' OR metric LIKE '%permit%'
ORDER BY period, metric;
