# 12 — Hotel RevPAR & New Supply: Published Occupancy, ADR and Pipeline

## At a glance

**Headline finding:** In primary GASTAT data, Saudi hotel occupancy rose to 57.3% in 2025-Q4 (from 56.0%) while ADR fell to SAR 389 (from SAR 440), so derived RevPAR (occupancy × ADR) fell 9.5% to about SAR 223 — fuller hotels, lower rate. At the same time, Knight Frank puts rooms under construction or advanced planning at 94,500, equal to 55% of the 171,650 quality-stock rooms (derived ratio).

**Data:** Fully real published data, no simulated layer. `data/published_aggregates.csv`: 60 rows (24 primary GASTAT/DataSaudi/Knight Frank, 36 secondary/press-only JLL/Ministry/AJ&Co reporting), one source URL per row with `source_type` and `press_only` flags. Sources cover different universes and are never blended.

**Decision:** Underwrite new supply against rate pressure, not occupancy growth: published data show occupancy and ADR moving in opposite directions while a large pipeline is still to open. No single RevPAR forecast is quoted because published levels differ by definition across sources.

![GASTAT Q4](reports/figures/gastat_q4_occupancy_adr.svg)

## Findings (published data)

- Tourists 2025 (DataSaudi, primary): 123.0M total — 29.3M inbound, 93.3M domestic; religious purpose 48.3% of inbound.
- Regions 2025, all licensed facilities (secondary): Makkah 380,346 rooms, 52% occupancy, RevPAR SAR 196; Madinah 76,642 rooms, 73%, SAR 310; Riyadh 57,677 rooms, 62%, SAR 295. Identity checks (occupancy × ADR) match published RevPAR within rounding.
- Supply (Knight Frank, primary): quality stock 171,650 rooms (Sep 2025), 94,500 under construction/advanced planning, 358,000 planned at all stages; holy-city mega-projects account for over 252,000 planned rooms.
- City 2025 (JLL via secondary): Makkah ADR SAR 683 / 64% occupancy; Jeddah SAR 617 / 64%; Madinah SAR 458 / 76%.

![RevPAR by region](reports/figures/revpar_by_region.svg)
![Supply pipeline](reports/figures/supply_pipeline.svg)
![City ADR occupancy](reports/figures/city_adr_occupancy.svg)

## Limitations

- Occupancy/ADR/RevPAR levels are not comparable across sources (GASTAT licensed establishments vs Knight Frank quality stock vs secondary licensed-facility sets); compare within a source only.
- 36 of 60 rows are secondary/press-only (flagged per row); re-verify against primary releases before investment use.
- Pipeline rooms are announced/planned supply, not openings; per-project timing and completion are not published here.
- Derived RevPAR and the pipeline/stock ratio are arithmetic on published rounded inputs, labelled derived.
- No causal claim that new supply caused ADR/RevPAR moves; only published co-movement is reported.

## Skills demonstrated
Multi-source published-data harmonisation without blending definitions; RevPAR identity checks; supply-pipeline ratios; per-row primary/secondary + press-only flags; SQL KPI queries; standalone offline dashboard; Arabic summary.

## Source list
- GASTAT Tourism Establishments Statistics Q4 2025 (primary) — https://stats.gov.sa/documents/20117/2435281/Tourism+Establishments+Statistics+Q4+of+2025+EN.pdf/08283ea6-b020-e20e-a0c8-e8b6c0539eaf?t=1775958820923
- DataSaudi tourism sector page (primary) — https://datasaudi.sa/en/sector/tourism
- Knight Frank The Saudi Report, hospitality (primary) — https://www.knightfrank.ae/newsroom/article/2026/2/the-saudi-report-part-2-hospitality
- JLL / Ministry of Tourism figures via Hotelier Middle East (secondary, press-only) — https://dev.hoteliermiddleeast.com/saudi-arabia/what-2025-data-says-about-western-saudi-hotel-performance
- AJ&Co analysis of Ministry of Tourism 2025 data (secondary, press-only) — https://ajcosa.com/project/the-hospitality-sector-in-the-saudi-market/

## Run it
```bash
python data/generate_data.py   # validates only: schema, sourcing flags, no simulated files
python notebooks/analysis.py   # honest stats -> reports/results.json, reports/figures/*.svg, dashboard/index.html
python sql/run_sql.py          # SQL KPI queries against the published CSV(s)
# live dashboard: https://gita2023.github.io/Data-Analysis-Projects/projects/12-hotel-revpar-new-supply/dashboard/
# or open dashboard/index.html locally (standalone, works offline)
```
**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **Data:** [data/README.md](data/README.md)
