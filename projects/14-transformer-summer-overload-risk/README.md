# 14 — Saudi Grid Peak, Transformer Fleet and Summer Heat

## At a glance

**Headline finding:** Saudi grid peak load was 74.8 GW in 2024 (+5.8%, SEC primary) and a press-only-reported **77.1 GW in 2025** (+3% reported). The distribution fleet expanded about 8% in 2024 to **697,068 transformers / 378,624 MVA** (SEC primary), while real NASA POWER heat exposure concentrated in Riyadh: **92 days at or above 45°C in 2023–2025**, vs 18 in Dammam and 11 in Jeddah. Public data sizes the system and the heat; it cannot locate overloaded units.

**Data:** Fully real data, no simulated layer. 42 published-aggregate rows (28 primary SEC/GASTAT, 14 secondary and press-only) each with one source URL, `source_type` and `press_only` flags, plus 3,288 real NASA POWER daily rows (Riyadh, Jeddah, Dammam; 2023-01-01–2025-12-31). The earlier simulated transformer fleet has been deleted; no unit-level overload, ageing or failure number is claimed.

**Decision:** Use public aggregates for capacity context and heat-exposure screening only. Ranking actual transformers requires the operator's smart-meter/loading data — press-only reporting says Saudi Energy already monitors roughly 700,000 transformers and predicts overloads up to three months ahead; verify that against a primary release before relying on it.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) · **Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Saudi grid peak load](reports/figures/peak_load.svg)

> **Sensitivity — what is assumed vs robust:** Nothing here is simulated, so there are no generator assumptions to recover. Robust: SEC/GASTAT primary fleet, peak and mix figures, and NASA POWER reanalysis temperatures. Fragile: every 2025 and smart-meter figure is press-only, derived averages inherit published rounding, and three summers of reanalysis at three city points do not describe feeder-level conditions. No single peak or overload forecast is quoted from annual aggregates.

**Problem.** Summer overload risk is a unit-level question — which transformers, on which feeders, at what loading — but unit-level Saudi loading data is not public. This project answers the publicly answerable version: how fast peak and fleet scale are growing, where extreme heat exposure concentrates, and what monitoring capability is reported to exist. It does not pretend aggregates can rank assets.

**Data honesty — plain statement on sources.** 28 rows are primary: Saudi Electricity Company FY2024 earnings release (16 rows) and GASTAT Electrical/Household Energy Statistics 2024 (12 rows). 14 rows are **press-only** (`press_only = true`, also secondary): Saudi Energy FY2025 results via Saudi Press Agency reporting (8 rows) and smart-meter statements via Arab News reporting of a Saudi Energy executive (6 rows). NASA POWER rows are real reanalysis (MERRA2/SYN1DEG), not station measurements, with the API URL on every row.

## Findings (published + NASA POWER data)

| Measure | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| Grid peak load (GW) | — | 74.8 (primary) | 77.1 (press-only) |
| Distribution transformers | 645,321 | 697,068 | ~700,000 monitored (press-only) |
| Transformer capacity (MVA) | 351,509 | 378,624 | — |
| Distribution network (circuit-km) | 765,641 | 805,835 | >859,000 (press-only) |
| Customers (million) | — | 11.3 (primary) | 11.5 (press-only) |
| T&D losses (% of energy sent) | 9.5% | 8.5% | — |

- **Peak kept rising; label the 2025 figure.** 74.8 GW in 2024 (+5.8% published, primary); 77.1 GW in 2025 (+3% reported, press-only). The direction is consistent across both, but only the 2024 value is primary-sourced here.
- **Fleet growth roughly matched peak growth in 2024.** Transformers +8.0% and capacity +7.7% (derived from published totals), network length +5.2% (derived), average transformer size broadly stable at about 545 → 543 kVA (derived, rounded), about 16.2 customers per transformer in 2024 (derived). Aggregate expansion does not show whether capacity landed where loading is highest.
- **Residential share is the summer story, with a causal caveat.** Residential customers took 47.4% of 2024 electricity consumption (industrial 18.6%, commercial 17.3%, government 11.0%; GASTAT primary), and average household consumption was 18,590 kWh/year. That is consistent with a cooling-driven summer peak; it does not prove what set any single peak day.
- **Heat exposure is uneven.** NASA POWER 2023–2025: Riyadh summer (Jun–Sep) mean daily Tmax 43.6°C with 92 days ≥45°C (max 47.8°C, 2024-07-12); Dammam 42.0°C, 18 days ≥45°C (max 46.8°C); Jeddah 41.6°C, 11 days ≥45°C but the single hottest day (48.1°C, 2023-09-07). Year counts vary (Riyadh 31/37/24), so three summers describe exposure, not a trend claim.
- **Monitoring capability is reported, press-only.** Arab News reported 11.7 million smart meters in service, roughly 700,000 transformers monitored, about 1 billion data points exchanged daily, and overload prediction up to three months ahead (`press_only = true`). If verified, the binding constraint is decision workflow on that data, not data existence — but that inference needs the primary release.

![Distribution fleet growth](reports/figures/fleet_growth.svg)

![Monthly mean daily maximum temperature](reports/figures/monthly_temperature.svg)

![Extreme-heat days by city and year](reports/figures/extreme_heat_days.svg)

## Limitations

- No public unit-level loading, feeder topology, nameplate-by-unit or failure data was found, so overload location, thermal ageing and failure risk cannot be estimated here. National peak divided by summed nameplate capacity is not a load factor and is not quoted as one.
- All 2025 results and smart-meter figures are press-only secondary reporting; re-verify against primary Saudi Energy releases before operational or investment use.
- NASA POWER is gridded reanalysis at three city points, not substation ambient measurement; coastal humidity, urban heat islands and microclimates are not resolved. Jeddah/Dammam humidity is reported in the CSV but not converted into a cooling-load claim.
- Two primary annual fleet points and three summers cannot support a trend or a single forecast headline; none is quoted.
- Consumption shares are annual; they do not give the hourly or seasonal load shape that actually stresses transformers.

## Skills demonstrated

Real published-data transcription with per-row source URLs, primary/secondary and press-only flags; validation-only data pipeline; real NASA POWER daily series analysis (extreme-heat day counts, monthly means); derived fleet arithmetic with rounding caveats; SQL KPI queries against published and NASA tables; standalone offline HTML dashboard; Arabic summary; reproducible pipeline with no simulated layer.

## Source list

- Saudi Electricity Company FY2024 earnings release, 6 Mar 2025 — https://www.se.com.sa/-/media/sec/Investors/Earning-Reports/earnings-release-updated-fy-2024.ashx (primary, 16 rows)
- GASTAT Electrical Energy Statistics 2024 — https://stats.gov.sa/documents/20117/2435281/Electrical+Energy+Statistics+2024+EN.pdf/fe9d3d6f-809b-cdb9-7559-3f2a21f4e415?t=1765087585713 (primary, 11 rows)
- GASTAT Household Energy Statistics 2024 — https://stats.gov.sa/documents/20117/2435281/Household_Energy_Statistics_2024_EN.pdf_fixed_9761053/e75adba8-4b9c-ed71-7683-6468baf2744b?t=1764136506880 (primary, 1 row)
- Saudi Energy FY2025 results via Saudi Press Agency reporting — https://saudiarabiatribune.com/saudi-energy-reports-highest-ever-operating-revenues-of-sar102-2-billion/ (secondary, press-only, 8 rows)
- Arab News reporting Saudi Energy VP Smart Grid, Saudi Smart Grid Conference 15 Dec 2026 — https://www.arabnews.pk/saudi-arabia/saudi-energy-taps-smart-meter-data-to-forecast-grid-overloads-3010046 (secondary, press-only, 6 rows)
- NASA POWER Daily API (MERRA2/SYN1DEG reanalysis), per-city API URLs on every row of `data/nasa_power_daily_real.csv` (3,288 rows)

## Run it

```bash
python data/generate_data.py     # validates aggregates + NASA CSV only; writes nothing
python notebooks/analysis.py     # KPIs, figures, results.json, dashboard DATA
python sql/run_sql.py            # SQL KPI queries against the CSVs
# live dashboard: https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/
# or open dashboard/index.html locally (works offline)
```
