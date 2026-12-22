# 16 — Saudi Retail Trade Monitor

## At a glance

**Headline finding:** Wholesale and retail operating-revenue growth cooled from 13.5% year-on-year in 2025Q3 to 4.0% in 2026Q3 (low: 3.2% in 2026Q2, as first published), while retail e-commerce growth fell faster — 33.9% to 6.6% — so its premium over retail revenue growth narrowed from 16.9 pp to 2.7 pp. Employees compensation growth stayed near 10% throughout. These are published growth rates moving at different speeds; they do not by themselves show why growth cooled or what happened to margins.

**Data:** Fully real published data, no simulated layer. GASTAT Wholesale and Retail Trade Statistics bulletins, 2025Q3–2026Q3: 61 rows of year-on-year index changes (48 primary from GASTAT PDFs on stats.gov.sa, 13 secondary for 2026Q2 — see the plain statement below). Every row carries a source URL, a primary/secondary flag and a `press_only` flag (0 press-only rows: the secondary quarter reproduces the full bulletin).

**Decision:** Plan Saudi retail assumptions on the cooled growth rate, not the 2025 pace — and treat e-commerce as converging toward overall retail growth rather than pulling away from it, until a later bulletin shows otherwise.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) · **Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/16-saudi-retail-trade-monitor/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/16-saudi-retail-trade-monitor/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Saudi Retail Trade Monitor — headline figure](reports/figures/operating_revenues_yoy.svg)

> **Sensitivity — what is assumed vs robust:** Nothing here is simulated, so there are no generator assumptions to recover. The fragile parts are the short window (five quarters — the first bulletin in this form is Q3 2025), preliminary values that later bulletins revise, and the 2026Q2 rows, which are secondary-flagged. Trend slopes over five quarters are descriptive, not causal.

**Problem.** Retail headlines quote one growth number, but GASTAT publishes four indices (operating revenues, e-commerce sales, employees compensation, automobile sales) across three activities. A retailer or supplier deciding capacity, hiring or channel investment needs to know whether e-commerce is still outgrowing the sector, and whether pay growth is outpacing revenue growth — from the published series, not from a simulated store.

**Data honesty — plain statement on sources.** 2025Q3, 2025Q4, 2026Q1 and 2026Q3 rows are transcribed from the primary GASTAT bulletin PDFs on stats.gov.sa. **2026Q2 figures are only available here from a secondary reproduction of the GASTAT bulletin** (the primary PDF was not directly retrievable from stats.gov.sa at retrieval on 2026-12-20, although the release page exists at https://www.stats.gov.sa/en/w/wholesale-and-retail-trade-statistics-q2-of-2026); those 13 rows are flagged `source_type = secondary` in the CSV, the reproduction opens live and carries the full bulletin text, and its headline figures corroborate press reporting of the same release. Values are as first published (preliminary): later bulletins revise earlier quarters — the Q3 2026 bulletin revised 2025, and secondary reporting of the revised series put Q2 2026 general revenue growth at 4.0% rather than the originally published 3.2% used here. General e-commerce and general compensation growth were not printed in the 2025Q3/Q4 bulletins, so those cells are absent, not estimated.

## Findings (published data)

| Quarter | Revenue (general) | Retail revenue | Retail e-commerce | E-commerce premium | Compensation (general) | Automobile sales |
|---|---:|---:|---:|---:|---:|---:|
| 2025Q3 | 13.5% | 17.0% | 33.9% | 16.9 pp | not printed | 8.9% |
| 2025Q4 | 10.5% | 13.6% | 31.3% | 17.7 pp | not printed | 6.0% |
| 2026Q1 | 7.3% | 9.6% | 18.4% | 8.8 pp | 10.1% | 3.4% |
| 2026Q2 | 3.2% | 5.2% | 13.4% | 8.2 pp | 9.0% | 0.6% |
| 2026Q3 | 4.0% | 3.9% | 6.6% | 2.7 pp | 10.0% | 4.3% |

All values year-on-year % as first published; 2026Q2 secondary-flagged.

- **Growth cooled across activities, unevenly.** General revenue growth fell 13.5% → 4.0% YoY (trend −2.63 pp/quarter, p = 0.011 on five quarters — descriptive only). Retail cooled most (17.0% → 3.9%); wholesale troughed at 0.8% in 2026Q2; motor-vehicle sale/repair was the only activity to re-accelerate in 2026Q3 (7.6%, the fastest that quarter).
- **E-commerce premium is narrowing.** Retail e-commerce outgrew retail revenue in every quarter, but the gap shrank 16.9 pp → 2.7 pp (peak 17.7 pp in 2025Q4). Convergence in growth rates is arithmetic; it does not show e-commerce share of sales, which this bulletin does not publish here.
- **Pay growth did not cool with revenue.** General employees-compensation growth was 10.1%, 9.0%, 10.0% in 2026Q1–Q3 while general revenue growth was 7.3%, 3.2%, 4.0%. That gap is a fact about two indices; without levels, hours or headcount it does not prove margin compression.
- **Automobile sales tracked the cooling, then bounced.** 8.9% → 0.6% → 4.3% YoY, the same shape as motor-vehicle revenue growth.
- **Forecast check, honestly weak.** Holding out 2026Q2–Q3 for general revenue growth: trend MAE 1.95 pp vs naive 3.70 pp — with two holdout points and a turning point inside them, that is not a validated model. No single next-quarter forecast is quoted: two holdout points cannot support one.

![E-commerce sales growth](reports/figures/ecommerce_yoy.svg)

![Employees compensation growth](reports/figures/compensation_yoy.svg)

![Retail e-commerce premium](reports/figures/ecommerce_premium.svg)

## Limitations

- Five quarters is short: this bulletin series starts at Q3 2025, so trend p-values are fragile and no causal claim is made about why growth cooled.
- Values are preliminary as first published and get revised; Q2 2026 general growth was later reported at 4.0% on the revised series vs 3.2% originally. Rerun after updating the transcription if GASTAT republishes.
- 2026Q2 rows are secondary-flagged (see data honesty above).
- Indices are 2023 = 100 (quarter value over base-year average, per GASTAT's Methodology and Quality Report, which describes the source as the Short-Term Business Statistics Survey of establishments). Growth rates are nominal as published; no price adjustment is applied here.
- No levels, market shares, regions or store formats in this project — bulletin growth rates only, by design, so every row stays traceable to one published figure.

## Skills demonstrated

Real published-data transcription with per-row source URLs and primary/secondary flags; growth-premium and cross-index comparison; trend testing with honest significance; holdout forecast evaluation; SQL KPI queries against the published CSV; standalone offline HTML dashboard; Arabic summary; reproducible pipeline with no simulated layer.

## Sources

- GASTAT Wholesale and Retail Trade Statistics bulletins Q3 2025, Q4 2025, Q1 2026, Q3 2026 (primary PDFs, stats.gov.sa) and Q2 2026 (secondary reproduction, ent.news) — per-row URLs in `data/published_retail_trade.csv`.
- GASTAT Methodology and Quality Report for Wholesale and Retail Trade Statistics (Short-Term Business Statistics Survey; index = quarter value / base-year average).

## Reproduce

```bash
python data/generate_data.py    # writes data/published_retail_trade.csv
python notebooks/analysis.py    # trends, premium, figures, results.json, dashboard DATA
python sql/run_sql.py           # SQL KPI queries incl. source-type audit
```
