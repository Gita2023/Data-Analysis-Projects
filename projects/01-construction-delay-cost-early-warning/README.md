# 01 — Saudi Construction Cost Early Warning — Where Delay and Overrun Risk Really Sits

## At a glance

**9× — energy cost pressure vs the headline index (+9.9% vs +1.1% CCI, Dec 2025).** Budgeting contingency from the 1.1% headline hides where the money actually leaks.

**Headline finding:** Construction grew 4.1% in real terms in 2025 and was 8.0% of GDP, while the December 2025 Construction Cost Index rose 1.1% year on year in both residential and non-residential sectors — with energy up 9.9%, far above the headline index.

**Decision:** Track input-cost exposure by component (energy, labour, equipment) and approval/procurement lead times as early-warning triggers; do not budget contingency from the 1.1% headline index alone.

**SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql) (run `python sql/run_sql.py`) ·
**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/01-construction-delay-cost-early-warning/dashboard/) ·
**Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md)

![Headline figure](reports/figures/cci_components_dec2025.svg)

## The business problem

A contractor pricing a Saudi project today faces a calm headline cost index (+1.1%) but violent component moves underneath it (energy +9.9%, basic materials +0.2%). Which inputs deserve early-warning triggers and contingency, and which are noise — before delay and overrun are locked into the programme?

Construction activity (GDP, licences/permits), construction input-cost indices, and published delay-factor evidence. It does not measure delay or cost overrun on any individual project: no public project-level register with planned vs actual dates exists in the sources used.

## How the analysis was done

1. **Problem** — Framed as a pricing/contingency decision: which cost components need early-warning triggers, given a calm headline index.
2. **Data** — 36 published aggregates: GASTAT GDP and Construction Cost Index, municipal licence counts, and a published delay-factor review.
3. **Cleaning / validation** — Schema, source-URL and primary/secondary/press-only flag validation on every row; 'more than X' counts kept at their stated floor and labelled; 2024 vs 2025 licence definitions kept apart.
4. **EDA** — Component spread vs headline, residential vs non-residential comparison, licence composition, first-to-last changes for repeated series.
5. **Statistics** — Descriptive statistics on the 12 CCI components; Mann-Whitney residential vs non-residential; Pearson/Spearman on 5 matched components with Fisher CI; bootstrap CI for the mean component change; Wilson CI for the unacceptable-risk delay-factor share.
6. **Modelling / evaluation** — OLS of non-residential on residential component change with slope CI, p and R² — plus a sensitivity check excluding the energy outlier, which is what makes the model honest. Time-trend OLS is not estimable (CCI general n=2) and is reported as such.
7. **Dashboard** — Hero insight, KPI cards, component/licence charts, a matched-component scatter with OLS fit, method stages, statistics table, recommendations; sources and limitations last.
8. **Recommendation** — Component-weighted contingency, monthly CCI trigger review, and buffers concentrated on the published unacceptable-risk delay factors.

## Statistics

- CCI components (n=12): mean 2.7167% vs median 1.4%, SD 3.4184, IQR 0.825, CV 1.2583 — a right-skewed spread driven by energy; the +1.1% headline sits below the mean component.
- Mann-Whitney residential vs non-residential components: U=12.5, p=0.413, rank-biserial r=-0.3056 (6 vs 6) — no sector difference in overall component pressure.
- Matched components (n=5): Spearman rho=0.7 (p=0.233); Pearson r=0.9955 collapses to 0.7626 without energy — outlier leverage, stated not hidden.
- OLS slope 0.9757 (95% CI [0.8051, 1.1464], p=<0.001, R²=0.991, n=5); bootstrap mean component change 2.7167% (95% CI [1.125, 4.8333], seed 20261222).
- Growth decomposition: energy is 9.0× the headline index; component spread 9.7pp; construction implies SAR 383.12bn of GDP and grew 0.4pp slower than all activities.
- Unacceptable-risk delay factors: 7 of 140 = 5.0% (Wilson 95% CI [0.0244, 0.0996]). CCI time trend: not estimable at n=2, reported as such.

| Test | Statistic | p | Effect size | n | Interpretation |
|---|---|---|---|---|---|
| Mann-Whitney U: residential vs non-residential components | U = 12.5 | 0.413 | rank-biserial r = -0.3056 | 6 vs 6 | No evidence the two sectors face different component pressure overall — the same energy shock hits both; price the component, not the sector. |
| Spearman correlation, 5 matched components | rho = 0.7 | 0.233 | rho (effect) = 0.7 | 5 | Moderate rank agreement between sectors, not significant at n=5 — treat as directional, not proof. |
| Pearson correlation, 5 matched components (energy-driven) | r = 0.9955 | <0.001 | r (effect) = 0.9955 | 5 | Looks near-perfect only because energy (+9.9%) is an outlier in both sectors; excluding energy r falls to 0.7626 (p=0.237). Do not quote the headline r without that caveat. |
| OLS: non-residential on residential component change | slope = 0.9757 | <0.001 | R-squared = 0.991 | 5 | Slope 95% CI [0.8051, 1.1464] — again energy-leveraged; useful as a consistency check, not a forecasting model. |
| Bootstrap 95% CI, mean component change | mean % = 2.717 | — | 95% CI = 1.125 to 4.8333 | 12 | The average component rose far more than the +1.1% headline, but the interval is wide because energy dominates — component-level pricing beats any single average. |
| Wilson 95% CI, unacceptable-risk delay factors | share = 0.05 | — | 95% CI = 0.0244 to 0.0996 | 140 | About 1 in 20 published delay factors is rated unacceptable-risk — a short, named list to manage first, not a diffuse risk register. |
| OLS / Mann-Kendall time trend of CCI general | not estimable = — | — | n = 2 | 2 | Only Nov and Dec 2025 (+1.1% both) are published here; a trend test on n=2 would be fabrication, so none is reported. |

| Series | n | Mean | Median | SD | IQR | CV | Min–Max |
|---|---|---|---|---|---|---|---|
| CCI component change, all components Dec 2025 (percent yoy) | 12 | 2.717 | 1.4 | 3.418 | 0.825 | 1.258 | 0.2–9.9 |
| CCI component change, residential (percent yoy) | 6 | 2.533 | 1.25 | 3.643 | 0.625 | 1.438 | 0.2–9.9 |
| CCI component change, non-residential (percent yoy) | 6 | 2.9 | 1.6 | 3.514 | 1.1 | 1.212 | 0.3–9.9 |

Aggregates are not microdata: n is stated for every test, effect sizes and
intervals are reported alongside p-values, and nothing here is a causal claim.
Full machine-readable output: [`reports/results.json`](reports/results.json)
(`statistics` and `method_stages` keys).

## Findings

- Real construction growth 4.1% in 2025 (Q4: 4.0% year on year); construction share of current-price GDP 8.0% of SAR 4,789bn.
- CCI December 2025: +1.1% year on year general, residential and non-residential; November 2025 was also +1.1%, so the annual rate was flat between those two months.
- Component spread matters more than the headline: energy +9.9% vs basic materials +0.2% (residential) / +0.3% (non-residential) in December 2025.
- Residential labour +1.7% and equipment rental +1.3%; non-residential labour +1.5%, equipment +1.3%, wood/carpentry +2.7%.
- Licensing volume is large: more than 574,000 municipal licences in 2025 including 78,000 building permits and about 199,000 excavation licences; average municipal licence issuance about 24 hours.
- Published review evidence: 16 studies, 140 delay factors, 7 rated unacceptable-risk — centred on material delivery, approvals/decisions, subcontractors, price escalation and equipment/material shortages (secondary evidence, not an official rate).

## Recommendation & impact

- **Price contingency by component, not by headline.** Weight contingency by your bill of quantities: energy-exposed and labour-exposed packages carry the Dec 2025 pressure (+9.9% / +1.7%); basic-materials packages do not (+0.2%).
- **Set trigger thresholds.** Re-price or lock supply when a tracked component moves beyond the spread seen here (component IQR and range are in the statistics table); review monthly with each CCI release.
- **Attack the unacceptable-risk delay factors first.** Material delivery, approvals/decisions and subcontractor capacity are the published high-risk factors — put lead-time buffers and decision deadlines there, not evenly across the programme.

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

Fully real published data, no simulated layer. 36 rows in
[`data/published_aggregates.csv`](data/published_aggregates.csv)
(33 primary, 3 secondary,
0 press-only). Every row carries one source URL, a
primary/secondary flag and a press-only flag.

- No public project-level planned-vs-actual schedule or cost data: no national delay rate or overrun rate is estimated here.
- Licence definitions differ between the 2024 and 2025 ministry releases, so licence counts are not treated as one continuous series.
- CCI measures input prices (51 items, 13 regions, base 2023), not project cost outcomes; component weights differ by project.
- Delay-factor counts come from a published review of 16 studies (secondary), not an official census of projects.
- Counts published as 'more than X' are stored at the stated floor (e.g. 574000) and labelled as such in the metric/segment names.

Correlation is reported only for the 5 matched residential/non-residential CCI components, with the energy-outlier sensitivity stated; no time-series correlation is claimed (CCI general n=2). No single forecast headline is quoted; public aggregates here describe published periods only, and every statistic states its n.

- [primary] GASTAT Construction Cost Index December 2025 — https://www.stats.gov.sa/documents/20117/2435267/CCI+Dec+2025-AR.pdf/a1732a0b-0256-3cc1-55d3-48224296497a?t=1769057879115
- [primary] GASTAT GDP Q4 and full-year 2025 bulletin — https://stats.gov.sa/documents/20117/2435267/GDP_Q4_2024_AR.pdf_fixed_12322956/0991fabd-97e6-449d-7293-027068aeba80?version=1.0&t=1773037126161&download=true
- [primary] Ministry of Municipalities and Housing, municipal licences 2025 — https://momah.gov.sa/ar/node/16393
- [primary] Ministry of Municipalities and Housing, municipal sector achievements 2024 — http://momah.gov.sa:443/ar/node/14880
- [secondary] Published review of Saudi construction-delay studies (2024), via OUCI record — https://ouci.dntb.gov.ua/en/works/42r0j884/
