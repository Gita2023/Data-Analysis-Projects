# Data — 10 Hajj & Umrah Peak Capacity

Fully real published data; no simulated layer and no generator. `generate_data.py` validates only.

## File
`published_aggregates.csv` — 13 rows, schema `period,metric,segment,value,unit,source,source_url,source_type,press_only,retrieved`. One source URL per row: GASTAT Hajj totals/splits, published Umrah counts and Vision 2030 target, SPA Haramain capacity.

## Sourcing rules
- `primary` only where the URL is the issuing body (stats.gov.sa, spa.gov.sa); all other rows are `secondary` with `press_only=true`, including GASTAT figures reached through secondary summaries.
- The earlier simulated hourly operations file was deleted; no hourly demand series is published in these sources.
- Derived figures live in `reports/results.json` and are labelled derived; they are not rows in the CSV.
- Retrieved 2026-12-20.
