# 01 — Saudi Construction Activity & Cost Indices — Early-Warning Evidence from Public Aggregates

## At a glance

**Headline finding:** Construction grew 4.1% in real terms in 2025 and was 8.0% of GDP, while the December 2025 Construction Cost Index rose 1.1% year on year in both residential and non-residential sectors — with energy up 9.9%, far above the headline index.

**Data:** Fully real published data, no simulated layer. 36 rows in
[`data/published_aggregates.csv`](data/published_aggregates.csv)
(33 primary, 3 secondary, 0 press-only).
Every row carries one source URL, a primary/secondary flag and a press-only flag.

**Decision:** Track input-cost exposure by component (energy, labour, equipment) and approval/procurement lead times as early-warning triggers; do not budget contingency from the 1.1% headline index alone.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) ·
**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/) ·
**Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Headline figure](reports/figures/cci_components_dec2025.svg)

## Scope (honest reframing)

Construction activity (GDP, licences/permits), construction input-cost indices, and published delay-factor evidence. It does not measure delay or cost overrun on any individual project: no public project-level register with planned vs actual dates exists in the sources used.

## Findings (published data only)

- Real construction growth 4.1% in 2025 (Q4: 4.0% year on year); construction share of current-price GDP 8.0% of SAR 4,789bn.
- CCI December 2025: +1.1% year on year general, residential and non-residential; November 2025 was also +1.1%, so the annual rate was flat between those two months.
- Component spread matters more than the headline: energy +9.9% vs basic materials +0.2% (residential) / +0.3% (non-residential) in December 2025.
- Residential labour +1.7% and equipment rental +1.3%; non-residential labour +1.5%, equipment +1.3%, wood/carpentry +2.7%.
- Licensing volume is large: more than 574,000 municipal licences in 2025 including 78,000 building permits and about 199,000 excavation licences; average municipal licence issuance about 24 hours.
- Published review evidence: 16 studies, 140 delay factors, 7 rated unacceptable-risk — centred on material delivery, approvals/decisions, subcontractors, price escalation and equipment/material shortages (secondary evidence, not an official rate).

Descriptive first-to-last changes for repeated series are computed in
[`reports/results.json`](reports/results.json). No correlation is reported
(series too short / not paired at a common frequency) and no single forecast
headline is quoted. Nothing here is a causal claim.

## Limitations

- No public project-level planned-vs-actual schedule or cost data: no national delay rate or overrun rate is estimated here.
- Licence definitions differ between the 2024 and 2025 ministry releases, so licence counts are not treated as one continuous series.
- CCI measures input prices (51 items, 13 regions, base 2023), not project cost outcomes; component weights differ by project.
- Delay-factor counts come from a published review of 16 studies (secondary), not an official census of projects.
- Counts published as 'more than X' are stored at the stated floor (e.g. 574000) and labelled as such in the metric/segment names.

## Sources

- [primary] GASTAT Construction Cost Index December 2025 — https://www.stats.gov.sa/documents/20117/2435267/CCI+Dec+2025-AR.pdf/a1732a0b-0256-3cc1-55d3-48224296497a?t=1769057879115
- [primary] GASTAT GDP Q4 and full-year 2025 bulletin — https://stats.gov.sa/documents/20117/2435267/GDP_Q4_2024_AR.pdf_fixed_12322956/0991fabd-97e6-449d-7293-027068aeba80?version=1.0&t=1773037126161&download=true
- [primary] Ministry of Municipalities and Housing, municipal licences 2025 — https://momah.gov.sa/ar/node/16393
- [primary] Ministry of Municipalities and Housing, municipal sector achievements 2024 — http://momah.gov.sa:443/ar/node/14880
- [secondary] Published review of Saudi construction-delay studies (2024), via OUCI record — https://ouci.dntb.gov.ua/en/works/42r0j884/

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
