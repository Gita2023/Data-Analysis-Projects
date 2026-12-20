# Solar Panel Cleaning Optimisation

## At a glance

**Headline finding:** Monthly cleaning lost 4.58% of yield to soiling (SAR 2.95M/year) at the simulated 300 MWp plant driven by real NASA POWER weather; the optimised seasonal schedule gained SAR 748,439/year vs monthly.

**Data:** Mixed: real NASA POWER weather + simulated plant. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Clean on a seasonal interval (≈11 days in spring, ≈25 in winter), not a fixed monthly calendar.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/11-solar-panel-cleaning-optimisation/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/11-solar-panel-cleaning-optimisation/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Solar Panel Cleaning Optimisation — headline figure](reports/figures/cost_curve.svg)

> **Sensitivity — what is assumed vs robust:** Irradiance is real; soiling rates, cleaning cost and tariff are stated assumptions, and the optimum moves from 23 days at SAR 60/MWh to 9 days at SAR 300/MWh — see the sensitivity analysis before quoting a single interval.

**Problem:** dust soiling cuts a desert solar plant's output every day between cleans, while each wet clean costs money and scarce water. Clean too rarely and energy leaks; clean too often and water and money leak. The right interval depends on season, dust, tariff and water price — this project computes it instead of guessing a fixed calendar.

**Data honesty:** irradiance, temperature, wind, humidity and rainfall are **real** NASA POWER daily data for four Saudi sites (Sakaka, Riyadh, NEOM area, Jeddah), 2023–2025, retrieved 2026-12-20 with the request URL on every row. Plant operations are **simulated** for one fictional 300 MWp plant at the Sakaka coordinates, driven by that real weather series, under stated assumptions (seed 42). No real plant or operator data. See `data/README.md`.

## Solar resource (real, NASA POWER 2023–2025)

| Site | GHI kWh/m²/yr | Mean temp °C | Rain mm/yr | Modelled clean yield, 300 MWp |
|---|---:|---:|---:|---:|
| NEOM area (28.00, 35.30) | 2,290 | 27.3 | 16 | 545.6 GWh/yr |
| Jeddah (21.49, 39.19) | 2,219 | 30.5 | 143 | 522.8 GWh/yr |
| Sakaka (29.97, 40.21) | 2,215 | 21.6 | 92 | 537.2 GWh/yr |
| Riyadh (24.71, 46.68) | 2,180 | 26.4 | 106 | 520.0 GWh/yr |

Sakaka's cooler temperatures offset Jeddah's slightly higher irradiance in modelled yield — temperature derating (−0.38%/°C of cell temperature) is a first-order term, not a footnote. NASA POWER is gridded satellite/reanalysis data, not ground measurement.

## Current fixed monthly schedule (simulated plant)

- Yield **512,468 MWh/yr** against 537,090 MWh/yr clean potential: soiling loses **24,622 MWh/yr (4.58% of potential)**, worth **2,954,681 SAR/yr** at the assumed 120 SAR/MWh.
- 12 cleans/yr cost 719,836 SAR/yr and **7,198 m³/yr** of water (600 m³ per full-plant wet clean at 0.4 L/m²). Average soiling 4.23%; ~5.7 simulated dust events/yr.
- The loss is seasonal: soiling accumulates at **0.47 pp/day in dusty spring** (95% CI 0.42–0.52), 0.37 in summer, 0.24 in autumn and **0.15 in winter** (0.11–0.18). Seasonal differences are decisive (Kruskal–Wallis p≈7×10⁻¹⁴⁴; dusty spring vs winter Mann–Whitney p≈1×10⁻⁸⁶, Cohen's d=0.88) — in a simulated process these tests verify the seasonal structure is recoverable from daily data, which is exactly what a plant analyst would test on soiling-station data.
- Regression of soiling level on exposure (n=1,096 days, R²=0.70): **+0.23 pp per day since clean** (95% CI 0.22–0.24) and **+1.77 pp per cumulative dust event** since the last clean (1.57–1.97), with season shifts absorbing rate differences. Daily observations are autocorrelated, so intervals are indicative, not exact.

## Optimal cleaning interval

Total cost = cleaning cost + value of soiling-lost energy, re-simulated over the identical 2023–2025 weather/dust sequence for every interval from 3 to 90 days. The curve is U-shaped with a flat bottom:

- **Best single fixed interval: 16 days** (3,021,909 SAR/yr total) vs 30 days today (3,674,518 SAR/yr). This sits inside the published range for mechanised cleaning at the real 300 MW Sakaka plant (~15 days arid season, ~18 days annual; see Sources) — a useful external sanity check on the assumptions.
- **By season** (analytic optimum from seasonal soiling rate and daily clean revenue): **dusty spring 11 days, summer 12, autumn 19, winter 25**. A fixed calendar is too slow in spring and wasteful in winter.

## Scenarios (labelled assumptions, same weather/dust sequence)

| Scenario | Yield MWh/yr | Avg soiling | Cleans/yr | Water m³/yr | Total cost SAR/yr | Net benefit vs monthly |
|---|---:|---:|---:|---:|---:|---:|
| Fixed monthly (current, 30 d) | 512,468 | 4.23% | 12.0 | 7,198 | 3,674,518 | — |
| Fixed quarterly (90 d) | 475,714 | 10.47% | 4.0 | 2,399 | 7,605,109 | −3,930,591 |
| Optimised seasonal (11/12/19/25 d) | 525,203 | 2.17% | 25.0 | 14,997 | 2,926,079 | **+748,439** |
| Robotic dry (every 2 d, no water) | 531,959 | 0.94% | 182.3 passes | 0 | 1,435,996 | **+2,238,522** |
| Rain only / no cleaning | 418,170 | 20.8% | 0 | 0 | 14,270,332 | −10,595,814 |

Reading: quarterly cleaning "saves" cleaning budget and loses far more energy value. The optimised seasonal wet schedule recovers 12,735 MWh/yr for an extra 7,799 m³/yr — **612 litres per extra MWh**. Robotic dry cleaning wins on these assumptions *and* uses no water, but the result rests entirely on the assumed 4,500 SAR/pass all-in cost and 2-day effectiveness; it is a procurement hypothesis to test with vendor quotes, not a finding about any real robot.

**Water constraint:** at an illustrative cap of 10,000 m³/yr, at most ~16.7 wet cleans/yr fit — the monthly schedule (7,198 m³) fits, the fully optimised wet schedule (14,997 m³) does not. Under a hard water cap the choice is a capped wet schedule prioritising dusty spring/summer, or dry/robotic cleaning.

## Sensitivity (optimal fixed interval)

| Assumption | 60 SAR/MWh | 120 (base) | 200 | 300 |
|---|---:|---:|---:|---:|
| Optimal interval | 23 d | 16 d | 13 d | 9 d |

Cleaning cost 30,000 SAR/clean → 11 days; 90,000 → 18 days. Delivered water 0 SAR/m³ → 14 days; 40 SAR/m³ → 16 days (water price moves the optimum less than tariff or dust rate, because crew/equipment dominates clean cost). Dust/soiling rate ×0.5 → 23 days; ×1.5 → 13 days. Re-base the schedule whenever the tariff, cleaning contract or measured soiling rate changes.

## Decision rules

1. Replace the fixed monthly calendar with the seasonal interval (11/12/19/25 days), re-derived from measured soiling rates once plant data exist.
2. Trigger an extra clean after a major dust event: one event adds ~1.8 pp of soiling, roughly 26 MWh/day (≈3,100 SAR/day at the assumed price, more in spring/summer) until the next clean — enough to pull a scheduled clean forward rather than wait out the interval.
3. Budget water explicitly: litres per extra MWh recovered (612 L/MWh for the seasonal schedule) belongs next to SAR in every cleaning business case in a desert plant.
4. Evaluate robotic dry cleaning where water is capped — with vendor-guaranteed cost/pass and cleaning effectiveness, not brochure values.
5. Never stretch to quarterly to save cleaning budget: on these numbers it destroys ~3.9M SAR/yr of net value.

## Limitations

Simulated operations for a fictional plant: soiling rates, dust-event frequency/jumps, rain-cleaning effectiveness, cleaning cost/water use, robotic performance and the 120 SAR/MWh electricity value are stated assumptions calibrated only to published orders of magnitude. NASA POWER irradiance is gridded satellite/reanalysis, not plant pyranometer data; no panel tilt/tracking, bifacial gain, inverter clipping, curtailment or availability outages are modelled. Soiling is linear between cleans with a 40% saturation cap; real soiling depends on tilt, humidity, cementation and particle mix. Regression intervals ignore autocorrelation. Real deployment: soiling-station and performance-ratio data from SCADA, actual cleaning-contract rates, contracted tariff, and water-allocation limits.

## Sources

- NASA POWER Daily API (public, no key), parameters `ALLSKY_SFC_SW_DWN, T2M, T2M_MAX, WS10M, RH2M, PRECTOTCORR`, retrieved 2026-12-20: https://power.larc.nasa.gov/docs/services/api/ (exact request URLs in `data/nasa_power_daily_real.csv`)
- Sakaka 300 MW soiling losses ~5–20% and optimal mechanised intervals ~15 d arid / ~18 d annual: https://iopscience.iop.org/article/10.1088/2631-8695/ae7d96
- Al Garni (2022), soiling in Saudi Arabia, *Energies* 15, 8033: https://doi.org/10.3390/en15218033

## Skills demonstrated

Real open-data API acquisition with provenance, simulation driven by real weather, data cleaning with reconciliation to source, seasonal rate estimation with CIs, hypothesis tests with effect sizes, OLS regression with confidence intervals, grid optimisation of a cost curve, seasonal scheduling, water-constraint analysis, scenario re-simulation, sensitivity analysis, standalone HTML dashboard.

Run: `python data/generate_data.py && python notebooks/analysis.py`, then open `dashboard/index.html`.
