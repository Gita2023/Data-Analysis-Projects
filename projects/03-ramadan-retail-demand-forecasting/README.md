# 03 — Ramadan Retail Demand in Saudi Arabia — SAMA Point-of-Sale Weeks by Phase and Category

## At a glance

**Headline finding:** POS spending peaked twice, not once: SAR 17.58bn in the pre-Ramadan week (food-led) and SAR 20.10bn in Ramadan's last week (clothing/jewellery-led), then fell to SAR 10.54bn in Eid week.

**Data:** Fully real published data, no simulated layer. 46 rows in
[`data/published_aggregates.csv`](data/published_aggregates.csv)
(6 primary, 40 secondary, 10 press-only).
Every row carries one source URL, a primary/secondary flag and a press-only flag.

**Decision:** Plan Ramadan as phases with category-specific stock and exit dates — food availability before the month, clothing/jewellery depth for the last week, and a hard stop on late buying before Eid-week demand drops.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) ·
**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/03-ramadan-retail-demand-forecasting/dashboard/) ·
**Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Headline figure](reports/figures/pos_total_by_week.svg)

## Scope (honest reframing)

Weekly SAMA point-of-sale (POS) spending around Ramadan 2025 by category, plus electronic-payment share and sector GDP context. POS card spending is not total retail sales and not store/SKU demand, so no single demand forecast is produced.

## Findings (published data only)

- All-sector POS: 17.58 (pre-Ramadan) → 13.10 → 13.62 → 14.48 → 20.10 (last week) → 10.54 SAR bn (Eid week).
- Food & beverages led preparation: SAR 3.33bn pre-Ramadan (+74.9% week on week, press-reported), easing to 1.89bn by Ramadan days 16–22 (−2% that week, press-reported).
- Clothing & footwear rose from 1.23bn (days 2–8) to 3.16bn in the last week, then 0.57bn in Eid week; jewellery 0.32bn → 0.99bn → 0.25bn over the same phases.
- Last-week total was 53.4% above Ramadan days 2–8 and Eid week was 47.6% below the last week (computed from the published weekly levels).
- Electronic payments were 85% of individual retail payment transactions in 2025 vs 79% in 2024 (SAMA, primary) — POS/card data therefore cover most, but not all, retail payment activity.
- Sector context: wholesale/retail/restaurants/hotels real growth 6.2% in 2025, 12.3% of GDP — a combined activity, not retail alone.

Descriptive first-to-last changes for repeated series are computed in
[`reports/results.json`](reports/results.json). No correlation is reported
(series too short / not paired at a common frequency) and no single forecast
headline is quoted. Nothing here is a causal claim.

## Limitations

- POS measures executed card transactions at terminals; cash, some online channels and informal sales are outside it, so levels understate total retail.
- Weekly category levels are a secondary compilation of SAMA weekly releases (flagged secondary); week-on-week press figures are press-only rows and rounded (e.g. SAR 17.5bn vs 17.58bn).
- One Ramadan (2025) only: phase pattern is descriptive for that year; salary timing, promotions and calendar shift can move it. No forecast headline is quoted.
- Category definitions are SAMA POS sectors, not a retailer's departments or SKUs.

## Sources

- [secondary, press-only] Arab News report of SAMA weekly point-of-sale data, week to 1 Mar 2025 (press report only) — https://www.arabnews.com/finance/saudi-consumer-spending-surges-35-to-46bn-ahead-of-ramadan-2592495
- [secondary, press-only] Arrajol report of SAMA weekly point-of-sale data, 16-22 Mar 2025 (press report only) — https://www.arrajol.com/content/370812/%D8%A3%D8%AE%D8%A8%D8%A7%D8%B1/%D8%A7%D9%84%D8%A5%D9%86%D9%81%D8%A7%D9%82-%D9%81%D9%8A-%D8%B1%D9%85%D8%B6%D8%A7%D9%86-%D9%8A%D9%88%D8%A7%D8%B5%D9%84-%D8%A7%D9%84%D8%B5%D8%B9%D9%88%D8%AF-%D9%84%D9%84%D8%A3%D8%B3%D8%A8%D9%88%D8%B9-%D8%A7%D9%84%D8%AB%D8%A7%D9%84%D8%AB-%D8%A8%D9%82%D9%8A%D9%85%D8%A9-144-%D9%85%D9%84%D9%8A%D8%A7%D8%B1-%D8%B1%D9%8A%D8%A7%D9%84
- [primary] GASTAT GDP Q4 and full-year 2025 bulletin — https://stats.gov.sa/documents/20117/2435267/GDP_Q4_2024_AR.pdf_fixed_12322956/0991fabd-97e6-449d-7293-027068aeba80?version=1.0&t=1773037126161&download=true
- [primary] SAMA, electronic payments share of retail payments 2025 — https://sama.gov.sa/ar-sa/MediaCenter/News/pages/news-1139.aspx
- [secondary] Secondary compilation of SAMA Weekly Points of Sale Transactions (22 Mar and 5 Apr 2025 releases), tabulated by week — https://bigalc.ae/sa/ramadan-2027

## How to run

```bash
python data/generate_data.py   # validates the committed CSV only; generates nothing
python notebooks/analysis.py   # results.json, figures, dashboard/index.html
python sql/run_sql.py          # SQL KPI queries against the published CSV (SQLite)
# then open dashboard/index.html (works offline)
```

## Skills demonstrated

Real published-data curation with per-row source URLs and primary/secondary
and press-only flags; descriptive change/share analysis with stated limits;
SQL KPI queries against the published CSV; standalone offline HTML dashboard;
Arabic summary; reproducible pipeline with no simulated layer.
