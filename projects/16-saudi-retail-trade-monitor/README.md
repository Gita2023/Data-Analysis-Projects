# 16 — Saudi Retail Trade Monitor: Growth Cooling, E-Commerce Still Ahead — Barely

## At a glance

## Problem and decision

**Problem.** Saudi retail operators budgeting on 2025 growth rates will over-plan if the market has cooled — and over-invest in e-commerce if its growth premium is converging. This monitor tracks published YoY growth by activity so the plan uses the current pace, not last year's.

**Headline finding.** General operating-revenue growth cooled 13.5% → 4.0% YoY (2025Q3–2026Q3, as first published); retail e-commerce growth fell faster (33.9% → 6.6%), narrowing its premium over retail revenue growth from 16.9 pp to 2.7 pp; employees-compensation growth stayed near 10%.

**Decision.** Budget on the cooled 2026 pace, do not assume double-digit e-commerce outperformance, and watch compensation-vs-revenue growth in the next bulletin before committing to hiring plans.

**Live dashboard:** https://gita2023.github.io/Data-Analysis-Projects/projects/16-saudi-retail-trade-monitor/dashboard/ · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql)

![Operating revenues growth](reports/figures/operating_revenues_yoy.svg)

## Findings

- **Growth cooled across activities, unevenly.** Retail cooled most (17.0% → 3.9%); wholesale troughed at 0.8% in 2026Q2 then 2.0%; motor-vehicle sale/repair re-accelerated to 7.6% in 2026Q3, fastest that quarter. General minimum 3.2% in 2026Q2.
- **E-commerce premium is narrowing.** Retail e-commerce outgrew retail revenue every quarter, but the gap shrank 16.9 pp → 2.7 pp (peak 17.7 pp in 2025Q4). Convergence in growth rates does not show e-commerce share of sales, which this bulletin does not publish here.
- **Pay growth did not cool with revenue.** General compensation 10.1%, 9.0%, 10.0% in 2026Q1–Q3 vs general revenue 7.3%, 3.2%, 4.0%. Without levels, hours or headcount, that gap does not prove margin compression.
- **Automobile sales tracked the cooling, then bounced:** 8.9% → 0.6% → 4.3% YoY.
- **Forecast check, honestly weak.** Holdout 2026Q2–Q3: trend MAE 1.95 pp vs naive 3.70 pp — two points with a turning point inside them is not a validated model. No single next-quarter forecast is quoted.

![E-commerce vs revenue growth](reports/figures/ecommerce_vs_revenue_scatter.svg)

![Retail e-commerce premium](reports/figures/ecommerce_premium.svg)

![Employees compensation growth](reports/figures/compensation_yoy.svg)

## How the analysis was done

1. **Frame the decision.** Is Saudi retail growth cooling, is e-commerce still pulling away, and is pay growth cooling with revenue?
2. **Audit every row.** 61 rows with source URL and flags; absent general e-commerce/compensation cells for 2025Q3-Q4 left absent, never estimated; 2026Q2 secondary-flagged.
3. **Validate and reconcile.** Schema, source URL and primary/secondary + press-only flags asserted in code; derived figures labelled derived and computed only from published values.
4. **Describe before modelling.** General/retail revenue, retail e-commerce and the e-commerce premium summarised over 5 quarters before modelling.
5. **Trend and association.** OLS with 95% CI, p and R-squared plus Spearman/Mann-Kendall on growth and premium; Pearson/Spearman with Fisher CIs for e-commerce vs revenue.
6. **Group test and bootstrap.** Paired Wilcoxon retail vs wholesale revenue growth with Cohen dz / rank-biserial effect; seeded bootstrap means.
7. **Decide, then state limits.** Budget on the cooled pace and watch compensation vs revenue next bulletin. Sources and limitations last.

## Statistics

5 published quarters of YoY growth rates. Slopes describe this short window; with n=5 every interval is wide and no forecast or cause is claimed. Full machine-readable block: `statistics` and `method_stages` in [reports/results.json](reports/results.json). Association is never presented as causation.

| Test / measure | Result | How to read it |
|---|---|---|
| Descriptive — general revenue YoY (n=5) | mean 7.7%, median 7.3%, SD 4.35, range 3.2–13.5% | Wide spread = regime change inside the window |
| OLS trend — general revenue growth | slope -2.63 pp/qtr, 95% CI [-4.10, -1.16], p = 0.011, R² = 0.92 | Describes 5 quarters; revisions can move it. Not a forecast |
| OLS trend — e-commerce premium | slope -3.79 pp/qtr, 95% CI [-6.22, -1.36], p = 0.016, R² = 0.89 | Convergence consistent, interval wide at n=5 |
| Spearman / Mann–Kendall — general growth | rho = -0.90 (p = 0.037), MK S = -8, tau = -0.80 (p = 0.083) | Rank trend agrees; MK p larger at tiny n |
| Pearson + Spearman — e-commerce vs revenue (retail) | r = 0.98, Fisher 95% CI [0.71, 1.00]; rho = 1.00 | Both cooled together — shared trend, not causation |
| Group test — retail vs wholesale (paired n=5) | Wilcoxon p = 0.062, mean diff +3.84 pp, Cohen dz = 3.20, rank-biserial = 1.00 | Retail won all 5 quarters; 0.0625 is min possible p at n=5 |
| Bootstrap — mean e-commerce premium | mean 10.86 pp, 95% CI [6.12, 15.64] (seed 42) | Window average imprecise; latest quarter matters for planning |
| Decomposition (pp, not CAGR) | premium -14.2 = e-commerce -27.3 minus revenue -13.1 | YoY rates decompose in pp; compounding them is meaningless |

## Recommendations

1. **Re-base the plan** on the 2026 cooled pace until two more bulletins confirm otherwise.
2. **Price e-commerce realistically:** a 2.7 pp premium no longer carries the plan; compete on conversion and basket.
3. **Watch the pay–revenue gap** with levels/headcount data before concluding on margins or hiring.

## Run it

```bash
python data/generate_data.py     # writes data/published_retail_trade.csv
python notebooks/analysis.py     # KPIs, statistics, premium, figures, results.json
python sql/run_sql.py            # SQL KPI queries incl. source-type audit
```

Skills demonstrated: real published-data transcription with per-row source URLs and primary/secondary + press-only flags; descriptive statistics, OLS trend with 95% CI/p/R², Spearman/Mann–Kendall, Pearson/Spearman with Fisher CIs, paired/group tests with effect sizes, seeded bootstrap, growth decomposition; SQL KPI queries; standalone offline dashboard with no external scripts; Arabic summary; reproducible pipeline.

## Sources & limitations

**Fully real data, no simulated layer.** Every row carries one source URL, a primary/secondary flag (`source_type`) and a press-only flag (`press_only`); derived figures are arithmetic on published values and labelled derived. Period: 2025Q3 to 2026Q3.

- GASTAT Wholesale and Retail Trade Statistics bulletins Q3 2025, Q4 2025, Q1 2026, Q3 2026 (primary PDFs, stats.gov.sa) and Q2 2026 (secondary reproduction, ent.news) — per-row URLs in `data/published_retail_trade.csv`.
- GASTAT Methodology and Quality Report for Wholesale and Retail Trade Statistics (Short-Term Business Statistics Survey; index = quarter value / base-year average).

### Limitations

- Five quarters is short: this bulletin series starts at 2025Q3, so trend p-values are fragile and no causal claim is made about why growth cooled.
- Values are preliminary as first published and get revised; 2026Q2 general growth was later reported at 4.0% on the revised series vs 3.2% originally.
- 2026Q2 rows are secondary-flagged; re-verify against the primary GASTAT bulletin before operational use.
- Indices are 2023 = 100 (quarter value over base-year average); growth rates are nominal as published, no price adjustment.
- No levels, market shares, regions or store formats — bulletin growth rates only, by design.
