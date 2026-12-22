# 11 — Solar Cleaning Risk: Real Weather, Published Soiling Evidence

## At a glance

**Headline finding:** The four Saudi sites all receive over 2,100 kWh/m²/yr in real NASA POWER daily data (2023–2025), but rain rarely resets dust: dry days (<1 mm) are 92–99% of days and the longest dry spell reaches 616 days at the NEOM-area point. Published evidence puts Sakaka soiling losses at 5–20% (2020–2024 study) with optimal mechanised cleaning intervals of 15 days (dry), 30 days (wet) and 18 days (yearly) — quoted from the study, not re-optimised here.

**Data:** Fully real data, no simulated layer. (1) `data/nasa_power_daily_real.csv`: 4,384 real daily rows (Sakaka, Riyadh, NEOM area, Jeddah × 1,096 days), NASA POWER API URL, `source_type=primary` and `press_only=false` on every row. (2) `data/published_aggregates.csv`: 28 rows (13 primary peer-reviewed soiling studies, 15 secondary/press-only GASTAT/IRENA capacity transcriptions), one source URL per row.

**Decision:** Use the published Sakaka interval range as the starting hypothesis for arid Saudi plants and measure site soiling ratio before fixing a schedule; use the real weather series to time cleans around the summer GHI peak and long dry spells. No single optimal interval or cost saving is claimed without plant data.

![Site GHI](reports/figures/site_ghi.svg)

## Findings (real weather + published studies)

| Site | GHI kWh/m²/yr | Mean temp °C | Rain mm/yr | Longest dry spell | Hot days ≥45°C/yr | Windy days ≥6 m/s/yr |
|---|---:|---:|---:|---:|---:|---:|
| Sakaka | 2,215 | 21.6 | 92 | 247 d | 2.3 | 15.0 |
| Riyadh | 2,180 | 26.4 | 106 | 265 d | 30.7 | 19.0 |
| NEOM area | 2,290 | 27.3 | 16 | 616 d | 0.3 | 56.7 |
| Jeddah | 2,219 | 30.5 | 143 | 137 d | 3.7 | 33.7 |

- Published capacity: installed solar PV 390 MW (2022) → 2,390 MW (2023) → 6,151 MW (2024) → 11,882 MW (2025, IRENA via secondary, may be provisional); GASTAT operating renewables 6,551 MW (2024) → 12,313 MW (2025) via secondary report.
- Published soiling evidence: Sakaka losses 5–20%; review range for Saudi PV performance reduction 2–50%, a single sandstorm −20%, Dhahran uncleaned 6 months >50% drop (Al Garni 2022); Arabian Peninsula dust attenuation ≈3.3%/day and soiling upper limit ≈12.75%/week (KAUST 2023 modelling).

![Monthly GHI](reports/figures/monthly_ghi.svg)
![Weather risk](reports/figures/weather_risk.svg)
![Solar capacity](reports/figures/solar_capacity.svg)

## Limitations

- NASA POWER is gridded satellite/reanalysis at point coordinates, not ground pyranometer or plant SCADA data.
- Dry-spell, wind and heat counts are weather-risk proxies computed from real daily data — dust deposition and soiling themselves are not measured here, and no causal wind→soiling claim is made.
- Soiling figures are from published studies at specific sites/periods; they are not measurements at the four weather sites and must not be used as site soiling rates.
- Capacity rows are secondary transcriptions of GASTAT/IRENA (flagged press-only); IRENA 2025 may be provisional.
- A real cleaning schedule needs measured soiling ratio, cleaning cost, water limits and tariff — none is published in these sources, so none is invented.

## Skills demonstrated
Real open-data API acquisition with per-row provenance; weather-risk statistics from 4,384 daily rows; published-evidence synthesis with primary/secondary flags; SQL queries over daily + aggregate tables; standalone offline dashboard; Arabic summary.

## Source list
- NASA POWER Daily API (primary, per-site URL on every daily row) — https://power.larc.nasa.gov/docs/services/api/
- Sakaka soiling/cleaning study, IOP (primary) — https://iopscience.iop.org/article/10.1088/2631-8695/ae7d96
- Al Garni (2022), Energies 15, 8033 (primary) — https://doi.org/10.3390/en15218033
- Stenchikov et al. (2023), KAUST (primary) — https://repository.kaust.edu.sa/server/api/core/bitstreams/a3cf48c1-a662-458a-a7a1-1d03d28bd111/content
- GASTAT Renewable Energy Statistics via Qoyod (secondary, press-only) — https://www.qoyod.com/wp-content/uploads/2026/09/qoyod-saudi-renewable-energy-en.pdf
- IRENA Renewable Energy Statistics 2026 via progrss (secondary, press-only) — https://progrss.com/p/437-saudi-overtook-uae-gulf-solar?t=new-routes

## Run it
```bash
python data/generate_data.py   # validates only: schema, sourcing flags, no simulated files
python notebooks/analysis.py   # honest stats -> reports/results.json, reports/figures/*.svg, dashboard/index.html
python sql/run_sql.py          # SQL KPI queries against the published CSV(s)
# live dashboard: https://gita2023.github.io/Data-Analysis-Projects/projects/11-solar-panel-cleaning-optimisation/dashboard/
# or open dashboard/index.html locally (standalone, works offline)
```
**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **Data:** [data/README.md](data/README.md)
