# 10 — Hajj & Umrah Peak Capacity: Published Counts vs the 2030 Target

## At a glance

**Headline finding:** Hajj is a fixed-date peak of about 1.7–1.8M pilgrims (1,673,230 in 2025, −8.7% vs 2024; 90.0% external, 95.3% of those by air), while Umrah from abroad reached 16.92M in 2024 against a Vision 2030 target of 30M — closing that gap by 2030 requires about 10.0%/yr compound growth (derived arithmetic, not a forecast).

**Data:** Fully real published data, no simulated layer. `data/published_aggregates.csv`: 13 rows (6 primary GASTAT/SPA, 7 secondary/press-only), each with one source URL plus `source_type` and `press_only` flags. There is no hourly operations layer: no published hourly arrival, queue or wait-time series was sourced, so none is invented.

**Decision:** Plan Hajj as a short, externally-dominated peak (air arrival capacity is the binding published fact) and Umrah as a year-round growth programme judged against the required ~10%/yr path to the target — do not merge the two into one capacity number.

![Hajj pilgrims](reports/figures/hajj_pilgrims.svg)

## Findings (published data)

- Hajj totals: 1,845,045 (2023), 1,833,164 (2024), 1,673,230 (2025, GASTAT primary), 1,707,301 (2026, secondary-flagged).
- Umrah from abroad: 13.56M (2023) → 16.92M (2024); published 2024 total including domestic 35.80M, implying a domestic residual of 18.88M (derived: published total minus published abroad).
- Haramain published capacity (SPA): 35 trains × 417 seats; 2.21M seats offered 1–20 Dhu Al-Qidah 2026, equal to 1.29 seats per 2026 Hajj pilgrim (derived; not all pilgrims use the train).

![Umrah vs target](reports/figures/umrah_vs_target.svg)
![Umrah mix 2024](reports/figures/umrah_mix_2024.svg)
![Haramain capacity](reports/figures/haramain_capacity.svg)

## Limitations

- Only 13 published aggregate rows; Hajj 2023/2024, Umrah and 2026 Hajj rows are secondary/press-only transcriptions (flagged per row). GASTAT 2025 and SPA rows are primary.
- No peak-hour, queue or waiting-time estimate is possible from published aggregates; any such number would be invented.
- Derived figures (domestic residual, required CAGR, seats per pilgrim) are arithmetic on published values, labelled derived wherever used.
- The 30M figure is a policy target, not a forecast; no single forecast headline is quoted.

## Skills demonstrated
Published-aggregate analysis with per-row sourcing flags; target-gap/CAGR arithmetic labelled as derived; capacity-ratio checks; SQL KPI queries; standalone offline dashboard; Arabic summary.

## Source list
- GASTAT Hajj Statistics Publication 2025 (primary) — https://www.stats.gov.sa/documents/d/guest/hajj-report-1446h-en
- Saudi Press Agency, Haramain capacity (primary) — https://www.spa.gov.sa/en/N2584378
- GASTAT Hajj totals via secondary summary (secondary, press-only) — https://en.annahar.com/en/313049/hajj-from-a-thousand-to-18-million-how-did-saudi-arabia-regain-the-largest-human-gathering
- Pilgrim Experience Program / GASTAT Umrah figures via Qoyod report (secondary, press-only) — https://www.qoyod.com/wp-content/uploads/2026/06/serving-pilgrims-vision-2030-qoyod-en.pdf
- GASTAT 2026 Hajj total via secondary reporting (secondary, press-only) — https://wadanago.com/blog/hajj-2026-1447-in-numbers-pilgrim-statistics

## Run it
```bash
python data/generate_data.py   # validates only: schema, sourcing flags, no simulated files
python notebooks/analysis.py   # honest stats -> reports/results.json, reports/figures/*.svg, dashboard/index.html
python sql/run_sql.py          # SQL KPI queries against the published CSV(s)
# live dashboard: https://gita2023.github.io/Data-Analysis-Projects/projects/10-hajj-umrah-peak-capacity-planning/dashboard/
# or open dashboard/index.html locally (standalone, works offline)
```
**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **Data:** [data/README.md](data/README.md)
