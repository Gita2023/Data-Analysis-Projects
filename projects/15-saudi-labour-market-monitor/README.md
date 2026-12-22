# 15 — Saudi Labour Market Monitor: Unemployment Down, Participation Down Too

## At a glance

## Problem and decision

**Problem.** Headline Saudi unemployment blends Saudi nationals, non-Saudi residents and the total population — and the unemployment rate alone can improve while fewer Saudis are working. This monitor keeps unemployment, participation and the employment ratio on the same page.

**Headline finding.** Saudi unemployment fell 7.1% (2024Q2) → 6.5% (2026Q2), but Saudi participation fell from a 51.5% peak (2024Q3) to 48.7%, and the Saudi employment-to-population ratio dropped 1.7 pp to 45.5%. Decomposition: participation effect −1.95 pp, unemployment effect +0.29 pp.

**Decision.** Report progress as a trio — unemployment, participation, employment ratio — and treat falling unemployment with falling participation as a warning to investigate, not a win to announce.

**Live dashboard:** https://gita2023.github.io/Data-Analysis-Projects/projects/15-saudi-labour-market-monitor/dashboard/ · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql)

![Unemployment by nationality](reports/figures/unemployment_by_nationality.svg)

## Findings

- **Participation is the clear trend; unemployment's is not established.** Participation OLS −0.357 pp/quarter (95% CI −0.55 to −0.17); unemployment −0.083 pp/quarter with CI including zero. Saudi unemployment range 6.3% (2025Q1) to 7.8% (2024Q3); total 3.0% and non-Saudi 1.3% in 2026Q2.
- **The decomposition settles the argument.** Employment ratio = participation × (1 − unemployment), reconciled to max error 0.096 pp across all 27 cells per quarter. The participation fall more than explains the employment-ratio fall.
- **Gender gap narrowed, still widest fact.** Female unemployment 12.8% → 9.6%, male 4.8% in 2026Q2; gap 8.8 pp → 4.8 pp, above zero in all 9 quarters. Participation gap 30.2 pp in 2026Q2 (female 33.7%, male 63.9%).
- **Seasonality hint, honestly weak.** Seasonal means: Q1 6.35%, Q2 6.80%, Q3 7.65%, Q4 7.10%. Holdout 2026Q1–Q2: seasonal-naive MAE 0.20 pp beats trend 0.57 pp and naive 0.75 pp — two points, a hint not a validated model. No single next-quarter forecast is quoted (trend 6.54% vs seasonal-naive 7.5% is the honest uncertainty).
- **Correlation is not the story.** Participation vs unemployment +0.26 in levels, −0.12 in quarterly differences — neither supports a mechanical reading.

![Saudi participation and employment ratio](reports/figures/saudi_participation_employment.svg)

![Gender unemployment gap by quarter](reports/figures/gender_gap_trend.svg)

![Employment-ratio decomposition](reports/figures/employment_decomposition.svg)

## How the analysis was done

1. **Frame the decision.** Is Saudi labour-market progress real if unemployment falls while fewer Saudis participate or work?
2. **Audit every row.** 243 rows = 9 quarters x 27 indicator cells; source URL and flags on every row; 2026Q2 secondary-flagged.
3. **Validate and reconcile.** Schema, source URL and primary/secondary + press-only flags asserted in code; derived figures labelled derived and computed only from published values.
4. **Describe before modelling.** Unemployment, participation, employment ratio and gender gap summarised; identity employment = participation x (1-unemployment) reconciled (max error in KPIs).
5. **Trend and association.** OLS with 95% CI, p and R-squared plus Spearman/Mann-Kendall for each headline rate; participation-unemployment Pearson/Spearman with Fisher CIs in levels and changes.
6. **Group test and bootstrap.** Paired Wilcoxon female vs male unemployment across 9 quarters with Cohen dz / rank-biserial effect; seeded bootstrap means.
7. **Decide, then state limits.** Report the trio (unemployment, participation, employment ratio) together. Sources and limitations last.

## Statistics

9 published quarters. Every inferential number carries that n; participation and employment-ratio slopes exclude zero while unemployment does not, and even it is descriptive, not causal. Full machine-readable block: `statistics` and `method_stages` in [reports/results.json](reports/results.json). Association is never presented as causation.

| Test / measure | Result | How to read it |
|---|---|---|
| Descriptive — Saudi unemployment (n=9) | mean 6.96%, median 7.0%, SD 0.51, range 6.3–7.8% | One-decimal rates; 0.1 pp moves are within rounding + survey error |
| OLS trend — participation | slope -0.357 pp/qtr, 95% CI [-0.55, -0.17], p = 0.003, R² = 0.74 | Clear descriptive trend; not a cause, not a forecast |
| OLS trend — unemployment | slope -0.083 pp/qtr, 95% CI [-0.23, 0.06], p = 0.225, R² = 0.20 | CI includes zero: no established trend claim from 9 quarters |
| Spearman / Mann–Kendall — participation | rho = -0.82 (p = 0.007), MK S = -23, tau = -0.65 (p = 0.016) | Rank check confirms decline without linearity assumption |
| Pearson + Spearman — participation vs unemployment | r = 0.26, Fisher 95% CI [-0.49, 0.79]; rho = 0.23 | Weak, spans zero, sign flips in changes: no mechanical link |
| Group test — female vs male (paired n=9) | Wilcoxon p = 0.004, mean gap 6.61 pp, Cohen dz = 3.77, rank-biserial = 1.00 | Female rate higher every quarter; effect size shows scale |
| Bootstrap — mean gender gap | mean 6.61 pp, 95% CI [5.51, 7.68] (seed 42) | Even the interval's low end is a wide gap |
| Decomposition (pp, not CAGR) | participation -1.95, unemployment +0.29, net -1.70 | Rates decompose in pp; identity max error 0.096 pp |

## Recommendations

1. **Publish the trio every quarter** — unemployment, participation, employment ratio, same page, same size.
2. **Investigate the participation fall** with microdata/register cuts by age, sex and region; Table 1 aggregates cannot locate who left.
3. **Keep the gender lens on:** track the unemployment gap and female participation together.

## Run it

```bash
python data/generate_data.py     # writes the published CSV from transcribed GASTAT values
python notebooks/analysis.py     # KPIs, statistics, decomposition, figures, results.json
python sql/run_sql.py            # SQL KPI queries against the published CSV
```

Skills demonstrated: real published-data transcription with per-row source URLs and primary/secondary + press-only flags; descriptive statistics, OLS trend with 95% CI/p/R², Spearman/Mann–Kendall, Pearson/Spearman with Fisher CIs, paired/group tests with effect sizes, seeded bootstrap, growth decomposition; SQL KPI queries; standalone offline dashboard with no external scripts; Arabic summary; reproducible pipeline.

## Sources & limitations

**Fully real data, no simulated layer.** Every row carries one source URL, a primary/secondary flag (`source_type`) and a press-only flag (`press_only`); derived figures are arithmetic on published values and labelled derived. Period: 2024Q2 to 2026Q2.

- GASTAT Labor Market Statistics Q2 2025, Table 1 — https://www.stats.gov.sa/documents/20117/2435273/LMS+Q2_2025_EN.pdf/c596f7f3-bfce-007a-b0ed-83792da1654f (primary)
- GASTAT Labor Market Statistics Q3 2025, Table 1 — https://stats.gov.sa/documents/d/guest/lms-q3_2025-en-pdf (primary)
- GASTAT Labor Market Statistics Q4 2025, Table 1 — https://www.stats.gov.sa/documents/20117/2435273/LMS_Q4_2025_PR_EN_Press_Release.pdf_fixed_13014555/0864f377-d570-e8bd-a899-114b41ae572e?version=1.0&t=1774932615506&download=true (primary)
- GASTAT Labor Market Statistics Q1 2026, Table 1 — https://stats.gov.sa/documents/20117/2435273/Labor+Market+Statistics-+Q1+2026-EN+1.pdf/30ff8f67-d121-d9f8-4740-c68d394c38f9?t=1782815866165 (primary)
- GASTAT Labor Market Statistics Q2 2026, Table 1, via secondary reproduction of the bulletin — https://ent.news/2026/09/1325.pdf (secondary; primary PDF not retrievable from stats.gov.sa at retrieval)

### Limitations

- Nine quarters is short: trend p-values and seasonal means are fragile, and no causal claim is made about why participation fell.
- Rates are published to one decimal; changes of 0.1 pp are within rounding plus survey error. GASTAT does not publish standard errors in the bulletin table used here.
- 2026Q2 rows are secondary-flagged (primary PDF not retrievable at retrieval). Re-verify against the primary bulletin before operational use.
- Labour Force Survey estimates (household survey, ILO definitions, age 15+, ~96,000 dwellings/quarter) are not register-based employment counts; GASTAT warns the two do not match in level.
- No wage, hours, region or sector breakdown — Table 1 only, by design, so every row stays traceable to one published table.
