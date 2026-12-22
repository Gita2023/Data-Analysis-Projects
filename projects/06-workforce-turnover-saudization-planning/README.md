# Project 6 — Saudi Private-Sector Workforce Composition & Saudization — Published Aggregates

## At a glance

**Headline finding:** Register-based (GOSI) private-sector employment reached 12,256,541 in Q2 2025, of which Saudis were 2,461,907 — a derived Saudi share of about 20.1% — even as HRSD reported 2.5 million Saudis in the private sector during 2025; headcount growth and share are different questions because non-Saudi employment grew too.

**The problem:** A Saudi employer reads "2.5 million Saudis in the private sector" and assumes Saudization is getting easier. But the denominator is growing faster: non-Saudi registered employment added about 1.28 million in five quarters. Hiring plans built on headcount headlines miss the share arithmetic that Nitaqat-style ratios actually judge.

**The decision:** Plan Saudization on composition arithmetic, not headcount headlines: track Saudi and non-Saudi denominators together, by sex and occupation where published, and verify the firm's own ratio from its GOSI/Nitaqat records — public aggregates set context, not compliance.

| KPI | Value | Note |
|---|---|---|
| Registered private-sector workers, Q2 2025 | **12.26m** | Up from 10.83m in Q1 2024 |
| Derived Saudi share, Q2 2025 | **20.1%** | Down from 21.4% in Q1 2024 despite Saudi growth |
| Of net job growth was Saudi | **9.8%** | +139k Saudi vs +1,284k non-Saudi over 5 quarters |
| Female share: Saudi vs non-Saudi workers | **41.4% vs 4.6%** | Q2 2025 — two very different labour pools |

**Live dashboard:** [https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/](https://gita2023.github.io/Data-Analysis-Projects/projects/06-workforce-turnover-saudization-planning/dashboard/) · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql)

![Saudi Private-Sector Workforce Composition & Saudization — Published Aggregates — headline figure](reports/figures/figure_1_private_sector_employed_register_based.svg)

## What the analysis found

- Saudi registered employment grew about +30,343 per quarter (OLS, 95% CI +20,873 to +39,812, p=0.001, R²=0.95, n=6) — real, steady growth, annualising to roughly +4.8% CAGR over the five quarters.
- Non-Saudi employment grew about nine times faster in absolute terms: +274,889 per quarter (p<0.001, R²=0.97), roughly +11.9% annualised — so the Saudi share fell about -0.28 pp per quarter (95% CI -0.42 to -0.14, p=0.005).
- Mann-Kendall confirms the share decline is monotone in rank terms (tau=-0.87, p=0.024; Spearman rho=-0.94), with only the last quarter ticking up (19.9% to 20.1%).
- Saudi and non-Saudi headcounts correlate strongly (Pearson r=0.96, Fisher 95% CI 0.66 to 1.00, n=6) — but both simply trend up together; the share, not the correlation, is the decision variable.
- Quarterly increments differ starkly by nationality (Mann-Whitney on 5 increments each: U=3, exact p=0.056, rank-biserial -0.76): the typical non-Saudi quarterly gain dwarfs the Saudi gain.
- Composition by sex is a different labour market: 41.4% of Saudi registered workers are female vs 4.6% of non-Saudi (chi-square Cramer's V=0.45, a large association) — Saudization hiring draws on a far more gender-balanced pool.
- Bootstrap 95% CI for the mean Saudi share across the six quarters is roughly 20.1% to 21.0% (seed 42) — a level summary; the trend (-0.28 pp/quarter) is what planning must beat.

## How the analysis was done

1. **Problem** — Headcount growth vs share: which one judges a Saudization plan? Framed the analysis around composition arithmetic — numerator, denominator and share together.
2. **Data** — 41 published aggregates: GASTAT register-based (GOSI) private-sector employment by nationality and sex, Saudi employment by occupation, HRSD programme aggregates.
3. **Cleaning** — Kept universes separate (private-sector register vs all-employment occupation total), derived the Saudi share only where numerator and denominator are published for the same quarter, labelled it derived.
4. **EDA** — Six-quarter paths by nationality, share trajectory 21.4% to 20.1%, quarterly increments and sex/occupation composition inspected before testing.
5. **Statistics** — Descriptive spread, OLS trends with 95% CI for Saudi/non-Saudi/share, Mann-Kendall + Spearman rank trends, Pearson/Spearman correlation with Fisher CI, Mann-Whitney on increments, chi-square with Cramer's V for nationality×sex, bootstrap CI (seed 42), CAGR and growth-contribution decomposition.
6. **Modelling / evaluation** — Trend models checked by R² and slope CIs; correlation flagged as two trending series, not evidence of a mechanism; no turnover or causal Saudization effect claimed.
7. **Dashboard** — Hero finding, KPI cards, nationality/sex/occupation charts plus a Saudi-vs-non-Saudi scatter, plain-language statistics table.
8. **Recommendation** — Share-based targets with denominator forecasts, firm-level ratio tracking, occupation- and sex-aware hiring design.

## Statistics, in plain language

n is stated for every test. Observations are published quarterly register aggregates, not employee-level microdata; no turnover or causal Saudization effect is claimed. The Saudi share is derived from published numerator and denominator. Full machine-readable statistics (descriptive, OLS trends,
rank trends, correlation, group comparison, bootstrap, decomposition) are in
[`reports/results.json`](reports/results.json) under `statistics`, with the
stage list under `method_stages`.

| Test | Statistic | p-value | Effect size | Plain interpretation |
|---|---|---|---|---|
| OLS trend — Saudi employment (n=6 quarters) | slope +30,343 persons/quarter, 95% CI [20,873, 39,812], R²=0.95 | <0.001 | R²=0.95 | Steady Saudi headcount growth — the numerator is genuinely rising. |
| OLS trend — non-Saudi employment (n=6) | slope +274,889 persons/quarter, 95% CI [211,724, 338,055], R²=0.97 | <0.001 | R²=0.97 | The denominator grows about nine times faster in absolute terms — this is why the share falls. |
| OLS trend — derived Saudi share (n=6) | slope -0.28 pp/quarter, 95% CI [-0.42, -0.14], R²=0.88 | 0.005 | R²=0.88 | Share erosion of roughly a quarter-point per quarter is the planning problem, not headcount. |
| Mann-Kendall + Spearman — Saudi share (n=6) | tau=-0.87, rho=-0.94 | MK 0.024; Spearman 0.017 | tau=-0.87 | Rank tests agree: the share decline is near-monotone, with one uptick in the last quarter. |
| Pearson + Spearman — Saudi vs non-Saudi headcount (n=6) | r=0.96, Fisher 95% CI [0.66, 1.00]; rho=0.94 | 0.003 | r=0.96 (large) | Both series trend up together; correlation here is not a mechanism — judge the share instead. |
| Mann-Whitney — quarterly increments by nationality (n=5 vs 5) | U=3, median increments 38,627 vs 310,483 persons | 0.056 | rank-biserial -0.76 (large) | The typical non-Saudi quarterly gain dwarfs the Saudi gain; small n keeps p just above 0.05 despite the huge effect. |
| Chi-square — nationality x sex, Q2 2025 (register counts) | chi2=2,523,729, df=1; female share 41.4% Saudi vs 4.6% non-Saudi | <0.001 | Cramer's V=0.45 (large) | Two different labour pools: Saudi hiring is gender-balanced, non-Saudi employment is overwhelmingly male. |
| Bootstrap 95% CI — mean Saudi share (seed 42) | mean 20.54%, CI [20.15, 20.97] | — | mean 20.54% | Level summary across six quarters; the negative trend is the number planning must beat. |

### Descriptive statistics

| Series | n | Mean | Median | SD | IQR | CV | Range | Unit |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Saudi registered employment | 6 | 2,382,273.33 | 2,384,121.50 | 58,182.61 | 87,667.25 | 0.02 | 2,317,794.00 to 2,461,907.00 | persons |
| Non-Saudi registered employment | 6 | 9,231,278.50 | 9,246,915.50 | 521,268.39 | 800,529.75 | 0.06 | 8,510,832.00 to 9,794,634.00 | persons |
| Derived Saudi share of private sector | 6 | 20.54 | 20.50 | 0.56 | 0.62 | 0.03 | 19.88 to 21.44 | percent |

## Recommendations

1. Set Saudization targets as a share with an explicit denominator forecast: at recent trends, standing still on share requires Saudi hiring to grow roughly with total headcount (~+10% annualised), not at the recent +4.8%.
2. Track the firm's own GOSI/Nitaqat ratio monthly by sex and occupation; public aggregates cannot certify compliance or a Nitaqat band.
3. Use the occupation mix (professionals are the largest Saudi group, about 985k) to target roles where Saudi supply is demonstrably deep, and treat scarce occupations as longer-lead hiring.
4. Design Saudi hiring channels for a gender-balanced pool (41.4% female) — different sourcing, facilities and retention levers than the expatriate workforce.
5. Re-run each quarter when register-based statistics update; if the share slope stays negative, escalate hiring pace before the ratio, not the headcount, becomes the constraint.

## How to run

```bash
python data/generate_data.py   # validates the committed CSV only; generates nothing
python notebooks/analysis.py   # reports/results.json + reports/figures/*.svg + dashboard/index.html
python sql/run_sql.py          # KPI queries on the published CSV
```

## Work with ORMITA

Need this analysis on your own numbers? ORMITA Analytics Solutions builds decision dashboards like this one — problem first, statistics you can defend, recommendations you can act on: [ormita.netlify.app](https://ormita.netlify.app)

## Sources & limitations

Fully real data: published Saudi public aggregates only; no simulated layer.
41 sourced rows (5 primary, 36 secondary, 5 press-only), one source URL per row in [`data/published_aggregates.csv`](data/published_aggregates.csv), retrieved 2026-12-22. Press-only rows must be verified against the primary release before operational use.

- Register-based counts cover GOSI-registered private-sector workers; they exclude military/security, unregistered self-employment and domestic workers per GASTAT notes.
- Occupation rows use the all-employment universe (total 3,004,118 in Q3 2025), not private sector only — do not divide them by private-sector totals.
- GLMM tabulations are secondary reproductions of GASTAT register statistics; verify against the primary GASTAT bulletin before operational use.
- Profession growth figures (accounting, engineering) are press-reported ministerial statements with an approximate base year.
- No turnover, early-exit or causal Saudization effect can be inferred from these aggregates.

- [GASTAT Register-based Labour Market Statistics (GOSI records), tabulated by GLMM](https://gulfmigration.grc.net/saudi-arabia-population-employed-in-the-private-sector-by-nationality-saudi-non-saudi-and-sex-q1-2021-q1-2025/?print=print)
- [GASTAT Register-based Labour Market Statistics (GOSI records), tabulated by GLMM](https://gulfmigration.grc.net/saudi-arabia-population-employed-in-the-private-sector-by-nationality-saudi-non-saudi-q2-2018-q2-2025/?print=print)
- [GASTAT Register-based Labour Market Statistics, tabulated by GLMM (all-employment universe, not private sector only)](https://gulfmigration.grc.net/saudi-arabia-saudi-employed-population-by-occupation-category-q1-2021-q3-2025/?print=print)
- [HRSD Minister statement at 2026 Budget Forum, as reported in press](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD Minister statement, as reported in press](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD Minister statement, as reported in press (four years before Dec 2025)](https://www.argaam.com/en/article/articledetail/id/1863413)
- [HRSD key achievements for 2025 (ministry news release)](https://www.hrsd.gov.sa/en/media-center/news/%D8%A3%D8%A8%D8%B1%D8%B2-%D8%AC%D9%87%D9%88%D8%AF%D8%A7%D9%84%D9%88%D8%B2%D8%A7%D8%B1%D8%A9-%D8%B9%D8%A7%D9%85-2025)
- [Jadwa Saudi Labor Market Update June 2026](https://www.jadwa.com/sites/default/files/2026-06/Saudi%20labor%20market%20update%202025%20-%20Jun%202026%20-%20EN.pdf)
- [Jadwa Saudi Labor Market Update June 2026 (citing official data)](https://www.jadwa.com/sites/default/files/2026-06/Saudi%20labor%20market%20update%202025%20-%20Jun%202026%20-%20EN.pdf)
