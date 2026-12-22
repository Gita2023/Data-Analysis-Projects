# Project 8 — Saudi Water Losses (NRW) & Supply — Published Aggregates Monitor

## At a glance

**Headline finding:** Published figures put National Water Company non-revenue water at 35% in February 2026 against a 27% company target, with national losses reported at 36% in 2024 against a 15% programme target — roughly one in three cubic metres distributed is not billed, in a system where desalinated water was 50% of distributed water in 2023.

**Data:** Fully real. Published Saudi public aggregates only; no simulated layer.
27 sourced rows in [`data/published_aggregates.csv`](data/published_aggregates.csv)
(0 primary, 27 secondary, 0 press-only), one source URL per row,
retrieved 2026-12-22.

**Scope:** Published national/utility aggregates only: NRW and loss targets (NWC/MEWA via secondary reports), GASTAT Water Accounts supply mix, coverage, reuse and network scale. No DMA, city or network hotspot ranking is possible from public data — that needs the utility's district-metered flow and billing records.

**Decision:** Sequence by published gap, not invented hotspots: close the 35%-to-27% NRW gap first where the utility's own DMA data shows physical vs apparent losses, and judge new supply against loss reduction — every point of NRW recovered is desalinated water already produced.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/08-water-nrw-hotspots/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql)

![Saudi Water Losses (NRW) & Supply — Published Aggregates Monitor — headline figure](reports/figures/figure_1_non_revenue_water.svg)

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

- NRW figures come from secondary reports citing NWC/MEWA (no primary NWC table retrieved); definitions (NRW vs technical losses vs national losses) and reference dates differ and are kept as separate rows.
- Targets (27% NWC, 15% programme/national) have different owners and years — they are not a single trajectory.
- GASTAT Water Accounts shares depend on the denominator (distributed water vs natural-resource supply vs urban distribution); each row names its segment.
- Tariff cost-recovery figures are estimates (ANB/KAPSARC via secondary summaries), not audited utility accounts.
- No causal or DMA-level claim is made; hotspot analysis requires non-public utility data.

## Sources

Every row carries its own `source_url`, `source_type` (primary/secondary) and
`press_only` flag in the CSV. Press-only rows must be verified against the
primary release before operational use.

- [ANB Capital Saudi Utilities Sector report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [ANB Capital estimate in Saudi Utilities Sector report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [GASTAT Water Accounts 2023, via secondary summary](https://menawaterreview.com/countries/saudi-arabia)
- [KAPSARC estimate via OFW Intelligence summary](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [MEWA Statistical Book via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-network-building-slows)
- [MEWA figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [MEWA tables via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-desalinated-share-urban-supply)
- [MEWA/NWC statistics via secondary summary](https://ourfuturewaterintelligence.com/news/national-water-company-desalinated-share-urban-supply)
- [NWC 2030 target cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure cited in ANB Capital Saudi Utilities Sector report (Nov 2026)](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [NWC figure via secondary summary](https://ourfuturewaterintelligence.com/reports/national-water-company-utility-intelligence-profile-executive-summary)
- [OFW Intelligence summary of official figures](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [OFW Intelligence summary of programme target](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
- [Saudi Water Authority figure cited in ANB Capital report](https://anbcapital.com.sa/documents/182269/0/Saudi+Utilities+Sector+-+Initiation+of+Coverage+Report.pdf/ef6f37f2-1335-93aa-5ee9-fead713bc67d?t=1795013567210)
- [Strategy& Middle East estimate](https://www.strategyand.pwc.com/m1/en/industries/telecommunications/the-cognitive-water-ecosystem.html)
- [Strategy& Middle East, citing national target](https://www.strategyand.pwc.com/m1/en/industries/telecommunications/the-cognitive-water-ecosystem.html)
- [UN SDG indicator 6.4.2 via OFW Intelligence summary](https://ourfuturewaterintelligence.com/reports/water-security-and-supply-outlook-in-saudi-arabia)
