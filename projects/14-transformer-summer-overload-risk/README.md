# 14 — Saudi Grid Peak, Transformer Fleet and Summer Heat: Exposure Is Public, Unit Overload Is Not

## At a glance

## Problem and decision

**Problem.** Summer overload is decided at individual transformers, but public data only shows system scale, fleet totals and weather. This project states what can be decided from public evidence — heat-exposure screening and capacity context — and what cannot: which unit overloads first.

**Headline finding.** Peak load 74.8 GW in 2024 (+5.8%, primary) and a press-only-reported 77.1 GW in 2025 (+3% reported). The distribution fleet expanded about 8% in 2024 to 697,068 transformers / 378,624 MVA (primary). Extreme-heat exposure concentrates in Riyadh: 92 days ≥45°C in 2023–2025 vs 18 in Dammam and 11 in Jeddah (NASA POWER reanalysis).

**Decision.** Use this project for capacity context and heat-exposure screening only. Asset ranking, uprating and load-transfer decisions require operator smart-meter and feeder data.

**Live dashboard:** https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/ · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql)

![Extreme-heat days by city and year](reports/figures/extreme_heat_days.svg)

## Findings

- **Peak keeps rising; 2025 is press-only.** 74.8 GW (2024, primary) → 77.1 GW (2025, press-only, labelled everywhere). Customers 11.3m (2024 primary) → 11.5m (2025 press-only).
- **Fleet growth = more units, not bigger units.** Transformers 645,321 → 697,068 (+8.0%), capacity 351,509 → 378,624 MVA (+7.7%), network 765,641 → 805,835 circuit-km (+5.2%); average unit size 545 → 543 kVA (derived). About 16.2 customers per transformer in 2024 (derived).
- **Heat is a distribution, and Riyadh's sits hottest.** Summer (Jun–Sep) median daily Tmax 43.9°C Riyadh vs 42.2°C Dammam, 41.8°C Jeddah; summer mean 43.6 / 42.0 / 41.6°C. Single hottest day: Jeddah 48.1°C (2023-09-07) — extremes and typical exposure tell different stories.
- **Residential demand dominates the mix.** 47.4% of 2024 consumption (industrial 18.6%, commercial 17.3%, government 11.0%) — consistent with a cooling peak, not proof of any single peak day's cause. T&D losses eased 9.5% → 8.5% of energy sent.
- **Monitoring may already exist — press-only.** About 700,000 transformers monitored, 11.7m smart meters in service, overload prediction up to 3 months ahead: all press-only. If verified, the binding constraint is decision workflow, not data existence.

![Summer Tmax distribution by city](reports/figures/summer_tmax_distribution.svg)

![Distribution fleet growth](reports/figures/fleet_growth.svg)

![Monthly mean daily maximum temperature](reports/figures/monthly_temperature.svg)

## How the analysis was done

1. **Frame the decision.** Where does summer heat stress concentrate, and can public fleet totals say which transformers overload? (They cannot.)
2. **Audit every row.** 42 aggregate rows audited by source_type/press_only; 3,288 NASA POWER daily rows checked per city (1,096 each) with per-row API URLs.
3. **Validate and reconcile.** Schema, source URL and primary/secondary + press-only flags asserted in code; derived figures labelled derived and computed only from published values.
4. **Describe before modelling.** Daily and summer Tmax distributions by city (median, quartiles, extremes) before any test; fleet scale kept as published totals.
5. **Trend and association.** OLS + Spearman/Mann-Kendall on 36 deseasonalised Riyadh monthly anomalies; Tmax-humidity Pearson/Spearman with Fisher CIs, monthly and daily.
6. **Group test and bootstrap.** Kruskal-Wallis across cities for summer daily Tmax with epsilon-squared effect; seeded bootstrap over 12 summer monthly means.
7. **Decide, then state limits.** Use for heat-exposure screening and capacity context; unit decisions need operator loading data. Sources and limitations last.

## Statistics

NASA POWER daily rows (3,288) support real distributional statistics; annual fleet/peak aggregates (2 primary points) do not support trend inference and none is claimed for them. Full machine-readable block: `statistics` and `method_stages` in [reports/results.json](reports/results.json). Association is never presented as causation.

| Test / measure | Result | How to read it |
|---|---|---|
| Descriptive — summer daily Tmax | Riyadh median 43.9°C (IQR 42.4–45.0), Dammam 42.2°C, Jeddah 41.8°C; n=366 days each | Riyadh hottest through the whole summer, not just record days |
| OLS trend — Riyadh monthly Tmax anomaly (36m) | slope -0.002 °C/month, 95% CI [-0.05, 0.04], p = 0.918, R² = 0.000 | No detectable deseasonalised trend in 3 years; neither proves nor rules out longer warming |
| Spearman / Mann–Kendall (36m) | rho = -0.16 (p = 0.365), MK S = -78, tau = -0.12 (p = 0.288) | Rank check agrees: no monotonic drift in this window |
| Pearson + Spearman — Tmax vs humidity, Riyadh monthly | r = -0.92, Fisher 95% CI [-0.96, -0.84]; rho = -0.91, CI [-0.95, -0.83] | Hotter months much drier — weather structure, not a load effect (daily pair n=1,096 in results.json) |
| Group test — summer Tmax by city | Kruskal–Wallis H = 200.1, p < 0.001, epsilon² = 0.18 | City exposure differs materially; daily autocorrelation ⇒ p is screening evidence |
| Bootstrap — Riyadh summer monthly mean | mean 43.62°C, 95% CI [42.83, 44.32] (12 months, seed 42) | Monthly means resampled, respecting within-month correlation |
| Growth decomposition 2023→2024 | transformers +8.0%, capacity +7.7%, network +5.2% | One primary interval (CAGR = one-year growth); log split count 0.077 vs avg size -0.003 |

## Recommendations

1. **Screen by heat, decide by loading:** rank candidate areas by summer exposure, confirm with feeder/unit loading before uprating or transfer.
2. **Verify the monitoring claim** in a primary Saudi Energy release; then judge the workflow built on it.
3. **Plan for Riyadh-grade summers:** design margins and maintenance windows assuming repeated ≥45°C spells in the central region.

## Run it

```bash
python data/generate_data.py     # validates aggregates + NASA CSV only; writes nothing
python notebooks/analysis.py     # KPIs, statistics, figures, results.json, dashboard DATA
python sql/run_sql.py            # SQL KPI queries against the CSVs
```

Skills demonstrated: real published-data transcription with per-row source URLs and primary/secondary + press-only flags; descriptive statistics, OLS trend with 95% CI/p/R², Spearman/Mann–Kendall, Pearson/Spearman with Fisher CIs, paired/group tests with effect sizes, seeded bootstrap, growth decomposition; SQL KPI queries; standalone offline dashboard with no external scripts; Arabic summary; reproducible pipeline.

## Sources & limitations

**Fully real data, no simulated layer.** Every row carries one source URL, a primary/secondary flag (`source_type`) and a press-only flag (`press_only`); derived figures are arithmetic on published values and labelled derived. Period: 2023-2024 primary aggregates, 2025 press-only, NASA POWER 2023-2025.

- Saudi Electricity Company FY2024 earnings release, 6 Mar 2025 — https://www.se.com.sa/-/media/sec/Investors/Earning-Reports/earnings-release-updated-fy-2024.ashx (primary, 16 rows)
- GASTAT Electrical Energy Statistics 2024 — https://stats.gov.sa/documents/20117/2435281/Electrical+Energy+Statistics+2024+EN.pdf/fe9d3d6f-809b-cdb9-7559-3f2a21f4e415?t=1765087585713 (primary, 11 rows)
- GASTAT Household Energy Statistics 2024 — https://stats.gov.sa/documents/20117/2435281/Household_Energy_Statistics_2024_EN.pdf_fixed_9761053/e75adba8-4b9c-ed71-7683-6468baf2744b?t=1764136506880 (primary, 1 row)
- Saudi Energy FY2025 results via Saudi Press Agency reporting — https://saudiarabiatribune.com/saudi-energy-reports-highest-ever-operating-revenues-of-sar102-2-billion/ (secondary, press-only, 8 rows)
- Arab News reporting Saudi Energy VP Smart Grid, Saudi Smart Grid Conference 15 Dec 2026 — https://www.arabnews.pk/saudi-arabia/saudi-energy-taps-smart-meter-data-to-forecast-grid-overloads-3010046 (secondary, press-only, 6 rows)
- NASA POWER Daily API (MERRA2/SYN1DEG reanalysis), per-city API URLs on every row of `data/nasa_power_daily_real.csv` (3,288 rows)

### Limitations

- No public unit-level loading, feeder topology, nameplate-by-unit or failure data was found, so overload location, thermal ageing and failure risk cannot be estimated here. National peak divided by summed nameplate capacity is not a load factor and is not quoted as one.
- All 2025 results and smart-meter figures are press-only secondary reporting; re-verify against primary Saudi Energy releases before operational or investment use.
- NASA POWER is gridded reanalysis at three city points, not substation ambient measurement; coastal humidity, urban heat islands and microclimates are not resolved.
- Two primary annual fleet points and three summers cannot support a trend or a single forecast headline; none is quoted.
- Consumption shares are annual; they do not give the hourly or seasonal load shape that actually stresses transformers.
