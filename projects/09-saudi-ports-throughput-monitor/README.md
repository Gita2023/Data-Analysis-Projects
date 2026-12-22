# 09 — Saudi Ports Throughput Monitor: Gateway Strength, Transshipment Risk

## At a glance

**Headline finding:** Published Mawani throughput recovered to 8.32M TEU in 2025 (+10.6% YoY) but stayed below the 2023 peak of 8.44M; the recovery is gateway-led — imports+exports grew +22.7% from 2023 to 2025 while transshipment fell −40.5%, taking its share from 38.3% to 23.2%.

**Data:** Fully real published data, no simulated layer. `data/published_aggregates.csv`: 86 rows (12 primary SPA, 74 secondary/press-only transcriptions of Mawani releases), annual 2022–2025 and published months 2024-02–2026-01. Every row carries one source URL plus `source_type` and `press_only` flags. Mawani publishes national totals, not audited per-port TEU, so there is deliberately no port split.

**Decision:** Plan capacity and staffing on durable gateway growth and the published monthly swing (2025 Dec/Feb peak-to-trough 1.45×), and stress-test transshipment both ways instead of extrapolating headline TEU. No single forecast is quoted: four annual points across a structural break cannot support one.

![Annual TEU mix](reports/figures/annual_teu_mix.svg)

## Findings (published data)

| Year | Total TEU | Gateway (imp+exp) | Transshipment | Trans. share |
|---|---:|---:|---:|---:|
| 2022 | 7,534,307 | 4,563,074 | 2,971,233 | 39.4% |
| 2023 | 8,443,746 | 5,206,256 | 3,237,490 | 38.3% |
| 2024 | 7,521,306 | 5,797,122 | 1,724,184 | 22.9% |
| 2025 | 8,317,235 | 6,389,887 | 1,927,348 | 23.2% |

- Annual components sum exactly to published totals in all four years (checked in `analysis.py`).
- 2025 monthly totals sum to 8,306,639 vs the annual 8,317,235 (−0.13%, release revisions).
- Monthly transshipment share stayed in a 19.8–27.2% band across published months; no return to the 2022–23 level is visible in published data.
- Kingdom-wide totals including non-Mawani ports were published for 2022 (10,439,620 TEU) and 2023 (11,380,302 TEU) only; later years are not estimated.

![Transshipment share](reports/figures/transshipment_share.svg)
![Monthly TEU](reports/figures/monthly_teu.svg)
![Monthly transshipment share](reports/figures/monthly_transshipment_share.svg)

## Limitations

- 74 of 86 rows are secondary/press-only transcriptions of Mawani releases (flagged per row); only SPA-sourced rows are primary. Re-verify against Mawani primary releases before operational use.
- No per-port throughput: Mawani does not publish an audited annual TEU series per port, and third-party compilations disagree — none is used here.
- Two monthly splits as printed do not reconcile (Feb 2024 components exceed the total by 40,000 TEU; Oct 2025 exports leave a 128,515 TEU residual) — kept as published and flagged in the source text, not silently fixed.
- The 2024 SPA-printed total (7,521,085) differs by 221 TEU from the component sum and later releases (7,521,306).
- Cargo-tonnage scope differs between the 2024 and 2025 releases; tonnage is tabulated in the CSV, not trended.
- No causal claim about why transshipment fell; the mix shift is reported as published co-movement.

## Skills demonstrated
Published-data transcription with per-row source URLs and primary/secondary + press-only flags; reconciliation checks (component sums, monthly vs annual); mix/share analysis; SQL KPI queries; standalone offline dashboard; Arabic summary; validator-only data script with no simulated layer.

## Source list
- Mawani 2023 annual release via Hellenic Shipping News (secondary) — https://www.hellenicshippingnews.com/saudi-ports-authority-mawani-announced-a-12-07-increase-in-container-handling-across-the-ports-under-its-management-in-2023/
- Mawani 2024 annual release via Saudi Press Agency (primary) — https://www.spa.gov.sa/en/N2243447
- Mawani 2025 annual release via Container News (secondary) — https://container-news.com/mawani-reports-10-58-growth-in-container-throughput-in-2025/
- Mawani Jan 2026 monthly release via Saudi Press Agency (primary) — https://www.spa.gov.sa/en/N2510877
- Mawani monthly releases compiled by Riyadh Cargo data desk (secondary) — https://riyadhcargo.com/saudi-cargo-data

## Run it
```bash
python data/generate_data.py   # validates only: schema, sourcing flags, no simulated files
python notebooks/analysis.py   # honest stats -> reports/results.json, reports/figures/*.svg, dashboard/index.html
python sql/run_sql.py          # SQL KPI queries against the published CSV(s)
# live dashboard: https://gita2023.github.io/Data-Analysis-Projects/projects/09-saudi-ports-throughput-monitor/dashboard/
# or open dashboard/index.html locally (standalone, works offline)
```
**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **Data:** [data/README.md](data/README.md)
