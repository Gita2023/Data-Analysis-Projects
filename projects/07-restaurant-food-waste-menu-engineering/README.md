# Project 7 — Saudi Food Loss & Waste and Restaurant Activity — Published Aggregates

## At a glance

**Headline finding:** Published national aggregates put combined food loss and waste at 27.9% in 2025, down from 33.1% in 2019 (GASTAT via SPA), while restaurants and cafes took 12.4% of weekly card POS value in the week ended 5 Dec 2026 — the waste problem is measured nationally, the restaurant opportunity weekly, and neither gives a single outlet's waste rate.

**Data:** Fully real. Published Saudi public aggregates only; no simulated layer.
25 sourced rows in [`data/published_aggregates.csv`](data/published_aggregates.csv)
(0 primary, 25 secondary, 15 press-only), one source URL per row,
retrieved 2026-12-22.

**Scope:** Published Saudi food loss/waste facts (GASTAT/GFSA/SAGO/UNEP aggregates, each with its own definition) plus restaurant-sector activity aggregates (SAMA POS shares via press, GASTAT structural business statistics). No menu-item, branch or waste-log analysis: that requires an operator's own POS and waste records.

**Decision:** Use the national rates to size the prize and set a measurement baseline, then measure inside the outlet: waste by reason and item, food cost per cover, and channel margin from the operator's own POS — public aggregates cannot rank menu items or branches.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/07-restaurant-food-waste-menu-engineering/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql)

![Saudi Food Loss & Waste and Restaurant Activity — Published Aggregates — headline figure](reports/figures/figure_1_food_loss_waste_rate.svg)

## How to run

```bash
python data/generate_data.py   # validates the committed CSV only; generates nothing
python notebooks/analysis.py   # reports/results.json + reports/figures/*.svg + dashboard/index.html
python sql/run_sql.py          # KPI queries on the published CSV
```

## Method

Descriptive statistics on published aggregates only (counts by source type,
per-series first/last/min/max/mean and first-to-last change in
`reports/results.json`). Derived values are labelled derived. No single
forecast headline and no causal claim: short, definition-changing public
series cannot support either.

## Limitations

- Definitions differ: GASTAT combined loss+waste %, SAGO per-capita kg over targeted commodities, and UNEP household-only kg are not interchangeable and are never averaged here.
- Several headline figures are press-reported (press_only=true); verify against the primary GASTAT/GFSA release before operational use.
- POS shares cover card payments in the stated week only — not cash, not delivery-platform orders, and not a full year.
- Cost figures (e.g. SAR 40.4bn) are study estimates with stated scope, not audited national accounts.
- No causal claim links restaurant activity to waste levels from these aggregates.

## Sources

Every row carries its own `source_url`, `source_type` (primary/secondary) and
`press_only` flag in the CSV. Press-only rows must be verified against the
primary release before operational use.

- [GASTAT Food Security Statistics 2025, via SPA release](https://www.spa.gov.sa/en/N2751913)
- [GASTAT Structural Business Statistics 2025, via secondary summary](https://www.qoyod.com/en/reports/saudi-structural-business-statistics/)
- [GFSA field study cited in peer-reviewed article](https://link.springer.com/article/10.1007/s43621-025-02040-9)
- [GFSA field study cited in peer-reviewed article (105+78=183; published total 184, rounding)](https://link.springer.com/article/10.1007/s43621-025-02040-9)
- [National Program to Reduce Food Loss and Waste, cited in study](https://www.thefreelibrary.com/Quantifying+Food+Loss+and+Waste+in+Saudi+Arabia.-a0811449331)
- [Quantifying Food Loss and Waste in Saudi Arabia (MEWA/SAGO-funded study)](https://www.thefreelibrary.com/Quantifying+Food+Loss+and+Waste+in+Saudi+Arabia.-a0811449331)
- [SAGO field study as reported in press](https://gulfnews.com/world/gulf/saudi/saudi-arabia-accounts-for-50-of-global-food-waste-united-nations-data-shows-1.100413238)
- [SAMA weekly POS data as reported in press (card payments only)](https://www.argaam.com/en/article/articledetail/id/1903249)
- [SAMA weekly POS data as reported in press (card payments only)](https://www.argaam.com/en/article/articledetail/id/1959834)
- [UNEP Food Waste Index Report 2024, via secondary table](https://arccjournals.com/blogs/guest-post/food-waste-in-the-gcc)
