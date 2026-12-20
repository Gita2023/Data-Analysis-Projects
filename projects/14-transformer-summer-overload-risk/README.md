# Transformer Summer Overload Risk

## At a glance

**Headline finding:** Simulated units overloaded at least once in summer rose from 4.6% (2023) to 16.2% (2025); the hottest decile caused 92.0% of thermal ageing.

**Data:** Mixed: published aggregates + real NASA POWER temperature + simulated fleet. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Rank units before June on last-summer loading, ageing and customers affected; uprate the chronic tail, transfer load where topology allows, inspect for failure risk.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Transformer Summer Overload Risk — headline figure](reports/figures/thermal_ageing.svg)

> **Sensitivity — what is assumed vs robust:** Read the scenario table carefully: targeted inspection 'avoids' 1.02 expected failures for SAR 325k only because the generator assumes inspection cuts failure risk by 30% — that effect is assumed, not measured. The combined programme (SAR 3.31M/year plus SAR 2.66M capex) avoids a similar 1.01 expected failures but also cuts overloaded units from 100 to 27, which inspection does not. Overload-reduction measures barely move expected failures in this generator because failures are driven mainly by age/inspection hazard, not loading alone. Treat inspection as a reliability lever whose value depends entirely on the assumed risk reduction, and capacity measures as the overload lever.

**Problem:** Saudi summer peak is set by air conditioning, and it lands on roughly 700,000 distribution transformers. National peak grew 5.8% in 2024 and a reported 3% in 2025 — but overloads do not spread evenly across the fleet. They concentrate on a minority of units, on the hottest days, in the evening residential peak. The asset-management question is not "is the fleet loaded?" but "which transformers overload first, how much insulation life does one hot summer burn, and which intervention buys the most risk reduction per riyal — load transfer, uprating, demand response, or targeted inspection?"

**Data honesty:** published aggregates are **real** — 42 figures transcribed 2026-12-20 from the Saudi Electricity Company FY2024 earnings release and GASTAT energy statistics (primary sources opened), plus Saudi Energy FY2025 results and smart-meter statements via secondary reporting, flagged per row (`data/published_aggregates.csv`). Daily temperature is **real** NASA POWER reanalysis for Riyadh, Jeddah and Dammam, 2023–2025. The transformer fleet is **simulated**: 480 fictional units (160 per city, 216.1 MVA, ~42,945 customers) simulated at daily-peak resolution 2023–2025, seed 42, driven by the real temperature series. No public unit-level Saudi transformer loading data was found, so no simulated overload, ageing or failure number may be quoted as Saudi Energy performance. See `data/README.md`.

## Published context (real)

- **Peak growth:** grid peak load **74.8 GW in 2024 (+5.8%)**, electricity consumption 324 TWh (+2.8%), more than 341,000 new subscribers connected (SEC FY2024 earnings release, primary). Peak load in 2025 reportedly reached **77.1 GW (+3%)** with 11.5m customers (Saudi Energy FY2025 results via Saudi Press Agency reporting, secondary, flagged).
- **The distribution fleet:** **697,068 distribution transformers / 378,624 MVA** at end-2024 (645,321 / 351,509 MVA in 2023), 805,835 circuit-km of distribution network, 11.3m customers, distribution automation 36.4% of feeders, SAR 59.8bn capex in 2024 (SEC, primary). Average distribution transformer size implied by those totals is about 543 kVA.
- **Smart-meter overload forecasting is already an operating practice:** Saudi Energy reports exchanging ~1 billion data points a day with **11.7 million smart meters**, showing daily load on each of roughly 700,000 distribution transformers, and predicting potential overloads **up to three months in advance**; 10.5m smart meters and ~140,000 automated devices were installed 2023–2025 (Arab News reporting of a Saudi Energy executive statement, 15 Dec 2026, secondary, flagged). This project is a transparent, reproducible version of that ranking problem — not a claim about their internal system.
- **Why summer binds:** residential customers take **47.4%** of electricity consumption (industrial 18.6%, commercial 17.3%, government 11.0%); 402,628 GWh was sent to the network in 2024 against 340,430 GWh consumed, transmission & distribution losses were 8.5%, residential consumption was 161,207 GWh and the average household used 18,590 kWh/year (GASTAT, primary).
- **Real heat (NASA POWER, 2023–2025):** Riyadh summer (June–September) mean daily Tmax 43.6°C with 92 days above 45°C (max 47.8°C); Dammam 42.0°C, 18 days above 45°C (max 46.8°C); Jeddah 41.6°C, 11 days above 45°C (max 48.1°C). Jeddah's humidity is not in the load model — a stated limitation for coastal cooling load.

## The fleet in summer (simulated)

Summer is defined as June–September throughout. Of 480 units, the share overloaded (>100% of rating) at least once rose from **4.6% in summer 2023 to 10.4% in 2024 and 16.2% in 2025** under the stated growth and temperature assumptions; 9.0% exceeded 110% in 2025, accumulating 3,111 overload unit-days. The median unit's summer-maximum load factor was **78.6%** (95% CI 76.2–80.3), p90 **107.2%**, p99 138.0% — against a winter median maximum of 66.1%. The fleet average looks comfortable; the tail is the problem, and it is growing faster than the median because growth compounds on already-loaded units.

| Segment (summer 2025) | Units | Median max load factor | % overloaded | Overload days/unit |
|---|---:|---:|---:|---:|
| Dammam | 160 | 80.3% | 16.9% | 7.36 |
| Jeddah | 160 | 78.3% | 15.6% | 6.68 |
| Riyadh | 160 | 75.2% | 16.2% | 5.40 |
| Commercial-dominant | 141 | 78.4% | 19.9% | 5.91 |
| Residential-dominant | 271 | 79.2% | 15.5% | 6.94 |
| Industrial-dominant | 68 | 76.8% | 11.8% | 5.81 |
| Age under 10y | 181 | 77.7% | 11.0% | 5.13 |
| Age 10–20y | 139 | 78.4% | 20.1% | 7.61 |
| Age over 20y | 160 | 79.9% | 18.8% | 7.03 |
| ONAN / ONAF | 381 / 99 | 78.4% / 79.7% | 15.7% / 18.2% | 6.85 / 5.05 |

Honest readings: city and customer-mix differences in overload days are **not** statistically distinguishable in this fleet (Kruskal–Wallis by mix p = 0.35, epsilon-squared ≈ 0.00) — loading is a unit-level, not segment-level, phenomenon, which is exactly why unit ranking beats segment averages. Older units (≥20y) accumulate more overload days than newer (<10y) units (Mann–Whitney rank-biserial r = 0.08, p = 0.05) and more failure events (r = 0.07, p = 0.002), but both effects are small: age alone is a weak screen. Inspection-overdue units do **not** overload more (r = −0.08, p = 0.09) — overdue status predicts failure risk in the hazard model, not loading. ONAF units overload at similar rates to ONAN but age slower (median summer ageing 38 vs 52 equivalent hours) because forced cooling cuts hot-spot rise.

Hourly shape matters for *when* to act: residential-dominant units peak at 19:00 (Ramadan 22:00, with a suhoor bump keeping 03:00 load at 63% of peak vs 40% normally), commercial at 13:00 shifting to 21:00 in Ramadan, industrial flat through the working day. A demand-response product aimed at 15:00 misses the residential binding peak; Ramadan moves the commercial peak into the residential evening.

## Thermal ageing: one summer burns the tail (simulated, simplified model)

Stated model: hot-spot = ambient Tmax + rated rise (ONAN 65°C / ONAF 57°C) × K^1.8 (K = load/rating, capped 1.30; hot-spot capped 140°C); ageing rate doubles per +6°C above the 98°C reference; equivalent ageing hours summed over peak-duration hours at peak hot-spot and remaining hours at 60% load; loss of life = equivalent hours / 180,000 h. Screening-level only — not an IEC 60076-7 calculation.

- Median unit consumed **75 equivalent ageing hours in 2025 (0.042% of life)**; the p90 unit consumed **1,050 hours (0.583%)** — fourteen times the median. **The hottest-ageing decile of units accounts for 92.0% of all ageing consumed**, and June–September accounts for 68.4% of the annual total.
- Median summer-maximum hot-spot was 85.1°C; **13.3% of units exceeded 110°C and 8.1% exceeded 120°C** at least once. At 120°C the ageing rate is ~13× reference; at 140°C (the model cap) ~128×.
- Extreme tail units (chronic >130% loading) exceed the simplified model's validity — in practice they trip, fail or get uprated rather than consuming the modelled life. Their correct treatment in the playbook is immediate intervention, not precise life accounting.
- Failures: 22 failure/outage events 2023–2025 (1.53 per 100 unit-years), median outage 183 minutes, 0.44m customer-minutes — simulated under the stated hazard assumptions.

## Temperature, forecast and risk model (simulated load, real temperature)

Fleet daily coincident peak tracks real temperature closely: Pearson r = 0.83 in Riyadh (95% CI 0.81–0.85), 0.77 in Dammam, 0.66 in Jeddah (Spearman similar). Simulated city fleet peaks grew 2023→2025 by 7.4% (Riyadh 38.0→40.8 MW), 8.6% (Jeddah 44.2→48.0 MW) and 10.7% (Dammam 42.8→47.4 MW) — faster than the published national peak growth, because this fictional fleet has no reinforcement programme; that gap is the point of the scenarios.

A trend-plus-temperature OLS forecast (trend, Tmax, heat above 35°C, Ramadan, weekend, city; train 2023–2024) holds out 2025 at **MAE 0.64 MW (MAPE 1.57%)** per city-day, against 2.44 MW for a seasonal-naive baseline. Fleet peak rises **0.50 MW per °C above 35°C** per city and 1.56 MW/year of trend; the weekend effect is −3.4 MW and Ramadan +0.17 MW at daily-peak level (Ramadan mainly moves the peak hour, not its size). A summer-2026 scenario (2025 weather +1°C, one more trend year) puts city peaks at Riyadh 43.3 MW, Jeddah 48.9 MW, Dammam 47.9 MW.

The overload risk model predicts *overloaded on ≥3 days or failure/outage in summer 2025* from features known at end-2024 only (age, rating, cooling, mix, city, residential share, inspection recency, summer-2024 maximum load factor, overload days and ageing hours) — no leakage from the outcome summer. Prevalence 13.8%; train 360 / held-out test 120; **held-out AUC 0.962**, Brier 0.041; the top risk quintile events at 58.3% vs 0.0% in the bottom quintile. Dominant odds ratio: summer-2024 maximum load factor **9.26 per standard deviation**, then 2024 ageing hours 1.85 and age 1.25. Reading: last summer's loading is by far the best predictor of next summer's overload — which is why smart-meter daily transformer loading (the reported Saudi Energy practice) is the decisive data asset. The AUC is optimistic relative to a real network: simulated loading persistence is cleaner than real connection churn, metering gaps and topology changes.

**Risk ranking** combines the model with consequence: score = 0.55 × P(overload/failure next summer) + 0.25 × 2025 ageing percentile + 0.20 × customers-connected percentile. The top-20 table (dashboard and `reports/results.json`) is headed by chronic residential units at 111–138% summer-maximum load factor, 33–121 overload days and hot-spots at the 140°C cap — a pre-June work list, not a research output.

## Intervention scenarios for summer 2026 (labelled assumptions)

Baseline scales summer-2025 unit peaks by +5.6% (one year of growth plus +1°C heat sensitivity): **100 of 480 units (20.8%) overloaded, 9.04 expected failures**. Costs/effects are stated assumptions to be replaced with an operator's own numbers.

| Scenario | Units overloaded | Avoided | Expected failures | Annual cost | Cost per unit avoided |
|---|---:|---:|---:|---:|---:|
| Do nothing | 100 (20.8%) | — | 9.04 | — | — |
| Load transfer to neighbours (≤12% of rating, SAR 18k/unit/yr) | 52 | 48 | 8.85 | SAR 1.80m | SAR 37,500 |
| Uprate/replace top-20 risk units (+40% rating; SAR 420/kVA + SAR 60k install; capex SAR 2.66m annualised over 25y) | 85 | 15 | 8.53 | SAR 106k/yr | **SAR 7,084** |
| Demand response (8% residential peak shave, SAR 180/kW-yr) | 82 | 18 | 8.97 | SAR 1.41m | SAR 78,227 |
| Targeted inspection top 50 (SAR 6,500/unit, −30% failure risk on treated) | 100 | 0 | **8.02** | SAR 325k | — (1.02 failures avoided) |
| Combined (DR + uprate + transfer) | **27 (5.6%)** | **73** | 8.03 | SAR 3.31m | SAR 45,402 |

**How to read this table (assumption warning).** Targeted inspection avoids 1.02 expected failures for SAR 325k, about the same failure reduction as the combined programme (1.01) at SAR 3.31M/year plus SAR 2.66M capex — but that inspection benefit is *assumed* (a 30% failure-risk reduction on treated units in the generator), not measured. The combined programme additionally cuts overloaded units from 100 to 27; inspection cuts none. Overload-reduction measures barely change expected failures here because the generator's failure hazard is driven mainly by age and inspection status, not loading alone. So: inspection is a reliability lever whose ranking collapses if the true risk reduction is smaller, and capacity measures are the overload lever. Do not quote the inspection row as evidence without field data on inspection effectiveness.

The ranking is the insight: **uprating the ranked top 20 is by far the cheapest overload reduction per riyal** because risk is concentrated — but it only removes 15 of 100 overloaded units, so it cannot be the whole programme. Load transfer removes the most units per programme (48) at mid cost, *where feeder ties and neighbour headroom exist* — topology feasibility is the real constraint the simulation assumes away. Demand response is the most expensive per overloaded unit avoided at the stated price, though it also cuts system peak (value not credited here). Targeted inspection does nothing for loading and the most for expected failures per riyal — it is a reliability lever, not a capacity lever. The combined programme gets overload down to 5.6% of units; the residual 27 are the next capital cycle's list.

## Asset-management playbook

1. **Rank before June, every year.** Score every unit on last-summer loading, ageing speed and customers affected; freeze the top-50 work list in spring while switching and outages are still cheap. (The reported three-month smart-meter forecast horizon fits this cadence.)
2. **Uprate the chronic tail first.** Units above ~110% summer-maximum or hot-spot above 120°C are consuming life at 13×+ reference rate; replacement economics beat repeated emergency response.
3. **Transfer where topology allows.** Check neighbour headroom on the same feeder before buying capacity — but verify tie capacity and protection settings unit by unit; do not assume the simulated 12%.
4. **Inspect for failure risk, not loading.** Overdue inspection does not predict overload; it predicts failure consequence. Pair inspection with the risk score, not the load factor alone.
5. **Aim demand response at the evening.** Residential peak 19:00 (22:00 in Ramadan); commercial Ramadan peak moves to 21:00. Midday programmes miss the binding constraint.
6. **Watch ageing, not just overload counts.** A unit at 105% for 60 days can consume more life than one at 120% for 3 days. Equivalent ageing hours belong on the same dashboard as load factor.
7. **Re-rank after every summer.** Unit load shocks (new connections, tenant change) churn the list; last year's ranking decays.

## Limitations

Simulated fleet from stated assumptions — overload incidence, ageing, failure rates, model AUC and scenario effects are not measured Saudi values. Daily-peak resolution: no intra-day thermal time constants, phase imbalance, harmonics, protection settings, or feeder topology (load-transfer feasibility assumed). Simplified thermal model, not IEC 60076-7; extreme tail units exceed its validity. NASA POWER is city-coordinate reanalysis, not substation ambient; humidity (Jeddah/Dammam coastal cooling) is recorded but not in the load model. Ramadan Gregorian windows approximate. Secondary published figures (FY2025 results, smart-meter statements) are flagged for re-verification against primary releases. A real deployment needs smart-meter/transformer-monitor loading, nameplate and inspection records, feeder topology and protection/failure history — then the same ranking, ageing and scenario arithmetic applies directly.

## Skills demonstrated

Python (pandas, NumPy, SciPy, scikit-learn, matplotlib); real open-data integration (NASA POWER API) with offline-reproducible fallback; published-aggregate transcription with per-row verification flags; causal simulation design (temperature sensitivity, Ramadan/weekend calendar, unit load shocks, failure hazard); logged data cleaning; thermal-ageing (Arrhenius-style) modelling with stated assumptions; hypothesis testing with effect sizes and confidence intervals; trend-plus-temperature forecasting with hold-out and naive baseline; leakage-safe logistic risk modelling (temporal feature/outcome split, AUC, Brier, odds ratios); transparent composite risk ranking; intervention cost-effectiveness scenarios; standalone offline HTML dashboard; SVG figures; reproducible pipeline with fixed seed.

## Run it

```bash
python data/generate_data.py     # NASA POWER fetch + simulated fleet (seed 42)
python notebooks/analysis.py     # cleaning, KPIs, ageing, forecast, risk model,
                                 # scenarios, figures, results.json, dashboard data
# live dashboard: https://gita2023.github.io/Data-Analysis-Projects/projects/14-transformer-summer-overload-risk/dashboard/
# or open dashboard/index.html locally (works offline)
```
