# Data — 12 Hotel RevPAR & New Supply

Fully real published data; no simulated layer and no generator. `generate_data.py` validates only.

## File
`published_aggregates.csv` — 60 rows, schema `period,metric,segment,value,unit,source,source_url,source_type,press_only,retrieved`. One source URL per row; `segment` carries the geography/universe (Saudi Arabia, city, or region).

## Sourcing rules
- `primary` only for GASTAT, DataSaudi and the Knight Frank report itself; Hotelier Middle East and AJ&Co rows are `secondary` with `press_only=true` even when they cite JLL/Ministry figures.
- Universes differ by source (licensed establishments vs quality stock vs all licensed facilities) and are kept in separate rows — never averaged or blended.
- The earlier simulated hotel panel and city-openings files were deleted.
- Retrieved 2026-12-20.
