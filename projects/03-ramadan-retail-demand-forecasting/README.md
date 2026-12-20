# 03 — Ramadan Retail Demand Forecasting

## At a glance

**Headline finding:** Ramadan uplift reached +84.6% for dates & Ramadan foods; a Hijri-aware calendar model cut hold-out MAPE to 13.5% vs ~29–33% for baselines.

**Data:** Simulated. Simulated layers are labelled simulated everywhere they appear and are never presented as a real company's data.

**Decision:** Order by category-specific Ramadan phase (pre-Ramadan, last 10 days, Eid), not by Gregorian month.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Ramadan Retail Demand Forecasting — headline figure](reports/figures/ramadan_uplift_by_category.svg)

> **Sensitivity — what is assumed vs robust:** Uplift percentages are generator assumptions; the transferable result is that Hijri-aware features beat Gregorian seasonality on held-out data. Refit on real POS history before ordering.

**How big is the Ramadan surge by category, how well can next Ramadan be forecast, and what should be ordered — and when?**

> ⚠ **Simulated data.** Daily category sales for a fictional Saudi retailer, 2023–2025, generated with documented rules and seed 42 ([data/README.md](data/README.md)). No real retailer is represented. Ramadan windows are approximations (real dates depend on moon sighting). Every number below is computed by [notebooks/analysis.py](notebooks/analysis.py) into [reports/results.json](reports/results.json).

**Dashboard:** [open the live dashboard](https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/) or [dashboard/index.html](dashboard/index.html) locally — standalone, works offline.

## The problem

Saudi retail demand follows a Hijri calendar that global seasonality models miss. Ramadan moves ~11 days earlier every Gregorian year, so a model trained on "March = peak" plans the surge in the wrong month within two years. Inside Ramadan, categories peak at different times: dates and food stock up *before* Ramadan, fashion, beauty and toys surge in the *last 10 days* and Eid, and electronics actually dips — its peak is White Friday. Wrong forecasts mean stockouts in the highest-revenue weeks and waste/markdowns after Eid. The decision owner is the retail planner/category manager setting order quantities and order-by dates per category.

## Questions and headline answers

1. **How big is the surge, by category?** Ramadan median daily units vs baseline: Dates & Ramadan Foods **+84.6%**, Beverages **+59.0%**, Sweets & Chocolate **+47.5%**, Home & Kitchen **+33.1%**, Beauty **+12.4%**, Toys & Gifts **+11.5%**, Fashion **−2.4%** (its surge is last-10-days/Eid: Eid **+122%**), Electronics **−9.1%** (White Friday **+331%** instead). Pre-Ramadan stock-up is even stronger for food: Dates **+115.7%**, Beverages **+80.5%** in the 14 days before Ramadan.
2. **What is Ramadan worth?** ~29 days/year carrying **9.3% of revenue** (SAR 334.6M total simulated revenue over 3 years), with online share rising from 24.0% baseline to 33.9% in Ramadan.
3. **Where does it break?** Stockouts hit **4.9%** of peak-window category-days vs **1.8%** baseline — and stockout days censor sales, so raw uplift understates demand (Dates uplift +84.6% raw, +85.8% excluding stockout days; Sweets +47.5% vs +50.6%).
4. **Can next Ramadan be forecast?** On a Ramadan 2025 hold-out, a calendar regression (Hijri phase, days-to-Ramadan, weekend, payday, planned promotion, trend) reaches **13.5% MAPE in Ramadan** vs 29.2% for Hijri seasonal-naive and ~33% for moving-average/exponential-smoothing baselines.
5. **What should be ordered?** Forecast-based ordering lifts simulated service level from **67.4% to 95.2%** in the hold-out window (lost units 88,111 → 12,957) under stated lead-time/fill-rate assumptions. Next-Ramadan order plan by category is in the dashboard and below.

## Data — simulated, honestly

8,796 raw rows → 8,768 clean category-days (1,096 days × 8 categories). Generation mirrors the real process: Hijri-aware phases, Saudi Fri/Sat weekend, payday effect, promotion elasticity by category, trend, and stockout censoring. Messy data injected and cleaned with a logged audit trail: 28 duplicates dropped, 38 missing/negative unit values imputed by category×phase median, 9 price outliers (×10) replaced, 40 missing discounts filled, 34 revenues recomputed. Full rules, Ramadan windows and data dictionary: [data/README.md](data/README.md).

## A-to-Z process

1. **Framing** — decision: per-category order quantities and order-by dates for next Ramadan; KPIs defined before modelling (uplift vs baseline, MAPE in Ramadan, service level).
2. **Sourcing** — simulated data with documented causal structure; no real retailer data exists for a portfolio project, so honesty = labelling + assumptions.
3. **Cleaning** — logged decisions above; complete date×category grid asserted.
4. **EDA** — weekly series with Ramadan shading, phase seasonal index (White Friday 2.06, Ramadan last-10 1.83, pre-Ramadan 1.43, Eid 1.49 vs baseline 1.00), day-of-week pattern (Fri index 1.18, Sun 0.92), manual decomposition (31-day trend + phase index + residual σ=0.13).
5. **Statistics** — Mann-Whitney Ramadan vs baseline per category with rank-biserial effect sizes (Dates r=0.96, Beverages r=0.89, Electronics r=−0.13 p=0.052 — honestly not credible; Fashion r=0.06 p=0.33 — no Ramadan effect, the action is Eid), bootstrap 95% CIs on uplift, Spearman discount vs normalised units ρ=0.53.
6. **Forecasting** — time-based hold-out (train < 15 Feb 2025; test 15 Feb–5 Apr 2025 covering pre-Ramadan, Ramadan, Eid). Four models, same test window.
7. **Evaluation** — MAPE overall / in Ramadan / in last-10-days+Eid window; baselines included so the regression has to earn its complexity.
8. **Dashboard** — KPI cards, demand series, uplift chart, forecast vs actual, model table, order-plan table, planning rules.
9. **Recommendations** — pain → evidence → decision → impact, ranked planning rules below.
10. **Reproducibility** — seed 42, scripted generation, `results.json` as single source of numbers.

## Forecast model comparison (Ramadan 2025 hold-out)

| Model | MAE (units/day) | MAPE overall | MAPE Ramadan | MAPE last-10d+Eid |
|-------|----------------:|-------------:|-------------:|-------------:|
| **Calendar regression** | 85 | **12.8%** | **13.5%** | **14.0%** |
| Hijri seasonal-naive (lag 354d × growth) | 190 | 29.4% | 29.2% | 27.4% |
| Exponential smoothing | 263 | 30.7% | 32.6% | 42.5% |
| Moving average (28d) | 273 | 31.1% | 33.0% | 43.4% |

The Hijri seasonal-naive is the strongest baseline — aligning by the 354-day Hijri year beats Gregorian lags — but it cannot see promotions, trend shifts or phase timing inside Ramadan. The regression's advantage is exactly the calendar structure. Caveat: simulated data has cleaner structure than real POS data, so treat 13.5% as a method comparison, not a promised real-world error.

## Next Ramadan order plan (scenario)

Forecast window 4 Feb – 22 Mar 2026 (pre-Ramadan → Eid): **261,494 units** total, 80% band 220,326–310,360, assuming 2025-style promotion depth by phase.

| Category | Forecast units | Peak week | Lead | Safety stock | Suggested first order | Order by |
|----------|---------------:|----------:|-----:|-------------:|----------------------:|----------|
| Beverages | 90,549 | 15,706 | 7d | 967 | 47,183 | 2026-01-21 |
| Dates & Ramadan Foods | 49,117 | 9,991 | 10d | 427 | 29,839 | 2026-01-18 |
| Sweets & Chocolate | 35,371 | 7,897 | 14d | 407 | 15,490 | 2026-01-14 |
| Beauty & Personal Care | 27,131 | 6,738 | 21d | 480 | 10,521 | 2026-01-07 |
| Fashion | 24,116 | 6,506 | 35d | 543 | 8,204 | 2025-12-24 |
| Home & Kitchen | 17,521 | 3,038 | 21d | 293 | 9,410 | 2026-01-07 |
| Toys & Gifts | 11,767 | 2,888 | 28d | 247 | 4,375 | 2025-12-31 |
| Electronics | 5,922 | 1,336 | 28d | 149 | 2,443 | 2025-12-31 |

First order covers pre-Ramadan + first two Ramadan weeks plus safety stock, net of an assumed 7 baseline days opening stock. Order-by = Ramadan start − lead time − 21-day buffer. Long-lead categories (fashion, toys, electronics) must be committed in December — before the surge is visible in sales.

## Ramadan planning rules

1. Anchor the plan to Ramadan start (Hijri), never a Gregorian month; re-date every year.
2. Food/beverage cover lands 2–3 weeks before Ramadan; fashion/beauty/toys cover targets last-10-days + Eid.
3. Category phase uplifts, not one chain-wide factor — electronics needs White Friday cover, not Ramadan cover.
4. Safety stock from forecast error, higher for long-lead categories.
5. Plan on uplift *excluding* stockout days; stockouts censor demand.
6. Freeze the promotion plan into the forecast — discount depth is a demand input.
7. Stop replenishing Ramadan lines at Eid; pre-plan markdown/return-to-vendor for perishables.

## How to run

```bash
# from the repository root
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cd projects/03-ramadan-retail-demand-forecasting
python data/generate_data.py
python notebooks/analysis.py
# then open dashboard/index.html in any browser
```

## Limitations — read before quoting any number

- **Simulated data** with documented rules; real demand has competitor actions, weather, pricing changes and assortment effects this does not.
- Ramadan windows are approximations; real start shifts with moon sighting.
- One hold-out Ramadan is evidence, not proof; re-validate each year and track forecast bias by phase.
- Regression assumes planned promotions are known in advance.
- Inventory simulation assumes stated lead times, 92% supplier fill, 0–3 day lead jitter, weekly review; ending inventory (20,174 units forecast policy vs 8,176 naive) is not costed for waste/markdown — service level is bought with stock, and the trade-off needs margin data.
- Category-level only; SKU/store allocation needs real POS and inventory data.

## Skills demonstrated

Hijri-aware calendar feature engineering · time-series decomposition · hypothesis testing with effect sizes and bootstrap CIs · baseline-first forecast evaluation with time-based hold-out · prediction intervals · inventory policy simulation (order-up-to, safety stock, service level) · standalone HTML dashboard · honest simulated-data practice.
