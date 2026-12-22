# 13 — Saudi Motor Insurance: Claims Outran Premiums, Combined Ratio Above Breakeven

## At a glance

## Problem and decision

**Problem.** "How long does motor claim settlement take in Saudi Arabia?" cannot be answered from public data: what is published is market scale, premiums, claims, ratios, complaints, and complete-file deadline rules. This project answers the answerable version — how much financial and consumer pressure the motor line is under, and what clocks the rules actually set — and says plainly where public evidence stops.

**Headline finding.** The net combined ratio rose from 87.2% (2024) to **107.3%** (2025) and was still **102.5%** in 2026-Q1. The published claims chart value grew about 22.2% (SAR 9.9bn → 12.1bn, derived from rounded chart values), faster than motor GWP growth of 12.2% (SAR 13.9bn → 15.6bn) and insured-vehicle growth of 6.8% (10.3m → 11.0m). Motor had the highest complaint intensity of the three lines in 2025 (12.4 per 10,000 active insured).

**Decision.** Treat 2025 as a claims-cost and claims-experience problem to investigate with internal claim-level data — not as proof of any single cause. Public aggregates can size the pressure and state the deadline rules; they cannot locate where an individual insurer's clock stalls.

**Live dashboard:** https://gita2023.github.io/Data-Analysis-Projects/projects/13-motor-claims-settlement-clock/dashboard/ · **Arabic summary:** [README_AR.md](README_AR.md) · **Decision memo:** [DECISION_MEMO.md](DECISION_MEMO.md) · **SQL:** [sql/kpi_queries.sql](sql/kpi_queries.sql)

![Saudi motor net combined ratio](reports/figures/combined_ratio.svg)

## Findings

| Measure | 2024 | 2025 | 2026-Q1 |
|---|---:|---:|---:|
| Motor GWP (SAR bn) | 13.9 | 15.6 | ~5.0 (quarter) |
| Motor claims, chart value (SAR bn) | 9.9 | 12.1 | — |
| Insured vehicles (million) | 10.3 | 11.0 | 11.2 |
| Net combined ratio | 87.2% | 107.3% | 102.5% |
| Gross claims ratio | 70.4% | 84.0% | — |
| Attributable expense ratio | 16.0% | 22.3% | — |

- **Above breakeven, then partly back.** The combined ratio rose 20.1 pp in 2025 and eased to 102.5% in 2026-Q1 — improved, still above 100%. Both published component ratios rose (gross claims +13.6 pp; expense +6.3 pp; arithmetic residual +0.2 pp — the published ratios are not forced into an accounting identity here).
- **Claims per vehicle outran premium per vehicle.** Derived from rounded published totals: claims per insured vehicle SAR 961 → 1,100 (+14.5%) vs GWP per vehicle SAR 1,350 → 1,418 (+5.0%).
- **Complaints concentrate in motor.** 12.4 per 10,000 active insured vs health 9.0 and general 6.4 in 2025; 76% of all complaints were claims-related. Quarterly motor complaints eased 16 → 14 per 10,000 policies (2025-Q4 → 2026-Q1, different denominator).
- **The clock is a rule, not a measurement.** SAMA: 5 working days for third-party individual claims up to SAR 2,000 with complete documents (primary). Unified policy via secondary summary: 15 working days (individual) / 45 (juristic) from a complete file. No published stage-level settlement-time distribution was found, so no settlement duration or breach rate is quoted.
- **Press-only context, labelled.** Recorded traffic accidents +15% in 2025 and Najm handling 10,000–14,000 cases daily are press-only rows; useful context, not primary statistics.

![Decomposing the combined-ratio jump](reports/figures/combined_ratio_decomposition.svg)

![Premiums vs claims](reports/figures/premiums_vs_claims.svg)

![Complaint intensity and settlement-deadline rules](reports/figures/complaints_and_clocks.svg)

## How the analysis was done

1. **Frame the decision.** Can public data locate a settlement bottleneck, or only size motor-line pressure and state the deadline rules?
2. **Audit every row.** 45 rows checked for one source URL, source_type and press_only; press-only Najm and secondary deadline rows kept labelled and out of headline ratios.
3. **Validate and reconcile.** Schema, source URL and primary/secondary + press-only flags asserted in code; derived figures labelled derived and computed only from published values.
4. **Describe before modelling.** Combined ratio, complaint intensity and derived per-vehicle amounts summarised with n, median, spread and first-to-last change.
5. **Trend and association.** OLS + Spearman/Mann-Kendall on the 3 observed combined-ratio periods; GWP-claims pair shown with undefined Fisher CI at n=2.
6. **Group test and bootstrap.** Paired Wilcoxon across the 3 published ratios (2025 vs 2024) with Cohen dz and rank-biserial effect; seeded bootstrap of observed means.
7. **Decide, then state limits.** Recommend an internal claim-level investigation; sources and limitations are stated last, after the decision.

## Statistics

Existing published aggregates only. n is tiny (2 annual points, 1 quarter), so intervals are wide or undefined by design; that honesty is the finding about what public data can support. Full machine-readable block: `statistics` and `method_stages` in [reports/results.json](reports/results.json). Association is never presented as causation.

| Test / measure | Result | How to read it |
|---|---|---|
| Descriptive — combined ratio (n=3) | mean 99.0%, median 102.5%, range 20.1 pp | Three observed periods; spread is the story |
| OLS trend — combined ratio | slope 7.65 pp/step, 95% CI [-83.68, 98.98], p = 0.480, R² = 0.53 | CI spans zero widely: jump is fact, trend is not established (unequal spacing) |
| Spearman / Mann–Kendall | rho = 0.50 (p = 0.667), MK S = 1, tau = 0.33 (p = 1.000) | No monotonic trend claim from 3 points |
| Pearson + Spearman — GWP vs claims (n=2) | r = 1.00, rho = 1.00, Fisher 95% CI undefined at this n | Mechanically +1; CI undefined — why no association claim is made |
| Group test — 2025 vs 2024 ratios (paired n=3) | Wilcoxon p = 0.250, mean diff +13.3 pp, Cohen dz = 1.93, rank-biserial = 1.00 | All 3 ratios rose (large effect); 3 items cannot yield a small p |
| Bootstrap — mean combined ratio | mean 99.0%, 95% CI [87.20, 107.30] (seed 42, 10,000 resamples) | Spans observed range — the honest uncertainty |
| Growth decomposition 2024→2025 | claims +22.2%, GWP +12.2%, vehicles +6.8% | One interval, so CAGR = one-year growth; per vehicle claims +14.5% vs premium +5.0% (derived) |

## Recommendations

1. **Split frequency from severity** with internal claim counts and average cost by cover type — public aggregates cannot.
2. **Instrument the clock:** timestamp every stage against the 5/15/45-day complete-file rules; report median and 90th percentile by claim type.
3. **Code complaint root causes to the stage that caused them** (76% are claims-related) and review the fix list quarterly.

## Run it

```bash
python data/generate_data.py     # validates published_aggregates.csv only; writes nothing
python notebooks/analysis.py     # KPIs, statistics, figures, results.json, dashboard DATA
python sql/run_sql.py            # SQL KPI queries against the published CSV
```

Skills demonstrated: real published-data transcription with per-row source URLs and primary/secondary + press-only flags; descriptive statistics, OLS trend with 95% CI/p/R², Spearman/Mann–Kendall, Pearson/Spearman with Fisher CIs, paired/group tests with effect sizes, seeded bootstrap, growth decomposition; SQL KPI queries; standalone offline dashboard with no external scripts; Arabic summary; reproducible pipeline.

## Sources & limitations

**Fully real data, no simulated layer.** Every row carries one source URL, a primary/secondary flag (`source_type`) and a press-only flag (`press_only`); derived figures are arithmetic on published values and labelled derived. Period: 2024-2025 annual, 2026-Q1 pulse, plus dated settlement rules.

- Insurance Authority, The Saudi Insurance Market Report 2025 — https://www.ia.gov.sa/SectorReports/The%20Saudi%20Insurance%20Market%20Report%202025.pdf (primary, 30 rows)
- Insurance Authority, Saudi Arabia Insurance Market Pulse Q1 2026 — https://www.ia.gov.sa/SectorReports/Quarterly%20Insurance%20Sector%20Report%20for%201st%20Quarter%202026.pdf (primary, 7 rows)
- SAMA announcement on procedures for settlement of compulsory motor insurance claims for individuals — https://www.sama.gov.sa/en-us/mediacenter/news/pages/news01122016.aspx (primary, 2 rows)
- Unified Compulsory Motor Insurance Policy Article 7 via legal summary — https://hindlaws.com/en/blog/saudi-insurance-claim-file-denial-notice-deadlines.html (secondary, 3 rows)
- Atlas Magazine reporting Najm Insurance Services CEO statement — https://www.atlas-mag.net/en/articles/traffic-accidents-surge-saudi-roads-2025 (secondary, press-only, 3 rows)

### Limitations

- No claim-level or stage-level timing is published in the sources used, so settlement speed, bottlenecks and SLA performance cannot be measured here. Any such claim needs internal insurer data.
- Annual aggregates (2024–2025) plus one quarter cannot identify causes: frequency, severity, mix, reserving and expense effects cannot be separated from these rows alone, and no causal claim is made.
- Claims totals are chart values and several figures are rounded or approximate; derived growth and per-vehicle numbers inherit that rounding.
- Secondary deadline rows and press-only Najm rows must be re-verified against primary texts before external or operational use.
- Complaint intensity uses active-insured (annual) and policies (quarterly) denominators; the two are not interchangeable, and complaint volume also reflects awareness and access.
- No forecast is quoted: two annual observations and one quarter cannot support a single-number outlook.
