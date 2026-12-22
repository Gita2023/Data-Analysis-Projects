# 09 — Saudi Ports Throughput Monitor: Gateway Strength, Transshipment Risk

## At a glance

## The problem and the decision

Headline TEU recovered to 8.32M in 2025 (+10.6% YoY) but stayed below the 2023 peak of 8.44M — and the mix underneath changed: gateway cargo (imports+exports) grew +22.7% from 2023 to 2025 while transshipment fell −40.5%, taking its share from 38.3% to 23.2%. **Decision:** plan capacity and staffing on durable gateway growth and the published monthly swing, and stress-test transshipment both ways instead of extrapolating headline TEU. No single forecast is quoted: four annual points across a structural break cannot support one.

**Dashboard:** [dashboard/index.html](dashboard/index.html) · live: https://gita2023.github.io/Data-Analysis-Projects/projects/09-saudi-ports-throughput-monitor/dashboard/

## Findings

| Year | Total TEU | Gateway (imp+exp) | Transshipment | Trans. share |
|---|---:|---:|---:|---:|
| 2022 | 7,534,307 | 4,563,074 | 2,971,233 | 39.4% |
| 2023 | 8,443,746 | 5,206,256 | 3,237,490 | 38.3% |
| 2024 | 7,521,306 | 5,797,122 | 1,724,184 | 22.9% |
| 2025 | 8,317,235 | 6,389,887 | 1,927,348 | 23.2% |

- Monthly transshipment share stayed in a 19.8–27.2% band across the 16 published months with a split (median 23.7%); no return to the 2022–23 level is visible.
- 2025 monthly totals swung 1.45× from trough (Feb, 552,484) to peak (Dec, 800,089): capacity planned on the annual average misses both ends.
- Annual components sum exactly to published totals in all four years; 2025 monthly totals sum to 8,306,639 vs the annual 8,317,235 (−0.13%, release revisions).
- Kingdom-wide totals including non-Mawani ports were published for 2022 (10,439,620 TEU) and 2023 (11,380,302 TEU) only; later years are not estimated.

![Annual TEU mix](reports/figures/annual_teu_mix.svg)
![Decomposition 2023-2025](reports/figures/change_decomposition_2023_2025.svg)
![Monthly TEU with trend](reports/figures/monthly_teu_trend_fit.svg)
![Transshipment share](reports/figures/transshipment_share.svg)
![Monthly TEU](reports/figures/monthly_teu.svg)
![Monthly transshipment share](reports/figures/monthly_transshipment_share.svg)

## How the analysis was done

1. **Frame the decision** — capacity needs the gateway/transshipment mix, not headline TEU alone.
2. **Collect published aggregates only** — 86 Mawani rows, one source URL plus `source_type`/`press_only` flags per row; no simulated port layer (Mawani publishes no audited per-port TEU). Fully real published data, no simulated layer.
3. **Reconcile before analysing** — component sums vs totals, monthly vs annual, printed inconsistencies flagged, never silently fixed.
4. **Describe** — levels, shares, monthly swing, median/IQR/CV.
5. **Test** — OLS trend (95% CI, p, R²), Spearman, Mann-Kendall, Pearson/Spearman correlation with Fisher CI, Mann-Whitney, bootstrap (seed 42).
6. **Decompose** — 2023→2025 change split by component; CAGR by component.
7. **Decide with limits stated** — sources and limitations close this document.

## Statistics, in plain language

Full block in `reports/results.json` under `statistics` (stages under `method_stages`).

- **Monthly totals (n=17 published months):** median 700,864 TEU, IQR 649,286–722,502, CV 10.5%. Bootstrap 95% CI for the median: [649,286, 722,502] — even the "typical month" is uncertain.
- **Monthly trend (OLS, x = calendar months):** +6,552 TEU/month, 95% CI [2,047, 11,056], p=0.007, R²=0.39. Spearman rho=0.41 (p=0.105) and Mann-Kendall tau=0.28 (p=0.127) are weaker: upward drift is suggestive, not firmly established, and is not a forecast.
- **Transshipment share trend:** slope +0.047 pp/month (p=0.557), Mann-Kendall tau=0.18 (p=0.344) — no detectable trend; the share reset by 2024 and stayed in the low-20s%.
- **Correlation, monthly total vs transshipment TEU (n=16):** Pearson r=0.75 (Fisher 95% CI [0.41, 0.91]), Spearman rho=0.65. Bigger months carry more transshipment TEU while its share is flat — association only, partly mechanical (part vs whole).
- **Group test, monthly share pre-2025 vs 2025+:** Mann-Whitney U=21, p=0.900, rank-biserial r=0.08 — with only 3 pre-2025 published months this cannot confirm a further shift.
- **Decomposition 2023→2025:** gateway +1,183,631 TEU, transshipment −1,310,142 TEU, net −126,511 TEU. CAGR 2022–25: gateway +11.9%/yr, transshipment −13.4%/yr. Chi-square is deliberately not run on TEU population counts (pseudo-replication).

## Recommendations

1. Base fixed capacity on gateway volumes; treat transshipment as variable upside/downside — do not capitalise a return to a ~38% share without carrier commitments.
2. Staff/equip for the published monthly swing (1.45× in 2025), not the annual average.
3. Track each new Mawani monthly release against the low-20s% share band and median monthly total before revising plans.
4. Obtain operator per-port data before berth-level decisions.

**Want this analysis for your operation?** ORMITA Analytics Solutions — https://ormita.netlify.app

## Skills demonstrated

Published-data transcription with per-row provenance; reconciliation checks; descriptive/trend/correlation/group/bootstrap statistics with small-sample honesty; decomposition and CAGR; SQL KPI queries; standalone offline dashboard; Arabic summary.

## Run it

```bash
python data/generate_data.py   # validates only: schema, sourcing flags, no simulated files
python notebooks/analysis.py   # statistics -> reports/results.json, figures, dashboard/index.html
python sql/run_sql.py          # SQL KPI queries against the published CSV
```

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **Data:** [data/README.md](data/README.md)

## Sources & limitations

**Data:** fully real published data, no simulated layer. `data/published_aggregates.csv`: 86 rows (12 primary SPA, 74 secondary/press-only transcriptions of Mawani releases), annual 2022–2025 and published months 2024-02–2026-02. Every row carries one source URL plus `source_type` and `press_only` flags.

- Mawani 2023 annual release via Hellenic Shipping News (secondary) — https://www.hellenicshippingnews.com/saudi-ports-authority-mawani-announced-a-12-07-increase-in-container-handling-across-the-ports-under-its-management-in-2023/
- Mawani 2024 annual release via Saudi Press Agency (primary) — https://www.spa.gov.sa/en/N2243447
- Mawani 2025 annual release via Container News (secondary) — https://container-news.com/mawani-reports-10-58-growth-in-container-throughput-in-2025/
- Mawani Jan 2026 monthly release via Saudi Press Agency (primary) — https://www.spa.gov.sa/en/N2510877
- Mawani monthly releases compiled by Riyadh Cargo data desk (secondary) — https://riyadhcargo.com/saudi-cargo-data

**Limitations:** 74 of 86 rows are secondary/press-only transcriptions (flagged per row); re-verify against Mawani primary releases before operational use. No per-port throughput is published, so none is estimated. Two monthly splits as printed do not reconcile (Feb 2024 components exceed the total by 40,000 TEU; Oct 2025 exports leave a 128,515 TEU residual) — kept as published and flagged. The 2024 SPA-printed total (7,521,085) differs by 221 TEU from the component sum. Cargo-tonnage scope differs between releases; tonnage is tabulated, not trended. Association only: no causal claim about why transshipment fell, and no forecast headline.
