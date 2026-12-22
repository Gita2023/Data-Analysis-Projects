# 04 — Saudi Last-Mile Delivery — Huge Volume, Three-Region Concentration, COD Risk

## At a glance

**82.1% — of delivery orders sit in just three regions (Riyadh, Makkah, Eastern).** Scale is proven and concentration is extreme — network and COD policy should be designed region by region, not nationally averaged.

**Headline finding:** Delivery orders exceeded 409 million in 2025 (+42.1%) and parcels exceeded 230 million, with Riyadh, Makkah and the Eastern Region taking 82.1% of delivery orders (press-reported regional split).

**Decision:** Keep COD risk-conditioned (complete national address, order confirmation, category/region limits measured internally) and manage cost per successful delivery — public aggregates prove scale and concentration, not a firm's refusal rate.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) ·
**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/04-last-mile-delivery-sla-returns/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/04-last-mile-delivery-sla-returns/dashboard/) ·
**Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Headline figure](reports/figures/regional_share.svg)

## The business problem

A Saudi e-commerce or delivery operator must decide where to place capacity, how to condition cash-on-delivery, and what service promise is credible — in a market doing 409m+ delivery orders a year, growing 42.1%, with 82.1% of orders in three regions and a national-address requirement now in force. What do the public aggregates prove, and what must be measured internally before changing COD policy?

GASTAT warehousing/logistics aggregates (delivery orders, parcels, licensed parcel companies, logistics centres, regional shares), the national-address requirement, and SAMA electronic-payment context. No public COD-refusal, failed-delivery or returns rate exists in these sources, so none is estimated.

## How the analysis was done

1. **Problem** — Framed as capacity-placement and COD-policy decisions under extreme regional concentration and 42.1% volume growth.
2. **Data** — 23 published aggregates: GASTAT warehousing/logistics statistics, regional delivery shares, national-address rule, SAMA electronic-payment context.
3. **Cleaning / validation** — Flag/source validation per row; delivery orders (35 min) and parcels (2 days) kept as separate activities; 'more than X' counts at stated floors, so derived growth is labelled floor-based.
4. **EDA** — Volume growth, regional concentration, licence distribution by port type, logistics-centre scale, payment context.
5. **Statistics** — Descriptive statistics on regional shares, customs licences and published growth rates; concentration (HHI); chi-square goodness-of-fit on customs-licence counts with Cohen's w; bootstrap CIs; growth decomposition with implied 2024 bases.
6. **Modelling / evaluation** — Trend/correlation models are explicitly not estimable: every paired series has n=2 (2024–2025), where OLS has zero degrees of freedom and correlation is spuriously ±1. Reporting that guard is the evaluation.
7. **Dashboard** — Hero concentration figure, KPI cards, regional/payment charts, growth-rate comparison chart, method stages, statistics table, recommendations; sources and limitations last.
8. **Recommendation** — Region-first capacity design, risk-conditioned COD with national-address gating, and cost-per-successful-delivery management.

## Statistics

- Regional shares (n=3): mean 27.3667%, median 22.1%, SD 14.8194, range 15.9–44.1%; top-3 = 82.1%, rest of Kingdom 17.9%, HHI = 3006.44.
- Implied regional orders (floor-based, of 409.0m+): riyadh 180.369m, makkah 90.389m, eastern region 65.031m.
- Growth decomposition: delivery orders imply 287.8255m in 2024 (+121.1745m increment); parcels +50.0m on floors; licensed companies imply 46.9974 in 2024.
- Chi-square customs licences by port type: chi2=374.0255, df=2, p=<0.001, Cohen w=0.369 (n=2747 licences; shares {'seaports': 49.545, 'airports': 30.688, 'land_ports': 19.767}).
- Published growth rates (n=5 heterogeneous): mean 20.9502%, median 15.873%, SD 14.4935, CV 0.6918; bootstrap mean 95% CI [10.7746, 33.5067] (seed 20261222).
- Logistics centres: 1.4458m sqm per centre on average. Trend/correlation: not estimable at n=2, reported as such rather than fabricated.

| Test | Statistic | p | Effect size | n | Interpretation |
|---|---|---|---|---|---|
| Concentration: HHI of regional delivery shares (incl. rest of Kingdom) | HHI = 3,006 | — | top-3 share % = 82.1 | 3 regions + rest | HHI above 2,500 is 'highly concentrated' in antitrust convention — here it simply means capacity, fleet and COD policy must be designed for three regions first. |
| Chi-square goodness-of-fit: customs licences vs equal by port type | chi2 = 374 | <0.001 | Cohen w = 0.369 | 2747 | Clearance capacity is seaport-heavy (1,361 of 2,747 licences) — import-entry geography is uneven, which matters for where parcel supply enters the network. |
| Bootstrap 95% CI, mean top-3 regional share | mean % = 27.37 | — | 95% CI = 15.9 to 44.1 | 3 | At n=3 the interval is illustrative only; the decision-grade fact is the 82.1% top-3 share itself, not the mean region. |
| Bootstrap 95% CI, mean published growth rate | mean % = 20.95 | — | 95% CI = 10.7746 to 33.5067 | 5 | Growth is broad-based across volume, companies, payments and sector GDP — but delivery orders (+42.1%) are the outlier that strains capacity. |
| OLS trend / Pearson-Spearman correlation / Mann-Kendall | not estimable = — | — | n per paired series = 2 | 2 | Every paired series is 2024–2025 only: OLS would have zero degrees of freedom and correlation would be a spurious ±1. None is reported — that guard is part of the method. |

| Series | n | Mean | Median | SD | IQR | CV | Min–Max |
|---|---|---|---|---|---|---|---|
| Delivery-order share, top-3 regions (percent) | 3 | 27.37 | 22.1 | 14.82 | 14.1 | 0.5415 | 15.9–44.1 |
| Valid customs clearance licences by port type (licences) | 3 | 915.7 | 843 | 413.8 | 409 | 0.4519 | 543–1,361 |
| Published growth rates (heterogeneous metrics, descriptive only) (percent yoy) | 5 | 20.95 | 15.87 | 14.49 | 12.88 | 0.6918 | 4.1–42.1 |

Aggregates are not microdata: n is stated for every test, effect sizes and
intervals are reported alongside p-values, and nothing here is a causal claim.
Full machine-readable output: [`reports/results.json`](reports/results.json)
(`statistics` and `method_stages` keys).

## Findings

- Delivery orders: more than 409m fulfilled in 2025, +42.1% vs 2024; average delivery time 35 minutes.
- Parcels/postal shipments: more than 230m in 2025 vs more than 180m in 2024; average delivery time 2 days; licensed parcel freight companies 54, +14.9%.
- Active logistics centres 24 in 2025, total area 34.7m sqm (press-reported from GASTAT).
- Regional concentration (press-reported): Riyadh 44.1%, Makkah 22.1%, Eastern Region 15.9% — combined 82.1% of delivery orders.
- From January 2026 parcel companies must not accept/transport postal shipments without the national address (Transport General Authority).
- Electronic payments 85% of individual retail transactions in 2025 vs 79% in 2024 (SAMA) — prepaid is mainstream, but this does not measure COD share in delivery.

## Recommendation & impact

- **Design capacity by region, not by national average.** With 82.1% of orders in three regions (HHI in the statistics table), hub, fleet and cut-off design should start in Riyadh/Makkah/Eastern and treat the rest as a different service problem.
- **Condition COD, do not ban or blanket-allow it.** Require complete national address (now a regulatory gate for parcels) and order confirmation; set category/region COD limits from your own refusal data — public data cannot set them for you.
- **Manage cost per successful delivery.** At 42.1% volume growth, failed attempts scale with orders; track first-attempt success and return-to-origin by region before promising tighter SLAs.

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

Fully real published data, no simulated layer. 23 rows in
[`data/published_aggregates.csv`](data/published_aggregates.csv)
(14 primary, 9 secondary,
9 press-only). Every row carries one source URL, a
primary/secondary flag and a press-only flag.

- Delivery orders (largely on-demand/food-type fulfilment, average 35 minutes) and parcels/postal shipments (average 2 days) are different activities; they must not be added or treated as one e-commerce series.
- No public unified COD refusal, failed-attempt, return-to-origin or SLA-breach rate: internal measurement is required before changing COD policy.
- Regional shares are press-reported (secondary, press-only) from the GASTAT release; counts published as 'more than X' are stored at the stated floor.
- Electronic-payment share is for individual retail payment transactions, not the payment mix of delivery orders.

No correlation or trend model is reported: paired published series here have n=2, where correlation is always ±1 and OLS has no degrees of freedom — both would be fabrication. No single forecast headline is quoted; public aggregates here describe published periods only, and every statistic states its n.

- [secondary, press-only] Al Watan report of GASTAT logistics statistics, regional delivery shares (press report only) — https://www.alwatan.com.sa/article/1190994
- [primary] GASTAT GDP Q4 and full-year 2025 bulletin — https://stats.gov.sa/documents/20117/2435267/GDP_Q4_2024_AR.pdf_fixed_12322956/0991fabd-97e6-449d-7293-027068aeba80?version=1.0&t=1773037126161&download=true
- [primary] GASTAT Warehousing and Logistics Statistics 2025 — https://stats.gov.sa/documents/20117/2435281/Warehousing+and+Logistics+Statistics+2025-AR.pdf/649eab97-4406-18d7-c622-8c80789cae21?t=1796792211922
- [primary] SAMA, electronic payments share of retail payments 2025 — https://sama.gov.sa/ar-sa/MediaCenter/News/pages/news-1139.aspx
- [secondary, press-only] SPA report of GASTAT Warehousing and Logistics Statistics 2025 (press report only) — https://www.spa.gov.sa/en/N2747012
- [primary] Transport General Authority, national-address requirement for parcel shipments from January 2026 — https://tga.gov.sa/ar/media-center/news-details/the-general-transport-authority-announced-today-that,-beginning-januar
