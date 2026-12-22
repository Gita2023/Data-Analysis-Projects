# 03 — Ramadan Retail Demand in Saudi Arabia — Two Peaks, Two Different Baskets

## At a glance

**−47.6% — POS spending in Eid week vs Ramadan's last week (SAR 20.10bn → 10.54bn).** Ramadan is not one demand curve. Stock bought for the wrong peak becomes markdown in a single week.

**Headline finding:** POS spending peaked twice, not once: SAR 17.58bn in the pre-Ramadan week (food-led) and SAR 20.10bn in Ramadan's last week (clothing/jewellery-led), then fell to SAR 10.54bn in Eid week.

**Decision:** Plan Ramadan as phases with category-specific stock and exit dates — food availability before the month, clothing/jewellery depth for the last week, and a hard stop on late buying before Eid-week demand drops.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) ·
**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/) ·
**Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Headline figure](reports/figures/pos_total_by_week.svg)

## The business problem

A Saudi retailer planning Ramadan must decide when to build food availability, when to deepen clothing and jewellery, and when to stop buying. The published POS weeks show two peaks with opposite baskets and a cliff after Eid — how should stock, staffing and exit dates follow the phases instead of a single monthly average?

Weekly SAMA point-of-sale (POS) spending around Ramadan 2025 by category, plus electronic-payment share and sector GDP context. POS card spending is not total retail sales and not store/SKU demand, so no single demand forecast is produced.

## How the analysis was done

1. **Problem** — Framed as phase-based stock/staffing/exit decisions for Ramadan, against the default of a single monthly average.
2. **Data** — 46 published aggregates: SAMA weekly POS spending by category around Ramadan 2025, press-reported week-on-week changes, electronic-payment share, sector GDP context.
3. **Cleaning / validation** — Flag/source validation per row; weekly levels aligned to six named phases (pre-Ramadan, days 2–8, 9–15, 16–22, 23–29, Eid week); press-only rounded figures kept separate from weekly levels.
4. **EDA** — Phase curve for the total, category curves and volatility (CV), last-week surge decomposition by category, Eid-week cliff.
5. **Statistics** — Descriptive statistics per category; OLS time trend with CI/p/R²; Spearman and Mann-Kendall trend tests; Pearson/Spearman clothing–jewellery correlation with Fisher CI; Kruskal-Wallis across categories; bootstrap CIs for mean weekly spend and clothing share.
6. **Modelling / evaluation** — Linear trend vs phase-mean model compared by R² — the evaluation that proves a straight line is the wrong planning model for Ramadan.
7. **Dashboard** — Hero cliff figure, KPI cards, weekly/category charts, clothing–jewellery scatter with OLS fit, method stages, statistics table, recommendations; sources and limitations last.
8. **Recommendation** — Phase-specific buying, a hard pre-Eid exit date, and staffing/replenishment matched to the two-peak curve.

## Statistics

- All-sector POS (n=6 weeks): mean 14.9033 SAR bn, median 14.05, SD 3.4143, IQR 3.575, CV 0.2291, range 10.54–20.1.
- Category volatility (CV): jewellery 0.5713, clothing footwear 0.5467, food beverages 0.2754, restaurants cafes 0.2351 — jewellery/clothing are the swing categories, restaurants/cafes the steadiest.
- OLS trend slope -0.3811 SAR bn/week (95% CI [-2.8588, 2.0965], p=0.691, R²=0.0436) vs phase-model R²=0.9833; Mann-Kendall tau=-0.0667 (p=1.000), Spearman rho=-0.2.
- Clothing–jewellery (n=6): Spearman rho=1.0 (exact p=0.003), Pearson r=0.9806 (Fisher 95% CI [0.828, 0.998]); food–clothing rho=0.3143 (p=0.564).
- Kruskal-Wallis across categories: H=14.7667, df=3, p=0.002, epsilon-squared=0.642 (6 weeks each, shared weeks caveat).
- Bootstrap mean weekly POS 14.9033 SAR bn (95% CI [12.5633, 17.4333], seed 20261222); clothing share 0.1075 (95% CI [0.0771, 0.1358]).
- Surge decomposition, last week vs days 2–8 (+7.0 SAR bn): food beverages 7.4286%, clothing footwear 27.5714%, jewellery 9.5714%, restaurants cafes 12.5714%, other sectors residual 42.8571%; last week is 22.4782% of the six-week total.

| Test | Statistic | p | Effect size | n | Interpretation |
|---|---|---|---|---|---|
| OLS linear trend, all-sector POS over 6 weeks | slope SAR bn/wk = -0.3811 | 0.691 | R-squared = 0.0436 | 6 | A straight line explains almost nothing (slope 95% CI [-2.8588, 2.0965]) — Ramadan demand is a phase pattern, not a trend. Planning on a trend or monthly average is the error this analysis removes. |
| Phase-mean model vs linear trend (model evaluation) | phase R-squared = 0.9833 | — | linear R-squared = 0.0436 | 6 | Four phase means (pre / early-mid / last week / Eid) explain the overwhelming share of weekly variance — buy and staff by phase. |
| Mann-Kendall / Spearman time trend, total POS | tau = -0.0667 | 1.000 | Spearman rho = -0.2 | 6 | No monotonic trend across the six weeks, confirming the two-peak shape rather than growth or decline. |
| Spearman/Pearson: clothing vs jewellery POS | rho = 1 | 0.003 | Pearson r = 0.9806 | 6 | Perfect rank co-movement across phases (Fisher 95% CI for r: [0.828, 0.998]) — one late-Ramadan basket, planned together. |
| Kruskal-Wallis across 4 POS categories | H = 14.77 | 0.002 | epsilon-squared = 0.642 | 6 per category | Category spending levels differ strongly; combined with opposite peak timing, a single Ramadan uplift factor per store would misallocate stock. |
| Bootstrap 95% CI, mean weekly POS | mean SAR bn = 14.9 | — | 95% CI = 12.5633 to 17.4333 | 6 | Even the mean week is uncertain at n=6 — another reason to plan by phase ranges, not a point average. |
| Bootstrap 95% CI, clothing share of POS | share = 0.1075 | — | 95% CI = 0.0771 to 0.1358 | 6 paired weeks | Clothing share swings by phase; the paired bootstrap interval quantifies how unstable a fixed share assumption would be. |

| Series | n | Mean | Median | SD | IQR | CV | Min–Max |
|---|---|---|---|---|---|---|---|
| All-sector POS by week (SAR bn/week) | 6 | 14.9 | 14.05 | 3.414 | 3.575 | 0.2291 | 10.54–20.1 |
| POS food beverages by week (SAR bn/week) | 6 | 2.24 | 1.995 | 0.6169 | 0.55 | 0.2754 | 1.65–3.33 |
| POS clothing footwear by week (SAR bn/week) | 6 | 1.602 | 1.385 | 0.8756 | 0.55 | 0.5467 | 0.57–3.16 |
| POS jewellery by week (SAR bn/week) | 6 | 0.475 | 0.375 | 0.2713 | 0.1875 | 0.5713 | 0.25–0.99 |
| POS restaurants cafes by week (SAR bn/week) | 6 | 1.795 | 1.8 | 0.422 | 0.6975 | 0.2351 | 1.3–2.24 |

Aggregates are not microdata: n is stated for every test, effect sizes and
intervals are reported alongside p-values, and nothing here is a causal claim.
Full machine-readable output: [`reports/results.json`](reports/results.json)
(`statistics` and `method_stages` keys).

## Findings

- All-sector POS: 17.58 (pre-Ramadan) → 13.10 → 13.62 → 14.48 → 20.10 (last week) → 10.54 SAR bn (Eid week).
- Food & beverages led preparation: SAR 3.33bn pre-Ramadan (+74.9% week on week, press-reported), easing to 1.89bn by Ramadan days 16–22 (−2% that week, press-reported).
- Clothing & footwear rose from 1.23bn (days 2–8) to 3.16bn in the last week, then 0.57bn in Eid week; jewellery 0.32bn → 0.99bn → 0.25bn over the same phases.
- Last-week total was 53.4% above Ramadan days 2–8 and Eid week was 47.6% below the last week (computed from the published weekly levels).
- Electronic payments were 85% of individual retail payment transactions in 2025 vs 79% in 2024 (SAMA, primary) — POS/card data therefore cover most, but not all, retail payment activity.
- Sector context: wholesale/retail/restaurants/hotels real growth 6.2% in 2025, 12.3% of GDP — a combined activity, not retail alone.

## Recommendation & impact

- **Buy by phase, not by month.** Food depth before Ramadan, clothing/jewellery depth into the last week, restaurants/cafes held through Eid — each category has a different peak week in the data.
- **Set a hard exit date before Eid.** Total POS fell 47.6% in Eid week and clothing fell from 3.16bn to 0.57bn; late seasonal buying converts straight to markdown.
- **Staff and replenish to the phase curve.** The linear trend explains almost nothing (see statistics); roster and replenishment should follow the two-peak phase pattern, validated on your own till data.

Want this method applied to your own internal data? **ORMITA Analytics
Solutions** — [https://ormita.netlify.app](https://ormita.netlify.app)

## How to run

```bash
python data/generate_data.py   # validates the committed CSV only; generates nothing
python notebooks/analysis.py   # results.json, figures, dashboard, README/memo
python sql/run_sql.py          # SQL KPI queries against the published CSV (SQLite)
# then open dashboard/index.html (works offline)
```

## Skills demonstrated

Problem framing and decision design; published-data curation and validation;
EDA; descriptive statistics, OLS with confidence intervals, rank and
correlation tests with effect sizes, bootstrap intervals and growth
decomposition (stdlib, fixed seed, reproducible); SQL KPI queries; standalone
offline HTML dashboard; Arabic summary.

## Sources & limitations

Fully real published data, no simulated layer. 46 rows in
[`data/published_aggregates.csv`](data/published_aggregates.csv)
(6 primary, 40 secondary,
10 press-only). Every row carries one source URL, a
primary/secondary flag and a press-only flag.

- POS measures executed card transactions at terminals; cash, some online channels and informal sales are outside it, so levels understate total retail.
- Weekly category levels are a secondary compilation of SAMA weekly releases (flagged secondary); week-on-week press figures are press-only rows and rounded (e.g. SAR 17.5bn vs 17.58bn).
- One Ramadan (2025) only: phase pattern is descriptive for that year; salary timing, promotions and calendar shift can move it. No forecast headline is quoted.
- Category definitions are SAMA POS sectors, not a retailer's departments or SKUs.

Correlations use the 6 published POS weeks of Ramadan 2025; they describe that year's phase co-movement, not a causal or forecasting relationship. No single forecast headline is quoted; public aggregates here describe published periods only, and every statistic states its n.

- [secondary, press-only] Arab News report of SAMA weekly point-of-sale data, week to 1 Mar 2025 (press report only) — https://www.arabnews.com/finance/saudi-consumer-spending-surges-35-to-46bn-ahead-of-ramadan-2592495
- [secondary, press-only] Arrajol report of SAMA weekly point-of-sale data, 16-22 Mar 2025 (press report only) — https://www.arrajol.com/content/370812/%D8%A3%D8%AE%D8%A8%D8%A7%D8%B1/%D8%A7%D9%84%D8%A5%D9%86%D9%81%D8%A7%D9%82-%D9%81%D9%8A-%D8%B1%D9%85%D8%B6%D8%A7%D9%86-%D9%8A%D9%88%D8%A7%D8%B5%D9%84-%D8%A7%D9%84%D8%B5%D8%B9%D9%88%D8%AF-%D9%84%D9%84%D8%A3%D8%B3%D8%A8%D9%88%D8%B9-%D8%A7%D9%84%D8%AB%D8%A7%D9%84%D8%AB-%D8%A8%D9%82%D9%8A%D9%85%D8%A9-144-%D9%85%D9%84%D9%8A%D8%A7%D8%B1-%D8%B1%D9%8A%D8%A7%D9%84
- [primary] GASTAT GDP Q4 and full-year 2025 bulletin — https://stats.gov.sa/documents/20117/2435267/GDP_Q4_2024_AR.pdf_fixed_12322956/0991fabd-97e6-449d-7293-027068aeba80?version=1.0&t=1773037126161&download=true
- [primary] SAMA, electronic payments share of retail payments 2025 — https://sama.gov.sa/ar-sa/MediaCenter/News/pages/news-1139.aspx
- [secondary] Secondary compilation of SAMA Weekly Points of Sale Transactions (22 Mar and 5 Apr 2025 releases), tabulated by week — https://bigalc.ae/sa/ramadan-2027
