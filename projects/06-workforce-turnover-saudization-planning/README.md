# Project 6 — Saudi Private-Sector Workforce Composition & Saudization — Published Aggregates

## At a glance

**Headline finding:** Register-based (GOSI) private-sector employment reached 12,256,541 in Q2 2025, of which Saudis were 2,461,907 — a derived Saudi share of about 20.1% — even as HRSD reported 2.5 million Saudis in the private sector during 2025; headcount growth and share are different questions because non-Saudi employment grew too.

**Data:** Fully real. Published Saudi public aggregates only; no simulated layer.
41 sourced rows in [`data/published_aggregates.csv`](data/published_aggregates.csv)
(5 primary, 36 secondary, 5 press-only), one source URL per row,
retrieved 2026-12-22.

**Scope:** Workforce composition from GASTAT register-based (GOSI) aggregates by nationality and sex, Saudi employment by occupation, and HRSD Saudization programme aggregates. This differentiates it from Project 15 (labour-force survey unemployment/participation rates): here the unit is registered employment composition. No firm-level turnover, retention or Nitaqat band can be computed from public aggregates.

**Decision:** Plan Saudization on composition arithmetic, not headcount headlines: track Saudi and non-Saudi denominators together, by sex and occupation where published, and verify any firm's own ratio from its GOSI/Nitaqat records — public aggregates set context, not compliance.

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql)

![Saudi Private-Sector Workforce Composition & Saudization — Published Aggregates — headline figure](reports/figures/figure_1_private_sector_employed_register_based.svg)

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

- Register-based counts cover GOSI-registered private-sector workers; they exclude military/security, unregistered self-employment and domestic workers per GASTAT notes.
- Occupation rows use the all-employment universe (total 3,004,118 in Q3 2025), not private sector only — do not divide them by private-sector totals.
- GLMM tabulations are secondary reproductions of GASTAT register statistics; verify against the primary GASTAT bulletin before operational use.
- Profession growth figures (accounting, engineering) are press-reported ministerial statements with an approximate base year.
- No turnover, early-exit or causal Saudization effect can be inferred from these aggregates.

## Sources

Every row carries its own `source_url`, `source_type` (primary/secondary) and
`press_only` flag in the CSV. Press-only rows must be verified against the
primary release before operational use.

- [GASTAT Register-based Labour Market Statistics (GOSI records), tabulated by GLMM](https://gulfmigration.grc.net/saudi-arabia-population-employed-in-the-private-sector-by-nationality-saudi-non-saudi-and-sex-q1-2021-q1-2025/?print=print)
- [GASTAT Register-based Labour Market Statistics (GOSI records), tabulated by GLMM](https://gulfmigration.grc.net/saudi-arabia-population-employed-in-the-private-sector-by-nationality-saudi-non-saudi-q2-2018-q2-2025/?print=print)
- [GASTAT Register-based Labour Market Statistics, tabulated by GLMM (all-employment universe, not private sector only)](https://gulfmigration.grc.net/saudi-arabia-saudi-employed-population-by-occupation-category-q1-2021-q3-2025/?print=print)
- [HRSD Minister statement at 2026 Budget Forum, as reported in press](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD Minister statement, as reported in press](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD Minister statement, as reported in press (four years before Dec 2025)](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD key achievements for 2025 (ministry news release)](https://www.hrsd.gov.sa/en/media-center/news/%D8%A3%D8%A8%D8%B1%D8%B2-%D8%AC%D9%87%D9%88%D8%AF%D8%A7%D9%84%D9%88%D8%B2%D8%A7%D8%B1%D8%A9-%D8%B9%D8%A7%D9%85-2025)
- [Jadwa Saudi Labor Market Update June 2026](https://www.jadwa.com/sites/default/files/2026-06/Saudi%20labor%20market%20update%202025%20-%20Jun%202026%20-%20EN.pdf)
- [Jadwa Saudi Labor Market Update June 2026 (citing official data)](https://www.jadwa.com/sites/default/files/2026-06/Saudi%20labor%20market%20update%202025%20-%20Jun%202026%20-%20EN.pdf)
