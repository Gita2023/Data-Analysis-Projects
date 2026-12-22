# 10 — Hajj & Umrah Peak Capacity: Two Peaks, Two Different Capacity Problems

## At a glance

## The problem and the decision

Hajj is a fixed-date peak of about 1.7–1.8M pilgrims (1,673,230 in 2025, −8.7% vs 2024; 90.0% external, 95.3% of those by air), while Umrah from abroad reached 16.92M in 2024 against a Vision 2030 target of 30M — closing that gap by 2030 requires about 10.0%/yr compound growth (derived arithmetic, not a forecast). **Decision:** plan Hajj as a short, externally-dominated peak where air-arrival capacity binds first, and Umrah as a year-round growth programme judged against the required ~10%/yr path — do not merge the two into one capacity number.

**Dashboard:** [dashboard/index.html](dashboard/index.html) · live: https://gita2023.github.io/Data-Analysis-Projects/projects/10-hajj-umrah-peak-capacity-planning/dashboard/

## Findings

- Hajj totals: 1,845,045 (2023), 1,833,164 (2024), 1,673,230 (2025, GASTAT primary), 1,707,301 (2026, secondary-flagged).
- Umrah from abroad: 13.56M (2023) → 16.92M (2024), +24.8% in one observed year; published 2024 total including domestic 35.80M, implying a domestic residual of 18.88M (derived) — Umrah is majority-domestic, Hajj is ~90% external.
- Haramain published capacity (SPA): 35 trains × 417 seats; 2.21M seats offered 1–20 Dhu Al-Qidah 2026, equal to 1.29 seats per 2026 Hajj pilgrim (derived; not all pilgrims use the train).
- The 2024 gap to the 30M target is 13.08M, i.e. 77.3% of the whole 2024 from-abroad volume.

![Hajj pilgrims](reports/figures/hajj_pilgrims.svg)
![Umrah required path](reports/figures/umrah_required_path.svg)
![External share contrast](reports/figures/external_share_contrast.svg)
![Umrah vs target](reports/figures/umrah_vs_target.svg)
![Umrah mix 2024](reports/figures/umrah_mix_2024.svg)
![Haramain capacity](reports/figures/haramain_capacity.svg)

## How the analysis was done

1. **Frame the decision** — a fixed-date Hajj peak and a year-round Umrah programme are different capacity problems.
2. **Collect published aggregates only** — 13 rows, one source URL plus `source_type`/`press_only` flags per row. Fully real published data, no simulated layer; no hourly operations layer is invented.
3. **Reconcile and derive transparently** — domestic residuals, shares, seats-per-pilgrim and required CAGR are arithmetic on published values, labelled derived.
4. **Describe** — levels, year-on-year changes, composition shares with Wilson intervals.
5. **Test what the tiny sample allows** — OLS/Spearman/Mann-Kendall on 4 Hajj points, chi-square composition effect, bootstrap (seed 42); n=2 Umrah trend/correlation declared not estimable.
6. **Decompose the target gap** — required compound path by year vs the single observed growth year.
7. **Decide with limits stated** — sources and limitations close this document.

## Statistics, in plain language

Full block in `reports/results.json` under `statistics` (stages under `method_stages`).

- **Hajj descriptive (n=4):** median 1,770,233, range 1,673,230–1,845,045, CV 4.9%. Bootstrap 95% CI for the median spans the whole range [1,673,230, 1,845,045] — resampling 4 totals shows fragility, not precision.
- **Hajj trend:** OLS slope −57,317/yr, 95% CI [−165,979, +51,346], p=0.151, R²=0.72; Spearman rho=−0.80 (p=0.200), Mann-Kendall tau=−0.67 (p=0.308). Four points cannot establish a trend; the interval includes growth and decline.
- **Umrah trend/correlation:** n=2, so OLS CI/p/R², Spearman and Fisher CI are not estimable and are declared as such. The one observed change is +24.8% (2023→2024).
- **Composition (Wilson 95% CI):** Hajj 2025 external 90.0% [90.0–90.1], air share of external 95.3%, Umrah 2024 from abroad 47.3% of total. Intervals are razor-thin because counts are huge; they do not capture transcription error.
- **Group test (chi-square composition, Hajj 2025 vs Umrah 2024):** Cramer's V=0.18, external-share gap 42.8 pp, odds ratio 10.1. The p-value is not sampling inference on population counts — the effect size is the result. Mann-Whitney between Hajj and Umrah totals is not run: unlike quantities.
- **CAGR/decomposition:** required 10.02%/yr 2024–2030 (derived path: 2025 ≈18.61M, 2027 ≈22.53M, 2030 30.00M); Hajj CAGR 2023–2026 −2.6%/yr descriptive only.

## Recommendations

1. Treat air-arrival and airport-to-Makkah transfer capacity as the Hajj peak constraint to verify first with operators.
2. Judge Umrah progress annually against the ~10%/yr required path, not the 2030 target alone.
3. Obtain measured arrival profiles before any hourly/queue planning.
4. Re-verify the secondary-flagged 2026 Hajj total against the GASTAT primary release.

**Want this analysis for your operation?** ORMITA Analytics Solutions — https://ormita.netlify.app

## Skills demonstrated

Published-aggregate analysis with per-row sourcing; target-gap/CAGR arithmetic labelled derived; honest tiny-sample statistics (including declaring tests not estimable); capacity-ratio checks; SQL KPI queries; standalone offline dashboard; Arabic summary.

## Run it

```bash
python data/generate_data.py   # validates only: schema, sourcing flags, no simulated files
python notebooks/analysis.py   # statistics -> reports/results.json, figures, dashboard/index.html
python sql/run_sql.py          # SQL KPI queries against the published CSV
```

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **Data:** [data/README.md](data/README.md)

## Sources & limitations

**Data:** fully real published data, no simulated layer. `data/published_aggregates.csv`: 13 rows (6 primary GASTAT/SPA, 7 secondary/press-only), each with one source URL plus `source_type` and `press_only` flags.

- GASTAT Hajj Statistics Publication 2025 (primary) — https://www.stats.gov.sa/documents/d/guest/hajj-report-1446h-en
- Saudi Press Agency, Haramain capacity (primary) — https://www.spa.gov.sa/en/N2584378
- GASTAT Hajj totals via secondary summary (secondary, press-only) — https://en.annahar.com/en/313049/hajj-from-a-thousand-to-18-million-how-did-saudi-arabia-regain-the-largest-human-gathering
- Pilgrim Experience Program / GASTAT Umrah figures via Qoyod report (secondary, press-only) — https://www.qoyod.com/wp-content/uploads/2026/06/serving-pilgrims-vision-2030-qoyod-en.pdf
- GASTAT 2026 Hajj total via secondary reporting (secondary, press-only) — https://wadanago.com/blog/hajj-2026-1447-in-numbers-pilgrim-statistics

**Limitations:** only 13 published aggregate rows; Hajj 2023/2024, Umrah and 2026 Hajj rows are secondary/press-only transcriptions (flagged per row). No peak-hour, queue or waiting-time estimate is possible from published aggregates. Derived figures (domestic residual, required CAGR/path, seats per pilgrim) are arithmetic on published values, labelled derived. The 30M figure is a policy target, not a forecast; no single forecast headline is quoted and no causal claim is made.
