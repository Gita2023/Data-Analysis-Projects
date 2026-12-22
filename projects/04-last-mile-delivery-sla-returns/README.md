# 04 — Saudi Delivery & Parcel Logistics Aggregates — Volume, Geography and Payment Context

## At a glance

**Headline finding:** Delivery orders exceeded 409 million in 2025 (+42.1%) and parcels exceeded 230 million, with Riyadh, Makkah and the Eastern Region taking 82.1% of delivery orders (press-reported regional split).

**Data:** Fully real published data, no simulated layer. 23 rows in
[`data/published_aggregates.csv`](data/published_aggregates.csv)
(14 primary, 9 secondary, 9 press-only).
Every row carries one source URL, a primary/secondary flag and a press-only flag.

**Decision:** Keep COD risk-conditioned (complete national address, order confirmation, category/region limits measured internally) and manage cost per successful delivery — public aggregates prove scale and concentration, not a firm's refusal rate.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) ·
**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/04-last-mile-delivery-sla-returns/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/04-last-mile-delivery-sla-returns/dashboard/) ·
**Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Headline figure](reports/figures/regional_share.svg)

## Scope (honest reframing)

GASTAT warehousing/logistics aggregates (delivery orders, parcels, licensed parcel companies, logistics centres, regional shares), the national-address requirement, and SAMA electronic-payment context. No public COD-refusal, failed-delivery or returns rate exists in these sources, so none is estimated.

## Findings (published data only)

- Delivery orders: more than 409m fulfilled in 2025, +42.1% vs 2024; average delivery time 35 minutes.
- Parcels/postal shipments: more than 230m in 2025 vs more than 180m in 2024; average delivery time 2 days; licensed parcel freight companies 54, +14.9%.
- Active logistics centres 24 in 2025, total area 34.7m sqm (press-reported from GASTAT).
- Regional concentration (press-reported): Riyadh 44.1%, Makkah 22.1%, Eastern Region 15.9% — combined 82.1% of delivery orders.
- From January 2026 parcel companies must not accept/transport postal shipments without the national address (Transport General Authority).
- Electronic payments 85% of individual retail transactions in 2025 vs 79% in 2024 (SAMA) — prepaid is mainstream, but this does not measure COD share in delivery.

Descriptive first-to-last changes for repeated series are computed in
[`reports/results.json`](reports/results.json). No correlation is reported
(series too short / not paired at a common frequency) and no single forecast
headline is quoted. Nothing here is a causal claim.

## Limitations

- Delivery orders (largely on-demand/food-type fulfilment, average 35 minutes) and parcels/postal shipments (average 2 days) are different activities; they must not be added or treated as one e-commerce series.
- No public unified COD refusal, failed-attempt, return-to-origin or SLA-breach rate: internal measurement is required before changing COD policy.
- Regional shares are press-reported (secondary, press-only) from the GASTAT release; counts published as 'more than X' are stored at the stated floor.
- Electronic-payment share is for individual retail payment transactions, not the payment mix of delivery orders.

## Sources

- [secondary, press-only] Al Watan report of GASTAT logistics statistics, regional delivery shares (press report only) — https://www.alwatan.com.sa/article/1190994
- [primary] GASTAT GDP Q4 and full-year 2025 bulletin — https://stats.gov.sa/documents/20117/2435267/GDP_Q4_2024_AR.pdf_fixed_12322956/0991fabd-97e6-449d-7293-027068aeba80?version=1.0&t=1773037126161&download=true
- [primary] GASTAT Warehousing and Logistics Statistics 2025 — https://stats.gov.sa/documents/20117/2435281/Warehousing+and+Logistics+Statistics+2025-AR.pdf/649eab97-4406-18d7-c622-8c80789cae21?t=1796792211922
- [primary] SAMA, electronic payments share of retail payments 2025 — https://sama.gov.sa/ar-sa/MediaCenter/News/pages/news-1139.aspx
- [secondary, press-only] SPA report of GASTAT Warehousing and Logistics Statistics 2025 (press report only) — https://www.spa.gov.sa/en/N2747012
- [primary] Transport General Authority, national-address requirement for parcel shipments from January 2026 — https://tga.gov.sa/ar/media-center/news-details/the-general-transport-authority-announced-today-that,-beginning-januar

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
