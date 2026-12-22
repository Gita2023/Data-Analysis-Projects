# 11 — Solar Cleaning Risk: Great Sun, Almost No Rain to Help

## At a glance

## The problem and the decision

The four Saudi sites all receive over 2,100 kWh/m²/yr in real NASA POWER daily data (2023–2025), but rain rarely resets dust: dry days (<1 mm) are 92–99% of days and the longest dry spell reaches 616 days at the NEOM-area point. Published evidence puts Sakaka soiling losses at 5–20% (2020–2024 study) with optimal mechanised cleaning intervals of 15 days (dry), 30 days (wet) and 18 days (yearly) — quoted from the study, not re-optimised here. **Decision:** use the published Sakaka interval range as the starting hypothesis for arid Saudi plants, measure site soiling ratio before fixing a schedule, and time cleans around the summer GHI peak and long dry spells. No single optimal interval or cost saving is claimed without plant data.

**Dashboard:** [dashboard/index.html](dashboard/index.html) · live: https://gita2023.github.io/Data-Analysis-Projects/projects/11-solar-panel-cleaning-optimisation/dashboard/

## Findings

| Site | GHI kWh/m²/yr | Mean temp °C | Rain mm/yr | Longest dry spell | Hot days ≥45°C/yr | Windy days ≥6 m/s/yr |
|---|---:|---:|---:|---:|---:|---:|
| Sakaka | 2,215 | 21.6 | 92 | 247 d | 2.3 | 15.0 |
| Riyadh | 2,180 | 26.4 | 106 | 265 d | 30.7 | 19.0 |
| NEOM area | 2,290 | 27.3 | 16 | 616 d | 0.3 | 56.7 |
| Jeddah | 2,219 | 30.5 | 143 | 137 d | 3.7 | 33.7 |

- Site GHI medians differ little (6.18–6.50 kWh/m²/day); the within-site seasonal spread dwarfs between-site differences. Dry-spell regimes differ far more: 71.0% of NEOM-area dry days sit in spells ≥90 days vs 13.6% at Jeddah.
- Published capacity: installed solar PV 390 MW (2022) → 2,390 MW (2023) → 6,151 MW (2024) → 11,882 MW (2025, IRENA via secondary, may be provisional); GASTAT operating renewables 6,551 MW (2024) → 12,313 MW (2025) via secondary report.
- Published soiling evidence: Sakaka losses 5–20%; review range for Saudi PV performance reduction 2–50%, a single sandstorm −20%, Dhahran uncleaned 6 months >50% drop (Al Garni 2022); Arabian Peninsula dust attenuation ≈3.3%/day and soiling upper limit ≈12.75%/week (KAUST 2023 modelling). The width of these ranges is itself the finding: site measurement is required.

![Site GHI](reports/figures/site_ghi.svg)
![GHI distribution](reports/figures/ghi_distribution.svg)
![Dry-spell exceedance](reports/figures/dry_spell_exceedance.svg)
![Monthly GHI](reports/figures/monthly_ghi.svg)
![Weather risk](reports/figures/weather_risk.svg)
![Solar capacity](reports/figures/solar_capacity.svg)

## How the analysis was done

1. **Frame the decision** — cleaning cadence needs solar resource, rain-reset frequency and measured soiling; only the first two are in open data.
2. **Collect real daily weather + published evidence** — 4,384 NASA POWER daily rows with API URL per row, plus 28 published capacity/soiling rows with primary/secondary flags. Fully real data, no simulated layer; no simulated plant.
3. **Validate coverage** — 4 sites × 1,096 days, 2023-01-01 to 2025-12-31, checked before any statistic.
4. **Describe distributions** — per-site GHI/temperature/rain/wind/humidity (median, IQR, CV, skewness) and dry-spell length distributions.
5. **Test** — seasonality-adjusted OLS trend, monthly-anomaly Spearman/Mann-Kendall, Pearson/Spearman with Fisher CIs, Kruskal-Wallis + pairwise Mann-Whitney with effect sizes, 30-day block bootstrap of deseasonalised anomalies (seed 42).
6. **Decompose** — capacity additions/CAGR; share of dry days locked in spells ≥30/≥90 days.
7. **Decide with limits stated** — sources and limitations close this document.

## Statistics, in plain language

Full block in `reports/results.json` under `statistics` (per-site detail under `statistics.by_site`; stages under `method_stages`).

- **Distributions (n=1,096 days/site):** daily GHI medians Jeddah 6.18, NEOM area 6.50, Riyadh 6.19, Sakaka 6.31 kWh/m²/day; most days cluster at 5–8. Precipitation is extremely skewed (median 0 mm/day at every site).
- **Site differences, Kruskal-Wallis:** GHI H=26.9, p<0.001, epsilon²=0.006 (detectable but tiny); temperature epsilon²=0.122 (material); dry-spell length H=11.2, p=0.011, epsilon²=0.069 (medium). Pairwise Mann-Whitney GHI rank-biserial effects are all small (|r| ≤ 0.12). Cleaning cadence should follow dry-spell regime, not GHI rank.
- **Correlations (pooled daily, n=4,384):** GHI–temperature Pearson r=0.64 (Fisher 95% CI [0.62, 0.66]), Spearman rho≈0.64; GHI–relative-humidity r=−0.60. Per-site GHI–temperature r ranges 0.59–0.77. These partly reflect the shared annual cycle — association, not a panel-efficiency or dust estimate.
- **Trend:** seasonality-adjusted OLS GHI slopes +0.038 to +0.064 kWh/m²/day per year by site (only Jeddah p=0.006; others p≥0.07), and monthly-anomaly Mann-Kendall tau 0.05–0.21 (all p≥0.07). Three years cannot establish a solar-resource trend; CIs are optimistic under autocorrelation.
- **Block bootstrap mean daily GHI (seed 42):** e.g. NEOM area 6.27 [6.21, 6.32], Riyadh 5.97 [5.88, 6.04] kWh/m²/day — the resource is precisely estimated; uncertainty sits in soiling.
- **Capacity CAGR/decomposition:** 390 → 11,882 MW is CAGR 212%/yr off a near-zero base (scale, not a growth forecast); derived additions ≈2,000 MW (2023), 3,761 MW (2024), 5,731 MW (2025).

## Recommendations

1. Adopt the published Sakaka interval range as the prior, then instrument a soiling station and re-derive the interval from measured soiling ratio, actual cleaning cost, water limit and tariff.
2. Prioritise cleans ahead of the summer GHI peak and after long dry/windy spells in the real weather series.
3. Set cadence by site dry-spell regime (NEOM-area/Riyadh/Sakaka long spells vs Jeddah shorter), not by small GHI differences.
4. Budget cleaning capacity against the rapidly growing published fleet; re-verify secondary capacity figures before procurement.

**Want this analysis for your operation?** ORMITA Analytics Solutions — https://ormita.netlify.app

## Skills demonstrated

Real open-data API acquisition with per-row provenance; distribution/trend/correlation/group/block-bootstrap statistics on 4,384 daily rows with seasonality and autocorrelation handled explicitly; published-evidence synthesis with flags; SQL over daily + aggregate tables; standalone offline dashboard; Arabic summary.

## Run it

```bash
python data/generate_data.py   # validates only: schema, sourcing flags, no simulated files
python notebooks/analysis.py   # statistics -> reports/results.json, figures, dashboard/index.html
python sql/run_sql.py          # SQL KPI queries against the daily + aggregate CSVs
```

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **Data:** [data/README.md](data/README.md)

## Sources & limitations

**Data:** fully real data, no simulated layer. (1) `data/nasa_power_daily_real.csv`: 4,384 real daily rows (Sakaka, Riyadh, NEOM area, Jeddah × 1,096 days), NASA POWER API URL, `source_type=primary` and `press_only=false` on every row. (2) `data/published_aggregates.csv`: 28 rows (13 primary peer-reviewed soiling studies, 15 secondary/press-only GASTAT/IRENA capacity transcriptions), one source URL per row.

- NASA POWER Daily API (primary, per-site URL on every daily row) — https://power.larc.nasa.gov/docs/services/api/
- Sakaka soiling/cleaning study, IOP (primary) — https://iopscience.iop.org/article/10.1088/2631-8695/ae7d96
- Al Garni (2022), Energies 15, 8033 (primary) — https://doi.org/10.3390/en15218033
- Stenchikov et al. (2023), KAUST (primary) — https://repository.kaust.edu.sa/server/api/core/bitstreams/a3cf48c1-a662-458a-a7a1-1d03d28bd111/content
- GASTAT Renewable Energy Statistics via Qoyod (secondary, press-only) — https://www.qoyod.com/wp-content/uploads/2026/09/qoyod-saudi-renewable-energy-en.pdf
- IRENA Renewable Energy Statistics 2026 via progrss (secondary, press-only) — https://progrss.com/p/437-saudi-overtook-uae-gulf-solar?t=new-routes

**Limitations:** NASA POWER is gridded satellite/reanalysis at point coordinates, not ground pyranometer or plant SCADA data. Dry-spell, wind and heat counts are weather-risk proxies from real daily data — dust deposition and soiling are not measured here, and no causal wind→soiling claim is made. Daily weather is seasonal/autocorrelated, so correlation and trend inference is descriptive. Soiling figures are from published studies at specific sites/periods and must not be used as site soiling rates. Capacity rows are secondary transcriptions; IRENA 2025 may be provisional. A real cleaning schedule needs measured soiling ratio, cleaning cost, water limits and tariff — none published here, so none invented.
