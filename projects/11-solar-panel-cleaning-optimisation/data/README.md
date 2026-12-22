# Data — 11 Solar Cleaning Risk

Fully real data; no simulated layer and no generator. `generate_data.py` validates only.

## Files
- `nasa_power_daily_real.csv` — 4,384 real daily rows, 4 sites (Sakaka 29.97/40.21, Riyadh, NEOM area, Jeddah) × 2023-01-01–2025-12-31. Columns include `source`, `source_url` (the exact NASA POWER Daily API request per site), `source_type=primary`, `press_only=false`, `retrieved=2026-12-20` on every row.
- `published_aggregates.csv` — 28 rows, schema `period,metric,segment,value,unit,source,source_url,source_type,press_only,retrieved`. Published solar/renewable capacity (secondary, press-only) and peer-reviewed soiling evidence (primary).

## Sourcing rules
- Soiling/dust rows are included only because each is traceable to a published study (Sakaka IOP study; Al Garni 2022 review; KAUST 2023); ranges are stored as explicit low/high rows, never averaged into a point estimate.
- The earlier simulated plant-operations file was deleted; no plant, cost, tariff or water-use series is published in these sources.
- Aggregates retrieved 2026-12-22; NASA rows retrieved 2026-12-20.
